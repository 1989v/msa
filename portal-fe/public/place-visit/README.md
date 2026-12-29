# Offline visit information

Captured public input: 2026-12-29. Parking records carry their own reference date;
this capture date is not a claim that all records were updated that day.

- Parking: https://www.data.go.kr/data/15012896/standard.do . Only public parking
  records with Korean-range coordinates. Same number/name/coordinate records use
  the latest reference date. Different names or coordinates retain separate rows.
  Distance is to the supplied representative point, not an entrance or route.
- Trails: Korea Tourism Organization, Durunubi,
  https://www.data.go.kr/data/15101974/openapi.do . Official GPX links are retained.
  Local route overviews use at most 241 uniformly sampled points with endpoints.
  These simplified overviews are not turn-by-turn walking guidance.
- Seoul: https://data.seoul.go.kr/dataList/OA-21285/A/1/datasetView.do . Forty site
  representative points match the supplied 121-area boundary dataset. Specific
  named areas are preferred to broad tourism districts. Polygon containment
  never certifies occupancy of an attraction.

Regenerate only from already downloaded files:
`python3 portal-fe/scripts/build-place-visit-extras.py /path/to/input`
Optional existing `paths/<crsIdx>.gpx` files generate local route previews.
No script here acquires data or configures a key. Local normalized Seoul snapshots
can be supplied to `portal-fe/scripts/ingest-place-seoul-snapshot.py`; it accepts
only matched codes and observations no older than 15 minutes. Empty by default;
the page makes no Seoul lookup when empty. The UI also hides expired values.

Parking is loaded after the visitor explicitly selects the parking button.
Trails load after expanding their section; route previews load on expansion.
Links to official sources and GPX downloads leave the site only when selected.
