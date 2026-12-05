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
