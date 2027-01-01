import osmium,sys,numpy as np
la,lo,r=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); k=111320*np.cos(np.radians(la)); d=r/110574; D=r/k
class H(osmium.SimpleHandler):
    def way(s,w):
        t=dict(w.tags)
        if not any(q in t for q in('man_made','natural','bridge','highway','building')): return
        try: P=[((n.lon-lo)*k,(n.lat-la)*110574) for n in w.nodes]
        except Exception: return
        if any(abs(x)<r and abs(y)<r for x,y in P) and (t.get('man_made') in('breakwater','pier','groyne') or t.get('bridge') or t.get('natural')=='coastline'): print(w.id,{q:t[q] for q in t if q in('man_made','bridge','highway','name','natural')},len(P),[(round(x),round(y)) for x,y in P][:46])
H().apply_file(sys.argv[4],locations=True,filters=[osmium.filter.KeyFilter('man_made','bridge')])
