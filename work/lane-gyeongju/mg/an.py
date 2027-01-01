import pickle,sys,os,numpy as np,json; from shapely.geometry import *; from shapely.ops import unary_union
D=pickle.load(open(os.environ['S']+'/mg/hh.pkl','rb')); L=[l for l in D['lines'] if l['kind']=='wall' and len(l['line'])>1]; print(len(L),[ (r['name'],len(r['quads']),sum(r['old'])) for r in D['regions']]); print('skip',D['skip'])
Q=[Polygon(q).buffer(0) for _,q in D['all']]
W=[(l['osm'],LineString(l['line'])) for l in L if l['osm'] not in D['skip']]; from collections import Counter; print(Counter('plot' if '-plot-' in o else 'wall' if '-wall-' in o else 'map' for o,_ in W))
n=Counter(); ln=Counter()
for i,(o,g) in enumerate(W):
    k='plot' if '-plot-' in o else 'wall' if '-wall-' in o else 'map'; f=0; ln[k]+=g.length
    for p in (g.coords[0],g.coords[-1]):
        P=Point(p); d=min([q.distance(P) for q in Q]+[h.distance(P) for j,(_,h) in enumerate(W) if j!=i]+([0] if g.coords[0]==g.coords[-1] else []))
        f+=d>.6
    n[k,f]+=1
print(n,ln)
