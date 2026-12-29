#!/usr/bin/env python3
"""Publish the reviewed Suwon guide manifest against existing named footprints only.

Uses local OSM evidence and official cached Odii IDs; never accesses the network.
The guide-*.json manifest is also consumed by assemble.py on every full rebuild.
"""
import json
import math
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from shapely.geometry import shape
from geometry import polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SITE_ID = 'tour-125555'


def points_for(site, model, evidence, rows):
    points = []
    for row in rows:
        matches = [b for b in model['buildings'] if b.get('name') == row['title']]
        assert len(matches) == 1 and matches[0]['osm'] == row['osm'], ('Ambiguous footprint', row['title'])
        features = [f for f in evidence['features'] if f['osm'] == row['osm']]
        assert len(features) == 1 and features[0]['tags']['name'] == row['title']
        anchor = shape(features[0]['geometry']).representative_point()
        # Published rings are rounded to centimetres. Verify the source-derived anchor is inside.
        assert polygon(matches[0]).buffer(.02).covers(anchor), row['title']
        for lang, key in [('ko', 'audioUrl'), ('en', 'audioUrlEn')]:
            query = parse_qs(urlsplit(row[key]).query)
            assert query['lang'] == [lang] and query['tid'] == ['352']
            assert query['tlid'] == ['1085' if lang == 'ko' else '1086']
        assert parse_qs(urlsplit(row['audioUrl']).query)['sid'] == parse_qs(urlsplit(row['audioUrlEn']).query)['sid']
        point = {k: v for k, v in row.items() if k not in ('contentId', 'osm')}
        point.update(id=row['osm'].replace('/', '-'), lat=site['lat'] - anchor.y / 110574,
                     lon=site['lon'] + anchor.x / (111320 * math.cos(math.radians(site['lat']))))
        points.append(point)
    assert len({p['id'] for p in points}) == len(points)
    return points


def publish():
    path = ROOT / 'src/pages/place/tour3d/sites.json'
    sites = json.loads(path.read_text())
    site = next(s for s in sites if s['id'] == SITE_ID)
    model = json.loads((ROOT / f'public/dioramas/tours/{SITE_ID}.json').read_text())
    evidence = json.loads(Path(f'/tmp/kr-travel-1228/tour3d/{SITE_ID}-evidence.json').read_text())
    rows = json.loads((HERE / 'guide-suwon.json').read_text())
    added = 0
    for point in points_for(site, model, evidence, rows):
        existing = next((p for p in site['points'] if p['id'] == point['id']), None)
        if existing:
            assert existing == point, ('Refusing to overwrite guide', point['id'])
        else:
            site['points'].append(point)
            added += 1
    path.write_text(json.dumps(sites, ensure_ascii=False, indent=2) + '\n')
    import runpy
    runpy.run_path(str(HERE / 'license-data.py'))['publish']()
    print(f'Suwon guides: {added} added; {len(site["points"])} total')


if __name__ == '__main__':
    publish()
