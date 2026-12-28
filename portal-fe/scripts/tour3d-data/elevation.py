#!/usr/bin/env python3
"""Rebuild the compact Seoul DEM. Requires Pillow; no service keys or telemetry.
AWS Terrain Tiles Terrarium, z12 (~30 m pixels at Seoul). Bilinear sampling into
50 m local grids. Datum/accuracy are inherited from the source, not surveyed.
Source attribution: https://github.com/tilezen/joerd/blob/master/docs/attribution.md
"""
import hashlib
import io
import json
import math
from pathlib import Path
from urllib.request import urlopen
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SITES = json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text())
CACHE = Path('/tmp/tour3d-terrarium-z12')
CACHE.mkdir(exist_ok=True)
tiles = {}
sources = {}

def tile(tx, ty):
    key = (tx, ty)
    if key not in tiles:
        url = f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{tx}/{ty}.png'
        path = CACHE/f'{tx}-{ty}.png'
        if not path.exists():
            path.write_bytes(urlopen(url, timeout=40).read())
        raw = path.read_bytes()
        tiles[key] = Image.open(io.BytesIO(raw)).convert('RGB')
        sources[url] = hashlib.sha256(raw).hexdigest()
    return tiles[key]

def elevation(lat, lon):
    px = (lon+180)/360*4096*256-.5
    py = (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*4096*256-.5
    ix, iy = math.floor(px), math.floor(py)
    def pixel(x,y):
        r,g,b = tile(x//256,y//256).getpixel((x%256,y%256))
        return r*256+g+b/256-32768
    fx,fy=px-ix,py-iy
    return (pixel(ix,iy)*(1-fx)+pixel(ix+1,iy)*fx)*(1-fy)+(pixel(ix,iy+1)*(1-fx)+pixel(ix+1,iy+1)*fx)*fy

out = {'source': 'AWS Terrain Tiles / Mapzen Terrarium', 'attribution': 'https://github.com/tilezen/joerd/blob/master/docs/attribution.md', 'zoom':12, 'credit':'SRTM and GMTED2010 terrain data courtesy of the U.S. Geological Survey', 'grids':{}}
for site_id,extent in [('gyeongbokgung',2700),('tour-126535',1600),('tour-809190',1600),('tour-126479',1600)]:
    s=next(s for s in SITES if s['id']==site_id)
    spacing=50
    n=extent*2//spacing+1
    sx=111320*math.cos(math.radians(s['lat']))
    values=[round(elevation(s['lat']-z/110574,s['lon']+x/sx),1) for z in range(-extent,extent+1,spacing) for x in range(-extent,extent+1,spacing)]
    out['grids'][site_id]={'lat':s['lat'],'lon':s['lon'],'extent':extent,'spacing':spacing,'size':n,'metres':values}
out['tilesSha256']=sources
path=ROOT/'src/pages/place/tour3d/seoul-elevation.json'
path.write_text(json.dumps(out,separators=(',',':'))+'\n')
print(f'{path}: {path.stat().st_size} bytes; {len(sources)} source tiles')
