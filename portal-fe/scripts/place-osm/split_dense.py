#!/usr/bin/env python3
"""Split only >120KiB z12 cells into 4x4 demand-loaded original-frame cells."""
import argparse
import gzip
import json
from pathlib import Path
import re
import shutil
import shapely
from shapely.geometry import LineString, Polygon, box
from export import paths


def geometry(path):
    rings = re.findall(r'M([^M]+)',path)
    coords = [[tuple(map(int,p.split(','))) for p in r.rstrip('Z').split('L')] for r in rings]
    if path.endswith('Z'):
        result=Polygon(coords[0],coords[1:])
        return result if result.is_valid else shapely.make_valid(result)
    return LineString(coords[0])


def main(root,index,backup):
    dense=[]
    for file in sorted(root.glob('*/*.bin')):
        if '-' in file.stem or file.stat().st_size <= 120*1024:
            continue
        key=f'{file.parent.name}/{file.stem}';dense.append(key)
        data=json.loads(gzip.decompress(file.read_bytes()))
        parsed={k:[geometry(p) for p in values] for k,values in data.items() if k!='labels'}
        for i in range(4):
            for j in range(4):
                bounds=box(i*1024,j*1024,(i+1)*1024,(j+1)*1024)
                payload={}
                for layer,geoms in parsed.items():
                    fragments=[]
                    for geom in geoms:
                        if geom.intersects(bounds):
                            fragments.extend(paths(geom.intersection(bounds),0,0))
                    if fragments:
                        payload[layer]=sorted(set(fragments))
                labels=[p for p in data.get('labels',[]) if min(3,p[0]//1024)==i and min(3,p[1]//1024)==j]
                if labels:payload['labels']=labels
                dest=file.with_name(f'{file.stem}-{i}-{j}.bin')
                dest.write_bytes(gzip.compress(json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode(),mtime=0,compresslevel=9))
        saved=backup/file.parent.name/file.name;saved.parent.mkdir(parents=True,exist_ok=True)
        shutil.move(file,saved)
    # Preserve index when rerun with no remaining dense original cells.
    previous=json.loads(index.read_text()) if index.exists() else []
    dense=sorted(set(previous+dense));index.write_text(json.dumps(dense,separators=(',',':'))+'\n')
    manifest_file=root/'manifest.json';m=json.loads(manifest_file.read_text());files=list(root.glob('*/*.bin'))
    m.update(dense_cells=len(dense),files=len(files),bytes=sum(p.stat().st_size for p in files),largest_cell_bytes=max(p.stat().st_size for p in files),dense_grid=4,dense_threshold_bytes=120*1024)
    manifest_file.write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(m,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('index',type=Path);p.add_argument('backup',type=Path);a=p.parse_args();main(a.root,a.index,a.backup)
