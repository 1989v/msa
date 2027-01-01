import re,os
S=os.environ['S']
def edit(p,rs):
    t=open(p).read()
    for a,b in rs: assert t.count(a)==1,(p,t.count(a),a[:100]); t=t.replace(a,b)
    open(p,'w').write(t)
# ------------------------------------------------ bridge: walk and covered part where three photographs agree
t=open('lotteworld.py').read()
i=t.index("    D=np.array([(117.,-154.5)"); j=t.index("mid=(c(OUT2[0])+c(OUT2[1]))/2",i)
t=t[:i]+"""    M0,d=np.array((123.45,-148.2)),np.array((-.3051,.9523)); D=np.array([M0+d*.6,(125.,-151.9),(127.2,-158.9),(129.6,-165.8),(132.7,-172.7),(136.1,-179.),(139.8,-185.8),(143.1,-192.2)]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(D,axis=0).T))]; zu=11.6-5.1*s/s[-1]; A_,B_,_=band(D,9.7,zu,zu-1.5,CL,'walkpaver')
    if fine:       # pierced band along the parapets
        for Q in(A_*.964+B_*.036-0,B_*.964+A_*.036):
            l=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
            for v in np.arange(.5,l[-1]-.3,.44): p=np.array([np.interp(v,l,Q[:,k]) for k in(0,1)]); k=min(int(np.searchsorted(l,v)),len(l)-1); dd=Q[k]-Q[k-1]; box(g,(0,0,0),(.17,.40,.15),0,I['stonepanel'],.5,T=T((*p,np.interp(v,l,zu)+.80),rz=np.arctan2(dd[1],dd[0])))
    """+t[j:]
i=t.index("    a_,b_=c((138.,-189.9)),c((141.7,-188.4))"); j=t.index("    # the two smaller bridges east and west of it",i)
t=t[:i]+'''    y=np.linspace(-1,1,7 if lite else 13); q0=c((142.9,-194.)); q1=c((136.5,-186.6)); dd=(q1-q0)/np.hypot(*(q1-q0)); nn=np.array([-dd[1],dd[0]])       # low glass hood over the stairs
    X=np.array([[(*(q0+dd*(1.4+x)+nn*(.9+1.75*v)),7.+.45*x/7.+1.1*(1-v*v)) for v in y] for x in(0,7.6)]); grid(g,X,I['walkglass'],uv=np.array([[(x/1.1,v*1.9) for v in y] for x in(0,7.6)]),smooth=True,rnd=.5); [tube(g,X[i],.09,'cleanwhite',4,cap=False) for i in(0,1)]
    for v in(13.2,26.4,39.): p=np.array([np.interp(v,s,D[:,i]) for i in(0,1)]); h=np.interp(v,s,zu)-1.5; k_=int(np.searchsorted(s,v)); e=D[k_]-D[k_-1]; n=np.array([-e[1],e[0]])/np.hypot(*e); [turn(g,p+n*k*3.6,[(.55,-1.),(.55,h-.7),(.95,h)],CL,8 if lite else 14) for k in(-1,1)]
    # covered part over the road: a walk below, a platform above it under half a cylinder of glass, flat eaves on both sides
    w_=np.array([-d[1],d[0]]); W=frame((*M0,0),(*d,0),(*w_,0),(0,0,1)); L=50.; RV,ZV=5.35,15.9; HO=np.arange(.2,L,8.05); BE='castlelime'
    box(g,(L/2,0,11.),(L,11.5,1.2),0,I[BE],.5,T=W); g.add(np.array([(.05,-5.6,11.63),(L,-5.6,11.63),(L,5.6,11.63),(.05,5.6,11.63)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0,0),(L/1.,0),(L/1.,11.2),(0,11.2)]],I['walkpaver'],.5)
    box(g,(L/2,0,15.25),(L-.3,11.3,.7),0,I['parksoffit'],.5,T=W); box(g,(.0,0,15.3),(.3,9.9,.9),0,I['terraceblue'],.5,T=W)
    a=np.linspace(0,np.pi,13 if lite else 25); ga=np.linspace(np.arcsin(2.25/RV),np.pi-np.arcsin(2.25/RV),11 if lite else 21); xs=np.linspace(0,L,8)
    for fl in(False,True): grid(g,np.array([[(x,np.cos(b)*RV,ZV+np.sin(b)*RV) for b in ga] for x in xs])@W[:3,:3].T+W[:3,3],I['walkglass'],uv=np.array([[((x-.2)/2.0125,b*RV/1.05) for b in ga] for x in xs]),smooth=True,rnd=.5,flip=fl)
    for x in HO[1:]: tube(g,np.array([(x,np.cos(b)*(RV+.06),ZV+np.sin(b)*(RV+.06)) for b in ga])@W[:3,:3].T+W[:3,3],.2,'cleanwhite',4,cap=False)
    def hoop(x0,x1,r0,r1,foot,mat):       # flat band in the shape of the vault, with legs
        q=[(r0,foot)]+[(np.cos(b)*r0,ZV+np.sin(b)*r0) for b in a]+[(-r0,foot)]; o=[(r1,foot)]+[(np.cos(b)*r1,ZV+np.sin(b)*r1) for b in a]+[(-r1,foot)]; f=lambda P,x:np.array([(x,*p) for p in P])@W[:3,:3].T+W[:3,3]
        for P,Q,x,y_,fl in((q,o,x0,x0,False),(o,o,x0,x1,False),(q,q,x0,x1,True)): grid(g,np.stack([f(P,x),f(Q,y_)],1),I[mat],smooth=False,rnd=.5,flip=fl)
    hoop(-.28,.3,RV-.18,RV+.42,15.,'cleanwhite')
    for k in(-1,1):
        box(g,(L/2,k*5.75,18.2),(L,1.9,.2),0,I['slatealu'],.5,T=W); box(g,(-.12,k*5.8,18.16),(.3,2.,.42),0,I['cleanwhite'],.5,T=W); box(g,(L/2,k*6.72,18.16),(L,.1,.34),0,I['cleanwhite'],.5,T=W); box(g,(L/2,k*4.86,16.9),(L-.4,.06,2.5),0,I['parksoffit'],.5,T=W)
        box(g,(L/2,k*5.6,15.25),(L,.34,.8),0,I[BE],.5,T=W); box(g,(L/2,k*5.68,11.85),(L,.2,.34),0,I['beigepaver'],.5,T=W); [box(g,(L/2,k*5.68,z),(L,.07,.07),0,I[BE],.5,T=W) for z in(12.35,12.7)]
        for x in HO: box(g,(x,k*5.6,14.85),(.34,.34,6.5),0,I[BE],.5,T=W)
        for x0 in HO[:-1]:
            tt=np.linspace(0,1,7 if lite else 15); lo=14.95-1.35*np.abs(2*tt-1)**2.6; P=np.array([[(x0+.15+7.75*u,k*5.6,z),(x0+.15+7.75*u,k*5.6,14.95)] for u,z in zip(tt,lo)]); [grid(g,P@W[:3,:3].T+W[:3,3],I[BE],smooth=False,rnd=.5,flip=f_) for f_ in(False,True)]
            if fine: [box(g,(x,k*5.68,12.3),(.05,.05,.8),0,I[BE],.5,T=W) for x in np.arange(x0+.5,x0+8.,.55)]
    for x in(4.,27.2): [turn(g,M0+d*x+w_*k*4.4,[(.62,-.6),(.62,9.7),(.9,10.45)],'rawgranite',8 if lite else 14) for k in(-1,1)]
    Wh,_=face((99.6,-105.),(130.3,-95.5)); q=np.linalg.solve(np.c_[d,-Wh[:2,0]],Wh[:2,3]-M0); x_=q[1]; o=[(x_+np.cos(b)*r,ZV+np.sin(b)*r) for r,bb in((6.5,a),(5.5,a[::-1])) for b in bb]; poly(g,Wh,o,-.42,BE); R_=[(x_+np.cos(b)*6.5,ZV+np.sin(b)*6.5) for b in a]; grid(g,np.array([[(u,-.42,z),(u,0,z)] for u,z in R_])@Wh[:3,:3].T+Wh[:3,3],I[BE],smooth=False,rnd=.5)
'''+t[j:]
a="        S.lib['lw_lamp']=('m',lantern())"; assert t.count(a)==1
t=t.replace(a,"""        for v in np.arange(3.5,s[-1]-5.,5.3):
            p=np.array([np.interp(v,s,D[:,i]) for i in(0,1)]); k_=int(np.searchsorted(s,v)); e=D[k_]-D[k_-1]; n=np.array([-e[1],e[0]])/np.hypot(*e); [S.put('lw_lamp',[T((*(p+n*k*4.15),np.interp(v,s,zu)))]) for k in(-1,1)]
"""+a)
# ------------------------------------------------ painted bays on the parking deck
a="K=mass(K,24.6,roof='cityasphalt',rim=1.2)"; assert t.count(a)==1
t=t.replace(a,a+"""
    if not lite:
        kp=Polygon(K).buffer(-2.2); ka=np.array((.2755,-.9613)); kn=np.array((.9613,.2755)); ko=np.array((-236.,-36.))
        for v0,v1,sl in((-23.5,-18.4,1),(-9.6,-4.7,1),(-4.7,.2,-1),(9.4,14.3,1),(14.3,19.2,-1)):
            for u in np.arange(-70,72,2.5):
                a_,b_=ko+ka*(u+1.9*sl)+kn*v0,ko+ka*(u-0*sl)+kn*v1
                if kp.contains(LineString([a_,b_])): e_=(b_-a_)/np.hypot(*(b_-a_)); m_=np.array([-e_[1],e_[0]])*.075; g.add(np.array([(*a_-m_,24.63),(*b_-m_,24.63),(*b_+m_,24.63),(*a_+m_,24.63)]),[[3,2,1,0]],None,I['roadwhite'],.5)""")
open('lotteworld.py','w').write(t)
# ------------------------------------------------ island: closed parapets with a pierced band, dark setts, tubs and lamps
edit('islegrounds.py',[("'ashpaver','redpaver'","'darkpaver','redpaver'"),
 ("    for e in(-1,1): p=[a+n*e*(w/2-.15)-d*.2,b+n*e*(w/2-.15)+d*.2]; rails(S.BL,g,p,z,h=1.05,pitch=.42) if fine","    for e in(-1,1): p=[a+n*e*(w/2-.15)-d*.2,b+n*e*(w/2-.15)+d*.2]; closed(S.BL,g,p,z) if fine"),
 ("            if fine: rails(S.BL,g,q,TOP+.18,h=.98,pitch=.42); [box(","            if fine: closed(S.BL,g,q,TOP+.12); [box("),
 ("def span(S,g,a,b,w,fine","""def closed(m,g,path,z):
    \"\"\"parapet of render, open only in a low row under its rail\"\"\"
    path=np.asarray(path,float); rails(m,g,path,z+.60,h=.46,pitch=.40)
    for a,b in zip(path,path[1:]): L=np.hypot(*(b-a)); box(g,(L/2,0,.32),(L+.1,.24,.66),0,I[CL],.5,T=frame((*a,z),(*(b-a)/L,0),(-(b-a)[1]/L,(b-a)[0]/L,0),(0,0,1)))
def span(S,g,a,b,w,fine"""),
 ("def _ground(fine,outer,islet,walks,quay,spans,beds):","def _ground(fine,outer,islet,walks,quay,spans,beds,tubs=(),lamps=()):"),
 ("sheet(g,way,lambda P:np.full(len(P),TOP),WALK,9.,edge=7.); ","""sq=unary_union([Polygon(q).buffer(0) for k,w,q in walks if k=='area']).intersection(inner); c0=np.array(sq.centroid.coords[0]); bands=sq.difference(sq.buffer(-.8)) if not sq.is_empty else sq
    if fine and not sq.is_empty:       # pale bands in the paving of the squares
        bands=unary_union([bands]+[LineString([c0+r*np.array([np.cos(a+q*np.pi/2),np.sin(a+q*np.pi/2)]) + k*8.*np.array([-np.sin(a+q*np.pi/2),np.cos(a+q*np.pi/2)]) for r in(-90,90)]).buffer(.22,cap_style=2) for a in(.5,) for q in(0,1) for k in range(-9,10)]).intersection(sq)
    sheet(g,way.difference(bands),lambda P:np.full(len(P),TOP),WALK,9.,edge=7.); sheet(g,bands,lambda P:np.full(len(P),TOP),'greypaver',9.,edge=7.)
    for p in tubs: turn(g,p,[(1.45,TOP-.1),(1.45,TOP+.42),(1.55,TOP+.42),(1.55,TOP+.56),(1.15,TOP+.56),(1.15,TOP+.4)],'granite',14 if fine else 8); turn(g,p,[(1.15,TOP+.44),(.0,TOP+.50)],BANK,14 if fine else 8)
    if fine and lamps: from lotteworld import lantern; S.lib['isle_lamp']=('m',lantern()); S.put('isle_lamp',[T((*p,TOP)) for p in lamps])
    """),
 ("import rails,balustermesh,lampmesh,CL","import rails,balustermesh,lampmesh,turn,CL")])
# ------------------------------------------------ colours
p=S+'/lo/mats2.py'; m=open(p).read()
m=m.replace("arenaglass=(24,86,(34,44,50))","arenaglass=(24,86,(34,44,50)),walkglass=(24,86.3,(92,104,102)),walkpaver=(24,80.4,(150,126,104))"); open(p,'w').write(m)
edit('parts.py',[("'netteal','arenaglass']","'netteal','arenaglass','walkglass','walkpaver']"),("dark glass of the barrel roof drawn in panes","dark glass of the barrel roof drawn in panes, clearer glass of the covered bridge, its tan paving")])
edit('pack.py',[("METRIC|={'arenaglass'}","METRIC|={'arenaglass','walkglass'}")])
p=S+'/lo/storybook.glsl'; m=open(p).read()
for a,b in(("vec3(38.,92.,148.)","vec3(50.,92.,142.)"),("vec3(54.,116.,170.)","vec3(70.,113.,160.)"),("vec3(78.,142.,188.)","vec3(94.,138.,178.)"),("vec3(114.,172.,208.)","vec3(130.,168.,198.)"),("c=mix(c,L(vec3(128.,136.,136.)),ln*.80);","bool y=v>86.15; c=mix(c,y?L(vec3(52.,60.,60.)):L(vec3(128.,136.,136.)),ln*.80);")): assert m.count(a)==1,a; m=m.replace(a,b)
open(p,'w').write(m)
p='../../src/pages/place/tour3d/diorama/palette.ts'
edit(p,[("castlelime: [216, 208, 194]","castlelime: [217, 211, 200]"),("fleckshingle: [104, 136, 168], fleckhip: [96, 144, 192], patchshingle: [70, 140, 200]","fleckshingle: [116, 137, 162], fleckhip: [112, 143, 176], patchshingle: [84, 138, 186]")])
# ------------------------------------------------ place: rounded shore, closer wood, tubs and lamps
p=S+'/lo/lw.py'; m=open(p).read()
def r(a,b):
    global m
    assert m.count(a)==1,(m.count(a),a[:90]); m=m.replace(a,b)
r("; quay=(at((182.9,-224.9)),at((140.4,-235.5)))","""
q0,q1=(at((182.9,-224.9)),at((140.4,-235.5))); qs=LineString([OUT[(q0+i)%len(OUT)] for i in range((q1-q0)%len(OUT)+1)]) if (q1-q0)%len(OUT)<(q0-q1)%len(OUT) else LineString([OUT[(q1+i)%len(OUT)] for i in range((q0-q1)%len(OUT)+1)])
P_=Polygon(OUT).buffer(0); near_=qs.buffer(7.); R_=P_.buffer(-4.).buffer(8.).buffer(-4.).intersection(P_.buffer(1.5)); G_=unary_union([R_.difference(near_),P_.intersection(near_)]).buffer(.05).buffer(-.05); G_=max(G_.geoms,key=lambda g:g.area) if hasattr(G_,'geoms') else G_; RG=[tuple(c) for c in np.array(G_.simplify(.35).exterior.coords)[:-1]]
keep=[p for p in qs.coords]; RG=[p for p in RG if min(np.hypot(p[0]-k[0],p[1]-k[1]) for k in keep)>.6 and qs.distance(Point(p))>.3]; i0=int(np.argmin([np.hypot(p[0]-keep[-1][0],p[1]-keep[-1][1]) for p in RG])); cand=[keep+RG[i0:]+RG[:i0],keep+RG[i0::-1]+RG[:i0:-1]]; OUT=max([c for c in cand if Polygon(c).is_valid],key=lambda c:Polygon(c).area); print('island',len(OUT),round(P_.area),round(Polygon(OUT).area)); quay=(0,len(keep)-1) if (q1-q0)%len(P_.exterior.coords)>=0 else None""")
r("difference(LineString([(190,-268),(226,-376)]).buffer(17)),12,8.5,.1,(.6,.9),TOP)","difference(LineString([(190,-268),(226,-376)]).buffer(17)),12,8.5,.1,(.6,.9),TOP+.45); TUBS=[t[:2] for t in TR[-(n3-k3):]]")
r("n3+=grow(","k3=n3; n3+=grow(")
r("for q,k in zip(BEDS,(4,3)))","for q,k in zip(BEDS,(9,6)))"); r(",k,3.,0.,(.42,.62),TOP+.2)",",k,2.2,0.,(.45,.75),TOP+.2)")
r("way['way/72098102']).buffer(13)","way['way/72098102']).buffer(5),LineString([(143.1,-192.2),(132.7,-172.7),(127.2,-158.9),(123.4,-148.2),(110.,-106.)]).buffer(8.5)")
r("LineString([(103,-104),(126,-151)]).buffer(9)","LineString([(109,-104),(123.4,-148.2)]).buffer(8.5)")
r("LAKE.buffer(8),paths,houses,brid])),1250,4.,.16,(.75,1.25))","LAKE.buffer(7.4),paths.buffer(-.9),houses,brid])),1500,3.9,.14,(.95,1.6)); n4+=grow(park.intersection(LAKE.buffer(2.7)).difference(unary_union([LAKE.buffer(.7),brid])),150,4.6,.0,(.6,1.),-5.5)")
r("quay=quay,spans=SPANS,beds=BEDS)","quay=quay,spans=SPANS,beds=BEDS,tubs=TUBS,lamps=LAMPS)")
r("# ---------------------------------------------------------------- models\n","""li=Polygon(ISLET).buffer(-1.5).exterior; sp=unary_union([LineString([a,b]).buffer(w/2+1.) for a,b,w in SPANS]+[Polygon(q).buffer(.6) for q in BEDS]+[LineString([(175.3,-246.2),(178,-250.9)]).buffer(6.)]); LAMPS=[p for p in(li.interpolate(u) for u in np.arange(4,li.length,11.)) if not sp.contains(p)]; sq=unary_union([Polygon(q).buffer(0) for k,w,q in WALKS if k=='area']).buffer(-1.6); LAMPS+=[p for g in(sq.geoms if hasattr(sq,'geoms') else [sq]) for p in(g.exterior.interpolate(u) for u in np.arange(6,g.exterior.length,17.))]; LAMPS=r1([(p.x,p.y) for p in LAMPS])
# ---------------------------------------------------------------- models
""")
open(p,'w').write(m)
