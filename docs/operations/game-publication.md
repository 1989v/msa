# Static game publication and catalog registration

The games repository is a real submodule at `portal-fe/public/games`. A static upload alone is not a public catalog release. The images workflow validates the pinned child checkout before building images. Every new top-level directory must declare its intent in `publication.json`.

The frozen `scripts/game-publication-legacy.json` records directories that existed before this gate. It is not a publication list. Do not add new uploads to it. Existing drafts, aliases and retired games are not discovered or promoted from their folders or old metadata files.

## Public release

1. In the child checkout, include `publication.json` with `{"visibility":"public","migration":"V126__seed_my_game.sql"}`. Select an unused Flyway version in the parent.
2. Include `metadata.json` following `bankshot-poc/metadata.json`: canonical slug, Korean and English title/description, genre, tags, `IFRAME` load type, `BETA` or `PUBLISHED` initial status, orientation (`LANDSCAPE`, `PORTRAIT`, `BOTH`), mobile support, real entry HTML and thumbnail. Paths must belong to this upload folder. The public slug may differ from the folder.
3. In the parent, add the canonical slug to `publicGameSlugs.mjs`, the catalog fixture, and a source-backed bilingual entry to `gameGuideCatalog.mjs`. Record the actual guide edit date in `gameContentDates.mjs`. Keep the registry/guide/fixture parity tests.
4. From the parent root, run `node scripts/game-publication.mjs --write`. Commit the generated migration. The command refuses to replace an existing migration with different SQL. For metadata changes, select a new migration version in `publication.json` and generate another migration.
5. Run `node --test scripts/game-publication.test.mjs`, `node scripts/game-publication.mjs`, the scoped portal catalog/SEO tests, `tsc -b` in portal-fe, the UI copy gate, and the game schema integration tests with local MySQL/Testcontainers.
6. Commit the child, then commit the parent with that exact child pointer and migration. Publishing the child commit and parent is an operations step requiring the owner's approval. The child commit must be reachable remotely before the parent pipeline can check it out.

The generated registration is idempotent by unique slug. On repeat upload it updates display metadata, keeps the original `released_at` and `created_at`, keeps counters, and **does not change an existing row's status**. Suspended or retired rows remain private. Intentional restoration of a retired game requires a separately reviewed status change. Public games join ordinary API sorting and homepage requests; no manual collection slot is needed.

## Direct-only upload

Use `{"visibility":"direct-only","reason":"Unlisted prototype for review"}`. This explicitly opts out of catalog registration and SEO discovery. Do not add its slug to the public registry. The files still have a direct static URL; this is not access control.

## Deployment ordering and verification ownership

A child pointer bump now selects `content` as well as `portal-fe` and `woodland` images. `content` owns game Flyway migrations. A parent-only catalog migration also selects content through the existing topology rules.

Frontend prerendering reads the **live API at image build time**. Building content and portal images together does not mean the new migration is already live. The release owner must first apply/verify content, then rebuild portal-fe after the new public detail and sorted list are visible. This is the existing game service release contract; this gate does not contact production or alter rollout ordering. Without the second frontend build, live SPA lists will update but initial detail HTML and sitemap can remain stale.

For Bankshot, verify `/api/v1/games/bankshot`, every page of `?sort=new`, homepage New Games, `/games/bankshot` and `/en/games/bankshot`, their canonical/hreflang/sitemap entries, and the entry `/games/bankshot-poc/index.html`. `bankshot-poc` is the asset directory, not another public catalog slug. Verify favorites, genre/tag filters, load-more, back navigation and both themes/viewports in the parent-owned browser session.

Implementation copy check: the sort button `이번 주` sends `sort=trending`; `인기` sends `sort=popular` (the existing recent-three-month ranking). Other action/state copy and favorite behavior are retained. The new Bankshot introduction is fixed informational copy verified against its entry help and career implementation.
