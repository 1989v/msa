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
