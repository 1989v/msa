"""region and site files of the wetland of Upo: python up.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.']
import land; from shapely.geometry import Polygon,Point,LineString,MultiPoint; from shapely.ops import unary_union; import shapely
SID='tour-126737'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; R_=1100; A_=lambda q:np.asarray(q,float); r2=lambda q,n=1:[[round(float(v),n) for v in p] for p in q]; rg=np.random.default_rng(7)
way=lambda k:A_(next(p['line'] for p in SS['paths'] if p.get('osm')=='way/'+k)).reshape(-1,2)*[1,-1]; area=lambda k:A_(next(a['ring'] for a in SS['areas'] if a.get('osm')==k)).reshape(-1,2)*[1,-1]
hz=land.Relief(o['lat'],o['lon'],R_,hill=True); FL=[]
for d_,z_ in((20,.08),(32,4.2),(44,8.5),(56,13.),(68,18.)): FL.append([r2(LineString([(-1092,240),(-1095,150),(-1092,60),(-1080,0),(-1080,-50),(-1060,-85),(-1045,-120),(-1055,-165),(-1068,-205),(-1060,-240),(-1060,-300)]).buffer(d_).simplify(1).exterior.coords[:-1]),z_,6.]); hz.strand(FL[-1][0],z=z_,reach=6.)
N_=int(2*R_/12)+1; ax=np.linspace(-R_,R_,N_); X,Y=np.meshgrid(ax,ax,indexing='ij'); Z0=hz.at(X,Y)
pieces_=lambda p:[q for q in getattr(p,'geoms',[p]) if q.geom_type=='Polygon' and q.area>30]; ring_=lambda p:r2(p.simplify(.6).exterior.coords[:-1])
def smooth(q,s=7.,it=2,closed=True):
    """a line read off at points, rounded at its corners"""
    q=A_(q)
    for _ in range(it):
        n=np.roll(q,-1,0) if closed else q[1:]; p=q if closed else q[:-1]; r=np.empty((2*len(p),2)); r[::2]=p*.75+n*.25; r[1::2]=p*.25+n*.75; q=r if closed else np.r_[q[:1],r,q[-1:]]
    return q
poly=lambda q:Polygon(smooth(q)).buffer(0)
# ---------------------------------------------------------------- shore lines, read by eye off the satellite views (up/sat)
BANK_S=[(-905,-45),(-850,-35),(-800,-2),(-750,32),(-700,70),(-650,98),(-600,124),(-550,160),(-500,192),(-450,228),(-400,260),(-350,293),(-300,328),(-250,362),(-200,394),(-150,446),(-100,530),(-50,594),(-20,634),(0,676),(50,745),(100,798),(150,833),(200,850),(250,857),(300,855),(400,846),(500,840),(600,834),(700,824),(770,812)]
BANK_N=[(820,872),(700,872),(600,870),(500,870),(400,880),(300,886),(250,888),(200,893),(150,884),(100,852),(50,794),(0,712),(-50,640),(-100,568),(-150,490),(-200,424),(-250,392),(-300,354),(-350,322),(-400,292),(-450,266),(-500,236),(-560,210),(-610,186),(-650,160),(-700,132),(-750,112),(-800,72),(-850,46),(-880,26),(-915,8)]
EAST=[(790,806),(720,800),(668,792),(646,760),(652,722),(640,690),(606,676),(580,656),(568,612),(570,566),(588,508),(600,444),(618,402),(640,378),(652,352),(668,322),(652,262),(642,206),(622,152),(600,100),(570,54),(548,0),(526,-50),(502,-100),(486,-150)]
SOUTH=[(478,-164),(440,-190),(400,-210),(370,-234),(330,-265),(300,-280),(282,-274),(270,-246),(250,-220),(210,-196),(160,-180),(120,-160),(80,-150),(50,-164),(20,-190),(0,-205),(-30,-212),(-80,-205),(-130,-215),(-190,-230),(-240,-260),(-290,-310),(-330,-350),(-390,-385),(-430,-420),(-490,-455),(-540,-490),(-590,-507),(-640,-527),(-680,-558),(-720,-574),(-770,-580),(-808,-566),(-834,-540),(-836,-508),(-826,-470),(-816,-430),(-808,-394),(-796,-372),(-768,-352),(-796,-334),(-820,-318),(-836,-280),(-850,-230),(-862,-180),(-872,-130),(-882,-90),(-895,-60)]
LAKE=poly(BANK_S+EAST+SOUTH); BANK=poly(BANK_S+BANK_N)
NORTH=[(-905,6),(-945,-2),(-970,20),(-984,60),(-972,92),(-986,112),(-1012,142),(-1048,186),(-1084,232),(-1090,268),(-1000,266),(-900,268),(-822,274),(-812,240),(-806,206),(-790,194),(-770,214),(-730,230),(-700,270),(-670,320),(-640,345),(-590,380),(-540,405),(-500,440),(-470,448),(-400,452),(-340,470),(-300,495),(-270,535),(-240,590),(-220,640),(-205,670),(-170,700),(-130,735),(-100,780),(-88,830),(-78,870),(-58,900),(-52,950),(-34,980),(40,988),(130,998),(250,1000),(298,972),(330,966),(400,994),(440,1004),(478,968),(498,932),(530,908),(592,904),(618,930),(640,962),(676,1020),(704,1062),(724,1054),(690,1000),(672,950),(668,905),(640,878)]
ARM=poly(NORTH+BANK_N[2:]).difference(BANK); MOK=Polygon(area('way/37220149')).buffer(0).intersection(shapely.box(-1094,300,1094,1094))
MOKI=poly([(-970,750),(-940,756),(-914,722),(-895,680),(-884,640),(-880,600),(-890,568),(-920,540),(-950,508),(-958,490),(-960,458),(-1010,457),(-1016,488),(-1000,520),(-960,548),(-938,580),(-934,604),(-972,566),(-1016,540),(-1034,500),(-1034,440),(-1050,424),(-1070,450),(-1066,500),(-1074,560),(-1060,604),(-1000,612),(-996,690)])
ISLE=[poly(q) for q in([(454,-76),(466,-74),(486,-24),(478,-18),(466,-30)],[(-996,112),(-972,142),(-960,136),(-958,104),(-966,84),(-978,90)],[(-890,40),(-872,66),(-858,60),(-862,42),(-876,34)],[(334,900),(336,944),(360,968),(396,970),(398,906),(366,896)],[(412,872),(422,990),(446,992),(444,872)],[(458,890),(462,906),(506,906),(512,892)],[(520,930),(560,958),(604,950),(600,918),(560,916)],[(505,262),(540,284),(600,292),(640,300),(630,276),(560,262)])]
ISLE=[ISLE[i] for i in(0,1,2,3,4,5,6)]
STREAM=[(-1084,236),(-1090,150),(-1087,60),(-1077,5),(-1079,-28),(-1076,-54),(-1061,-78),(-1045,-98),(-1039,-124),(-1050,-160),(-1068,-200),(-1060,-226),(-1020,-238),(-985,-255),(-965,-290),(-955,-330),(-945,-370),(-929,-410),(-925,-440),(-940,-465),(-980,-478),(-1030,-492),(-1055,-512),(-1066,-550),(-1082,-590),(-1099,-616)]
ST=LineString(smooth(STREAM,it=3,closed=False)).buffer(6.5); ARCH=LineString(smooth([(-1099,-738),(-1062,-766),(-1042,-808),(-1050,-848),(-1099,-852)],it=3,closed=False)).buffer(7)
PONDS=[poly(q) for q in([(706,426),(700,470),(716,500),(752,512),(764,480),(748,440),(728,424)],[(806,604),(840,626),(880,640),(930,636),(950,606),(930,584),(870,576),(820,582)],[(824,792),(850,800),(890,770),(930,722),(946,690),(930,676),(890,690),(862,720),(836,760)],[(960,566),(1010,572),(1090,552),(1090,540),(1010,552),(960,548)])]
LEVEE=A_([(1099,492),(1060,517),(1010,532),(960,536),(905,522),(862,498),(828,460),(800,416),(770,358),(738,288),(700,208),(662,130),(622,50),(584,-32),(546,-104),(516,-172)])
WATER=unary_union([LAKE,ARM,MOK,ST,ARCH]+PONDS).difference(unary_union(ISLE+[MOKI])); SQ=shapely.box(-1097,-1097,1097,1097)
# ---------------------------------------------------------------- heights: the water lies at zero
LV=LineString(LEVEE); EASTLAND=Polygon(EAST+[(500,-172)]+LEVEE[::-1].tolist()+[(1099,700),(1099,900),(960,1000),(820,872)]).buffer(0); FIELD=Polygon(LEVEE.tolist()+[(560,-180),(640,-120),(700,-100),(860,-60),(1099,-240)]).buffer(0)
CAUSE=LineString([(-1099,306),(-818,304)]); MEADOW=Polygon([(-1099,262),(-1092,262),(-985,110),(-970,10),(-905,0),(-895,-60),(-850,-230),(-800,-370),(-815,-430),(-834,-540),(-850,-590),(-990,-640),(-1040,-700),(-1099,-720)]).buffer(0)
cells=np.argwhere(Z0<2.5); FLAT=unary_union([shapely.box(ax[i]-8,ax[j]-8,ax[i]+8,ax[j]+8) for i,j in cells]).buffer(9).buffer(-15).buffer(6).simplify(1.5); MEADOW=MEADOW.intersection(FLAT.union(ST.buffer(11))).buffer(-4).buffer(8).buffer(-4); EASTLAND=EASTLAND.intersection(FLAT.union(WATER.buffer(12))).buffer(-4).buffer(8).buffer(-4)
def past(p,dx): return p.union(shapely.affinity.translate(p,dx,0).intersection(shapely.box(1090,-1100,1180,1100) if dx>0 else shapely.box(-1180,-1100,-1090,1100))).buffer(.5)
import shapely.affinity
for p_,z_,dx in((MEADOW,.45,-45),(EASTLAND,.45,45),(ST.union(ARCH).buffer(6),-.32,-45),(PONDS[3].buffer(7),-.32,45)):
    for q in pieces_(past(p_,dx)): FL.append([ring_(q),z_,3.]); hz.strand(FL[-1][0],z=z_,reach=3.)
Z0=hz.at(X,Y)
P={}; pts=shapely.points(X,Y); wd=shapely.distance(WATER,pts); wi=np.where(wd==0,shapely.distance(WATER.boundary,pts),0); Z=Z0.copy()
flatland=shapely.contains(unary_union([EASTLAND,MEADOW,BANK,FIELD]+ISLE+[MOKI]),pts); ld=shapely.distance(LV,pts)
flatland=flatland|(shapely.distance(FLAT,pts)<2); Z=np.where(flatland,np.clip(Z0,.34,.50),Z); Z=np.where(shapely.contains(FIELD,pts),.95,Z); Z=np.where(ld<24,np.minimum(Z,.7),Z)
Z=np.where((wd>0)&(wd<13),np.minimum(np.maximum(Z,.34),.34+wd*.16),Z); Z=np.where((wd>=13)&(wd<60),np.maximum(Z,.42),Z); sd=shapely.distance(unary_union([ST,ARCH]+PONDS),pts); Z=np.where(sd<5.2,-.22,Z); Z=np.where(wd==0,np.where(wi>9,-.30,-.20),Z)
cd=shapely.distance(CAUSE,pts); Z=np.where((cd<9)&(wd>0),2.6,np.where((cd<16)&(wd>0),1.3,Z))
DECK=(102.4,-247.8); DT=49.; hd=np.hypot(X-DECK[0],Y-DECK[1]); DZ=float(hz.at(*DECK)); Z=np.where(hd<13,DZ,Z); HALL=Polygon([(322,-660),(378,-660),(378,-703),(352,-703),(352,-706),(318,-706)]); GZ=23.9; hh_=shapely.distance(HALL,pts); Z=np.where(np.hypot(X-20,Y+217)<14,np.where(wd>0,.60,Z),Z); Z=np.where(hh_<10,GZ,Z)
Z=np.where(np.maximum(abs(X),abs(Y))>R_-1,Z0,Z)   # the land beyond meets the surface model at the edge of the square, and its strip must not show over the ground inside
# the viewer draws the strip under the edge as falling a hand's breadth from the height of the edge, so the ground may fall no faster there
th=np.radians(np.linspace(-180,180,241)); rq=R_/np.maximum(abs(np.sin(th)),abs(np.cos(th))); ex_,ey_=rq*np.sin(th),rq*np.cos(th); ez=hz.at(ex_,ey_)
def edge(mask,along): k=np.argsort(along[mask]); return np.interp(ax,along[mask][k],ez[mask][k])+.10
for side,e_ in((0,edge(ex_<-R_+.5,ey_)),(-1,edge(ex_>R_-.5,ey_))): d_=1 if side==0 else -1; Z[side+d_]=np.maximum(Z[side+d_],e_-.16); Z[side+2*d_]=np.maximum(Z[side+2*d_],e_-.34)
for side,e_ in((0,edge(ey_<-R_+.5,ex_)),(-1,edge(ey_>R_-.5,ex_))): d_=1 if side==0 else -1; Z[:,side+d_]=np.maximum(Z[:,side+d_],e_-.16); Z[:,side+2*d_]=np.maximum(Z[:,side+2*d_],e_-.34)
hz.drawn=(ax,Z); H_=lambda x,y:float(hz.at(float(x),float(y))); H0=lambda x,y:max(0.,H_(x,y))
PINS=[[round(float(a),2),round(float(b),2),round(float(z),2)] for a,b,z,w in zip(X.ravel(),Y.ravel(),Z.ravel(),Z0.ravel()) if abs(z-w)>.02]
# ---------------------------------------------------------------- works
TRK=way('725080327'); track=LineString(TRK)
works=[]; ring=lambda p:r2(p.simplify(.35).exterior.coords[:-1])
def W(id,name,make,at,z=0.,turn=-90.,r=10.,clear=False,keep=1,**k): works.append(dict(id='upo-'+id,name=name,make=make,at=r2([at],2)[0],z=round(float(z),2),turn=round(float(turn),1),r=round(float(r)),clear=clear,keep=keep,args=k.pop('args',{}),**k))
def zone(id,make,pts_,args,**k):
    """a piece that lies in the coordinates of the site, hung at its own middle"""
    q=A_(pts_); c=np.round((q.min(0)+q.max(0))/2); W(id,'',make,c,r=np.hypot(*(q.max(0)-q.min(0)))/2+5,args=args(c),**k)
def rows(G,c): return r2(A_(G.simplify(.4).exterior.coords[:-1])-c)
inq=lambda p:p.intersection(SQ)
def pieces(p): return [q for q in getattr(p,'geoms',[p]) if q.geom_type=='Polygon' and q.area>30]
lands=ISLE+[MOKI]
for id,waters,lab in(('lake',[(LAKE.difference(BANK),0)],(-250,0,.4)),('arm',[(ARM.difference(CAUSE.buffer(14)),1),(ST.difference(ARM.buffer(1)),-1,.03)],None),('ponds',[(MOK,1),(ARCH,-1)]+[(p,1) for p in PONDS],None)):
    L=[(q,*a) for w,*a in waters for q in pieces(inq(w))]; zone(id,'weedlake',np.concatenate([A_(q[0].exterior.coords) for q in L]),lambda c:dict(waters=[[rows(q,c),*a] for q,*a in L],land=[rows(q,c) for q in lands if any(q.intersects(w[0]) for w in L)],**(dict(label=[lab[0]-c[0],lab[1]-c[1],lab[2]]) if lab else {})),beyond=60)
def split(p,n,axis=0):
    b=p.bounds; e=np.linspace(b[axis],b[axis+2],n+1); return [p.intersection(shapely.box(u,-2000,v,2000) if axis==0 else shapely.box(-2000,u,2000,v)) for u,v in zip(e[:-1],e[1:])]
path=lambda q,w:[r2(q),w]; TR=way('1063111016'); OLD=[(-1053,-104,40,1.,0),(-1031,-112,200,.95,1),(-1045,-150,120,.95,0),(-1067,-87,300,.85,1)]; cutM=unary_union([ST.buffer(.3),LineString(TR).buffer(2.2),LineString(way('1063111017')).buffer(1.9),LineString([(-1092,-56.5),(-1086,-54),(-1078,-50),(-1068,-47)]).buffer(1.9),LineString(way('751425289')).buffer(3.0)]+[Point(q[:2]).buffer(2.2) for q in OLD])
DENSE=[(-1046,-118,26),(-1076,-52,18),(-838,-60,0)]; DENSE=[q for q in DENSE if q[2]>0]
def growth(id,P_,z,h,rough,n,axis,seed,label=None,cell=15.):
    """reed in tall patches, sedge and grass between them"""
    for i,p in enumerate(split(P_,n,axis)):
        if p.is_empty: continue
        b=p.bounds; beds=[]; r=np.random.default_rng(seed+i); m=max(1,int(p.area/2600)); C=np.c_[r.uniform(b[0],b[2],m*3),r.uniform(b[1],b[3],m*3)]; C=C[shapely.contains_xy(p,*C.T)][:m]; tall=[Point(c).buffer(r.uniform(9,26)) for c in C]; tl=unary_union([shapely.affinity.scale(t,r.uniform(.7,1.6),r.uniform(.6,1.1)) for t in tall]).intersection(p.buffer(-1)) if len(C) else Polygon()
        beds=[(q,pieces(tl.intersection(q).simplify(.6))) for q in pieces(p.simplify(.4)) if q.area>60]
        zone(f'{id}{i}','sedges',np.concatenate([A_(q.exterior.coords) for q,_ in beds]),lambda c:dict(beds=[[[r2(A_(w.coords[:-1])-c) for w in(q.exterior,*q.interiors)],z,*h,[rows(t,c) for t in T_]] for q,T_ in beds],seed=seed+i,cell=cell,dense=[[round(q[0]-c[0],1),round(q[1]-c[1],1),q[2]] for q in DENSE if p.distance(Point(q[:2]))<q[2]],**(dict(label=[[label[0],label[1]-c[0],label[2]-c[1],label[3]]]) if label and i==label[4] else {})),beyond=40)
import shapely.affinity
growth('bank',inq(BANK),.42,(.75,1.75),.30,5,0,100,('reedbank',-420,268,2.4,1))
growth('meadow',shapely.box(-1099.4,-1099,1099,1099).intersection(MEADOW.difference(cutM).difference(WATER).buffer(-.5)),.55,(.62,1.6),.28,4,1,140,None,18.)
growth('marsh',inq(EASTLAND.difference(WATER).difference(LV.buffer(19)).buffer(-.5)),.55,(.72,1.75),.30,4,1,180,None,18.)
q_=np.random.default_rng(41); so=LineString(SOUTH); RB=unary_union([so.interpolate(float(v)).buffer(float(q_.uniform(9,26))) for v in np.sort(q_.uniform(330,so.length,34))]); SH=LAKE.buffer(7).difference(LAKE.buffer(-5)).intersection(RB).difference(unary_union([MEADOW,BANK,track.buffer(2.6)])).buffer(-.6).buffer(.6)
growth('reeds',SH,.05,(1.1,1.85),.25,3,0,260,None,9.)
growth('mokpo',unary_union([MOKI]+ISLE),.35,(.8,1.9),.25,3,0,220)
LN=LEVEE[::1]; c=np.round((LN.min(0)+LN.max(0))/2); W('dyke','','lakedyke',c,r=440,beyond=60,args=dict(line=r2(LN-c)))
# willows: [x, y] read off the winter view, the rest scattered over the marsh
def spread(P_,n,gap,seed,h=(4.5,8.),near=None):
    r=np.random.default_rng(seed); b=P_.bounds; out=[]
    for _ in range(n*80):
        p=(r.uniform(b[0],b[2]),r.uniform(b[1],b[3])); k=r.uniform(*h)
        if shapely.contains_xy(P_,*p) and all(np.hypot(p[0]-q[0],p[1]-q[1])>gap*(q[3]+k)/12 for q in out): out.append((*p,H0(*p),k,k*r.uniform(1.25,1.65)))
        if len(out)>=n: break
    return out
TRK_=0; land_=unary_union([BANK,MEADOW,EASTLAND]+ISLE).difference(WATER.buffer(1)).difference(LV.buffer(21)).intersection(shapely.box(-1097,-1090,1090,1090)); nearw=lambda d:WATER.buffer(d)
G={}
G['bank']=spread(BANK.intersection(shapely.box(-905,-60,-690,200)),58,8.,1,(5.5,10.))+spread(BANK.intersection(shapely.box(-690,0,-560,260)),9,11.,2,(5.,8.))+spread(BANK.intersection(shapely.box(-560,100,40,760)),13,30.,3,(3.,6.5))+spread(BANK.intersection(shapely.box(40,700,830,900)),44,12.,4,(4.5,8.))
G['west']=spread(land_.intersection(MEADOW).intersection(LAKE.buffer(38)),100,8.,5,(5.,10.5))+spread(land_.intersection(MEADOW).intersection(ST.buffer(22)).difference(ST.buffer(3)),44,10.,6,(4.5,8.5))+spread(land_.intersection(MEADOW).intersection(shapely.box(-1095,-720,-880,-420)),26,13.,7,(4.,7.5))
ne=EASTLAND.intersection(land_); G['east']=spread(ne.intersection(shapely.box(560,540,700,700)),22,9.,8,(5.,8.5))+spread(ne.intersection(shapely.box(660,660,830,810)),24,9.,9,(5.,8.5))+spread(ne.intersection(LV.buffer(70)).intersection(shapely.box(600,300,1100,640)),34,10.,10,(4.5,8.))+spread(ne,54,15.,11,(4.,8.))
G['north']=spread(unary_union(ISLE[3:]),12,10.,12,(4.,7.))+spread(LineString([(330,985),(440,1014),(520,960),(600,930)]).buffer(22).difference(WATER.buffer(1)),10,12.,13,(4.5,7.5))
G['dyke']=[]; rd=np.random.default_rng(15)   # bushes stand along both sides of the walk
for v in np.arange(0,LV.length,3.1):
    for sd in(1,-1):
        if rd.random()<.14: continue
        u=v+rd.uniform(-1.2,1.2); d_=rd.uniform(4.4,7.6); p0,p1=A_(LV.interpolate(u).coords[0]),A_(LV.interpolate(u+1).coords[0]); t_=p1-p0; t_=t_/max(np.hypot(*t_),1e-6); q=p0+A_([-t_[1],t_[0]])*sd*d_; h_=rd.uniform(1.5,3.3)
        if -180<q[1]<620 and q[0]<1090: G['dyke'].append((float(q[0]),float(q[1]),5.7-(d_-2.6)/2.15-.15,h_,h_*rd.uniform(1.25,1.65)))
G['shore']=spread(LAKE.buffer(13).difference(WATER.buffer(1.5)).intersection(Polygon([(480,-140),(480,-300),(-850,-700),(-850,-560),(-500,-440),(0,-190)])),46,9.,14,(4.,7.5))
G['hide']=[(x,y,H0(x,y),h,w) for x,y,h,w in((-472,-455,8.5,6.5),(-458,-452,9.,7.),(-476,-447,7.5,6.),(-455,-443,8.,6.5),(-470,-463,9.5,8.),(-448,-449,7.,6.),(-483,-458,8.,7.))]
def near(a,b,lim): return [[round(float(v),1) for v in(x-a,y-b,z)]+[round(float(h),1),round(float(w),1)] for x,y,z,h,w in lim]
for k,L in G.items():
    n=max(1,round(len(L)/(130 if k=='dyke' else 48))); L=sorted(L,key=lambda q:q[1] if k in('west','east') else q[0]); m=int(np.ceil(len(L)/n))
    for i in range(n):
        Q=L[i*m:(i+1)*m]; c=np.round((A_(Q)[:,:2].min(0)+A_(Q)[:,:2].max(0))/2); W(f'willow-{k}{i}','','kingwillows',c,r=np.hypot(*np.ptp(A_(Q)[:,:2],axis=0))/2+6,beyond=40,args=dict(at=near(*c,Q),seed=4))
c=(-1040,-120); W('oldwillow','','oldwillows',c,r=45,args=dict(at=[[x-c[0],y-c[1],-.1,t,s,f] for x,y,t,s,f in OLD],label=[OLD[0][0]-c[0],OLD[0][1]-c[1],5.5]))
MB=[(104,977,13,3.6,.62,168),(80,961,19,6.,1.25,204),(62,908,46,7.,.62,12),(140,896,58,9.,.55,-6),(20,930,30,6.,.6,30),(-20,900,26,5.,.5,70)]; c=(60,930); W('mudbanks','','mudbanks',c,r=90,args=dict(at=[[x-c[0],y-c[1],*k] for x,y,*k in MB]))
W('ecohall','우포늪생태관','ecohall',(337.85,-684.35),z=GZ+.4,r=44,clear=True,keep=8,args=dict(pond=[[-15.5,-9.6],[-11,-7.9],[-4,-8.4],[.3,-9.4],[.5,-16.8],[-3.5,-18.6],[-9.5,-18.2],[-14.6,-15.6]]))
def at_hall(q): return shapely.affinity.translate(Polygon(q),337.85,-684.35)
HP=at_hall([(-15.5,-9.6),(-11,-7.9),(-4,-8.4),(.3,-9.4),(.5,-16.8),(-3.5,-18.6),(-9.5,-18.2),(-14.6,-15.6)]); HR=at_hall([(4.3,-3.6),(13.6,-2.4),(14.2,-9),(12.6,-16.8),(4.3,-18.4)])
growth('hallreed',unary_union([HP.buffer(3.4).intersection(at_hall([(-22,-7.2),(.6,-7.2),(.6,-24),(-22,-24)])).difference(HP),HR]),GZ+.02,(.30,1.0),.10,1,0,430,None,6.)
# ---------------------------------------------------------------- things along the way
W('deck','제1전망대','hilldeck',DECK,z=DZ,turn=DT,r=8,clear=True,keep=9)
SOM=(96,968); W('punts','','punts',SOM,r=14,args=dict(at=[[0,0,-.02,18,5.6],[5.2,2.6,-.02,122,4.6],[8.6,3.4,-.02,112,4.6],[13.4,1.4,-.02,76,4.8],[-16,14,.5,80,5.],[-18.4,14.2,.5,84,5.]],label=[3,0,.7]))
W('punts2','','punts',(-34,-196),r=8,args=dict(at=[[0,0,-.02,160,5.2],[7,-3,-.02,172,5.]]))
HIDE=(-466,-446); W('hide','','birdhide',HIDE,z=.0,turn=124,r=8,clear=True,keep=6,args=dict(z=1.15,foot=H0(-470,-455)*.9)); growth('hidegrass',Point(-463,-456).buffer(27).difference(unary_union([WATER.buffer(1.2),LineString([(-466,-446),(-470.5,-452.6),(-478,-470)]).buffer(1.5),track.buffer(2.4)])),.50,(.15,.55),.08,1,1,410,None,7.)
W('stones','','stonecrossing',(-1077,-50),r=10,beyond=30,args=dict(a=[-4.9,-2.0],b=[6.6,2.2],label=[0,0,.5]))
STN=(20,-214); W('stone','우포늪 표지석','lakestone',STN,z=.62,turn=-97,r=9,clear=True,keep=4,args=dict(pad=8.))
def offset(l,d,every=4.): l=LineString(l); l=l.parallel_offset(abs(d),'left' if d>0 else 'right'); l=max(getattr(l,'geoms',[l]),key=lambda q:q.length); return A_([l.interpolate(v).coords[0] for v in np.arange(0,l.length,every)])
def rope(id,l,c,zf=H0,benches=()): W(id,'','whiteropes',c,r=np.hypot(*np.ptp(np.concatenate(l) if isinstance(l,list) else A_(l)[:,:2],axis=0))/2+6,beyond=10,args=dict(every=1.2,rows=[[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(float(zf(x,y)),2)] for x,y in l_] for l_ in(l if isinstance(l,list) else [l])],benches=[[round(float(x-c[0]),2),round(float(y-c[1]),2),round(float(zf(x,y)),2),t] for x,y,t in benches]))
on=lambda a,b:A_([p for p in TRK if a<=p[0]<=b]); T1=on(-140,140); 
for i,s in enumerate((2.6,-2.6)): q=offset(T1,s); q=[q] if i==0 else [v for v in(q[np.arange(len(q))<np.argmin(np.hypot(*(q-STN).T))-3],q[np.arange(len(q))>np.argmin(np.hypot(*(q-STN).T))+4]) if len(v)>1]; c=np.round(q[0].mean(0)); rope(f'rope{i}',q,c,benches=[(33.,-217.2,4.),(35.,-217.4,8.)] if i==0 else ())
for i,s in enumerate((2.3,-2.3)): q=offset(LEVEE,s); q=q[(q[:,1]>-160)&(q[:,1]<330)]; c=np.round(q.mean(0)); rope(f'rope{i+2}',q,c,zf=lambda x,y:5.72,benches=[(*(q[20]*.5+q[21]*.5),62.)] if i==0 else ())
BL=[]
for cx,cy,n,sp,k in((-150,420,0,40,0),(-320,-120,46,34,0),(160,320,40,40,0),(-700,-120,10,30,1),(-420,330,7,24,1)):
    r=np.random.default_rng(abs(int(cx))); BL+=[(cx+r.normal()*sp,cy+r.normal()*sp*.45,0.,r.uniform(0,360),k) for _ in range(n)]
c=(-200,60); W('birds','','waterbirds',c,r=420,args=dict(at=[[round(x-c[0],1),round(y-c[1],1),.0,round(t),k] for x,y,z,t,k in BL]))
FP=[[(x,y) for x,y in q] for q in([(740,200),(1097,275),(1097,470),(1010,505),(930,500),(880,470),(830,390)],[(600,-90),(660,-96),(880,-50),(1097,0),(1097,262),(735,188),(700,120)],[(880,-62),(900,-130),(1097,-225),(1097,-12)])]; c=(860,140); W('fields','','paddies',c,r=330,beyond=40,z=.97,args=dict(blocks=[r2(A_(q)-c) for q in FP],turn=12.,size=[30.,92.]))
if os.environ.get('ROCKS'):
    for i,m in enumerate(('karst','tuff','reefrock','searock','scoria','rosestone')): W(f'rock{i}','','lakestone',(12+3.2*i,-219),z=.66,turn=-97,r=5,clear=True,keep=4,args=dict(mat=m))
# ---------------------------------------------------------------- files
SKIP=['way/387384630','way/387384631','way/725080330','way/1217653615','way/1216386800','way/1007229073']
wood=[r2(Polygon(area(k)).buffer(0).simplify(2).exterior.coords[:-1]) for k in ()]; NWH=unary_union([Polygon(area('relation/9679507')).buffer(0).buffer(30)]+[shapely.box(ax[i]-7,ax[j]-7,ax[i]+7,ax[j]+7) for i,j in np.argwhere(Z0>2.6) if -840<X[i,j]<40 and 150<Y[i,j]<1000]).difference(unary_union([WATER.buffer(5),BANK,CAUSE.buffer(8)])); wood=[ring(q) for q in pieces(inq(NWH)) if q.area>400]
wc=[(i,j) for i,j in np.argwhere(Z0>3.2) if X[i,j]<-905 or (X[i,j]<-700 and Y[i,j]<-610)]; WEST=unary_union([shapely.box(ax[i]-7,ax[j]-7,ax[i]+7,ax[j]+7) for i,j in wc]).intersection(shapely.box(-1098,-1098,1098,1098)).difference(unary_union([WATER.buffer(4),MEADOW,CAUSE.buffer(8)])).buffer(-3); wood+=[ring(q) for q in pieces(WEST) if q.area>400]
trees=[]
MARSH=unary_union([LAKE,ARM,BANK,MEADOW,EASTLAND,MOK,MOKI,FIELD,LV.buffer(24)]); HEX=[]
for j,y in enumerate(np.arange(-1100,1101,48)):
    for x in np.arange(-1100+(j%2)*28,1129,56):
        if MARSH.buffer(-10).intersects(Point(x,y).buffer(33)): HEX.append([float(x),float(y),33 if MARSH.contains(Point(x,y).buffer(33)) else round(max(12.,33-(33-shapely.distance(MARSH.boundary,Point(x,y)))*.9 if MARSH.contains(Point(x,y)) else 12.),1)])
shoreband=LAKE.union(ARM).buffer(20).union(MOK.buffer(18)).difference(unary_union([WATER.buffer(1.),BANK,MEADOW,EASTLAND,track.buffer(4.5),Point(20,-216).buffer(9)]))
SCR=[[ring(q),int(q.area/14),.22,'broadleaved',3.] for q in pieces(inq(LAKE.union(ARM).union(MOK).buffer(24).difference(WATER.buffer(2.5)).difference(unary_union([BANK,MEADOW,EASTLAND,track.buffer(3.2)]+ISLE)))) if q.area>200]
SCR+=[[[-738.,258.,21.],14,.30,'broadleaved',3.],[[-738.,254.,24.],110,.34,'needleleaved',3.]]+[[[round(DECK[0]+k*np.cos(a),1),round(DECK[1]+k*np.sin(a),1),10.],n,.30,l,3.] for k in(15.,27.) for a in np.radians((65,104,143)) for n,l in((4,'broadleaved'),(18,'needleleaved'))]
s=dict(main=dict(at=[-820.,-40.],r=150,h=8),hill=True,view=[-1005.,395.,112.,-925.,-60.,0.],dist=260,round=True,infill=False,fresh=True,still=True,trees=30000,pine=.80,autumn=.35,ridges='farwood',tuck=True,thick=[[-720,300,240],[-450,560,420],[100,-330,420],[-330,-470,380]],rim=16000,dirt='paths',openwater=[ring(q) for q in pieces(unary_union([LAKE,ARM]))],floors=FL,clear=HEX+[[-726,262,27]]+[[round(DECK[0]+k*np.cos(a),1),round(DECK[1]+k*np.sin(a),1),9.5] for k in(13.,25.) for a in np.radians((60,82,104,126,148))]+[[345,-686,31],[DECK[0],DECK[1],9],[HIDE[0],HIDE[1],6],[STN[0],STN[1],6]],low_suburbs=True,scrub=SCR)
open(f'sites/{SID}.json','w').write('{\n'+',\n'.join(' '+json.dumps(k)+': '+json.dumps(v,ensure_ascii=False) for k,v in s.items())+'\n}\n')
gone_=unary_union([LAKE,ARM,BANK,MEADOW,EASTLAND,MOK,MOKI,LV.buffer(24)]).intersection(shapely.box(-1099,-1099,1099,1099))
R=dict(name='우포늪',origin=dict(lat=o['lat'],lon=o['lon']),zones=[r2(Point(DECK).buffer(5).simplify(.4).exterior.coords[:-1],2)],style='sa',soil=False,face=0,pins=PINS,woods=wood,works=works,halls={},skip=SKIP,land=[ring(q) for g_ in[BANK,MEADOW.difference(unary_union([LineString(way('751425289')).buffer(2.8),LineString(way('1063111017')).buffer(1.2),LineString([(-1092,-56.5),(-1086,-54),(-1078,-50),(-1068,-47)]).buffer(1.2),LineString(TR).buffer(1.2)])),EASTLAND,FIELD]+[v for u in split(shoreband,14) for v in split(u,6,1)] for q in pieces(inq(g_).simplify(.5))])
json.dump(R,open('regions/upo.json','w'),ensure_ascii=False); print('obs2',H_(-753,282),'obs1',DZ); print(len(works),'works',len(PINS),'pins',len(json.dumps(R))//1000,'KB',{k:len(v) for k,v in G.items()})
if os.environ.get('PROBE'):
    for q in((-1028,-125),(-1025,-118),(-1022,-130),(-1030,-132)): p=Point(q); print(q,'meadow',MEADOW.contains(p),'cut',cutM.contains(p),'flat',FLAT.contains(p),'water',WATER.distance(p),H_(*q),'z0',float(Z0[np.abs(ax-q[0]).argmin(),np.abs(ax-q[1]).argmin()]))
if os.environ.get('PROBE2'):
    for q in((-1094,60),(-1094,120),(-1094,200),(-1094,240),(-1088,200)): p=Point(q); print(q,'meadow',MEADOW.contains(p),'flat',FLAT.contains(p),'water',round(WATER.distance(p),1),'H',H_(*q),'z0',round(float(Z0[np.abs(ax-q[0]).argmin(),np.abs(ax-q[1]).argmin()]),2))
    for q in((-466,-446),(-470,-452),(-460,-455),(-464,-464),(-455,-448)): print('hide',q,H_(*q))
    for k in range(0,60,6): print('front',k,[round(float(H_(95+k*dx,-245+k*dy)),1) for dx,dy in((0,1),(-.6,.8),(.6,.8))])
    print('deck',DECK,DZ)
if os.environ.get('PROBE3'):
    near_=[q for q in G['dyke'] if 640<q[0]<740 and 90<q[1]<330]; print('near shrubs',len(near_),[tuple(round(float(v),1) for v in q) for q in near_[:6]],'levee pts',[tuple(np.round(p)) for p in LEVEE if 640<p[0]<760 and 60<p[1]<330][:8]); D_=A_([(q[0],q[1]) for q in G['dyke']]); print(np.histogram(D_[:,1],8))
    l=LineString([(-1092,-56.5),(-1086,-54),(-1078,-50),(-1068,-47),(-1060,-44.6)]).intersection(WATER); print('crossing in water',l.wkt,[H_(x,-50) for x in(-1090,-1086,-1082,-1072,-1068,-1064)])
if os.environ.get('PROBE4'):
    for nm,w in(('stream',ST),('arch',ARCH),('ponds',PONDS)):
        for q in getattr(unary_union(w),'geoms',[unary_union(w)]):
            b=q.bounds; gx=np.arange(b[0]+2,b[2],6); gy=np.arange(b[1]+2,b[3],6); P_=[(x,y) for x in gx for y in gy if q.contains(Point(x,y)) and abs(x)<1098 and abs(y)<1098]
            if P_: h=np.array([H_(*p) for p in P_]); print(nm,[round(v) for v in b],'n',len(h),'over -.03:',round(float((h>-.03).mean()),2),'over .10:',round(float((h>.10).mean()),2),'pct',np.round(np.percentile(h,(5,50,95)),2))
    for t in np.linspace(0,1,13): x,y=-1086+t*18,-54+t*7; print(round(x,1),round(y,1),round(float(H_(x,y)),2),end=' | ')
