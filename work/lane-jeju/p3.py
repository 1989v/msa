import os
p=os.path.expandvars('$S/gen_bj.py'); s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(a[:80],s.count(a)); s=s.replace(a,b)
r("cards=84,size=.46,burl=10","cards=120,size=.36,burl=10")
i=s.index("rg=np.random.default_rng(9);"); j=s.index("print('elders'")
s=s[:i]+"""rg=np.random.default_rng(9); L=LineString(loop); S_=L.length; E=[]; LB=LineString(way[B]); NEAR=230.; FINE=62.
for a,rr in((150,15.5),(112,17),(74,18),(186,14.5),(222,17),(256,18.5),(36,20),(12,16.5),(-78,19.5)):   # the wood closes in behind the old tree
    a=np.radians(a); E.append([round(TX+rr*np.cos(a),1),round(TY+rr*np.sin(a),1),round(float(rg.uniform(10.5,13)),1),round(float(rg.random()*6.28),2)])
F=np.radians(-52); EYE=np.array([TX+23.5*np.cos(F),TY+23.5*np.sin(F)]); sight=LineString([(TX,TY),(TX+30*np.cos(F),TY+30*np.sin(F))])
for u,far in((3.9,False),(9.,False),(14.5,True)):   # rows along both sides of the walk, loose ones farther off
    for side_ in(-1,1):
        for s in np.arange(rg.uniform(0,6),S_,8.6 if not far else 10.5):
            q0=np.array(L.interpolate(s).coords[0]); q=np.array(L.interpolate(min(s+1,S_)).coords[0])-q0; n=np.array([-q[1],q[0]])/(np.hypot(*q)+1e-9); c=q0+n*side_*(u+rg.uniform(0,3.6))+q*rg.uniform(-2.5,2.5)
            if np.hypot(*(c-[TX,TY]))>NEAR or max(abs(c))>440 or np.hypot(*(c-[TX,TY]))<14 or L.distance(Point(c))<3.7 or LB.distance(Point(c))<4 or sight.distance(Point(c))<7.5 or any(np.hypot(c[0]-e[0],c[1]-e[1])<7.2 for e in E): continue
            E.append([round(float(c[0]),1),round(float(c[1]),1),round(float(rg.uniform(9,13)),1),round(float(rg.random()*6.28),2)])
fine=lambda e:np.hypot(e[0]-TX,e[1]-TY)<FINE; G=[e for e in E if not fine(e)]; E0=[e for e in E if fine(e)]; print('fine',len(E0),'light',len(G))
"""+s[j:]
r("F=np.radians(-40); u=np.array([np.cos(F),np.sin(F)]); from shapely","u=np.array([np.cos(F),np.sin(F)]); from shapely")
r("LineString([(TX,TY),(TX+u[0]*46,TY+u[1]*46)]).buffer(8)]+[L.buffer(3.2),","LineString([(TX,TY),(TX+u[0]*46,TY+u[1]*46)]).buffer(8)]+[L.buffer(17),")
r("strips=[side(k,2.6,9.)","side=lambda k,w0,w1:[]\nstrips=[] and [side(k,2.6,9.)")
r("front=float(sys.argv[1]) if len(sys.argv)>1 else -40,dist=37,rises=[.22,.34,.5]","view=[round(float(EYE[0]),1),round(float(EYE[1]),1),EZ,TX,TY,TZ]")
r("near=[TX,TY,190]","near=[TX,TY,190]; EZ,TZ=3.4,5.6; PATH=[[round(float(q[0]),1),round(float(q[1]),1),17] for q in(np.array(L.interpolate(t).coords[0]) for t in np.arange(0,S_,11)) if np.hypot(q[0]-TX,q[1]-TY)<NEAR]")
r(",elders=E,",",elders=E0,grove=G,")
r("]+[[TX,TY,12.5]]+","]+PATH+[[TX,TY,12.5]]+")
r("dict(line=ring_(6.4,-60,240),w=1.8,mat='timber',rail=1.05,rails='timber')","dict(line=ring_(6.4,-60,240),w=1.8,mat='timber',rail=1.05,rails='timber',boards=.17,square=.11)")
r("[[q,int(Polygon(q).area*1.5)+1,.72] for q in FERN]+[[q,int(Polygon(q).area*.85)+1,.72] for q in EDGE]","[[q,int(Polygon(q).area*2.1)+1,.86] for q in FERN]+[[q,int(Polygon(q).area*.8)+1,.86] for q in EDGE]")
open(p,'w').write(s)
