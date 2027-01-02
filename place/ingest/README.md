# place-ingest — 관광지 수집 배치 (ADR-0065 / ADR-0070)

한국관광공사 **TourAPI 4.0** 데이터를 `place` 서비스(SSOT)에 적재하는 CronJob 이미지.
`search-batch` 가 `attractions` 인덱스로 재색인하고 `place.1989v.com` 이 읽는다.

**외부 :443 을 부르는 유일한 place 계열 파드다.** 상시 파드인 `place` 에는 egress 를 열지
않는다 — 배치가 필요로 하는 외부 접근 때문에 상시 노출면을 늘리지 않기 위해서다
(`k8s/base/network-policy/11-allow-egress-https-public.yaml`).

## 파이프라인

```
TourAPI(KorService2/EngService2)
  ──place-ingest──▶ POST place:8096/api/places/attractions/bulk   (contentId+lang 멱등 upsert)
  ──attraction-reindex CronJob──▶ OpenSearch "attractions" (alias swap)
  ──▶ GET /api/search/attractions?keyword=&lang=&lat=&lng=&radiusKm=
```

국문(KorService2)과 영문(EngService2)은 contentId 체계가 달라 **언어별 별도 레코드**로 적재한다.

## 잡

| `--job` | 하는 일 | 스케줄 |
|---|---|---|
| `overview` | 개요 하루치 수집(ko/en 각 1,000) → 적재 → negative cache 기록 | `place-ingest-overview` 매일 KST 04:00 |
| `stats` | 잔량만 출력 (TourAPI 호출 0) | 수동 |
| `sync` | 목록 전량 재동기화 → 적재 | 수동 (원천 스키마가 바뀔 때) |
| `links` | 유튜브·네이버 블로그 수집 → 적재 (우선순위 큐에서 N건) | `place-ingest-links` 매시 17분 |
| `administrative-regions` | 법정동코드 자료 → 행정구역 적재 (+시군구 좌표 계산) | 수동 (자료가 갱신될 때) |
| `google-places` | 구글 place_id 보강 — Places Text Search **ID-only(무과금)**, 일 `GOOGLE_PLACES_DAILY_BUDGET`(기본 1,000)건. 키(`GOOGLE_PLACES_API_KEY`) 없으면 건너뜀 | `place-ingest-google-places` 매일 KST 03:20 (04:30 재색인 앞) |
| `attraction-attrs` | 무장애 여행(목록 1콜 + 상세 하루 ≤ 899) · 웰니스관광(월요일, 국·영 2콜) → 관광지에 붙는 별도 표. 한도 초과면 그 API 만 멈추고 받은 몫 반영 | `place-ingest-attraction-attrs` 매일 KST 02:40 |
| `visitors` | 지역 방문자(관광공사 빅데이터) — 기초·광역 열흘 창(D-37~D-28, 공개 지연 30일) 하루 2콜 → `region_visitor_daily` + 허브 캐시 덮기. `--from=YYYY-MM` 이면 그 달부터 백필 1회(달마다 4콜) | `place-ingest-visitors` 매일 KST 02:30 |
| `weather-short` | 기상청 단기예보 — 시군구 대표점 → 고유 격자 243 마다 최근 발표(05·17시) 1콜 → `weather_short_forecast` + 그 격자를 쓰는 시군구 날씨 캐시 덮기. 회차 시작에 격자·중기 구역 매핑을 다시 보낸다. 못 받은 격자만 2분 간격으로 두 번 더 묻고, 그래도 못 받은 격자가 2% 를 넘으면 실패한다 | `place-ingest-weather-short` 매일 KST 05:25 · 17:25 |
| `weather-mid` | 기상청 중기예보 18시 발표 — 육상 권역 10 + 기온 regId 163 → `weather_mid_forecast` + 날씨 캐시 덮기 | `place-ingest-weather-mid` 매일 KST 18:25 |
| `related` | 연관 관광지(한국관광공사 빅데이터, 월) — 전달 `baseYm` 을 시군구마다 1콜, 출발은 자기 시군구 · 대상은 대상 시군구 국문 관광지에 이름 매칭(`name_match`) → `attraction_related` 시군구 단위 교체. 받은 달이면 0콜, 공개 전이면 1콜로 끝나 다음 날 다시 묻는다. `--base-ym=YYYYMM` 이면 그 달 1회 | `place-ingest-related` 매월 KST 12~28일 02:20 |
| `congestion` | 관광지 집중률(한국관광공사 빅데이터) 앞 30일 — 시군구 269 마다 1콜, 이름+시군구로 국문 관광지에 매칭(`name_match`, 연관 관광지와 공용) → `attraction_congestion` 시군구 단위 교체. 0건 시군구 목록을 로그에 남긴다 | `place-ingest-congestion` 매일 KST 02:00 |
| `air` | 에어코리아 실시간 측정 — `sidoName=전국` 1콜에 측정소 672 → `air_measurement` 측정소마다 원문 한 행(측정 시각이 같거나 새로울 때만 덮기) + 그 측정소를 쓰는 시군구 대기 캐시 덮기. 시간 초과와 도중에 끊긴 응답은 2번까지 다시 부른다 | `place-ingest-air` 매시 40분 |
| `air-stations` | 에어코리아 측정소 목록 전국 1콜(좌표 dmX=위도 · dmY=경도, 한반도 범위 검사) → `air_station` + 시군구 대표점 → 최근접 측정소 `air_station_sigungu` | `place-ingest-air-stations` 매주 월 KST 01:50 |
| `transit-stops` | 도시철도 역사정보(KRIC XLSX) · 전국 버스정류장 위치정보(data.go.kr CSV, CP949) 파일 2개(키 없음, 주소는 env `TRANSIT_RAIL_FILE_URL`·`TRANSIT_BUS_FILE_URL`) → 원천 칸 전부를 회차 단위로 교체(`transit_rail_station`·`transit_bus_stop`, 2,000행 묶음 → 활성화) + 버스 연계 시군구 판정 → 관광지마다 역 2곳(직선 2,000m)·정류장 2곳(500m) `attraction_access`. 헤더 다름·0행·무효 좌표 5% 초과·행 수 ±20% 면 이전 회차 유지하고 실패 | `place-ingest-transit-stops` 매주 월 KST 00:00 |
| `market-stores` | 전통시장 가게 — 온누리 가맹점 · 상가정보 · 착한가격업소 파일과 상가정보 API 를 시장마다 합쳐 저장하고, 끝나면 TourAPI 음식점 메뉴를 가게에 붙인다. 시장 실패가 5% 를 넘으면 저장하지 않는다. 메뉴 연결 실패가 5% 를 넘으면 가게는 저장된 채로 잡이 실패한다 | `place-ingest-market-stores` 매주 월 KST 01:10 |
| `market-osm` | 시장 경계 · 골목 · 큰길 — Geofabrik 한국 파일에서 시장 주변만 잘라 저장하고 가게의 구역 안팎을 다시 판정한다 | `place-ingest-market-osm` 매주 월 KST 05:20 |
| `indexnow` | IndexNow 제출 — 실행 시각(KST) 앞 24시간에 본문이 바뀐 관광지(place `/internal/attractions/content-updated`)의 상세 주소를 `api.indexnow.org` 에 10,000건씩. `INDEXNOW_ENABLED` 가 `"true"` 가 아니면 건수만 남긴다(코드 기본은 꺼짐, 운영 CronJob 은 2026-10-11 부터 `"true"`). 키는 Secret `place-indexnow`(운영에 생성됨, 없어도 기동). 응답과 무관하게 잡은 성공 | `place-ingest-indexnow` 매일 KST 07:30 |

재색인은 이 이미지가 트리거하지 않는다 — Job 생성 RBAC 을 얻는 대신 `attraction-reindex`
CronJob 이 30분 뒤(KST 04:30)에 돈다.

시장 잡 둘은 저장 컨테이너(`content` 이미지, 프로파일 `ingest`)를 같은 파드에 띄우고 `http://localhost:8097` 로 저장한다
(ADR-0124). `content` 서버에는 `/internal/markets` 주소가 없다.

## 수동 실행

```bash
kubectl -n commerce create job --from=cronjob/place-ingest-overview place-ingest-overview-manual
kubectl -n commerce logs -f job/place-ingest-overview-manual

# 잔량만 (TourAPI 호출 0)
kubectl -n commerce run place-ingest-stats --rm -it --restart=Never \
  --image=commerce/place-ingest:latest --env=PLACE_API=http://place:8096 -- --job=stats
```

로컬(k3d)에서는 `PLACE_API` 만 바꿔 그대로 돌린다.

```bash
PLACE_API=http://localhost:8096 TOUR_API_KEY='...' python3 -m src.main --job=stats
```

## 키

| 환경변수 | 발급 | 비고 |
|---|---|---|
| `TOUR_API_KEY` | data.go.kr — TourAPI 4.0 국문(KorService2) + 영문(EngService2) | Encoding 키, 추가 인코딩 금지. 미설정 시 `DATA_GO_KR_KEY` 재사용 |
| `YOUTUBE_API_KEY` | Google Cloud — YouTube Data API v3 | `search.list` 100 units + `videos.list` 1 units, 일 10,000 → **하루 100 관광지**. 보관 30일 제한 |
| `NAVER_CLIENT_ID` / `NAVER_CLIENT_SECRET` | 네이버 개발자센터 — 검색 API | 일 25,000콜. 없으면 이 소스만 건너뛴다 |

클러스터에서는 Secret `place-ingest-secrets` 의 `tour-api-key`. 운영은 SealedSecret
(`k8s/infra/prod/sealed-secrets/README.md`).

```bash
kubectl -n commerce create secret generic place-ingest-secrets \
  --from-literal=tour-api-key="$TOUR_API_KEY" \
  --from-literal=youtube-api-key="$YOUTUBE_API_KEY" \
  --from-literal=naver-client-id="$NAVER_CLIENT_ID" \
  --from-literal=naver-client-secret="$NAVER_CLIENT_SECRET"
```

> 공공누리 출처표시: "한국관광공사 TourAPI". 원천 raw 응답은 레포에 커밋하지 않는다.

## 지켜야 할 것

### bulk upsert 는 전체 동기화다 — 부분 전송 금지

`Attraction.syncFrom` 이 **보내지 않은 필드를 null 로 덮는다.** 예외는 개요 하나뿐
(`overview = source.overview ?: overview`). 검증용으로 부분 레코드를 보냈다가 경복궁 행의
주소·이미지·분류를 날린 적이 있다. 한 필드만 고치려면 현재 레코드를 읽어 그 위에 덮어써서
**전체 레코드**를 보낸다 (`backfill_overview.UPSERT_FIELDS` 방식).

### 수집만 따로 돌리지 말 것

중복 호출을 막는 기준이 "place SSOT 에 개요가 있는가" 하나뿐이라, 적재를 미루면 다음 실행이
같은 레코드를 그대로 다시 부른다(실측 30/30 재호출). `--job=overview` 가 수집·적재·기록을
한 단위로 묶는 이유다.

### negative cache 에 실패를 넣지 말 것

원천이 개요를 빈 값으로 주는 레코드는 `attraction_overview_probes` 에 기록해 다음 실행에서
제외한다. **429·네트워크 실패는 기록하지 않는다** — 넣으면 그 레코드가 영영 재시도되지 않는다.

### TourAPI 구 코드는 폐기 중이다

`areaBasedList2` 를 areaCode 없이 부르면 `areacode`·`cat1~3` 이 100% 빈 문자열로 온다.
**신체계(`lclsSystm1~3`, `lDongRegnCd`)가 원본**이고 구 코드는 파생이다. 지역을 지정해 순회하면
areaCode 자체가 없는 레코드 **43%** 를 통째로 놓치므로, 무지정 페이징으로 전량을 받고
`sync_tour.py` 의 `LDONG_TO_AREA`·`LCLS1_MAP` 으로 역산한다.

### 영상 수집의 예산은 place 가 센다 — 수집기가 세지 않는다

파드가 매번 새로 뜨므로 프로세스 안에 카운터를 두면 소용이 없다. place 가 그날의
`last_attempt_at` 개수로 남은 예산을 계산해 `pending` 의 개수를 잘라 준다.
`collected_at` 이 아니라 `last_attempt_at` 인 이유는 **빈 결과와 실패도 호출을 썼기** 때문이다.

**쿼터 소진은 403(reason=quotaExceeded)이고 429 가 아니다.** 만나면 그 실행을 즉시 멈춘다 —
남은 큐를 계속 두드려도 답이 같고 로그만 쌓인다.

`links: []`(원천이 0건이라고 답함)와 `failed: true`(답 자체를 못 받음)를 섞지 않는다.
서버가 전자는 30일 뒤, 후자는 하루 뒤로 재시도를 잡는다.

### 일일 한도는 (서비스 × 오퍼레이션)별로 따로다

KorService2 가 429 여도 EngService2 는 살아 있고, `areaBasedList2` 도 별도 한도라 목록
재수집은 영향받지 않는다 (실측).

## 행정구역 적재 (ADR-0071)

```bash
python3 -m src.main --job=administrative-regions --file ~/Downloads/법정동코드_전체자료.txt
```

### 자료 내려받기 (한 번)

1. <https://www.code.go.kr/stdcode/regCodeL.do> — 행정표준코드관리시스템 › 법정동코드목록조회
   (로그인 불필요, 공공누리 제1유형)
2. 좌측 **"법정동 코드 전체자료"** 를 받는다. 검색 조건으로 거른 결과가 아니라 **전체자료**여야
   한다 — 조건부 목록은 시도 행이 빠져 시군구의 상위를 못 찾는다.
3. 받은 파일은 탭 구분 텍스트다. 인코딩은 CP949 또는 UTF-8 이고 파서가 알아서 판별한다.

```
법정동코드      법정동명                폐지여부
1100000000      서울특별시              존재
1111000000      서울특별시 종로구        존재
1111010100      서울특별시 종로구 청운동  존재
```

폐지여부 컬럼이 없는 형식이어도 동작한다(그 경우 폐지 필터가 적용되지 않을 뿐이다).

스크립트로 긁지 않는 이유: 다운로드가 세션·폼 파라미터에 묶여 있어 자동화하면 정부 포털의
내부 폼을 역공학하는 셈이 된다. 자료는 자주 바뀌지 않으므로 한 번 받아 두면 된다.

읍면동과 폐지 코드는 버리고 시도·시군구만 담는다.

**좌표**는 자료에 없어 그 시군구 관광지 좌표의 평균으로 채운다. 지도를 어디에 놓을지 정하는
값이라 행정 중심점일 필요가 없다. 관광지가 없는 시군구는 좌표 없이 둔다 — 지어낸 값보다 낫다.

**영문명**도 자료에 없다 (컬럼은 법정동코드/법정동명/폐지여부 뿐).

- **시도는 `SIDO_EN` 상수**다 (2026-08-20 자 자료 기준 16개). 수가 적고 공식 표기가
  확립돼 있어 고정하는 편이 낫다. 코드로 잡는다 — 한글명도 코드도 바뀌지만 코드가 덜 바뀐다.
  자료를 다시 받았는데 상수에 없는 코드가 나오면 잡이 `[!]` 경고를 찍는다.
- **시군구는 영문 관광지 주소의 최빈값**이다. `161 Sajik-ro, Jongno-gu, Seoul` → `Jongno-gu`.
  어느 칸을 볼지는 **법정동 한글명의 단어 수**가 정한다 — `전주시 완산구`(2단어)는
  `Wansan-gu, Jeonju-si` 처럼 한 칸 더 앞을 함께 본다. `tokens[-2]` 로 고정하면 시 아래
  자치구에서 한 칸 밀린다.

> **첫 실행 후 출력된 영문명을 한 번 훑을 것.** 잡의 마지막에 시도별로 한 줄씩 찍는다.
>
> 다만 **낯선 이름을 원천 오류로 단정하지 말 것.** 이 작업에서 두 번 그렇게 판단했고 두 번 다
> 틀렸다 — `Jeonnam-Gwangju Special Metropolitan City`(전남·광주 통합)와 `Seohae-gu`(인천
> 서구 폐지 후 개편) 둘 다 실제 행정구역이다. 판정 기준은 기억이 아니라 **법정동 자료**다.

**순서가 있다.** 이 잡은 관광지에서 좌표·영문명을 뽑으므로 **관광지 재동기화(`--job=sync`) 뒤에**
한 번 더 돌려야 채워진다. 코드가 비어 있으면 묶을 키가 없어 0건이 나온다.

### 행정구역은 개편된다 — 자료를 믿고 상수를 고친다

2026-08-20 자 자료 실측: **시도 15 + 세종(합성) · 시군구 269**.

- 광주광역시(29)와 전라남도(46)는 **폐지**되고 `전남광주통합특별시`(12)로 합쳐졌다.
  TourAPI 영문 주소의 `Jeonnam-Gwangju Special Metropolitan City` 는 오류가 아니라 이 이름이다.
- 강원도(42) → 강원특별자치도(51), 전라북도(45) → 전북특별자치도(52).
- 인천 서구(2826000000)는 **폐지**되고 제물포구·영종구·서해구·검단구로 개편됐다.
  TourAPI 의 `Seohae-gu` 도 오류가 아니다.
- **세종은 시도 행이 없다.** 자료에 `3600000000` 이 없고 `3611000000 세종특별자치시` 만 있어,
  그대로 두면 드릴다운에서 사라진다. 파서가 자식의 이름으로 시도 행을 만들어 붙인다.

## 다른 장비에서 돌리기 — 키를 손으로 옮기지 않는다

**자동 수집(개요·링크·재색인)은 로컬과 무관하다.** CronJob 이 클러스터 Secret 에서 키를 읽으므로
작업 장비가 꺼져 있어도 돈다. 로컬 키가 필요한 건 **수동 잡을 로컬에서 돌릴 때뿐**이다.

### ① 아예 클러스터에서 실행 (권장 — 로컬에 키가 없어도 된다)

CronJob 의 파드 스펙(Secret 마운트 포함)을 그대로 쓰고 `args` 만 바꾼다. kubectl 만 되면 어느
장비든 동작한다.

```bash
kubectl -n commerce create job sync-once --from=cronjob/place-ingest-overview --dry-run=client -o json \
  | jq '.spec.template.spec.containers[0].args=["--job=sync","--content-type=attraction"]' \
  | kubectl apply -f -
```

### ② 클러스터 Secret 에서 로컬 env 복원

**클러스터가 원본이고 `~/.config/1989v/tour.env` 는 사본이다.** 장비를 옮기거나 파일을 잃으면
여기서 되살린다 (2026-08-21 복원값 == 원본 실측 확인).

```bash
mkdir -p ~/.config/1989v && umask 077
{ for k in tour-api-key youtube-api-key naver-client-id naver-client-secret; do
    v=$(kubectl -n commerce get secret place-ingest-secrets -o jsonpath="{.data.$k}" 2>/dev/null | base64 -d)
    [ -n "$v" ] && echo "$(echo $k | tr 'a-z-' 'A-Z_')=$v"
  done; } > ~/.config/1989v/tour.env
chmod 600 ~/.config/1989v/tour.env
```

로컬 env 파일은 **지우지 않는다** — 클러스터를 재구축하면 Secret 이 사라지고, 그때 재등록할
원본이 이 파일이다. 레포 밖 + `chmod 600` 이라 노출 경로가 없다.

> `--job=administrative-regions` 만 예외로 로컬이 편하다 — 법정동 자료 **파일**이 있어야 해서다.

## 배포 전 확인

```bash
scripts/ci/ingest-test.sh place                 # 전체 테스트(운영 이미지와 같은 파이썬, Docker 필요)
cd place/ingest && python3 -m tests.smoke_test
```

전체 테스트는 모든 푸시의 `ci.yml` 과 이미지 빌드 직전(`images.yml`)에 돌고, 실패하면 이미지를 굽지 않는다.

`smoke_test` 는 가짜 place API 로 수집 경로를 끝까지 태운다. CI 게이트가 아니라 수동 확인이고, 잡으려는 건
하나다 — **원천이 빈 개요를 준 것과 429·네트워크 실패를 섞지 않는가.**

## 진단

```bash
python3 -m src.sync_tour --dump-keys                        # 응답 필드 확인 (스키마 드리프트)
python3 -m src.sync_tour --from-sample --out /tmp/a.jsonl   # 키 없이 동봉 샘플 (ko 20 + en 10)
```

TourAPI v2 응답 필드명은 개편 이력이 있어(2024 KorService→KorService2) 불일치 시
`fetch_area_based` 의 키만 보정하면 된다.

## 출력 스키마 (1줄 = 1관광지, 값 없는 필드 생략)

```json
{"contentId":"126508","lang":"ko","title":"경복궁","address":"...","areaCode":"1","sigunguCode":"23",
 "category":"history","cat1":"A02","cat2":"A0201","cat3":"A02010100",
 "latitude":37.5788,"longitude":126.977,"imageUrl":"...","tel":"...","overview":"...",
 "sourceModifiedAt":"2026-08-01T12:00:00"}
```
