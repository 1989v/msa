# Offline OSM preview exporter

The checked-in v1 cells derive from the official 2026-12-29 Geofabrik South Korea
PBF, not generated roads or rectangles. See public/place-osm/README.txt for ODbL
attribution, source URL and redistribution terms.

Run outside the repository for dependency/cache storage:

```sh
uv venv --python 3.12 /tmp/place-osm-venv
uv pip install --python /tmp/place-osm-venv/bin/python -r portal-fe/scripts/place-osm/requirements.txt
/tmp/place-osm-venv/bin/python portal-fe/scripts/place-osm/export.py \
  "$HOME/Library/Caches/1989v/tour/visit-1230/south-korea-261229.osm.pbf" \
  portal-fe/public/place-osm/v1
/tmp/place-osm-venv/bin/python -m unittest discover -s portal-fe/scripts/place-osm -v
```

Use a fresh output directory when regenerating to prevent obsolete cells from a
previous extract surviving. The PBF stays outside git. Projection is spherical
Web Mercator, Slippy XYZ zoom 12, extent 4096, top-left origin. Geometry is clipped
to each cell, including polygon holes, simplified at 4 projected meters, then
rounded to integer coordinates (~2.39 projected meters). Multi-rings use SVG
paths and must render with fill-rule evenodd. Paths never use relative commands.

Layers: major (motorway through tertiary and links), road (local mapped streets,
service and pedestrian ways), river (river/stream/canal), water (inland water
areas), park (parks/gardens/forests/grass/scrub/wetland), building (mapped building
footprints >=250 projected m², plus all named/historic/tourism buildings).
Footpaths/tracks and tiny unnamed buildings are intentionally omitted for a
mobile preview budget. Landmark labels are [localX, localY, OSM local name].
No source object coordinates or names are fabricated. Relations are assembled
by libosmium, including multipolygons. Invalid geometry repairs are counted in
the manifest when skipped. Features count source objects before deduplication.

Each v1/{x}/{y}.bin is deterministic gzip UTF-8 compact JSON. Missing cells are
empty/unmapped; consumers should handle 404. The .bin is an opaque gzip payload,
NOT an HTTP Content-Encoding. Decode with DecompressionStream('gzip'). Nginx
must use gzip off, application/octet-stream, and try_files $uri =404. Manifest
contains source checksum, parameters, counts, bytes and maximum cell bytes.
Total compressed asset budget: target 50MB, ceiling 80MB (generation errors above
ceiling). z12 lets clients fetch only cells visible in a viewport. No network
requests to third-party map providers occur during export or use.

## Public toilets (separate point dataset)

```sh
/tmp/place-osm-venv/bin/python portal-fe/scripts/place-osm/export_toilets.py \
  "$HOME/Library/Caches/1989v/tour/visit-1230/south-korea-261229.osm.pbf" \
  portal-fe/public/place-osm/toilets.json
```

This separate plain JSON array extracts amenity=toilets nodes and ways from the
same PBF. Ways use a representative point. Access must be unspecified, yes,
public, permissive or designated; restrictive foot/toilets access, conditional
access, indoor toilets and explicitly closed hours are excluded. The source
extract boundary and Korea coordinate sanity bounds are applied. Optional names,
access, wheelchair, changing table, fee and opening hours reflect only supplied
OSM tags. Controls are removed and text lengths capped. Access/hours can change;
the snapshot makes no claim of current opening or availability. These points
are subject to the same ODbL attribution/redistribution terms. Point counts and
bytes are separate from map cell metrics.

After geometry export, append actual named historic/tourism landmarks and split
dense cells (run in this order on a fresh export):

```sh
/tmp/place-osm-venv/bin/python portal-fe/scripts/place-osm/export_landmarks.py "$SOURCE_PBF" portal-fe/public/place-osm/v1
/tmp/place-osm-venv/bin/python portal-fe/scripts/place-osm/split_dense.py portal-fe/public/place-osm/v1 portal-fe/src/pages/place/maps/osmDense.json /tmp/place-osm-original-dense
```

Cells above 120KiB gzip are split into 4×4 subcells. Suffix -i-j uses i east and j
south (0..3). Coordinates stay in the ORIGINAL 4096 frame, clipped to each 1024
square. All 16 files exist, even empty {} cells. The original dense cell is moved
to the private backup and omitted publicly. osmDense.json is the sorted lookup.
Original z12 cells remain for non-dense areas. Rebuild the dense index from []
when replacing the whole dataset. Manifest bytes/files describe final assets;
cells counts original logical XYZ cells. Historic site labels do not fabricate
building footprints or land cover; a site's representative point can lie across
a cell boundary from a familiar entrance coordinate.
