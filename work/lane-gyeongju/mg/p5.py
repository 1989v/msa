s=open('place.py').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r("        [x.update(hill=i) for i,x in enumerate(B)]\n","""        [x.update(hill=i) for i,x in enumerate(B)]; near_=lambda c:spot(c,hill['near'])
        def hut(b,q,i):
            g=village.hillhouse(city,rel,q,zlib.crc32(b['osm'].encode()),ht_,hp_,i,hw_,near_(q.mean(0)),**{k:hill[k] for k in('walls','sheets','flat','gallery') if k in hill},as_=hill.get('as',{}).get(b['osm']))
            if g: land.prism(occ,*g); cnt['hill']=cnt.get('hill',0)+1
            return bool(g)
""")
i=s.index("            g=village.hillhouse(city,rel,q,zlib.crc32(b['osm'].encode()),ht_,hp_,x['hill']"); j=s.index("            continue\n",i); s=s[:i]+"            hut(b,q,x['hill'])\n"+s[j:]
i=s.index("land.infill(gr,cover"); j=s.index(" if sp.get('infill',True) else []",i); call=s[i:j]; s=s[:i]+"(filled if hill else fill_())"+s[j:]
assert call.endswith("town=sp.get('town',0))") and "out_(sp.get('empty',[]))" in call
call=call.replace("+out_(sp.get('empty',[]))","+[land.circle(*z) if np.ndim(z)==1 and len(z)==3 else np.array(z,float) for z in sp.get('empty',[])]+list(avoid)").replace("town=sp.get('town',0))","town=sp.get('town',0),size=size)")
r("    if hill:\n        near_=lambda c:spot(c,hill['near']); all_=","""    along={l['id'] for l in LM if l.get('make')=='arcade'}   # a roofed market street stands among its shops
    fill_=lambda avoid=(),size=None:"""+call+"""
    if hill:
        m0=len(walls); murals=village.edges(walls,rel,[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS[p['kind']]/2+.5) for p in d_['paths'] if p['osm'] in hill.get('murals',{}).get('ways',[])],hp_,[],lambda c:near_(c) and not spot(c,hill['murals'].get('not',[])),10,1,hill.get('murals',{}).get('fall',.1),1.3,3,True,hill.get('murals',{}).get('h',1.9)); filled=fill_([village.LineString(q).buffer(2.4).exterior.coords for q in village.lines3(walls[m0:])],lambda c:hill.get('small',1.) if near_(c) else 1.) if sp.get('infill',True) else []
        lots=[x for x in filled if x['b']['kind']!='yes' and spot(x['q'].mean(0),hill['z'])]; [x.update(hill=len(hp_)+i) for i,x in enumerate(lots)]; hp_+=[village.Polygon(x['q']) for x in lots]; ht_=village.STRtree(hp_); print('murals',murals,'estimated houses',len(lots))
        all_=""")
r("""    along={l['id'] for l in LM if l.get('make')=='arcade'}   # a roofed market street stands among its shops
    works.ground(""","    works.ground(")
r("[(hill and lot(x) or land.block(","['hill' in x and hut(x['b'],x['q'],x['hill']) or land.block(") if s.count("[(hill and lot(x) or land.block(") else None
open('place.py','w').write(s)
s=open('land.py').read()
a="def infill(gr,cover,R,rings,avoid=(),cap=None,seed=21,large=(),town=0):"; assert s.count(a)==1; s=s.replace(a,"def infill(gr,cover,R,rings,avoid=(),cap=None,seed=21,large=(),town=0,size=None):")
a="(r.uniform(6.5,9),r.uniform(6,8.5)); n=np.array([gx[a,b],-gy[a,b]]);"; assert s.count(a)==1; s=s.replace(a,"(r.uniform(6.5,9),r.uniform(6,8.5)); k=1. if size is None else size((b/f-R,R-a/f)); lw,ld=lw*k,ld*k; n=np.array([gx[a,b],-gy[a,b]]);")
a="town: radius round the middle that is filled before the rest\"\"\""; assert s.count(a)==1; s=s.replace(a,"town: radius round the middle that is filled before the rest. size: scale of a house by its place\"\"\"")
open('land.py','w').write(s)
s=open('village.py').read(); a="def edges(rows,rel,"; assert s.count(a)==1
s=s.replace(a,'''def lines3(rows):
    """plan lines of wall records"""
    i=0; L=[]
    while i<len(rows): n=rows[i+4]; L.append(np.cumsum(np.array(rows[i+5:i+5+3*n]).reshape(-1,3),0)[:,:2]/10); i+=5+3*n
    return L
'''+a); open('village.py','w').write(s)
