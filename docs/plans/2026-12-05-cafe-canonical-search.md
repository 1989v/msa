<!-- source: portal-fe/src/pages/rank/CafeQuickCompare.tsx, portal-fe/src/pages/rank/CafeNearby.tsx, ranking/domain/src/main/kotlin/com/kgd/ranking/domain/cafe/model/CafeSearchNames.kt, ranking/feature/src/main/kotlin/com/kgd/ranking/application/cafe/service/CafeShortcutService.kt -->
# Cafe canonical search

Approved implementation: one inline search at `/cafe`, accessible nearby scope switch beside the input, persistent map during nearby states, 500m default, curated shared search aliases. First visit promotes nearby without requesting location. Only the opt-in scope bit is remembered; a restored nearby choice requires an explicit current-location action. Coordinates stay in component memory and never enter URL/storage/map props.

`/cafe/search` and `/cafe/results` preserve every query criterion when redirecting to `/cafe`. `/cafe/filter`, exact menu comparisons, recipe detail keys, serving options and back links remain useful. Typed input debounces outside IME composition; Enter and at most three canonical suggestion chips update inline results. All matching per-brand menus remain selectable; selected eligible recipes are sorted globally before paging. Secondary nutrition/brand/temperature controls remain available. Current location, radius, branch names/distances/directions and map require no disclosure.

API contract changes (same response shape): `/api/v1/ranking/cafe/drink-names` aggregates canonical alias name, **distinct** brand count and row count in SQL before the existing 20-name limit. SQL search and exact-name variants share that expression. 말차/녹차/matcha/green tea are search equivalents, with latte and common coffee English spellings supported; existing 라테/마키아또 spelling normalization stays. Real `menuName`, persisted `drinkName`, serving variants and detail keys are never rewritten. Default omitted nearby `radiusKm` is now 0.5; explicit 1km/3km remain supported.

Verification includes real H2 Querydsl alias grouping with >20 source names, same canonical national/exact/nearby recipes, no automatic location on first/restored visits, inline input/Enter/chips, old URL criteria, persistent map across pending/error/empty/menu/sort, permission fallback, eligible variant invalidation, global paging, and detail size/back/focus restoration. Older tests asserting separate search/result screens or a hide-map control were replaced with these canonical-flow regressions. Local tests/build only; no browser control, usage export, publishing or deployment.

Worktree: `/Users/gideok-kwon/IdeaProjects/msa-cafe-quick-ranking`. Parent owns review and any later integration/deployment approval.

Verified locally:
- `./gradlew :ranking:feature:test --tests '*Cafe*Test' --console=plain` — BUILD SUCCESSFUL; 73 tests, zero failures.
- `npm test -- --run src/pages/rank/__tests__/Cafe*.test.* src/pages/rank/__tests__/cafe*.test.*` — 12 files passed, 121 tests passed.
- `npm run build` — includes `tsc -b`, Vite and static route/SEO generation; successful.
- `git diff --check` — clean. Independent review cleared catalogue retry, focus/scroll restoration and matched-menu discoverability findings.

## Follow-up UX: inline field and observed daily shortcuts

See ADR-0116. New work reuses existing Redis for a fixed-size anonymous accepted-search/menu-selection aggregate, without the identifier-bearing general analytics pipeline. The home now has an inside-left switch, horizontal representative shortcut rail, open 4-type/3-menu/3-condition image curation, direct essential controls and one in-field clear. Active queries omit home rail/curation and explicit selections focus/scroll current results. Cafe-only best-effort browser zoom restrictions restore the prior viewport outside cafe. Unified routes, aliases, maps, 500m defaults, serving choices and back/focus restoration remain.

Follow-up verified: ranking cafe suite 78 tests, gateway ShortLinkRouteSpec 11 tests, frontend cafe/viewport suites 129 tests in 14 files. Actual local Redis probes verified the atomic aggregate and Spring Gateway Lua limiter; no production counters were written. `npm run build` includes the portal project-reference typecheck and static artifacts. Review cleared admission, aliases, compact curation and explicit result focus.

## 검색 결과에서 내 조건에 맞는 음료 고르기

연유라떼를 검색한 사용자가 브랜드 홈페이지를 열지 않고도 당류가 가장 낮은 메뉴와 카페인이 가장 낮은 메뉴를 각각 찾을 수 있어야 한다. 결과 상단에 당류·카페인·칼로리별 최저 수치와 브랜드를 보여주고, 같은 수치를 해당 카드에도 표시한다. 최고값은 사용자가 켠다. 시안의 메뉴명과 숫자는 설명용이며, 제품 화면은 실제 브랜드 레시피에서 계산한다.

- **비교 범위**. 현재 검색·브랜드·온도·사이즈 조건에서 브랜드별로 선택된 레시피를 모든 결과 페이지에 걸쳐 비교한다. 같은 음료를 여러 지점에서 찾았어도 한 번만 센다. 내 주변은 선택한 반경 안에서 비교한다. 총 메뉴 수와 1회 제공량 또는 100ml 기준을 명시한다.
- **수치와 배지**. 각 성분을 독립적으로 계산해 공동 최저·최고에 해당하는 모든 카드에 배지를 붙인다. 공개된 0은 비교에 포함한다. 미공개 성분과 용량을 확인할 수 없는 100ml 값은 제외한다. 비교 가능한 메뉴가 적을 때 그 수를 알린다.
- **조건 우선순위**. 당류, 카페인, 칼로리와 주변 매장 거리를 선택할 수 있다. 복수 조건은 첫 번째 기준의 값이 같을 때 다음 기준을 적용한다. 여러 성분을 함께 비교하는 방식에서는 우열을 가릴 수 없는 메뉴를 같은 후보군으로 보여준다. 확인 가능한 수치, 정렬 기준과 동률을 설명한다.
- **검수 예시**. 같은 검색에서 제공량·온도·대표 레시피·지역 반경을 바꾸면 요약과 카드 배지가 함께 바뀌어야 한다. 다음 페이지의 메뉴가 최저일 때에도 첫 페이지 요약에 포함하고, 표시를 반올림해 같아 보이는 서로 다른 값을 공동 최저로 처리하지 않는다.
