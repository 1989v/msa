import sys,os,json,math; S_=os.environ['S']; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd())
import numpy as np; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union
sid='tour-2465107'; LAT,LON=37.3929,126.6383; R=620.; EST='윤곽은 지도와 항공 사진, 높이는 지도와 사진 비례'
T0=json.load(open(f'../../public/dioramas/tours/{sid}.json')); LAT,LON=T0['origin']['lat'],T0['origin']['lon']
O=json.load(open(S_+'/sd/osm.json')); W={w['id']:w for w in O['ways']}; W.update({int(k):dict(id=int(k),t={},q=v) for k,v in O['bare'].items()}); Q=lambda i:[tuple(p) for p in W[i]['q'][:-1]]; way=lambda *i:[f'way/{k}' for k in i]
rel=lambda P,c:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[round(float(v),2) for v in a[2:]]] for a in P]; mean=lambda q:tuple(np.mean(np.asarray(q,float)[:,:2],0))
def it(id_,c,make,r,args=None,turn=-90,name='',note=EST,z=0,**k): put(sid,*c,dict(id=id_,name=name,make=make,z=z,r=r,keep=1,clear=False,turn=turn,note=note,**({'args':args} if args else {}),**k))
def boxed(q,k):
    """middle, width, depth and facing of a four-cornered outline whose front is the side from corner k to the next"""
    q=np.asarray(q,float); a,b,c=q[k],q[(k+1)%4],q[(k+2)%4]; m=q.mean(0); f=(a+b)/2-m; return tuple(m),float(np.linalg.norm(b-a)),float(np.linalg.norm(c-b)),math.degrees(math.atan2(f[1],f[0]))
# ---- towers
SHAPE=dict(a=dict(name='CENTRAL PARK II'),b=dict(left=[[0,0],[.37,.8],[.72,.3],[1,3.2]],right=[[0,0],[.37,-.6],[.72,.8],[1,2.]]),c=dict(left=[[0,0],[.37,.6],[.72,2.2],[1,-.6]],right=[[0,0],[.40,.8],[.72,-1.8],[1,-3.]]))
for n,i,k,h in(('a',314950390,2,175.),('b',314950392,0,153.),('c',314950389,0,153.)):
    c,w,d,f=boxed(Q(i),k); it(f'sd-park-{n}',c,'parktower',30,dict(w=round(w,1),d=round(d,1),h=h,**SHAPE[n]),turn=round(f,1),name='더샵 센트럴파크 II',skip=way(i))
for n,i,low in(('a',314997447,1),('b',314997449,0),('c',314997451,0)):
    q=Q(i); c=mean(q); a=dict(ring=rel(q if not low else [(-54,369),(-32,352),(-12,377),(-34,394)],c),h=163. if n=='c' else 161.)
    if low: a['low']=dict(ring=rel([(-73,384),(-54,369),(-47,378),(-66,394)],c),h=146.)
    it(f'sd-wave-{n}',c,'wavetower',34,a,name='더샵 센트럴파크 I',skip=way(i))
it('sd-posco',(524.,-404.),'tritower',42,turn=140.5,name='포스코타워-송도',note='높이 305 m 는 지도, 모양은 사진과 지도 윤곽',skip=way(312895052))
# ---- the hall of three bowls: the map draws it about 14 m west of where the satellite sees it
from shapely import distance as dist_,points as pts_
TB=[(x+14,y-7) for x,y in Q(313555557)]; P3=Polygon(TB); gx,gy=np.meshgrid(np.arange(P3.bounds[0],P3.bounds[2],.5),np.arange(P3.bounds[1],P3.bounds[3],.5)); g2=np.c_[gx.ravel(),gy.ravel()]; from shapely import contains_xy; dd=np.where(contains_xy(P3,*g2.T),dist_(pts_(g2),P3.exterior),0.).reshape(gx.shape)
from scipy.ndimage import maximum_filter; pk=[(dd[j,i],gx[j,i],gy[j,i]) for j,i in zip(*np.nonzero((dd==maximum_filter(dd,41))&(dd>9)))]; LOBE=[]
for r,x,y in sorted(pk,reverse=True):
    if all(math.hypot(x-a[1],y-a[2])>14 for a in LOBE): LOBE.append((float(r),float(x),float(y)))
LOBE=LOBE[:3]; print('lobes',[tuple(round(v,1) for v in l) for l in LOBE]); c3=(round(float(P3.centroid.x),2),round(float(P3.centroid.y),2)); BIG=LOBE[0]; oth=sorted(LOBE[1:],key=lambda l:-l[2])
LI=[(BIG[1]+.62*BIG[0],BIG[2]+.05*BIG[0]),(BIG[1]+.55*BIG[0],BIG[2]+.32*BIG[0]),(BIG[1]-.35*BIG[0],BIG[2]-.45*BIG[0]),(BIG[1]-.55*BIG[0],BIG[2]+.55*BIG[0])]+[(oth[0][1]+a,oth[0][2]+b) for a,b in((-1,3.4),(-4,1),(0,-2.4),(4,-1),(5,2.6))]+[(oth[1][1]+a,oth[1][2]+b) for a,b in((-4,2),(0,4),(3.6,1.4),(1,-2.6))]
it('sd-tri',c3,'threebowls',32,dict(ring=rel(TB,c3),feet=[[round(x-c3[0],2),round(y-c3[1],2),round(r*.34,2)] for r,x,y in LOBE],lights=rel(LI,c3)),name='트라이볼',note='윤곽은 지도를 항공 사진에 맞춰 옮겼고 높이 20 m 는 사진 비례',skip=way(313555557))
POOL=[(-301,198),(-255,116),(-291,78),(-339,164)]; feet=[Point(x,y).buffer(r*.34-.1,8) for r,x,y in LOBE]; pool=Polygon(POOL); u=np.subtract(POOL[1],POOL[0])/math.dist(*POOL[:2]); n_=np.array([-u[1],u[0]]); n_=n_ if n_@np.subtract(POOL[2],POOL[1])<0 else -n_; w_=np.subtract(POOL[3],POOL[0])/math.dist(POOL[3],POOL[0]); m_=-u
a,b,c_,d_=[np.array(p,float) for p in POOL]; it('sd-plaza1',tuple(a),'stripeplaza',5,dict(ring=rel([a,b,b+n_*9,a+n_*9],a),a=round(math.atan2(u[1],u[0]),3),wide=[2.6,.5]),name=''); it('sd-plaza2',tuple(d_),'stripeplaza',5,dict(ring=rel([d_-w_*-6,a+n_*9,a+n_*9+m_*15,d_+w_*6+m_*15],d_),a=round(math.atan2(u[1],u[0]),3),wide=[1.5,1.5]),name='')
it('sd-ring',(-316.,186.),'pierring',5,name='') if 0 else None
# ---- the city museum
mid=np.array([-228.,23.5]); it('sd-museum',tuple(mid),'foldedhall',44,dict(roof=[[-22,-2,22.5],[-22,72,20],[22,72,16],[24,-4,17]],centre=[0,34,19.5],walls=[[-21,0],[-21,70],[21,70],[21,0]],dip=2.,skylight=[[-19.5,5],[-7,9],[-7,10.6],[-19.5,6.6]]),turn=124.8,name='인천도시역사관',note='자리는 항공 사진, 높이는 사진 비례',skip=way(1035508064))
# ---- the museum of the world's writing: walls traced on a satellite picture
mw=lambda *P:[(p[0]*.0954-84,257-p[1]*.0953) for p in P]
def rb(P,*h):
    q=mw(*P); t=np.linspace(0,1,len(q)); z=np.interp(t,np.linspace(0,1,len(h)),h); return [(x,y,float(k)) for (x,y),k in zip(q,z)]
A1=((70,400),(95,370),(130,357),(165,365),(200,390),(230,425),(245,450)); A2=((170,435),(200,480),(240,530),(290,565),(340,585),(380,595),(410,620),(410,650),(385,672)); B=((305,455),(270,450),(250,430),(250,395),(275,370),(310,362),(345,380),(380,415),(420,450),(445,480),(440,510),(410,520),(370,525),(340,510),(325,485)); C=((310,200),(318,230),(325,260),(345,350)); D=((335,278),(365,262),(400,242),(435,240),(475,260),(505,290),(520,320),(510,345),(465,357)); E=((500,275),(540,285),(580,285),(605,272),(625,235),(640,190)); F_=((395,400),(430,415),(480,405),(530,380),(580,362),(620,365),(655,390),(675,430),(672,470),(645,500),(600,510),(550,500),(525,460),(523,420),(540,395)); G1=((470,560),(480,600),(510,628)); G2=((480,515),(540,512),(600,515),(640,505),(655,540),(665,590),(690,610)); Hh=((545,650),(600,625),(650,610),(700,630),(750,680),(790,740),(800,790),(785,830),(750,838),(700,810),(640,760),(590,715),(560,680),(545,650)); I1=((700,540),(715,520),(750,510),(790,530),(840,570),(875,610),(888,645),(870,670),(830,685),(800,705),(795,735),(820,748),(850,735),(870,705),(890,670)); J=((880,670),(910,655),(950,665),(990,690),(1010,730),(1005,775),(980,805),(950,815),(910,800),(870,788),(830,795),(810,820),(810,860),(830,895),(870,912),(900,900),(920,870)); K=((785,840),(780,900),(785,960),(820,1000),(860,1040),(890,1080),(905,1130)); M1=((1068,575),(1068,520),(1095,480),(1130,460),(1165,460),(1210,485),(1245,525),(1255,580),(1240,630),(1210,680),(1175,720),(1130,780),(1110,840),(1125,885),(1160,908),(1200,890),(1225,840),(1240,780),(1230,730),(1205,718)); M2=((1085,560),(1092,580),(1105,600),(1135,622)); N_=((1060,480),(1030,530),(990,560),(950,572)); P_=((385,1222),(400,1150),(440,1050),(470,1010),(515,995),(560,1010),(600,1027),(628,1022)); Qw=((400,1215),(430,1203),(470,1212),(500,1250),(505,1300))
cm=(-20.,190.); R3=lambda P,*h:rel(rb(P,*h),cm); walls=[R3(A1,2.5,5,5.5),R3(A2,5.5,6,5),R3(B,6.5,7.5,6),R3(C,4,6),R3(D,6,5.5,4.5),R3(E,4.5,5,3),R3(F_,7,8,7),R3(G1,4,4.5),R3(G2,6,5.5,5),R3(Hh,8,8),R3(I1,5.5,6.5,6),R3(J,6.5,7.5,6),R3(K,6,3.5,.4),R3(M1,5,6.5,6,4.5),R3(M2,3.5,4),R3(N_,3.5,2),R3(P_,2,4.5,4),R3(Qw,3.5,1.5)]
roofs=[[rel(mw(*Hh[:-1]),cm),6.6,'greygravel'],[rel(mw(*F_[4:13],(523,420),(540,395)),cm),6.2,'greygravel'],[rel(mw(*B),cm),5.2,'greygravel'],[rel(mw((700,540),(750,510),(790,530),(840,570),(875,610),(888,645),(830,685),(760,650),(700,630),(690,590)),cm),4.8,'greygravel'],[rel(mw((880,670),(950,665),(1010,730),(980,805),(910,800),(870,788),(845,740)),cm),5.4,'greygravel']]; glass=[R3(((660,480),(685,520),(700,560),(705,620)),4.6,4.6),R3(((455,520),(465,560),(475,600),(540,640)),4.2,4.2),R3(((800,760),(805,790),(800,820)),4.8,4.8)]
it('sd-script',cm,'ribbonwalls',70,dict(walls=walls,roofs=roofs,glass=glass),name='국립세계문자박물관',note='벽의 자리는 항공 사진, 높이는 추정',skip=way(1035289826))
# ---- the hotel in black and gold
ch=(-85.,-255.); it('sd-hotel',ch,'banded',62,dict(blocks=[dict(q=rel(Q(372728688),ch),h=58.,head=3.2,plant=3.5),dict(q=rel(Q(384163837),ch),h=70.,head=3.2,plant=5.),dict(q=rel([(-129.8,-195.7),(-78,-234),(-60,-210),(-113,-170)],ch),h=17.,head=2.6,glass='parkdark',fh=5.6)]),name='센트럴파크 호텔',skip=way(372728688,384163837,372728687,314997470))
# ---- tall towers a little way off
for n,i,h in(('a',370234205,144.),('b',370234206,152.),('c',370234207,147.)):
    c,w,d,f=boxed(Q(i),1); it(f'sd-slab-{n}',c,'slabtower',34,dict(w=round(w,1),d=round(d,1),h=h,crown=10. if n=='a' else 7.),turn=round(f,1),name='',skip=way(i))
cf=(880.,-210.); it('sd-first',cf,'pierflats',210,dict(blocks=[[rel(Q(i),cf),h,'panelwhite',5.2,11.] for i,h in((314588047,226.),(314588048,226.),(314588053,226.))]),name='더샵 퍼스트월드',note='지도 높이 240 m 대신 사진에서 잰 226 m',skip=way(314588047,314588048,314588053))
ca=(290.,-850.); q=np.array([(281.2,-913.9),(354.4,-831.7),(298.7,-783.4),(225.5,-865.6)]); qq=lambda a,b,c,d:[tuple(q[0]+(q[1]-q[0])*s+(q[3]-q[0])*t) for s,t in((a,c),(b,c),(b,d),(a,d))]
it('sd-artwin',ca,'banded',80,dict(blocks=[dict(q=rel(qq(.04,.40,.25,.75),ca),h=164.,glass='palefacet',band='cleanwhite',wide=.14,head=4.,fh=4.),dict(q=rel(qq(.60,.96,.25,.75),ca),h=166.,glass='palefacet',band='cleanwhite',wide=.14,head=4.,fh=4.),dict(q=rel(qq(0,1,0,1),ca),h=20.,glass='palefacet',band='cleanwhite',fh=5.)]),name='',skip=way(1040146855))
co=(232.,-525.); it('sd-orakai',co,'banded',40,dict(blocks=[dict(q=rel([(215.6,-492.5),(190.,-523.2),(206.4,-532.9),(232.5,-506.3)],co),h=83.,glass='midnight',band='blackmetal',wide=.1,head=2.,fh=3.6),dict(q=rel([(255.4,-512.8),(233.4,-505.2),(206.4,-532.9),(239.9,-560.2),(267.6,-522.4)],co),h=17.,glass='parkdark',band='sheetgrey',fh=5.)]),name='오라카이 송도파크 호텔',skip=way(312895053))
cb=(-352.,-74.); it('sd-booyoung',cb,'banded',70,dict(blocks=[dict(q=rel(Q(i),cb),h=185.,glass='midnight',band='blackmetal',wide=.12,head=5.,fh=4.2,fins='cleanwhite',every=3.2) for i in(377648832,377648833)]),name='부영송도타워',skip=way(377648832,377648833))
# ---- bridges
def along(i): a,b=np.array(Q(i)+[tuple(W[i]['q'][-1])])[[0,-1]]; m=(a+b)/2; return tuple(m),float(np.linalg.norm(b-a)),math.degrees(math.atan2(*(b-a)[::-1]))
c,L,f=along(311788260); east=np.array([math.cos(math.radians(f+90)),math.sin(math.radians(f+90))])[0]>0; it('sd-gcf',c,'tiedarch',20,dict(l=round(L,1),out=1 if east else -1),turn=round(f-90,1),name='GCF브릿지',note='길이는 지도, 아치의 모양과 높이는 사진 비례')
c,L,f=along(311884723); it('sd-gale',c,'tubebridge',28,dict(l=round(L,1),w=6.),turn=round(f-90,1),name='게일브릿지',note='길이는 지도, 모양은 사진')
c,L,f=along(312895055); it('sd-stroll',c,'tubebridge',26,dict(l=round(L,1),w=5.,mat='cleanwhite',rise=1.7,low=2.6,over=1.2),turn=round(f-90,1),name='스트롤링가든 브릿지',note='길이는 지도, 모양은 사진')
# ---- by the water
ct=(37.,-142.); it('sd-paint',ct,'paintedcourt',28,dict(ring=rel([(20,-121),(57,-123),(74,-165),(12,-151),(20,-135)],ct),rim=rel([(57,-123),(20,-121)],ct),z=.35,balls=[[-.5,0,13.6,'bluepaint'],[-.5,0,7.6,'cleanwhite'],[3,3.5,2.2,'rosepanel'],[-14,-4,7,'taxiyellow'],[-12,18,6,'bluepaint'],[-15,16,5,'orangepaint'],[16,-4,9,'taxiyellow'],[24,-16,7,'bluepaint'],[9,15,6,'taxiyellow'],[18,10,5,'orangepaint'],[30,-20,5,'cleanwhite']]),name='',note='바닥 그림은 항공 사진에서 옮긴 큰 덩어리만')
cr=(45.,-100.); it('sd-raft',cr,'woodraft',24,dict(ring=rel([(33,-80),(39,-77),(57.5,-124),(20,-122)],cr),rail=[rel([(33,-80),(20,-122)],cr),rel([(33,-80),(39,-77),(57.5,-124)],cr)]),name='')
it('sd-taxi',(-96.,110.),'watertaxi',8,dict(at=[[0,0,-52],[486,-372,-8]]),z=-1.15,name='수상택시')
it('sd-pedal',(95.,-130.),'pedalboats',60,dict(at=[[0,0,30],[14,-9,100],[-9,-14,200],[31,2,250],[46,-20,330],[26,-26,70],[60,-34,10],[-22,8,140],[-60,62,60]]),z=-1.15,name='')
it('sd-shelter',(-123.8,130.5),'crescent',13,dict(r=13.,w=5.,a0=-62,a1=62),turn=round(math.degrees(math.atan2(.62,.78))-90,1),name='',skip=way(1035566753))
it('sd-pod',(-183.,121.),'leafpod',4,turn=200,name='',note='사진을 보고 어림한 크기와 자리')
it('sd-vent1',(-219.,75.),'whitecage',4,turn=124.8,name='',skip=way(1035508056)); it('sd-vent2',(-212.,62.),'whitecage',4,dict(w=8.,d=4.),turn=124.8,name='')
it('sd-vault1',(-329.,41.),'glassvault',18,dict(l=36.,w=13.,h=7.),turn=27,name=''); it('sd-vault2',(-296.,66.),'glassvault',8,dict(l=14.,w=6.,h=3.6),turn=35,name='')
c=(-79.,291.); it('sd-green',c,'reliefhouse',20,dict(w=22.,d=10.,h=6.6,low=[14.,7.,3.8]),turn=-131,name='',skip=way(377647916))
# ---- the hanok hotel
PX=lambda x,y:(round((x-995)/6.84+4,1),round(-40-(y-137)/6.85-4,1)); U,V_=-36.5,53.5; HALL={}; EXTRA=[]
def hall(k,c,w,d,ax,face,bays,**s): EXTRA.append(dict(id='extra/'+k,rect=[*c,w,d,ax],**({'name':s['name']} if 'name' in s else {}))); HALL['extra/'+k]={**dict(bays=bays,turn=face,roof='pal',steps=0,paint='plain',base=.6,col=2.9,over=1.25,front='WDDDW'[:bays[0]] if bays[0]<=5 else 'D'*bays[0],back='W',side='W'),**s}
for k,x,y,w,d,ax,face,bays in (('a1',745,322,24,7.4,U,-126.5,[7,3]),('a2',668,290,10,6,V_,-36.5,[3,2]),('a3',806,372,10,6,V_,143.5,[3,2]),('b1',645,448,22,7,V_,-36.5,[7,2]),('b2',560,455,18,6.6,V_,143.5,[5,2]),('b3',625,362,12,6,U,-126.5,[3,2]),('c1',362,494,22,7.4,U,-126.5,[7,3]),('c2',292,452,10,6,V_,-36.5,[3,2]),('c3',432,532,10,6,V_,143.5,[3,2]),('c4',436,440,18,6.4,U,-126.5,[5,2]),('d1',172,556,18,8,V_,-36.5,[5,3]),('e1',262,684,18,7.2,U,53.5,[5,3]),('e2',345,735,10,6,U,53.5,[3,2]),('e3',436,800,20,7.4,U,53.5,[7,3]),('f1',580,660,20,7.4,U,-126.5,[5,3]),('f2',512,612,10,6,V_,-36.5,[3,2]),('f3',642,706,10,6,V_,143.5,[3,2]),('g1',918,482,13,6.6,U,-126.5,[3,2]),('g2',890,440,10,6,V_,143.5,[3,2]),('h1',878,636,13,6.6,U,53.5,[3,2]),('h2',846,596,10,6,V_,143.5,[3,2]),('i1',600,892,20,9,U,53.5,[5,3]),('i2',556,968,16,7.6,V_,-36.5,[5,2]),('i3',650,930,14,7,V_,143.5,[3,2]),('j1',762,968,32,8.6,V_,143.5,[9,3])): hall('hk-'+k,PX(x,y),w,d,ax,face,bays)
hall('hk-long',PX(345,590),32,3.2,U,-126.5,[11,1],roof='mat',front='W',col=2.4,over=.8)
hall('hk-gate',PX(462,912),9,5,V_,-126.5,[3,2],roof='mat',front='WDW',col=3.2)
hall('hk-nu',(20.,-181.),33.,15.,U,53.5,[9,4],name='경원루',floor=4.2,below='P',col=7.9,stone_col=3.4,front='O'*9,back='O'*9,side='OOOO',steps=1,over=2.1,base=.5,paint='plain',orn=5)
hall('hk-k1',(101.,-214.),27,9,U,53.5,[7,3],col=3.6); hall('hk-k2',(137.,-221.),32,9.5,U,53.5,[7,3],col=3.8); hall('hk-k3',(147.,-240.),11,6.4,V_,-36.5,[3,2]); hall('hk-k4',(113.,-264.),25,11,U,53.5,[7,3],col=3.9); hall('hk-k5',(103.,-250.),12,7.4,V_,143.5,[3,2]); hall('hk-k6',(54.,-222.),26,10,U,53.5,[7,3],col=3.9); hall('hk-k7',(64.,-246.),14,7.,V_,143.5,[3,2])
HSKIP=way(*range(1035501462,1035501477),376801783,1035502594,1035502595,1035567590,1035567591) if 0 else way(*range(1035501462,1035501477),376801783,1035502594,1035502595)
# ---- the canal
CANAL=Polygon([tuple(p) for p in W[313791150]['q']]); HOLES=[Polygon(W[i]['q']) for i in(1035290548,1035290550,1035290551,1035290549,1035290547)]; WATER=CANAL.buffer(0).intersection(box(-R+8,-R+8,R-8,R-8)); WATER=max(getattr(WATER,'geoms',[WATER]),key=lambda g:g.area); print('canal',round(WATER.area))
CH=[dict(ring=[[round(x,2),round(y,2)] for x,y in WATER.simplify(.15).exterior.coords[:-1]],holes=[[[round(x,2),round(y,2)] for x,y in h.simplify(.1).exterior.coords[:-1]] for h in HOLES if h.area>6],depth=1.15),dict(ring=rel(POOL,(0,0)),holes=[rel(list(f.exterior.coords)[:-1],(0,0)) for f in feet],depth=.35)]
# ---- the town beyond what the map record holds
have={b['osm'] for b in T0['buildings']}|{p['osm'] for p in T0['paths']}; more=dict(buildings=[],paths=[],areas=[]); BOX=box(-R,-R,R,R); CORE=box(-450,-450,450,450); flat=lambda q:[round(float(v),2) for x,y in q for v in(x,-y)]
num=lambda v:float(''.join(ch for ch in str(v) if ch.isdigit() or ch=='.') or 0)
for w in O['ways']:
    t=w['t']; o=f"way/{w['id']}"
    if 'building' in t and len(w['q'])>3:
        p=Polygon(w['q']).buffer(0)
        if p.is_empty or not BOX.contains(p.centroid) or CORE.covers(p): continue
        q=max(getattr(p,'geoms',[p]),key=lambda g:g.area); e=dict(ring=flat(q.exterior.coords),osm=o,kind=t['building']); h=num(t.get('height','')); l=num(t.get('building:levels','')); h and e.update(height=h); l and e.update(levels=l); t.get('name') and e.update(name=t['name']); more['buildings'].append(e)
    elif 'highway' in t and t['highway'] not in('construction','proposed','platform','corridor'):
        g=LineString(w['q']).intersection(BOX).difference(CORE)
        for s in getattr(g,'geoms',[g]):
            if s.geom_type=='LineString' and s.length>3: more['paths'].append(dict(line=flat(s.coords),kind=t['highway'],osm=o,**({'name':t['name']} if 'name' in t else {})))
drop={e['osm'] for e in more['buildings']}; print({k:len(v) for k,v in more.items()})
FAC={}; HGT={}
REG=dict(name='송도 센트럴파크',origin=dict(lat=LAT,lon=LON),zones=[[[-150,-60],[-60,-30],[10,-40],[30,-120],[170,-195],[175,-290],[60,-290],[-60,-200],[-150,-110]]],style='sa',soil=False,face=0,channels=CH,bank=0.,skip=['relation/18142289',*HSKIP],extra=EXTRA,halls=HALL,facade=FAC,height=HGT); dump(REG,'regions/songdo.json')
VIEW=[-330.,334.,128.,-46.,57.,46.]
site=dict(main='sd-park-a',dist=560,view=VIEW,radius=R,more=more,infill=False,fresh=True,turf=True,pine=.35)
dump(site,f'sites/{sid}.json'); print('ok')
