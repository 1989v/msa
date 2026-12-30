#!/usr/bin/env python3
"""Export local OSM PBF to deterministic gzip JSON XYZ preview cells."""
import argparse
import collections
import gzip
import hashlib
import json
import math
from pathlib import Path

import osmium
import shapely
from shapely.geometry import LineString, box

ZOOM = 12
EXTENT = 4096
WORLD = 2 ** ZOOM * EXTENT
METERS_PER_UNIT = 40075016.68557849 / WORLD
LAYERS = ('major', 'road', 'water', 'river', 'park', 'building')


def project(coords):
    """Vectorized lon/lat to global z12 extent coordinates."""
    import numpy as np
    lon, lat = coords[:, 0], np.clip(coords[:, 1], -85.05112878, 85.05112878)
    return np.column_stack(((lon + 180) / 360 * WORLD,
        (1 - np.arcsinh(np.tan(np.deg2rad(lat))) / math.pi) / 2 * WORLD))


def paths(geometry, ox, oy):
    def ring(coords, closed=False):
        points = [(round(x - ox), round(y - oy)) for x, y in coords]
        points = [p for i, p in enumerate(points) if not i or p != points[i - 1]]
        if closed and points and points[-1] == points[0]:
            points.pop()
        if len(points) < (3 if closed else 2):
            return ''
        return 'M' + 'L'.join(f'{x},{y}' for x, y in points) + ('Z' if closed else '')
    if geometry.is_empty:
        return []
    if geometry.geom_type == 'Polygon':
        exterior = ring(geometry.exterior.coords, True)
        return [exterior + ''.join(ring(r.coords, True) for r in geometry.interiors)] if exterior else []
    if geometry.geom_type in ('LineString', 'LinearRing'):
        value = ring(geometry.coords)
        return [value] if value else []
    if hasattr(geometry, 'geoms'):
        return [p for g in geometry.geoms for p in paths(g, ox, oy)]
    return []


class Exporter(osmium.SimpleHandler):
    def __init__(self, simplify_m=4, building_min_m2=250):
        super().__init__()
        self.cells = collections.defaultdict(lambda: collections.defaultdict(list))
        self.counts = collections.Counter()
        self.simplify = simplify_m / METERS_PER_UNIT
        self.building_min = building_min_m2
        self.factory = osmium.geom.WKBFactory()

    def add(self, geometry, layer, name=None):
        if geometry.is_empty:
            return
        if not geometry.is_valid:
            geometry = shapely.make_valid(geometry)
        geometry = geometry.simplify(self.simplify, preserve_topology=True)
        if geometry.is_empty:
            return
        x0, y0, x1, y1 = geometry.bounds
        # Bounds can span many empty cells for coastal relations. Intersections
        # retain every component and holes; no polygon-sized SVG is duplicated.
        for tx in range(max(0, int(x0 // EXTENT)), min(2 ** ZOOM - 1, int(x1 // EXTENT)) + 1):
            for ty in range(max(0, int(y0 // EXTENT)), min(2 ** ZOOM - 1, int(y1 // EXTENT)) + 1):
                ox, oy = tx * EXTENT, ty * EXTENT
                clip = geometry.intersection(box(ox, oy, ox + EXTENT, oy + EXTENT))
                fragments = paths(clip, ox, oy)
                if fragments:
                    self.cells[tx, ty][layer].extend(fragments)
        self.counts[layer] += 1
        if name:
            p = geometry.representative_point()
            tx, ty = int(p.x // EXTENT), int(p.y // EXTENT)
            self.cells[tx, ty]['labels'].append([round(p.x - tx * EXTENT), round(p.y - ty * EXTENT), name])

    def way(self, way):
        highway = way.tags.get('highway')
        layer = None
        if highway in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'):
            layer = 'major'
        elif highway in ('residential', 'unclassified', 'living_street', 'service', 'pedestrian'):
            layer = 'road'
        elif way.tags.get('waterway') in ('river', 'stream', 'canal'):
            layer = 'river'
        if layer:
            try:
                coordinates = [(n.lon, n.lat) for n in way.nodes]
                if len(coordinates) >= 2:
                    self.add(shapely.transform(LineString(coordinates), project), layer)
            except osmium.InvalidLocationError:
                self.counts['invalid_locations'] += 1

    def area(self, area):
        tags = area.tags
        layer = None
        if tags.get('building') and tags.get('building') != 'no':
            layer = 'building'
        elif tags.get('natural') == 'water' or tags.get('waterway') == 'riverbank' or tags.get('landuse') in ('reservoir', 'basin'):
            layer = 'water'
        elif tags.get('leisure') in ('park', 'garden', 'nature_reserve', 'golf_course') or tags.get('landuse') in ('forest', 'grass', 'recreation_ground', 'village_green') or tags.get('natural') in ('wood', 'grassland', 'scrub', 'wetland'):
            layer = 'park'
        if not layer:
            return
        try:
            geometry = shapely.transform(shapely.from_wkb(self.factory.create_multipolygon(area)), project)
            if layer == 'building' and geometry.area * METERS_PER_UNIT ** 2 < self.building_min and not any(tags.get(t) for t in ('name', 'historic', 'tourism')):
                return
            name = tags.get('name:ko') or tags.get('name')
            landmark = tags.get('historic') or tags.get('tourism') in ('attraction', 'museum')
            self.add(geometry, layer, name if landmark else None)
        except (RuntimeError, ValueError, shapely.errors.GEOSException):
            self.counts['invalid_areas'] += 1


def export(source, output, simplify_m=4, building_min_m2=250):
    handler = Exporter(simplify_m, building_min_m2)
    handler.apply_file(str(source), locations=True, idx='flex_mem')
    output.mkdir(parents=True, exist_ok=True)
    total = 0
    largest = 0
    written = 0
    for (x, y), layers in sorted(handler.cells.items()):
        payload = {key: sorted(set(layers[key])) for key in LAYERS if layers[key]}
        if layers['labels']:
            payload['labels'] = sorted(set(tuple(label) for label in layers['labels']))
        if not payload:
            continue
        encoded = gzip.compress(json.dumps(payload, ensure_ascii=False, separators=(',', ':')).encode(), compresslevel=9, mtime=0)
        path = output / str(x) / f'{y}.bin'
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(encoded)
        written += 1
        total += len(encoded)
        largest = max(largest, len(encoded))
    metadata = dict(schema=1, zoom=ZOOM, extent=EXTENT, source=source.name,
        source_sha256=hashlib.file_digest(source.open('rb'), 'sha256').hexdigest(),
        simplify_m=simplify_m, building_min_m2=building_min_m2,
        features=dict(sorted(handler.counts.items())), cells=written, bytes=total,
        largest_cell_bytes=largest, attribution='© OpenStreetMap contributors',
        license='ODbL-1.0', source_url='https://download.geofabrik.de/asia/south-korea.html')
    (output / 'manifest.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata, indent=2), flush=True)
    if total > 80_000_000:
        raise RuntimeError('Asset budget exceeded: review output before committing')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--simplify-m', type=float, default=4)
    parser.add_argument('--building-min-m2', type=float, default=250)
    args = parser.parse_args()
    export(args.source, args.output, args.simplify_m, args.building_min_m2)
