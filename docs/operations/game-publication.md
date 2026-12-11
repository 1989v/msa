# Metadata-driven static game releases

The real games repository is pinned by `portal-fe/public/games`. A publisher adds the game files and **one `metadata.json`**, then the release owner records that child commit in the parent. No SQL filename, manual SQL generation/commit, public-slug edit, or authored guide is needed for a new title.

## Publication input

Follow `bankshot-poc/metadata.json`: canonical `slug`, Korean/English title and description, `genre`, existing taxonomy `tags`, `loadType: "IFRAME"`, initial `status: "BETA"` or `"PUBLISHED"`, `orientation: "LANDSCAPE"`, `"PORTRAIT"` or `"BOTH"`, `supportsMobile`, and real local entry HTML and raster thumbnail URLs under the upload folder. The public slug may differ from the asset folder. Bankshot uses slug `bankshot`, entry `/games/bankshot-poc/index.html`, and tags `multiplayer`, `physics`, `beta`.

For a direct-only prototype, `{"status":"DIRECT_ONLY"}` is sufficient. No justification is required. Include its earlier canonical `slug` when withdrawing an already indexed title; the generated resource makes an existing public row DRAFT. Keep this descriptor when retiring/removing its playable files. These files are still reachable through direct static URLs; this is not access control.

New folders with `index.html` fail the release gate without metadata. Shared assets/helpers without a playable entry need no fake release declaration. `game-publication-legacy.json` freezes historical static folder exemptions and is **not** discovery input. Do not add new titles to it. The two incompatible pre-contract manifests (`last-lift`, `sheath-watch`) remain on their existing versioned seeds; all other folders need an explicit valid manifest to join the generated catalog.

## Normal build paths

- `:game:feature:processResources` invokes the offline Node generator and writes `build/generated/public-game-resources/gamedb/migration/R__public_game_manifests.sql`. Normal feature JAR/content packaging includes this stable repeatable Flyway resource. Node and the pinned games checkout are required locally as in CI. Nothing is generated into tracked migrations and no production database is accessed at build time.
- `render-content.mjs` (normal frontend build/dev/Docker/CI preparation) derives ignored `src/seo/generated/publicGames.json`. The lightweight public route set unions historical routes with these manifests. Richer bilingual guides remain optional. Sparse frontend CI fetches all top-level metadata; full asset validation runs in the image gate. Gradle/CI resource packaging needs only metadata; the JVM jobs fetch the pinned metadata with sparse checkout.
- The image job validates all upload metadata before building. A gitlink update compares metadata fingerprints at the old/new child commits: game code alone rebuilds frontend images; publication changes also rebuild content. Generator source changes select content too. Existing tracked SQL still uses the normal topology rule.

The repeatable SQL is deterministic in folder order. Flyway applies it automatically when metadata changes. New titles receive a first release time and enter ordinary public API sorts/homepage queries. Existing rows retain release/creation dates, status, play/rating counters, and existing stats. Display metadata and tag maps update; unchanged rows retain content update dates. A suspended, retired or DRAFT row is never promoted by an upload. Reintroducing a retired title needs a separately reviewed state change. UTF-8 hex SQL literals preserve apostrophes/backslashes independent of MySQL string escaping mode; empty tags clear tag maps safely.

Deployed versioned migrations through V124 remain immutable. The unshipped local V125 hand seed was removed; Bankshot is supplied by the real generated repeatable resource.

## Initial HTML and rollout boundary

The image workflow compares old/new pinned games revisions and passes the small JSON `GAME_FIRST_PUBLICATIONS` list as a frontend Docker build argument. Only newly declared public slugs absent from previous metadata and the historical public registry may bootstrap readable bilingual static detail/list HTML, canonical/hreflang and sitemap entries. Bankshot is explicitly new against the pre-release games pin `147f4765e7e2c3167cd68f57c8597ccd42c3f38e`. On the next rollout the same declaration is pre-existing: if the API omits it (including an administrator suspension), it stays absent from initial HTML and sitemap. Existing API records keep their authoritative copy, dates, counters and state. All catalog API pages are read even when the server caps page size.

No proven prior revision (local builds, manual rebuilds without a before commit) means an empty bootstrap list and ordinary SPA fallback for absent titles. A publisher needs no extra deployment step: a normal main push supplies the proof automatically. Live play still waits for content readiness. `DIRECT_ONLY` with a canonical slug withdraws an existing public row and static discovery; public replay never promotes DRAFT or SUSPENDED rows. Unrelated folders cannot claim legacy public slugs, including unlisting claims.
Operations, publishing and browser verification remain with the release owner. Publish the child commit before the parent referencing it. Verify Bankshot's public detail, complete paged `sort=new` API, homepage New Games, `/games/bankshot`, `/en/games/bankshot`, and `/games/bankshot-poc/index.html`. Check light/dark responsive layout and favorites in the parent-owned browser session.

## Catalog behavior and scoped checks

Home TOP6 “More” uses `?sort=trending` (weekly), which shows a flat ordered tile grid. Explicit `popular` retains the existing 90-day ranking. Generic `/games` retains curated browsing. Shared catalog tiles keep beta/Roblox badges and sibling favorite buttons; sort, tag, genre, language, paging and near-term back/scroll restoration remain. Global cached results expire after five minutes without extending freshness on reads.

Run `node --test scripts/game-publication.test.mjs`, the scoped game home/catalog/cache/SEO tests, `tsc -b`, the UI-copy gate, and `:game:feature:test --tests '*GameSchemaIntegrationSpec'` with local MySQL/Testcontainers. They cover metadata-only discovery, helper/legacy exclusions, deterministic resource generation, code-only fingerprint stability, real SQL escaping/empty tags, new-release ordering, existing metadata updates, preserved dates/counters/private status, initial HTML without authored guides, weekly “More”, flat sort markup and cache expiry.
