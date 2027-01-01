"""map features between the tour's own radius and a wider one: belt.py <site> <R> -> json {buildings,paths,areas} in the tour file's own form"""
import sys,json,math,osmium
sid,R=sys.argv[1],float(sys.argv[2]); d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); la,lo=d['origin']['lat'],d['origin']['lon']; sx=111320*math.cos(math.radians(la)); have={x.get('osm') for k in('buildings','paths','areas') for x in d[k]}
bb=(lo-R/sx,la-R/110574,lo+R/sx,la+R/110574); out=dict(buildings=[],paths=[],areas=[])
class H(osmium.SimpleHandler):
    def way(s,w):
        t=w.tags
        if not('highway' in t or 'building' in t or 'natural' in t or 'landuse' in t or 'leisure' in t or 'waterway' in t): return
        try: p=[(n.lon,n.lat) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if not any(bb[0]<=x<=bb[2] and bb[1]<=y<=bb[3] for x,y in p): return
        q=[round(v,1) for x,y in p for v in((x-lo)*sx,-(y-la)*110574)]; i=f'way/{w.id}'
        out['all']=out.get('all',[])+[(i,dict(t),q,i in have)]
H().apply_file(sys.argv[3],locations=True,idx='flex_mem'); json.dump(out['all'],open(sys.argv[4],'w'),ensure_ascii=False); print(len(out['all']))
