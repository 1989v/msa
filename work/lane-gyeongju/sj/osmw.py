import sys,xml.etree.ElementTree as E,numpy as np,os
t=E.parse(os.environ['S']+'/sj/osm/map.osm').getroot(); la,lo=35.178185,129.201096
N={n.get('id'):((float(n.get('lon'))-lo)*111320*np.cos(np.radians(la)),(float(n.get('lat'))-la)*110950) for n in t.iter('node')}
keys=sys.argv[1].split(',')
for w in t.iter('way'):
    g={a.get('k'):a.get('v') for a in w.iter('tag')}
    if any(k in g for k in keys):
        q=[N[r.get('ref')] for r in w.iter('nd') if r.get('ref') in N]; q=[p for p in q if abs(p[0])<700 and abs(p[1])<700]
        if q: print(w.get('id'),{k:v for k,v in g.items() if k in('railway','name','bridge','building','building:levels','layer','tunnel','usage','service','man_made','amenity','parking','surface','natural','barrier','leisure','platform','landuse')},' '.join(f'{a:.0f},{b:.0f}' for a,b in q[:40]))
