import osmium,sys,json,math
la,lo,r,src,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5]
kx=111320*math.cos(math.radians(la)); ky=110950
def xy(a,b): return [round((b-lo)*kx,1),round((a-la)*ky,1)]
R=[]
class H(osmium.SimpleHandler):
    def node(s,n):
        if len(n.tags) and n.location.valid():
            p=xy(n.location.lat,n.location.lon)
            if abs(p[0])<r and abs(p[1])<r: R.append(['n%d'%n.id,dict(n.tags),[p]])
    def way(s,w):
        P=[xy(n.location.lat,n.location.lon) for n in w.nodes if n.location.valid()]
        if P and any(abs(p[0])<r and abs(p[1])<r for p in P): R.append(['w%d'%w.id,dict(w.tags),P])
H().apply_file(src,locations=True,idx='flex_mem')
json.dump(R,open(out,'w'),ensure_ascii=False); print(len(R))
