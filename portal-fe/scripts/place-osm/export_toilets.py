#!/usr/bin/env python3
"""Extract mapped, publicly accessible toilets from the same local Korea PBF."""
import argparse
import json
from pathlib import Path
import re

import osmium
from shapely.geometry import Polygon, LineString

ALLOWED = {None, 'yes', 'public', 'permissive', 'designated'}


def clean(value):
    if value is None:
        return None
    return re.sub(r'[\x00-\x1f\x7f]', '', value).strip()[:300] or None


class Toilets(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.rows = []

    def add(self, obj, lat, lon, prefix):
        tags = obj.tags
        if tags.get('amenity') != 'toilets' or tags.get('access') not in ALLOWED:
            return
        if any(tags.get(key) not in ALLOWED for key in ('foot', 'toilets:access')):
            return
        if tags.get('indoor') in ('yes', 'room') or tags.get('access:conditional') or tags.get('opening_hours') in ('closed', 'off'):
            return
        # Official South Korea extract; broad Korea bounds retain remote islands.
        if not 124 <= lon <= 132 or not 32 <= lat <= 39.5:
            return
        row = dict(id=f'{prefix}{obj.id}', lat=round(lat, 6), lon=round(lon, 6))
        for key, value in [('name', tags.get('name:ko') or tags.get('name')), ('access', tags.get('access')), ('hours', tags.get('opening_hours'))]:
            if clean(value):
                row[key] = clean(value)
        for source, key, accepted in [('wheelchair', 'wheelchair', {'yes', 'no', 'limited'}), ('changing_table', 'changingTable', {'yes', 'no'}), ('fee', 'fee', {'yes', 'no'})]:
            if tags.get(source) in accepted:
                row[key] = tags[source]
        self.rows.append(row)

    def node(self, node):
        if node.tags.get('amenity') == 'toilets' and node.location.valid():
            self.add(node, node.lat, node.lon, 'n')

    def way(self, way):
        if way.tags.get('amenity') != 'toilets':
            return
        try:
            coords = [(n.lon, n.lat) for n in way.nodes]
            if len(coords) < 2:
                return
            geometry = Polygon(coords) if len(coords) > 3 and coords[0] == coords[-1] else LineString(coords)
            point = geometry.representative_point()
            self.add(way, point.y, point.x, 'w')
        except (osmium.InvalidLocationError, ValueError):
            return


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    handler = Toilets()
    handler.apply_file(str(args.source), locations=True, idx='flex_mem')
    handler.rows.sort(key=lambda row: row['id'])
    args.output.write_text(json.dumps(handler.rows, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(json.dumps(dict(toilets=len(handler.rows), bytes=args.output.stat().st_size)))
