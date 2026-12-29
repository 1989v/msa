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

Point descriptions were written from individually opened Korea Tourism
Organization ODII story pages, linked on each point. Coordinates are interior points of
matching named OSM building footprints, or matching named OSM nodes, not ODII listener positions. `audioUrl`
links to the official audio guide page; it is not a downloadable audio asset.
No original narration or photos are redistributed. Official palace reference:
https://royal.khs.go.kr/ROYAL/contents/R701000000.do .

## Reproduce

Python dependencies: `osmium`, `shapely`. With the prepared local environment:

```sh
mkdir -p /tmp/kr-travel-1228/tour3d
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/extract.py /tmp/jeju-source-1224/korea.osm.pbf --site gyeongbokgung
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/verify.py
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
named landmarks, south-to-north gate order, pond island holes, at least ten sourced points.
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
The palace was the representative check before the map extraction expanded.
Other sites have map data; they have not received the same independent photo check.

## Coverage and selection denominator

The explicit curated denominator is **108** candidate attractions: 60 in Seoul,
3 in each other region. **105** service identities matched (59 Seoul and 46 in
16 other regions). Each region has at least 2 matched sites. This list is a
representative editorial selection of palaces, museums, neighbourhoods, markets,
parks and landmarks; it is not an exhaustive list or a measured popularity rank.

Missing catalogue identities: 국립한글박물관, 무등산국립공원, 여수 오동도.
`selection-report.json` records omissions. The API's first 100 rows were research
inputs only, not the denominator; reported service totals may cap at 10,000.
Candidate responses and source evidence remain local, outside the repository.

Exact title matching is the default. Each regional-prefix/suffix variation uses
an individually reviewed content ID in `select-sites.py`. Prefix matching was
rejected after it selected restaurants, events, or adjacent museums with similar
names. In particular 불국사 is 126166, 종묘 126510, 흥인지문 126514,
감천문화마을 1997221, 수원 화성 125555, 전주 한옥마을 264284 and 하회마을 894027.
광주/전남 use TourAPI area codes 5/38; 강원/전북 use current sido codes 51/52.

All 105 sites have Korean and English names, service IDs and real OSM geometry.
**144 bilingual narrated points at 27 sites** have matched source descriptions and
real OSM positions. The other **78 sites are map-only**. Source-supported points
are not invented to meet a quota. `coverage-report.json` lists the five missing
point matches: 종묘 재궁/영녕전, 북촌문화센터, 화성 팔달문/방화수류정.
These may be missing tags, missing feature types, or outside the chosen crop;
no ODII listener location is silently substituted for an object location.
Aliases confirmed in OSM: 함인정 = 창경궁 함인정 way/613392451; 석가탑 = 삼층석탑 node/6227294714;
북촌1경 = 북촌1경 : 창덕궁전경 node/6531321143.
`kind: feature` marks node locations, which do not establish a building footprint.

The map crops overlap where attractions are neighbours. Most use the catalogue
coordinate and a 450m square half-width; Gyeongbokgung uses 650m and Hwaseong 750m.
These are local map windows, not an assertion that an entire mountain, palace,
fortress or national park fits inside them. No nationwide terrain elevation or
coastline fill was inferred. Missing OSM features remain missing.

Total JSON geometry: 14,052,295 bytes across 105 files; largest 663,056 bytes.
This is uncompressed payload size, not a browser performance benchmark.

## National regeneration

```sh
python3 portal-fe/scripts/tour3d-data/select-sites.py
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/extract-all.py /tmp/jeju-source-1224/korea.osm.pbf
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/assemble.py
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/verify.py
```

The national extractor skips existing JSON files; regenerating an existing site
requires deliberately moving its old artifact aside. `assemble.py` reads the
separately maintained `gyeongbokgung.site.json` override and curated bilingual
point facts, then adds current service IDs from the local query cache. All
sources needed for geometry regeneration are identified above. The query cache
can be regenerated with `select-sites.py`; no search identifiers are published.

Budget used: one representative PBF extraction; one national extraction stopped
before output when identity errors were found; one corrected national extraction.
No further nationwide retry or fidelity scoring is scheduled.

## Palace and fortress narration expansion (2026-12-28)

The first expansion adds 47 independently written Korean/English descriptions
using existing crop evidence, without rescanning the PBF. Counts now include
Changdeokgung 14, Changgyeonggung 12, Deoksugung 11, Jongmyo 5,
Hwaseong 12 and Bulguksa 9 (Gyeongbokgung 25, Bukchon 1).
Descriptions are paraphrases; official scripts, photographs and audio files are
not redistributed. Local ODII detail scripts are cached as
`/tmp/kr-travel-1228/detail-{ko,en}-{sid}.json`. Official links and the facts
needed to reproduce the output are retained in `curated-points.json`.

The English Bulguksa list was read at
https://www.odii.kr/smarttour_web/story/main?from=iframe&lang=en&tid=2&tlid=6 .
Korean and English story IDs differ at Bulguksa and Jongmyo and were matched by
object title individually. The English Cheonwangmun item (sid 3971) describes
Tongdosa rather than Bulguksa; its audio link is therefore deliberately omitted.
The bilingual point description uses the Korean Bulguksa source. A bilingual
written description does not imply that both audio languages are available.

No point uses a neighbouring site's coordinates to fill a crop omission.
Jongmyo's Yeongnyeongjeon is visible in neighbouring palace crops but is absent
from the Jongmyo crop; it remains unmatched. The map window is not the estate
boundary. Nakseonjae is retained under Changdeokgung, following the official guide's
present management, despite its historical relationship with Changgyeonggung.

To rebuild descriptions and coverage from the existing crop evidence only:

```sh
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/assemble.py
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/verify.py
node portal-fe/scripts/lint-ui-copy.mjs
```

Validation also checks finite point coordinates, crop containment and unique point
IDs per site. It does not establish surveyed accuracy or historical estate borders.

## Additional sourced places (2026-12-28)

A second approved content batch adds 55 points at 19 more sites, preserving the
89 existing points. The total is 144 bilingual written descriptions at 27 sites;
78 sites remain map-only. Selected building footprints take precedence over
same-name parks (notably Gwanghallu). Named building nodes represent buildings
without claiming a measured footprint. Pond, sculpture, scientific instrument,
tram, archaeological remains and summit viewing-platform points are `feature`.
No geometry, terrain elevation or site `level` is changed by this content batch.
Janggyeongpanjeon is a multi-building complex; its label is anchored to one
matching mapped hall, not a claim that one footprint covers the whole complex.

ODII originals were reviewed from the local `more/ko-*.html.json` and
`more/en-*.html.json` cache; other descriptions use linked Seoul city or TourAPI
sources. The publishable factual manifest remains `curated-points.json` and can
be assembled with the existing geometry evidence using the command above.
Audio links exist only where the relevant official audio entry was verified.

## Strict geometry and coverage audit

`/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/verify.py --audit` runs the strict gate and
prints per-site KO/EN written-point counts, official guide-link counts, map-only
status and building/path/area counts, followed by totals. Guide links refer to
pages, not playable audio assets. Shape counts measure crop coverage, not complete
estate coverage or independent fidelity. Missing guides and missing written
points remain separate. This command requires Shapely 2.x in the selected interpreter and fails clearly
when it is absent. It never selects or executes another interpreter automatically.
On this workstation use the explicitly selected prepared interpreter:
`/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/verify.py --audit`.
Elsewhere install Shapely 2.x in your chosen environment.

The gate validates positive polygon area, topology including holes, closure,
finite coordinates and crop bounds. The exporter repairs rounding artifacts with
Shapely `make_valid`, keeps all polygon components and removes only zero-area
line/point debris. Existing valid features remain untouched. To apply the same
idempotent cleanup to existing exports and test it:

```sh
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/repair.py
/tmp/jeju-source-1224/.venv/bin/python -m unittest discover -s portal-fe/scripts/tour3d-data -p 'test_*.py'
/tmp/jeju-source-1224/.venv/bin/python portal-fe/scripts/tour3d-data/verify.py --audit
```

The 2026-12-28 cleanup fixes two clipped-edge self-intersections and removes three
zero-area clipped building fragments in five crops. It does not delete any
positive-area polygon component or infer missing OSM objects.

## Seoul written-guide expansion (2026-12-28)

One bounded content pass adds **33 bilingual written points at 30 formerly
map-only Seoul sites**, preserving the original 144 points exactly. Total:
**177 points at 57 sites**. Seoul now has points at 48 of 59 sites; **11 Seoul
sites remain map-only**, as do 37 elsewhere. These are written descriptions;
no new official audio links or playable audio were added.

The new descriptions paraphrase the locally read KTO/TourAPI `overview` snapshots
in `/tmp/kr-travel-1228/tour3d/queries/11-*.json`. Most snapshots end in an
ellipsis; only visible factual content was used. For those entries, `sourceUrl`
links to the matching public service attraction record displaying that KTO
content. Such a link is a **service mirror**, not an independently opened
canonical KTO story page. Source attribution is TOURAPI in the cached records;
no unverified canonical story URL is invented. National Museum building facts
were additionally read directly from the official facility page:
https://vcm.museum.go.kr/MUSEUM/contents/M0804040000.do . The tower's upper-floor
observatory and panorama were also verified in the architect's article:
https://www.kpf.com/news/sky-bridge-opens-at-lotte-world-tower-541-meters-above-seoul .
These two points link to those originals.

Explicit `osm` selectors in the manifest retain the reviewed crop evidence ID
when the display title differs from a source tag. The tower uses
`way/914963586`, not a nearby building named 월드타워. Area, street and summit
anchors are marked `feature`; a point does not establish an entire park boundary,
interior access or a surveyed viewpoint. Museum coordinates identify the building,
not individual indoor exhibits. No arbitrary entrance coordinates were added.

`assemble.py --only <site-id> ...` updates named published records and preserves
all other published site records; coverage is rebuilt from the final 105 sites.
Running without `--only` reproduces all selected sites from the curated and guide manifests, including guide removals and coordinate updates.

Remaining Seoul map-only gaps: 명동, 광장시장, 남대문시장, 망원시장,
성수동 카페거리, 여의도한강공원, 반포한강공원, 뚝섬한강공원, 월드컵공원,
길상사, 세빛섬. These need additional object-specific descriptions
and/or verified object positions. A nearby named hotel, shop, temple parking area
or unrelated attraction is not substituted to fill a quota.

### Final evidence follow-up

Newly opened official pages support another bounded pass: the Heritage Agency's
Myeongdong Cathedral record (1898, Gothic cross plan, red/grey bricks), Seoul's
Banpo introduction (Seoraeseom's three connections and 1980s origin, Sebitseom's
floating islands), and the municipal World Cup Park page (Peace Park and landfill
restoration). The facility-map shell alone did not supply a Multiplaza description;
Yeouido therefore receives a representative park introduction on its exact named
polygon, sourced to the existing KTO snapshot. Ttukseom and the nearest named
Yeonmujang-gil segment likewise use the read KTO snapshots.

A single additional local PBF name scan and coordinate pass found marketplace
objects omitted by the original tourism-only extraction: Gwangjang
`way/607083156`, Namdaemun `way/78503350`, Mangwon `node/4196342490`, Gilsangsa
`way/779522133` and Gavit `way/305677067`. Same-name bus stops and temples outside
the crop were rejected. `osmLocation` in the curated manifest records the exact
node coordinate or an interior point of the closed source-way ring; the OSM ID
allows independent reproduction from the dated PBF. These anchors do not add
missing render geometry. The selected source rings remain in the local evidence
cache; `osmLocation` makes rebuilding published points independent of that extra
cache. No entrance coordinates or unnamed neighbouring buildings were used.

Final coverage supersedes the preceding intermediate counts: **188 bilingual
written points at 68 of 105 sites; all 59 Seoul sites have at least one written
point**. The 44 additions at 41 formerly map-only Seoul sites include primary
place introductions and actual subsites. This does not establish comprehensive
subsite coverage. **37 non-Seoul sites remain map-only; 90 sites lack Korean and
94 lack English official guide links**. No new audio was created or linked.
Official sources added in this final pass:
https://digital.khs.go.kr/heri/heriDetail.do?ctptUid=13898859676080300875 ,
https://hangang.seoul.go.kr/www/contents/663.do?mid=463 ,
https://parks.seoul.go.kr/park/detailView.do?pIdx=6 .


### December 28 guide-depth enrichment

`guide-east.json` and `guide-west.json` contain object-specific bilingual written
guides, separate from the legacy curated audio catalogue. Each row must name one
exact `node/`, `way/` or `relation/` ID and a site contentId. Source URLs document
the facts; positions come from named objects in the corresponding local
`/tmp/kr-travel-1228/tour3d/<siteID>-evidence.json`. New points never use the site
center or an indoor collection item's location as a substitute. Verified PBF
node additions (Seongsu and market streets) use named records in the separate
`/tmp/kr-travel-1228/guide-depth/markets.json` scan without mutating the original
evidence. The scan source is the 2026-12-23 South Korea OSM PBF; the exact node
coordinates are also recorded in `osmLocation`. Retain both local caches to
reproduce ingestion. Missing or stale named IDs fail ingestion, even when an
`osmLocation` coordinate is provided.

Run from `portal-fe` using a Shapely environment:

```sh
/tmp/jeju-source-1224/.venv/bin/python scripts/tour3d-data/assemble.py
/tmp/jeju-source-1224/.venv/bin/python scripts/tour3d-data/verify.py
node scripts/lint-ui-copy.mjs
```

Assembly regenerates guides from source and is idempotent. Conflicting
replacement of legacy curated content, duplicate identity, duplicated coordinates and
repeated guide copy within a site fail. The verifier independently resolves every
new ID and checks bilingual fields and source URLs against the manifest. The
coverage report records batch sources and remaining single-point sites. New
written guides do not imply verified audio availability or additional rendered
geometry. No audio URLs were generated for this batch.

Batch result: **45 additional bilingual written guides across 25 Seoul sites**, raising the total from 188 to 233 points. All 188 original point objects remain unchanged. Of 59 Seoul sites, 21 still have a single point. The five unmatched legacy source rows remain explicitly reported; they are not new batch failures.

To reconstruct the supplementary named-node cache in a clean checkout, keep the
original selected-site/evidence cache and supply the dated South Korea OSM PBF.
The command uses pyosmium, scans only exact node IDs referenced by `osmLocation`,
checks names and coordinate agreement, and rebuilds `guide-depth/markets.json`:

```sh
/tmp/jeju-source-1224/.venv/bin/python scripts/tour3d-data/assemble.py \
  --rebuild-node-evidence /tmp/jeju-source-1224/korea.osm.pbf
```

The PBF must be supplied locally; this command does not download data or modify
the original per-site geometry evidence. A newer PBF with moved or deleted nodes
fails instead of silently replacing the checked coordinates.

Final scoped source review adds Bukchon views 3/4/5, the Statue of Brothers, Lotte World Folk Museum and the Samjeondo Monument beside the lake (explicitly outside Seoul Sky). Broken or generic links for Park No-soo Museum, Daeo Bookstore and Myeongdong Theater were replaced with object-specific official sources. **51 additions across 29 Seoul sites; 239 points total; 17 Seoul sites remain single-point.** Named supplementary-node evidence was successfully rebuilt from the local PBF (6 nodes), and the complete geometry/source verifier passed.

### Source terrain crops (2026-12-28)

`elevation.py` preserves the four original Seoul grids and adds 13 source-derived
crops: Seongsan, Ihwa, Naksan Park, Gilsangsa, Yonggungsa, Gamcheon,
Namhansanseong, Naksansa, Seoraksan (Osaek approach), Beopjusa, Bulguksa,
Cheonjiyeon and Jeongbang. Each new crop is 33×33 whole-metre samples, resampled
from Terrarium z12 at 50, 75 or 100 metres. Maximum new terrain size is 2,048
triangles per crop; the complete source JSON is about 183 KB uncompressed.

Horizontal anchors come from each site's existing GPS coordinate; local X points
east and local Z south. The Seoraksan coordinate is the Osaek approach (centre
440 m), not Daecheongbong or Ulsanbawi. Source mountain relief ranges 291–1,070 m
in that crop. Seongsan's highest sample is north of the tourism coordinate
(-75,-225 local metres, 148 m absolute); Gamcheon's source range is 20–306 m.

Visual-only KTO references supplied in this session: `103-0.jpg` confirms the
Seongsan cone with low approach and marine cliff; `62-0.jpg` confirms Gamcheon's
stacked buildings on opposing slopes. `85-0.jpg` shows a temple/wooded mountain
setting but does not establish a summit silhouette. These photos are not embedded,
used as textures, or sufficient for photogrammetry. Source tile URLs and SHA256
checksums are embedded in `seoul-elevation.json`; attribution remains unchanged.

Coastal negative DEM samples are interpolation artefacts, not bathymetry: the
renderer clamps them to the absolute sea datum, colors those samples as water,
and retains mapped coastal water as a level surface. The coarse DEM cannot resolve
vertical sea cliffs, narrow waterfalls, terraces or a detailed crater rim; no such
features are inferred from the height samples. Existing mapped polygon holes,
path geometry and rigid building batches retain their existing representation.

After rebuilding DEM, run `coast-mask.py /path/to/korea.osm.pbf` with osmium and
Shapely available. It polygonizes the **directed OSM coastline** (land on left),
clips it to each coastal crop and emits a compact vertex land mask. Ocean heights
are forced to the absolute sea datum even if DEM noise is positive; inland low
terrain remains land. The mask adds about 5.5 KB; shoreline rendering resolution
is bounded by the 50–75 m terrain cells and is not a surveyed cliff outline.

## Public derivative database and delivery

`/dioramas/tours/index.json` is the complete machine-readable download index:
105 scene files and `points.json`, with per-file SHA-256 digests and byte counts.
`points.json` includes every published guide point's OSM identifier and derived
WGS84 coordinates. The scene files include all published OSM geometry/attributes,
origin, local projection and limitations. `/dioramas/tours/LICENSE.txt` identifies
the ODbL 1.0 license and source extract. Independently authored descriptions and
translations remain separate in `sites.json` and are excluded from this offer.

After extraction or guide assembly, run:

```sh
python3 portal-fe/scripts/tour3d-data/license-data.py
python3 portal-fe/scripts/tour3d-data/license-data.py --check
cd portal-fe && node --test scripts/tour3d-data/map-assets.test.mjs
```

`assemble.py` also refreshes this public database. The source snapshot URL/date
is embedded in every derived scene. Existing extraction commands reproduce the
geometry; guide assembly uses the checked-in curated records and local named
OSM evidence. This publication step never changes geometry or point coordinates.

The Vite plugin `map-assets.mjs` binds the client build to exact scene bytes via
SHA-256 URLs `/assets/tour-map-<id>.<sha256>.bin`. These contain JSON bytes
served as `application/octet-stream`; `Response.json()` decodes them normally.
BIN supports default CDN static-file caching. Only verified hash paths receive
one-year immutable headers; mutable direct JSON downloads/index/license are
revalidated. Nginx compresses BIN responses. Dev middleware provides the same
hash URLs and rejects absent assets with 404 instead of SPA HTML.

Production output stores one payload per scene: legacy `<id>.json` paths are
relative symlinks to the immutable BIN files under `dist/assets`. Preserve symlinks
when packaging (the nginx image COPY does so). Existing clients and public
machine-readable download links continue using direct JSON URLs. The existing `retain-assets.mjs` and CI previous-image extraction retain
these files with other `/assets` for ten releases, supporting already-open
clients across rollouts. Current-release lists are captured before old assets
are copied; unchanged hashes are deduplicated. If an old hash has been
evicted it returns 404 and the existing scene error is shown; no other version
is silently substituted. No CDN rules, remote assets or deployment are changed
by this build mechanism. No live-traffic cache-hit measurement is claimed.
