import sys,os,json,math; S_=os.environ['S']; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd())
import zlib,numpy as np; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union
sid='tour-2465107'; LAT,LON=37.3929,126.6383; R=620.; EST='윤곽은 지도와 항공 사진, 높이는 지도와 사진 비례'
T0=json.load(open(f'../../public/dioramas/tours/{sid}.json')); LAT,LON=T0['origin']['lat'],T0['origin']['lon']
O=json.load(open(S_+'/sd/osm.json')); W={w['id']:w for w in O['ways']}; W.update({int(k):dict(id=int(k),t={},q=v) for k,v in O['bare'].items()}); Q=lambda i:[tuple(p) for p in W[i]['q'][:-1]]; way=lambda *i:[f'way/{k}' for k in i]
rel=lambda P,c:[[round(float(a[0]-c[0]),2),round(float(a[1]-c[1]),2),*[round(float(v),2) for v in a[2:]]] for a in P]; mean=lambda q:tuple(np.mean(np.asarray(q,float)[:,:2],0))
def it(id_,c,make,r,args=None,turn=-90,name='',note=EST,z=0,**k): put(sid,*c,dict(id=id_,name=name,make=make,z=z,r=r,keep=1,clear=False,turn=turn,note=note,**({'args':args} if args else {}),**k))
num_=lambda v:float(''.join(ch for ch in str(v) if ch.isdigit() or ch=='.') or 0)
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
print('peaks',[tuple(round(float(v),1) for v in a) for a in sorted(pk,reverse=True)][:12]); LOBE=[LOBE[0],(13.4,-292.9,173.5),(11.6,-313.5,152.5)]; print('lobes',[tuple(round(v,1) for v in l) for l in LOBE]); c3=(round(float(P3.centroid.x),2),round(float(P3.centroid.y),2)); BIG=LOBE[0]; oth=sorted(LOBE[1:],key=lambda l:-l[2])
LI=[(BIG[1]+.62*BIG[0],BIG[2]+.05*BIG[0]),(BIG[1]+.55*BIG[0],BIG[2]+.32*BIG[0]),(BIG[1]-.35*BIG[0],BIG[2]-.45*BIG[0]),(BIG[1]-.55*BIG[0],BIG[2]+.55*BIG[0])]+[(oth[0][1]+a,oth[0][2]+b) for a,b in((-1,3.4),(-4,1),(0,-2.4),(4,-1),(5,2.6))]+[(oth[1][1]+a,oth[1][2]+b) for a,b in((-4,2),(0,4),(3.6,1.4),(1,-2.6))]
it('sd-tri',c3,'threebowls',32,dict(ring=rel(TB,c3),feet=[[round(x-c3[0],2),round(y-c3[1],2),round(r*.34,2)] for r,x,y in LOBE],lights=rel(LI,c3)),name='트라이볼',note='윤곽은 지도를 항공 사진에 맞춰 옮겼고 높이 20 m 는 사진 비례',skip=way(313555557))
POOL=[(-301,198),(-255,116),(-291,78),(-339,164)]; feet=[Point(x,y).buffer(r*.34-.1,8) for r,x,y in LOBE]; pool=Polygon(POOL); u=np.subtract(POOL[1],POOL[0])/math.dist(*POOL[:2]); n_=np.array([-u[1],u[0]]); n_=n_ if n_@np.subtract(POOL[2],POOL[1])<0 else -n_; w_=np.subtract(POOL[3],POOL[0])/math.dist(POOL[3],POOL[0]); m_=-u
a,b,c_,d_=[np.array(p,float) for p in POOL]; WW=Polygon(W[313791150]['q']).buffer(.6); pl=Polygon([d_+w_*6,a+n_*9,a+n_*9+m_*15,d_+w_*6+m_*15]).difference(WW); pl=max(getattr(pl,'geoms',[pl]),key=lambda g:g.area); PL2=list(pl.exterior.coords)[:-1]; it('sd-plaza1',tuple(a),'stripeplaza',5,dict(ring=rel([a,b,b+n_*9,a+n_*9],a),a=round(math.atan2(u[1],u[0]),3),wide=[2.6,.5]),name=''); it('sd-plaza2',tuple(d_),'stripeplaza',5,dict(ring=rel(PL2,d_),a=round(math.atan2(u[1],u[0]),3),wide=[1.5,1.5]),name='')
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
cf=(540.,-150.); it('sd-first',cf,'pierflats',210,dict(blocks=[[rel(Q(i),cf),h,'panelwhite',5.2,11.] for i,h in((314588047,226.),(314588048,226.),(314588053,226.))]),name='더샵 퍼스트월드',note='지도 높이 240 m 대신 사진에서 잰 226 m',skip=way(314588047,314588048,314588053))
ca=(200.,-560.); q=np.array([(281.2,-913.9),(354.4,-831.7),(298.7,-783.4),(225.5,-865.6)]); qq=lambda a,b,c,d:[tuple(q[0]+(q[1]-q[0])*s+(q[3]-q[0])*t) for s,t in((a,c),(b,c),(b,d),(a,d))]
it('sd-artwin',ca,'banded',80,dict(blocks=[dict(q=rel(qq(.04,.40,.25,.75),ca),h=164.,glass='palefacet',band='cleanwhite',wide=.14,head=4.,fh=4.),dict(q=rel(qq(.60,.96,.25,.75),ca),h=166.,glass='palefacet',band='cleanwhite',wide=.14,head=4.,fh=4.),dict(q=rel(qq(0,1,0,1),ca),h=20.,glass='palefacet',band='cleanwhite',fh=5.)]),name='',skip=way(1040146855))
co=(232.,-525.); it('sd-orakai',co,'banded',40,dict(blocks=[dict(q=rel([(215.6,-492.5),(190.,-523.2),(206.4,-532.9),(232.5,-506.3)],co),h=83.,glass='midnight',band='blackmetal',wide=.1,head=2.,fh=3.6),dict(q=rel([(255.4,-512.8),(233.4,-505.2),(206.4,-532.9),(239.9,-560.2),(267.6,-522.4)],co),h=17.,glass='parkdark',band='sheetgrey',fh=5.)]),name='오라카이 송도파크 호텔',skip=way(312895053))
cb=(-352.,-74.); it('sd-booyoung',cb,'banded',70,dict(blocks=[dict(q=rel(Q(i),cb),h=185.,glass='midnight',band='blackmetal',wide=.12,head=5.,fh=4.2,fins='cleanwhite',every=3.2) for i in(377648832,377648833)]),name='부영송도타워',skip=way(377648832,377648833))
TALL=[]
for i,w_0 in ((316502047,0),(319203072,0),(1532728178,0),(1532728179,0)):
    r_=Polygon(W[i]['q']).minimum_rotated_rectangle; q=list(r_.exterior.coords)[:4]; k=0 if math.dist(q[0],q[1])>math.dist(q[1],q[2]) else 1; c,w,d,f=boxed(q,k); h=num_(W[i]['t'].get('height')); it(f'sd-tall-{i}',c,'slabtower',34,dict(w=round(w,1),d=round(d,1),h=h,crown=7.),turn=round(f,1),name='',note='모양은 둘레 아파트를 본떴다. 지도에는 윤곽과 높이만 있다',skip=way(i))
# ---- bridges
def along(i): a,b=np.array(Q(i)+[tuple(W[i]['q'][-1])])[[0,-1]]; m=(a+b)/2; return tuple(m),float(np.linalg.norm(b-a)),math.degrees(math.atan2(*(b-a)[::-1]))
c,L,f=along(311788260); east=np.array([math.cos(math.radians(f+90)),math.sin(math.radians(f+90))])[0]>0; it('sd-gcf',c,'tiedarch',20,dict(l=round(L,1),out=1 if east else -1),turn=round(f-90,1),name='GCF브릿지',note='길이는 지도, 아치의 모양과 높이는 사진 비례')
c,L,f=along(311884723); it('sd-gale',c,'tubebridge',28,dict(l=round(L,1),w=6.),turn=round(f-90,1),name='게일브릿지',note='길이는 지도, 모양은 사진')
c,L,f=along(312895055); it('sd-stroll',c,'tubebridge',26,dict(l=round(L,1),w=5.,mat='cleanwhite',rise=1.7,low=2.6,over=1.2),turn=round(f-90,1),name='스트롤링가든 브릿지',note='길이는 지도, 모양은 사진')
# ---- by the water
ct=(37.,-142.); it('sd-paint',ct,'paintedcourt',28,dict(ring=rel([(20,-121),(57,-123),(74,-165),(12,-151),(20,-135)],ct),rim=rel([(57,-123),(20,-121)],ct),z=.35,balls=[[-.5,0,13.6,'bluepaint'],[-.5,0,7.6,'cleanwhite'],[3,3.5,2.2,'rosepanel'],[-14,-4,7,'taxiyellow'],[-12,18,6,'bluepaint'],[-15,16,5,'orangepaint'],[16,-4,9,'taxiyellow'],[24,-16,7,'bluepaint'],[9,15,6,'taxiyellow'],[18,10,5,'orangepaint'],[30,-20,5,'cleanwhite']]),name='',note='바닥 그림은 항공 사진에서 옮긴 큰 덩어리만')
cr=(45.,-100.); it('sd-raft',cr,'woodraft',24,dict(ring=rel([(33,-80),(39,-77),(57.5,-124),(20,-122)],cr),rail=[rel([(33,-80),(20,-122)],cr),rel([(33,-80),(39,-77),(57.5,-124)],cr)]),name='')
it('sd-taxi',(-96.,110.),'watertaxi',8,dict(at=[[0,0,-52],[486,-372,-8]]),z=-.62,name='수상택시')
it('sd-pedal',(95.,-130.),'pedalboats',60,dict(at=[[0,0,30],[14,-9,100],[-9,-14,200],[31,2,250],[46,-20,330],[26,-26,70],[60,-34,10],[-22,8,140],[-60,62,60]]),z=-.62,name='')
it('sd-shelter',(-123.8,130.5),'crescent',13,dict(r=13.,w=5.,a0=-62,a1=62),turn=round(math.degrees(math.atan2(.62,.78))-90,1),name='',skip=way(1035566753))
it('sd-pod',(-183.,121.),'leafpod',4,turn=200,name='',note='사진을 보고 어림한 크기와 자리')
it('sd-vent1',(-219.,75.),'whitecage',4,turn=124.8,name='',skip=way(1035508056)); it('sd-vent2',(-212.,62.),'whitecage',4,dict(w=8.,d=4.),turn=124.8,name='')
it('sd-vault1',(-329.,41.),'glassvault',18,dict(l=36.,w=13.,h=7.),turn=27,name=''); it('sd-vault2',(-296.,66.),'glassvault',8,dict(l=14.,w=6.,h=3.6),turn=35,name='')
c=(-79.,291.); it('sd-green',c,'reliefhouse',20,dict(w=22.,d=10.,h=6.6,low=[14.,7.,3.8]),turn=-131,name='',skip=way(377647916))
# ---- the hanok hotel
PX=lambda x,y:(round((x-995)/6.84+4,1),round(-40-(y-137)/6.85-4,1)); U,V_=-36.5,53.5; HALL={}; EXTRA=[]
def hall(k,c,w,d,ax,face,bays,**s): EXTRA.append(dict(id='extra/'+k,rect=[*c,w,d,ax],**({'name':s['name']} if 'name' in s else {}))); HALL['extra/'+k]={**dict(bays=bays,turn=face,roof='pal',steps=0,paint='plain',wood='old',base=.6,col=2.9,over=1.25,front='WDDDW'[:bays[0]] if bays[0]<=5 else 'D'*bays[0],back='W',side='W'),**s}
for k,x,y,w,d,ax,face,bays in (('a1',745,322,24,7.4,U,-126.5,[7,3]),('a2',668,290,10,6,V_,-36.5,[3,2]),('a3',806,372,10,6,V_,143.5,[3,2]),('b1',645,448,22,7,V_,-36.5,[7,2]),('b2',560,455,18,6.6,V_,143.5,[5,2]),('b3',625,362,12,6,U,-126.5,[3,2]),('c1',362,494,22,7.4,U,-126.5,[7,3]),('c2',292,452,10,6,V_,-36.5,[3,2]),('c3',432,532,10,6,V_,143.5,[3,2]),('c4',436,440,18,6.4,U,-126.5,[5,2]),('d1',172,556,18,8,V_,-36.5,[5,3]),('e1',262,684,18,7.2,U,53.5,[5,3]),('e2',345,735,10,6,U,53.5,[3,2]),('e3',436,800,20,7.4,U,53.5,[7,3]),('f1',580,660,20,7.4,U,-126.5,[5,3]),('f2',512,612,10,6,V_,-36.5,[3,2]),('f3',642,706,10,6,V_,143.5,[3,2]),('g1',918,482,13,6.6,U,-126.5,[3,2]),('g2',890,440,10,6,V_,143.5,[3,2]),('h1',878,636,13,6.6,U,53.5,[3,2]),('h2',846,596,10,6,V_,143.5,[3,2]),('i1',600,892,20,9,U,53.5,[5,3]),('i2',556,968,16,7.6,V_,-36.5,[5,2]),('i3',650,930,14,7,V_,143.5,[3,2]),('j1',762,968,32,8.6,V_,143.5,[9,3])): hall('hk-'+k,PX(x,y),w,d,ax,face,bays)
hall('hk-long',PX(345,590),32,3.2,U,-126.5,[11,1],roof='mat',front='W',col=2.4,over=.8)
hall('hk-gate',PX(462,912),9,5,V_,-126.5,[3,2],roof='mat',front='WDW',col=3.2)
hall('hk-nu',(20.,-181.),33.,15.,U,53.5,[9,4],name='경원루',floor=4.2,below='P',col=7.9,stone_col=3.4,front='O'*9,back='O'*9,side='OOOO',steps=1,over=2.1,base=.5,paint='plain',orn=5)
hall('hk-k1',(101.,-214.),27,9,U,53.5,[7,3],col=3.6); hall('hk-k2',(137.,-221.),32,9.5,U,53.5,[7,3],col=3.8); hall('hk-k3',(147.,-240.),11,6.4,V_,-36.5,[3,2]); hall('hk-k4',(113.,-264.),25,11,U,53.5,[7,3],col=3.9); hall('hk-k5',(103.,-250.),12,7.4,V_,143.5,[3,2]); hall('hk-k6',(54.,-222.),26,10,U,53.5,[7,3],col=3.9); hall('hk-k7',(64.,-246.),14,7.,V_,143.5,[3,2])
YARD=[rel([(-150,-100),(-112,-72),(-48,-46),(-24,-56),(8,-96),(-22,-128),(-12,-142),(-34,-182),(-60,-178),(-90,-140),(-122,-118)],(0,0)),rel([(-8,-196),(22,-205),(46,-180),(28,-166)],(0,0)),rel([(44,-205),(92,-190),(160,-208),(158,-240),(132,-275),(96,-286),(60,-262)],(0,0))]; WALLS=[dict(line=rel([(-152,-101),(-113,-72),(-50,-45),(-22,-55)],(0,0)),h=2.1,t=.5,style='field'),dict(line=rel([(-152,-101),(-122,-121),(-88,-147),(-72,-160)],(0,0)),h=2.1,t=.5,style='field'),dict(line=rel([(10,-96),(-20,-127)],(0,0)),h=1.9,t=.5,style='field')]
HSKIP=way(*range(1035501462,1035501477),376801783,1035502594,1035502595,1035567590,1035567591) if 0 else way(*range(1035501462,1035501477),376801783,1035502594,1035502595)
# ---- the canal
CANAL=Polygon([tuple(p) for p in W[313791150]['q']]); HOLES=[Polygon(W[i]['q']) for i in(1035290548,1035290550,1035290551,1035290549,1035290547)]; WATER=CANAL.buffer(0).intersection(box(-R+8,-R+8,R-8,R-8)); WATER=max(getattr(WATER,'geoms',[WATER]),key=lambda g:g.area); print('canal',round(WATER.area))
CH=[dict(ring=[[round(x,2),round(y,2)] for x,y in WATER.simplify(.15).exterior.coords[:-1]],holes=[[[round(x,2),round(y,2)] for x,y in h.simplify(.1).exterior.coords[:-1]] for h in HOLES if h.area>6],depth=.62),dict(ring=rel(POOL,(0,0)),holes=[rel(list(f.exterior.coords)[:-1],(0,0)) for f in feet],depth=.35)]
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
# ---- paths, banks, planting
OSM_=json.load(open(os.environ['S']+'/sd/osm.json'))['ways']
from shapely import STRtree
KIND_={'footway','cycleway','steps','path','pedestrian'}; CROSS={f"way/{w['id']}" for w in OSM_ if w['t'].get('footway')=='crossing' or w['t'].get('crossing')}; AP=[(p['osm'],p['kind'],np.array(p['line'],float).reshape(-1,2)*[1,-1]) for p in T0['paths']+more['paths']]; ZEB=[q for o,k,q in AP if o in CROSS and len(q)>1]; PSK0=[o for o,k,q in AP if o in CROSS]; AP=[a_ for a_ in AP if a_[0] not in CROSS]; ROAD=unary_union([LineString(q) for o,k,q in AP if k not in KIND_ and len(q)>1]); COAST=WATER.exterior
ph=lambda px,py,z=0.:(lambda d:(lambda l:(-345+.7557*d-.6549*l,355-.6549*d-.7557*l))((px-870)*d/1434))(1434*(123-z)/(py-335))
MAIN=[Point(p) for p in((-176,126),(-96,63),(-199,195),(18,-55))]; prom,plum,side,small=[],[],[],[]; PSKIP=[*PSK0]; light=[]
for o,k,q in AP:
    if k not in KIND_ or len(q)<2: continue
    L=LineString(q); PSKIP.append(o); w=L.interpolate(.5,normalized=True); dc=np.mean([COAST.distance(Point(a)) for a in np.r_[q,[w.coords[0]]]]); m=np.array(w.coords[0]); near=np.array(COAST.interpolate(COAST.project(w)).coords[0]); sw=(m-near)@np.array([-.62,-.78])>0; rd=ROAD.distance(w)
    line=[[round(float(a),2),round(float(b),2)] for a,b in np.array(L.simplify(.15).coords)]
    if any(L.distance(p)<5 for p in MAIN) and dc>2.5: prom.append([line,6.4])
    elif dc<12 and sw and L.length>6: prom.append([line,4.6])
    elif dc<14 and not sw and L.length>6: (plum if sum(L.distance(Point(ph(*a_)))<3.2 for a_ in((700,960),(672,1050),(645,1140),(622,1220),(712,900)))>1 else light).append([line,4.2 if m[1]>156 and dc>5 else 2.2 if m[1]>156 else 6.])
    elif rd<11: side.append([line,3.4])
    else: small.append([line,2.5])
print('paths',len(prom),len(plum),len(side),len(small))
cutw=[[[round(x,2),round(y,2)] for x,y in WATER.simplify(.15).exterior.coords[:-1]]]
PCUT=[[[round(float(x),2),round(float(y),2)] for x,y in Polygon([*POOL]).buffer(.3).union(Polygon(np.array([a_ for a_ in (d_-w_*-6+m_*15,d_-w_*-6,c_,b,b+n_*9,a+n_*9,a+n_*9+m_*15)])).buffer(0)).convex_hull.exterior.coords[:-1]]]
it('sd-paths',(0.,0.),'parkways',60,dict(groups=[[prom,'beigepaver',.06],[plum,'plumdeck',.05],[side,'ashpaver',.045],[light,'beigepaver',.047],[small,'sandpaver',.04]],z=.16,cut=cutw+PCUT),name='',note='길의 선은 지도, 너비와 포장은 사진')
SWB=[p for p in np.array(WATER.exterior.segmentize(3.).coords)]; runs=[]; cur=[]
for p in SWB:
    nrm=np.array(WATER.centroid.coords[0]); ok=any(LineString(l).distance(Point(p))<7 for l,_ in prom)
    if ok: cur.append([round(float(p[0]),2),round(float(p[1]),2)])
    elif len(cur)>6: runs.append(cur); cur=[]
    else: cur=[]
len(cur)>6 and runs.append(cur); print('rails',len(runs),sum(len(r) for r in runs)*3)
off_=lambda r:[[round(float(x),2),round(float(y),2)] for x,y in (lambda L:(L.parallel_offset(.5,'left' if 0 else 'right').coords))(LineString(r).simplify(.1))] if 0 else r
it('sd-bank',(0.,0.),'canaledge',60,dict(rings=[[cutw[0],1]]+[[[[round(x,2),round(y,2)] for x,y in h.simplify(.15).exterior.coords[:-1]],-1] for h in HOLES if h.area>6],rail=runs),name='',note='물가 선은 지도')
YARD_=[[(-150,-100),(-112,-72),(-48,-46),(-24,-56),(8,-96),(-22,-128),(-12,-142),(-34,-182),(-60,-178),(-90,-140),(-122,-118)],[(44,-205),(92,-190),(160,-208),(158,-240),(132,-275),(96,-286),(60,-262)]]; RNG=np.random.default_rng(11); PW=unary_union([LineString(l).buffer(w/2+1.2) for G in(prom,plum,side,small,light) for l,w in G]+[Polygon([(18,-119),(58,-121),(76,-167),(10,-153)]),*[Polygon(y) for y in YARD_],WATER.buffer(1.5),Polygon(POOL).buffer(11),P3.buffer(4)]); PLANT=[]; PWALL=unary_union([LineString(l).buffer(w/2) for G in(prom,plum,side,small,light) for l,w in G])
def wood(c,r,n,leaf,lo,hi,sq=1.):
    got=[]
    for _ in range(n*12):
        a=RNG.uniform(0,2*np.pi); d=r*math.sqrt(RNG.uniform()); q=(c[0]+d*math.cos(a),c[1]+d*math.sin(a)*sq)
        if PW.contains(Point(q)) or any(math.dist(q,g)<3.4 for g in got): continue
        got.append(q); PLANT.append([round(q[0],1),round(q[1],1),leaf,round(float(RNG.uniform(lo,hi)),2)])
        if len(got)>=n: break
N_L,B_L='needleleaved','broadleaved'
for (px,py),r,n,leaf,lo,hi in (((1165,1090),15,16,N_L,.8,1.1),((1365,1120),17,20,N_L,.8,1.15),((1310,985),14,14,N_L,.75,1.),((1600,885),15,10,N_L,.7,.95),((1480,885),12,8,N_L,.7,.9),((1700,905),14,8,N_L,.6,.8),((1085,900),9,6,B_L,.75,1.),((1110,965),9,6,B_L,.75,1.),((1395,1020),7,3,B_L,.9,1.1),((1230,715),16,8,B_L,.8,1.1),((1155,705),14,7,B_L,.8,1.),((1385,705),9,8,N_L,1.,1.3),((1330,700),12,8,B_L,.8,1.),((1390,870),16,14,B_L,.7,.85),((1440,760),12,7,B_L,.8,1.),((1180,1010),8,4,B_L,.75,.9),((1250,1200),14,9,B_L,.7,.95),((1100,720),10,5,B_L,.75,1.),((1010,950),7,4,B_L,.7,.8)): wood(ph(px,py),r,n,leaf,lo,hi)
for a in np.linspace(0,1,7):   # young trees in a grid
    for b in np.linspace(0,1,6): x,y=ph(1180+215*b,795+105*a); PW.contains(Point(x,y)) or PLANT.append([round(x,1),round(y,1),B_L,.72])
for (a,b),n,lo,hi in((((590,1250),(700,880)),26,.8,1.05),(((520,1270),(660,900)),22,.75,1.),(((690,960),(740,830)),8,.7,.8)):   # rows along the north bank
    A,B=np.array(ph(*a)),np.array(ph(*b))
    for t in np.linspace(0,1,n): q=A+(B-A)*t+RNG.normal(0,1.1,2); PW.contains(Point(q)) or PLANT.append([round(float(q[0]),1),round(float(q[1]),1),B_L,round(float(RNG.uniform(lo,hi)),2)])
for c,r,n,leaf,lo,hi in(((-8,-58),16,16,N_L,.7,.95),((5,-110),12,10,N_L,.7,.95),((-135,-78),14,9,N_L,.7,.95),((-90,-62),16,9,B_L,.7,.9),((40,-190),12,7,N_L,.7,.9),((140,-245),18,12,N_L,.7,.95),((180,-265),16,12,N_L,.7,.95),((230,-215),14,10,N_L,.65,.85),((340,-300),20,14,N_L,.7,.95),((230,-290),14,10,N_L,.65,.9)): wood(c,r,n,leaf,lo,hi)
print('plant',len(PLANT))
SCRUB=[[[*[round(v,1) for v in ph(px,py)],r],n,sz,B_L,1.] for px,py,r,n,sz in((980,950,13,60,.34),(1390,920,16,70,.34),(1450,1170,13,60,.34),(1280,1130,14,50,.32),(1200,880,20,50,.3),(1060,840,9,26,.3),(1560,905,14,40,.3),(1120,690,18,40,.32))]
# ---- things along the water
def alongside(L,step,side,start=4.,turn=0):
    L=LineString(L); out=[]
    for t in np.arange(start,L.length-2,step):
        a,b=np.array(L.interpolate(t-.4).coords[0]),np.array(L.interpolate(t+.4).coords[0]); u=(b-a)/np.linalg.norm(b-a); q=(a+b)/2+np.array([-u[1],u[0]])*side; out.append([round(float(q[0]),2),round(float(q[1]),2),round(math.degrees(math.atan2(u[1],u[0]))+turn,1)])
    return out
free=lambda L,gap:[q for i,q in enumerate(L) if not WATER.buffer(.8).contains(Point(q[:2])) and not P3.buffer(6).contains(Point(q[:2])) and all(math.dist(q[:2],p[:2])>gap for p in L[:i])]
BE=free([q for l,w in prom for q in alongside(l,11.,w/2-.5)],8.); LA=free([q for l,w in prom for q in alongside(l,24.,-w/2+.4,8.)]+[q for l,w in plum for q in alongside(l,26.,w/2+.4,9.)],15.); SHD=free([q for l,w in plum+[x for x in light if x[1]>5] if LineString(l).length>25 for q in alongside(l,15.,-w/2-2.2,7.)],12.); SHD=[q for q in SHD if PWALL.distance(Point(q[:2]))>2.]
PA=[[round(-352+5.5*i*.83+j*3.,1),round(246-5.5*i*.56+j*4.6,1),0] for i in range(5) for j in range(2)]
it('sd-seats',(0.,0.),'promenade',60,dict(benches=BE,shades=SHD,lamps=LA,parasols=PA),name='',note='벤치와 그늘막의 모양은 사진, 놓인 간격은 추정'); print('benches',len(BE),'shades',len(SHD),'lamps',len(LA))
STN=[]
for (x0,y0),(x1,y1),n,wd in(((36,10),(60,-22),70,7.),((60,-22),(78,-38),30,6.),((-6,-46),(14,-60),44,6.),((14,-60),(20,-100),60,5.)):
    for _ in range(n):
        t=RNG.uniform(); d=RNG.uniform(-.5,.5)*wd; A=np.array([x0,y0]); D=np.array([x1,y1])-A; q=A+D*t+np.array([-D[1],D[0]])/np.linalg.norm(D)*d
        if not WATER.contains(Point(q)) and PWALL.distance(Point(q))>.8: STN.append([round(float(q[0]),2),round(float(q[1]),2),round(float(RNG.uniform(1.,2.5)),2),-.15])
it('sd-rocks',(0.,0.),'shorestones',60,dict(at=STN),name=''); print('rocks',len(STN))
it('sd-pool',(0.,0.),'poolthings',60,dict(walks=[[-297.5,180.,-308.5,193.,1.3,'goldband'],[-318.,160.,-326.,176.5,1.6,'cleanwhite']],ring=[-316.5,178.5,2.6]),name='')
AV=[]; WID=dict(secondary=(13.6,4,0),tertiary=(13.,4,1),secondary_link=(5.,1,0),residential=(7.6,2,1))
for w in OSM_:
    k=w['t'].get('highway'); q=np.array(w['q'],float)
    if k not in WID or len(q)<2: continue
    L=LineString(q).intersection(box(-R-60,-R-60,R+60,R+60)); wd,n,two=WID[k]; one=w['t'].get('oneway')=='yes'
    if one and k in('tertiary','residential'): wd,n,two=(8.,2,0) if k=='tertiary' else (6.,1,0)
    if w['t'].get('name')=='센트럴로': wd,n=15.,4
    for g_ in getattr(L,'geoms',[L]):
        if g_.geom_type=='LineString' and g_.length>12: AV.append([[[round(float(a),2),round(float(b),2)] for a,b in g_.simplify(.1).coords],wd,n,two]); PSKIP.append(f"way/{w['id']}")
it('sd-streets',(0.,0.),'streets',60,dict(ways=AV,zebra=[[[round(float(a),2),round(float(b),2)] for a,b in(q[0],q[-1])] for q in ZEB if 8<math.dist(q[0],q[-1])<40 and max(abs(q).ravel())<R]),name='',note='길의 선은 지도, 차선 수와 너비는 항공 사진을 보고 어림'); print('streets',len(AV),'crossings',len(ZEB))
ASPH=unary_union([LineString(q).buffer(w/2+.5) for q,w,*_ in AV]); BLD=unary_union([Polygon(np.array(b['ring'],float).reshape(-1,2)*[1,-1]).buffer(2.5) for b in T0['buildings']+more['buildings'] if len(b['ring'])>7]); ROWS=[]
for w in OSM_:
    nm=w['t'].get('name'); q=np.array(w['q'],float)
    if w['t'].get('highway')!='secondary' or len(q)<2: continue
    wd=15. if nm=='센트럴로' else 13.6
    for sd_ in(-1,1):
        for k,(x,y,_) in enumerate(alongside(q,9.5,sd_*(wd/2+2.4))):
            if max(abs(x),abs(y))>R-15 or ASPH.contains(Point(x,y)) or BLD.contains(Point(x,y)) or PWALL.contains(Point(x,y)) or WATER.buffer(2).contains(Point(x,y)) or any(math.hypot(x-a,y-b)<6 for a,b,*_ in ROWS): continue
            ROWS.append([x,y,N_L if (k//7)%3==2 else 'broadleaved',round(float(RNG.uniform(.74,.98)),2)])
PLANT+=ROWS; print('street trees',len(ROWS))
# ---- towers far away, where the map has them
OWN=unary_union([Polygon(W[i]['q']).buffer(6) for i in(314588047,314588048,314588053,1040146855)]); FAR=[]; num2=lambda v:float(''.join(c for c in str(v or '') if c.isdigit() or c=='.') or 0)
for f in json.load(open(os.environ['S']+'/sd/far.json')):
    h=max(num2(f['h']),num2(f['l'])*3.); q=Polygon(f['q']).buffer(0); 
    if q.is_empty or h<36 or q.area<120: continue
    c=q.centroid
    if OWN.intersects(q) or max(abs(c.x),abs(c.y))<R+25 or (abs(c.x-522)<60 and abs(c.y+405)<60): continue
    d=math.hypot(c.x,c.y); 
    if d>3600 or (d>2400 and h<55): continue
    r_=q.minimum_rotated_rectangle; o_=(r_ if q.area/r_.area>.62 else q.simplify(3.)); o_=max(getattr(o_,'geoms',[o_]),key=lambda g:g.area); k=zlib.crc32(str(f['q'][0]).encode())%5
    FAR.append([[[round(a,1),round(b,1)] for a,b in list(o_.exterior.coords)[:-1]],round(h,1),('facade_white','facade_apt','facade_white','facade_apt','facade_white')[k] if f['b'] in('apartments','residential') or f['b']=='yes' and h>60 else 'facade_glass',0,0])
LOWS=dict(industrial=11.,commercial=17.,school=17.,house=8.,retail=12.,university=20.,roof=6.,church=14.)
for f in json.load(open(os.environ['S']+'/sd/far.json')):
    h=max(num2(f['h']),num2(f['l'])*3.4); q=Polygon(f['q']).buffer(0)
    if q.is_empty or h>=36: continue
    c=q.centroid; d=math.hypot(c.x,c.y)
    if q.area<(350 if d<1500 else 700 if d<2400 else 1800) or d>3600 or OWN.intersects(q) or max(abs(c.x),abs(c.y))<R+25 or (abs(c.x-522)<60 and abs(c.y+405)<60): continue
    k=zlib.crc32(str(f['q'][0]).encode()); h=h or LOWS.get(f['b'],13.)*(.8+.5*(k%7)/6); o_=q.minimum_rotated_rectangle
    FAR.append([[[round(a),round(b)] for a,b in list(o_.exterior.coords)[:-1]],round(h),('facade_white','facade_apt','facade_glass','facade_white')[k%4],0,0])
it('sd-far',(0.,0.),'skyline',60,dict(towers=FAR),name='',note='자리와 층수는 지도'); print('far',len(FAR))
# ---- the town
FAC={}; HGT={}; LMS={str(x) for x in()}
for b in T0['buildings']+more['buildings']:
    h=b.get('height') or (b.get('levels') or 0)*3.3; c=np.array(b['ring']).reshape(-1,2).mean(0)*[1,-1]; k=zlib.crc32(b['osm'].encode())%1000/1000
    if h>40: FAC[b['osm']]=['apt',round(.05+.1*k,2)] if b['kind'] in('apartments','yes','residential') else ['glass',round(.3+.3*k,2)]
    elif c@np.array([.62,.78])>120: FAC[b['osm']]=['glass',round(.35+.3*k,2)]; HGT[b['osm']]=round(h,1) if h else (11. if Polygon(np.array(b['ring']).reshape(-1,2)).area<2500 else 14.)
cv=(560.,-380.); th=math.radians(-31.3); dv=np.array([128.,-22.]); it('sd-convensia',cv,'waveroofs',170,dict(l=150.,w=158.,h=[17.,23.,20.,15.],low=6.5,at=[round(float(dv@[math.cos(th),math.sin(th)]),1),round(float(dv@[-math.sin(th),math.cos(th)]),1)]),turn=-121.3,name='송도컨벤시아',note='자리는 지도, 지붕 물결은 사진을 보고 어림',skip=way(228781845))
REG=dict(name='송도 센트럴파크',origin=dict(lat=LAT,lon=LON),zones=[[[-150,-60],[-60,-30],[10,-40],[30,-120],[170,-195],[175,-290],[60,-290],[-60,-200],[-150,-110]]],style='sa',soil=False,face=0,channels=CH,level=[[0.,0.,1300.,0.]],bank=0.,skip=['relation/18142289',*HSKIP],extra=EXTRA,halls=HALL,yard=YARD,walls=WALLS,facade=FAC,height=HGT); dump(REG,'regions/songdo.json')
VIEW=[-330.,334.,128.,-46.,57.,46.]
site=dict(main='sd-park-a',towers=False,dist=560,view=VIEW,radius=R,more=more,infill=False,fresh=True,turf=True,suburbs=0,pine=.35,skip=PSKIP,plant=PLANT,scrub=SCRUB,hour=13.6,pondtone=[.15,.34,.46])
dump(site,f'sites/{sid}.json'); print('ok')
