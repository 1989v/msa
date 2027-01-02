# 원천 데이터 대장

플랫폼이 **외부에서 받아오는 모든 데이터**의 출처·라이선스·받는 방법을 한곳에 모은다.

지금까지 이 정보는 ADR·스펙·시드 README 에 흩어져 있었다. 흩어져 있으면 "이 값이 어디서
왔는지" 를 물었을 때 답할 수 없고, 라이선스 표기 의무를 지키고 있는지도 확인할 수 없다.

> **새 외부 데이터를 붙이면 여기에 줄을 추가한다.** 코드에만 있고 여기 없으면 없는 것과 같다.

---

## 0. 연동 규칙 — 원천이 준 것은 버리지 않는다

**새 외부 데이터를 붙일 때 이 세 줄을 먼저 지킨다.**

### ① 원천이 주는 것은 **전부** 적재한다 — 필드도, 대상도

응답에 있는 필드는 지금 화면에서 안 쓰더라도 **컬럼으로 남긴다.** 원천 호출은 대부분
일일 한도가 있는 자원이고, 나중에 필요해졌을 때 다시 받으려면 **그 한도를 다시 쓴다.**

**"전부" 는 필드만이 아니라 대상(레코드·유형)도 뜻한다.** 예산이 빠듯하면 범위를 줄이는 게
아니라 **기간을 늘린다** — 하루치를 잘라 며칠에 걸쳐 받는다. 유형을 골라 받으면 나중에
필요해졌을 때 그 유형만 다시 받아야 하고, 그때 드는 것이 바로 아끼려던 그 한도다.

> 실제로 겪은 값: TourAPI 의 `lclsSystm1~3`(신 분류)을 적재 시점에 `category` 한 글자로
> 태우고 버렸다. 분류 규칙 하나를 고치려고 **6만 건 재호출**이 필요했다 (2026-08-21).
> 함께 버려지고 있던 것: `contenttypeid`, `cpyrhtDivCd`(이미지 저작권 구분), `mlevel`,
> `zipcode`, `createdtime`, `firstimage2`. 그중 `firstimage2`(150×100 썸네일)는 `thumbnail_url` 로 적재해
> 검색 색인과 카드 얼굴이 쓴다 — 원본 `firstimage` 는 한 장에 약 500KB 다 (2026-09-03).

### ② 가공은 파생 컬럼으로 따로 둔다

화면용 그루핑·정규화는 **원천 컬럼을 덮지 않고** 별도 컬럼에 쓴다
(예: `lcls_systm1~3` 원본 → `category` 파생, `title` 원본 → `title_display`/`title_local` 파생 —
꼬리 괄호 표기 분리, 규칙은 place:domain `AttractionTitle`). 그루핑 규칙이 바뀌면
**UPDATE 한 번**으로 끝나고, 판단이 틀렸을 때 되돌릴 근거가 DB 안에 남는다.

다른 원천에서 온 **보강 컬럼**도 같은 취급이다 — `overview`(TourAPI 상세 1콜),
`google_place_id`(Google Places, §7). TourAPI 목록 원천을 덮지 않는 별도 컬럼이고,
전체 동기화(`Attraction.syncFrom`)가 보존한다.

### ③ 전체 동기화 경로는 **왕복 양쪽**을 함께 갱신한다

bulk upsert 가 **전체 동기화**면(보내지 않은 필드를 null 로 덮는 방식), 컬럼을 추가할 때
그 경로의 필드 목록도 같이 고쳐야 한다. 안 그러면 **다음 배치가 매일 새 컬럼을 지운다.**

보강 배치가 "읽어서 → 되돌려 보내는" 모양이면 고칠 자리가 **둘**이다. 하나만 고치면 증상이
같다 — 매일 밤 조용히 null 이 된다.

| 방향 | 자리 | 빠뜨리면 |
|---|---|---|
| 보낼 때 | `place/ingest/src/backfill_overview.py` 의 `UPSERT_FIELDS` | 필드를 안 보내서 지워진다 |
| 읽을 때 | `AttractionResponse` (조회 응답 DTO) | **읽어오질 못해서** 보낼 수가 없다 |

> 실제로 겪은 값: `cat1~3` 은 `UPSERT_FIELDS` 에 있었지만 조회 응답에 없었다. 수집기는
> 보내려 했지만 애초에 못 읽었고, 그래서 매일 지워지고 있었다 (2026-08-21).

사람이 세 곳(요청 DTO·View·응답 DTO)을 매번 맞추는 건 실패한다. `AttractionDtoRoundTripTest`
가 "적재할 수 있는 필드는 전부 조회로 되읽을 수 있어야 한다"를 리플렉션으로 강제한다 —
같은 모양의 왕복 배치를 새로 만들면 이 테스트도 같이 복제한다.

---

## 1. 한눈에

| 데이터 | 원천 | 키 | 라이선스 | 적재 경로 |
|---|---|---|---|---|
| 관광지 | 한국관광공사 TourAPI 4.0 | 필요 | 공공누리 (출처표시) | `place/ingest --job=sync` |
| 관광지 개요 | TourAPI `detailCommon2` | 필요 | 〃 | `place/ingest --job=overview` (매일) |
| 관광지 이용정보 | TourAPI `detailIntro2` | 필요 | 〃 | `place/ingest --job=intro` (매일), 시장 가게 메뉴 매칭 |
| 관광지 분류 코드표 | TourAPI `lclsSystmCode2` | 필요 | 〃 | `place/ingest --job=lcls-codes` (월 1회) |
| 관광지 반려동물 동반 | TourAPI `detailPetTour2` | 필요 | 〃 | `place/ingest --job=pet-tour` (주 1회) |
| 관광지 부가 사진 | TourAPI `detailImage2` | 필요 | 〃 | `place/ingest --job=media` (매일) |
| 관광지 반복정보 | TourAPI `detailInfo2` | 필요 | 〃 | `place/ingest --job=media` (매일) |
| 축제·공연·행사 | TourAPI `searchFestival2` (국·영) | 필요 | 〃 (행마다 `cpyrhtDivCd`) | `place/ingest --job=tour-portal-sync` (매일 KST 03:10) |
| 숙박 | TourAPI `searchStay2` (국·영) | 필요 | 〃 (행마다 `cpyrhtDivCd`) | 〃 |
| 여행코스 | TourAPI `areaBasedList2` `contentTypeId=25` (국문만) | 필요 | 〃 (행마다 `cpyrhtDivCd`) | 〃 |
| 관광지 무장애 정보 | 관광공사 무장애 여행 `KorWithService2` (15101897) `areaBasedList2` · `detailWithTour2` (국문만) | 필요 (`TOUR_API_KEY` 재사용) | 이용허락범위 제한 없음 | `place/ingest --job=attraction-attrs` (매일 KST 02:40, 하루 ≤ 900콜) |
| 관광지 웰니스 테마 | 관광공사 웰니스관광 `WellnessTursmService` (15144030) `areaBasedList` (국·영) | 필요 (〃) | 이용허락범위 제한 없음 | 〃 (월요일만, 주 2콜) |
| 지역 방문자 수 | 관광공사 빅데이터 `DataLabService` (15101972) `locgoRegnVisitrDDList`(시군구) · `metcoRegnVisitrDDList`(시도) | 필요 (〃) | 이용허락범위 제한 없음 | `place/ingest --job=visitors` (매일 KST 02:30, 하루 2콜 · 백필 `--from=YYYY-MM` 1회 약 48콜) |
| 관광지 집중률 예측 | 관광공사 빅데이터 `TatsCnctrRateService` `tatsCnctrRatedList` (시군구별, 앞 30일) | 필요 (〃) | 이용허락범위 제한 없음 | `place/ingest --job=congestion` (매일 KST 02:00, 시군구마다 1콜 = 하루 269콜) |
| 연관 관광지 | 관광공사 빅데이터 `TarRlteTarService1` `areaBasedList1` (시군구별, 월 `baseYm`) | 필요 (〃) | 이용허락범위 제한 없음 | `place/ingest --job=related` (매월 KST 3~28일 02:20 — 받은 달이면 0콜, 공개 전이면 1콜, 받는 날 시군구마다 1콜 = 269콜) |
| 캠핑장 | 한국관광공사 고캠핑 `GoCamping` `basedList` (data.go.kr 15101933) | 필요 (`TOUR_API_KEY` 재사용) | 이용허락범위 제한 없음 | `place/ingest --job=gocamping` (매주 수 KST 02:50, 전량 1콜 `numOfRows=4000` · 약 3,100곳 · 7MB) |
| 단기예보(날씨) | 기상청 `VilageFcstInfoService_2.0` (15084084) `getVilageFcst` | 필요 (`TOUR_API_KEY` 재사용 — 같은 data.go.kr 계정 키) | **공공누리 제1유형(출처표시)** | `place/ingest --job=weather-short` (매일 KST 05:25 · 17:25, 회차당 고유 격자 243콜 · 하루 486) |
| 중기예보(날씨) | 기상청 `MidFcstInfoService` (15059468) `getMidLandFcst` · `getMidTa` | 필요 (〃) | **공공누리 제1유형(출처표시)** | `place/ingest --job=weather-mid` (매일 KST 18:25, 육상 10 + 기온 163 = 하루 173콜) |
| 중기 구역코드표 | 기상청 「중기예보 조회서비스 오픈API활용가이드」(241128) 육상 권역 표 + 첨부 「중기기온예보구역코드」(2025.12) | 불필요(포털 참고문서) | 공공누리 제1유형 | `place/ingest/src/weather_grid.py` 상수(남한 도시 176 + 육상 10) |
| 대기 실시간 측정 | 한국환경공단 에어코리아 `ArpltnInforInqireSvc` (15073861) `getCtprvnRltmMesureDnsty` `sidoName=전국` `ver=1.0` | 필요 (`TOUR_API_KEY` 재사용 — 같은 data.go.kr 계정 키) | **공공누리 제3유형(출처표시 · 변경금지)** | `place/ingest --job=air` (매시 40분, 전국 1콜 = 하루 24콜 · 시간 초과 재시도 포함 상한 72, 한도 500) |
| 대기 측정소 좌표 | 한국환경공단 에어코리아 `MsrstnInfoInqireSvc` (15073877) `getMsrstnList` (addr 생략 = 전국) | 필요 (〃) | **공공누리 제3유형으로 취급** (포털 표기 미확인 — 같은 기관 대기오염정보 기준) | `place/ingest --job=air-stations` (매주 월 KST 01:50, 1콜 · 재시도 포함 상한 3) |
| 도시철도역 좌표 | 국가철도공단 도시철도 역사정보 (철도산업정보센터 KRIC 파일, data.go.kr 15013205) | **불필요** (로그인도 불필요) | 이용허락범위 제한 없음 | `place/ingest --job=transit-stops` (매주 월 KST 00:00, 파일 1개) |
| 버스정류장 좌표 | 국토교통부 전국 버스정류장 위치정보 (data.go.kr 15067528 파일) | **불필요** (파일 내려받기는 로그인 없이 된다) | 이용허락범위 제한 없음 | 〃 (같은 잡, 파일 1개) |
| **행정구역(법정동)** | 행정안전부 행정표준코드관리시스템 | **불필요** | 공공누리 제1유형 | `place/ingest --job=administrative-regions` |
| 세계 지명 계층 | GeoNames | 불필요 | **CC BY 4.0** | `tools/seed/place/normalize_regions.py` |
| 전통시장 기본정보 | 전국전통시장표준데이터 (data.go.kr 15012894) | API 활용신청 필요 (현재 off) / 파일 불필요 | **공공누리 제1유형(출처표시)** | `place/ingest --job=market-stores` (매주 월 KST 01:10) |
| 온누리 가맹점 | 소상공인시장진흥공단 전자상품권 가맹점 상세정보 (data.go.kr 15091259 파일) | 파일은 불필요 | **공공누리 제1유형(출처표시)** | 〃 (utf-8-sig CSV) |
| 시장 상가 보강 | 소상공인시장진흥공단 상가(상권)정보 API (data.go.kr 15012005) | 필요 | **공공누리 제1유형(출처표시)** | 〃 (`storeListInRadius` / `storeListInPolygon`) |
| 가게 대표 메뉴·가격 | 행정안전부 착한가격업소 현황 (data.go.kr 3045247 파일) | **불필요** | 이용허락범위 제한 없음 | `place/ingest --job=market-stores` (파일 다운로드, 분기 갱신). 화면 출처: **행정안전부 착한가격업소** |
| 시장 경계·골목·배경 큰길 | OpenStreetMap 한국 파일 (Geofabrik) | 불필요 | **ODbL 1.0** (© OpenStreetMap contributors) | `place/ingest --job=market-osm` (매주 월 KST 05:20). 지도 표시만, 데이터 자체 공개 배포 금지. [ADR-0110](../adr/ADR-0110-market-alley-geometry-osm.md) |
| POI(상가) | 소상공인시장진흥공단 상가(상권)정보 | 필요 | 이용허락범위 제한없음 | `tools/seed/place/normalize_pois.py` |
| 상품·영양 | 식약처 / 한국소비자원 참가격 | 필요 | 제한없음 / KOGL 제1유형 | `tools/seed/products/normalize.py` |
| 관광지 3D 지도: 길과 건물 | OpenStreetMap 한국 파일 (Geofabrik) | 불필요 | **ODbL 1.0** (© OpenStreetMap contributors) | `portal-fe/scripts/tour3d-data/extract.py` · `scripts/diorama/extract.py` (손으로). 고친 데이터는 `/dioramas/tours/*.json` 으로 공개 |
| 관광지 3D 지도: 땅 높이 | Copernicus DEM GLO-30 (AWS 공개 버킷) | 불필요 | Copernicus DEM 라이선스 (출처표시: © DLR, Airbus) | `scripts/diorama/land.py` (손으로) |
| 관광지 3D 지도: 숲·도시·물의 분포 | ESA WorldCover 2021 v200 | 불필요 | **CC BY 4.0** (© ESA WorldCover 2021) | 〃 (처음 쓸 때 필요한 칸만) |
| 관광지 3D 지도: 문화유산의 위치와 건물 설명 | 국가유산청 전국 지정유산 현황 (공공데이터포털 #15034324) | 불필요 | 이용허락범위 제한 없음 | `scripts/diorama/heritage.py` (손으로). 칸 수와 자리를 확인하는 데만 쓰고 원문은 배포하지 않는다. 경도의 소수 자릿수가 짧은 항목은 주소의 좌표라 자리로 쓰지 않는다 |
| 관광지 3D 지도: 현판 글자 | Noto Serif KR (notofonts/noto-cjk) 글자 윤곽 | 불필요 | SIL OFL 1.1 | `scripts/diorama/hanja.json` (손으로) |
| 관광지 3D 지도: 하늘빛·나무 | Poly Haven HDRI·나무 모델(tree_small_02, jacaranda_tree, island_tree_01, pine_tree_01) | 불필요 | CC0 | `scripts/diorama/` (손으로) |
| 관광지 영상 | YouTube Data API v3 | 필요 | Google API 서비스 약관 | `place/ingest --job=links` (매시) |
| 관광지 후기 | 네이버 검색 API(블로그) | 필요 | 네이버 오픈API 이용약관 | 〃 |
| 지도 | 네이버 Maps — Web Dynamic Map (JS v3) | 필요 (`NAVER_MAP_KEY_ID`, 공개·리퍼러 제한) | NCP Maps 이용약관 (타일 저장·재배포 금지) | 브라우저 직접 호출 (§7) |
| 무료 지도 | OpenFreeMap (OpenMapTiles · OpenStreetMap) | **불필요** | **ODbL 1.0** (© OpenStreetMap contributors) · OpenMapTiles CC BY 4.0 | 네이버 지도를 쓸 수 없을 때 브라우저 직접 호출, 지도 위에 출처표시 (§7) |
| 구글 place_id | Google Places API (New) Text Search | 필요 | Google Maps Platform 약관 (**place_id 만 무기한 저장 허용**) | `place/ingest --job=google-places` |
| **주유소·유가** | 한국석유공사 오피넷 (직접) | `OPINET_API_KEY` | **이용허락범위 제한 없음** | `ranking/ingest --job=gas-stations` (매일) |

**출처 표기 의무가 있는 것**: GeoNames(CC BY 4.0), TourAPI(공공누리), 참가격(KOGL 제1유형), 기상청(공공누리 제1유형), 전통시장표준데이터·온누리·상가정보 API(공공누리 제1유형), 에어코리아(공공누리 제3유형 — 변경금지).
화면 하단 또는 관련 페이지에 표기한다 — `place` 화면은 "출처: 한국관광공사 TourAPI",
`rank` 화면의 "출처: 한국석유공사 오피넷"은 **의무가 아니라 선택**이다(오피넷은 이용허락범위
제한 없음) — 그래도 보드 행이 `source_label` 로 들고 다닌다.

### 송신 — 외부로 보내는 것

위 표는 받는 데이터만 싣는다(공개 `/data-sources` 페이지와 1:1). 우리가 밖으로 보내는 것은 여기 둔다.

- **IndexNow** (`api.indexnow.org`) — `place/ingest --job=indexnow`(매일 KST 07:30, `INDEXNOW_ENABLED` 기본 꺼짐).
  보내는 것은 본문이 바뀐 관광지의 공개 상세 URL 과 공개 키(Secret `place-indexnow`, 키 파일로 소유 증명)뿐이다. **개인정보 없음.**

---

## 2. 관광지 — 한국관광공사 TourAPI 4.0

| | |
|---|---|
| 원천 | `apis.data.go.kr/B551011` — `KorService2`(국문) / `EngService2`(영문) |
| 키 | `TOUR_API_KEY` (data.go.kr 활용신청). 클러스터는 Secret `place-ingest-secrets/tour-api-key` |
| 받는 것 | 이름·주소·좌표·이미지·전화·분류·법정동 코드 / 개요(별도 오퍼레이션) |
| 규모 | 59,573건 (ko 44,913 · en 14,660), 5개 분류 × 2개 언어 |

**국문과 영문은 contentId 체계가 달라 별도 레코드**다. 같은 장소라도 id 가 다르다
(경복궁 ko 126508 / en 264337). 그래서 hreflang 을 걸지 않는다.

**구 코드는 폐기 중이다.** `areaBasedList2` 를 areaCode 없이 부르면 응답의 `areacode`·`cat1~3`
이 100% 빈 문자열로 온다. 발급 화면에서도 `areaCode2`/`categoryCode2` 는 "미사용(삭제예정)".
**신체계(`lclsSystm1~3`, `lDongRegnCd`, `lDongSignguCd`)가 원본**이고 구 코드는 파생이다.

지역을 지정해 순회하면 areaCode 자체가 없는 레코드 **43%** 를 통째로 놓친다 — 무지정 페이징으로
전량을 받는다.

**세종은 법정동 코드가 5자리로 온다** (`lDongRegnCd`=`lDongSignguCd`=`36110`). 시도 행이 없는
단층제라 그렇다. 그대로 저장하면 시도 코드 `36` 과 조인이 안 돼 `sync_tour._ldong` 이 2/3 으로 쪼갠다.

**일일 한도는 (서비스 × 오퍼레이션)별로 따로다** — `KorService2`가 429여도 `EngService2`는
살아 있고, `areaBasedList2`도 `detailCommon2`와 별도 한도다.

**한도는 계정 등급이 정한다 — 포털 화면의 숫자가 아니라.** 개발계정일 때는 상세기능별
100,000 이라 적혀 있어도 실제로는 하루 약 1,000건이었다(`detailIntro2` 예산을 5,000 으로 올리니
999건 뒤로 전부 `429`, 2026-09-08 실측). **운영계정 승인(2026-09-11) 뒤로는 그 벽이 없다** —
하루 2,198콜을 429 없이 넘겼다(2026-09-13 실측, 국문). 화면 값과 실제가 등급에 따라 갈리므로
어느 쪽도 상수로 박을 수 없고, `place/ingest/src/quota.py` 가 `DATA_GO_KR` 을 관측만 하는 이유가
그것이다.

**이제 수집 속도를 정하는 것은 원천 한도가 아니라 Job 의 실행 시간이다.** 무료 단일 노드라
`activeDeadlineSeconds`(1시간) 안에 끝나야 하고, 건당 소요(요청 약 0.14초 + `REQUEST_GAP_SEC`)가
한 회차 분량을 정한다. 예산을 더 올리려면 시간 제한부터 같이 올려야 한다.

**분류 코드표는 이름을 준다.** `attractions` 는 `lclsSystm1~3` 을 코드로만 갖고 있어
필터 이름도, 질의의 「자연」이 어느 코드인지도 이을 수 없다. `lclsSystmCode2` 가 그 이름을 주고,
**같은 코드에 국문·영문 이름을 짝으로** 주므로 한영 동의어가 손으로 쓰지 않고 나온다
(`NA02 자연경관(하천‧해양) ↔ Natural Scenery (Rivers/Marine)`).
**깊이를 코드 길이로 유도하면 안 된다** — 대부분 2/4/8 자지만 `C01`(추천코스) 계열만 3/5/9 자다(13건).

**긴 값 하나가 배치를 통째로 죽인다.** `info_center` 만 `VARCHAR(255)` 였고, TourAPI `infocenter` 는
안내소가 여럿이면 줄바꿈으로 이어 붙여 온다. 255자를 넘는 값 하나에 `Data too long` 이 나면서
2,000건 배치가 롤백돼 그날 적재가 999건에서 멈췄다(V15 에서 TEXT 로 넓혔다).
**원천 문자열 컬럼은 형제 필드와 같은 너비여야 한다** — 하나만 좁으면 그게 배치의 상한이 된다.

**반려동물은 `detailIntro2` 로 오지 않는다.** 그쪽 `chkpet` 은 국문 44,924건 중 3건뿐이고,
원천이 이 축을 `detailPetTour2` 로 옮겼다. 그쪽은 **contentId 없이 목록으로** 9,691건을 준다 —
건당 1콜이 아니라 100건 페이징이라 약 100콜이면 전량이다.

**축제·숙박·여행코스는 별도 오퍼레이션으로 받는다** (ADR-0104, CronJob `place-ingest-tour-sync` · `--job=tour-portal-sync`, 매일 KST 03:10).
- 규모(2026-10-02 첫 적재): 행사 국 897 · 영 262, 숙박 국 2,925 · 영 207, 코스 1,000 — 합 5,291행. 하루 약 56콜(100행 쪽), 한 회차 41초.
  원천 건수와의 차이는 숙박 국 65(숙박 아닌 유형) · 영 4, 코스 68(좌표 없음)이다. 행사 문의처가 최대 123자라 `tel` 을 300자로 넓혔다(V24).
- 행사 `searchFestival2` 의 `eventStartDate` 는 이름과 달리 **「종료일 ≥ 값」** 으로 거른다. 그래서 오늘 − 365일을 주면
  진행 중·예정 행사와 지난 1년 안에 끝난 행사가 함께 온다(국 897 · 영 262건, 2026-10-02). 목록 행에 `eventstartdate`·
  `eventenddate`·`progresstype`·`festivaltype` 네 필드가 더 있고, 날짜는 `yyyyMMdd` 라 수집기가 ISO 로 바꿔 싣는다.
- 숙박 `searchStay2` 목록에는 **숙박이 아닌 유형이 섞여 온다**(국문 2,990건 중 관광지 61 · 레포츠 3 · 문화시설 1,
  영문에는 contentid 가 빈 행). 유형 32·80 만 싣고 나머지는 건수만 로그에 남긴다.
- 여행코스는 영문 서비스에 없다. 국문 1,068건 중 1,016건에 법정동 코드가 없어 지역 허브에 안 잡힌다(원천 그대로 둔다).
- **좌표가 없는 행은 싣지 않는다** — §0 ① 의 예외다. 지도·거리·근처 계산이 전부 좌표를 전제로 하고 모델이 좌표를
  필수로 갖는다. 대신 유형·언어마다 「좌표 제외 n건」을 로그에 남겨, 원천 건수와 적재 건수의 차이를 설명할 수 있게 한다.
- 공공누리 유형은 **행마다 다르다**(`cpyrhtDivCd`, 표본은 `Type3` = 출처표시·변경금지). 목록 행 원문(`list_raw`)에
  그대로 남는다.

**무장애 여행·웰니스관광은 관광지 행이 아니라 별도 표로 붙는다** (2단계, CronJob `place-ingest-attraction-attrs` · `--job=attraction-attrs`, 매일 KST 02:40).
설계·실측: `docs/specs/2026-10-02-place-tour-portal-expansion/implementation/phase2-design.md` §2.3 · §2.8.
- 원천: `apis.data.go.kr/B551011/KorWithService2` · `/B551011/WellnessTursmService`. 키는 TourAPI 와 같은 `TOUR_API_KEY` 이고
  한도는 API(오퍼레이션) 하나당 하루 1,000 으로 잡는다. 이용허락범위는 둘 다 「제한 없음」이다(출처 의무 없음, 화면은 출처 줄에 원천 이름을 함께 단다).
- 무장애 목록 `areaBasedList2` 는 `numOfRows=10000` 한 콜에 9,630 전량이고 9,623 이 국문 contentId 와 같다(영문 0, 2026-10-02).
  상세 `detailWithTour2` 는 관광지당 1콜·29키 자유 문장이라 하루 899건씩 받는다 — 전량 백필 약 11일, 그 뒤는 목록 `modifiedtime` 이 바뀐 곳만.
- 웰니스 `areaBasedList` 는 언어(`langDivCd` KOR·ENG)마다 한 콜 — 국 170 중 168 · 영 92 전부가 기존 contentId 다. 언어마다 받은 목록으로 통째로 바꾼다.
- **의료관광 계열 테마(`EX0508xx`, 「기타의료관광」)는 적재·노출하지 않는다** — 규제 업권(의료)은 노출 대상이 아니다(의료법 27조).
  수집기가 걸러 「의료관광 제외 n건」만 로그에 남기고, 통째 교체라 이미 적재된 그 태그도 다음 회차에 빠진다.
- 저장: `attraction_barrier_free`(목록 행 · 상세 응답 원문 JSON + 파생 긍정 코드 `flags` · 규칙 판 `flags_rule_ver`) ·
  `attraction_wellness`(목록 행 원문 + 테마 코드). **관광지 bulk upsert(전체 동기화) 경로 밖이라 다른 잡의 왕복이 지우지 않는다** (§0 ③).
- 파생 코드는 긍정 값만이다 — 빈 값·「없음」「없으」「불가」「미설치」가 든 값은 코드가 없다. 목록 필터로는 라벨 정밀도 95% 이상인
  휠체어·엘리베이터·장애인 화장실만 연다(표본 100건 손 확인: `implementation/phase2-barrierfree-labels.md`).
- 서빙: 06:30 재색인이 `/internal/attractions/extras/lookup` 으로 읽어 색인 문서(`barrierFree` · `barrierFreeDetail` · `wellnessTheme` ·
  `wellnessThemeName`)에 싣는다. 화면은 place DB 를 읽지 않는다(ADR-0071 §10).

**관광지 집중률(앞 30일 예측)은 이름 매칭으로 관광지에 붙어 별도 표에 쌓이고, 재색인이 색인 문서로 옮긴다** (2단계, CronJob `place-ingest-congestion` · `--job=congestion`, 매일 KST 02:00).
설계·실측: `docs/specs/2026-10-02-place-tour-portal-expansion/implementation/phase2-design.md` §2.1 · `implementation/phase2-congestion-match.md`.
- 원천: `apis.data.go.kr/B551011/TatsCnctrRateService/tatsCnctrRatedList`. 키는 `TOUR_API_KEY`, 한도는 하루 1,000, 이용허락범위 「제한 없음」
  (화면은 「출처: 한국관광공사 빅데이터 서비스(관광지 집중률 예측)」를 단다). 행은 (관광지 이름 × 예측일)이고 키는 7개(`areaCd`·`areaNm`·`signguCd`·`signguNm`·`tAtsNm`·`baseYmd`·`cnctrRate`).
- **시군구를 주지 않으면 0건**이라 `areaCd`+`signguCd` 로 시군구마다 1콜이다(`numOfRows=10000` — 가장 큰 제주시 7,320행도 한 콜).
  **광주·전남은 통합 코드 12xxx 와 옛 29·46 코드 모두 0건이다**(2026-10-02, 여수·순천·목포·광주 동구 각 두 체계). 잡은 0건 시군구 목록을 로그에 남긴다.
- contentId 가 없어 **이름 + 법정동 시군구**로 같은 시군구 국문 행에 잇는다(`place/ingest/src/name_match.py`, 연관 관광지와 공용) — 정확 → 정규화(괄호 안·공백·구두점 제거) → 포함(짧은 쪽 3자 이상).
  단계마다 후보가 둘 이상이면 잇지 않는다. 실측 376곳: 정확 284 · 정규화 22 · 포함 21 · 모호 5 · 못 맞춤 44. **화면(색인)에는 정확·정규화만 싣는다** — 포함 매칭 표본 손 확인(2026-10-06, 각 25쌍 두 번)에서 집중률은 20/25 · 22/25 라 열지 않는다(Q-P2-MATCH).
  연관 관광지 **출발**은 49/50 이라 포함까지 싣되, 우리 행이 음식점·숙박·캠핑 시설이면 뺀다(`AttractionRelated.containsStartAllowed`). 연관 **대상**은 표본이 없어 정확·정규화만.
- 저장(V28): `attraction_congestion` — (시군구, 원천 이름)당 한 행에 원천 30행 원문 JSON(`rates_raw`) + 파생(예측일 범위 · 이은 관광지 id · 매칭 방법). 못 이은 이름도 저장한다.
  수집기가 받은 시군구의 행을 통째로 바꾸고(새 예측이 옛 예측을 대체), 0건·실패 시군구는 건드리지 않는다. 관광지 bulk upsert 경로 밖이다(§0 ③).
- 서빙: 06:30 재색인이 `/internal/attractions/extras/lookup` 으로 읽어 색인 문서 `congestion`(날짜·값 배열, 색인하지 않는 객체)에 싣는다.
  화면이 오늘 이후 날짜만 「혼잡 예측」으로 그린다. 서버 렌더 본문에는 넣지 않는다.

**고캠핑 캠핑장은 자기 번호 체계를 가진 첫 원천이다** (ADR-0104 Q-P2-KEY, CronJob `place-ingest-gocamping`).
- 관광지 자연키가 `(source, content_id, lang)` 이다(V32). TourAPI 보강 잡·반려동물 잡은 `source=TOURAPI` 행만 고른다 — 다른 원천 번호로 `detailCommon2` 를 부르면 엉뚱한 콘텐츠가 붙는다.
- 원문 81키(2026-10-07 응답 기준)는 `gocamping_site.item_raw` 에 그대로. 우리 TourAPI 캠핑장(신분류 야영장 `AC05`)과 **300m 안 + 이름 겹침**(공백·기호 뺀 앞 4자 같음 또는 포함)이면 같은 곳이라 `matched_attraction_id` 만 남기고, 아니면 `source=GOCAMPING` · 분류 `stay` 관광지 행을 만든다.
  2026-10-07 실측: 3,113곳 중 겹침 701(우리 행 692) · 새 행 2,402 · 좌표 없음 10.
- 원천은 시도·시군구 **이름**만 준다(「강원도」처럼 우리 이름과 다르다). 법정동 코드는 5km 안 가장 가까운 우리 관광지에서 빌린다(새 행 2,396/2,402).
- 개요는 원천 `intro`, 비면 `lineIntro`(파생). 예약 URL 은 화면에 그리지 않는다(ADR-0104 결정 6).

**연관 관광지(「여기 온 사람들이 함께 간 곳」)는 이름 매칭으로 출발·대상 관광지에 붙어 별도 표에 쌓이고, 재색인이 관광지로 이어진 대상만 색인 문서로 옮긴다** (2단계, CronJob `place-ingest-related` · `--job=related`, 매월 KST 3~28일 02:20).
설계·실측: `docs/specs/2026-10-02-place-tour-portal-expansion/implementation/phase2-design.md` §2.2 · `implementation/phase2-related-match.md`.
- 원천: `apis.data.go.kr/B551011/TarRlteTarService1/areaBasedList1`. 키는 `TOUR_API_KEY`, 한도는 하루 1,000, 이용허락범위 「제한 없음」
  (상세 출처 줄에 「빅데이터 서비스(연관 관광지)」를 더한다). 행은 (출발 관광지 × 연관 대상)이고 출발당 최대 50, 키는 17개
  (`baseYm`·`areaCd`·`areaNm`·`signguCd`·`signguNm`·`tAtsCd`·`tAtsNm`·`rlteTatsCd`·`rlteTatsNm`·`rlteRegnCd`·`rlteRegnNm`·`rlteSignguCd`·`rlteSignguNm`·`rlteCtgryLclsNm`·`rlteCtgryMclsNm`·`rlteCtgrySclsNm`·`rlteRank`).
  식별자 `tAtsCd`·`rlteTatsCd` 는 32자 해시라 contentId 와 이어지지 않는다.
- **시군구를 주지 않으면 0건**이라 `baseYm`+`areaCd`+`signguCd` 로 시군구마다 1콜이다(`numOfRows=10000` — 제주시 5,786행도 한 콜).
  **전달 자료의 공개일을 모른다**(Q-P2-RELATED-LAG): 2026-10-02 · 10-06 KST 에 `202609` 는 0건, `202608` 은 있었다. 그래서 매달 3~28일 매일 돌며
  이미 받은 달이면 호출하지 않고, 공개 전이면 지난달 행이 있던 시군구 하나만 묻는다. 28일까지 안 나오면 Job 이 실패한다.
- 매칭은 집중률과 같은 `name_match` — 출발은 자기 시군구, 대상은 **대상 시군구**의 국문 행. 실측(종로·제주시·해운대 202608, 7,869행):
  출발 236 중 정확 134 · 정규화까지 176(같은 이름 행이 둘인 모호 2 포함 시 178) · 대상 관광지 867 중 정확·정규화 434(모호 포함 448) · 음식 270/1,494 · 숙박 121/503.
  **화면(색인)에는 정확·정규화로 이은 출발의, 우리 관광지 행(상세 페이지가 있는 것)으로 정확·정규화로 이어진 대상만** 싣는다(place `NameMatch.SERVED`, 집중률과 같은 기준).
  원천 분류는 보지 않는다 — 음식·숙박 대상도 우리 음식점·숙박 행으로 이어지면 내고, 화면이 원천 소분류로 그것을 밝힌다.
- 저장(V29): `attraction_related` — (시군구, 출발)당 한 행에 원천 행 원문 JSON(`related_raw`) + 파생(출발 매칭 · 대상별 매칭 `targets`). 못 이은 출발·대상도 저장한다.
  수집기가 받은 시군구의 행을 그 달로 통째로 바꾸고(최신 달만), 0건·실패 시군구는 건드리지 않는다. 더 옛 달로는 바꾸지 않는다. 관광지 bulk upsert 경로 밖이다(§0 ③).
- 서빙: 06:30 재색인이 `/internal/attractions/extras/lookup` 으로 읽어 색인 문서 `relatedPlaces`(순위·id·지금 제목·시도·원천 소분류, 색인하지 않는 객체, 최대 6)에 싣는다.
  자기 자신·출발과 같은 이름·비활성 문서는 뺀다. 상세 화면과 서버 렌더 본문이 같은 목록을 그린다(「비슷한 곳」과 별개 절).
- **동명 관광지의 검색 순서**도 이 표에서 나온다: 어떤 관광지가 다른 출발의 대상 목록에 오른 횟수를 재색인이 `/internal/attractions/related/co-visits` 로 읽어
  색인 문서 `coVisitCount` 에 싣고, 검색 첫 장과 자동완성이 **이름이 같은 곳끼리만** 그 순서로 놓는다(search `AttractionCoVisit`, 하한 10회).
  원천이 차량 이동 기록이라 경복궁·서울 남산공원처럼 걸어서 가는 도심 명소는 횟수가 비어 있다 — 유튜브 조회 합이 100만 이상인데 하한 미만이면 「모름」으로 두어 자리를 지킨다.
  실측(202611, 동명 묶음 중 10회 이상이 있는 검색어): 첫 줄이 32곳에서 바뀐다(법주사 군위→보은 · 송광사 완주→순천 · 태종대 횡성→부산).

**지역 방문자 수는 지역 단위 값이라 관광지 색인이 아니라 place 레디스 캐시 경로로 나간다** (2단계, CronJob `place-ingest-visitors` · `--job=visitors`, 매일 KST 02:30).
설계·실측: `docs/specs/2026-10-02-place-tour-portal-expansion/implementation/phase2-design.md` §2.9 · §4.
- 원천: `apis.data.go.kr/B551011/DataLabService`. 키는 `TOUR_API_KEY`, 한도는 하루 1,000, 이용허락범위 「제한 없음」(화면은 「출처: 한국관광공사 빅데이터 서비스」를 단다).
- 기초는 시군구 269 × 현지인·외지인·외국인 = 하루 807행, 광역은 시도 16 × 3 = 48행이다. **시군구 코드 269개가 `administrative_regions` 시군구 269개와 전부 같다**(2026-10-02).
  광역은 2026-08-18 까지 옛 광주(29)·전남(46) 코드 행이 하루 한 행씩 더 온다 — 원천 전부 적재라 저장하고, 허브는 그 코드를 묻지 않는다.
- **공개 지연 30일** — 2026-10-02 18시에 받은 가장 최근 날이 2026-09-02 였다. 잡은 매일 D-37 ~ D-28 열흘 창을 기초·광역 한 콜씩(기초 열흘 8,070행 < 쪽 10,000) 받는다.
  한 날을 여러 번 다시 받으므로 하루이틀 실패해도 메워진다. 창 안에 공개된 날이 없으면 exit 1(지연이 창보다 길어졌다는 신호), 로그에 회차마다 가장 최근 날과 지연 일수를 남긴다.
- 저장: `region_visitor_daily` — 키 (수준, 지역, 날짜, 구분) upsert 라 다시 받아도 행이 늘지 않는다. 연 약 31만 행. 원천 8키 전부 컬럼이고,
  `touNum` 은 원천이 부동소수 표기(`24814.549999999996`, 소수 10~14자리가 절반)로 주므로 **원문 문자열(`tou_num`)과 합산용 파생값(`tou_num_value`, 소수 셋째 자리)** 을 따로 둔다.
- 서빙: `GET /api/places/administrative-regions/{code}/visitors` → 레디스 `placeRegionVisitors::{code}`(TTL 26시간). 수집기가 `PUT /internal/regions/visitors` 로 보내면
  place 가 저장한 뒤 받은 지역의 키를 다시 계산해 덮는다(write-through). 다 받은 달만 월 합계로 낸다(공개 지연 때문에 최근 달은 늘 일부라서). 지역 프리렌더 본문에는 넣지 않는다.
- 시도 순위(「타지 방문자가 많은 시군구」): `GET /api/places/administrative-regions/{sidoCode}/visitor-ranking` → 레디스 `placeRegionVisitorRanking::{sido}`(TTL 26시간,
  같은 PUT 이 받은 행의 시도 키를 덮는다). 값은 마지막 **다 받은 달**(시도 안 모든 시군구가 그 달 모든 날을 세 구분 다 받은 달)의 외지인+외국인 합, 상위 10.
  대상 시군구는 `administrative_regions` 의 그 시도 자식이다 — 시군구 행도 2026-06-30 까지 옛 광주(29, 5개)·전남(46, 22개) 코드로 왔고, 인천은 원천 시군구 14개 중 목록에 없는 3개가 있다(2026-10-11). 그 행은 순위에 넣지 않는다.
  시군구가 3개 미만인 시도(세종·제주)는 빈 결과다.
- 원천의 방문자 정의(data.go.kr 15101972 상세 설명, 2026-10-11 읽음):

  > ‘방문자’는 거주, 통근, 통학 등의 일상생활권을 벗어나 관광 등의 목적으로 한 장소에 일정시간 머문 사람으로, 정확한 방문목적을 알 수 없는 데이터 특성상의 한계로 ‘관광객’과 동일하게 정의되지 않습니다. 또한 방문자 수는 일자별 순방문자 수로서, 특정 방문자가 2박 3일간 한 지역을 방문했을 경우 3명으로

  통근·통학은 정의상 빠지므로 근거 줄에 「통근 포함」을 붙이지 않는다. 다만 일상생활권 판정도 이동통신 자료로 한 **추정**이다 — 서울 상위가 강남·서초(업무지구)인 것은 업무 방문이 섞일 수 있음을 보여 준다.
  월 값은 일자별 순방문자의 합이라 실제 사람 수보다 크다. 화면은 수치 앞에 「약」을 붙이고 「기준 보기」에 이 정의를 적는다.

**날씨(기상청 단기·중기예보)는 시군구 단위 값이라 관광지 색인이 아니라 place 레디스 캐시 경로로 나간다** (2단계, CronJob `place-ingest-weather-short` · `place-ingest-weather-mid`).
설계·실측: `docs/specs/2026-10-02-place-tour-portal-expansion/implementation/phase2-design.md` §2.4 · §4.
- 원천: `apis.data.go.kr/1360000/VilageFcstInfoService_2.0` · `/1360000/MidFcstInfoService`. 키는 `TOUR_API_KEY`(같은 계정 키), 한도는 API 하나당 하루 1,000 으로 잡는다
  (포털 표기 10,000 — 화면 값과 실제가 갈린 전례가 있어 확인 전까지 1,000). **이용허락 공공누리 제1유형** — 화면은 날씨 절 안에
  「출처: 기상청 단기예보·중기예보」와 발표 시각을 단다.
- 단위: 관광지 좌표 그대로면 고유 격자 3,671 이라 한 회차가 한도를 넘는다. 시군구 대표점(`administrative_regions` 좌표 = 그 시군구 관광지 좌표 평균)
  269 중 좌표 있는 267 → 격자 243(2026-10-02). 부천시·안산시 행은 좌표가 없다(자치구 행이 따로 있다). 격자 변환은 기상청 활용가이드 식이고
  같은 자료의 격자_위경도 표(2607) 1·2단계 274행 중 270행과 같다(다른 4행은 표 자신의 좌표·격자가 어긋난 행). 화면 제목은 「종로구 날씨」처럼 단위를 밝힌다.
- 중기 구역: 육상 권역 10 은 활용가이드 표, 기온 regId 는 첨부 구역코드표의 도시(C) 코드 중 남한 176. 시군구 → 기온 regId 는 이름 일치(같은 권역 안) 193 ·
  광역시 자치구 → 그 도시 70 · 광역시 소속 군 → 그 광역시 4(기장군 → 부산, 달성군 → 대구, 옹진군 → 인천, 울주군 → 울산) · 같은 권역 최근접 도시 0
  (규칙은 남겨 둔다 — 새 시군구가 앞 세 단계에 안 걸리면 쓴다). 육상 권역은 기온 regId 앞자리가 정한다.
- **단기 17시 발표는 격자 하나에 1,052행**이다(05시 발표는 907행) — 쪽 크기를 1,500 으로 둬 격자당 한 콜이다(1,000 이면 두 콜).
- 발표: 단기는 05시·17시(예보 기간이 가장 긴 둘), 중기는 06시(18시 발표는 4일 뒤 값이 없다). 새 발표본이 옛 발표본을 바꾸고, 늦게 도착한 옛 발표본은 덮지 않는다.
- 저장(V27): `weather_sigungu_grid`(시군구 → 격자 · 육상 · 기온 · 매핑 근거) · `weather_short_forecast`(격자당 발표본 하나, item 전부 원문 JSON) ·
  `weather_mid_region`(구역코드표) · `weather_mid_forecast`((구역, 종류)당 발표본 하나, 항목 원문 JSON). 화면의 일별 값(최저·최고·오전/오후 하늘·강수확률)은 원문에서 읽을 때 만든다.
- 서빙: `GET /api/places/weather?sigungu=` → 레디스 `placeWeather::{시군구}`(TTL 13시간). 수집기가 `PUT /internal/weather/short`·`/mid` 로 보내면 place 가 저장한 뒤
  받은 격자·구역을 쓰는 시군구의 키를 다시 만들어 덮는다(write-through). 단기는 발표 24시간, 중기는 30시간이 지나면 응답에서 그 날들을 빼고(읽는 시각 기준),
  남는 날이 없으면 화면이 절을 숨긴다. 검색 색인·서버 렌더 본문에는 넣지 않는다.

**대기(에어코리아 실시간 측정)는 매시 바뀌는 측정소 값이라 관광지 색인이 아니라 place 레디스 캐시 경로로 나간다** (2단계, CronJob `place-ingest-air` · `place-ingest-air-stations`).
설계·실측: `docs/specs/2026-10-02-place-tour-portal-expansion/implementation/phase2-design.md` §2.5 · §4.
- 원천: `apis.data.go.kr/B552584/ArpltnInforInqireSvc` · `/B552584/MsrstnInfoInqireSvc`. 키는 `TOUR_API_KEY`(같은 계정 키), 실시간 측정 한도는 하루 500.
  **이용허락 공공누리 제3유형(출처표시 · 변경금지)** — 측정소 하나의 값·등급을 원천 문자열 그대로 내고, 여러 측정소를 평균한 값을 만들지 않는다.
  화면은 「출처: 한국환경공단 에어코리아 — 실시간 측정값으로 확정 전 자료」와 측정소 이름 · 측정 시각을 단다.
- 응답 모양: `response.body.items` 가 `{"item": [...]}` 가 아니라 **행 배열 그 자체**다(`datagokr.items` 가 둘 다 읽는다). 결과코드 정상은 `00`.
  원천 시간 초과(`SERVICETIMEOUT_ERROR` 05 · HTTP 504)가 잦아 그 자리에서 두 번까지 다시 부르고(도중에 끊긴 JSON 도 같다), 다시 부른 것도 호출 예산에서 뺀다.
- 측정: `sidoName=전국` 한 콜에 672곳(2026-10-02 22:04 — 21시 612 · 22시 54 · 측정 없음 6). 측정 시각이 섞이므로 측정소마다 자기 `dataTime` 을 저장하고,
  자정은 원천이 그날 `24:00` 으로 준다(다음 날 00:00 으로 읽는다). Flag(이 응답에서 PM10 통신장애 14 · PM2.5 24)가 있으면 값이 「-」라 화면은 값 대신 원천 표시를 그린다.
- 측정소 좌표: **필드 이름과 반대로 `dmX` 가 위도, `dmY` 가 경도**다(서울 중구 37.564639 / 126.975961). 수집기가 한반도 범위(위도 33~39 · 경도 124~132)로
  검사해 바뀐 순서를 잡는다 — 하나도 안 남으면 보내지 않고 잡이 실패한다. 측정소 이름은 전국 672곳이 겹치지 않아 저장 키로 쓴다(겹치면 수집기가 멈춘다).
- 단위: 시군구마다 **측정소 후보** = 그 시군구 관광지 각각의 최근접 측정소 ∪ 대표점의 최근접 측정소(주 1회 다시 계산). 화면이 후보 가운데 그 관광지에서
  가장 가까운 측정소를 고르므로 전국 최근접과 같다. 관광지 → 최근접 측정소 거리(운영 국문 48,725곳): 중앙값 2.2km · 90% 11.1km · 20km 초과 1.7% —
  20km 를 넘으면 절을 숨긴다. 대표점 하나에 측정소 하나만 이으면 중앙값 5.1km · 20km 초과 8.2% 였다. 후보는 시군구당 중앙값 6 · 최대 21곳.
- 저장(V30): `air_station`(측정소 좌표 파생 + 목록 행 원문) · `air_measurement`(측정소마다 최신 측정 원문 한 행, 측정 시각이 같거나 새로울 때만 덮고 측정 없는 회차는 덮지 않는다) ·
  `air_station_sigungu`(시군구 → 측정소 후보, 받은 시군구는 통째로 교체).
- 서빙: `GET /api/places/air?sigungu=` → 레디스 `placeAir::{시군구}`(TTL 2시간). 수집기가 `PUT /internal/air/measurements` · `/stations` 로 보내면 place 가 저장한 뒤
  그 측정소를 후보로 갖는 시군구의 키를 다시 만들어 덮는다(write-through). 측정 3시간이 지난 측정소는 응답에서 측정을 뺀다(읽는 시각 기준).
  검색 색인·서버 렌더 본문에는 넣지 않는다.

**역·정류장(도시철도 역사정보 · 전국 버스정류장 위치정보)은 관광지마다 가까운 역·정류장을 미리 계산해 색인으로 나간다** (CronJob `place-ingest-transit-stops`).
설계·실측: `docs/specs/2026-10-10-place-visits-and-access/` SR-5 · SR-6, `verifications/tg0-measurements.md` · `source-sample.md`.
- 원천 ① 철도: `https://data.kric.go.kr/rips/dataset/download.file?type=filedata&id=32&operation=1` — 파일 이름 `전체_도시철도역사정보_20260630.xlsx`(1,099행 · 15열, 2026-10-11).
  data.go.kr 15013205 페이지의 「제공형태」가 이 KRIC 상세(`rips/M_01_01/detail.do?id=32`)를 가리키고, data.go.kr 에 걸린 파일(20241231, 1,073행)보다 새것이라 KRIC 주소로 받는다.
  주소에 파일 이름이 없어 갱신 뒤에도 같을 가능성이 높다. 갱신 주기는 data.go.kr 표기(연간, 다음 2026-12-20)를 따른다 — KRIC 상세의 「차기등록예정일 2031-12-19」와 어긋난다.
- 원천 ② 버스: `https://www.data.go.kr/cmm/cmm/fileDownload.do?atchFileId=FILE_000000003558143&fileDetailSn=1&insertDataPrcus=N` —
  `2025정류장현황(EUCKR)_20251209.csv`(227,065행 · 9열, **CP949**). 첨부 파일 id 가 든 주소라 원천 갱신(연 1회, 다음 2026-10-30) 때 바뀔 수 있다 —
  그러면 CronJob env `TRANSIT_BUS_FILE_URL` 한 줄을 고친다. 포털 표기 행 수(206,022)와 실제가 다르다.
- 키·로그인 없음. **이용허락범위 제한 없음** — 의무는 아니지만 화면 출처를 단다: 「국가철도공단 도시철도 역사정보(기준일)」「국토교통부 전국 버스정류장 위치정보(수집일)」.
- **빠진 범위**: 일반철도(KTX·무궁화) 역은 이 원천에 없다(공개 좌표 원천 미확인). 버스 원천은 **BIS 연계 지자체만** 담는다 — 원천 도시명을 시군구로 이어
  시군구로 이어진 정류장이 100개 미만이면 「연계 지역 밖」이고, 화면은 「주변에 정류장 없음」 대신 「이 지역은 버스정류장 위치 자료가 없습니다」를 낸다.
  2026-10-11 원천으로 미연계 20곳(원천 도시가 없는 보성·화순·강진·계룡·화천·고성(강원) + 100개 미만 강릉 20 · 속초 53 · 동해 4 · 군위 56 등 14).
  100 은 분포의 빈틈(100 미만 최댓값 63 · 그다음 116 울릉군)에 둔 값이다. 원천 도시를 하나라도 시군구로 못 이으면 잡이 실패한다(옛 이름 대응표는 수집기 상수).
- 좌표: 둘 다 **WGS84** 위도·경도 순(철도는 운영 관광지 「○○역점」과 3~12m, 같은 역 이름 버스정류장과 중앙값 72m — 변환하지 않는다).
  위도 33–39 · 경도 124–132 밖이거나 뒤바뀐 행은 `valid_coord=false` 로 저장하고 계산에서 뺀다(버스 12행 — 뒤바뀜 6 · 위도=경도 1 · 빈 값 5).
- 원천 모양: 철도 「데이터기준일자」가 ISO · 엑셀 일련번호(1899-12-30 기준 일수) · 빈 값 세 모양이다 — 원문 칸은 그대로 두고 파생 `base_date` 에 날짜를 두며
  빈 값은 파일의 최빈 기준일로 채운다. 철도 「역번호」는 같은 역의 노선별 행이 공유해 키가 아니다(1,099행에 고유 907) — 자연 키는
  (역번호, 노선번호, 역사명, 노선명)이고 그래도 겹치는 1행(주안역 경인선, 기준일만 다름)은 기준일이 늦은 행 하나만 남긴다. 버스 자연 키는 (도시코드, 정류장번호).
  「역사명」은 323개가 「역」으로 끝난다(「서울역」) — 화면이 「역」을 붙이기 전에 끝을 본다.
- 받기 거부(이전 회차 유지, 잡 실패): https 아님 · 실측 크기 × 3 초과 · 헤더가 원천 원문과 다름(빠짐·늘어남) · 0행 · 무효 좌표 5% 초과 · 행 수가 이전 활성 회차보다 ±20% 넘게 변함.
- 저장(V35): `transit_rail_station` · `transit_bus_stop`(원천 칸 전부 원문 + 파생 좌표·검사값·날짜, 적재 회차 id) · `transit_source_run`(원천마다 활성 회차) ·
  `transit_bus_coverage`(시군구 연계 판정) · `attraction_access`(관광지 → 역 2곳(직선 2,000m 안) · 정류장 2곳(500m 안), 원천 자연 키와 이름·노선 사본).
  원천 교체는 회차 단위다 — 2,000행 묶음을 새 회차로 쌓고 활성화 한 번으로 바꾼 뒤 옛 회차를 지운다. 같은 이름(끝 「역」 뗌) 역의 노선별 행은 500m 안이면
  한 역으로 묶고 노선을 「1·4호선」처럼 합친다(같은 이름 행 사이 거리는 394m 이하 아니면 2km 이상으로 갈린다). 같은 이름 정류장(길 건너 쌍)은 가까운 하나만.
  직선거리는 하버사인이고 **도보 시간은 만들지 않는다**(길 경로 자료가 없다).
- 서빙: 재색인이 `/internal/attractions/extras/lookup` 의 `access` 로 받아 색인 문서 `access`(줄 + `busCovered`, 색인하지 않는 객체)에 싣는다(사용자 요청 경로에 외부 호출 없음).
  줄이 없고 연계 지역이면 싣지 않는다. 원천 표는 화면이 읽지 않는다. 상세 「가까운 역·정류장」 절(행동 줄 바로 아래)과 서버 렌더 본문이 같은 줄을 낸다 —
  「서울역 (1·4호선) · 직선거리 999m」, 1,000m 부터 「1.0km」. 두 쪽 문구는 골든 `search/app/src/test/resources/render/access-golden.json` 으로 대조한다.

> 원천 raw 응답은 레포에 커밋하지 않는다. 정규화 산출물만 적재한다.
> 예외: 테스트 픽스처와 스펙 표본(`place/ingest/tests/fixtures/sample-*.json`, `place/ingest/tests/fixtures/phase2-*.json`,
> `docs/specs/2026-10-02-place-tour-portal-expansion/implementation/sample-*.json`)은 응답 **몇 행**을 둔다
> (무장애는 라벨 정밀도를 재려고 목록 100행 · 상세 100건을, 집중률은 이름 매칭 수치를 재려고 세 시군구의 원천 이름 376개 · 해운대구 원천 570행 · 같은 시군구 국문 제목 2,446을, 연관 관광지는 같은 이유로 세 시군구의 출발 236 · 대상 2,864(이름·대분류) · 해운대구 원천 607행 · 대상 43개 시군구 국문 제목 중 원천 이름과 관계있는 2,610을, 방문자는 시군구 코드 269개를 대조하려고 기초 한 날의 현지인 269행을, 날씨는 행 수·쪽 크기를 재려고 한 격자의 단기 발표 둘 전량(907 · 1,052행)과 기상청 격자표 1·2단계 274행을, 대기는 전국 한 응답이 672행인지와 측정 시각이 섞이는 모양·좌표 순서를 재려고 측정 · 측정소 응답 각 672행 전량과 측정소 후보 검사용 운영 관광지 좌표 1,914개(네 시군구)를, 역·정류장은 헤더·기준일 세 모양·자연 키 겹침·무효 좌표를 재려고 철도 13행 · 버스 8행과 버스 원천 도시별 행 수 160줄 · 운영 시군구 269행(`transit-stops.json`)을 둔다) — 수집기가 실제 응답 모양을 다루는지는 지어낸 값으로 검사할 수 없어서다. 키·요청 URL 은 지우고
> 휴대전화 번호는 가린다(검사: 키 모양 문자열 grep, tasks 1.10).

---

## 3. 행정구역 — 행정안전부 법정동코드

| | |
|---|---|
| 원천 | <https://www.code.go.kr/stdcode/regCodeL.do> — 행정표준코드관리시스템 |
| 키 | **불필요** (로그인도 불필요) |
| 라이선스 | 공공누리 제1유형 (출처표시, 상업 이용·변형 가능) |
| 형식 | ZIP → `법정동코드 전체자료.txt` · 탭 구분 · **CP949** |
| 규모 | 53,388줄 (그중 폐지 32,827줄) → 시도 15 + 세종(합성) · 시군구 269 |

```
법정동코드      법정동명                폐지여부
1100000000      서울특별시              존재
1111000000      서울특별시 종로구        존재
1111010100      서울특별시 종로구 청운동  존재   ← 읍면동은 버린다
```

받는 방법 — 화면의 **"법정동 코드 전체자료"**. 조건으로 거른 목록이 아니라 전체자료여야 한다
(조건부 목록은 시도 행이 빠져 시군구의 상위를 못 찾는다).

**행정구역은 개편된다.** 2026-08-20 자 자료 기준:

- 광주광역시(29) · 전라남도(46) **폐지** → `전남광주통합특별시`(12)
- 강원도(42) → 강원특별자치도(51) · 전라북도(45) → 전북특별자치도(52)
- 인천 서구(2826000000) **폐지** → 제물포구 · 영종구 · 서해구 · 검단구
- 세종은 시도 행(`3600000000`)이 없고 `3611000000` 만 있다 — 파서가 시도 행을 만들어 붙인다

> **낯선 행정구역명을 원천 오류로 단정하지 말 것.** 이 작업에서 두 번 그렇게 판단했고 두 번 다
> 틀렸다(`Jeonnam-Gwangju…`, `Seohae-gu`). **판정 기준은 기억이 아니라 이 자료다.**

**영문명이 없다.** 시도는 `administrative_region.SIDO_EN` 상수, 시군구는 **영문 관광지 주소의 최빈값**으로
채운다(`161 Sajik-ro, Jongno-gu, Seoul` → `Jongno-gu`). 어느 칸을 볼지는 법정동 한글명의
단어 수가 정한다 — `전주시 완산구`(2단어)는 한 칸 더 앞을 함께 본다.

---

## 4. 세계 지명 계층 — GeoNames

| | |
|---|---|
| 원천 | `countryInfo.txt` · `admin1CodesASCII.txt` · `cities15000.zip` |
| 키 | 불필요 (공개 덤프) |
| 라이선스 | **CC BY 4.0** — 상업·재배포 가능, **출처표시 필수** |

**한국 행정구역으로 쓰지 않는다.** GeoNames 의 KR 자료는 행정구역 체계가 아니라 지명
데이터셋이다 — CITY 296행에 흥해읍·왜관읍이 섞여 있고 `admin2_code` 가 전부 NULL 이다.
한국 행정구역은 §3 의 법정동 코드로 따로 세운다(`administrative_regions`).

> OSM/Nominatim/Geofabrik(ODbL share-alike)·SimpleMaps(유료)는 재배포 viral 리스크로 회피했다.

---

## 5. POI(상가) · 상품 · 영양

| 데이터 | data.go.kr | 라이선스 |
|---|---|---|
| 소상공인시장진흥공단 상가(상권)정보 | #15083033 | 이용허락범위 제한없음 |
| 식약처 식품(첨가물)품목제조보고 | #15064909 (`I1250`) | 제한없음 |
| 식약처 전국통합식품영양성분정보(가공식품) | #15100066 | 제한없음 |
| 식약처 품목제조보고(원재료) | #15062098 (`C002`) | 제한없음 |
| 한국소비자원 참가격 | #3043385 | **KOGL 제1유형 (출처표시)** |

화면 표기: "식품의약품안전처, 한국소비자원 참가격".

> ⚠ 영양값은 표준데이터 기준(연 1회 갱신)이라 리뉴얼 반영이 늦다 — **참고용이며 의료·다이어트
> 처방이 아니라는 면책이 필수**다.

---

### 시장·구역·가게 원천 (ADR-0109 / WU-2)

전국전통시장표준데이터(#15012894), 소진공 온누리 가맹점 상세(#15091259), 상가정보 API(#15012005)는 **공공누리 1유형·출처표시**로 취급한다. 기존 상가정보 벌크(#15083033)는 이용허락범위 제한없음이다. 화면에 `출처: 전국전통시장표준데이터, 소상공인시장진흥공단 온누리 가맹점·상가(상권)정보`를 표기한다(WU-3/4). 원천의 모든 CSV/API 필드는 `market.source_raw`, `market_store.onnuri_raw`·`sangga_raw`에 보존하고, 소속·구역은 별도 파생 필드다. 같은 필지의 여러 임차인이 동일 좌표를 공유하면 전체 후보 원문 JSON을 보존하되 특정 상가 키·층을 임의로 택하지 않는다.

**키 발급**: data.go.kr 로그인 → #15012005 활용신청 → 개발계정 일반 인증키의 **Encoding 키**를 `place-ingest-secrets/tour-api-key`에 저장한다(현재 TourAPI와 같은 계정). URL에 키를 그대로 붙이며 다시 urlencode하지 않는다. API 제공 한도 10,000/일(KST), 잡 예산 `DAILY_API_BUDGET=9,000`, 시장당 `MAX_PAGES_PER_MARKET=18`(페이지 1,000행; 482×18=8,676)이다. polygon 연산의 WKT 입력 쿼리 이름은 공식 Swagger의 `key`(출력 필드 `coords`와 구분)다. 모든 성공·실패 호출은 `quota.py` 장부 provider `sangga-market`로 센다. 장부 장애의 기존 fail-open 정책에 더해 실행 내 9,000 상한이 항상 적용된다. 동시에 같은 API를 쓰는 다른 호출자는 동일 provider 장부를 사용해야 한다.

**원천 설정**: `place-market-source-files` ConfigMap의 `standard-source`(`MARKET_STANDARD_SOURCE`)는 `api|file|off`이며 현재 **off**다. 전국전통시장표준데이터 API는 별도 활용신청 승인이 필요하며 승인 후 `api`로 전환한다. endpoint는 `https://api.data.go.kr/openapi/tn_pubr_public_trdit_mrkt_api`이며 Encoding 키를 raw URL에 붙여 JSON 전페이지를 받는다. `file`은 `standard-url`(`MARKET_STANDARD_FILE_URL`)의 기존 CSV를 사용한다. `off`는 표준 원천 없이 관광지 제목·좌표로 시장을 생성하며 `market_info_matched=false`, 잡 요약 `standardSource=off`로 구분한다. 따라서 AC-1의 표준정보 매칭률은 API 활성화 후 검증한다.

온누리 CSV `onnuri-url`(#15091259, 10,135,421 bytes)과 상가정보 `sangga-bulk-url`(#15083033, 20260630 ZIP, 352,699,739 bytes)은 각각 `MARKET_ONNURI_FILE_URL` / `MARKET_SANGGA_BULK_URL`로 주입한다. **파일 발표마다 data.go.kr의 새 다운로드 URL을 확인해 ConfigMap의 해당 URL을 갱신한다.** 잡은 매주 월 KST 01:10, 4시간 마감이며 OSM 잡은 KST 05:20에 뒤따른다. 두 CronJob은 활성화 상태이며 요청256Mi/제한512Mi를 유지한다. ZIP은 디스크, 시도별 CSV는 스트리밍, 대상 법정동 조회는 SQLite, 준비된 시장 요청은 임시 JSON 파일을 사용한다. 전국 벌크 메모리 최대치의 실측은 아직 하지 않았다.

**착한가격업소**: 행정안전부 #3045247 파일을 키 없이 내려받는다. `place-market-source-files/good-price-url` → `MARKET_GOOD_PRICE_FILE_URL`은 필수다. 2026-06-30 CSV는 12,645행·1,577,607 B이며 분기 발표마다 파일 ID를 갱신한다. UTF-8 BOM 또는 cp949를 읽고 원본 14열(빈 값 포함)을 `market_store.good_price_raw`에 보존한다. 이름+시군구가 같고 양쪽에 있는 도로명·건물번호와 법정동이 같으면 NAME(도로명까지 같은 것부터), 같은 이름 업소가 없을 때만 도로명·건물번호+이름 포함 관계로 ROAD를 매칭한다(정본 `docs/specs/2026-10-15-market-store-map/p6-contract.md`). 모호한 후보는 연결하지 않으며 원천 한 행은 최대 한 가게에 붙인다. 매칭이 사라지면 세 적재 필드를 null로 보내 지운다. URL 누락·다운로드 실패·빈 파일은 쓰기 전에 실패한다. 화면 출처는 `행정안전부 착한가격업소`다.

**판정과 사전 검사**: 거리형300m·건물형150m 반경 안에서 도로별 고유 온누리 점포 수 / 같은 도로의 상가정보 점포 수를 센다. 두 원천의 모집단 차이를 고려해 분모는 두 수의 최댓값이다. `ROAD_MIN_ONNURI_MERCHANTS=11` 및 `ROAD_MIN_ONNURI_SHARE=0.30`을 모두 만족해야 IN이다. 좌표 결측은 UNKNOWN, 반경 밖·저밀도는 OUT. 같은 동 안 지번+이름 → 지번 → 이름으로 매칭하되 모호한 다른 필지/다른 좌표를 임의로 선택하지 않는다. 순수 지번 다중 후보는 모두 같은 좌표일 때만 공통 공간 정보로 사용한다.

광명 고정 표본 중심(내부4골목 좌표 중앙값37.480106,126.856212), 300m에서 실측:

| 도로 | 반경 내 고유 온누리 / 상가 | 비율 | 판정 |
|---|---:|---:|---|
| 오리로964번길 | 43 / 83 | 0.518 | IN |
| 광이로13번길 | 36 / 88 | 0.409 | IN |
| 오리로976번길 | 22 / 50 | 0.440 | IN |
| 광명로918번길 | 18 / 32 | 0.563 | IN |
| 오리로963번길 | 10 / 16 | 0.625 | OUT (최소 표본 미달) |
| 광명로888번길 | 7 / 31 | 0.226 | OUT |

광명 온누리692행 중413행에 원천 또는 공통 필지 공간정보를 붙였다(기존 분석 아티팩트421행과 다른 모호성 처리). 이 임계값은 이 표본을 분리한 초기값이며 전국·광장·망원 전체 정확도 보장은 아니다. 실제 적재는 관광지/표준데이터 좌표를 쓰므로 관광지 중심이 달라지면 위 분모도 달라진다. 고정 fixture는 원천17쌍(전화·개인정보 없음)과 실측 집계이며 실원천 표본11쌍으로 밀도 계산 자체도 검사한다.

`MAX_MARKET_FAILURE_RATIO=0.05`, `MAX_CALL_FAILURE_RATIO=0.05` 초과 또는 필수 원천 빈값/헤더 오류면 **place에 한 건도 쓰기 전에 실패**한다. 허용된 실패 시장은 이전 행을 유지한다. 검사 후 내부 `/internal/markets`가 같은 원천 키를 UPDATE하며 override·MANUAL 행 및 자동 구역의 편집 이름·polygon·sort를 유지한다. 상가 원천키 변경은 전체 현재 source key 목록에서 사라진 키에 한해 동일 시장·원천·이름·지번이 유일할 때 기존 ID를 재사용한다. 모든 청크에 전체 현재 키 집합을 전달해 같은 이름·필지인 현재 임차인끼리 합쳐지지 않는다. 기존 SANGGA 행이 온누리로 보강되면 동일 sangga_key의 ID를 승격해 UNIQUE 충돌 없이 override를 유지한다. 이미 서로 다른 ONNURI/SANGGA ID가 있으면 두 행과 override를 그대로 남기고 ONNURI의 좌표·원문만 보강한다(타 행의 sangga_key를 가져오지 않음). 이 경우 표시상 중복 해소는 후속 정책이며 재적재에서 삭제/override 이동하지 않는다. 같은 표준 시장 source_key가 두 관광지 content ID에 붙으면 적재 전 잡을 실패시킨다. source collection preflight는 일괄적이지만 이후 place 통신/DB 오류가 나면 앞서 성공한 시장은 남을 수 있다(전체 시장 DB 원자성은 제공하지 않음).

---

## 6. 외부 콘텐츠 API

### YouTube Data API v3

| | |
|---|---|
| 발급 | Google Cloud Console → API 및 서비스 → 라이브러리 → `YouTube Data API v3` 사용 설정 → 사용자 인증 정보 → API 키 |
| 호출 ① | `youtube/v3/search` — `part=snippet`, `type=video`, `maxResults=50`, `regionCode=KR`, `relevanceLanguage`, `safeSearch=strict`. **1순위: `videoCategoryId=19`(여행) + `location`·`locationRadius=10km`**, 이름 매칭 뒤 **롱폼·쇼츠 각각** 10개가 안 되면 **보충: 제한 없는 검색**으로 형태마다 10개까지(형태 안에서 1순위가 앞, 각 순위 안은 조회수 순). 검색어는 place 가 준다(표시명, 이름이 겹치면 + 시군구). 1관광지 1~2콜 |
| 호출 ② | `youtube/v3/videos` — `part=statistics,contentDetails,player`, `maxWidth=640`, `id=` (최대 50개 묶음). 수집 직후 + `links` 잡 끝에 길이·비율이 빈 영상 채우기(한 실행 5,000개 = 100 units) |
| 쿼터 | 일 10,000 units · `search.list` **100 units** + `videos.list` **1 unit** → **하루 100 관광지** |
| 저장 | videoId · 제목 · URL · 썸네일 **URL** · 채널명 · 게시일 · **조회수** · **길이**(ISO-8601 원문) · **플레이어 폭·높이**. 파생: `video_format`(세로·3분 이하 = SHORT) |
| 저장 안 함 | 설명, 좋아요·댓글 수, 채널 ID, 영상 파일. 썸네일 이미지도 내려받지 않는다 |
| 보관 | **30일** — 약관이 그보다 오래 보관하려면 갱신을 요구한다 |

`search.list` 는 **관련성 순**이라 그것만으로는 "인기 영상"이 아니다. `videos.list` 로 조회수를
받아 내림차순 정렬한다 — 50개를 묶어 1 unit 이라 100 units 짜리 search 옆에서는 사실상 공짜다.
**조회수를 못 받아도 영상은 버리지 않는다** — 정렬 근거가 없을 뿐이다.

쇼츠 여부 필드는 API 에 없다. 길이와 플레이어 비율로 가른다 — **플레이어 크기는 `maxWidth` 를 줘야
영상 비율대로 온다.** `maxHeight` 만 주면 전부 360×640(세로)으로 와서 44분짜리도 세로였다(2026-10-04).

쿼터 소진은 **403 `quotaExceeded`** 이지 429 가 아니다. 만나면 그 실행을 즉시 멈춘다.

**키 제한은 IP 다** — 서버(CronJob 파드) 호출이라 리퍼러 헤더가 없어 리퍼러 제한을 걸면 전부
403 이 된다. Maps 키(공개·리퍼러)와 **키를 분리**하는 이유이기도 하다 — 한 키에 둘을 담으면
어느 제한을 걸어도 한쪽이 죽는다. 아웃바운드 IP 는 OCI 노드 공인 IP 다(파드 → 노드 SNAT,
**Cloudflare 는 인바운드 전용이라 이 경로에 없다**).

**IP 가 바뀌면**(인스턴스 재생성, 임시 IP stop/start) 수집이 조용히 죽는다 — 화면은 안 깨지고
(딥링크 정상) 잡 로그에 `[YOUTUBE] 수집 0 · 실패 N` 만 쌓인다. 이 신호를 보면 Cloud Console
에서 키의 IP 항목을 갱신한다. 근본 대응은 OCI 공인 IP 를 **예약(Reserved)으로** 두는 것.

**주의: 100 units 는 "영상 100개"가 아니라 호출 1회의 가격표다.** 1개를 받든 50개를 받든
비용이 같아 후보 10개를 받아 저장하고, 화면은 5개만 노출한다(노출 확대는 FE 상수 하나). 수집 카드와 별개로 유튜브 **검색
딥링크**(`results?search_query=`)를 항상 조립해 내보낸다 — API 호출 0, 키 불필요.

> **30일 보관 제한이 예산과 맞물린다.** 하루 100건 × 30일 = **3,000곳**이 신선하게 유지할 수 있는
> 상한이다. 그래서 전량이 아니라 **조회 많은 곳부터** 채운다.

### 네이버 검색 API (블로그)

| | |
|---|---|
| 발급 | 네이버 개발자센터(developers.naver.com) → 애플리케이션 등록 → **검색** API 선택 → Client ID/Secret |
| 호출 | `/v1/search/blog.json` — `query`(국문 코퍼스라 en 행은 국문명, ko 행은 표시명), `display=5`, `sort=sim`, 헤더 `X-Naver-Client-Id/Secret` |
| 쿼터 | 일 25,000콜 |
| 저장 | 제목(`<b>` 태그 제거) · URL · 블로그명 · 게시일. 썸네일 없음 |
| external_id | 링크의 sha1 — 블로그 URL 이 길어 100자 컬럼에 안 들어간다 |

### 수집하지 않는 것

- **인스타그램 · X** — 장소 기반 공개 검색의 공식 경로가 없다(Basic Display 폐기, X API 유료).
  태그 검색 **딥링크만** 건다.
- **여행 상품(마이리얼트립·클룩 등)** — 제휴 API 승인 없이 상품명·가격·이미지를 가져오려면
  스크래핑이고 약관 위반이다. 승인 전까지 **검색 진입 링크만**.

---

## 7. 지도 — 네이버 Maps (Web Dynamic Map) 와 무료 지도

| | |
|---|---|
| 사용 | 관광 홈 · 관광지 상세 「주변 탐색」 · 카페 매장 지도. 전통시장 전용 지도는 무료 지도만 쓴다. 핀·묶음·경계 폴리곤·골목선·내 위치는 우리 데이터를 그 위에 올린다 |
| 코드 | 화면은 `pages/place/maps/mapGate.ts` 로만 지도를 받는다(시장은 `MarketLiveMap.tsx`, 나머지는 `placeMap.ts`). 엔진은 `maps/naverEngine.ts` · `maps/openEngine.ts` ([ADR-0120](../adr/ADR-0120-paid-map-gate.md)) |
| 상품 | NCP **Maps**(2025-03-20 출시, 콘솔 Application Services > Maps). 옛 「AI NAVER API ▶ 지도 API」가 아니다 — 그쪽은 2025-07-01부터 무료 이용량이 없다 |
| 키 | `portal-fe/src/seo/copy.mjs` 의 `NAVER_MAP_KEY_ID` = Application 의 Client ID(`ncpKeyId`). 번들에 박히는 공개값. Client Secret 은 쓰지 않는다 |
| 보호 | Application 의 Web 서비스 URL `https://place.1989v.com` · `https://rank.1989v.com`(리퍼러 검사). 지도를 쓰는 호스트를 늘리면 여기에도 더한다. 로컬은 별도 Application. 콘솔의 월 이용 한도·초과 알림 |
| 요금 | Dynamic Map 월 6,000,000건 무료(대표 계정 1개) → 0.1원/건, VAT 별도 — 상품 페이지 `#pricing`, 공지 1965 |
| 상한 | 월 3,000,000번(`PaidMapProvider`), 장부는 `place_db.map_load_monthly`. 닿으면 그달의 남은 기간은 무료 지도 |
| 무료 지도 | OpenFreeMap 타일(`tiles.openfreemap.org`) + MapLibre GL. 키 · 요청 제한 · 요금 없음, 가동 보장 없음, 출처표시 의무 |
| 언어 | 스크립트 URL `language=ko|en|ja|zh` — 영문 페이지는 `en` |
| 약관 | 지도 이미지 저장·재배포 금지, 로고·출처 가림 금지. 우리 데이터 오버레이는 허용 |
| 방침 | `/privacy` 제3자 표에 「네이버 지도(네이버클라우드)」 · 「OpenFreeMap」 행이 있다 |

관광지와 카페 지도는 사용자가 직접 지도 버튼을 누른 뒤에만 불러온다. 단순한 화면 노출이나 휠 이동으로는 네이버를 호출하지 않는다.
검증 키 누락과 방문자 확인 상한 초과 시에도 네이버를 요청하지 않는다. 서비스 월 허가 건수와 공급자 이용량은 별도로 확인한다.

**네이버를 못 쓰면 무료 지도로 간다** — 상한 도달·허가 실패·키 거절·SDK 로딩 실패가 모두 여기에 든다.
무료 지도까지 실패하면 목록만 보이고, 시장과 카페는 좌표 그림(SVG)이 대신한다. 장소를 여는 링크는 아래 Maps URLs 라 지도와 상관없이 동작한다.

### 구글 — 링크와 place_id

「길찾기」「지도 보기」는 Maps URLs 링크라 키·쿼터·결제가 필요 없다. 화면에 구글 지도를 그리지는 않는다.

**저장 정책**: Places 에서 **`place_id` 외에는 저장하지 않는다.** Google Maps Platform
약관이 무기한 캐시를 허용하는 유일한 필드다. 이름·주소·평점은 우리가 TourAPI 에서 이미
갖고 있으므로 섞지 않는다.

#### Places API (New) — 구글 place_id 보강

구글맵 딥링크가 좌표 핀이 아니라 **장소 카드**(리뷰·사진·영업시간)에 착지하려면
`query_place_id=` 가 필요하다 (Maps URLs API — 조립 링크라 키·쿼터 불요). 그 id 하나를
`attractions.google_place_id`(V10, 보강 컬럼)에 채운다.

| | |
|---|---|
| 발급 | Cloud Console → **Places API (New)** 사용 설정 → API 키. **서버(CronJob) 호출이라 IP 제한** — 결제 계정이 정지되면 무과금 SKU 도 403 으로 거절된다 |
| 호출 | `places:searchText` POST — `textQuery = "{표시명} {주소}"`(주소 없으면 표시명 단독), `languageCode` 는 행의 lang, `pageSize: 1`. 첫 결과의 `id` 만 취한다 |
| fieldMask | **`places.id` 고정** — ID-only 는 Essentials(무과금) SKU 다. 다른 필드를 넣는 순간 Pro 과금이 시작되므로 `google_place.FIELD_MASK` 상수로 못 박고 스모크가 지킨다 |
| 예산 | `GOOGLE_PLACES_DAILY_BUDGET` (기본 1,000/일) — 무과금이지만 상한 없이 돌리지 않는다. 전량(6만 건)은 약 60일 |
| 키 | `GOOGLE_PLACES_API_KEY`. 클러스터는 Secret `place-ingest-secrets/google-places-api-key` (optional) — **없으면 잡이 조용히 건너뛴다** (좌표/주소 링크 폴백으로 화면은 정상) |
| 저장 | **place_id 문자열만** (위 저장 정책의 캐싱 예외 조항). 검색 0건은 null 로 남겨 재시도한다 — 무과금 호출이고 구글 색인은 자라므로 negative cache 를 두지 않았다 |
| 경로 | `place/ingest --job=google-places` → `GET/POST /internal/attractions/google-place-ids/**` (클러스터 내부 전용, ADR-0070 §3 과 같은 패턴) |
| 상태 | **중지** (2026-12-27) — 구글 결제 계정 정지로 전부 거절된다. 모은 id 는 국문 31,224 / 53,270 · 영문 13,522 / 15,809 이고 계속 쓴다. 다시 켜려면 `cronjob-google-places.yaml` 의 `suspend` 를 푼다 |

---

## 8. 주유소·유가 — 한국석유공사 오피넷 (직접 호출)

| | |
|---|---|
| 원천 | `www.opinet.co.kr/api` — 지역코드 · **지역별 최저가 TOP20** · 반경 내 주유소 · 주유소 상세정보(ID) · 전국 평균가 등 |
| 키 | `OPINET_API_KEY` — **opinet.co.kr 회원가입 후 무료 API 이용신청**. 인증 파라미터는 `code`(포털 표준 `serviceKey` 아님). 클러스터는 Secret `ranking-ingest-secrets/opinet-api-key` |
| 라이선스 | **이용허락범위 제한 없음** (공공데이터포털 등록 정보 기준). 출처 표기는 의무가 아니라 선택 |
| 받는 것 | 상호·상표·셀프여부·좌표·주소·전화 · 유종별 판매가 |
| 적재 | `ranking/ingest --job=gas-stations` (매일 KST 05:00) → `gas_station` / `gas_station_price` |

**공공데이터포털을 거치지 않는다.** 포털의 한국석유공사 항목은 `API 유형: LINK` 라 포털이
중계하지 않고 제공기관 사이트로 **바로가기만** 걸어둔 것이다 — 활용신청 버튼이 없고 포털
인증키도 발급되지 않는다. `DATA_GO_KR_KEY` 로는 부를 수 없다.

현재 수집은 시군구 × 유종의 **최저가 TOP20**(≈500콜/일)이라 아는 것은 **싼 주유소 상위 20곳**
(전국 약 5,000곳)이다. 개발가이드에 `주유소 판매가격정보(지역별)`(전량+가격)이 있으면 그쪽으로
바꾼다 — 오퍼레이션 맵 한 곳만 고치면 되고, 그러면 이 제약이 사라진다(OQ-14).

**유료인 것은 시도별 평균가 · 상호로 검색 · 특정 기간 통계**다. 현재 판매가격 자체는 무료다.

**좌표가 오퍼레이션마다 다르다.** `GIS_X_COOR`/`GIS_Y_COOR` 는 **KATEC(TM128)** 이고 위경도로
오는 오퍼레이션도 있다. KATEC 은 십만 단위라 위경도로 착각해도 그럴듯해 보이고, 그대로 저장하면
**지도 핀만 전부 어긋난다.** 반대로 **이미 위경도인 값을 또 변환하면 한반도 밖으로 날아간다** —
수집기가 형태를 판정해 한 번만 변환한다.
수집기가 WGS84 로 변환해 `latitude`/`longitude` 에 넣고 **원천 KATEC 도 `katec_x`/`katec_y` 에
남긴다**(§0 ①②). 변환식 검증은 `ranking/ingest/tests/test_katec.py` — 기대값은 PROJ 로 뽑았다.

**유료 오퍼레이션은 부르지 않는다.** `최저가 Top20`·`시군구 평균가` 는 유료지만, 무료
`주유소 기본정보(지역별)` 로 전량을 받아두면 같은 결과를 우리가 직접 집계할 수 있다.

**일일 한도가 공개돼 있지 않다.** 포털은 한도 초과를 **HTTP 200 + 본문 `resultCode`** 로
알려주므로 상태코드만 보면 성공으로 읽는다. 초과를 만나면 그 실행을 즉시 멈추고
**아무것도 적재하지 않는다** — 적재가 전체 동기화라 부분 적재를 남기면 다음 실행이 나머지를 지운다.

유종 코드: 휘발유 `B027` · 경유 `D047`. 원천은 (지역 × 유종)으로 답하므로 수집기가
**주유소 단위로 유종을 모아** 보낸다 — 나눠 보내면 뒤 유종이 앞 유종의 가격 행을 지운다.

## 9. 카페 음료 — 브랜드 공식 영양정보와 식약처 공공데이터

기준일 **2026-10-20**(공차·폴바셋·할리스·파스쿠찌·우지커피·매머드커피·매머드익스프레스·커피빈·달콤커피·커피에반하다·요거프레소·커피베이 2026-10-24, 탐앤탐스·백억커피 2026-12-27), 23브랜드 4,397행. 공식 공개 목록·상세의 기본 레시피와 공개 영양표만 사용하며
로그인·주문·매장 선택을 통한 조회는 하지 않았다. 수집 완료된 JSONL을 `cafe_load.py`가 내부 API로
브랜드별 적재한다. 사용자 조회 중 외부 호출은 없다. API 키는 필요하지 않다.

| 브랜드 | 행 수 | 공식 출처 | 수집 방법 | 라이선스 | 자동수집 조항 | 확인일 |
|---|---:|---|---|---|---|---|
| 스타벅스 | 198 | [목록·공식 상세](https://www.starbucks.co.kr/menu/drink_list.do) | 공개 목록 Ajax와 상세 HTML, 공개 대표 사이즈 | 미확인 | 명시 금지 미확인·일반 자료이용 제한 있음 | 2026-10-20 |
| 투썸플레이스 | 329 | [영양 공지](https://www.twosome.co.kr/co/annoDetail.do?annoSeqNo=1433) | 공식 공지 이미지 판독, 비음료 11행 제외 | 미확인 | 미확인 | 2026-10-20 |
| 이디야 | 356 | [공식 음료](https://www.ediya.com/contents/drink.html) | 공개 필터·더보기와 상세, DECAF 공식 분류 대조 | 미확인 | 서버 부하 방해 금지 조항 있음·메뉴수집 전면 금지 미확인 | 2026-10-20 |
| 메가MGC커피 | 161 | [공식 음료](https://mega-mgccoffee.com/menu/?menu_category1=1&menu_category2=1) | 공개 HTML 목록 영양표 전체 9페이지 | 미확인 | 확보한 약관의 명시 금지 미확인 | 2026-10-20 |
| 컴포즈커피 | 140 | [공식 메뉴](https://composecoffee.com/) · [영양 공지](https://composecoffee.com/notice/112590) | 공식 메뉴 상세 영양정보 텍스트 | 미확인 | 미확인 | 2026-10-20 |
| 빽다방 | 293 | [공식 커피](https://paikdabang.com/menu/menu_coffee/) · [음료](https://paikdabang.com/menu/menu_drink/) · [빽스치노](https://paikdabang.com/menu/menu_ccino/) | 공개 목록 HTML 상세표, 중복·비음료 제외 | 미확인 | 일반 약관 원문 미확보·미확인 | 2026-10-20 |
| 더벤티 | 332 | [공식 홈페이지](https://www.theventi.co.kr/) · [영양성분 공지](https://www.theventi.co.kr/new2022/news/notice.html?bmain=view&uid=46) | 공식 상세 텍스트, 온도·공개 사이즈별 분리. 상세 화면에 값이 없는 95행(주로 점보)은 공지 첨부 PDF 표의 수치를 옮겼다. 상세 화면이 「HOT 음료는 공지 확인」으로 넘기는 따뜻한 음료 45행은 공지 본문 표의 (핫) 줄에서 옮겼다. 공지에서 옮긴 값은 주간 수집이 갱신하지 않으므로 공지가 바뀌면 다시 대조한다. 공식 메뉴 화면에 없는 46행(저당 메뉴 42행, 디카페인 아그작딥라떼, 우베퍼플라떼 점보, 체리콕 제로 2행)도 공지 본문 표에서 옮겼고, 공지의 두 음료 표 295줄이 모두 들어 있는지 줄 단위로 대조했다. 체리콕 제로 라지는 표의 당류 64g 이 170kcal 과 맞지 않아 당류를 비운다. 원두별로 카페인이 다른 36행은 카페인을 비운다 | 미확인 | robots.txt 전체 허용 · 약관은 아래 점검 표 | 2027-01-02 |
| 던킨(한국) | 139 | [공식 커피](https://www.dunkindonuts.co.kr/menu?cat=6) · [음료](https://www.dunkindonuts.co.kr/menu?cat=3) | 공개 목록 연결 상세 74문서의 사이즈별 표 | 미확인 | 연결 해피포인트 약관의 명시 금지 미확인 | 2026-10-20 |
| 파리바게뜨 | 75 | [공식 커피·음료](https://www.paris.co.kr/products/?cat1=%EC%BB%A4%ED%94%BC-%EC%9D%8C%EB%A3%8C) | 공식 공개 Ajax 목록·상세 텍스트, 빙수 제외 | 미확인 | 일반 메뉴수집 금지 미확인·이메일수집 금지와 구분 | 2026-10-20 |
| 공차 | 269 | [영양정보 전체보기](https://www.gong-cha.co.kr/brand/menu/product_nutrition?category=001001) · [공식 메뉴](https://www.gong-cha.co.kr/brand/menu/product?category=001001) | 공개 GET 통합 영양표 + 목록 연결 상세(요거티·1L), 당도 0% 기본 레시피 | 미확인 | 미확인 | 2026-10-24 |
| 폴바셋 | 154 | [COFFEE](https://www.baristapaulbassett.co.kr/menu/List.pb?cid1=A) · [BEVERAGE](https://www.baristapaulbassett.co.kr/menu/List.pb?cid1=B) | 공개 목록 goView 상세 96문서의 사이즈별 표, 아이스크림 디저트 제외 | 미확인 | 미확인 | 2026-10-24 |
| 할리스 | 115 | [COFFEE](https://www.hollys.co.kr/menu/espresso.do) · [라떼·티](https://www.hollys.co.kr/menu/signature.do) · [할리치노](https://www.hollys.co.kr/menu/hollyccino.do) · [스무디](https://www.hollys.co.kr/menu/juice.do) · [스파클링](https://www.hollys.co.kr/menu/tea.do) | 분류 HTML 내장 영양표, 영양 기준 사이즈만, 빙수·아포가토 제외 | 미확인 | 미확인 | 2026-10-24 |
| 파스쿠찌 | 127 | [커피(HOT)](https://www.pascucci.co.kr/product/productList.asp?typeCode=00100020) 외 8분류 목록 | 목록 data-productseq → 공개 상세 POST 응답의 사이즈별 문자열, 제공량 g(≈ 추정)·공식 표시 가격, 아포가또 제외 | 미확인 | 미확인 | 2026-10-24 |
| 우지커피 | 213 | [영양성분 안내 (2026-09 기준)](https://oozycoffee.com/83/?q=YToxOntzOjEyOiJrZXl3b3JkX3R5cGUiO3M6MzoiYWxsIjt9&bmode=view&idx=18209046&t=board) | 공식 공지 이미지 판독(두 번 판독 대조 2,556칸), 사이즈 oz 원문(컵용량은 1oz=29.5735ml 로 바꿔 BRAND_SIZE_TABLE) | 미확인 | 미확인 | 2026-10-24 |
| 매머드커피 | 185 | [메뉴 소개](https://www.mmthcoffee.com/sub/menu/list.html) | 공개 목록에 걸린 상세 HTML 영양표(GET 235회·1.3초 간격), 푸드·RTD·MD·원액 제외, 사이즈 oz 원문(컵용량은 1oz=29.5735ml 로 바꿔 BRAND_SIZE_TABLE) | 미확인 | 미확인(robots.txt 없음) | 2026-10-24 |
| 매머드익스프레스 | 174 | [메뉴 소개](https://www.mmthcoffee.com/sub/menu/list.html) | 매머드커피와 같은 사이트의 익스프레스 메뉴 — 공통 제품도 브랜드별로 따로 둔다 | 미확인 | 미확인(robots.txt 없음) | 2026-10-24 |
| 커피빈 | 110 | [메뉴](https://www.coffeebeankorea.com/menu/list.asp?category=13) | 공개 분류 목록 카드의 영양 블록(GET 20회), RTD 2개 제외. 공식이 기준 컵 크기를 적지 않아 사이즈·제공량은 비워 두고 100ml당 값은 산출하지 않는다 | 미확인 | robots.txt 전체 허용 | 2026-10-24 |
| 달콤커피 | 114 | [메뉴](https://www.dalkomm.com/menu?dalMenu=3) | 분류별 메뉴 HTML 의 영양 문장 블록(GET 17회), 사이즈별 공식 ml. 원문 온도 「Both」는 온도 없이 한 행으로 둔다. 영양 문단 없는 음료 3개·빙수 4개 제외 | 미확인 | 미확인 | 2026-10-24 |
| 커피에반하다 | 538 | [메뉴](https://coffeebanhada.com/main/menu/list.php?page_type=1) | 음료 분류 목록에 걸린 상세 HTML 영양표(GET 189회), 사이즈별 공식 ml(톨360·그란데480·미니벤티570·벤티720). 공식 표의 1,432칸 중 영양값이 전부 빈 869행(판매하지 않는 조합)과 열량·당류·단백질·포화지방이 서로 맞지 않는 25행(칸 밀림으로 보임 — 예: 열량 114kcal 에 당류 115g)은 적재하지 않는다 | 미확인 | robots.txt `/image/` 금지(로고 미수집) | 2026-10-24 |
| 요거프레소 | 99 | [메뉴](https://www.yogerpresso.co.kr/menu/menu.html) | 메뉴 화면에 걸린 팝업 HTML 영양표(GET 107회), 1회 제공량 ml. 공식 표에 카페인 항목이 없어 전 행 미공개. 단백질이 당류와 같은 값으로 적힌 1행(딥그린티 밀크 파르페 XL)은 단백질만 비운다 | 미확인 | 미확인 | 2026-10-24 |
| 커피베이 | 111 | [메뉴](https://www.coffeebay.com/menu/coffeebay) | 메뉴 화면의 공식 JS 가 부르는 공개 메뉴 API(`brain.stg.togi.sh`, brandId 27) 응답의 영양 문구. 호스트 이름이 스테이징이라 바뀔 수 있다. 이름·온도·사이즈가 같고 용량이 다른 2쌍은 공식 ml 를 사이즈로 구분, 구분 근거가 없는 1쌍(고구마 라떼)과 열량·당류가 맞지 않는 1행(모카 프라노베)은 제외, 단백질이 당류와 같은 2행은 단백질만 비운다 | 미확인 | robots.txt 없음 | 2026-10-24 |
| 탐앤탐스 | 110 | [음료](https://www.tomntoms.com/menu/drink) | 음료 화면이 부르는 공개 목록 API(GET 12회). 이름이 같고 용량이 다르면 ml 를 사이즈로 쓴다. 당류가 탄수화물보다 많거나 열량이 영양소와 맞지 않는 4종, 같은 이름·용량에 값이 둘인 바닐라 라떼는 제외, 휴게소 전용 수치는 쓰지 않는다 | 미확인 | robots.txt 전체 허용 · 게시된 약관(마이탐)에 복제·상업 이용 금지 문구 없음 | 2026-12-27 |
| 백억커피 | 156 | [메뉴](https://10billioncoffee.co.kr/menu) | 음료 6분류 목록에 걸린 공개 상세 HTML, 온도별 영양표. 영화관·휴게소 전용 메뉴 제외 | 미확인 | robots.txt 가 메뉴 수집 허용 · 이용약관 게시 없음 | 2026-12-27 |
| 카페봄봄 | 0 (보류) | [메뉴](https://www.cafebombom.co.kr/theme/nero/subpage/brand/menu_02.php) | 수집은 했으나 적재 보류 — 화면은 「100g 기준」, 데이터는 20oz 컵이고 카페라떼 열량 17.6·당류 0.74 가 두 기준 어디에도 맞지 않으며 열량·카페인 외 단위가 없다 | 미확인 | 미확인 | 2026-10-24 |

**라이선스 및 자동수집 명시 금지 조항 미확인은 이용 허락을 뜻하지 않는다.** 약관 확인 범위는 수집 당시
로컬 `ranking/ingest/data/cafe/sources.md`에 기록했다. 원천 파일은 `.gitignore`로 공개 저장소에서 제외한다.
바나프레소(바나커피)는 메뉴별 영양정보를 공개하지만 `robots.txt` 가 막은 `/api/` 로만 내려 주고, 이용약관 제14조가 승낙 없는 복제·유통·상업적 이용을 이용 제한 사유로 둔다. 공식 사이트 값은 쓰지 않고 식약처 공공데이터로 게시한다(2026-12-27 확인).
하삼동커피도 승낙 없는 영리 목적 복제를 금지해 수집하지 않는다. 엔제리너스·뚜레쥬르는 `robots.txt` 가 막는다.
영양정보가 없는 브랜드는 매장만 보여 주고 음료 자리에 「음료 영양정보 준비 중」을 띄운다.
우지커피는 확인한 공식 웹사이트의 영양정보 미공개, 팀홀튼 한국은 주문 화면에만 있어 보류하여 각각 0행이다.

**약관 점검 (2026-12-27, 공식 사이트에 게시된 문구 기준. 법률 검토가 아니다).** 카페 화면(`/cafe`)에는 광고 지면을 두지 않는다. 커피빈·던킨·파리바게뜨·더벤티는 광고가 없는 동안만 공식 사이트 값을 게시하고, 광고를 붙이기 전에 허락을 받거나 내린다. `cafeAdFree.test.ts` 가 `rank` 호스트나 카페 화면에 광고가 붙으면 실패한다.

| 구분 | 브랜드 | 게시된 문구 |
|---|---|---|
| 목적과 관계없이 제한 | 스타벅스 · 달콤커피 · 요거프레소 | 스타벅스 홈페이지 약관 제1조 3항은 「이용자」 전체에게 배포·출판·전송을 금지한다. 달콤커피 제30조와 요거프레소 제9조는 회원이 승낙 없이 복제·제공하는 것을 금지한다 |
| 영리 목적 제한 | 커피빈 · 할리스 · 던킨 · 파리바게뜨 · 더벤티 | 커피빈 제13조는 「이용자」, 할리스 제15조·제18조와 해피포인트 약관 제21조(던킨·파리바게뜨 사이트가 연결)는 「회원」이 대상이다. 더벤티 [약관](https://www.theventi.co.kr/new2022/pop/term.html)(2022-07-26 시행, 2027-01-02 확인)은 제12조·제15조·제18조에서 승낙 없는 상업적 이용과 복제·유통을 제한한다 |
| 서비스 이용 제한만 있음 | 이디야 | 멤버스 약관이 영리 목적 서비스 사용과 서버 부하를 주는 자동 접속을 금지한다. 메뉴 정보 재사용 조항은 없다 |
| 해당 조항 못 찾음 | 메가MGC커피 · 빽다방 · 탐앤탐스 | 게시 약관에서 복제·상업 이용 금지 문구를 찾지 못했다 |
| 약관을 찾지 못함 | 컴포즈커피 · 공차 · 파스쿠찌 · 매머드커피 · 매머드익스프레스 · 커피에반하다 · 커피베이 · 백억커피 | 첫 화면에 이용약관 링크가 없다 |
| 읽지 못함 | 투썸플레이스 · 폴바셋 · 우지커피 | 투썸은 자동 접근을 403 으로 막고, 우지는 `robots.txt` 가 약관 주소를 막는다. 폴바셋은 본문을 스크립트로 불러와 확인하지 못했다 |

아래 식약처 표에 있는 브랜드는 공식 사이트 값을 쓰지 않고 식약처 공공데이터로 게시한다. 공개 조회(`CafeBrandHold`)는 이 브랜드에서 `www.data.go.kr` 출처 행만 내보내므로, 공식 사이트에서 온 행이 저장돼 있어도 나오지 않는다. 목록은 수집기 `cafe_public_nutrition.py` 의 `BRANDS` 와 함께 고친다.

**식약처 식품영양성분DB** — [15127578](https://www.data.go.kr/data/15127578/openapi.do), `apis.data.go.kr/1471000/FoodNtrCpntDbInfo03/getFoodNtrCpntDbInq03`. 이용허락범위 제한 없음, 공공데이터포털 키 필요(상가정보와 같은 키 `soho-api-key`), 개발계정 일 10,000건, 활용 기간 24개월(2028-12 만료 — 그 전에 연장 신청). `ranking-cafe-public-nutrition` CronJob 이 매달 2일 받아 브랜드별로 통째로 바꾼다.

| 브랜드 | 원천 업체명 | 쓰는 조사 연도 | 행 수 | 카페인 |
|---|---|---|---:|---|
| 스타벅스 | 스타벅스 | 2022 | 120 | 전부 있음 |
| 바나프레소 | 바나프레소 | 2023·2025 | 202 | 일부 없음 |
| 달콤커피 | 달콤 | 2023·2024 | 176 | 일부 없음 |
| 요거프레소 | 요거프레소 | 2025 | 130 | 없음 |
| 할리스 | 할리스 | 2024 | 89 | 일부 없음 |
| 엔제리너스 | 엔제리너스 | 2022 | 73 | 일부 없음 |
| 커피니 | 커피:니 | 2023 | 134 | 전부 있음 |
| 더리터 | 더리터 | 2025 | 82 | 없음 |
| 팔공티 | 팔공티 | 2025 | 161 | 일부 없음 |
| 드롭탑 | 드롭탑 | 2025 | 116 | 일부 없음 |
| 블루샥 | 블루샥 | 2024 | 87 | 일부 없음 |
| 카페게이트 | 카페게이트 | 2025 | 88 | 전부 있음 |
| 디저트39 | 디저트39 | 2025 | 74 | 없음 |
| 카페띠아모 | 카페띠아모 | 2025 | 65 | 일부 없음 |
| 카페베네 | 카페베네 | 2022 | 157 | 없음 |

- 원천 값은 100g·100mL 당이다. 식품중량(`Z10500`)을 곱해 1회 제공량으로 바꾸고, 원천 필드는 `raw_nutrition` 에 전부 남긴다. 열량·나트륨·카페인은 1 단위, 나머지는 0.1g 단위로 반올림한다.
- 식품중량이 g 이면 `volume_ml` 을 비우고 `serving_basis` 에만 적는다(WEIGHT_ESTIMATE).
- `MAKER_NM` 조회는 부분 일치라 「달콤」에 다른 회사가 섞인다. 받은 뒤 업체명 전체가 같은 행만 쓴다.
- 같은 메뉴가 여러 번 조사됐으면 최신 조사만 쓴다. 조사일은 `notes` 의 「자료 기준일」이고 화면이 수집일과 함께 보여 준다.
- 당류·단백질·지방만으로 계산한 열량이 표시 열량을 크게 넘는 행(예: 355kcal 에 당류 741.7g)은 원천 입력 오류로 보고 싣지 않는다.
- 스무디킹은 자료가 있으나 국내 사업 종료가 발표됐고(2025-10-08) 상가정보에 5곳만 남아 넣지 않는다.
- 받은 음료가 브랜드별 하한보다 적으면 그 브랜드는 바꾸지 않고 잡을 실패시킨다.
- 커피빈은 음료가 14종뿐이고 던킨·파리바게뜨·하삼동은 음료가 없어 이 자료로 대체하지 못한다.

탐앤탐스 서버는 중간 인증서를 내려 주지 않는다. GlobalSign 이 공개한 중간 인증서(`ranking/ingest/src/certs/`, 만료 2029-03-18)를 함께 읽어 TLS 검증을 켠 채로 받는다. 발급 기관이 바뀌면 이 파일도 바꾼다.

원천 25필드를 별도 컬럼에 모두 남기고 raw 영양표·notes를 보존한다. 가격은 확인한 공식 영양 페이지에
표시되지 않아 전부 null이다. `-`·불검출·단위 누락·상충값은 0으로 추정하지 않는다.
공식 카페인 0은 ZERO, 공식 디카페인은 DECAF, 수치 공개는 DISCLOSED, 미공개는 UNDISCLOSED다.
원두별 복수값·상충·단위 누락으로 수치를 확정하지 못한 공개 자료는 DISCLOSED이면서 수치 null일 수 있다.
원천 `volume_ml`은 보존하고 `cup_volume_ml`·`volume_source`는 원천 ml/빽다방 컵용량 원문(ROW), 투썸 공식 사이즈표·oz 사이즈 표기의 ml 환산(BRAND_SIZE_TABLE, 온도 칸이 빈 프라페·ICE BLENDED 는 ICE R), 중량 추정(WEIGHT_ESTIMATE), 미확정(NONE)으로 구분한다.
당류·카페인·열량 100ml당 값은 양수 컵용량으로 파생한다. 브랜드가 g만 공개한 음료(던킨·파리바게뜨·이디야 일부)는 1g≈1ml로 추정해 WEIGHT_ESTIMATE로 저장하고 화면은 그 100ml당 값 앞에 ≈를 붙인다 — 원천 `volume_ml`은 비운 채로 둔다. 매장별 판매·커스텀 옵션은 보증하지 않는다.
미확정(NONE)으로 남는 것은 공식이 용량을 공개하지 않은 행이다 — 스타벅스 일부 상세는 원본 값이 `STANDARD: "0"`·`UNIT: ""` 라 공식 화면에도 용량이 없고, 투썸 공지는 온도를 비운 R 행(HOT 355 / ICE 414 로 갈림)과 S·D·SHORT·ONE SIZE 의 용량을 적지 않는다.

### 9-1. 카페 로고 (`portal-fe/public/cafe/brands/<slug>.png`)

비교 행에서 어느 카페인지 알아보게 하는 식별 표시로만 쓴다. 각 사의 상표이고 권리는 각 사에 있다.
2026-10-23 각 공식 사이트가 스스로 내건 아이콘을 받았고, 크기 조정·흰 여백 외에는 고치지 않았다.
권리자가 요청하면 해당 파일을 지우고 `CafeArt.tsx` 의 `brandLogos` 에서 빼면 글자 배지로 돌아간다.
화면에는 「상호와 로고는 각 권리자의 상표이며 제휴 관계가 없다」는 고지를 목록 끝과 출처 안내에 둔다.

| slug | 원본 |
|---|---|
| compose | `composecoffee.com/files/attach/xeicon/mobicon.png` (apple-touch-icon) |
| dunkin | `www.dunkindonuts.co.kr/images/favicon_180x180.png` |
| ediya | `www.ediya.com/images/ico/favicon.ico` (256px 층) |
| mega | `mega-mgccoffee.com/thumbnail.png` (og:image) 의 컵 심볼 영역 — 파비콘과 같은 그림, 파비콘은 32px 뿐이라 |
| paik | `paikdabang.com/wp-content/uploads/2026/08/cropped-favicon-180x180.png` |
| parisbaguette | `d2afncas1tel3t.cloudfront.net/wp-content/uploads/2019/09/cropped-PB_favicon-180x180.png` (www.paris.co.kr 이 건 apple-touch-icon) |
| starbucks | `www.starbucks.co.kr/favicon.ico` (256px 층) |
| theventi | `www.theventi.co.kr/new2022/assets/images/sub/v-logo-purple.png` (40px, 파비콘과 같은 V) |
| twosome | `www.twosome.co.kr/resources/images/common/favicon3.ico` |
| gongcha | `www.gong-cha.co.kr/favicon/apple-touch-icon.png` (180px → 96px) |
| paulbassett | `www.baristapaulbassett.co.kr/images/common/favicon_196.png` (196px → 96px) |

| hollys | `www.hollys.co.kr/websrc/images/layout/logo_210302.gif` (헤더 로고, 정사각 여백 → 96px) — 공식 favicon 은 16px 뿐이라 |
| pascucci | `www.pascucci.co.kr/lib/images/common/foot_logo2.png` (70px P 심볼 → 96px) — 공식 favicon 은 16px 뿐이라 |
| uzi | `cdn.imweb.me/thumbnail/20220214/f6125f8d094a4.png` (oozycoffee.com 이 건 196px icon → 96px) |
| mammoth | `www.mmthcoffee.com/img/favicon.png` (50px → 96px) |
| dalkomm | `www.dalkomm.com/@resource/favi.png` (64px → 96px) |

매머드익스프레스는 공식 로고가 298×21 가로 글자뿐이라 원형 배지에서 읽히지 않는다 — 글자 배지를 쓴다. 커피빈은 공식 아이콘이 16px favicon 하나뿐이라 글자 배지를 쓴다. 커피에반하다는 아이콘 경로(`/image/`)를 robots.txt 가 막아 받지 않고 글자 배지를 쓴다. 요거프레소는 공개 아이콘이 ICO 뿐이라 글자 배지를 쓴다. 커피베이는 아이콘 후보가 모두 404 라 글자 배지를 쓴다.

## 관련

- 관광지 ETL 실행법 → `place/ingest/README.md`
- 지리·POI·상품 시드 → `tools/seed/place/README.md`, `tools/seed/products/README.md`
- 주유소 수집 실행법 → `ranking/ingest/README.md`
- 결정 → `docs/adr/ADR-0056`(지리·POI) · `ADR-0065`(K-관광) · `ADR-0070`(콘텐츠 보강) · `ADR-0071`(행정구역 드릴다운) · `ADR-0081`(랭킹 리더보드)

## 10. 카페 주변 매장 — SOHO 상가정보 + 공식 지역 중심

[소상공인시장진흥공단 공식 안내/Swagger](https://www.data.go.kr/data/15012005/openapi.do),
2026-10-21 CLI 확인. 이용허락범위 제한 없음, 갱신 메타는 실시간이며 실제 매장 반영 속도 보장은 아니다.
키는 data.go.kr 활용신청 `serviceKey`: 환경 `SOHO_API_KEY`, Secret
`ranking-ingest-secrets/soho-api-key`. 기존 `tools/seed/place/normalize_pois.py`의
`DATA_GO_KR_KEY`는 로컬 대체 참조만 허용하며 이 도구의 샘플 폴백은 사용하지 않는다.

전국 `smallUpjongList`로 카페/베이커리 분류를 확인한 뒤 `storeListInUpjong`의
`divId=indsSclsCd&key=...`를 페이지 끝까지 수집한다. 키는 한 번만 URL 인코딩하고 URL/응답 원문
예외를 로그에 남기지 않는다. 하루 1,000콜 예산(분류1+목록999), 실행 중 실패면 전체 공개 취소.
분류 코드뿐 아니라 bizesId/bizesNm/brchNm/주소/좌표와 **알려지지 않은 필드 포함 전체 원문**을 보존한다.
전국 원천에서 `cafe_stores.py` 의 `BRANDS` 에 있는 31개 브랜드만 투영하며 전국 모든 매장·전 지점의 판매 여부를 보장하지 않는다.
원천 기준일 미제공은 null, fetchedAt은 성공 수집일, projectionAsOf는 DB 반영일이다.

지역 대표 중심은 [기상청 단기예보 공식 안내](https://www.data.go.kr/data/15084084/openapi.do)의
2026-10-19 가이드(2610.zip)의 위경도 열이다. 원문 상위 행·파일 해시·다운로드 출처는
`ranking/ingest/src/data/cafe_areas.provenance.json`, 파생 272행은 `cafe_areas.json`에 둔다.
공공누리 출처표시 정책을 따른다. 읍면동 행정동코드와 법정동 코드를 섞지 않고 상위 시도/시군구만
사용한다. source의 행정개편 코드와 SOHO 코드가 다른 지역은 공개하지 않는다.
이어도 예보 전용 0,0 행은 제외했으며 수원 등 일반구·제주 행정시·세종 관계는 원문 상위코드로 둔다.

배치 `ranking-ingest-cafe` 가 매달 2일 04:00(KST)에 전체를 다시 받는다. 수집일이 90일을 넘으면 주변 탐색이
스스로 꺼진다. 초당 제한(429)은 간격을 두고 다시 부르고 그 밖의 실패는 이전 자료를 남긴다. 상시 파드에 외부 egress를 추가하지 않는다.
기존 ranking-ingest HTTPS :443 및 content 내부 호출 정책을 재사용한다. 사용자 요청 경로의 원천 호출은 없다.
