import json,sys,numpy as np
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
sys.path.insert(0,'.'); import land, lotteground as G
d=json.load(open('../../public/dioramas/tours/tour-2492348.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]
rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450.)
for p in d['paths']:
    if p['kind'] in('primary','primary_link','busway','secondary','tertiary','tertiary_link') :
        l=xy(p['line']); L=LineString(l)
        if L.length>45 and L.distance(G.plan()['block'])<220: print(p['kind'],p['osm'],round(L.length),l.round().astype(int).tolist()[:: max(1,len(l)//5)],'z',rel.at(l[:,0],l[:,1]).round(1).tolist()[::max(1,len(l)//5)],{k:v for k,v in p.items() if k not in('line','osm','kind')})
X=[p for p in d['paths'] if p['kind'] in('footway','cycleway') and 'cross' in json.dumps(p)]; print(len(X),X[:2])
