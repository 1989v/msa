<!-- source: ranking/feature/src/main/kotlin/com/kgd/ranking/application/cafe/service/CafeShortcutService.kt, ranking/feature/src/main/kotlin/com/kgd/ranking/infrastructure/popularity/RedisCafeShortcutCounts.kt, portal-fe/src/pages/rank/CafeQuickCompare.tsx, portal-fe/src/pages/rank/useCafeViewport.ts -->
# ADR-0116 — Cafe anonymous daily shortcut counts

- Status: Accepted (user-approved bounded shared aggregate, 2026-12-05)
- Scope: ranking/content; existing shared Redis; gateway public-write admission

## Evidence and decision

The first-party portal event pipeline (`portal-fe/src/analytics/tracker.ts`, analytics `EventCollectController`) requires visitor/session/view identifiers and has no CAFE events or cafe popularity reader. The old cafe menu order came from catalogue brand coverage, not user behavior. It must not be labeled observed popularity. We reuse content's existing `StringRedisTemplate`/Redis connection without new infrastructure, database schema, worker or schedule. No external analytics/AI usage export is enabled.

`GET /api/v1/ranking/cafe/shortcuts` returns 8 fixed representative terms, aliases and separate accepted SEARCH/SHORTCUT counts. It reads **the previous Asia/Seoul calendar day**, sorts combined counts descending, and uses fixed catalogue order for ties/unobserved terms. Current-day counts cannot change today's order. `source` is SHARED_DAILY only when observations exist; COLD_START/UNAVAILABLE explicitly use recommendation labels. These are anonymous accepted search/menu-selection counts, **not distinct users**. No fabricated counts, personal-only ordering or catalogue coverage proxy is used. The frontend refreshes at the next KST day and on a stale focus.

`POST /api/v1/ranking/cafe/shortcut-use` accepts only `{term: allowlistedCode, action: SEARCH|SHORTCUT}`. No raw query, location, user/session/view ID, cookie-derived identity or event ledger is stored. Only explicit Enter submission or menu/autocomplete/curation-menu selection with a successful nonempty catalogue result counts; typing, impressions, sorting, retries and unsupported searches do not. Type/condition curation changes filters and is not mislabeled as a menu selection. Aliases resolve locally to an allowlisted code; raw text is never sent to this endpoint. Tab-memory dedup is bounded to 16 term/action pairs per KST day; failed writes are not automatically retried. This does not claim cross-device distinct-user dedup.

Amendment (2027-01-01): the event pipeline now receives cafe screen events (ADR-0095 §8) with the existing anonymous visitor and session keys. Those events carry no search text, term code or location, and this shortcut endpoint is unchanged: it still stores counts only.

## Bounds and admission

One Redis hash/day, fixed 16 action fields plus `_total`; 3-day TTL, atomic Lua increment+expiry, shared 100,000 accepted actions/day cap and defensive per-field saturation. At most about 3 small hashes (a few KiB); no durable per-search objects. A rejected cap hit does not extend expiry. Reads/writes fail softly without blocking catalogue search; unavailable data has null counts, not false zero observations.

A dedicated gateway POST route precedes the broad ranking route and reuses the existing transport-IP token bucket (1 token/s, burst 5; roughly 10-second limiter-key TTL). It introduces no tracking identity; transport IP is transient admission state only and never enters the ranking aggregate. A constant-memory controller guard permits at most 20 operations/second per process even for direct traffic or gateway Redis failure; bots and explicit cross-site requests are discarded. These bounds protect the free instance; anonymous counts are best-effort usage signals, not fraud-proof votes, and admission may undercount bursts.

## UX and viewport

One visual search field places the large near-me switch inside the left edge. A single horizontal scroll/snap representative rail appears only before active text; active autocomplete is at most 3 canonical names. Home curation is open: 4 core types in balanced grids, 3 image menu cards, 3 condition cards. Essential controls are direct large labeled controls, no encompassing advanced accordion. The existing full numeric filter route and clear/removal behavior remain.

Input/select text is at least 16px to prevent focus zoom. User-requested cafe-only viewport restriction, `touch-action: pan-x pan-y`, non-passive pinch guards and same-target noninteractive double-tap protection apply only within cafe. Rapid distinct button taps and single-finger page/carousel scrolling are not swallowed. Exact prior viewport metadata is restored on navigation/unmount. Browser accessibility overrides can still permit zoom; other services are unaffected.

## Verification

Local tests cover shared prior-KST-day ordering, ties/cold/unavailable states, canonical spellings, admission bounds, existing-IP route selection, frontend committed-event dedup, no typing/impression counts, curation taps, rapid select/clear and scoped viewport cleanup. Actual local Redis Lua probe: separate action increments, 259,200-second TTL, single hash, and rejection after shared 100,000/day cap. It used an ephemeral Unix socket; no production counter write or deployment was performed.
