# ---- the headland with its pavilion
IC=np.array([425.,150.]); i_=lambda q:r2(np.asarray(q,float)-IC); PV=np.array([447.,94.]); TL=8.45
wallL=[(434.5,137),(431.5,128),(431,120),(433.5,106),(438.5,97.5),*[tuple(PV+6.5*np.array([math.cos(a),math.sin(a)])) for a in np.radians(np.linspace(180,360,10))],(454.6,99),(456.3,110),(457,124),(455.5,136)]
TER=Polygon(wallL+[(446,142)]); FLAT=np.array(TER.buffer(1.0).simplify(.2).exterior.coords)[:-1]
HILL=dict(c=i_([(421,166)])[0],a=[50,50,66,64],h=22.4,p=2.3,q=.95)
ROCK=[dict(c=i_([(466,79)])[0],a=[15,10],turn=40,h=10.6,p=1.7,q=.75),dict(c=i_([(483,80)])[0],a=[17,13],turn=15,h=5.6),dict(c=i_([(470,100)])[0],a=[13,15],turn=0,h=6.4),dict(c=i_([(446,55)])[0],a=[19,8.5],turn=82,h=6.6,p=2.,q=.7),dict(c=i_([(428,82)])[0],a=[10,10],turn=20,h=4.8),dict(c=i_([(392,106)])[0],a=[24,7],turn=-8,h=3.),dict(c=i_([(472,120)])[0],a=[10,16],turn=0,h=4.6)]
turf=Polygon([(412,98),(434,88),(437,100),(431,118),(431,138),(420,128),(410,112)]); path=Polygon([(360.2,205),(360.8,190),(361.6,172),(366.5,150),(367,139),(374,139),(373,151),(367,174),(366.6,206)])
t0_=i_(TER.exterior.coords[:-1])
HA=dict(ring=i_(np.array(ISLE.exterior.coords)[:-1]),hills=[HILL],flats=[[i_(FLAT),TL,12.],[i_(Polygon([(366.8,206),(367.6,174),(373.5,151),(375,139),(381,139),(379,153),(374,177),(373,205)]).exterior.coords[:-1]),1.9,5.5]],rocks=ROCK,foot=2.6,rim=8.,bare=10.,cell=1.55,rough=.45,top='brakebed',turf=[i_(turf.exterior.coords[:-1]),i_(TER.buffer(9).intersection(Box(425,70,475,142)).difference(Box(425,70,475,84)).exterior.coords[:-1]),i_([(360,206),(366,150),(376,140),(384,150),(378,176),(374,206),(378,230),(366,228)])])
P0('sj-island','죽도','headland',*IC,r=60.,args=HA)
P0('sj-island-quay','','harbourquay',362.,172.,r=6.,args=dict(rings=[[r2(ccw(path.exterior.coords)-np.array([362.,172.])),2.1,[1 if min(Point(*((np.array(a)+b)/2)).distance(LineString([(360.2,205),(360.8,190),(361.6,172),(366.5,150),(367,139)])),9)<.8 else 0 for a,b in zip(ccw(path.exterior.coords),np.roll(ccw(path.exterior.coords),-1,0))]]]))
P0('sj-pavilion','송일정','seapavilion',*PV,z=TL+.05,turn=197.,r=14.)
c=PV+[0,18]; t_=lambda q:r2(np.asarray(q,float)-c); foot_=PV+4.9*np.array([math.cos(math.radians(107)),math.sin(math.radians(107))]); walk_=[foot_,(442.6,108.5),(439.8,117.6),(437.6,125.),(436.6,132.),(435.,141.)]
P0('sj-terrace-wall','','capwall',*c,z=TL,r=6.,args=dict(line=[[round(x-c[0],2),round(y-c[1],2),0.] for x,y in wallL],gaps=[[6.,9.],[19.,22.],[71.,74.],[82.,85.]]))
P0('sj-terrace-walk','','slabwalk',*c,z=TL,r=6.,args=dict(line=[[round(float(x-c[0]),2),round(float(y-c[1]),2),0.] for x,y in walk_],w=2.3))
P0('sj-terrace-flags','','flagpaving',*c,z=TL-.03,r=6.,args=dict(rings=[t_(np.array(big(TER.buffer(-.45)).exterior.coords)[:-1])],size=1.02,gap=.10,mat='stonepanel',holes=[t_(np.array(LineString(walk_).buffer(1.35,cap_style=2).exterior.coords)[:-1]),t_(np.array(Point(*PV).buffer(3.9).exterior.coords)[:-1])]))
P0('sj-terrace-lamps','','globelamps',*c,z=TL,r=6.,args=dict(at=[[*t_([(434.6,112.)])[0],0,75],[*t_([(454.,122.)])[0],0,90]]))
P0('sj-terrace-seats','','furnish',*c,z=TL,r=6.,args=dict(benches=[[*t_([p])[0],0.,a] for p,a in (((436.2,106.5),250.),((433.,118.),265.),((454.4,106.),100.),((455.2,118.),92.),((434.,128.),290.),((454.8,130.),85.))]))
# broken granite wherever the headland shows bare rock, big blocks on the outcrops and smaller ones along the rim
import surfbeach
from scipy.spatial import cKDTree
r8=np.random.default_rng(11); ha={k:v for k,v in HA.items() if k!='ring'}; xy=r8.uniform([335,20],[520,262],(26000,2)); q_=xy-IC; zk_,rk_,lv_=[a[0] for a in surfbeach.knoll(q_[None,:,0],q_[None,:,1],surfbeach._dist(HA['ring'],q_[None,:,0],q_[None,:,1]),**ha)]
ok=(rk_>.5)&(lv_<.5)&(zk_>-.9)&np.array([not TER.buffer(1.2).contains(Point(*p)) and not path.buffer(2.).contains(Point(*p)) and not (p[0]<372 and p[1]>128) for p in xy]); xy,zk_=xy[ok],zk_[ok]; K=[]
for lo,hi,share in((3.2,5.,.26),(1.9,3.2,.62),(1.,1.9,1.)):
    for (x,y),z in zip(xy,zk_):
        south=y<118; w=r8.uniform(lo,hi)
        if r8.random()>share*(1. if south else .55) or (lo>3 and z<1.6) or len(K)>1300: continue
        if K:
            a=np.array(K); dd=np.hypot(a[:,0]-x,a[:,1]-y)
            if (dd<(a[:,3]+w)*.33).any(): continue
        h=w*r8.uniform(.26,.46); K.append((x,y,z+h*.12,w,w*r8.uniform(.5,.85),h,(38 if r8.random()<.7 else 128)+r8.normal(0,14),r8.uniform(4,20)))
K+=[(464.6,78.2,9.9,5.2,3.6,1.5,20,8),(468.,80.5,9.3,5.,4.,1.5,70,6),(462.3,76.4,11.0,3.7,2.6,1.1,15,5)]; print('blocks of rock',len(K))
many('sj-rocks','brokenrock',K,cut=5,r=6.,mats=['buffcrag','buffcrag','crag','buffcrag'])
WET=[]   # dark blocks awash round the point and along the quay
cl=LineString(np.array(ISLE.exterior.coords)[2:25])
for u in np.arange(0,cl.length,2.7):
    p,_=off_(cl,u,0.); q,_=off_(cl,u,1.); n=q-p; n=n if ISLE.contains(Point(*(p-n*2))) else -n
    for d,lo,hi,z in((1.,1.2,2.8,-.5),(4.,.8,2.,-.5)):
        if r8.random()<(.8 if d<2 else .45): s=r8.uniform(lo,hi); WET.append((*(p+n*(d+r8.uniform(-1,1))),z+.35,s*1.2,s,s*.38,r8.uniform(0,360),r8.uniform(3,14)))
many('sj-wet','brokenrock',WET,cut=3,r=6.,mats=['basalt','basalt','lavastone','basalt'])
# pines of the knoll: none on the terrace, the rocky rim or the grass beside the quay path
ihill=lambda x,y:float(surfbeach.knollheight(HA,x-IC[0],y-IC[1])[0])
def wood(P,gap,n,lo,hi,seed,z):
    r=np.random.default_rng(seed); x0,y0,x1,y1=P.bounds; got=0
    for _ in range(n*60):
        if got>=n: break
        p=(r.uniform(x0,x1),r.uniform(y0,y1))
        if P.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>gap*gap for a in PINE): PINE.append((*p,z(*p)-.2,r.uniform(0,360),r.uniform(lo,hi))); got+=1
    return got
knoll=ISLE.buffer(-9).intersection(Polygon([(340,112),(446,112),(458,118),(500,118),(500,260),(340,260)])).difference(TER.buffer(3.5)).difference(unary_union([Polygon([(350,210),(366,150),(372,139),(384,139),(380,160),(377,190),(374,212)]),Polygon([(455,60),(500,60),(500,112),(461,112)]),Polygon([(380,90),(432,90),(432,112),(405,116),(380,118)])]))
print('knoll pines',wood(knoll,4.1,430,8.6,12.,3,ihill))
def groves(id,A,m,beyond=1500):
    A=sorted(A,key=lambda a:a[0]+.6*a[1])
    for k in range(m):
        g=A[len(A)*k//m:len(A)*(k+1)//m]; c=np.mean([a[:2] for a in g],0); P0(f'{id}-{k+1}','','pinegrove',*c,r=8.,beyond=beyond,args=dict(at=[[round(a[0]-c[0],2),round(a[1]-c[1],2),*[round(float(v),2) for v in a[2:]]] for a in g],seed=3))
US=[]; r6=np.random.default_rng(6); uz=knoll.buffer(2.5).difference(TER.buffer(2.2))
for _ in range(9000):
    p=(r6.uniform(360,500),r6.uniform(95,260))
    if len(US)>=420: break
    if uz.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>6.5 for a in US) and (uz.exterior.distance(Point(p))<9 if uz.geom_type=='Polygon' else True) or (TER.distance(Point(p))<16 and p[1]>134 and uz.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>5 for a in US)): w=r6.uniform(1.8,3.6); US.append((*p,ihill(*p)-.15,r6.uniform(0,360),w,w*r6.uniform(.55,.85)))
bank=TER.buffer(8.).difference(TER.buffer(1.6)).intersection(Box(420,86,480,145)); k_=0
for _ in range(5000):
    p=(r6.uniform(420,480),r6.uniform(86,145))
    if k_>=70: break
    if bank.contains(Point(p)) and all((p[0]-a[0])**2+(p[1]-a[1])**2>4 for a in US): w=r6.uniform(1.2,2.6); US.append((*p,ihill(*p)-.15,r6.uniform(0,360),w,w*r6.uniform(.4,.65))); k_+=1
many('sj-shrubs','undergrowth',US,cut=4,mats=['boxsprig','blackpine']); print('shrubs',len(US))
groves('sj-knoll',PINE,7); PINE_I=PINE; PINE=[]
EMPTY.append(r2(np.array(ISLE.buffer(3).simplify(1.).exterior.coords)[:-1]))
