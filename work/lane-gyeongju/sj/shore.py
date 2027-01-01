# ---- sand, walk, road
def sands(id,st,nx):
    # sections join the same share of the way along the water and along the walk, so that they never cross
    f1=F_.project(Point(355,204)); b1=B_.length-2; m=max(2,int(B_.length/st)); sec=[]
    for j,u in enumerate(np.linspace(0,1,m)):
        v_=2.+.9*math.sin(j*.37)+.6*math.sin(j*.91+1); a=np.array(F_.interpolate(f1*u).coords[0]); p=np.array(B_.interpolate(b1*u).coords[0]); L=np.linalg.norm(p-a); n=(p-a)/max(L,1e-6); r=[]
        for t in sorted((-9.,-.8,v_,6.,12.,20.,30.,.62*L,.8*L,L-10,L-6,L-3,L-.3)): t=max(min(t,L-.3),-9.); q=a+n*t; g_=G(*q)+.07 if t>8 and max(abs(q))<R_-1 else -9; r.append((*q,-.7 if t<-5 else .03 if t<0 else max(sand(t)+.04,min(g_,DECK-.1))))
        r.append((*(p+n*1.6),r[-1][2])); sec.append(r)
    sec=np.array(sec); m=max(1,round(len(sec)/nx))
    for k in range(m): S_=sec[len(sec)*k//m:min(len(sec),len(sec)*(k+1)//m+1)]; c=S_[:,:,:2].reshape(-1,2).mean(0); P0(f'{id}-{k+1}','','widesand',*c,r=6.,beyond=2600,args=dict(wet=2,rows=[[[round(float(x-c[0]),1),round(float(y-c[1]),1),round(float(z),2)] for x,y,z in r] for r in S_]))
sands('sj-sand',6.,60)
pond=lambda P:r2(np.array(big(P.simplify(3.)).exterior.coords)[:-1]); zs=lambda p:round(sand(SEA.distance(Point(*p)))+.05,2)
# the walk: a low edge in the west, broad stone steps in the east
ue=PL.project(Point(50,226)); cuts=[2.,ue*.34,ue*.68,ue,(ue+PL.length)/2,PL.length-44]
for k,(a,b) in enumerate(zip(cuts[:-1],cuts[1:])):
    l=substring(PL,a,b); q=np.array([l.interpolate(u).coords[0] for u in np.linspace(0,l.length,max(3,int(l.length/9)))]); c=q.mean(0); east=k>2
    w=[RW.distance(Point(*p)) for p in q]; P0(f'sj-walk-{k+1}','','shoresteps',*c,r=6.,args=dict(line=r2(q-c),top=DECK,n=4 if east else 2,rise=.17 if east else .2,deck=round(float(np.clip(min(w)-5.6,3.6,9.)),1)))
def road(id,l,half,lanes,cars,zeb,seed,walks=(2.4,2.4),kerb=(-1,1)):
    n=max(1,round(l.length/150))
    for i in range(n):
        a,b=l.length*i/n,l.length*(i+1)/n; us=np.linspace(a,b,int((b-a)/6)+1); Q_=np.array([l.interpolate(u).coords[0] for u in us]); t=np.gradient(Q_,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]; z=np.max([[G(*(p+m*o)) for p,m in zip(Q_,nn)] for o in(-half-2,-half/2,0,half/2,half+2)],0)+.06; c=Q_.mean(0)
        P0(f'{id}-{i+1}','','coastroad',*c,r=7.,args=dict(line=[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(float(w),2)] for (x,y),w in zip(Q_,z)],half=half,lanes=lanes,kerbs=[[k,0.,round(b-a,1)] for k in kerb],walks=walks,zebra=[round(u-a,1) for u in zeb if a+6<u<b-6],cars=cars,seed=seed+i))
RC=substring(RW,0,RW.project(Point(340,295))); road('sj-road',RC,4.7,[[-.12,'yellow'],[.12,'yellow']],11,[RC.project(Point(*p)) for p in((-205,63),(-93,149),(52,242),(120,270),(215,292),(300,292))],5,walks=(1.8,2.0))
# pines in the walk, and a dense row of them by the yard of the old railway
SP=[]
for u in np.arange(14,PL.length-60,11.5):
    p,a=off_(PL,u,2.6); 
    if rg.random()<.84: SP.append((*p,DECK-.05,rg.uniform(0,360),rg.uniform(5.2,8.2),1 if rg.random()<.4 else 0))
for u in np.arange(RW.project(Point(-190,79)),RW.project(Point(-60,170)),5.2):
    for d in(8.4,12.6):
        p,_=off_(RW,u,d+rg.uniform(-.8,.8)); rg.random()<.8 and SP.append((*p,G(*p)-.1,rg.uniform(0,360),rg.uniform(6.,9.),0))
P_=sorted(SP,key=lambda a:a[0])
for k in range(5): g=P_[len(P_)*k//5:len(P_)*(k+1)//5]; c=np.mean([a[:2] for a in g],0); P0(f'sj-walkpine-{k+1}','','pinegrove',*c,r=8.,beyond=1100,args=dict(at=[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),round(float(a[2]),2),round(float(a[3]),1),round(float(a[4]*.9),2)] for a in g],seed=9,low=.30,wide=1.42,full=1.5))
LM=[]; ST=[]
for u in np.arange(20,PL.length-50,33.): p,a=off_(PL,u,1.5); LM.append((*p,DECK,a)); p,a=off_(PL,u+12,1.7); ST.append((*p,DECK,a))
many('sj-lamp','winglamps',LM,cut=4,h=8.4); many('sj-seat','benches',ST,cut=3)
# ---- what stands on the sand while bathing is open
FD=[('red',(257,251),(337,231),2),('candy',(207,256),(258,249),2),('sand',(99,228),(152,246),2),('green',(45,208),(94,230),4),('candy',(-24,157),(46,199),3),('deep',(-82,115),(-31,153),2),('mint',(-156,24),(-123,68),3),('sky',(-274,-160),(-258,-122),2)]; fields=[]
for k,p,q,nv in FD:
    p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); t=(q-p)/L; nn=np.array([t[1],-t[0]]); nu=int(L/2.5)+1; a_,b_=t*2.5,nn*2.9
    while nv>1 and min(SEA.distance(Point(*(p+b_*nv))),SEA.distance(Point(*(q+b_*nv))))<6: nv-=1
    z=[p,p+a_*(nu-1),p+b_*(nv-1),p+a_*(nu-1)+b_*(nv-1)]; fields.append((p,dict(o=p,u=r2([a_])[0],v=r2([b_])[0],n=[nu,nv],k=k,z=[zs(v) for v in z])))
shades=[(x,y,zs((x,y)),c) for x,y,c in((-86,111,'sky'),(-92,103,'white'),(-98,97,'navy'),(-103,92,'sky'),(-109,86,'white'),(-114,80,'navy'),(-118,76,'sky'),(170,250,'red'),(177,252,'candy'),(184,251,'red'),(0,182,'candy'),(8,188,'red'),(-170,10,'sky'),(-178,-4,'navy'),(-190,-26,'white'),(-206,-52,'sky'),(-222,-84,'navy'),(150,254,'sand'),(160,256,'white'))]
ang=lambda x,y:off_(PL,PL.project(Point(x,y)),0)[1]
booths=[(x,y,zs((x,y)),ang(x,y)) for x,y in((-88,120),(-58,142),(20,196),(72,226),(168,257),(262,263))]; huts=[(x,y,zs((x,y)),ang(x,y)) for x,y in((-46,136),(108,240),(-192,0),(232,262))]
for j,sel in enumerate((lambda x:x<-60,lambda x:-60<=x<100,lambda x:x>=100)):
    g=[f for f in fields if sel(f[0][0])]; c=np.mean([f[0] for f in g],0); m_=lambda A:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[v if isinstance(v,str) else round(float(v),2) for v in a[2:]]] for a in A if sel(a[0])]
    P0(f'sj-summer-{j+1}','','bathingsand',*c,r=6.,args=dict(fields=[dict(f,o=r2([f['o']-c])[0]) for _,f in g],shades=m_(shades),booths=m_(booths),huts=m_(huts),seed=4+j))
print('parasols',sum(f['n'][0]*f['n'][1] for _,f in fields),len(shades))
TL_=[(193,252,'postred'),(51,206,'yellow'),(-30,149,'mintpaint'),(-120,72,'postgreen')]; many('sj-slide','slidetowers',[(x,y,zs((x,y)),ang(x,y)+90,c) for x,y,c in TL_],cut=1)
many('sj-tent','peaktents',[(x,y,zs((x,y)),ang(x,y),s,c,w) for x,y,s,c,w in((106,246,5.,'cleanwhite',0),(244,266,5.,'skycloth',0),(251,266,5.,'skycloth',0),(55,226,4.,'cleanwhite',1),(-168,60,5.,'skycloth',1),(-173,55,5.,'skycloth',1),(-180,42,5.,'skycloth',1),(-101,133,4.,'cleanwhite',1),(-106,129,4.,'cleanwhite',1),(-196,18,4.,'cleanwhite',0))],cut=2)
RK=[(x,y,zs((x,y)),ang(x,y)+d,n) for x,y,d,n in((-214,-12,90,9),(-211,-17,90,8),(-226,-38,80,9),(-223,-43,85,7),(-240,-70,85,9),(20,203,20,9))]; BO=[(-205,-14,20),(-204.2,-15.6,25),(-203,-17.4,18),(-216,-32,40),(-215,-34,35),(-232,-66,15),(-231,-68,20),(-186,24,50),(-185,22,60),(-144,62,20),(-60,120,70),(-58,121.5,66)]
c=np.array([-215.,-30.]); w_=lambda A:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[round(float(v),2) for v in a[2:]]] for a in A]; P0('sj-boards','','surfracks',*c,r=6.,args=dict(racks=w_(RK),lying=w_([(x,y,zs((x,y)),a) for x,y,a in BO])))
# white water
co=LineString([p for p in front if p[1]>-385]); cq=np.array([co.interpolate(u).coords[0] for u in np.arange(0,co.length,6.)]); nq=np.gradient(cq,axis=0); nq/=np.linalg.norm(nq,axis=1)[:,None]; nq=np.c_[nq[:,1],-nq[:,0]]; cq=cq+nq*2.6; cq=cq[:-2]; nq=nq[:-2]
for k,(a,b) in enumerate(((0,len(cq)//2+1),(len(cq)//2,len(cq)))): q,m=cq[a:b],nq[a:b]; c=q.mean(0); P0(f'sj-surf-{k+1}','','swash',*c,r=6.,args=dict(lines=[dict(p=r2(q-m*2.2-c),w=1.5,z=.16,bow=1.1,len=90.,gap=26.)],seed=5+k))
# the belt of shallows with the breakers photographs 7, 9 and 21 show: small ones in the west and in front of the red parasols, calm water between
UF=lambda u:F_.interpolate(u).coords[0]; u0=F_.project(Point(-312,-360)); us=np.arange(u0,988,6.); lq=np.array([UF(u) for u in us]); ln=np.gradient(lq,axis=0); ln/=np.linalg.norm(ln,axis=1)[:,None]; ln=np.c_[ln[:,1],-ln[:,0]]; c=lq.mean(0); L_=lambda u:round(float(u-u0),1)
P0('sj-surf-belt','','surfbelt',*c,r=6.,beyond=2600,args=dict(line=r2(lq-ln*1.-c),far=34.,ends=[24.,0],step=4.,seed=8,lobes=[[L_(u),l,a,w,k] for u,l,a,w,k in((170,96,12,10,.55),(232,70,20,10,.5),(300,110,14,10,.6),(385,70,25,8,.45),(930,64,24,20,.95),(900,40,44,10,.8),(700,120,10,5,.22),(560,140,11,5,.25))]))
inner=[UF(980),UF(1000),UF(1020),(339.6,214.5),(351.,207.5),(357.4,203.),(358.8,190.),(359.6,176.),(363.2,160.),(366.,149.)]; outer=[(283.,201.),(292.,193.),(303.,184.),(307.,179.),(310.,173.),(313.,167.),(317.,158.),(324.,150.),(334.,143.),(347.,139.)]; c=np.mean(inner,0)
P0('sj-shallows','','surfbelt',*c,r=6.,beyond=1500,args=dict(line=r2(np.array(inner)-c),out=r2(np.array(outer)-c),z=.13,ends=[0,20.],step=3.,seed=4,clear=[[0.,.1],[26.,.5],[48.,.95],[200.,.9]]))
# weedy stones in the clear water by the quay, one by one from photograph 21
import meas21; TS=meas21.stones(); c=np.mean([b[:2] for b in TS],0); P0('sj-tide-stones','','tidestones',*c,r=14.,beyond=1500,args=dict(stones=[[round(float(v),2) for v in(b[0]-c[0],b[1]-c[1],*b[2:5],b[5]*.68+.15,b[6],b[7]*.3,*b[8:])] for b in TS],seed=6,high=.3))
# sand that rises out of the water to the foot of the quay
fo_=[(341.,222.),(350.,214.),(357.,207.),(360.2,203.),(361.,190.),(361.8,177.),(365.,162.),(368.,150.)]; wd=[9.,8.,7.,6.,5.5,4.5,3.,1.6]; rows=[]
for k_,(p,w_d) in enumerate(zip(fo_,wd)): a_,b_=np.array(fo_[max(k_-1,0)]),np.array(fo_[min(k_+1,len(fo_)-1)]); t=(b_-a_)/np.linalg.norm(b_-a_); m=np.array([t[1],-t[0]]); m=m if m@np.array([-1,-.4])>0 else -m; rows.append([(*(np.array(p)+m*w_d*f),z) for f,z in((1.9,-.75),(1.25,-.18),(.95,.10),(.5,.34),(0.,.62),(-.25,.66))])
c=np.array([355.,190.]); P0('sj-quay-sand','','widesand',*c,r=6.,beyond=1500,args=dict(wet=3,rows=[[[round(float(x-c[0]),2),round(float(y-c[1]),2),z] for x,y,z in r] for r in rows[::-1]]))
for a,b in((PL.length*0,PL.length*.5),(PL.length*.5,PL.length-40)): EMPTY.append(r2(np.array(substring(PL,a,b).buffer(13,cap_style=2).simplify(.5).exterior.coords)[:-1]))
EMPTY.append(r2(np.array(RC.buffer(7.5,cap_style=2).simplify(.5).exterior.coords)[:-1]))
# ---- house on piles, huts of the quay, harbour, far pier
P0('sj-cafe','','pilehouse',360.5,135.,turn=-80.,r=12.)
P0('sj-quay-stage','','harbourquay',356.,116.,r=5.,args=dict(rings=[[r2(ccw([(349,125),(351,112),(360,108),(367,113),(366,127)])-np.array([356.,116.])),1.7,[1]*5]],top='tideconcrete'))
HQ=[[(484,165),(572,201.5),(598,259),(581,264),(563,235),(548,217),(500,193),(493,186)],[(440,254),(437,274),(472,338),(466,343),(430,276),(433,252)],[(440,254),(433,252),(440,243),(494,187),(499,194)]]; c=np.array([455.,265.])
P0('sj-harbour','','harbourquay',*c,r=5.,args=dict(rings=[[r2(ccw(q)-c),2.7,[1]*len(q)] for q in HQ],rail=0))
mole=[(482,160),(530,181),(574,200),(590,228),(600,256)]; P0('sj-mole','','breakwater',540.,205.,r=5.,args=dict(line=r2(np.array(mole,float)-[540.,205.]),wide=6.,top=3.)) 
P0('sj-lights','','harbourlights',525.,268.,r=5.,args=dict(at=[[503-525,288-268,2.6,8.6,'postred'],[600-525,256-268,3.2,8.6,'cleanwhite']]))
P0('sj-pier','','pilepier',-185.,-365.,r=5.,args=dict(line=[[-37-28,10+11],[37,-10]],top=3.2))
GRASS=[]; PAVED=[]; CLEAR=[]; LAY=[[pond(ISLE.buffer(4.).intersection(Box(440,0,520,230))),.2,20.]]
VIEW=[499.,71.,20.5,438.,99.,11.]; SITE=dict(pinetone=.78,meadow=True,turf=.66,floors=[[q,round(z-Z0,2),w] for q,z,w in LAY],dist=1000,tuck=True,pine=.93,lay=LAY,plant=PLANT,grass=GRASS,paved=PAVED,clear=CLEAR)
