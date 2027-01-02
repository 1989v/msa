# Place Service

행정 지리 계층(대륙→국가→광역→도시)과 POI(음식점/카페/상점 등), **관광지(Attraction)**를
오픈데이터로 적재하고 **geo_distance 근처검색**을 제공하는 서비스 (ADR-0056 Part 2, ADR-0065).

## Modules

| Gradle path | 역할 |
|---|---|
| `:place:domain` | Pure Kotlin 도메인 (Region/Poi, 좌표 불변식, GeoMath haversine) |
| `:place:feature` | 비-bootable 라이브러리 — **`content:app`(port 8097) 이 폴드** (ADR-0093). MySQL SSOT + OpenSearch read model |

## 구조 상태 (ADR-0083)

표준 준수 — UseCase 인터페이스 11 · Port 8 · Adapter 8 · 테스트 있음. 부채 없음.

## Commands

```bash
./gradlew :place:feature:build   # 빌드
./gradlew :content:app:build     # 배포 단위(폴드 앱) 빌드
./gradlew :place:domain:test     # 도메인 테스트
```

## 관광지 임베딩 `attraction_embedding` (ADR-0090)

관광지 문서 벡터의 **원본**이 여기다. place 는 벡터를 **만들지 않는다** — 모델은 서버 밖(로컬 GPU)에 있고,
`tools/embed` 가 만들어 밀어 넣는다. 이 서비스가 하는 일은 받아서 검증하고 보관하는 것뿐이다.

- 한 관광지 · 한 스탬프(`model_ref = hf_id@rev7#d{dim}`) = 한 행. 스탬프가 다르면 다른 벡터 공간이라
  섞으면 순위가 무의미해진다.
- **임베딩 텍스트를 만드는 규칙은 서버에 없다.** 도메인이 갖는 것은 해시 규약(`sha256(model_ref + LF + text)`)뿐이다 —
  규칙이 두 곳에 있으면 해시가 어긋나 전량이 영원히 pending 이 된다.
- 업서트는 **요청 단위 all-or-nothing**. 한 건이라도 차원·해시·정규화에 걸리면 전부 거부한다 —
  부분 성공을 허용하면 도구가 "무엇이 들어갔나"를 다시 물어야 한다.
- 텍스트가 그대로면 벡터 없이 **touch**(시각만 갱신). `attractions.updated_at` 은 전화·이미지만 바뀌어도
  올라가므로 pending 의 대부분이 실제로는 그대로다.
- 내부 API `/internal/attractions/embeddings/{pending,bulk,lookup,status}` + `DELETE` — 게이트웨이가 라우팅하지 않는다.
  `lookup` 은 search:batch 재색인이 쓰고, 나머지는 도구가 쓴다. 벡터는 float32 little-endian 의 base64.

## 시장 화면 캐시 (ADR-0124)

`GET /api/v1/place/markets/{contentId}` 는 완성된 응답 본문을 압축해 Redis 에 하루 담는다.

- **시장을 바꾸는 저장은 `MarketEditorPort.lockMarket` 부터 부른다.** 그 잠금이 커밋 뒤 화면 캐시를 지운다. 잠그지 않는 저장은
  `MarketPageCachePort.evictPage` 를 직접 부른다(먹거리 연결이 그렇다). 둘 다 빠지면 하루 동안 옛 화면이 나간다.
- 관광지 화면은 시장이 아닌 번호도 물어본다. 시장 번호표(`placeMarketIds`)로 먼저 거르고, 새 시장이 생길 때만 지운다.
- 값 앞에 시장 코드와 사전 파일의 지문을 붙인다. 코드가 바뀌면 옛 본문을 쓰지 않는다.
- 화면의 주변 식당은 관광지 데이터라 지우지 않는다. 최대 하루 늦게 바뀐다.

## Key Rules

- **MySQL = SSOT, OpenSearch(`poi` 인덱스) = read model.** POI 는 정적 reference data 라 Kafka 없이
  **동기 색인**(저장→index). 색인은 외부 IO 이므로 DB 트랜잭션 밖에서 수행 (transactional-usage.md).
- 지리 계층은 self-FK 단일 `regions` 테이블(level). `geonames_id` 가 멱등 upsert 키.
- **`regions`(GeoNames 지명 계층)과 `administrative_regions`(한국 행정구역)은 다른 것이다** (ADR-0071).
  GeoNames 의 KR CITY 296행은 흥해읍·왜관읍이 섞인 지명 덤프이고 `admin2_code` 가 전부 NULL 이라
  시군구 축으로 쓸 수 없다. 한국 행정구역은 법정동 코드로 따로 세운다.
- **원천 분류는 원본 그대로 컬럼에 남기고, 화면용 `category` 는 파생으로 계산한다**
  (`lcls_systm1~3`/`cat1~3` → `category`). 그루핑 규칙이 바뀌면 UPDATE 한 번이면 된다 —
  실제로 517건을 원천 재호출 0회로 고쳤다 (`docs/architecture/data-sources.md` §0).
- **`setting`(실내·실외)은 원천에 없는 파생 값이다** — 분류 코드 규칙 + 애매한 분류만 맥 로컬 LLM 판정으로
  채운다(`scripts/attraction-setting/`). 목록 동기화는 보내지 않으므로 `syncFrom` 이 `?:` 로 보존한다 —
  그 한 줄이 빠지면 다음 동기화가 전부 null 로 지운다. 검색의 「실내」·「비 오는 날」 필터가 이 값을 쓴다.
- **분류 우선순위는 "좁게 말하는 쪽이 이긴다"** — 신/구 체계 중 어느 쪽인지로 정하지 않는다.
  신 체계를 통째로 앞세우면 캠핑장이 `AC`(숙박)로 가 목록에서 사라지고, 구 체계를 통째로
  앞세우면 온천·스파(`EX05`)가 `A0202`(자연)로 간다. 순서는 **소분류 → 중분류 → 구 중분류 →
  구 대분류 → 신 대분류**. `sync_tour.categorize` 와 smoke_test 에 고정돼 있다.
- **분류 코드에는 이름이 따로 있다** — `attraction_category_codes`(`lclsSystmCode2`, ko 315 · en 302).
  코드만으로는 필터 이름도 질의 연결도 못 만든다. **깊이는 받는 값이지 코드 길이로 유도하는 값이 아니다**:
  대부분 2/4/8 자지만 `C01`(추천코스) 계열만 3/5/9 자라(13건) 유도하면 그 13건에서 터진다.
  같은 코드의 국문·영문 이름이 짝으로 와서 **한영 동의어가 여기서 나온다**.
- **반려동물은 `detailIntro2` 가 아니라 `detailPetTour2`** 다. 전자의 `chkpet` 은 44,924건 중 3건뿐이고,
  후자는 contentId 없이 목록으로 9,691건을 준다 — 약 100콜이면 전량이라 예산 인자가 없다.
- 관광지의 지역 축은 `ldong_regn_cd`/`ldong_signgu_cd` 다. 기존 `area_code`/`sigungu_code` 는
  두 코드 체계가 섞여 있어(법정동 25,030행 + TourAPI 구코드 19,874행) **필터 축으로 쓰지 않는다.**
- 스키마는 **Flyway+validate** 단독 책임. 전용 datasource(`place_db`, `placedb/migration`)이고 `content:app` 에서 `@Primary` 다.
- OpenSearch 클라이언트는 ADR-0055 패턴(opensearch-java + HttpClient5) 재사용.
- 관광지의 파생 `category`·대표 사진·`google_place_id` 는 place 호스트 **핵심 sitemap**(티어 A) 판정 재료다 — 이 값이 비거나 색인에서 빠지면
  core 상세가 0이 되고 portal-fe 빌드가 선다(상세 1만 건 이상 · 티어 A 0 게이트, ADR-0062 §8 개정 2026-10-10).

### TourAPI — 두 가지가 조용히 데이터를 망가뜨린다

**1. 구 코드(areaCode·cat1)를 기준으로 잡지 마라 — 폐기 중인 축이다**

`areaBasedList2` 를 **areaCode 없이** 부르면 응답의 `areacode`·`cat1~3` 이 100% 빈 문자열로 온다
(2026-08 실측). 지역을 지정하면 채워지는데, 그러면 **areaCode 자체가 없는 레코드 43%**
(12,639 중 5,484)를 통째로 놓친다. 발급 화면상 `areaCode2`·`categoryCode2` 는
**"미사용 (삭제예정 — 법정동/분류체계 코드로 대체)"** 이고, 신체계(`lclsSystm1~3`, `lDongRegnCd`)가
원본, 구 코드가 파생이다.

- 무지정 페이징으로 전량을 받고 **신체계에서 구 코드를 역산**한다 —
  `sync_tour.py` 의 `LDONG_TO_AREA` · `LCLS1_MAP` 이 그 맵이고, 값은 추측이 아니라
  지역별 조회의 **최빈값 실측**이다. lDong `12` 는 광주·전남 통합이라 모호(전남으로 둠)
- 일일 한도 1,000회는 **계정이 아니라 오퍼레이션별**이다 — 목록 수집은 여유롭고 개요만 병목이다

**2. `POST /api/places/attractions/bulk` 은 전체 동기화다 — 부분 레코드는 나머지를 지운다**

`Attraction.syncFrom` 이라 **보내지 않은 필드는 유지가 아니라 null 로 덮인다.**
예외는 목록 원천에 없는 **보강 필드**뿐이다 — `?: existing` 으로 들어온 값이 있을 때만 바꾼다:
개요(`overview`, 목록 재동기화가 며칠치 수집을 날리던 걸 막으려 2026-08-17 추가) · `googlePlaceId` ·
이용정보(`introRaw`·`useTime`·`restDate`·`useFee`·`parking`·`parkingFee`·`infoCenter`·`introSyncedAt`) ·
반려동물(`petAcmpyType`·`petRaw`·`petSyncedAt`) · `setting` · 부가 사진·반복정보(`imagesRaw`·`infoRaw`·`extraSyncedAt`) ·
행사 날짜·목록 행 원문(`eventStartDate`·`eventEndDate`·`listRaw` — 행사·숙박·코스 목록만 싣고 보강 왕복은 안 싣는다).
주소·이미지·분류·좌표·전화 같은 목록 필드는 전부 덮인다. 보강 필드를 새로 더하면 여기 한 줄이 같이 가야 한다.
`content_hash`·`content_updated_at`(V34)은 서버 계산값이라 요청에서 받지 않는다 — 병합이 끝난 뒤 정규화 해시를 계산하고, 이전과 다를 때만 시각을 올린다(ADR-0103 개정 「결정 4 의 예외」). RSS·IndexNow 가 이 시각으로 고른다.

- 실측 사고: 검증용으로 `{contentId, lang, title, lat, lng}` 만 보냈다가 **경복궁 행의
  주소·이미지·분류·지역코드를 실제로 날렸다** (`detailCommon2` 로 복구).
  **보강 필드만 예외라서 "개요가 남았으니 안전하다"는 착각을 하기 쉽다**
- upsert 할 때는 **항상 전체 레코드**를 보낸다. 한 필드만 고치고 싶으면 place API 로 현재
  레코드를 읽어 그 위에 덮어써서 보낸다(`backfill_overview.py` 의 `UPSERT_FIELDS` 방식).
  **운영 데이터로 실험하지 않는다** — 꼭 해야 하면 살아있는 레코드에서 페이로드를 만든다


### 행사 · 숙박 · 여행코스 (ADR-0104)

같은 `attractions` 행이다 — 유형 코드가 분류를 먼저 정한다(행사 15·85 → `festival` · 숙박 32·80 → `stay` · 코스 25 → `course`).
수집은 `place-ingest-tour-sync` CronJob(`--job=tour-portal-sync`, **매일 KST 03:10**, 마감 540초)이 `searchFestival2`·`searchStay2`·
`areaBasedList2`(유형 25)를 받아 bulk 로 올린다. 구글 place_id 보강(03:20)과 겹치지 않는 자리다 — 두 경로 사이에 잠금이 없어 겹치면 한쪽이 덮는다.
첫 수집은 41초, 행사 국 897 · 영 262 · 숙박 국 2,925 · 영 207 · 코스 1,000건이었다(2026-10-02).

- **숙박 목록에는 숙박이 아닌 유형이 섞여 온다**(국문 2,990건 중 관광지 61 · 레포츠 3 · 문화시설 1, 영문엔 contentid 빈 행).
  유형 32·80 만 싣고 나머지는 건수만 로그에 남긴다. 그 행들은 원래 유형 목록 동기화가 맡는다.
- **`tel` 은 `VARCHAR(300)`(V24)** 다. 행사 문의처는 번호 여럿을 이어 붙여 와서(최대 123자) 100자일 때 bulk 묶음 전체가
  `Data too long` 으로 실패했다. 원천 문자열 컬럼은 형제 컬럼과 같은 너비로 둔다.
- 좌표가 없는 행은 싣지 않는다(코스 1,068 중 68). 코스는 영문 서비스에 없고 대부분 법정동 코드가 없어 지역 허브에 안 잡힌다 — 원천 그대로 둔다.
- 행사 상태는 저장하지 않는다. 원천 날짜만 두고 상태는 search 가 조회 시점에 판정한다(`search/CLAUDE.md`).
- 롤백은 수집 잡 suspend 가 먼저다 — 옛 bulk DTO 가 모르는 필드를 받지 않게.

## 공유용 단축 주소 (ADR-0106)

`1989v.com/p/{code}` → `place.1989v.com/attractions/{id}` (영문 행은 `/en/attractions/{id}`) 로 302. `/p/list` 는 서비스 홈. 해석 실패(형식 오류·없음·`ACTIVE` 아님)도 홈으로 간다.
- 코드는 관광지 id 의 고정 순열(common `ShortCode`). 클릭은 `attraction_short_link_click`(90일, `PlaceRetentionRunner`) + `attraction_short_link_stat` — 관광지 행에 두면 일괄 수집이 행을 다시 써 덮인다. 공유 주소는 search 상세 응답(`/api/search/attractions/{id}`)이 조립 시점에 계산한다.
- 302 는 컨트롤러가 `ShortLinkRedirects` 로 만들고 use case 는 목적지 문자열만 돌려준다 — application 이 웹 타입을 반환하지 않게.
- `shortUrl` 은 `kgd.common.short-link.expose` 가 켜질 때만 응답에 실린다(기본 꺼짐).


## API

| Method | Path | 인증 | 설명 |
|---|---|---|---|
| GET | `/api/places/regions?level=&parentId=` | public | 계층 탐색 |
| GET | `/api/places/administrative-regions?level=&parent=` | public | **한국 행정구역**(법정동 코드) 시도/시군구 (ADR-0071) |
| POST | `/api/places/administrative-regions/bulk` | ADMIN | 법정동코드 자료 적재 |
| GET | `/api/places/nearby?lat&lng&radiusKm&category&keyword` | public | 반경 내 POI 거리순 |
| POST | `/api/places/regions`(+`/bulk`), `/api/places/pois`(+`/bulk`) | ADMIN | 적재 |
| POST | `/api/places/attractions/bulk` | ADMIN | 관광지 멱등 upsert — (contentId, lang) 자연키 (ADR-0065) |
| GET | `/api/places/attractions?lang=&page=&size=&afterId=` (+`/{id}`) | public | 페이지 조회 — search-batch 재색인 풀스캔은 **키셋**(`afterId` → 응답 `nextAfterId`, 합계 필드는 -1). OFFSET(`page`)은 파이썬 호출자용으로 남고, 뒤쪽 쪽은 수 초가 걸린다 |
| PUT/POST | `/internal/attractions/similar/{bulk,lookup}` | 클러스터 내부 | 비슷한 곳 목록 `attraction_similar`(V22) — `tools/embed` 가 관광지 단위로 통째 교체 적재, search:batch 재색인이 조회 (ADR-0103) |
| GET/POST | `/internal/attractions/links/**` | 클러스터 내부 | 수집 큐 조회 / 결과 적재 — 게이트웨이가 라우팅하지 않는다 |
| GET/POST | `/internal/attractions/google-place-ids/**` | 클러스터 내부 | 구글 place_id 미보강분 조회 / 반영 (data-sources.md §7, ID-only 무과금 SKU) |
| GET | `/internal/attractions/content-updated?since=&until=&afterId=&size=` | 클러스터 내부 | 본문 변경 시각(`content_updated_at`)이 `[since, until)` 인 관광지 — id 키셋. `place-ingest --job=indexnow` 가 읽는다 (ADR-0103 개정) |
| GET | `/api/places/attractions/overview-probes?lang=` | public | 개요 negative cache 조회 — 수집기 제외 목록 (ADR-0070) |
| POST | `/api/places/attractions/overview-probes` | ADMIN | 원천이 빈 개요를 준 (contentId, lang) 기록 |

## 이용정보 (detailIntro2)

이용시간·쉬는날·요금·주차·문의처. **건당 1콜**이라 개요와 같은 방식으로 매일(KST 05:00)
하루치씩 채운다 — 한도가 (서비스 × 오퍼레이션)별로 따로라 개요와 예산을 나눠 쓰지 않는다.

**전 유형·전 레코드를 국문·영문 모두 받는다.** 원천이 주는 필드는 유형마다 다르고
**같은 개념의 키 이름도 다르다**(`usetime` / `usetimeculture` / `usetimeleports`).
그래서 응답을 통째로 `intro_raw` 에 남기고 화면용은 파생 컬럼으로 내린다 —
파생 규칙이 바뀌어도 원천을 다시 부르지 않는다.

**요금은 유형에 따라 원천에 아예 없다** — 관광지(12)·레포츠(28)에는 `usefee` 가 없고
문화시설(14) 등에만 있다. 없는 것을 채워 넣지 말고 그 줄을 안 그린다.

수집 여부는 값이 아니라 `intro_synced_at` 으로 판정한다. 값으로 재면 원천이 빈 응답을 준
레코드를 매일 다시 부르게 된다.

## 시드

`place.seed.enabled=true` + `/seed/{regions,pois}.jsonl` 마운트 시 기동 1회 적재(멱등).
정규화 도구/샘플: `tools/seed/place/`. 소스/라이선스: GeoNames(CC BY 4.0), 상가정보(제한없음).

관광지는 별도 경로 — `place/ingest/`(TourAPI ETL, CronJob) → bulk API. **Attraction 은 POI 와 달리
동기 색인하지 않는다** — search-batch `attractionApiReindexJob` 이 일괄 재색인 (ADR-0065).

`place-ingest` 가 **외부 :443 을 부르는 유일한 place 계열 파드**다 (ADR-0070). 상시 파드인
`content` 에는 egress 를 열지 않는다 — 배치의 외부 접근 때문에 상시 노출면을 늘리지 않기 위해서다.
개요는 건당 1콜이라 매일 KST 04:00 에 언어별 1,000건씩 채우고, 06:30 에 재색인이 돈다(새벽 수집이 다 끝난 뒤).

원천이 빈 개요를 주는 레코드는 `attraction_overview_probes` 로 제외한다. **429·네트워크 실패는
넣지 않는다** — 넣으면 그 레코드가 영영 재시도되지 않는다.

## Docs

- ADR: `docs/adr/ADR-0056-geo-poi-and-product-ingestion.md`, `docs/adr/ADR-0065-k-tour-search.md`, `docs/adr/ADR-0070-attraction-content-enrichment.md`, `docs/adr/ADR-0104-place-tour-portal-expansion.md`
- Plan: `docs/plans/2026-06-15-product-ingestion-and-geo-poi.md`
