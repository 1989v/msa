#!/usr/bin/env python3
"""Add named historic/tourism source landmarks without inventing land cover."""
import argparse
import gzip
import json
from pathlib import Path
import osmium
import shapely
from export import EXTENT, project
import numpy as np


def main(source, root):
    factory = osmium.geom.WKBFactory()
    cells = {}
    processor = osmium.FileProcessor(str(source)).with_locations().with_areas().with_filter(osmium.filter.TagFilter(('historic','castle'), ('historic','palace'), ('tourism','attraction'), ('tourism','museum')))
    for obj in processor:
        name = obj.tags.get('name:ko') or obj.tags.get('name')
        if not name:
            continue
        if obj.is_node():
            x,y = project(np.array([[obj.lon,obj.lat]]))[0]
        elif obj.is_area():
            try:
                geom = shapely.transform(shapely.from_wkb(factory.create_multipolygon(obj)), project)
                point = geom.representative_point()
                x,y = point.x,point.y
            except (RuntimeError,ValueError,shapely.errors.GEOSException):
                continue
        else:
            continue
        tx,ty = int(x//EXTENT),int(y//EXTENT)
        key = tx,ty
        if key not in cells:
            file = root / str(tx) / f'{ty}.bin'
            cells[key] = json.loads(gzip.decompress(file.read_bytes())) if file.exists() else {}
        cells[key].setdefault('labels',[]).append([round(x-tx*EXTENT),round(y-ty*EXTENT),name])
    for (x,y), payload in cells.items():
        payload['labels'] = sorted(set(tuple(p) for p in payload['labels']))
        file=root/str(x)/f'{y}.bin';file.parent.mkdir(exist_ok=True)
        file.write_bytes(gzip.compress(json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode(),mtime=0,compresslevel=9))
    manifest_file=root/'manifest.json';m=json.loads(manifest_file.read_text())
    files=list(root.glob('*/*.bin'));m.update(cells=len(files),bytes=sum(p.stat().st_size for p in files),largest_cell_bytes=max(p.stat().st_size for p in files),landmark_cells=len(cells))
    manifest_file.write_text(json.dumps(m,indent=2)+'\n')
    print('Updated landmark cells:',len(cells))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args();main(a.source,a.output)
