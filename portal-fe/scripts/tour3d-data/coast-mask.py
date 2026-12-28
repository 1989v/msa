#!/usr/bin/env python3
"""Build source coastline masks; requires osmium + shapely. No guessed coastlines."""
import json, math, sys
from pathlib import Path
import osmium
from shapely.geometry import LineString, box, Point
from shapely.ops import unary_union, polygonize
ROOT=Path(__file__).resolve().parents[2]
p=ROOT/'src/pages/place/tour3d/seoul-elevation.json'
data=json.loads(p.read_text())
ids=['tour-126435','tour-126848','tour-125773','tour-126438','tour-126437','tour-128022','tour-126081','tour-127515','tour-753306','tour-879086']
lines={id:[] for id in ids}
class Coast(osmium.SimpleHandler):
 def way(self,w):
  if w.tags.get('natural')!='coastline':return
  coords=[(n.lon,n.lat) for n in w.nodes]
  for id in ids:
   g=data['grids'][id];sx=111320*math.cos(math.radians(g['lat']));e=g['extent']
   pts=[((x-g['lon'])*sx,(g['lat']-y)*110574) for x,y in coords]
   line=LineString(pts)
   if line.intersects(box(-e,-e,e,e)):lines[id].append(line)
Coast().apply_file(sys.argv[1],locations=True,idx='flex_mem')
for id in ids:
 g=data['grids'][id];e=g['extent'];boundary=box(-e,-e,e,e);clipped=[l.intersection(boundary) for l in lines[id]]
 if not clipped:raise ValueError('No source coast for '+id)
 polygons=list(polygonize(unary_union([boundary.boundary,*clipped])))
 segments=[]
 for line in lines[id]:
  pts=list(line.coords)
  segments.extend((a,b,LineString([a,b])) for a,b in zip(pts,pts[1:]) if a!=b)
 land=[]
 for poly in polygons:
  pt=poly.representative_point();a,b,_=min(segments,key=lambda seg:seg[2].distance(pt))
  # OSM land is left of directed coast in longitude/latitude; Z is south.
  cross=(b[0]-a[0])*(pt.y-a[1])-(b[1]-a[1])*(pt.x-a[0])
  if cross<0:land.append(poly)
 merged=unary_union(land)
 g['landMask']=''.join('1' if merged.covers(Point(i*g['spacing']-e,j*g['spacing']-e)) else '0' for j in range(g['size']) for i in range(g['size']))
 print(id,'land',g['landMask'].count('1'),'sea',g['landMask'].count('0'))
data['coastlineSource']={'source':'© OpenStreetMap contributors','license':'ODbL-1.0','url':'https://www.openstreetmap.org/copyright','extractDate':'2026-12-24','method':'Directed natural=coastline, land on left, clipped/polygonized to crop; vertex mask'}
p.write_text(json.dumps(data,separators=(',',':'))+'\n')
