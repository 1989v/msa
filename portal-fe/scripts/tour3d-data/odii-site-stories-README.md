# Destination Odii story collection

This collection is separate from the existing point transcripts in `public/dioramas/odii`.
`odii-site-bindings.csv` records the 39 audited destination/theme matches. The builder requires an exact catalogue title and verifies language, theme, theme-language, and story IDs against each local snapshot filename. No coordinates or point bindings are published. Titles and scripts are rendered as React text, never HTML. Existing TourAPI descriptions remain in place.

Update using reviewed local API snapshots (arrays of official story records with `langCode`, `tid`, `tlid`, `stid`, `stlid`, `title`, `storyTitle`, `script`). Keep private credentials and raw response caches outside the repository. The builder has no network mode:

```sh
python3 portal-fe/scripts/tour3d-data/odii_site_stories.py \
  --csv portal-fe/scripts/tour3d-data/odii-site-bindings.csv \
  --cache /absolute/path/to/reviewed-snapshots
python3 -m unittest discover -s portal-fe/scripts/tour3d-data -p 'odii_site_stories_test.py'
cd portal-fe && npx vitest run src/pages/place/__tests__/PlaceOdiiIntro.test.tsx
```

Public files are `public/destination-stories/{siteId}-{ko|en}.json`; the small bundled availability index is `src/pages/place/odii-site-stories.json`. The native details panel requests a same-origin file only after expansion. Each title separately reveals its full text. Missing English uses a labeled Korean original. Missing destinations are omitted. Failed requests show a status message; closing and reopening retries.

Verified 2026-12-29: **39 destinations, 89 Korean stories, 82 English stories**. Seongsan Ilchulbong `en / tid 233 / tlid 650 / stid 969` contains the reviewed literal poem title `<The Good Old Seongsanpo Sea>`; only that exact identity and title are normalized to Unicode angle brackets before shared sanitization. All other unsupported markup fails the build before publication. The source title `도담상봉` is retained verbatim from the official 도담삼봉 theme (tid 3148), rather than silently corrected. Theme membership covers surrounding places too (for example Daewangam/Seuldo); the UI explicitly describes destination and surrounding stories and does not position them on the map.

UI behavior/copy:

| Control/state | Behavior | Korean copy |
| --- | --- | --- |
| Destination details | Opens collection and requests its local text | 오디 관광지 이야기 읽기 |
| Story summary | Opens the selected source text | Official story title |
| Loading | Request in progress | 이야기를 불러오는 중… |
| Failure | Request failed or validation rejected | 이야기를 불러오지 못했습니다. |

Source and rights: Korea Tourism Organization Odii, [official API listing](https://www.data.go.kr/data/15101971/openapi.do), audited as no usage restrictions. No audio, imagery or third-party recordings are included here.

## Nationwide four-language snapshots

`odii_national.py` is the offline incremental exporter for the 78 reviewed site/theme bindings in `odii-national-reviewed.json`. It consumes complete official `themeBasedList-{ko,en,jp,cn1}.jsonl` and `storyBasedList-{ko,en,jp,cn1}.jsonl` snapshots in a local directory. Each line is one original public item; keep raw caches and API credentials outside the repository. No network or scheduled task is installed by this exporter.

```sh
python3 portal-fe/scripts/tour3d-data/odii_national.py --cache /absolute/path/to/odii
python3 -m unittest discover -s portal-fe/scripts/tour3d-data -p 'odii*_test.py'
```

For an authorized future snapshot fetch, use official Odii `themeBasedList` and `storyBasedList`, four language codes `ko`, `en`, `jp`, `cn1`, 1,000 rows per page and no theme filters. Establish a small explicit request cap and throttle before fetching. Validate every page and require stable `totalCount` equal to the unique exact tuple count before replacing each complete local JSONL snapshot. Do not reuse the legacy theme-filtered downloader to claim national completeness. Refreshing the public artifacts is a separate offline command above; it does not commit or deploy.

The exporter verifies numeric theme/language/story identities against the theme snapshot and rejects conflicting exact tuples before writing. Missing theme membership and unsafe/missing transcripts are counted and omitted. It uses the shared `odii.clean_text` gate and the existing narrowly scoped Seongsan literal-title correction. Deduplication is per destination and locale by `stlid`, allowing the same story to serve multiple reviewed destinations. API `jp` and `cn1` map to UI `ja` and `zh-CN`. Existing safe files survive missing/invalid incoming records. The legacy `odii_site_stories.py` also preserves existing additional collections rather than deleting the national expansion; run the nationwide exporter last when refreshing both inputs. No point bindings or map positions are changed.

2026-12-30 offline export: 78 sites, 262 collections; 448 Korean, 431 English, 409 Japanese and 386 Simplified Chinese stories. Seven selected unsafe/missing transcripts omitted; one source story without a matching theme tuple omitted. All retained collections remain themed stories, not assertions of exact point location.

### Optional bounded source refresh

`odii_fetch_national.py` reproduces all eight complete public source snapshots with explicit opt-in. No network occurs without `--fetch`; the command only writes the local cache and never changes public artifacts. Supply `ODII_API_KEY` through the process environment, not command arguments. Percent-encoded keys are decoded once, redirects are refused, errors suppress credential-bearing URLs, timeout is 30 seconds and responses are capped at 8 MB. Default ceiling is 64 requests, 30 pages per endpoint/locale and one second between requests; there are no retries.

```sh
python3 portal-fe/scripts/tour3d-data/odii_fetch_national.py \
  --cache /absolute/path/to/odii --fetch --max-requests 64 --max-pages 30 --delay 1
```

The fetcher validates 1,000-row pagination, stable totals, locale and exact numeric theme/story compound identities. All four locales and both endpoints must complete before any previous snapshot is replaced. A request failure, malformed response, duplicate identity or exhausted budget leaves the prior snapshots intact. Atomic per-file replacements follow validation; a local disk failure during this final replacement may require rerunning the command. Orphan source stories are retained as source evidence and counted/omitted by the exporter. Run `odii_national.py` separately after reviewing downloaded snapshots. No scheduler is installed.
