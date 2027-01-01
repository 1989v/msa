p='lotteworld.py'; t=open(p).read()
def r(a,b,n=1):
    global t
    assert t.count(a)>=1,a[:90]; t=t.replace(a,b) if n==0 else t.replace(a,b,n)
# ---- theatre: north block in three bays, great front, upper hall, rear blocks
r("    W,l=face((149.,-97.5),(165.,-93.3))\n    for z,h in((33.3,3.)","""    W,l=face((149.,-97.5),(165.,-93.3))
    for x in(.9,4.9,9.3,13.1,15.4): bump(g,W,x-.42,x+.42,33.,38.3,.26,STONE); bump(g,W,x-.55,x+.55,37.9,38.5,.38,STONE)
    for x in(2.9,7.1): arch(W,x,33.4,2.5,37.3,1.25,blind=True); [bump(g,W,x-1.5,x+1.5,a,b,.10,STONE) for a,b in((25.2,31.6),(13.2,23.6))]
    for x in np.arange(.8,l-.4,1.5) if not lite else (): bump(g,W,x-.28,x+.28,39.3,39.9,.07,STONE)
    for z,h in((33.3,3.)""")
r("    for x in(1.2,4.4,7.6,13.6): [bump(g,W,x-.3,x+.3,a,b,.16,STONE) for a,b in((33.,38.5),(25.,32.5),(12.5,24.5))]\n","""    for x in(4.9,9.3,13.1): [bump(g,W,x-.3,x+.3,a,b,.16,STONE) for a,b in((25.,32.5),(12.5,24.5))]
""")
r("for x in(2.,4.7,14.4,17.1): bump(g,W,x-.75,x+.75,-.6,33.2,.42,STONE); bump(g,W,x-.95,x+.95,33.2,34.1,.62,STONE)","for x in(2.2,3.8,15.3,16.9): bump(g,W,x-.6,x+.6,-.6,33.2,.46,STONE); bump(g,W,x-.72,x+.72,32.6,33.6,.62,STONE)")
r("for a,b in((.7,6.),(13.1,18.4)): bump(g,W,a,b,34.1,35.1,.85,STONE)","for a,b in((.9,5.1),(14.,18.2)): bump(g,W,a+.3,b-.3,33.6,34.5,.72,STONE); bump(g,W,a,b,34.5,35.1,1.05,STONE)")
r("ring(g,W,9.55,35.1+rise-r,r,r+1.1,-an,an,10 if lite else 18,[STONE],.55)","ring(g,W,9.55,35.1+rise-r,r,r+.95,-an,an,10 if lite else 18,[STONE],.55); ring(g,W,9.55,35.1+rise-r,r-.55,r,-an,an,10 if lite else 18,[STONE],.28); bump(g,W,8.95,10.15,39.4,43.9,.9,STONE); box(g,(9.55,-.55,48.6),(.42,.42,9.8),0,I['bronze'],.5,T=W); box(g,(9.55,-.72,41.8),(.5,.5,4.6),0,I['bronze'],.5,T=W)")
r("bump(g,W,5.9,13.2,16.,33.6,.18,STONE); quad(g,W,(6.5,-.24,16.6),(12.6,-.24,16.6),(12.6,-.24,33.),(6.5,-.24,33.),'panelivory')","bump(g,W,5.3,13.8,16.,33.6,.24,'goldpaint'); quad(g,W,(5.6,-.3,16.3),(13.5,-.3,16.3),(13.5,-.3,33.3),(5.6,-.3,33.3),'panelivory')")
r("    for x in np.arange(3.,l-2,4.6):\n        for z,h in((34.,2.8),(28.,2.8),(20.,2.6),(15.,2.6)):","    for x in np.arange(1.,l,4.6): [bump(g,W,x-.4,x+.4,a,b,.22,STONE) for a,b in((33.,38.3),(25.,32.4),(12.5,24.4))]\n    for x in np.arange(2.6,l-2,4.6):\n        for z,h in((33.8,3.2),(27.,3.6),(19.,3.4),(13.6,3.2)):")
a=t.index("    for i in range(6 if not lite else 3): p=np.array((150.5,-91.))"); b=t.index("\n",a)
t=t[:a]+"""    M_=T((149.5,-79.,39.9),rz=np.arctan2(TN[1],TN[0])); box(g,(0,0,1.7),(19.,5.2,2.6),0,I['slatepanel'],.5,T=M_)       # cooling plant in a steel cage
    for i in range(3 if lite else 8): x=-9.5+19.*(i+.5)/(3 if lite else 8); [turn(g,(M_@np.array([x,y,0,1]))[:2],[(.95,42.9),(1.,43.3)],'cleanwhite',8) for y in(-1.25,1.25)]; [disc(g,(M_@np.array([x,y,0,1]))[:2],.95,43.2,'inkmetal',8) for y in(-1.25,1.25)]
    for x in np.linspace(-9.9,9.9,4 if lite else 9): [tube(g,np.array([(x,y,0),(x,y,4.)])@M_[:3,:3].T+M_[:3,3],.11,'alupanel',4,cap=False) for y in(-3.,3.)]; tube(g,np.array([(x,-3.,4.),(x,3.,4.)])@M_[:3,:3].T+M_[:3,3],.09,'alupanel',4,cap=False)
    for y in(-3.,0,3.): [tube(g,np.array([(-9.9,y,z),(9.9,y,z)])@M_[:3,:3].T+M_[:3,3],.10,'alupanel',4,cap=False) for z in((4.,) if y==0 else (2.6,4.))]"""+t[b:]
r("mass(up,35.6,cor=((34.3,.6,.5),(28.2,.4,.3)))","mass(up,35.6,cor=((34.9,.35,.6),(34.3,.6,.42),(28.2,.4,.3)))\n    for a,b,z0,z1,w_ in((29.5,35.5,-.6,38.2,7.),(26.5,29.5,-.6,31.,5.)): c=np.array((172.5,-50.))+TE*(a+b)/2-TE*3.; M_=T((*c,0),rz=.3245); box(g,(0,w_/2,(z0+z1)/2),(b-a,w_,z1-z0),0,I[STONE],.5,T=M_); box(g,(0,w_/2,z1+.1),(b-a+.6,w_+.6,.3),0,I[STONE],.5,T=M_)")
a=t.index("        x=l*.42 if nb==5 else l*.5; h=head("); b=t.index("    if not lite:\n        S.BL=[]; P=np.array([(184.6",a)
t=t[:a]+"""        x=l*.42 if nb==5 else l*.5; back=W@frame((0,1.5,0),(-1,0,0),(0,-1,0),(0,0,1))       # gable in the middle: scrolls, a cornice and a round head over it
        side=[(4.1,35.6),(6.6,35.6),(6.5,36.4),(5.6,36.7),(5.1,37.4),(4.9,38.5),(4.1,39.)]; q=np.array([(-u,z) for u,z in side[1:]]+[(-4.1,39.2),(4.1,39.2)]+side[1:][::-1]); poly(g,W,q+[x,0],-.35,STONE); poly(g,back,np.c_[-q[:,0]-x,q[:,1]],0.,STONE)
        for u,v in zip(q[:-1],q[1:]): g.add(np.array([(x+u[0],-.35,u[1]),(x+v[0],-.35,v[1]),(x+v[0],1.5,v[1]),(x+u[0],1.5,u[1])])@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,1,0]],None,I[STONE],.5)
        bump(g,W,x-4.9,x+4.9,39.1,39.7,.75,STONE); h=head(8.4,39.7,1.75,8)+[x,0]; poly(g,W,np.r_[[(x-4.2,39.7),(x+4.2,39.7)],h[1:-1]],-.3,STONE); poly(g,back,np.c_[-h[:,0],h[:,1]],0.,STONE)
        for u,v in zip(h[:-1],h[1:]): g.add(np.array([(u[0],-.6,u[1]+.35),(v[0],-.6,v[1]+.35),(v[0],1.6,v[1]+.35),(u[0],1.6,u[1]+.35)])@W[:3,:3].T+W[:3,3],[[3,2,1,0],[0,1,2,3]],None,I[STONE],.5); g.add(np.array([(u[0],-.6,u[1]-.05),(v[0],-.6,v[1]-.05),(v[0],-.6,v[1]+.35),(u[0],-.6,u[1]+.35)])@W[:3,:3].T+W[:3,3],[[1,0,3,2]],None,I[STONE],.5)
        if not lite: f=np.linspace(0,2*np.pi,13); tube(g,np.c_[x+np.cos(f)*.62,np.full(13,-.38),37.3+np.sin(f)*.85]@W[:3,:3].T+W[:3,3],.11,STONE,5,cap=False); [bump(g,W,x+e*3.3-.35,x+e*3.3+.35,35.7,39.1,.5,STONE) for e in(-1,1)]
"""+t[b:]
r("            for e in(-1,1) if not lite else (): bump(g,W,x+e*st*.5-.45,x+e*st*.5+.45,12.7,25.8,.24,STONE)","            for e in(-1,1) if not lite else (): bump(g,W,x+e*st*.5-.45,x+e*st*.5+.45,12.7,25.,.24,STONE); bump(g,W,x+e*st*.5-.6,x+e*st*.5+.6,24.5,25.1,.36,STONE)\n            if not lite: bump(g,W,x-.3,x+.3,23.6,24.4,.34,STONE); [bump(g,W,x+u-.3,x+u+.3,26.55,27.05,.64,STONE) for u in(-2.1,0,2.1)]")
r("bump(g,W,l-4.7,l-1.5,17.6,23.2,.06,D)","bump(g,W,l-4.9,l-1.3,17.3,23.5,.16,STONE); quad(g,W,(l-4.6,-.2,17.6),(l-1.6,-.2,17.6),(l-1.6,-.2,23.2),(l-4.6,-.2,23.2),D)")
# ---- bridge: wider balcony with a gatehouse, skylight, string courses
r("D=np.array([(117.,-154.5),(122.,-162.),(128.5,-172.),(135.2,-182.5),(141.5,-191.5)]); zu=np.array([9.6,9.,8.1,7.1,6.5]); band(D,8.6,zu,zu-1.5,ST,'sandpaver')","D=np.array([(117.,-154.5),(122.5,-160.5),(129.1,-168.7),(136.3,-180.2),(142.4,-190.4)]); zu=np.array([9.6,9.2,8.3,7.2,6.5]); band(D,9.4,zu,zu-1.4,CL,'pavesand')")
r("[(4.6,4.9),(5.5,4.9),(5.5,7.55),(5.15,7.55),(5.15,6.5)],CL,12 if lite else 24,th-1.5,th+1.5); t=np.linspace(th-1.5,th+1.5,15)","[(5.,4.7),(5.7,5.),(6.4,5.3),(6.6,5.4),(6.6,5.9),(6.35,6.),(6.35,7.3),(6.65,7.3),(6.65,7.6),(6.0,7.6),(6.0,6.5)],CL,14 if lite else 30,th-1.62,th+1.62); t=np.linspace(th-1.62,th+1.62,19)")
r("np.c_[mid[0]+np.cos(t)*5.4,mid[1]+np.sin(t)*5.4]","np.c_[mid[0]+np.cos(t)*6.2,mid[1]+np.sin(t)*6.2]",0); r("6.5,'sandpaver'); flat(","6.5,'pavesand'); flat(")
r("for q in np.radians([-50,0,50]): p=mid+np.array([np.cos(th+q),np.sin(th+q)])*4.7; turn(g,p,[(.34,.3),(.28,.7),(.25,4.3),(.42,4.9)],CL,8)","""for q in np.radians([-34,34]): p=mid+np.array([np.cos(th+q),np.sin(th+q)])*4.9; turn(g,p,[(.55,.1),(.42,.5),(.38,4.2),(.6,4.8)],CL,8 if lite else 14)
    if fine:       # raised triangles along the parapets of the balcony and of the two bastions
        for c_,rr,z_,a0,a1,n_ in((mid,6.37,6.65,th-1.5,th+1.5,26),(c(IN2[0]),3.27,.75,0,2*np.pi,24),(c(IN2[1]),3.27,.75,0,2*np.pi,24)):
            for i in range(n_): an=a0+(a1-a0)*(i+.5)/n_; W=on(c_,rr,an); w_=(a1-a0)*rr/n_*.42; e=1 if i%2 else -1; poly(g,W,[(-w_,z_-e*.26),(w_,z_-e*.26),(0,z_+e*.26)],-.03,ST)
    gd=np.arctan2(*(c(OUT2[1])-c(OUT2[0]))[::-1]); W=frame((143.2,-189.9,6.5),(np.cos(gd),np.sin(gd),0),(-np.sin(gd),np.cos(gd),0),(0,0,1)); gw,gdp,gh=2.,1.4,4.2       # small gatehouse behind the balcony
    for M_,hw_,y0 in((W,gw,-gdp),(W@frame((0,0,0),(-1,0,0),(0,-1,0),(0,0,1)),gw,-gdp),(W@frame((0,0,0),(0,1,0),(-1,0,0),(0,0,1)),gdp,-gw),(W@frame((0,0,0),(0,-1,0),(1,0,0),(0,0,1)),gdp,-gw)):
        quad(g,M_,(-hw_,y0,0),(hw_,y0,0),(hw_,y0,gh),(-hw_,y0,gh),CL); bump(g,M_,-hw_-.15,hw_+.15,gh-.5,gh,.22,CL,y0); n_=5 if hw_==gw else 4; [bump(g,M_,-hw_-.1+(2*hw_+.2)*(i+.2)/n_,-hw_-.1+(2*hw_+.2)*(i+.8)/n_,gh,gh+.55,.2,CL,y0) for i in range(n_)]
        if hw_==gw: [quad(g,M_,(x-.14,y0-.03,2.45),(x+.14,y0-.03,2.45),(x+.14,y0-.03,3.35),(x-.14,y0-.03,3.35),'dark') for x in(-1.1,0,1.1)]; q=np.r_[[(-.55,.0),(.55,.0)],head(1.1,1.35,.55,8)]; poly(g,M_,q,y0-.03,'bronze'); ring(g,M_,0,1.35,.55,.75,-90,90,7,[ST],.08,y0)
    flat(g,[(W@np.array([x,y,0,1]))[:2] for x,y in((-gw,-gdp),(gw,-gdp),(gw,gdp),(-gw,gdp))],6.5+gh-.3,'sandpaver')
    a_,b_=c((138.,-189.9)),c((141.7,-188.4)); y=np.linspace(-1,1,7 if lite else 13); q0=c((142.,-193.8)); q1=c((136.9,-186.)); dd=(q1-q0)/np.hypot(*(q1-q0)); nn=np.array([-dd[1],dd[0]])
    X=np.array([[(*(q0+dd*(2.6+x)+nn*(-.2+2.4*v)),7.0+.5*x/7.+1.3*(1-v*v)) for v in y] for x in(0,7.)]); grid(g,X,I[PANE],uv=np.array([[(x/1.1,v*2.7) for v in y] for x in(0,7.)]),smooth=True,rnd=.5); [tube(g,X[i],.09,'cleanwhite',4,cap=False) for i in(0,1)]""")
r("turn(g,p,[(2.05,.3),(2.05,4.9)],ST,12 if lite else 20); cone(g,p,2.65,5.2,10.8,RT,14 if lite else 26,bell=.52)","turn(g,p,[(1.9,.3),(1.9,1.9),(2.02,1.95),(2.02,2.15),(1.9,2.2),(1.9,4.3)],ST,12 if lite else 22); turn(g,p,[(1.9,4.3),(2.1,4.5),(2.1,5.)],CL,12 if lite else 22); cone(g,p,2.45,5.25,10.8,RT,14 if lite else 26,bell=.55)")
r("(3.2,1.3),(3.35,1.3),(3.35,1.75),(2.8,1.75),(2.8,.5)],ST","(3.25,1.3),(3.45,1.3),(3.45,1.6),(2.9,1.6),(2.9,.5)],ST")
r("[(2.45,-.6),(2.45,.3),(2.1,.5),(2.1,11.6)],ST,12 if lite else 20); cone(g,p,2.6,11.9,17.3,RT,14 if lite else 26,bell=.52)","[(2.1,-.6),(2.1,.5),(1.95,.6),(1.95,6.3),(2.12,6.4),(2.12,6.9),(1.95,7.),(1.95,9.2),(2.06,9.25),(2.06,9.45),(1.95,9.5),(1.95,11.)],ST,12 if lite else 22); turn(g,p,[(1.95,11.),(2.15,11.2),(2.15,11.7)],CL,12 if lite else 22); cone(g,p,2.45,11.95,17.3,RT,14 if lite else 26,bell=.55); [bump(g,on(p,1.95,t),-.22,.22,9.7,11.3,.42,CL) for t in np.radians([45,135,225,315])+.3] if fine else None")
r("grid(g,G,I['vaultglass'],uv=np.array([[(x/2.1,a*r/1.5) for a in f] for x in X])","grid(g,G,I[PANE],uv=np.array([[(x/2.1,a*r/1.4) for a in f] for x in X])")
r("CL,'pavesand',cap=.95)","CL,'pavesand',cap=.8); dd=(b-a)/np.hypot(*(b-a)); nn=np.array([-dd[1],dd[0]]); k=5 if lite else 11; [box(g,(0,0,.5),(.34,.46,1.05),0,I[ST],.5,T=T((*(a+(b-a)*v+nn*e*(w/2-.1)),-1.9+1.5*(1-(2*v-1)**2)),rz=np.arctan2(dd[1],dd[0]))) for v in np.linspace(.01,.99,k) for e in(-1,1)]")
# ---- tented open-air theatre
r("def _far_(lite):","""TENT=[(9.2,-178.5),(21.2,-192.3),(28.3,-186.1),(41.,-190.2),(49.2,-197.2),(53.,-204.5),(54.5,-210.6),(54.5,-219.),(53.2,-223.3),(49.4,-229.9),(42.2,-235.6),(33.6,-238.5),(23.,-239.1),(11.3,-236.3),(2.2,-226.2),(-1.8,-214.2),(2.9,-206.4),(21.2,-192.3)]
def _tent(lite):
    S=H.Scene(); g=S.g('tent'); O_=Polygon(TENT[1:-1]).buffer(0); ax=np.array((.63,-.777)); nx=np.array((-ax[1],ax[0])); c=np.array((26.,-212.)); A=np.array(O_.exterior.coords)[:-1]-c; s0,s1=(A@ax).min()+1.2,(A@ax).max()-.4; n=17 if lite else 33; m=9 if lite else 17; G=[]; R=[]
    for s in np.linspace(s0,s1,n):
        q=LineString([c+ax*s-nx*60,c+ax*s+nx*60]).intersection(O_); e=np.array(q.coords if q.geom_type=='LineString' else max(q.geoms,key=lambda a:a.length).coords); v=(e-c)@nx; v=np.sort(v); u=(s-s0)/(s1-s0); ph=(u*4.6+.25)%1.; fold=abs(2*ph-1)*1.5-.75; w=np.linspace(0,1,m); hgt=7.8*np.sqrt(max(.10,1-(2*u-1)**2*.80)); R.append(ph); G.append([(*(c+ax*s+nx*(v[0]+(v[1]-v[0])*k)),9.2+hgt*(1-(2*k-1)**2)+fold*(.25+.75*(1-(2*k-1)**2))) for k in w])
    G=np.array(G); grid(g,G,I['cleanwhite'],smooth=False,rnd=.5,flip=True); grid(g,G-[0,0,.12],I['panelivory'],smooth=False,rnd=.5)
    K=[i for i in range(1,n-1) if min(R[i],1-R[i])<=min(min(R[i-1],1-R[i-1]),min(R[i+1],1-R[i+1]))]
    for i in K: tube(g,G[i]+[0,0,.12],.20,'silverpanel',4,cap=False); [tube(g,np.array([(*G[i][j][:2],0),G[i][j]+[0,0,5.5]]),.24,'cleanwhite',5,cap=False) for j in(0,-1)]
    tube(g,np.r_[G[:,0],G[-1],G[::-1,-1],G[0][::-1]],.14,'silverpanel',4,cap=False)
    k_=3 if lite else 7; d_=9.2/k_       # stepped seats under the tent
    for k in range(k_): q=O_.buffer(-1.-k*d_); z=3.9-k*3.8/k_; a=ccw(np.array(q.exterior.coords)[:-1]); l_=len(a); ringtop(g,q,q.buffer(-d_-.05),z,'granite'); g.add(np.r_[np.c_[a,np.full(l_,z-.01 if k else -1.)],np.c_[a,np.full(l_,z+(3.8/k_ if k else 0.))]],[[i,(i+1)%l_,(i+1)%l_+l_,i+l_][::-1 if k else 1] for i in range(l_)],None,I['granite'],.5)
    flat(g,np.array(O_.buffer(-10.).exterior.coords)[:-1],.15,'sandpaver'); return S
def _far_(lite):""")
r("lwtwins=made(","lwtent=made((26.,-212.),_tent,[]),lwtwins=made(")
open(p,'w').write(t)
