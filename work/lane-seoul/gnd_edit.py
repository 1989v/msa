import re
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/scripts/diorama/'
def sub(f,prs):
    t=open(D+f).read()
    for a,b in prs: assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    open(D+f,'w').write(t)
sub('cityroads.py',[
("def strip(g,L,z,a,b,o,h,mat","""def drawn(g,z):
    \"\"\"height of the sheets already laid in g: paint that follows the smooth surface z sinks under their flat triangles here and there\"\"\"
    V=np.concatenate(g.v); F=[f for f in g.f if len(f)==3]; C=V[np.array(F)]; flat_=np.abs(np.cross(C[:,1,:2]-C[:,0,:2],C[:,2,:2]-C[:,0,:2]))>1e-3; C=C[flat_]; K=shapely.STRtree(shapely.polygons(C[:,:,:2]))
    def f(P):
        P=np.asarray(P,float)[:,:2]; h=z(P)
        for i,j in K.query(shapely.points(P),predicate='intersects').T: a,b,c=C[j]; n=np.cross(b-a,c-a); h[i]=a[2]-((P[i]-a[:2])@n[:2])/n[2]
        return h
    return f
def strip(g,L,z,a,b,o,h,mat"""),
("        for i,(l,w) in enumerate(zip(G,lines)):\n            W,n,kind=w[:3]; o0=W/2-.35; st=8.","        y=drawn(g,z) if merge and not lite else z\n        for i,(l,w) in enumerate(zip(G,lines)):\n            W,n,kind=w[:3]; o0=W/2-.35; st=8."),
("for a,b in A: b>a+.5 and strip(m,l,z,a,b,o","for a,b in A: b>a+.5 and strip(m,l,y,a,b,o"),
("strip(m,l,z,s-.9,s-.3,0.,W/2-.6,'cleanwhite')","strip(m,l,y,s-.9,s-.3,0.,W/2-.6,'cleanwhite')"),
("strip(m,a,z,s,s+.46,0.,1.9,'cleanwhite',.024)","strip(m,a,y,s,s+.46,0.,1.9,'cleanwhite',.024)")])
sub('lotteground.py',[
("PAVE,PLAZA,KERB,TURF,WHITE,ROADWAY='paleslab'","PAVE,PLAZA,KERB,TURF,WHITE,ROADWAY='slabpave'"),
("LAWN=dict(\n","WEST=Polygon([(-140,8),(-140,76),(-112,95),(-64,80),(-62.5,78.3),(-76.4,57.7),(-82.8,26.7),(-80.2,9.4),(-71.2,-10.3),(-45.2,-50.2),(-46.,-61.),(-60.,-69.),(-66.,-74.),(-90.,-26.),(-103.,-12.)]).buffer(0)      # the brick walk under the pines\nLAWN=dict(\n"),
("sheet(g,rest.difference(inner),flat_(0.),PAVE,st*1.4,edge=10. if lite else 6.)","brick=rest.difference(inner).intersection(WEST); rim=unary_union([p for k,p in K['lawns'].items() if westward(k,p)]).buffer(.42); sheet(g,rest.difference(inner).difference(WEST),flat_(0.),PAVE,st*1.4,edge=10. if lite else 6.); sheet(g,brick.difference(rim),flat_(0.),'brickpave',st*1.4,edge=10. if lite else 6.); sheet(g,brick.intersection(rim),flat_(0.),'rawgranite',st*1.4,edge=10. if lite else 3.)"),
("    for k,p in K['lawns'].items(): edged(b,p,0.,","    for k,p in K['lawns'].items(): mound(b,p,lite) if westward(k,p) else edged(b,p,0.,"),
("def canopy(g,A,B,lite,sign=True):","""def westward(k,p):
    \"\"\"bed of the pine walk: no stone round it, heaped earth under azaleas\"\"\"
    return k[0]=='i' and WEST.contains(p.centroid)
RISE=lambda d:.06+.50*(1-np.exp(-np.maximum(d,0)/.8))
def mound(g,p,lite):
    p=p.buffer(-.02); sheet(g,p,lambda P:RISE(shapely.distance(shapely.points(P),p.exterior)),'turf' if False else 'duff',12. if lite else 1.1,edge=6. if lite else 1.8)
def canopy(g,A,B,lite,sign=True):"""),
("    S.put('roadlight',Y); hedge(S,K); return S","    S.put('roadlight',Y); hedge(S,K); azaleas(S,K); walkside(S,K); return S"),
("        e=p.buffer(-.75); e=big(e) if not e.is_empty else None\n        if e is None or e.is_empty: continue","        e=p.buffer(-.75); e=big(e) if not e.is_empty else None\n        if e is None or e.is_empty or westward(k,p): continue"),
("def plaza(): c=np.array((40.,20.))","""def azaleas(S,K):
    \"\"\"beds of the pine walk filled to the edge: drifts of white azalea with a little magenta, clipped green bushes between them\"\"\"
    from steelmuseum import clump
    R=np.random.default_rng(9); N_=('white','pink','green'); X={(n,i):[] for n in N_ for i in range(2)}
    for i in range(2): clump(S,f'lottewhite{i}',60,.13,(.56,.56,.34),('bloomw','azaleasprig',.66),R); clump(S,f'lottepink{i}',56,.13,(.52,.52,.32),('bloomm','azaleasprig',.6),R); clump(S,f'lottegreen{i}',64,.14,(.58,.58,.36),('boxsprig','azaleasprig',.6),R)
    for k,p in K['lawns'].items():
        if not westward(k,p): continue
        x0,y0,x1,y1=p.bounds; q=p.buffer(-.34); o=R.random()*6
        for j,y in enumerate(np.arange(y0,y1,.74)):
            for x in np.arange(x0+(j%2)*.42,x1,.84):
                c=np.array((x,y))+R.normal(0,.10,2); P=Point(*c)
                if not q.contains(P): continue
                d=p.exterior.distance(P); w=np.sin(x*.52+o)+np.sin(y*.43+o*2)+.6*np.sin((x+y)*.9); n='green' if w<-.45 or d>1.9 and R.random()<.5 else 'pink' if R.random()<.10 else 'white'; s=R.uniform(.88,1.18); X[n,int(R.integers(2))].append(T((*c,float(RISE(d))+.16*s),rz=R.uniform(0,6.3),s=(s,s,s*.95)))
    for (n,i),x in X.items(): S.put(f'lotte{n}{i}',x)
def walkside(S,K):
    \"\"\"white information posts that lean back a little on a steel foot, and dark benches beside the beds\"\"\"
    m=M(); t=np.radians(5.); W=np.eye(4); W[:3,1]=(0,np.cos(t),-np.sin(t)); W[:3,2]=(0,np.sin(t),np.cos(t))
    sd=[(-.40,.55),(-.40,2.30),(-.36,2.36),(.36,2.36),(.40,2.30),(.40,.95),(.30,.78),(.12,.60),(.02,.30),(0.,0.),(-.40,0.)]; n=len(sd); V=np.array([(x,y,z) for y in(-.13,.13) for x,z in sd])@W[:3,:3].T; m.add(V,[list(range(n)),list(range(n,2*n))[::-1]]+[[(i+1)%n,i,i+n,(i+1)%n+n] for i in range(n)],None,I['cleanwhite'],.5)
    for x0,x1,z0,z1,c in((-.31,.31,.72,2.02,'slatepanel'),(-.24,.10,1.62,1.90,'cleanwhite'),(-.24,.22,1.08,1.50,'panelwhite'),(-.24,.02,.82,.96,'cleanwhite'),(-.30,-.06,2.12,2.22,'inkmetal')): bump(m,W,x0,x1,z0,z1,.145 if c!='slatepanel' else .138,c,cap=False)
    for a,b in(((.06,0,0),(.34,0,.84)),((.34,0,0),(.34,0,.84)),((.34,0,.02),(.16,0,.56))): bar(m,a,b,.06,'tubegrey')
    S.lib['infopost']=('m',m); m=M(); box(m,(0,0,.42),(1.9,.46,.07),0,I['duskwood'] if 'duskwood' in I else I['umberboard'],rnd=.5); [box(m,(s*.82,0,.20),(.10,.42,.40),0,I['inkmetal'],rnd=.5) for s in(-1,1)]; S.lib['walkbench']=('m',m)
    S.put('infopost',[T((x,y,0),rz=np.radians(38.)) for x,y in((-83.,-22.7),(-84.5,-23.3),(-86.,-23.9))]); B=[]
    for (x,y,a_,l,w),f in(((-84,-10,np.radians(-62),13,5.),(-.15,.30)),((-92.5,12,np.radians(-72),14,5.5),(-.2,.25)),((-95,33,np.radians(88),14,5.5),(0.,))):
        d=np.array([np.cos(a_),np.sin(a_)]); o=np.array([-d[1],d[0]]); o=o if o[0]>0 else -o; B+=[T((*(np.array((x,y))+d*l*k+o*(w/2+.95)),0),rz=a_) for k in f]
    S.put('walkbench',B)
def plaza(): c=np.array((40.,20.))""")])
t=open(D+'lotteground.py').read(); t=t.replace("'turf' if False else 'duff'","'duff'"); open(D+'lotteground.py','w').write(t)
