# ways, nodes and relations of the streets of Insadong, in metres from the origin of the site
import osmium,json,math,os
LAT,LON=37.5754616322,126.9835230884; sx=111320*math.cos(math.radians(LAT)); X0,X1,Y0,Y1=-120,460,-520,120
b=(LON+X0/sx,LAT+Y0/110574,LON+X1/sx,LAT+Y1/110574); out=dict(ways=[],nodes=[],rels=[])
class H(osmium.SimpleHandler):
    def node(s,n):
        if len(n.tags) and b[0]<n.location.lon<b[2] and b[1]<n.location.lat<b[3]: out['nodes'].append(dict(id=n.id,at=[round((n.location.lon-LON)*sx,1),round((n.location.lat-LAT)*110574,1)],tags=dict(n.tags)))
    def way(s,w):
        try: q=[((n.lon-LON)*sx,(n.lat-LAT)*110574) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if any(X0<x<X1 and Y0<y<Y1 for x,y in q): out['ways'].append(dict(id=w.id,tags=dict(w.tags),line=[[round(x,1),round(y,1)] for x,y in q]))
    def relation(s,r):
        k=dict(r.tags)
        if k.get('natural') in('water','wetland','coastline') or k.get('type')=='multipolygon': out['rels'].append(dict(id=r.id,tags=k,m=[(m.type,m.ref,m.role) for m in r.members]))
H().apply_file(os.path.expanduser('~/.cache/msa-diorama/osm/south-korea-latest.osm.pbf'),locations=True,idx='flex_mem')
ids={w['id'] for w in out['ways']}; out['rels']=[r for r in out['rels'] if any(t=='w' and i in ids for t,i,_ in r['m'])]
json.dump(out,open(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/osm_is.json'),'w'),ensure_ascii=False); print({k:len(v) for k,v in out.items()})
