import os
f=os.environ['S']+'/chung.py'; t=open(f).read()
i=t.index("    ax=np.arange(-450,451,12.); pins=[]; N={}\n    for i,x in enumerate(ax):", t.index('def muryeong():')); j=t.index('def indep():')
new='''    # 등고선에서 읽은 점만 지나게 하면 잔주름이 생긴다: 봉분과 전시관 언덕의 점까지 넣고 5 m 폭으로 고르게 한 면을 쓴다
    H_=lambda *q:[[x,y,round(h-C0,2)] for x,y,h in q]
    top=H_((71,131,102.6),(67,116,100.2),(79,114,99.4),(72,146,103.9),(71,158,104.8),(70,172,106.2),(70,184,107.2),(62,140,101.8),(60,126,99.8),(59,114,98.3),(58,106,96.8),(74,105,98.4),(70,99,96.4),(78,98,96.2),(84,104,96.9),(84,120,98.4),(84,134,100),(85,150,102),(86,164,103.6),(88,178,105.4),(90,190,107.4),(56,160,103),(60,174,105.6),
      (104,176,105.6),(115.6,176,106),(125,177,106),(134,177.4,106),(148,175,105.6),(110,171.4,105),(120,171.4,105.3),(130,171.2,105.3),(142,172,105.2),(118,185,106.6),(132,186,106.8),(146,186,106.8),(126,192,108),(140,192,108.2),(139,206,108.9),(126,206,109.2),(112,196,107.6),(100,190,107))
    hall=H_((3,-12.6,90),(-1,-8,89.7),(8,-17.4,89.3),(14,-4,91),(24,4,91.7),(34,12,91.6),(44,19.6,91.2),(48,16,90.6),(40,26,91.4),(20,14,91.6),(4,4,90.4),(30,34,91.8),(20,-14,87.6),(34,-8,87),(48,4,87.4),(-10,-4,88.4),(-18,-10,87),(-24,-20,85.8),(-10,10,89),(44,44,91.2))
    Q=np.r_[np.c_[G[:,:2],G[:,2]-C0],np.array(top),np.array(hall)]; f=RBFInterpolator(Q[:,:2],Q[:,2],kernel='thin_plate_spline',smoothing=40.)
    from scipy.ndimage import gaussian_filter,map_coordinates
    from shapely import distance,contains_xy,points
    ex=np.arange(-240,261,2.); X,Y=np.meshgrid(ex,ex,indexing='ij'); q=np.c_[X.ravel(),Y.ravel()]; d=distance(hull.exterior,points(q))*np.where(contains_xy(hull,q[:,0],q[:,1]),-1,1); w=np.clip(1-d/38,0,1); w=w*w*(3-2*w); m=w>0; zz=dem.at(q[:,0],q[:,1]).astype(float); zz[m]=zz[m]*(1-w[m])+f(q[m])*w[m]; ZZ=gaussian_filter(zz.reshape(X.shape),2.5)
    def nat(q): q=np.atleast_2d(np.array(q,float))[:,:2]; return map_coordinates(ZZ,[(q[:,0]+240)/2,(q[:,1]+240)/2],order=1,mode='nearest')
    ax=np.arange(-450,451,12.); pins=[]; N={}
    for i,x in enumerate(ax):
        for j,y in enumerate(ax):
            p=Point(x,y); d=0 if hull.contains(p) else hull.exterior.distance(p); z=float(nat([[x,y]])[0]) if d<38 else float(dem.at(x,y)); N[i,j]=z
            if d<38: pins.append([float(x),float(y),round(z,2)])
    # 웅진백제역사관: 앞 광장은 낮고, 옥상 마당은 뒤쪽 땅과 이어진다
    bow=[(-103,-150.5),(-102.8,-162),(-101.3,-174),(-98.2,-181.5),(-92.4,-188),(-82.6,-194.6),(-75.7,-198),(-68.7,-199.8),(-62.8,-199),(-54.8,-195),(-46.4,-189.4)]; bk=[(-46,-181),(-56,-172),(-64,-158),(-78,-150),(-96,-147)]; hb=Polygon(bow+bk); up_=Polygon([(-101,-148),(-78,-150),(-64,-158),(-56,-172),(-45,-182),(-22,-176),(-20,-146),(-40,-126),(-98,-130)]); lo_=Polygon([(-124,-146),(-104,-146),(-103,-176),(-92,-189),(-68,-201),(-45,-191),(-34,-198),(-40,-222),(-90,-222),(-124,-196)])
    PN={(p[0],p[1]):p for p in pins}
    def pin(x,y,v): N[int((x+450)//12),int((y+450)//12)]=v; PN[float(x),float(y)]=[float(x),float(y),v]
    for x in ax:
        for y in ax:
            p=Point(x,y); v=-10. if hb.buffer(-.5).contains(p) else -5.75 if up_.buffer(3).contains(p) else -10. if lo_.buffer(3).contains(p) else None
            if v is not None: pin(x,y,v)
    for (x,y),v in {(-102,-150):-10.,(-114,-150):-10.,(-114,-138):-5.75,(-126,-138):-6.6}.items(): pin(x,y,v)
    pins=list(PN.values())
    def drawn(x,y): i,j=int((x+450)//12),int((y+450)//12); u,v=(x-ax[i])/12,(y-ax[j])/12; return N[i,j]*(1-u)*(1-v)+N[i+1,j]*u*(1-v)+N[i,j+1]*(1-u)*v+N[i+1,j+1]*u*v
    z=lambda x,y:round(float(drawn(x,y)),2); from mounds import Way,grounds
    O=np.array([60.,90.]); rel=lambda q:[[round(float(p[0]-O[0]),2),round(float(p[1]-O[1]),2),*[round(float(v),2) for v in p[2:]]] for p in q]
    court=[5.25,-.009,.02]; cz=lambda x,y:court[0]+court[1]*(x-60)+court[2]*(y-90)   # 앞마당: 완만한 한 면
    def road(p,ends=(None,None),k=5):   # 길의 높이: 중심선을 따라 땅 높이를 읽어 고른다
        w=Way([[*a,0.] for a in p],1.); h=gaussian_filter(nat(w.p),14,mode='nearest'); s=[w.foot(np.array([a],float))[1][0] for a in p]; v=np.interp(s,w.s,h)
        for e,i,sg_ in((ends[0],0,1),(ends[1],-1,-1)):
            if e is not None: c=np.clip(1-np.abs(np.array(s)-s[i])/22,0,1); v=v+(e-v[i])*c*c*(3-2*c)
        return [[*a,round(float(b),2)] for a,b in zip(p,v)]
    d6=(58.6,100.4,-110.); d5=(82.6,95.,-81.); e1,e2=(-3.2,-17.4,-141.4),(51.5,25.6,38.6); fr=lambda d,r:(d[0]+np.cos(np.radians(d[2]))*r,d[1]+np.sin(np.radians(d[2]))*r); z1,z2=[round(float(nat([fr(e,9.4)])[0]),2) for e in(e1,e2)]
    P0=[(-44,7.4),(-36,9.2),(-28,11.8),(-20,17),(-13,24.6),(-4,35.6),(6,47.6),(16,59.2),(24,67.6),(31,73.8),(38,78.8),(46,83.4)]
    P1=[(91.2,92),(91.1,99),(91.3,108),(91.8,116),(93.4,131),(94.1,146),(94.5,157),(97.2,163.6),(104,166.2),(114,166.3),(124,164.7),(136,165.1),(147,166.6),(154.6,173.6),(158.4,183),(156.8,200),(149.6,219),(141,234)]
    P2=[(-43.4,9.4),(-41.6,-4),(-37.4,-20),(-31,-37),(-29,-48),(-24,-73),(-20,-95),(-18,-112),(-17,-128)]; P3=[(-32,-36.4),(-22,-33.6),(-14,-31.6),(-6,-31),(4,-33),(8,-33.4),(21,-30),(32,-26.4),(43,-18),(55,-7.6),(59.4,8),(61.2,20),(62.4,31),(61.4,40),(56.6,47.6),(54,56),(54,68),(55.4,81.6)]
    ways=[dict(line=road(P0,(None,cz(46,83.4))),w=4.6,soft=3.6),dict(line=road(P1,(cz(91.2,92),None)),w=4.4,soft=4.5),dict(line=road(P2),w=7.,soft=4.5),dict(line=road(P3,(None,cz(55.4,81.6))),w=3.8,soft=3.6),dict(line=[[*fr(e1,7.9),z1],[*fr(e1,12.),z1],[-16.2,-32,z1]],w=4.2,soft=3.),dict(line=[[*fr(e2,7.9),z2],[*fr(e2,9.6),z2],[62.2,34.6,z2]],w=3.4,soft=3.)]
    W_=[Way(v['line'],v['w']/2) for v in ways]; at_=lambda i,p:float(W_[i].foot(np.array([p],float))[1][0])
    yard=[(44.4,85.4),(49.2,88.6),(53.0,91.9),(55.5,95.0),(56.6,97.0),(58.9,96.3),(60.4,94.6),(62.4,93.3),(65,92.1),(68,91.2),(72,90.6),(76,90.4),(80,90.7),(83,91.2),(85.6,92.0),(87.4,94.0),(88.5,96.6),(88.9,99),(93.3,99),(93.4,94),(92.4,88.6),(89.4,83.8),(85.4,80.2),(81,78.9),(77.4,80.6),(70,82.2),(62,82.0),(55,80.6),(49.4,80.2),(46.8,80.8)]
    YD=Polygon(yard).buffer(1.2).buffer(-2.4).buffer(1.2); YD=YD.union(Polygon(yard).buffer(-.2)); BD=[Polygon(w.band(0,w.long,-w.half,w.half)) for w in W_]; fl=unary_union([YD,*BD]).buffer(.05).buffer(-.05)
    # 둘레돌: 앞마당에서 1호분까지 봉분 발치를 두른다
    k1=[p for p in yard[5:13]]; s0,s1=at_(1,(91.1,100)),at_(1,(154.6,173.6)); k2=[(85.5,92.0),(87.4,94.0),(88.5,96.6)]+[tuple(p) for p in W_[1].at(np.arange(s0,s1,2.5),2.2)]
    k3=[tuple(p) for p in W_[0].at(np.linspace(at_(0,(38,78.8)),at_(0,(46,83.4)),4),2.6)]
    ka=[LineString(k1),LineString(k2)]; rim=fl.buffer(.16,join_style=2).exterior.difference(unary_union([k.buffer(.7) for k in ka])).difference(Polygon([(86,103),(200,103),(200,260),(86,260)])).difference(unary_union([Point(fr(d,3.9)).buffer(1.6) for d in(d6,d5)]+[Point(fr(e1,8.6)).buffer(2.9),Point(fr(e2,8.4)).buffer(2.4),Point(-44.2,9.2).buffer(4.4),Point(-17,-128).buffer(5)]))
    cut=[l for l in getattr(rim,'geoms',[rim]) if l.length>1.2]
    A=Polygon([(57.5,96.6),(76,90.4),(88.8,101),(92.2,160),(104,168.4),(146,168.6),(152.6,175),(155,184),(153.4,200),(147,212),(136,219),(118,217),(100,206),(84,203),(68,203),(54,195),(43,183),(34,169),(27,152),(17,134),(7,114),(-1,96),(-3,78),(-8,60),(-16,44),(-26,30),(-20,20),(6,48),(30,74)]); B=Polygon([(-8.4,-25.4),(2,-28.6),(19,-26.6),(41,-14.6),(57.2,9),(60.8,26.4),(58.4,43),(50,62),(38,62),(24,52),(10,38),(-6,22),(-20,8.6),(-35.6,2),(-32,-18),(-20.4,-28.6)])
    out=unary_union([A,B,YD.buffer(3),*[b.buffer(1.4 if i==2 else 2.8) for i,b in enumerate(BD)]]).buffer(5).buffer(-8).buffer(3); out=Polygon(max(getattr(out,'geoms',[out]),key=lambda p:p.area).exterior); L=out.exterior; n=int(L.length/2.6); R=[L.interpolate(L.length*i/n).coords[0] for i in range(n)]; R=R if Polygon(R).exterior.is_ccw else R[::-1]; ring_=[[x,y,z(x,y)] for x,y in R]
    x0,y0,x1,y1=out.bounds; gx,gy=np.arange(x0-6,x1+10,4.),np.arange(y0-6,y1+10,4.); field=dict(x=round(float(gx[0]-O[0]),2),y=round(float(gy[0]-O[1]),2),step=4.,z=[[int(round(100*v)) for v in nat([[a,b] for b in gy])] for a in gx])
    hump=[[71,131,15.,3.5],[66.4,115.4,10.4,3.1],[80.2,113.4,9.2,2.8],[115.6,176,8.2,2.8],[125,177.2,7.4,2.6],[134.4,177.6,7.,2.4],[148,175.4,6.8,2.2],[139,206,11.,1.6]]
    p0=at_(0,(-14,22.6))-3.45; pe=p0+7*6.9+6*6.1; print('path',round(W_[0].long,1),'carpet',round(p0,1),round(pe,1),'grid',len(gx),len(gy),'ring',len(ring_),'area',round(out.area))
    D6=[*np.round(np.array(d6[:2])-O,2),round(cz(*fr(d6,3.6)),2),d6[2],1.36,5,.47,.52,4.0,.5,.5]; D5=[*np.round(np.array(d5[:2])-O,2),round(cz(*fr(d5,3.6)),2),d5[2],1.36,4,.5,.5,3.9,.5,.5]
    doors=[[float(v) for v in d] for d in(D6,D5)]+[[round(e[0]-60,2),round(e[1]-90,2),v,e[2],w,8,h,.95,9.,1.1,.48,1] for e,v,w,h in((e1,z1,4.2,.575),(e2,z2,3.4,.5375))]
    for d in doors: d[5]=int(d[5])
    land_=dict(ring=rel(ring_),field=field,humps=[[round(h[0]-60,2),round(h[1]-90,2),*h[2:]] for h in hump],ways=[dict(v,line=rel(v['line'])) for v in ways],pads=[dict(ring=rel(YD.exterior.coords[:-1]),plane=court,soft=3.)],
      floors=[dict(way=2,w=7.,mat='paletile',tile=[.60,.30]),dict(way=3,w=3.8,mat='paletile',tile=[.60,.30]),dict(way=4,w=4.2,mat='paletile',tile=[.60,.30]),dict(way=5,w=3.4,mat='paletile',tile=[.60,.30]),dict(way=0,w=4.6,to=round(p0,2),mat='rosepave',tile=[2.3,2.]),{'way':0,'w':4.6,'from':round(p0,2),'to':round(pe,2),'mat':'whitesett','tile':[.23,.10]},{'way':1,'w':4.4,'from':6.,'mat':'gravel'},dict(ring=rel(YD.exterior.coords[:-1]),mat='rosepave',tile=[3.4,2.5],turn=32.,wide=True)],
      carpets=[{'way':0,'from':round(p0,2),'n':7,'half':2.3,'white':6.9,'red':6.1}],kerbs=[dict(line=rel(k1),kind='rough',**{'in':[8.,12.]}),dict(line=rel(k2),kind='rough',**{'in':[14.,40.]})]+[dict(line=rel(l.coords),kind='cut') for l in cut],
      drains=[{'way':0,'u':3.72,'from':round(p0-6,2),'to':round(W_[0].long-3.,2)}],doors=doors,main=[11.,41.])
    from scipy.interpolate import LinearNDInterpolator
    V=grounds(**land_)[0].over['foot']; on_=LinearNDInterpolator(V[:,:2]+O,V[:,2]); zt=lambda x,y:round(float(on_(x,y)),2); print('land verts',len(V)); fb=fl.buffer(1.1)
    rng=np.random.default_rng(21); tr=[]
    def grove(kind,n,poly,k0,k1,gap=5.):
        P_=Polygon(poly); x0,y0,x1,y1=P_.bounds
        for _ in range(n*40):
            if n<=0: break
            x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
            if P_.contains(Point(x,y)) and not fb.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b,*_ in tr): tr.append([round(x,1),round(y,1),kind,round(rng.uniform(k0,k1),2)]); n-=1
    # 진입로 오른쪽의 소나무 줄과 왼쪽 잔디밭의 큰 나무: 위성 사진의 수관 자리
    tr+=[[x,y,'needleleaved',k] for x,y,k in((3,15.4,.86),(1.6,27,.92),(12.6,37.4,.9),(17.6,43.4,.84),(23,55,.92),(28.6,61.4,.88),(35.4,60.6,.9),(40.6,67.4,.8),(26,38.6,.9),(31,44,.95),(38,39.6,.9),(44,51,.9),(47.6,57,.86),(4,77.4,1.18),(-23,50.4,1.2),(-12,59.4,.86))]
    grove('needleleaved',8,[(-29,-25),(-22,-24),(-10,-17),(-5,-4),(-12,6),(-24,4),(-33,-2)],.75,1.05,5.); grove('broadleaved',3,[(42,69),(50,66),(51,77),(46,78)],.5,.62,4.)
    F=162; sg=frame([-138.6,62.3],F); sa=dict(steps=0,back='W',side='W',orn=0)
    t.H[W+'1162849668']=dict(name='숭덕전',at=[-95.4,51.2],w=10.8,d=6.2,nx=3,ny=3,roof='mat',front='OOO',core='D',base=.95,col=3.7,stone_col=.8,over=1.7,stair=3,turn=168,**sa)
    gt=dict(d=2.7,nx=1,ny=1,roof='mat',steps=0,orn=0,base=.35,front='O',back='G',side='W')
    t.new('mr-sammun',sg(0,0),8.4,5.6,F,3,2); t.H[E+'mr-sammun']=dict(at=sg(0,0),w=2.8,col=4.0,over=1.35,stair=1,turn=F,**gt,also=[dict(at=sg(k*2.62,0),w=2.44,col=2.95,over=1.2,stair=0,keep=[-1.3,9] if k>0 else [-9,1.3],**gt) for k in(-1,1)])
    t.new('mr-annex',[-124.8,77.2],9.0,5.2,-108,3,2,roof='pal',front='DGD',base=.4,col=2.6,**{k:v for k,v in sa.items()})
    t.new('mr-office',[-45.2,-32.6],8.4,21.4,8,7,3); t.H[E+'mr-office']=dict(at=[-46.2,-29.2],w=14.6,d=5.4,nx=6,ny=2,roof='pal',front='WDWDWD',back='W',side='W',steps=0,base=.35,col=2.7,over=1.3,turn=12,**P,also=[dict(at=[-40.6,-39.6],w=9.6,d=5.0,nx=4,ny=2,roof='pal',front='WDDW',back='W',side='D',steps=0,base=.35,col=2.7,over=1.2,turn=180,**P)])
    t.H[W+'558646582']=dict(name='공주관광안내소',at=[-160.6,-66.6],w=10.2,d=5.0,nx=4,ny=2,roof='pal',front='DDDD',back='W',side='W',steps=0,base=.35,col=2.9,over=1.3,turn=-106)
    wl=[[-141.2,66.1],[-133.6,83.2],[-117.6,78.6],[-118.4,72.4],[-84.2,60.4],[-89.2,33.6],[-144.4,43.6],[-138.6,57.6]]
    low=[(-146.6,69.6,1.05),(-143.6,75.4,.9),(-145.4,54.6,1.3),(-147.4,49.8,1.0),(-149.2,45.2,.9),(-151.4,40.8,.95)]; c0=(-146.,60.); hg=frame([-95.4,51.2],168)
    PW=['74344371','1162849656','1162849657','1162849658','1162849659','1162849660','1162849674','1162849675']
    WD=[[[-10,104],[14,132],[28,150],[34,170],[46,186],[60,200],[84,210],[104,217],[122,226],[136,226],[130,250],[60,250],[0,220],[-30,150],[-40,100]],[[98,160],[97.6,120],[97,96],[100,70],[116,56],[180,110],[180,220],[162,212],[164,184],[160,172],[150,161.6],[124,160]],[[58,72],[90,76],[100,66],[96,58],[74,62],[60,60]]]
    pz=Polygon([[-120,-150],[-103.4,-150],[-103,-176],[-93,-189],[-69,-200.4],[-46,-190],[-40,-206],[-70,-214],[-100,-206],[-118,-184]]); po=np.array([-90.,-186.]); pr=[pz.exterior.interpolate(v,normalized=True).coords[0] for v in np.linspace(0,1,90)[:-1]]; pr=pr if Polygon(pr).exterior.is_ccw else pr[::-1]; ro=lambda q:[[round(float(p[0]-po[0]),2),round(float(p[1]-po[1]),2)] for p in q]
    plaza=dict(ring=[[*a,-9.94] for a in ro(pr)],field=dict(x=-40.,y=-40.,step=20.,z=[[-994]*6 for _ in range(6)]),floors=[dict(ring=ro(pr),mat='greypaver',tile=[.066,.066],turn=20.,wide=True)],cell=5.)
    D_=dict(name='무령왕릉과 왕릉원',walling='heritage',wall=1.9,origin=dict(lat=36.462111,lon=127.11364),precinct=[],style='sa',soil=False,face=-90,only=['named'],skip=[W+n for n in PW]+[W+'558646581'],halls=t.H,extra=t.X,
     zones=[[[-104,-52],[-54,-96],[-40,-140],[20,-140],[40,-92],[104,-78],[172,-40],[166,-10],[120,-10],[104,60],[170,160],[164,236],[100,250],[20,230],[-40,150],[-150,95],[-154,30],[-104,20]],[[-178,-52],[-146,-52],[-140,-84],[-174,-84]],[[-126,-144],[-34,-130],[-20,-190],[-40,-224],[-92,-224],[-126,-198]]],pins=pins,walls=[dict(line=wl,h=2.0)],
     woods=WD,lawn=[[[-141,65],[-133.6,82],[-118.4,77.6],[-119,71.6],[-99,64.6],[-105.6,42],[-144,43.6]],[[round(float(v),1) for v in p[:2]] for p in Polygon(out.buffer(2)).exterior.coords[:-1]],[[-60,60],[-20,110],[0,112],[-4,80],[-20,40],[-40,16]],[[64,84],[90,84],[100,60],[112,36],[118,10],[112,-14],[96,-40],[70,-36],[46,-22],[60,-8],[64,10],[66,43],[67,54],[60,72]]],
     trees=tr,works=[dict(id='mr-hist',name='웅진백제역사관',make='brick_bow',at=[-80,-175],turn=-90,z=-10.,args=dict(line=[[x+80,y+175] for x,y in bow],back=[[x+80,y+175] for x,y in bk],h=4.6,door=[1.2,4.4],dome=[-1.,3.,10.2,4.4],sign='웅진백제역사관',sign_at=13.),**C),dict(id='mr-stair',name='',make='stairs',at=[-106.4,-138.2],turn=-90,z=-5.4,args=dict(w=4.6,h=4.55,run=11.8),**C),dict(id='mr-doors',name='',make='taegeuk',at=sg(0,-1.24),turn=F,z=round(z(*sg(0,0))+.35,2),args=dict(at=[[-2.62,0,1.75],[0,0,1.95],[2.62,0,1.75]]),**C),
      dict(id='mr-in',name='송산리 고분군 전시관',make='cut_entry',at=list(e1[:2]),turn=e1[2],z=z1,args=dict(w=4.2,h=3.5,l=9.8,wall='oldgranite'),**C),dict(id='mr-out',name='',make='cut_entry',at=list(e2[:2]),turn=e2[2],z=z2,args=dict(w=3.4,h=3.2,l=8.1,arch=False,sign='송산리고분군모형전시관',wall='oldgranite'),**C),
      dict(id='mr-board',name='',make='sungdeok',at=hg(0,3.62),turn=168,z=round(z(-95.4,51.2)+4.62,2),args={},**C),
      dict(id='mr-pines',name='',make='spreadpine',at=list(c0),turn=-90,z=0,args=dict(at=[[round(x-c0[0],2),round(y-c0[1],2),z(x,y),30*i,k] for i,(x,y,k) in enumerate(low)]),**C),
      dict(id='mr-signs',name='',make='rust_boards',at=[88,81.6],turn=150,z=round(cz(88,82),2),args=dict(at=[[0,0,1.35,2.75],[1.9,0,.56,2.05],[2.9,0,.56,2.05]]),**C),
      dict(id='mr-notes',name='',make='lecterns',at=[60,90],turn=-90,z=0,args=dict(at=[[round(x-60,2),round(y-90,2),zt(x,y),a] for x,y,a in((64.6,93.4,-14),(79.4,91.7,4))]),**C),dict(id='mr-marks',name='',make='wedges',at=[60,90],turn=-90,z=0,args=dict(at=[[round(x-60,2),round(y-90,2),zt(x,y),a] for x,y,a in((71.6,93.6,0),(87.2,104.6,78))]),**C),
      dict(id='mr-plaza',name='',make='grounds',at=[-90,-186],turn=-90,z=0,args=plaza,**C),
      dict(id='mr-tombs',name='무령왕릉과 왕릉원',make='grounds',at=[60,90],turn=-90,z=0,args=land_,**C)])
    save('무령왕릉과 왕릉원','muryeong',D_); hv=json.loads(os.environ.get('MRVIEW','null')) or [18,57,58,112]; site(S_,main='mr-tombs',view=[hv[0],hv[1],round(zt(hv[0],hv[1])+1.75,2),hv[2],hv[3],round(zt(hv[0],hv[1])+(hv[4] if len(hv)>4 else 5.),2)],pine=.9,hill=True,infill=True,mown=True,clear=[[70,122,26],[72,158,16],[74,184,14],[132,186,24],[104,190,16],[14,10,34],[70,88,16]],low=True)


'''
open(f,'w').write(t[:i]+new+t[j:])
