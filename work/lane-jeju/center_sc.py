"""move the map centre of the Suncheon bay wetland and draw its map again, this place only. usage: center_sc.py <dated pbf>"""
import sys,json,os,math; L=os.environ['LANE_ROOT']+'/portal-fe'; D='tour-126730'; pbf=sys.argv[1]
X,Y,R=-50.,-600.,1100; la0,lo0=34.8819,127.512; k=111320*math.cos(math.radians(la0))
C=dict(lat=round(la0+Y/110574,6),lon=round(lo0+X/k,6)); p=f'{L}/src/pages/place/tour3d/sites.json'; t=open(p).read(); i=t.index(f'"id": "{D}"'); j=t.index('\n  }',i); b=t[i:j]; s=json.loads('{'+b+'}')
import re
n=re.sub(r'"radius": \d+',f'"radius": {R}',b,1); n=re.sub(r'"center": \{[^}]*\}','"center": {\n      "lat": %s,\n      "lon": %s\n    }'%(C['lat'],C['lon']),n,1); open(p,'w').write(t[:i]+n+t[j:]); site=next(q for q in json.load(open(p)) if q['id']==D); print(site['radius'],site['center']); site={**site,**site['center']}
sys.path.insert(0,f'{L}/scripts/tour3d-data'); import extract as E
h=E.Extract(site); h.apply_file(pbf,locations=True,idx='flex_mem'); out=E.export(h,pbf); open(f'{L}/public/dioramas/tours/{D}.json','w').write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n'); print({k:len(out[k]) for k in('buildings','paths','areas')},out['origin'],out['source'].get('extractDate'))
