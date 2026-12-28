"""Deterministic OSM summit context, preserving both native GPS origins."""
import json,math
from pathlib import Path
root=Path(__file__).resolve().parents[2]
public=root/'public/dioramas/tours'
src=json.loads((public/'tour-126535.json').read_text());target=public/'tour-126485.json';dst=json.loads(target.read_text())
a,b=src['origin'],dst['origin'];scale=math.cos(math.radians(b['lat']))/math.cos(math.radians(a['lat']))
dx=(a['lon']-b['lon'])*111320*math.cos(math.radians(b['lat']));dz=-(a['lat']-b['lat'])*110574
def project(r):return [round(v*scale+dx if i%2==0 else v+dz,3) for i,v in enumerate(r)]
for key,coord in [('buildings','ring'),('areas','ring'),('paths','line')]:
 incoming=[]
 for item in src.get(key,[]):
  row=dict(item);row[coord]=project(item[coord])
  if 'holes' in row:row['holes']=[project(r) for r in row['holes']]
  incoming.append(row)
 ids={r.get('osm') for r in incoming if r.get('osm')}
 signatures={tuple(r[coord]) for r in incoming}
 def outside(row):
  r=row[coord];return max(r[::2])<dx-450 or min(r[::2])>dx+450 or max(r[1::2])<dz-450 or min(r[1::2])>dz+450
 dst[key]=[r for r in dst.get(key,[]) if r.get('osm') not in ids and tuple(r[coord]) not in signatures and outside(r)]+incoming
trees=dst.get('trees',[]);incoming=project(src.get('trees',[]));pairs=set(zip(incoming[::2],incoming[1::2]))
dst['trees']=[v for x,z in zip(trees[::2],trees[1::2]) if (x,z) not in pairs and not(dx-450<=x<=dx+450 and dz-450<=z<=dz+450) for v in (x,z)]+incoming
dst['radius']=math.ceil(max(abs(v) for key,c in [('buildings','ring'),('areas','ring'),('paths','line')] for r in dst[key] for v in r[c]))
dst['context']={'source':'tour-126535.json','method':'Native GPS reprojection, overlapping features replaced; DEM shared at runtime'}
target.write_text(json.dumps(dst,ensure_ascii=False,separators=(',',':'))+'\n')
sitesPath=root/'src/pages/place/tour3d/sites.json';sites=json.loads(sitesPath.read_text())
park=next(s for s in sites if s['id']=='tour-126485');tower=next(s for s in sites if s['id']=='tour-126535')
park['radius']=dst['radius']
point=next(p for p in tower['points'] if p['id']=='relation-16474080')
park['points']=[p for p in park['points'] if p['id']!=point['id']]+[point]
sitesPath.write_text(json.dumps(sites,ensure_ascii=False,indent=2)+'\n')
