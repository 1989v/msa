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
