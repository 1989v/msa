"""everything mapped round the cable car, in metres east and north of the scene's origin"""
import osmium,json,math,os
LA,LO=34.929922,128.051174; kx=111320*math.cos(math.radians(LA)); ky=110940.
B=(34.912,128.030,34.953,128.078); OUT=dict(nodes=[],ways=[])
class H(osmium.SimpleHandler):
    def node(s,n):
        l=n.location
        if len(n.tags) and l.valid() and B[0]<l.lat<B[2] and B[1]<l.lon<B[3]: OUT['nodes'].append(dict(id=n.id,t=dict(n.tags),p=[round((l.lon-LO)*kx,1),round((l.lat-LA)*ky,1)]))
    def way(s,w):
        try: P=[(n.lat,n.lon) for n in w.nodes if n.location.valid()]
        except Exception: return
        if P and any(B[0]<a<B[2] and B[1]<b<B[3] for a,b in P) and len(w.tags): OUT['ways'].append(dict(id=w.id,t=dict(w.tags),q=[[round((b-LO)*kx,1),round((a-LA)*ky,1)] for a,b in P]))
import glob; f=sorted(glob.glob(os.environ['B']+'/osm/south-korea-2*.pbf'))[-1]; H().apply_file(f,locations=True,idx='flex_mem'); json.dump(OUT,open(os.environ['S']+'/sc/osm.json','w'),ensure_ascii=False); print({k:len(v) for k,v in OUT.items()})
