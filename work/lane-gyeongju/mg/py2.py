import re
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
F='../../src/pages/place/tour3d/diorama/'
ed(F+'material.ts',[("uSea: { value:","uTown: { value: 0 }, uSea: { value:")])
ed('pack.py',[("**({'sea':True} if D.get('sea') else {}),","**({'sea':True} if D.get('sea') else {}),**({'town':True} if D['spec'].get('hill') else {}),")])
s=open('village.py').read()
s=re.sub(r'HILL_WALLS=.*\nHILL_SHEETS=.*\n','''HILL_WALLS=((0,.14),(1,.13),(2,.13),(3,.20),(4,.15),(5,.03),(6,.03),(7,.08),(8,.02),(10,.02),(11,.01),(12,.01),(13,.05),(15,.03),(16,.09))   # numbers of the painted walls in the shader; 16 is brick
HILL_SHEETS=((0,.44),(1,.18),(3,.12),(2,.05),(5,.13),(4,.03),(6,.05))
''',s); open('village.py','w').write(s)
ed('village.py',[
("walls=HILL_WALLS,sheets=HILL_SHEETS,flat=.45):","walls=HILL_WALLS,sheets=HILL_SHEETS,flat=.36,as_=None):"),
("    n_+=low; first=","    n_=as_[0]-low if as_ else n_; n_+=low; first="),
("    code=roof|(pick(sheets)","    code=as_[1] if as_ else roof|(pick(sheets)"),
("""def poles(g,I,""","""def rows3(rows,c,z,kind,mark=0):
    d=np.round(np.c_[c,z]*10).astype(int); rows+=[kind,0,0,mark,len(d),*d[0],*np.diff(d,axis=0).ravel()]
def edges(rows,rel,lines,houses,others,near,kind,mark=0,fall=.16,gap=1.3,least=2):
    \"\"\"fence or parapet on the side of a lane where the ground falls away. lines: (path, distance from its middle). It stops at houses and where another way joins\"\"\"
    T=STRtree(houses); n=0
    for q,off in lines:
        l=LineString(q); k=max(1,int(round(l.length/1.5)))
        if l.length<3: continue
        v=np.linspace(0,1,k+1); c=np.array([l.interpolate(x,normalized=True).coords[0] for x in v]); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; f=np.c_[t[:,1],-t[:,0]]; a,b=rel.at(*(c+f*(off+1)).T),rel.at(*(c-f*(off+1)).T); s=1 if np.median(a-b)<0 else -1; p=c+f*off*s
        ok=((b-a)*s/(2*off+2)>fall)&np.array([near(x) and not any(houses[i].distance(Point(x))<.35 for i in T.query(Point(x).buffer(.4))) and not any(o is not q and LineString(o).distance(Point(x))<gap for o in others) for x in p]); z=rel.at(*p.T)+.05
        for w in np.split(np.arange(len(p)),np.nonzero(np.diff(ok.astype(int)))[0]+1):
            if ok[w[0]] and len(w)>least: rows3(rows,p[w],z[w],kind,mark); n+=1
    return n
def poles(g,I,"""),
])
ed('place.py',[
("**{k:hill[k] for k in('walls','sheets','flat') if k in hill})","**{k:hill[k] for k in('walls','sheets','flat') if k in hill},as_=hill.get('as',{}).get(b['osm']))"),
("cv2.contourArea(q.astype(np.float32))<hill.get('max',420) and","(cv2.contourArea(q.astype(np.float32))<hill.get('max',420) or b['osm'] in hill.get('as',{})) and"),
("        village.hillsteps(walls,rel,","        near_=lambda c:spot(c,hill['near']); all_=[q for k,q in hl_ if near_(q[0]) or near_(q[-1])]; print('fences',village.edges(walls,rel,[(q,1.15) for k,q in hl_ if k in('footway','path') and near_(q.mean(0))],hp_,all_,near_,9),'parapets',village.edges(walls,rel,[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS[p['kind']]/2+.35) for p in d_['paths'] if p['osm'] in hill.get('parapet',[])],hp_,[],near_,8,5,.06))\n        village.hillsteps(walls,rel,"),
])
