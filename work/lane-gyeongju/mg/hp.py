def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
ed('land.py',[("def trees_lib(S,bamboo=False):","""def prism(occ,q,z0,z1):
    \"\"\"plain body that only casts shade in the light bake\"\"\"
    n=len(q); m=occ.g('city'); m.add(np.r_[np.c_[q,np.full(n,z0)],np.c_[q,np.full(n,z1)]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['concrete'],.5); t,_=tri(q); m.add(np.c_[q,np.full(n,z1)],[[int(i) for i in x] for x in t],None,I['concrete'],.5)
def trees_lib(S,bamboo=False):""")])
ed('place.py',[
("    ranges=[]\n    def node(","""    ranges=[]; hill=sp.get('hill')
    if hill:   # a village on a slope: every small building is a house with doors, windows and its own roof
        spot=lambda c,Z:any(np.hypot(c[0]-z[0],c[1]-z[1])<z[2] if len(z)==3 and np.ndim(z)==1 else inside(z,c) for z in Z); hp_=[village.Polygon(x['q']).buffer(0) for x in B]; ht_=village.STRtree(hp_); hl_=[(p['kind'],q) for p in d_['paths'] for q in[np.asarray(p['line'],float).reshape(-1,2)*[1,-1]] if len(q)>1 and p['kind'] not in('stream','river','drain')]; hw_=village.unary_union([village.LineString(q) for _,q in hl_]); village.prepare(hw_)
        [x.update(hill=i) for i,x in enumerate(B)]
    def node("""),
("        land.block(occ,city,rel,b,q,painted(c)); cnt['city']+=1\n","""        if hill and not r and b['kind'] not in('apartments','roof','commercial') and cv2.contourArea(q.astype(np.float32))<hill.get('max',420) and b['osm'] not in hill.get('not',[]) and spot(c,hill['z']):
            g=village.hillhouse(city,rel,q,zlib.crc32(b['osm'].encode()),ht_,hp_,x['hill'],hw_,spot(c,hill['near']),**{k:hill[k] for k in('walls','sheets','flat') if k in hill})
            if g: land.prism(occ,*g); cnt['hill']=cnt.get('hill',0)+1
            continue
        land.block(occ,city,rel,b,q,painted(c)); cnt['city']+=1
"""),
("    along={l['id'] for l in LM if l.get('make')=='arcade'}","""    if hill:
        village.hillsteps(walls,rel,[q for k,q in hl_ if k in('footway','path','steps') and spot(q.mean(0),hill['z'])],R); hk_=lambda c:any(hp_[k].distance(village.Point(c))<.35 for k in ht_.query(village.Point(c).buffer(.4))); print('poles',village.poles(base.g('poles'),land.I,rel,[q for k,q in hl_ if k in village.ROADS and spot(q.mean(0),hill['near'])],hk_))
    along={l['id'] for l in LM if l.get('make')=='arcade'}"""),
])
ed('village.py',[("from shapely import prepare, shortest_line\n","from shapely import prepare, shortest_line, STRtree\n")])
