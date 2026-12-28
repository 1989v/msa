#!/usr/bin/env python3
"""Rebuild the compact attraction DEM. Requires Pillow; no service keys or telemetry.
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
# Existing Seoul grids retain their original resolution and values. New crops
# use a 33 x 33 grid: source relief, at most 2,048 terrain triangles per site.
CROPS = [('gyeongbokgung',2700,50),('tour-126535',1600,50),('tour-809190',1600,50),('tour-126479',1600,50),
 ('tour-126435',1200,75),
 ('tour-1102845',800,50),('tour-129501',800,50),('tour-128866',800,50),
 ('tour-126848',800,50),('tour-1997221',800,50),('tour-125449',1600,100),
 ('tour-125773',800,50),('tour-125586',1600,100),('tour-125906',1200,75),
 ('tour-126166',1200,75),('tour-126438',800,50),('tour-126437',800,50),('tour-128022',800,50),('tour-126081',800,50),('tour-127515',800,50),('tour-753306',800,50),('tour-879086',800,50)]
for site_id,extent,spacing in CROPS:
    s=next(s for s in SITES if s['id']==site_id)
    n=extent*2//spacing+1
    sx=111320*math.cos(math.radians(s['lat']))
    values=[round(elevation(s['lat']-z/110574,s['lon']+x/sx),1) for z in range(-extent,extent+1,spacing) for x in range(-extent,extent+1,spacing)]
    # Whole-metre new grids avoid false sub-metre precision and bound payload.
    if site_id not in {'gyeongbokgung','tour-126535','tour-809190','tour-126479'}:
        values=[round(v) for v in values]
    out['grids'][site_id]={'lat':s['lat'],'lon':s['lon'],'extent':extent,'spacing':spacing,'size':n,'metres':values}
previous=json.loads((ROOT/'src/pages/place/tour3d/seoul-elevation.json').read_text())
for id,g in out['grids'].items():
    if 'landMask' in previous.get('grids',{}).get(id,{}):g['landMask']=previous['grids'][id]['landMask']
if 'coastlineSource' in previous:out['coastlineSource']=previous['coastlineSource']
out['tilesSha256']=sources
path=ROOT/'src/pages/place/tour3d/seoul-elevation.json'
path.write_text(json.dumps(out,separators=(',',':'))+'\n')
print(f'{path}: {path.stat().st_size} bytes; {len(sources)} source tiles')
