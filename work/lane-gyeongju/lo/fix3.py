p='lotteworld.py'; t=open(p).read()
def r(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:90]; t=t.replace(a,b) if n==0 else t.replace(a,b,n)
r("WHITE,RED,CORAL,PANE,JOINT,STONE='panelwhite','leafred','rosecloth','coatedglass','alupanel','precast'","WHITE,RED,CORAL,PANE,JOINT,STONE,GREEN='panelwhite','arenared','arenacoral','arenaglass','alupanel','theatrestone','arenagreen'")
r("from magicisland import turn,cone,disc,finialmesh,rails,balustermesh,rect,CL,ST,on","from magicisland import turn,cone,disc,finialmesh,rails,balustermesh,battle,rect,CL,ST,on,Fr")
r("the theatre, and the bridge to the island with its cone towers.","the theatre, the bridge to the island with its cone towers, and the tented open-air theatre in the park.")
r("'greenroof'","GREEN",0)
# hall: splayed feet of the folds, lower rim
r("    L=LineString(ARC); s=np.r_[0","""    for i in range(0,len(south)-2,2):       # the recess beside a fold closes towards its foot with a slanting face
        a,b,c=[np.array(q,float) for q in(south[i],south[i+1],south[i+2])]; m=b+(a-b)/np.hypot(*(a-b))*3.6; zt,zm=23.4,19.6
        g.add(np.array([(*b,zt),(*m,zm),(*c,zm)]),[[0,1,2]],None,I[WHITE],.5); W,l=face(m,c); quad(g,W,(0,0,12.9),(l,0,12.9),(l,0,zm),(0,0,zm),WHITE)
    L=LineString(ARC); s=np.r_[0""")
r("HW,Z0,RISE=31.2,44.,13.8","HW,Z0,RISE=31.2,43.1,14.7")
r("uv=np.array([[(x/1.65,a/1.5) for a in av] for x in X])","uv=np.array([[(x/1.083,a/1.3) for a in av] for x in X])")
r("U=np.array([[((a-a0)*HW/1.65,s_/1.5) for s_ in arcs] for a in A])","U=np.array([[((a-a0)/np.pi*q*3,s_/1.3) for s_ in arcs] for a in A])")
r(".15,'slatealu',3 if lite else 4,cap=False)",".09 if not lite else .13,'slatealu',3 if lite else 4,cap=False)")
r(".17 if not lite else .22,'slatealu',3 if lite else 4","(.11 if not lite else .16),'slatealu',3 if lite else 4")
r("    for j in range(2,len(y)-2,3 if lite else 2): tube(g,np.array([(*at(x,y[j]),z[j]+.10) for x in(0,LEN)]),.09 if not lite else .14,'slatealu',4,cap=False)\n","    for j in(len(y)//4,len(y)-1-len(y)//4): tube(g,np.array([(*at(x,y[j]),z[j]+.06) for x in(0,LEN)]),.10,'inkmetal',4,cap=False)\n")
r("None,I['cleanwhite'],.5); F=ccw(","None,I[GREEN],.5); F=ccw(")
r("for x,y in((-21.,-110.),(20.,-107.),(-52.4,29.),(48.3,60.)): box(g,(x,y,ROOF+.9),(4.6,7.4,1.8),.0 if lite else .1,I['paleaqua'],.5,T=T((0,0,0)) if lite else None)","for x,y,a in((-21.,-109.,.05),(20.,-106.,.05),(-52.4,29.,.3),(48.3,60.,.3)): box(g,(0,0,ROOF+.9),(6.4,3.6,1.),0,I['paleaqua'],.5,T=T((x,y,0),rz=a)); [box(g,(e*2.6,0,ROOF+.2),(.25,3.2,.6),0,I['alupanel'],.5,T=T((x,y,0),rz=a)) for e in(-1,1)]")
# hotel
r("if not lite: quad(g,W,(x-1.15,-.05,z-.85),(x+1.15,-.05,z-.85),(x+1.15,-.05,z+.95),(x-1.15,-.05,z+.95),'leafred')\n                quad(g,W,(x-.95,-.09,z-.65),(x+.95,-.09,z-.65),(x+.95,-.09,z+.75),(x-.95,-.09,z+.75),'parkdark')","if not lite: quad(g,W,(x-1.16,-.04,z-1.),(x+1.16,-.04,z-1.),(x+1.16,-.04,z+1.),(x-1.16,-.04,z+1.),'pinkashlar')\n                quad(g,W,(x-1.05,-.07,z-.89),(x+1.05,-.07,z-.89),(x+1.05,-.07,z+.89),(x-1.05,-.07,z+.89),'parkdark')")
r("(c-3.35,-.06,124.4),'slatepanel')","(c-3.35,-.06,124.4),'inkmetal')")
a=t.index("    K=stadium(HS-2.,HR-1.5,n); parapet("); b=t.index("    return S\n",a)
t=t[:a]+"""    zt=137.; P=lambda u,v,z:np.array([*(HC+HU*u+HV*v),z]); flat(g,stadium(HS-.5,HR-1.6,n),HT+.6,GREEN)
    def wall_(a,b,z0,z1,mat='cleanwhite'): g.add(np.array([P(*a,z0),P(*b,z0),P(*b,z1),P(*a,z1)]),[[0,1,2,3],[3,2,1,0]],None,I[mat],.5)
    wall_((-24.,-5.9),(23.,-5.9),HT+.4,zt,'cornicewhite'); [wall_((e*24.,v),(e*31.8,v*.76),HT+.4,zt-.3) for e in(-1,1) for v in(-5.9,5.9)]; wall_((-31.8,-4.5),(-31.8,4.5),HT+.4,zt-.3); wall_((31.8,-4.5),(31.8,4.5),HT+.4,zt-.3)
    if not lite: [tube(g,np.array([P(-24.,-6.,z),P(23.,-6.,z)]),.05,JOINT,4,cap=False) for z in np.arange(HT+1.2,zt,.8)]
    for e in(-1,1):       # three rounded shells side by side at each end
        for k in(-1,0,1): o=HU*e; an=np.arctan2(o[1],o[0]); turn(g,HC+HU*e*31.9+HV*k*3.1,[(1.5,HT+.4),(1.75,HT+2.5),(1.8,HT+5.2),(1.45,HT+7.),(.8,HT+7.8),(.0,HT+8.)],'cleanwhite',6 if lite else 12,an-1.75,an+1.75,soft=True)
    q=[HC+HU*u+HV*v for u,v in((-16.7,-5.2),(16.4,-5.2),(16.4,6.2),(-16.7,6.2))]; flat(g,q,zt-.3,GREEN); E=ccw(np.array(q)); g.add(np.r_[np.c_[E,np.full(4,zt-1.1)],np.c_[E,np.full(4,zt-.3)]],[[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)],None,I['cleanwhite'],.5); flat(g,q,zt-1.1,'slatepanel',False)
    fr=frame((*(HC+HU*-8.+HV*.6),zt-.22),(*HU,0),(*HV,0),(0,0,1)); at=np.linspace(0,2*np.pi,15 if lite else 33)
    for i in range(len(at)-1): x0,x1=at[i],at[i+1]; V=np.array([(np.cos(x)*r_,np.sin(x)*r_,0) for x,r_ in((x0,4.35),(x0,4.85),(x1,4.85),(x1,4.35))]); g.add(V@fr[:3,:3].T+fr[:3,3],[[0,1,2,3]],None,I['cleanwhite'],.5)
    for x,y,w,d in((-.95,0,.55,3.6),(.95,0,.55,3.6),(0,0,1.5,.55)): box(g,(x,y,-.02),(d if w!=1.5 else .55,w if w!=1.5 else 1.5,.06),0,I['cleanwhite'],.5,T=fr@frame((0,0,0),(1,0,0),(0,1,0),(0,0,1)))
    for u,v,a_,b_ in((8.,3.9,11.,1.),(13.2,.6,1.,7.5),(7.6,-2.9,10.,1.)): box(g,(u+8.,v-.6,.25),(a_,b_,.5),0,I[GREEN],.5,T=fr)
    for u in(-23.8,-20.3,20.,23.): [tube(g,np.array([P(u,-5.8,z),P(u,5.8,z)]),.16,'alupanel',4,cap=False) for z in(zt-.4,zt-2.4)]; [tube(g,np.array([P(u,v,HT+.6),P(u,v,zt-.4)]),.16,'alupanel',4,cap=False) for v in(-5.8,0,5.8)]
    for u,w in((-23.8,-16.7),(23.,16.4)) if not lite else (): [tube(g,np.array([P(u,v,zt-.4),P(w,v,zt-.4)]),.14,'alupanel',4,cap=False) for v in(-5.8,-2,2,5.8)]; tube(g,np.array([P(u,-5.8,zt-.4),P(w,5.8,zt-.4)]),.10,'alupanel',4,cap=False); tube(g,np.array([P(u,5.8,zt-.4),P(w,-5.8,zt-.4)]),.10,'alupanel',4,cap=False)
    tube(g,np.array([P(-16.7,6.3,zt+.5),P(23.,6.3,zt+.5)]),.10,'cleanwhite',4,cap=False); tube(g,np.array([P(-16.7,-5.3,zt+.5),P(16.4,-5.3,zt+.5)]),.08,'alupanel',4,cap=False)
    E=np.r_[O_,O_[:1]]; tube(g,np.c_[E,np.full(len(E),HT+1.35)],.07,'cleanwhite',4,cap=False)
"""+t[b:]
open(p,'w').write(t)
