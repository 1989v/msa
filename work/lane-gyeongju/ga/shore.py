"""shorelines and moles near the scene that the shared extract lacks. shore.py <pbf> <out> <lat> <lon> <half side>"""
import osmium,json,sys,math
lat,lon,R=map(float,sys.argv[3:6]); sx=111320*math.cos(math.radians(lat)); O=[]
class X(osmium.SimpleHandler):
    def way(s,w):
        t=w.tags; k='coastline' if t.get('natural')=='coastline' else t.get('man_made') if t.get('man_made') in('pier','breakwater','groyne') else None
        if not k: return
        try: q=[(round((n.lon-lon)*sx,1),round((n.lat-lat)*110574,1)) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if any(abs(x)<R and abs(y)<R for x,y in q): O.append(dict(kind=k,osm=f'way/{w.id}',line=q,name=t.get('name'),closed=w.is_closed()))
X().apply_file(sys.argv[1],locations=True,idx='flex_mem'); json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False)
for l in O: a=l['line']; print(l['kind'],l['osm'],l['name'],len(a),a[0],a[-1],[min(p[i] for p in a) for i in(0,1)],[max(p[i] for p in a) for i in(0,1)])
