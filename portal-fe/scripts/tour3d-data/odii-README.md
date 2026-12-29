# Official Odii transcript supply

Source and rights: https://www.data.go.kr/data/15101971/openapi.do
The Korea Tourism Organization dataset describes audio, scripts and photographs
and declares **no usage restrictions**. That grant belongs to this API dataset;
it is not inferred from Odii website pages or their footer. This pipeline only
redistributes matched script text. It never downloads or hosts audio/images.

The official portal's embedded Swagger declares:

- HTTPS `https://apis.data.go.kr/B551011/Odii/storyBasedList`
- Query `MobileOS=ETC`, `MobileApp=Tour3D`, `_type=json`, `langCode`,
  `tid` and `tlid` together, `pageNo`, `numOfRows=100`, `serviceKey`.
- Response `response.header.resultCode`, `response.body.totalCount`,
  `pageNo`, `numOfRows`, `items.item`.
- Item `tid`, `tlid`, `stid`, `stlid`, `langCode`, `script` (transcript).
  Website URL `sid` maps to `stid`; URL `slid` maps to `stlid`.

Existing point links define eligibility, not point titles or a keyword search.
Only exact `(langCode, tid, tlid, stid, stlid)` matches can supply a point.
There are 137 Korean and 127 English bindings in the current input.
A single themed response can satisfy many bindings. Groups are deduplicated.

## Reproduce

Python 3 standard library only. Obtain a key authorized for dataset 15101971;
a TourAPI key without the Odii service grant may be rejected. Put it in the
`ODII_API_KEY` environment variable through your normal local secret mechanism.
Never put keys in command arguments, tracked files or client bundles.
Both raw and URL-encoded keys are accepted.

```sh
python3 portal-fe/scripts/tour3d-data/odii.py --fetch --cache /tmp/tour3d-odii-cache
python3 portal-fe/scripts/tour3d-data/odii.py --cache /tmp/tour3d-odii-cache
python3 -m unittest discover -s portal-fe/scripts/tour3d-data -p 'odii_test.py' -v
```

`--fetch` refreshes all relevant groups from the official API. Without it the
command uses only the explicitly supplied local cache and cannot make a request.
Cache files contain documented data fields, never URLs with keys or error bodies.
Keep the cache outside the public tree and the repository. Preserve that cache
for reproducibility; a subsequent API refresh may return updated content.

The default bound is 100 requests total and 10 pages per theme/language, at least
0.3 seconds between requests, 25 second network timeout and 8 MB per response.
No automatic retries, redirects, fallback endpoints, whole-catalog crawl or
website scraping occur. Adjustable bounds cannot exceed 500 requests / 20 pages.
Failures stop the run with sanitized errors. Missing pages, changing counts,
duplicate identities, mismatched locales/IDs and malformed responses fail closed.
The provider may report `numOfRows` as the actual returned count (for example
28 for a requested capacity of 100). Both capacity and actual-count reporting
are accepted; the item count must still exactly equal the expected page size
from `totalCount`, including final partial and empty pages.

All groups and matched text validate before public output changes. Text must be
nonempty and at most 50,000 characters; line-break tags become newlines and HTML
entities decode to text. Korean book titles in single or double angle brackets
remain literal text, as in the official scripts. Other markup/control characters
are rejected. Render transcripts as escaped text, never as HTML. No summary,
translation, title-only substitute or silent truncation is published. An entirely
empty match cannot replace existing public data. Individual IDs absent from a
complete successful API snapshot are omitted and reported as missing.

Output is `/dioramas/odii/<siteId>.json` with `siteId`, dataset `source`, `rights`
and `stories`. Each story has `pointId`, `lang`, `tlid`, `slid`, and `text`.
`src/pages/place/tour3d/odii-available.json` is a sorted string array of site IDs
that actually have transcript files. A successful complete run removes stale
site files; no empty site documents are emitted. Files use atomic replacement;
a disk/permission failure during publication can still require rerunning the
same cached snapshot, so do not run this against a live published directory.

## Acquisition status

On 2026-12-29, after the operator applied for the separate Odii dataset, the
HTTPS endpoint returned successful `0000` responses. The sanitized official
snapshot contains 26 theme/language groups and 523 stories. An offline ingestion
of that snapshot matched **226 / 226 bindings**: 118 Korean and 108 English,
across 15 sites, with no missing IDs. The checked-in files contain these official
scripts and their dataset rights metadata; test fixtures remain confined to tests.

Earlier TourAPI credentials returned `SERVICE_KEY_IS_NOT_REGISTERED_ERROR` for
Odii. Access to this separate dataset is required even when `KorService2` works.
For future refreshes use the approved dataset key with the bounded `--fetch`
command above. Credential and account management remain with the operator;
this tool does not inspect local secrets. No audio or images were acquired.

## Suwon expansion (2026-12-29)

`guide-suwon.json` adds 19 reviewed buildings within the existing Suwon scene,
including Hwaseong Temporary Palace. Each uses a unique exact named OSM footprint
and a Korean/English pair with the same official `tid=352` and `stid`.
Existing Dongjangdae is retained once. No geometry is generated or modified.
The local source representative point is checked inside the published footprint;
rounded model rings allow a 2 cm tolerance. This is a dataset consistency check,
not an independent survey. Brief bilingual descriptions were checked against
the cached official scripts; full scripts remain in the separately loaded file.

`assemble.py` consumes this guide manifest on rebuild. For a focused refresh:

```sh
python3 portal-fe/scripts/tour3d-data/suwon_guides.py
python3 -m unittest discover -s portal-fe/scripts/tour3d-data -p suwon_guides_test.py -v
```

These focused checks require the existing local OSM evidence and Shapely 2.x.
Offline `odii.py` publication into a temporary directory matched all 62 Suwon
bindings (31 Korean + 31 English), with zero missing. Only the Suwon transcript
file was copied back. Total committed point bindings are now **264** (137 Korean
and 127 English) across the same 15 sites. No audio or image downloads occurred.

### Japanese and simplified Chinese offline snapshots

`odii_locales.py --cache PATH` rebuilds locale snapshots without network access.
Only explicit `--fetch` with `ODII_API_KEY` permits official data.go.kr Odii calls;
the request budget defaults to 100, pauses 300 ms between requests, and never
retries failed requests. API `jp` / `cn1` become guide `ja` / `zh-CN` and website
`ja` / `chs`. Destination snapshots preserve exact official theme/story IDs.
Map stories use reviewed existing stable IDs, with individually reviewed palace
Chinese aliases recorded in the script. Unsupported transcript markup is omitted.
No raw API credentials or request URLs are written to cache or public files.

2026-12-30 import: Japanese 39 themes / 356 stories / 131 exact map bindings;
simplified Chinese 40 themes / 333 stories / 134 map bindings. A theme story does
not imply a map location. Each localized point has at most one official story.
