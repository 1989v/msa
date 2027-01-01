import math
rg=np.random.default_rng(7); SEA=big(unary_union([Polygon(q).buffer(0) for q in land.sea_side(ex['lines'],R_)])); BEACH=Polygon(next(a['ring'] for a in SS['areas']+ex['areas'] if a['kind']=='beach')).buffer(0); NP=O.buffer(0)
PROM=np.array([(-446.,-119.6),(-383,-111),(-300,-113),(-200,-116.2),(-89,-119.5),(-46,-124),(10,-138),(63,-150),(86,-160)]); PL=LineString(PROM); DECK=3.75
def off_(l,u,d): a=np.array(l.interpolate(u).coords[0]); b=np.array(l.interpolate(u+1.).coords[0]); t=(b-a)/np.linalg.norm(b-a); return a+np.array([-t[1],t[0]])*d,float(np.degrees(np.arctan2(t[1],t[0])))
# heights: sand that climbs from the water, a level strip with the walk and the park, the square north of the towers a storey higher, the hill behind
HARB=Polygon([(96,-186),(113,-193),(154,-236),(142,-246),(148,-252),(155,-259),(165,-249),(199,-284),(218,-279),(240,-260),(249,-272),(254,-268),(277,-298),(300,-290),(300,-215),(190,-160),(118,-150)]); MOLE=Polygon([(-1,-251),(8,-260),(84,-193),(94,-177),(90,-160),(80,-162),(27,-223)])
# the land just past the west edge comes down to the beach and the walk, where the surface model stands on the hotels
FLOORS=[[[(-560,-262),(-430,-262),(-430,-212),(-560,-222)],-hz.z0-.6,0,1],[[(-560,-212),(-430,-202),(-430,-150),(-560,-160)],E(1.5),0,1],[[(-540,-150),(-436,-142),(-436,-62),(-540,-62)],E(2.7),0,1]]
for q,z,w,_ in FLOORS: hz.strand(np.array(q,float),z=z,reach=w,fill=True)
AX=np.linspace(-R_,R_,int(2*R_/12)+1)
sand=lambda w:float(min(.08+2.9*(1-np.exp(-w/24.)),2.95))
for x in AX:
    for y in AX:
        p=Point(x,y); w=SEA.distance(p); dem=float(hz.at(x,y))+Z0
        if SEA.contains(p): z=0.
        elif BEACH.contains(p): z=0. if w<12.5 else sand(w)-.32
        else:
            d=O.distance(p); low_=DECK-.05 if y<-60 else np.interp(y,[-60,-20,20,60],[DECK-.05,5.4,7.2,7.2]); low_=np.interp(x,[-120,-60],[DECK-.05,low_]) if y>-60 else low_
            t=np.clip((d-26)/55,0,1); t=t*t*(3-2*t); z=low_*(1-t)+max(dem,DECK-.05)*t
            if y<-40 and x<60: z=min(z,DECK-.05+max(0,(y+75)*.03))
            if HARB.distance(p)<14: z=min(z,2.7)
            z=min(z,.12*w+1.4) if w<30 else z
            if x<-390 and abs(PL.distance(p))<16: z=min(z,DECK-.12)
        t=np.clip((R_-max(abs(x),abs(y)))/48,0,1); z=z if SEA.contains(p) or (x<-390 and BEACH.contains(p)) else dem*(1-t)+z*t   # the edge meets the land outside
        PINS.append([round(float(x),1),round(float(y),1),E(z)])
hz.settle(pins=PINS); G=lambda x,y:float(hz.at(float(x),float(y)))+Z0
low=lambda q:min(G(*p) for p in q)
def many(id,mk,A,key='at',cut=4,r=None,**kw):
    A=sorted(A,key=lambda a:a[0]+a[1]); m=max(1,min(cut,len(A)//3))
    for k in range(m): g=A[len(A)*k//m:len(A)*(k+1)//m]; c=np.mean([a[:2] for a in g],0); P0(f'{id}-{k+1}','',mk,*c,r=r or 6.,args={key:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[v if isinstance(v,str) else round(float(v),2) for v in a[2:]]] for a in g],**kw})
# ---- neighbours on the beach
for i,(k,pv) in enumerate((('780727744',(-179.,-41.)),('780727743',(-254.,-60.)))):
    q=ccw(BL[k]); c=q.mean(0); q=np.array(Polygon(q).simplify(.3).exterior.coords)[:-1]; P0('hd-palais-'+str(i+1),'팔레드시즈' if i==0 else '','bracedblock',*c,r=38.,args=dict(q=r2(q-c),z=round(low(q),2),n=13,fh=3.4,base=10.2,pav=[[round(pv[0]-c[0],1),round(pv[1]-c[1],1),13,21,0]],seed=4+i)); SKIP.append('way/'+k); EMPTY.append(r2(q))
SKIP.append('way/1185920154')
ST={'305381724':('beige',15,'pergola',4.,'wallpale'),'842313386':('beige',17,'board',3.4,''),'842313387':('stone',2,'',4.5,''),'854768658':('beige',7,'',3.4,''),'992390269':('beigegreen',22,'pergola',3.2,''),'992390270':('beige',21,'',3.2,''),'992390271':('dark',25,'board',3.3,''),'1136394620':('grey',18,'pergola',3.3,''),
 '988011830':('blueband',49,'disc',3.05,''),'988011831':('blueband',49,'disc',3.05,''),'988011827':('white',34,'',2.85,''),'988011828':('white',34,'',2.85,''),'988011829':('blueband',30,'disc',3.1,''),'785583140':('white',32,'board',3.05,''),'785583141':('beige',25,'disc',4.2,'wallpale'),'988011825':('teal',20,'',3.3,''),'988011826':('beige',13,'',3.1,''),
 '1136399839':('beigegreen',23,'',3.1,''),'1136571638':('beige',13,'',3.1,''),'1136571639':('redbrick',15,'tank',3.2,''),'305381859':('white',4,'',4.2,''),'628958144':('grey',3,'',4.4,'wallpale'),'1337677035':('whitegreen',2,'',4.4,'')}
rows=[]
for k,(st,n,top,fh,col) in ST.items():
    if k not in BL: print('no outline',k); continue
    P=Polygon(ccw(BL[k])).simplify(.35); P=big(P); q=np.array(P.exterior.coords)[:-1]; c=np.array(P.centroid.coords[0]); rows.append((c,q,dict(z=round(low(q),2),n=n,fh=fh,s=st,face=-90. if c[1]<60 else -60.,shop=4.4 if n>4 else 4.,**({'top':top} if top else {}),**({'col':col} if col else {}))));SKIP.append('way/'+k); EMPTY.append(r2(q))
left=list(rows); k=0
while left:   # blocks that stand together share a file
    f=min(left,key=lambda a:a[0][0]+a[0][1]); g=sorted(left,key=lambda a:np.linalg.norm(a[0]-f[0]))[:3]; g=[a for a in g if np.linalg.norm(a[0]-f[0])<75]; left=[a for a in left if all(a is not b for b in g)]; c=np.mean([x[0] for x in g],0); k+=1
    P0(f'hd-row-{k}','','seafrontrow',*c,r=round(float(min(34,max(np.linalg.norm(x[1]-c,axis=1).max() for x in g))),1),args=dict(houses=[dict(q=r2(x[1]-c),**x[2]) for x in g],seed=21+k))
# ---- walk along the sand, its bays, the park and the square before the podium
for k in range(3):
    q=np.array(substring(PL,PL.length*k/3,PL.length*(k+1)/3).coords); q=np.array([LineString(q).interpolate(u).coords[0] for u in np.linspace(0,LineString(q).length,22)]); c=q.mean(0); P0(f'hd-walk-{k+1}','','shoresteps',*c,r=6.,args=dict(line=r2(q-c),top=DECK,n=2,rise=.2,deck=11.))
bay=[]
for u in np.arange(PL.project(Point(-79,-125))%81.,PL.length-20,81.): p,_=off_(PL,u,1.5); bay.append(p)
RG_=np.array([-126.,-79.]); disc=[RG_+d for d in((-8.5,-19.5),(3.,-21.),(14.5,-15.))]; C1=np.array([-60.,-100.])
P0('hd-ring','','ringwalk',*RG_,r=11.,args=dict(z=DECK,r0=6.3,r1=10.2,h=2.5))
lens=lambda x,y,a,b,t,n=18:[(x+a*np.cos(u)*np.cos(t)-b*np.sin(u)*abs(np.sin(u))**.4*np.sin(t),y+a*np.cos(u)*np.sin(t)+b*np.sin(u)*abs(np.sin(u))**.4*np.cos(t)) for u in np.linspace(0,2*np.pi,n+1)[:-1]]
sq=Polygon([(-104,-112.),(-46,-114.5),(8,-128.),(60,-140),(84,-150),(84,-124),(60,-117),(10,-99),(-20,-94),(-52,-89),(-64,-82),(-74,-66),(-78,-48),(-84,-46),(-96,-64)]).difference(O.buffer(.5)); sq=big(sq); s1=lambda q:r2(np.asarray(q,float)-C1)
beds=[lens(-78,-100,9,3.2,-.35),lens(-44,-107.5,13,2.6,-.10),lens(-6,-115,16,2.8,-.26),lens(34,-127,13,2.6,-.27),lens(64,-136,9,2.2,-.25)]
P0('hd-square','','terrace',*C1,r=6.,args=dict(paved=[[s1(np.array(sq.simplify(.3).exterior.coords)[:-1]),DECK+.10,'whitesett'],[s1(lens(-88,-76,4.4,11,.35,24)),DECK+.13,'greypaver'],[s1(lens(-62,-104.6,24,1.1,-.12)),DECK+.13,'redpave'],[s1(lens(12,-121.6,26,1.0,-.27)),DECK+.13,'redpave']],beds=[[s1(q),DECK+.08,.45,.6] for q in beds],
 drums=[[p[0]-C1[0],p[1]-C1[1],1.2,8.,DECK+.02-1.2,'greypaver'] for p in bay]+[[p[0]-C1[0],p[1]-C1[1],DECK-.2,3.3,.36,'greypaver'] for p in disc],boxes=[[-446.2-C1[0],-113.6-C1[1],DECK-2.4,.5,12.,2.38,-4,'granite']]+[[p[0]-C1[0]+dx,p[1]-C1[1]+dy,DECK+.1,2.1,2.1,.35,0,'lawn'] for p in disc for dx,dy in((-1.1,-1.1),(1.1,-1.1),(-1.1,1.1),(1.1,1.1))]))
PARK=Polygon(ccw(np.array(next(a['ring'] for a in SS['areas'] if a['osm']=='way/1430214012')).reshape(-1,2)*[1,-1])).buffer(-2.5); keep=unary_union([Point(*RG_).buffer(12.),*[Point(*p).buffer(5) for p in disc],sq.buffer(1),O.buffer(4),LineString([(-144,-116),(-143,-90),(-138,2)]).buffer(4),*[Polygon(ccw(BL[k])).buffer(4) for k in('780727744','780727743','842313387') if k in BL]])
pines=[]; x0,y0,x1,y1=PARK.bounds; tries=0
while len(pines)<58 and tries<4000:
    tries+=1; p=Point(rg.uniform(x0,x1),rg.uniform(y0,y1))
    if PARK.contains(p) and not keep.contains(p) and all(np.hypot(p.x-a[0],p.y-a[1])>4.6 for a in pines): pines.append((p.x,p.y,G(p.x,p.y),rg.random()*360,rg.uniform(5.,7.6),0))
row_=[]
for u in np.arange(14,PL.project(Point(-104,-118)),7.5): p,_=off_(PL,u,13.2+rg.normal(0,.5)); row_.append((*p,G(*p),rg.random()*360,rg.uniform(5.2,7.4),0))
PN=sorted(pines+row_,key=lambda a:a[0])
for k in range(6): g=PN[len(PN)*k//6:len(PN)*(k+1)//6]; c=np.mean([a[:2] for a in g],0); P0(f'hd-pine-{k+1}','','pinegrove',*c,r=10.,beyond=1100,args=dict(at=[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),round(float(a[2]),2),round(float(a[3]),1),round(float(a[4]),2)] for a in g],seed=9,low=.34,wide=1.3,full=1.4))
lamps=[]; seats=[]
for u in np.arange(16,PL.length-8,28): p,a=off_(PL,u,9.2); lamps.append((*p,DECK,a)); p,a=off_(PL,u+11,8.4); seats.append((*p,DECK,a))
many('hd-lamp','winglamps',lamps,cut=3,h=7.4); many('hd-seat','benches',seats,cut=3)
# ---- mole at the end of the beach, harbour and breakwater
q=ccw(MOLE.exterior.coords); c=q.mean(0); wet=[1 if SEA.distance(Point((a+b)/2))<2.5 else 0 for a,b in zip(q,np.roll(q,-1,0))]; P0('hd-mole','','harbourquay',*c,r=5.,args=dict(rings=[[r2(q-c),2.7,wet]],top='whitesett'))
q=ccw(HARB.exterior.coords); c=q.mean(0); wet=[1 if SEA.distance(Point((a+b)/2))<2.5 else 0 for a,b in zip(q,np.roll(q,-1,0))]; P0('hd-quay','','harbourquay',*c,r=5.,args=dict(rings=[[r2(q-c),2.75,wet]])); EMPTY.append(r2(MOLE.exterior.coords[:-1]))
BL_=LineString([(196,-336),(150,-349),(116,-358),(94,-361),(78,-355),(68,-342)]); BW=BL_.buffer(10.5,cap_style=2,join_style=1).simplify(.5); core=ccw(BL_.buffer(6.,cap_style=2,join_style=1).simplify(.6).exterior.coords); cc=core.mean(0); P0('hd-core','','harbourquay',*cc,r=5.,args=dict(rings=[[r2(core-cc),1.7,[1]*len(core)]],top='concrete')); st=[]; x0,y0,x1,y1=BW.bounds
for x in np.arange(x0-3,x1+3,2.35):
    for y in np.arange(y0-3,y1+3,2.35):
        p=Point(x+rg.normal(0,.5),y+rg.normal(0,.5)); d=BW.exterior.distance(p); d=d if BW.contains(p) else -d
        if d>-1.8: st.append((p.x,p.y,min(.1+(d+1.8)*.5,3.3)+rg.normal(0,.15),rg.uniform(1.9,2.8),0.))
for u in np.arange(0,1,.022):
    for d,z in((.6,.9),(2.2,.4),(3.9,-.1)): a=mix(np.array([84.,-178.]),np.array([8.,-260.]),u); st.append((*(a+np.array([.73,-.68])*d+rg.normal(0,.3,2)),z+.3,rg.uniform(1.6,2.6),0.))
print(len(st),'stones',len(pines),'pines'); many('hd-stone','rockarmour',st,cut=4,mats=['limestone'])
P0('hd-light','','harbourlights',72.,-347.,r=5.,args=dict(at=[[0,0,3.4,6.,'postred']]))
boats=[(122,-214,0,-50),(118,-222,0,-48),(137,-243,0,130),(150,-262,0,40),(186,-290,0,-40),(204,-292,0,15),(214,-289,0,10),(231,-282,0,48),(262,-300,0,-40),(238,-298,0,4),(228,-303,0,-3),(160,-262,0,40)]
cl=('cleanwhite','skypaint','postgreen','postred'); P0('hd-boats','','fishingboats',170.,-260.,r=5.,args=dict(at=[[x-170,y+260,.0,a,round(rg.uniform(8.5,13.5),1),cl[i%4]] for i,(x,y,z,a) in enumerate(boats)]))
co=SEA.boundary; co=max(getattr(co,'geoms',[co]),key=lambda g:g.length); cq=np.array([co.interpolate(u).coords[0] for u in np.arange(0,co.length,6.)]); cq=cq[(cq[:,0]>-446)&(cq[:,0]<-4)&(cq[:,1]>-262)&(cq[:,1]<-185)]; cq=cq[np.argsort(cq[:,0])]; print('shore',len(cq),cq[0].round(),cq[-1].round()); nq=np.gradient(cq,axis=0); nq/=np.linalg.norm(nq,axis=1)[:,None]; nq=np.c_[nq[:,1],-nq[:,0]]; wet=[next((s for s in np.arange(0,20,.5) if G(*(p+n*s))<.12),0.) for p,n in zip(cq,nq)]; print('edge',np.round(np.percentile(wet,[0,50,100]),1)); cq=cq+nq*(np.convolve(np.pad(wet,4,mode='edge'),np.ones(9)/9,'valid')[:,None]); 
# the sand from the water up to the walk, and what the sea does in front of it: low breakers with clear water between them
W0=LineString(cq); u1=PL.project(Point(80,-158)); sec=[]
for j,u in enumerate(np.linspace(0,1,74)):
    a=np.array(W0.interpolate(u,normalized=True).coords[0]); b=np.array(PL.interpolate(u1*u).coords[0]); L_=np.linalg.norm(b-a); n=(b-a)/L_; v_=2.+.9*math.sin(j*.37)+.6*math.sin(j*.91+1); r=[]
    for t in sorted((-9.,-.8,v_,6.,12.,20.,30.,.62*L_,.8*L_,L_-10,L_-4,L_-.3)): t=max(min(t,L_-.3),-9.); q=a+n*t; r.append((*q,-.7 if t<-5 else .03 if t<0 else max(sand(t)+.04,min(G(*q)+.07 if t>12 and max(abs(q))<R_-1 else -9,DECK-.4))))
    r.append((*(b+n*1.6),r[-1][2])); sec.append(r)
sec=np.array(sec)
for k in range(2): S_=sec[len(sec)*k//2:len(sec)*(k+1)//2+1]; c=S_[:,:,:2].reshape(-1,2).mean(0); P0(f'hd-beach-{k+1}','','widesand',*c,r=6.,beyond=2600,args=dict(wet=2,rows=[[[round(float(x-c[0]),1),round(float(y-c[1]),1),round(float(z),2)] for x,y,z in r] for r in S_]))
c=cq.mean(0); print('shore length',round(W0.length)); P0('hd-surf-belt','','surfbelt',*c,r=6.,beyond=2600,args=dict(line=r2(cq-nq*1.-c),far=21.,ends=[0,70.],step=4.,seed=12,lobes=[[40,124,11,13,.55],[130,118,15,9,.42],[214,140,10,15,.62],[300,112,16,9,.42],[372,118,12,12,.5],[424,70,15,8,.36]]))
EMPTY.append(r2(np.array(big(PL.buffer(17,cap_style=2)).simplify(.5).exterior.coords)[:-1])); EMPTY.append(r2(np.array(sq.simplify(.5).exterior.coords)[:-1]))
# ---- the square north of the towers: the two roads, the planted verge, a covered walk and the drive with its islands
WY={l['osm'][4:]:np.array(l['line']).reshape(-1,2)*[1,-1] for l in SS['paths']}; la,lb=LineString(WY['1005811757'][:-1]),LineString(WY['1005811758'][::-1][:-1]); R1=[]
for u in np.linspace(0,la.length,40): a=np.array(la.interpolate(u).coords[0]); b=np.array(lb.interpolate(lb.project(Point(*a))).coords[0]); R1.append((a+b)/2)
R1=LineString(R1).simplify(.4); R2=LineString([p for p in WY['168103304'][::-1] if np.abs(p).max()<440]); print('roads',round(R1.length),round(R2.length),R1.coords[0],R1.coords[-1])
def road(id,l,half,lanes,cars,zeb,seed,walks=(2.2,2.2)):
    n=max(1,round(l.length/150))
    for i in range(n):
        a,b=l.length*i/n,l.length*(i+1)/n; us=np.linspace(a,b,int((b-a)/6)+1); Q_=np.array([l.interpolate(u).coords[0] for u in us]); t=np.gradient(Q_,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]; z=np.max([[G(*(p+m*o)) for p,m in zip(Q_,nn)] for o in(-half,-half/2,0,half/2,half)],0)+.05; c=Q_.mean(0)
        P0(f'{id}-{i+1}','','coastroad',*c,r=8.,args=dict(line=[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(float(w),2)] for (x,y),w in zip(Q_,z)],half=half,lanes=lanes,kerbs=[[k,0.,round(b-a,1)] for k in(-1,1)],walks=walks,zebra=[round(u-a,1) for u in zeb if a+6<u<b-6],cars=cars,seed=seed+i))
road('hd-road',R1,8.,[[-4.,'dash'],[-.12,'yellow'],[.12,'yellow'],[4.,'dash']],9,[14.,118.],5); road('hd-street',R2,9.5,[[-6.3,'dash'],[-3.2,'dash'],[-.12,'yellow'],[.12,'yellow'],[3.2,'dash'],[6.3,'dash']],14,[12.,150.],15)
NS=Polygon([(-122,143),(2,141),(20,112),(74,20),(92,-6),(140,-72),(122,-104),(98,-122),(60,-60),(0,0),(-60,50),(-118,60)]).difference(unary_union([O.buffer(.4),R1.buffer(10.6),R2.buffer(12)])); NS=big(NS); EMPTY+=[r2([(-136,0),(-128,146),(-116,146),(-116,60),(-62,-10),(-80,-26),(-134,-13)]),r2(np.array(NS.simplify(.6).exterior.coords)[:-1]),r2(np.array(R1.buffer(11,cap_style=2).simplify(.5).exterior.coords)[:-1]),r2(np.array(R2.buffer(12.5,cap_style=2).simplify(.5).exterior.coords)[:-1])]
drive=unary_union([LineString(WY[k]).buffer(3.) for k in('885606794','885606795','885606796','885606797','885606801','842313398','842313400','842313403','842313404','885606799','842313402')]); foot=LineString(WY['1493861426']).buffer(1.5); verge=big(NS.intersection(R1.buffer(27,cap_style=2)).intersection(Polygon([(-30,150),(140,150),(140,-20),(66,-2),(30,40),(4,110)])).difference(drive.buffer(1)))
walk=big(NS.intersection(O.buffer(10.5)).intersection(Polygon([(44,14),(50,60),(0,80),(-40,150),(-130,150),(-125,60),(-60,70),(0,30),(20,8)])).difference(drive.buffer(.5))); wc=np.array(walk.centroid.coords[0]).round(1); flat_=lambda y:7.2
cw=LineString([(43,24),(33,44),(20,70),(9,94)]); cl_=np.array([cw.interpolate(u).coords[0] for u in np.linspace(0,cw.length,14)]); cc_=cl_.mean(0); P0('hd-canopy','','coveredwalk',*cc_,r=20.,args=dict(line=[[round(float(x-cc_[0]),2),round(float(y-cc_[1]),2),round(G(x,y),2)] for x,y in cl_]))
P0('hd-oval','','ovalroof',-10.,82.,r=14.,args=dict(at=[[-12.,-4.,round(G(-22,78),2),5.2,5.2,0,4.2],[14.,-3.,round(G(4,79),2),7.5,4.,75,4.4]]))
isl=[oval(-22,78,5.,5.,0),oval(4,79,6.5,3.2,1.31),oval(-31,113,7.5,2.4,2.5),oval(-52,104,8.,3.4,2.2),oval(-62,122,6.5,3.,2.0),oval(20,92,7.,3.,1.85),oval(53.,-13.,5.4,5.4,0,18),oval(89.,-41.,4.4,4.4,0,16),oval(101,-64,6.,2.6,-1.05),oval(76,10,5.,2.2,-1.0),oval(-96,96,8,3.2,.4),oval(-100,122,8,3.2,.2)]
P0('hd-north','','terrace',*wc,r=8.,args=dict(paved=[[r2(np.array(big(walk.simplify(.35)).exterior.coords)[:-1]-wc),round(max(G(*p) for p in walk.exterior.coords)+.06,2),'tanstone']],beds=[[r2(np.array(q)-wc),round(max(G(*p) for p in q)+.04,2),.42,.5] for q in isl]))
MORE=[dict(kind='plaza',osm='x/1',ring=[round(float(v),1) for p in np.array(big(NS.difference(verge.buffer(.3))).simplify(.6).exterior.coords)*[1,-1] for v in p]),dict(kind='grass',osm='x/2',ring=[round(float(v),1) for p in np.array(verge.simplify(.6).exterior.coords)*[1,-1] for v in p])]
PLANT=[]; x0,y0,x1,y1=verge.bounds; tries=0
while len(PLANT)<44 and tries<3000:
    tries+=1; p=Point(rg.uniform(x0,x1),rg.uniform(y0,y1))
    if verge.contains(p) and not foot.buffer(1.2).contains(p) and all(np.hypot(p.x-a[0],p.y-a[1])>5.2 for a in PLANT): PLANT.append([round(p.x,1),round(p.y,1),'broadleaved' if rg.random()<.7 else 'needleleaved',round(rg.uniform(.55,.85),2)])
for a,b in((-52,104),(-62,122),(-96,96),(-100,122),(-31,113),(101,-64)): PLANT+=[[a+2.4,b-1.2,'broadleaved',.6],[a-2.6,b+1.,'broadleaved',.55]]
print('verge',round(verge.area),'walk',round(walk.area),'trees',len(PLANT))
# ---- the rest of the beach, past the square
lowe=np.array([(-1310,-538),(-1290,-549),(-1276,-527),(-1195,-467),(-1074,-406),(-903,-337),(-714,-281),(-527,-237),(-441,-229)],float); high=np.array([(-1319,-470),(-1312,-450),(-1290,-433),(-1247,-381),(-1093,-297),(-935,-225),(-683,-167),(-602,-150),(-494,-127),(-441,-119.4)],float); LL_,LH=LineString(lowe),LineString(high); sec=[]
fs=np.linspace(0,1,27); Hq=np.array([LH.interpolate(f,normalized=True).coords[0] for f in fs]); Lq=np.array([LL_.interpolate(f,normalized=True).coords[0] for f in fs]); nr=np.array([(b-a)/np.linalg.norm(b-a) for a,b in zip(Lq,Hq)])
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
wz=np.array([max(float(hz.raw(*(p+n*o))) for o in(0,4,8,12)) for p,n in zip(Hq,nr)]); wz=gaussian_filter1d(maximum_filter1d(wz,3),1.)+.5; wz[-1]=DECK; wz[-2]=(wz[-2]+DECK)/2 if wz[-2]>DECK else DECK
for a,b,n,w in zip(Lq,Hq,nr,wz): sec.append([[*(a-n*9+(b-a+n*9)*v),z] for v,z in((0,-.5),(.12,.35),(.3,1.5),(.55,2.5),(.8,2.95),(1.,3.05))]+[[*(b+n*.05),w],[*(b+n*13.),w],[*(b+n*13.4),w-4.]])
sec=np.array(sec); o8=np.array([(0,0),*[(14*np.cos(a),14*np.sin(a)) for a in np.arange(8)*np.pi/4]])
def land_out(X,Y): t=np.maximum(np.abs(X),np.abs(Y))/R_; k=np.clip((t-1)/.12,0,1); raw=hz.raw(X,Y)-Z0; return hz.at(X,Y)*(1-k)+np.where(raw<0,raw,raw*.9)*k+Z0
env=np.max([land_out(sec[:,:,0]+a,sec[:,:,1]+b) for a,b in o8],0)+.3; sec[:,2:-1,2]=np.maximum.accumulate(np.maximum(sec[:,2:-1,2],env[:,2:-1]),1); sec[:,-1,2]=sec[:,-2,2]-4.; sec[-1,1:,2]=[.35,1.5,2.5,2.95,3.05,DECK,DECK,DECK-4]
print('far walk',wz.round(1)); c=sec[:,:,:2].reshape(-1,2).mean(0); P0('hd-sand','','sandstrip',*c,r=6.,beyond=2600,args=dict(walk=3,rows=[[[round(float(x-c[0]),1),round(float(y-c[1]),1),round(float(z),2)] for x,y,z in r] for r in sec]))
# ---- tall blocks past the square, on their mapped outlines and storeys
import math; k_=math.cos(math.radians(o['lat']))*111320; TW=[]
for e in json.load(open(XS+'ovp/tall.json'))['elements']:
    q=ccw([((p['lon']-o['lon'])*k_,(p['lat']-o['lat'])*110950) for p in e['geometry']]); c=q.mean(0); L_=int(re.match(r'\d+',e['tags'].get('building:levels','25'))[0]); h=float(re.match(r'[\d.]+',e['tags'].get('height','0'))[0]) or L_*2.9+4
    if max(abs(c))<R_+22: continue
    a=np.radians(np.arange(0,360,20)); g=float(np.percentile(hz.raw(c[0]+90*np.cos(a),c[1]+90*np.sin(a)),12)); g=max(g,3.); P=big(Polygon(q).buffer(0).simplify(.8)); TW.append((c,np.array(P.exterior.coords)[:-1],round(g+h,1)))
for n,sel in(('e',lambda c:c[0]>560 and c[1]<700),('ne',lambda c:c[0]>-150 and c[1]>=430 and not(c[0]>560 and c[1]<700)),('nw',lambda c:c[0]<=-150)):
    g=[t for t in TW if sel(t[0])]; c=np.mean([t[0] for t in g],0); print('far',n,len(g)); P0('hd-far-'+n,'','skyline',*c,r=300.,beyond=2600,args=dict(towers=[[r2(t[1]-c),t[2],'facade_apt',0,0] for t in g]))
VIEW=[-600.,-500.,222.,12.,-40.,172.]; SITE=dict(pinetone=.82,dist=1000,tuck=True,floors=[[r2(q),z,w,f] for q,z,w,f in FLOORS],plant=PLANT,more=dict(areas=MORE))
