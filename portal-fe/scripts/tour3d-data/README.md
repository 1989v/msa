# Tour map data

## Sources and redistribution

`portal-fe/public/dioramas/tours/*.json` is a derived OpenStreetMap database,
licensed under ODbL 1.0: https://opendatacommons.org/licenses/odbl/1-0/ .
Display **© OpenStreetMap contributors** with a visible link to
https://www.openstreetmap.org/copyright . Keep this notice and offer the
JSON database under the same license. Geometry is not traced from commercial maps.

Source extract: Geofabrik South Korea, 2026-12-23,
https://download.geofabrik.de/asia/south-korea-261223.osm.pbf .
The original PBF is available locally at `/tmp/jeju-source-1224/korea.osm.pbf`.
No contributor names, user identifiers, or changesets are retained.

The site content ID `126508` matches the public service catalogue's 경복궁 record.
The site's centre differs deliberately from the service entrance coordinate:
37.5796, 126.977 centres the palace estate, including 향원정, in a 1,300m square.
The radius is the half-width of the extraction square, not a circular clipping mask.

Ten point descriptions were written from their individually opened Korea Tourism
Organization ODII story pages, linked on each point. Coordinates are centroids of
matching named OSM building footprints, not ODII listener positions. `audioUrl`
links to the official audio guide page; it is not a downloadable audio asset.
No original narration or photos are redistributed. Official palace reference:
https://royal.khs.go.kr/ROYAL/contents/R701000000.do .

## Reproduce

Python dependencies: `osmium`, `shapely`. With the prepared local environment:

```sh
mkdir -p /tmp/kr-travel-1228/tour3d
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/extract.py /tmp/jeju-source-1224/korea.osm.pbf --site gyeongbokgung
python3 portal-fe/scripts/tour3d-data/verify.py
node portal-fe/scripts/lint-ui-copy.mjs
```

Paths and areas come from tagged OSM geometries, clipped at the square edge.
Polygon holes are preserved, including pond islands. Buildings contain explicit
OSM heights/levels only when present. Underground paths are excluded. Building
parts contained in a parent building footprint are excluded to avoid overdraw.
No synthetic buildings, heights, trees, elevations, roads or water are inserted.
Full source evidence and catalogue responses are local only under
`/tmp/kr-travel-1228/tour3d`, excluded from repository artifacts.

## First-site checks and limits

Minimum gate: valid finite coordinates, closed rings, bounded crop, five unique
named landmarks, south-to-north gate order, pond island holes, ten sourced points.
`verify.py` checks these invariants; it does not prove surveyed accuracy.

OSM footprint bounding dimensions (metres): 광화문 49.49×13.89;
근정전 39.16×30.02; 경회루 37.36×38.98. Gate centres, south coordinate z:
광화문 405.59, 흥례문 292.71, 근정문 207.03, 근정전 116.71.
The south-looking-north KTO photo `/tmp/kr-travel-1228/gbg5.jpg` was opened:
this front/back ordering agrees; the hall is behind the three gates and 경회루
is to its west. A perspective photograph does not independently establish metre
accuracy or footprint dimensions. No fidelity score is assigned.

경회지 relation/4005465: bbox x[-189.72,-60.44], z[-73.84,42.84],
water surface area 11,939.2m² excluding islands. 향원지 relation/13407146:
4,831.1m². These are OSM measurements, not official surveyed dimensions.
No independent elevation, roof plan, wall survey, or facade textures were obtained.
This is the first representative site; expansion awaits its rendering review.

## Selection denominator

`fetch-candidates.py` retrieves the first 100 records for each of 17 regions as
local research inputs. Current API totals may cap at 10,000. Neither this truncated
page nor the API total is a denominator for “major attractions covered”.
The committed catalogue currently contains **one** site; it does not claim Seoul
or national coverage. A curated, explicit candidate list and per-site source/map
match are required before publishing broader coverage. 광주 and 전남 use legacy
TourAPI area codes 5 and 38 because sidoCode queries returned no records; 강원 and
전북 use current codes 51 and 52. These source quirks do not change site identity.

Budget: one PBF extraction and one evidence-based export correction. The correction
removed overlapping building parts and underground paths using the same source;
no second full scan or model/score retry occurred.
