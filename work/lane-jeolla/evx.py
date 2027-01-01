import osmium,json,math,os
LAT,LON,R=37.291521,127.20474,800.
kx,ky=111320*math.cos(math.radians(LAT)),110990.
P='~/.cache/msa-diorama/osm/south-korea-261230.osm.pbf'
K=('building','building:part','highway','natural','leisure','landuse','water','waterway','barrier','amenity','man_made','tourism','bridge','railway','roller_coaster','attraction','aerialway','playground','shop')
b=(LON-R/kx,LAT-R/ky,LON+R/kx,LAT+R/ky)
out=[]
class H(osmium.SimpleHandler):
    def way(s,w):
        try: n=w.nodes[0].location
        except Exception: return
        if not(b[0]<n.lon<b[2] and b[1]<n.lat<b[3]): return
        t=dict(w.tags)
        if not any(k in t for k in K): rel.append((w.id,[[round((n.lon-LON)*kx,1),round((n.lat-LAT)*ky,1)] for n in w.nodes])); return
        out.append(dict(id=w.id,t=t,q=[[round((n.lon-LON)*kx,1),round((n.lat-LAT)*ky,1)] for n in w.nodes],c=w.is_closed()))
    def node(s,n):
        if b[0]<n.location.lon<b[2] and b[1]<n.location.lat<b[3] and len(n.tags): pts.append(dict(t=dict(n.tags),p=[round((n.location.lon-LON)*kx,1),round((n.location.lat-LAT)*ky,1)]))
    def relation(s,r):
        t=dict(r.tags)
        if any(k in t for k in K): rels.append(dict(id=r.id,t=t,m=[(m.ref,m.role) for m in r.members if m.type=='w']))
rel=[];pts=[];rels=[]
H().apply_file(P,locations=True)
ids={o['id'] for o in out}|{i for i,_ in rel}; rels=[r for r in rels if any(m in ids for m,_ in r['m'])]
json.dump(dict(ways=out,bare=dict((str(i),q) for i,q in rel),pts=pts,rels=rels),open('ev/osm.json','w'),ensure_ascii=False)
print(len(out),len(rel),len(pts),len(rels))
