#!/usr/bin/env python3
"""Publish the OSM-derived database separately from independently authored prose."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / 'public/dioramas/tours'
LICENSE = 'https://opendatacommons.org/licenses/odbl/1-0/'
SOURCE = 'https://download.geofabrik.de/asia/south-korea-261223.osm.pbf'
NOTICE = {'name': '© OpenStreetMap contributors', 'url': 'https://www.openstreetmap.org/copyright',
          'license': 'ODbL-1.0', 'licenseUrl': LICENSE, 'extractDate': '2026-12-23', 'extractUrl': SOURCE}

EDITION = ('extractDate', 'extractUrl')  # a place added later comes from a later extract

def publish():
    sites = json.loads((ROOT / 'src/pages/place/tour3d/sites.json').read_text())
    entries = []
    for site in sites:
        path = PUBLIC / f"{site['id']}.json"
        data = json.loads(path.read_text())
        data['source'] = {**data['source'], **{k: v for k, v in NOTICE.items() if k not in EDITION}}
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
        entries.append({'id': site['id'], 'url': f"/dioramas/tours/{path.name}",
                        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'bytes': path.stat().st_size})
    points = {'source': NOTICE, 'coordinateSystem': 'WGS84 latitude/longitude in decimal degrees',
              'sites': [{'id': s['id'], 'origin': s.get('center') or {'lat': s['lat'], 'lon': s['lon']},
                         'points': [{k: p[k] for k in ('id', 'lat', 'lon')} for p in s['points']]} for s in sites]}
    point_path = PUBLIC / 'points.json'
    point_path.write_text(json.dumps(points, ensure_ascii=False, separators=(',', ':')) + '\n')
    entries.append({'id': 'points', 'url': '/dioramas/tours/points.json',
                    'sha256': hashlib.sha256(point_path.read_bytes()).hexdigest(), 'bytes': point_path.stat().st_size})
    (PUBLIC / 'index.json').write_text(json.dumps({'source': NOTICE, 'licenseNotice': '/dioramas/tours/LICENSE.txt',
        'scope': 'Complete published OSM-derived geometry and point coordinates. Independently authored descriptions are excluded.',
        'files': entries}, ensure_ascii=False, indent=2) + '\n')
    print(f'PUBLISHED ODbL database: {len(sites)} scenes and point coordinates; SHA-256 index')

def verify():
    sites = json.loads((ROOT / 'src/pages/place/tour3d/sites.json').read_text())
    index = json.loads((PUBLIC / 'index.json').read_text())
    assert {entry['id'] for entry in index['files']} == {s['id'] for s in sites} | {'points'}
    for entry in index['files']:
        path = PUBLIC / entry['url'].split('/')[-1]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'], path
        assert path.stat().st_size == entry['bytes'], path
        source = json.loads(path.read_text())['source']
        assert {**source, **{k: NOTICE[k] for k in EDITION}} == NOTICE, path
        assert source['extractUrl'].endswith(source['extractDate'].replace('-', '')[2:] + '.osm.pbf'), path
    points = json.loads((PUBLIC / 'points.json').read_text())['sites']
    assert points == [{'id': s['id'], 'origin': s.get('center') or {'lat': s['lat'], 'lon': s['lon']},
        'points': [{k: p[k] for k in ('id', 'lat', 'lon')} for p in s['points']]} for s in sites]
    print(f'VERIFIED ODbL database: {len(sites)} scenes, all point coordinates, hashes and licenses')

if __name__ == '__main__':
    import sys
    verify() if '--check' in sys.argv else publish()
