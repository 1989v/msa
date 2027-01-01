import osmium,math,sys
la0,lo0=37.889898,126.740186
class H(osmium.SimpleHandler):
    def show(s,k,o,la,lo):
        x=(lo-lo0)*111320*math.cos(math.radians(la0)); y=(la-la0)*110990
        if abs(x)<470 and abs(y)<470:
            t=dict(o.tags)
            if t and any(a in t for a in('historic','memorial','tourism','railway','man_made','artwork_type','monument','amenity','leisure','name')): print(k,o.id,round(x),round(y),{a:b for a,b in t.items() if a in('name','name:en','historic','memorial','tourism','railway','man_made','artwork_type','amenity','leisure','height','inscription','start_date','building')})
    def node(s,n): s.show('n',n,n.location.lat,n.location.lon)
    def way(s,w):
        p=[(n.lat,n.lon) for n in w.nodes if n.location.valid()]
        if p: s.show('w',w,sum(a for a,_ in p)/len(p),sum(b for _,b in p)/len(p))
H().apply_file(sys.argv[1],locations=True)
