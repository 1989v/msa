#!/usr/bin/env python3
"""One PBF pass for every listed site that has no map yet, spatially dispatching real OSM features."""
import json,math,sys
from pathlib import Path
import osmium
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from extract import Extract,export
ROOT=Path(__file__).resolve().parents[2];LOCAL=Path('/tmp/kr-travel-1228/tour3d')
class Batch(osmium.SimpleHandler):
 def __init__(self,sites):
  super().__init__();self.handlers=[Extract(s) for s in sites];self.index=STRtree([h.bounds for h in self.handlers]);self.factory=osmium.geom.GeoJSONFactory();self.pois=[[] for s in sites]
 def dispatch(self,key,g,t,kind):
  for i in self.index.query(g):self.handlers[i].keep(key,g,t,kind)
 def node(self,n):
  if not n.tags.get('name'):return
  t=dict(n.tags)
  if not t.get('name') or not any(k in t for k in ['tourism','historic','natural']):return
  g=Point(n.location.lon,n.location.lat)
  for i in self.index.query(g):
   if self.handlers[i].bounds.covers(g):self.pois[i].append({'osm':f'node/{n.id}','name':t['name'],'lat':g.y,'lon':g.x})
 def way(self,w):
  t=dict(w.tags)
  if not ('highway' in t or 'waterway' in t):return
  try:self.dispatch('way/'+str(w.id),shape(json.loads(self.factory.create_linestring(w))),t,'path')
  except (RuntimeError,ValueError):pass
 def area(self,a):
  t=dict(a.tags);kind=None
  if 'building' in t or 'building:part' in t:kind='building'
  elif t.get('natural')=='water' or 'water' in t:kind='water'
  elif t.get('landuse') in ('forest','grass','meadow') or t.get('natural') in ('wood','scrub','grassland'):kind='forest' if t.get('natural')=='wood' or t.get('landuse')=='forest' else 'grass'
  elif t.get('leisure') in ('park','garden'):kind='grass'
  elif t.get('amenity')=='parking':kind='parking'
  elif t.get('highway')=='pedestrian':kind='plaza'
  if not kind:return
  try:self.dispatch(('way/' if a.from_way() else 'relation/')+str(a.orig_id()),shape(json.loads(self.factory.create_multipolygon(a))),t,kind)
  except (RuntimeError,ValueError):pass
if __name__=='__main__':
 LOCAL.mkdir(parents=True,exist_ok=True);sites=json.loads((ROOT/'src/pages/place/tour3d/sites.json').read_text());sites=[{**s,**s.get('center',{})} for s in sites if not (ROOT/f"public/dioramas/tours/{s['id']}.json").exists()];b=Batch(sites);b.apply_file(sys.argv[1],locations=True,idx='flex_mem');report=[]
 for i,h in enumerate(b.handlers):
  out=export(h,sys.argv[1]);sid=h.site['id'];(ROOT/f'public/dioramas/tours/{sid}.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');(LOCAL/f'{sid}-evidence.json').write_text(json.dumps({'features':list(h.features.values()),'pois':b.pois[i]},ensure_ascii=False)+'\n');report.append({'id':sid,'title':h.site['title'],**{k:len(out[k]) for k in ['buildings','paths','areas']}})
 (LOCAL/'geometry-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('EXTRACTED',len(report),'sites')
