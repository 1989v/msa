import osmium,json,os,numpy as np
S=os.environ['S']+'/ga/'; o=json.load(open('../../public/dioramas/tours/tour-126078.json'))['origin']; k=111320*np.cos(np.radians(o['lat'])); out=[]
P=lambda lon,lat:(round((lon-o['lon'])*k,1),round((lat-o['lat'])*110574,1)); ok=lambda p:abs(p[0])<1300 and abs(p[1])<1300
T=('natural','man_made','barrier','historic','tourism','amenity','artwork_type','seamark:type','leisure')
class A(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if not len(t) or not any(x in t for x in('natural','man_made','tourism','historic','seamark:type')): return
        p=P(n.location.lon,n.location.lat)
        if ok(p): out.append(('node',p,{x:t[x] for x in t.__iter__() and [y.k for y in t] if x in T or x=='name'}))
    def way(s,w):
        t=w.tags
        if not(t.get('natural') in('rock','bare_rock','reef','stone','shoal','cliff','beach') or t.get('man_made') in('breakwater','groyne','pier','embankment') or t.get('barrier') in('wall','retaining_wall') or 'artwork_type' in t): return
        try: q=[P(n.lon,n.lat) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if any(ok(p) for p in q): out.append(('way',q[:40],{y.k:y.v for y in t if y.k in T or y.k=='name'}))
A().apply_file(os.path.expanduser('~/.cache/msa-diorama/osm/south-korea-latest.osm.pbf'),locations=True); json.dump(out,open(S+'rock.json','w'),ensure_ascii=False)
for x in out: print(str(x)[:260])
