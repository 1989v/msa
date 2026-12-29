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
There are 118 Korean and 108 English bindings in the current input.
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

All groups and matched text validate before public output changes. Text must be
nonempty and at most 50,000 characters; line-break tags become newlines and HTML
entities decode to text. Other markup/control characters are rejected. No summary,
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

The initially checked-in empty availability manifest means **no API transcripts
have been acquired**. It is not a transcript placeholder, and does not claim that
all linked stories are unavailable from the provider. Test text exists only in
unit tests. Actual content requires a successful authenticated fetch.

## Acquisition status and authorization recovery

On 2026-12-29, both existing local TourAPI accounts successfully called
`KorService2` but the Odii endpoint returned
`SERVICE_KEY_IS_NOT_REGISTERED_ERROR`. A working TourAPI key alone therefore
does not establish access to this separate dataset. No production transcripts
were acquired, and availability remains empty (0 / 226 bindings).

Recovery: sign in to the public data portal, open the dataset URL above and use
its development application (활용신청) to request access to **한국관광공사_관광지
오디오 가이드정보_GW**. After that application's approval/activation, supply its
service key as `ODII_API_KEY` and run the bounded `--fetch` command once.
If the same error persists, check that this exact dataset is approved for the
account/key, allow activation to propagate, or contact the dataset's listed
provider support. Do not retry automatically, scrape the Odii website, switch
to HTTP or publish fabricated transcripts as a workaround. Credential and account
management remain with the operator; this tool does not inspect local secrets.
