# ranking-ingest — 주유소 유가 수집 (ADR-0081)

**오피넷(opinet.co.kr)을 직접 부른다.** 공공데이터포털의 한국석유공사 항목은 `API 유형: LINK` 라
포털이 중계하지 않고 바로가기만 걸어둔 것이어서 포털 인증키(`DATA_GO_KR_KEY`)로는 부를 수 없다.

시군구 × 유종의 **최저가 상위 20곳**을 하루 1회 받아 적재한다. 외부 `:443` 을 부르는 것은
이 CronJob 파드뿐이다 — 상시 파드(code-dictionary)에는 egress 를 열지 않는다.

**사용자 요청은 오피넷을 부르지 않는다.** 오피넷 갱신이 일 단위라 실시간 호출은 같은 값을
받으려고 한도를 태우는 일이고, 외부 한도를 트래픽에 묶으면 인기가 생기는 순간 서비스가 죽는다.

## 실행

```bash
# 키 없이 적재 경로만 (샘플 7줄 → 주유소 6곳)
cd ranking/ingest && python3 -m src.main --job=gas-stations --file src/stations.sample.jsonl

# 실수집
export OPINET_API_KEY='...(오피넷 무료 API 키)...'
python3 -m src.main --job=gas-stations
python3 -m src.main --job=gas-boards      # 적재분으로 보드 스냅샷 생성
```

| 환경변수 | 기본값 | 용도 |
|---|---|---|
| `OPINET_API_KEY` | — | 오피넷 무료 API 키. 인증 파라미터는 `code` 다. 없으면 `--file` 경로만 동작 |
| `OIL_API_BASE` | `https://www.opinet.co.kr/api` | 원천 주소 |
| `RANKING_API` | `http://code-dictionary:8089` | 적재 대상. 카페 매장은 같은 파드의 저장 컨테이너 `http://localhost:8097` (ADR-0124) |

## 검증

```bash
scripts/ci/ingest-test.sh ranking   # 전체 테스트(운영 이미지와 같은 파이썬, Docker 필요)
cd ranking/ingest
python3 -m tests.test_katec    # KATEC → WGS84 골든 좌표 (PROJ 대비 4cm 이내)
python3 -m tests.smoke_test    # 가짜 API 로 수집 경로 E2E
```

전체 테스트는 모든 푸시의 `ci.yml` 과 이미지 빌드 직전(`images.yml`)에 돌고, 실패하면 이미지를 굽지 않는다.

## 좌표 — 이 잡에서 가장 조용히 틀리는 곳

원천의 `GIS_X_COOR`/`GIS_Y_COOR` 는 위경도가 아니라 **KATEC(TM128)** 이다. 값이 십만 단위라
위경도로 착각해도 그럴듯해 보이고, 그대로 저장하면 **지도 핀만 전부 어긋난다.**

- 변환은 여기(수집기)서 한다. 서버가 하면 원천 좌표계가 도메인에 새어든다
- **원천 KATEC 도 함께 보낸다** — 변환 규칙이 틀렸을 때 되돌릴 근거가 DB 안에 있어야 한다
- **이미 위경도로 온 줄은 변환하지 않는다** — 오퍼레이션마다 좌표 형태가 다르고,
  변환된 값을 또 변환하면 한반도 밖으로 날아간다
- 변환 결과가 한반도 밖이면 좌표를 비운다. 엉뚱한 핀을 조용히 찍는 것보다 낫다
- `pyproj` 를 쓰지 않는다 — PROJ 데이터까지 끌고 와 이미지가 수십 MB 커진다. 대신 표준
  공식을 직접 펴고 **PROJ 로 뽑은 골든 좌표**로 검증한다 (`tests/test_katec.py`)

## 유종 병합 — 나눠 보내면 지워진다

원천은 (지역 × 유종)으로 답한다. 적재는 **전체 동기화**라 유종을 나눠 보내면 뒤에 보낸
유종이 앞 유종의 가격 행을 지운다. `_merge_by_station` 이 주유소 단위로 합친 뒤 보낸다.

## 데이터셋의 범위 — 전국 전량이 아니다

현재 수집은 시군구 × 유종의 **최저가 TOP20** 이라, 우리가 아는 것은 **싼 주유소 상위 20곳**
(전국 약 5,000곳)이다. 개발가이드에 `주유소 판매가격정보(지역별)`(전량+가격)이 있으면
`OPERATIONS` 한 곳만 고쳐 전량으로 넘어간다(OQ-14).
"최저가 랭킹"이 목적이라 데이터셋이 목적과 겹치지만, **화면이 "전국 모든 주유소"라고
말하면 거짓**이 된다 — 경로 탐색 결과에도 이 범위를 명시한다.

## 한도

일일 한도가 문서에 공개돼 있지 않다(OQ-3). 한도 초과가 **HTTP 200 + 본문**으로 오는 경우가
있어 상태코드만 보면 성공으로 읽는다. 본문의 오류 코드를 보고 초과를 만나면
**그 실행을 즉시 멈추고 아무것도 적재하지 않는다** — 부분 적재를 남기면 다음 실행이 나머지를 지운다.

유료 오퍼레이션(**시도별** 평균가 · 상호 검색 · 기간별 통계)은 부르지 않는다.

## 출처 표기

화면에 **"출처: 한국석유공사 오피넷"** 을 표기한다. 보드 행이 `source_label` 로 들고 다니므로
화면 코드가 원천마다 분기하지 않는다.

## Cafe store snapshot

`python3 -m src.cafe_stores` — `SOHO_API_KEY` (local fallback `DATA_GO_KR_KEY`). Apply at
https://www.data.go.kr/data/15012005/openapi.do . Missing key exits 0 without sending fixtures.
The nationwide coffee/bakery source is paginated under a 1,000-call budget; any incomplete/empty/changing
response aborts without publishing. Raw store fields are retained separately from alias mapping.
The published SOHO API store-row schema has no dataset release-date field. When the source
release date has been verified, pass `--source-as-of YYYY-MM-DD` (or `SOHO_SOURCE_AS_OF`).
The collector includes this date in the bulk snapshot; ranking persists it and exposes it through
capability and nearby responses as the 매장 자료 기준일. Without that evidence the date stays null.
Neither collection time nor the separate area-center source date is substituted. Existing null
snapshots require a new complete publication with the verified release date; this does not backfill them.

A complete snapshot is sent once to `/internal/ranking/cafe/stores/bulk`, never in independent chunks.

Bundled official KMA representative centers are in `src/data/cafe_areas.json`, with all selected raw
source rows and provenance in `cafe_areas.provenance.json`. Only upper province/district codes occur.
Use `--areas <reviewed-manifest.json>` to replace the reference; do not use store averages or guessed codes.
Only district codes present in the current SOHO snapshot are exposed. Published-source row precision,
independent store coverage and operational privacy/load checks are mandatory release evidence.
The monthly CronJob `ranking-ingest-cafe` runs on the 2nd at 04:00 KST; `ranking.cafe.nearby-verified` remains false by default.

## 서울 카페 인허가 보충자료 — 로컬 수동 갱신

전국 SOHO projection을 **대체하지 않는** 읽기 전용 보충자료다. 공식 [서울 휴게음식점 인허가 OA-23059](https://data.seoul.go.kr/dataList/OA-23059/S/1/datasetView.do)의 전체 CSV에서 정상영업·알려진 브랜드·유효 서울 좌표만 추린다. 휴게음식점 등록 범위이므로 서울 모든 카페/제과점의 전량이나 실시간 영업을 보장하지 않는다. 음식점별 원문·전화·개인정보를 이미지에 넣지 않는다.

2026-12-27 자료: 원문 149,556행/69,872,615바이트(시트 화면의 `totalCount` 와 같음), SHA256 `d1ddb90c7b6278684eb45c0172b22e6f593927f77615de850c573e1f3ce1d7dd`. 반복 관리번호 323행은 최신 수정/갱신 버전을 우선하며 같은 버전 충돌과 핵심 필드 CP949 손상 4행은 제외한다. 유효 적격 4,817건/25개 구/38브랜드, gzip 179,940바이트, 디코딩 1,023,525바이트. 좌표는 **새 X좌표/Y좌표 EPSG:5179(GRS80)** → EPSG:4326이다. 구 `좌표정보(X/Y)`는 사용하지 않는다. 우지커피 구로항동점 허가 `3160000-104-2026-00105` 골든 좌표는 `37.4812699,126.8247170`이다.

갱신은 월 1회 또는 누락 신고 시 운영자가 로컬에서 수행한다. 상시 프로세스/스케줄/추가 파드/DB 변경/외부 유료 서비스가 없다. 앱 이미지에는 pyproj를 넣지 않는다. 공식 사이트 최신 CSV를 내려받고 페이지의 기준일·전체 행 수와 파일 크기/SHA256을 독립 확인한 뒤 아래 값을 **새 자료 값으로** 바꾼다. 다운로드 POST는 `https://datafile.seoul.go.kr/bigfile/iot/sheet/csv/download.do`, body `infId=OA-23059&srvType=S&serviceKind=1`이다.

```bash
python3 -m venv /tmp/cafe-license-tools
/tmp/cafe-license-tools/bin/pip install pyproj==3.8.0
cd ranking/ingest
/tmp/cafe-license-tools/bin/python -m src.seoul_cafe_supplement \
  --csv /path/to/OA-23059.csv \
  --output ../feature/src/main/resources/ranking/cafe/seoul-licenses.jsonl.gz \
  --expected-rows 149556 --expected-bytes 69872615 \
  --expected-sha256 d1ddb90c7b6278684eb45c0172b22e6f593927f77615de850c573e1f3ce1d7dd \
  --source-as-of 2026-12-27 --fetched-at 2026-12-27T13:52:49Z
/tmp/cafe-license-tools/bin/python -m unittest tests.test_seoul_cafe_supplement tests.test_cafe_stores tests.test_cafe_load
```

수집 실패/해시·행수 불일치/25개 구 미완성/90일 초과 원천/이전 기준일/30% 초과 감소/50% 초과 증가 시 기존 파일은 보존한다. 크기 상한은 12,000건, gzip 2MiB, 디코딩 8MiB다. 파일 교체는 fsync 후 atomic rename이며 이전 검증본은 `.previous.gz`로 유지된다. 새 artifact와 검증 결과를 리뷰하고 일반 서비스 배포 경로로만 반영한다. raw CSV 전체 업로드나 전국 SOHO 재적재를 하지 않는다.

서버는 UTF8 바이트와 primitive 공간 인덱스(0.01도 셀)만 보관하고 검색 셀에 해당하는 DTO만 만든다. 현재 retained primitive payload는 **1,139,137바이트/462셀**이며 셀 맵·헤더의 작은 오버헤드는 별도다. JVM GC 전후 3개 독립 인덱스 retained heap 측정은 인덱스당 **1,203,045바이트**였다(환경별 변동; 회귀 예산 8MiB). 요청마다 서울 전체 행을 JSON 파싱하지 않는다. 시작 시 손상/상한 초과 파일은 이전 검증본, 없으면 SOHO로 안전하게 폴백한다. **원천 기준일 90일 초과 시 보충 후보를 제외하고 EXPIRED 상태를 표시**한다(이전 검증본에도 동일). 전국 SOHO 후보/기존 상태 정책은 유지된다.

중복은 SOHO를 우선한다. 같은 브랜드·도로명 건물번호에 원천별로 한 곳씩이면 지점명과 좌표가 달라도(1km 이내) 한 매장으로 합친다. 한 건물에 여러 곳이면 지점명이 같을 때만 합친다. 지점명은 브랜드 별칭과 끝의 「점」을 떼고 비교한다. 같은 원천에서는 3m 이내에서 한 이름이 다른 이름의 뒷부분이거나, 한쪽이 최신 수집에서 빠진 옛 행이면 합친다. 지점명 없이 브랜드 이름만 있는 행은 같은 건물번호(서울 밖은 같은 주소) 25m 이내에 이름 있는 매장이 한 곳뿐일 때 층이 달라도 그 매장으로 합치고, 여러 곳이면 남긴다. 그 밖에는 서로 다른 호/층/동을 합치지 않고, 다른 브랜드는 어떤 경우에도 합치지 않는다. 항동 실제 1km 검증 fixture는 SOHO 12곳(부천 포함) + 서울 허가 10곳에서 6곳을 중복 제거하여 **16곳/10브랜드**, 추가는 하삼동커피 구로항동점·우지커피 구로항동점·메가 구로항동중점·메가 항동지식산업센터점이다. 행/지도/API의 보충 출처·기준일·허가번호로 확인할 수 있다.

## Official cafe menu and milk refresh

Decision: [ADR-0118](../../docs/adr/ADR-0118-cafe-official-incremental-refresh.md).
The OCI CronJob `ranking-cafe-drinks-refresh` uses the existing ingest image and
`content:8097`. It runs Sunday **03:15 Asia/Seoul**, forbids concurrent runs, and
has a 6,600-second pod deadline. The suspended store refresh job is separate.
No migration, credentials, new service, or additional storage infrastructure is required.

Deploy the backend containing `/internal/ranking/cafe/refresh` first, then rebuild
and release the ingest image containing both adapter modules and `cafe_refresh`.
Only then apply the OCI CronJob. An old backend cannot accept this contract; an
old ingest image cannot execute its command. This document does not authorize a
production write or deployment.

### Local inspection and first run

```bash
cd ranking/ingest
# Official HTTP reads + public catalogue reads; no internal POST.
python3 -m src.cafe_refresh --base-url http://localhost:8097 \
  --dry-run --report /tmp/cafe-refresh-dry.json
# Restrict inspection to selected exact brand slugs when needed.
python3 -m src.cafe_refresh --base-url http://localhost:8097 \
  --brands paulbassett --dry-run --report /tmp/cafe-refresh-paul.json
```

Omit `--dry-run` only for an authorized target. Set `--run-id` to retain the same
transaction identity when retrying the **same payload**. A changed payload with an
already committed run ID is rejected. Automatic timeout/5xx publication retries
reuse the same run ID and body. The report is atomically saved after every brand;
it contains collection status, discovered rows, actual changed rows, publication
status, observations, and errors. `publication=committed` means the audit request
was stored, including a source `failed`/`review` outcome; it does not mean every
discovery was published. Missing publication or all failed sources exits 1.

The default limits are four independent brand workers, at least 1.3 seconds
between requests to the same host (including the shared Mammoth host), 10 seconds
per HTTP operation, 1,500 requests and 64 MiB per brand, 4 MiB per response,
900 seconds per brand, and 6,000 seconds for the collection run. Internal API
publication allows 120 seconds, within the remaining deadline. Every redirect
hop is validated, counted and throttled. HTTP operations run in terminable
processes, so slow headers/body cannot bypass the absolute deadline. The parser
has a short grace period to return partial observations after fetch budgets close.

Collectors enumerate current official links each run. Detail URLs, including
POST URL+body identities, rotate after the durable cursor so bounded runs do not
restart forever at the first products. A budget-limited result is partial, never
an assertion that all products were refreshed. Ten reviewed native-product pages
are checked first, then index/discovery reads begin; these targeted checks do not
advance the discovery cursor.
Blocked or unparsed pages still produce source observations for review.
Coffee Bean store facts use the current public locator script to discover regions,
then districts and their actual store listings; no store IDs or names are seeded.
Only an explicit `StoreSoymilk: '1'` establishes a store-scoped soy observation.
The exact fetched district URL and the separate public store link are retained.
Broad locator queries are capped by the source and it offers no national total,
so counts mean unique stores examined/confirmed in discovered listings, never
complete national coverage. Menu and store-listing cursors persist independently.
Partial runs retain previous store positives with their original check dates for
at most 21 days; explicit `StoreSoymilk: '0'` withdraws the prior store observation.
The public view keeps all observed stores in one expandable list, without granting
any recipe-level milk eligibility.

Ediya's 2023-03-14 newsroom entry links a News1 report introducing oat
substitution for three named drinks. The collector follows only that exact
brand-published link and its verified article redirects, checks article identity,
publication date and the affirmative body statement, and preserves the finding
as historical named-product observations. The public link remains the Ediya
newsroom, accompanied by attribution to its selected report. This dated evidence
does not establish current options, fees, stock or nutrition after substitution.

### Internal adapter and API contract

`src/cafe_brands_a.py` and `src/cafe_brands_b.py` expose `BRANDS` with official
`seeds`/`hosts`, and `collect(brand, fetch, previous) -> dict`. `previous` is the
public camelCase catalogue for exact matching only; do not round-trip its
potentially corrected nutrition into raw source storage. `fetch(url, *, data=None,
headers=None)` returns bytes. `fetch.order_urls` and `fetch.order_requests` apply
fair detail-page rotation.

The result has `rows`, `milk`, `observations`, `status`, and `details`.
`status`, `details.menuStatus`, and `details.milkStatus` independently use
`ok`, `partial`, `review`, `failed`, or `unknown`. Rows are complete new
`CafeDrinkUpsertItem` objects, or `{drinkKey, fields, sourceUrl, checkedAt}` patches
with only freshly observed nonidentity facts. Patches may contain a rawNutrition
subset; it merges into raw source facts. Unknown/null fields do not erase known
facts. Brand/menu/temperature/size/caffeine identity cannot change in a patch.

The runtime normalizes these into `POST /internal/ranking/cafe/refresh` envelopes
with `runId`, `brandSlug`, independent statuses, `rows`, `milk`, `observations`, and
`details`. Exact recipe milk entries include `drinkKey`, `sourceUrl`, `checkedAt`,
`scope=recipe`, status (`verified`, `unavailable`, `native`, `unknown`), explicit
`options`, literal source `quote`, temperature, size, volume, primary nutrition,
and caffeine status. Brand/store milk announcements remain observations. They
never create menu positives. Optional observation object values are omitted when
unknown, including nested metadata; typed recipe nulls retain their meaning.

The backend validates exact source+identity+serving+nutrition associations and
keeps lactose-free/oat linked recipe keys when renewing established evidence.
Missing/blocked pages do not mean unavailable. A changed source recipe without
fresh exact evidence becomes unknown only if it previously had evidence. Low-fat
alone does not satisfy alternative-milk filters. No medical suitability is inferred.

`GET /internal/ranking/cafe/refresh` returns bounded latest summaries (up to ten
observations per brand). `GET /internal/ranking/cafe/refresh/{runId}/{brand}`
returns that retained run's full report and proposed review deltas. Inspect
`reviewRows`, `errors`, `reviewProposals`, and `milkReviewProposals` before manual
approval. New all-undisclosed menus, normalized-name ambiguities, same-product
identity drift, and correction conflicts do not automatically update public rows.

Persistence uses existing `ranking_admin_record` kinds: `CAFE_REFRESH` (last eight
per brand), `CAFE_REFRESH_LATEST`, `CAFE_MILK` (current exact evidence), and one
`CAFE_MILK_VIEW` compact public snapshot. The snapshot omits observation quotes and
is parsed only when its payload changes. Individual evidence expires after 21
days; failed brand runs do not blanket-expire fresh sibling evidence. Neither
search nor detail calls the official sites. Unobserved menus are never deleted.

### Native milk recipes and scoped evidence-only staging

`GET /api/v1/ranking/cafe/drinks?nativeMilkOnly=true&milkOption=oat` selects
exact native recipes; omit `milkOption` to select any supported native milk.
Accepted types are `oat`, `soy`, `almond`, and `lactose-free`. The response retains
`milkOptions.status=native`, `nativeMilk`, source URL and observation date, with
empty substitution `options`. Native mode and `verifiedAlternativeMilk=true`
together return 400. Outside native mode, `milkOption` retains its existing
verified-substitution behavior. The same parameter is supported by named menu
comparison; normal filters, full counts and grouping remain server-side.

`src/data/cafe_native_sources.json` contains ten reviewed first-party URLs and
exact product headers. The weekly `cafe_refresh` runtime checks them through the
same bounded host-serialized transport before ordinary discovery. Each positive
requires an ingredient statement inside the matched product subtree plus a
freshly parsed serving/nutrition tuple identical to the existing catalogue.
Names, neighbouring menu descriptions, and opaque IDs alone grant nothing.
The Venti page currently proves only the large iced serving, not its jumbo
serving. Coffee Bean's English “Cold Brew” denotes brewing, not an ICE serving
label. Starbucks requires the exact JSON-LD product SKU/URL, its own description
or an explicitly linked WebPage description, and its official representative
size. Dunkin validates category identity, each variant's own description and
nutrition, and the gram serving amount; gram values never become ml. Current
Dunkin ES/DC variants are renewed; absent IB variants remain unconfirmed.
Venti cells labelled by temperature or size become one recipe per label; an
unlabelled value is not shared between them, except caffeine printed once for the
whole drink. An unlabelled Venti table counts as iced only when the page says the
HOT values are published in the notice, or the name itself says so. The new-menu
tab also lists food, so an unknown product there needs a drink name to be added.
Milk allergens are retained; no dairy-free or medical claim is inferred.
A checkpoint retains targeted results even if ordinary collection times out.
Existing verified substitution evidence takes precedence over native evidence.

The separate staging command reads full existing recipe records and official
HTTPS pages and saves incremental request bodies locally. It has no publication
code and never sends nutrition rows:

```bash
cd ranking/ingest
python3 -m src.cafe_native --catalogue /tmp/catalogue.json \
  --report /tmp/native-staging.json
# Optional exact scope: --brands coffeebanhada,mega,paik
```

The catalogue is a list of public full recipe responses, or an object whose
values are such lists. Duplicate stable keys are consolidated. Review each
report entry's `milk`, quotes, observation hashes and exact tuples. After the
backend contract and ingest image are released with approval, send each approved
entry unchanged to `POST /internal/ranking/cafe/refresh` through the authorized
internal publication path; never use replace-brand `/drinks/bulk`. Retrying uses
the same run ID and identical body. Verify `changedRows=0`, `publishedMilk`, and
`errors=[]` via the run-specific GET endpoint before checking public results.
If the catalogue has changed, collect again rather than weakening associations.

These bodies carry `details.evidenceOnly=true`; the server permits only empty
nutrition rows and native milk observations in that mode. It adds the ordinary
bounded run history and updates only relevant per-recipe milk records and the
compact milk view. Prior `CAFE_REFRESH_LATEST` and `CAFE_COLLECTION_VIEW` payloads
remain byte-identical, preserving unrelated brand/store facts, prior dates and
the weekly discovery cursor. Prior evidence dates are never renewed by copying
collection observations. The regular weekly run still publishes its own normal
collection summary and source deltas independently.

### Focused verification

```bash
python3 -m unittest tests.test_cafe_native tests.test_cafe_refresh tests.test_cafe_load \
  tests.test_cafe_brands_a tests.test_cafe_brands_b
# From repository root:
./gradlew :ranking:feature:test --tests com.kgd.ranking.RankingAdminAcceptanceTest \
  --tests com.kgd.ranking.CafeMilkEvidenceTest \
  --tests com.kgd.ranking.CafeDrinkServiceTest \
  --tests com.kgd.ranking.CafeNearbyServiceTest
kubectl kustomize k8s/overlays/oci-arm > /tmp/oci-rendered.yaml
```

Rollout verification must also use a seeded MySQL instance: preserve effective
admin corrections, replay the same and next-week IDs, retain unobserved rows,
compare public exact typed milk filters/detail annotations, renew same-product
sibling sizes, revoke/undo evidence, and apply a real multi-brand capture. Compare
actual changed rows with discoveries; review or failed collection is not new
published data. Use production writes only after separate release authorization.
