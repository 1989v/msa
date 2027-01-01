import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; sys.path.insert(0,os.getcwd())
import numpy as np; from shapely.geometry import Polygon,LineString,Point,box; from shapely.ops import unary_union
sid='tour-126106'; Z0=-.72; x=json.load(open(os.path.expanduser(f'~/.cache/msa-diorama/osmx/{sid}.json'))); C={l['osm']:l for l in x['lines'] if l['kind']=='coastline' and l['closed']}
big=lambda p:p if p.geom_type=='Polygon' else max(p.geoms,key=lambda g:g.area)
poly=lambda k:Polygon(C[k]['line']).buffer(0)
loc=lambda p,c,s=.6:(np.array(big(p).simplify(s).exterior.coords)[:-1]-c).round(1).tolist()
rel_=lambda q,c:[[round(float(v[0]-c[0]),1),round(float(v[1]-c[1]),1),*[float(w) for w in v[2:]]] for v in q]
rel2=lambda q,c:[[round(float(v[0]-c[0]),1),round(float(v[1]-c[1]),1),round(float(v[2]-c[0]),1),round(float(v[3]-c[1]),1),*v[4:]] for v in q]
def isle(id_,name,p,c,args,note=''): put(sid,*c,dict(id=id_,name=name,make='skerry',z=Z0,r=60,keep=1,clear=False,turn=-90,**(dict(note=note) if note else {}),args=dict(ring=loc(p,np.array(c),args.pop('simp',.6)),**args)))
PIER=Polygon(next(l for l in x['lines'] if l['osm']=='way/853678584')['line']).buffer(0); W=(-226.2,141.4); E=(152.4,89.4)
area_=lambda k:Polygon(next(a for a in x['areas'] if a['osm']==k)['ring']).buffer(0)
wallk=LineString([(-16,-98),(7,-99),(21,-83.5),(43,-55.4),(35,-41),(42,-20.5),(46,-7)]); shoreE=LineString([(22,-47),(31,-34),(36,-16),(40,2),(36,14)])
Ering=poly('way/456788681'); Wring=poly('way/456788679'); cutE=Polygon([(-90,-20),(12,-20),(12,-66),(14,-78),(10,-98),(2,-104),(19,-112),(45,-140),(57,-160),(20,-192),(-90,-192)]); beachE=shoreE.buffer(17).intersection(Ering); landE=big(Ering.difference(cutE).difference(wallk.buffer(3.4)).difference(beachE).buffer(-.8).buffer(.8))
SHELF=Polygon([(-264,-6),(-262,26),(-247,44),(-236,56),(-222,64),(-207,64),(-200,58),(-188,60),(-172,52),(-172,-6)]); NATO=Polygon(next(l for l in x['lines'] if l['osm']=='way/420019161')['line']).buffer(0)
beachW=Polygon([(-206,84),(-203,97),(-184,112),(-168,114),(-150,113),(-133,116),(-128,120),(-112,122),(-104,130),(-96,140),(-84,148),(-60,150),(-60,100),(-115,102),(-124,104),(-130,84),(-172,84),(-190,66),(-206,66)]).intersection(Wring).difference(Polygon([(-140,113),(-133,84),(-122,84),(-116,116),(-125,122)])); landW=big(Wring.difference(SHELF).difference(beachW).difference(NATO.buffer(2)).buffer(-.8).buffer(.8))
SW=[(-238,190,166),(-228,205,157),(-225,222,147),(-225,238,139),(-222,254,127),(-218,280,100),(-218,300,78),(-216,330,58),(-214,362,54),(-258,180,157),(-276,165,146),(-298,128,138),(-290,142,138),(-316,120,120),(-318,98,110),(-345,125,96),(-367,106,72),(-388,88,44),(-404,80,28),
 (-262,215,96),(-255,240,66),(-250,268,46),(-240,300,34),(-238,330,26),(-330,181,84),(-306,168,112),(-303,186,88),(-292,204,66),(-290,226,45),(-283,246,28),(-279,268,12),(-342,150,72),(-332,188,64),(-337,213,46),(-312,242,28),(-370,200,50),(-385,170,48),(-372,240,40),(-388,262,36),(-408,284,44),(-424,300,62),(-428,308,60),(-455,308,34),(-362,302,20),
 (-222,380,62),(-200,382,60),(-196,402,56),(-215,410,62),(-228,398,52),(-184,392,44),(-174,378,28),(-200,350,44),(-180,340,28),(-225,430,40),(-245,452,20),(-205,425,30),
 (-214,172,136),(-196,162,108),(-180,152,82),(-165,146,68),(-152,140,60),(-142,128,30),(-150,160,48),(-130,160,24),(-205,200,122),(-196,220,96),(-180,240,62),(-165,215,52),(-172,268,42),(-190,270,64),(-190,300,46),(-150,232,28),(-140,205,24),(-108,206,11),(-226,141,126),(-250,118,110),(-236,118,90),(-215,118,62),(-196,122,40),(-185,118,24),(-244,150,142),(-210,150,112),
 (-263,74,84),(-285,72,96),(-310,70,99),(-325,83,103),(-285,48,80),(-262,56,64),(-298,32,54),(-330,32,54),(-345,60,64),(-365,72,50),(-206,90,9),(-221,91,26),(-236,93,48),(-255,94,72),(-271,94,92),(-240,72,54),(-230,64,36),(-126,100,10)]
ES=[(152,89,97),(140,88,91),(164,96,86),(160,120,70),(165,145,48),(190,165,30),(206,196,22),(212,212,14),(134,119,72),(178,112,56),(196,130,30),(120,110,66),(100,102,48),(82,90,46),(120,135,36),(82,60,77),(97,72,78),(115,74,82),(132,74,88),
 (80,45,89),(74,30,92),(74,12,91),(75,-6,87),(78,-20,82),(62,46,58),(58,20,56),(60,-4,54),(58,-20,40),(46,-14,18),(92,44,86),(110,48,78),(130,54,74),(150,52,66),(172,54,44),(92,20,74),(92,-6,72),(92,-26,78),(112,30,46),(112,2,40),(114,-20,48),(140,32,38),(146,5,8),(132,-8,26),(162,10,30),(150,-22,40),(172,2,44),(186,26,44),(182,-6,56),
 (100,-46,86),(116,-44,87),(140,-42,87),(160,-40,85),(104,-66,87),(120,-72,87),(136,-72,87),(150,-60,87),(158,-68,86),(176,-68,86),(158,-86,86),(176,-86,85),(184,-34,76),(200,-34,76),(184,-50,76),(200,-50,75),(204,-6,64),(216,13,56),(232,17,52),(208,-24,60),(222,-10,44),(240,8,38),(245,28,44),(252,46,33),(250,70,21),(262,88,13),(285,92,8),(220,30,46),(236,60,34),(238,80,18),(210,40,28),
 (262,-18,40),(256,0,36),(290,-24,35),(320,-26,30),(338,-20,29),(352,-15,27),(368,-18,13),(84,-60,82),(72,-58,72),(62,-54,46),(52,-62,18),(86,-86,72),(74,-84,50),(55,-84,17),(66,-99,30),(79,-119,40),(100,-116,58),(118,-116,63),(112,-100,77),(98,-100,70),(128,-133,57),(133,-114,68),(142,-103,76),(88,-128,34),(44,-90,4),(45,-128,8),(28,-112,7),(52,-145,5),(138,-92,82),(147,-160,53),(160,-174,52),(174,-174,52),(160,-188,51),(174,-188,51),(190,-182,46),(200,-194,30),(152,-140,52),(142,-140,54),(160,-104,76),(178,-104,72),(190,-86,74),(196,-112,44),(100,-140,32),(120,-156,32),(50,-70,10),(225,-55,34),(250,-45,28),(210,-60,56)]
isle('dokdo-seodo','독도 서도',landW,W,dict(spots=rel_(SW,W),cell=2.,size=3.5,edge=[4,20],pillars=rel_([(-210,394,99,17,5.5),(-214,391,82,18,5)],W),horns=rel_([(-238,190,10,11),(-247,184,6,8),(-229,203,6,8),(-218,214,4,7),(-424,300,4,12),(-298,128,4,10),(-276,165,4,8),(-152,140,5,9)],W),holes=rel2([(-250,345,-222,336,-1,14,11),(-140,232,-172,238,-1,20,15)],W),dip=[.05,.03],seed=5,bed=1.7,ribs=1.5,turf=[.34,20]),'해안선과 봉우리 자리는 지도, 꼭대기 168.5 m 는 공식 높이. 그 사이의 높이는 사진을 보고 정한 추정')
isle('dokdo-dongdo','독도 동도',landE,E,dict(spots=rel_(ES,E),cell=2.,size=3.4,edge=[4,20],horns=rel_([(150,90,3,9),(158,86,2.5,6),(142,86,3,7),(74,30,3,9),(82,44,3,6),(352,-15,4,8)],E),shafts=rel_([(146,5,13,-6,20,24)],E),holes=rel2([(146,5,200,62,-1,15,14),(337,26,331,-64,-1,12,20),(284,22,282,-14,-1,24,17),(258,10,262,-8,-1,13,11)],E),dip=[-.05,.03],seed=9,bed=1.25,ribs=1.2,turf=[.30,12]),'해안선, 봉우리, 천장굴, 독립문바위의 자리는 지도, 꼭대기 98.6 m 는 공식 높이. 나머지 높이와 굴의 크기는 사진을 보고 정한 추정')

# ---- the other rocks: outline from the map, height from the photos
def rock(id_,name,p,top,note='높이는 사진을 보고 정한 추정',cell=1.,size=1.7,edge=(.6,3.),spots=None,**k):
    p=big(p); c=np.round(np.array(p.representative_point().coords[0]),1); mr=p.minimum_rotated_rectangle.exterior.coords; e=max(((np.array(mr[i+1])-mr[i]) for i in range(2)),key=np.linalg.norm); L=np.linalg.norm(e); e=e/L; cc=np.array(p.centroid.coords[0])
    sp=spots or [(*(cc+e*L*t),top*f) for t,f in((-.28,.55),(-.12,.9),(0,1.),(.14,.8),(.3,.45)) if p.buffer(-1).contains(Point(cc+e*L*t))] or [(*c,top)]
    for q in('horns','pillars'):
        if q in k: k[q]=rel_(k[q],c)
    if 'holes' in k: k['holes']=rel2(k['holes'],c)
    a=dict(spots=rel_(sp,c),cell=cell,size=size,edge=list(edge),bed=.7,thick=[1.2,3.4],turf=[2,99],surf=.6,simp=.3); a.update(k); isle(id_,name,p,tuple(c),a,note)
rock('dokdo-samhyeongje','삼형제굴바위',poly('way/456788722'),44,'높이는 사진을 보고 정한 추정이고, 굴 셋이 안에서 만나는 모양은 기록을 따랐다',cell=1.1,size=1.9,edge=(7,20),spots=[(-69,274,19),(-60,274,32),(-50,272,40),(-43,270,42),(-34,268,32),(-25,266,19),(-13,263,6),(-47,284,37),(-46,259,37),(-58,284,29),(-57,264,29),(-36,279,29),(-36,258,25),(-26,274,15),(-26,258,12)],horns=[(-43,270,3,7),(-52,273,2,5)],holes=[(-37,238,-47,272,-1.5,13,13),(-84,276,-46,272,-1.5,9,9),(-47,272,-60,306,-1.5,11,11)],dip=[-.12,.05],bed=1.2,seed=21)
rock('dokdo-chotdae','촛대바위',poly('way/456788698'),4,cell=.6,size=.9,pillars=[(-56,125,17,3.4,.7),(-54.6,126.4,11,2.6,.8)],seed=22,bed=.35,thick=[.6,1.6],spots=[(-56,125,5),(-60,121,2),(-53,129,3)])
rock('dokdo-sutdol-seo','숫돌바위',poly('way/456788696'),8,seed=23,cell=.8,size=1.2,edge=(1,3))
rock('dokdo-gunham','군함바위',poly('way/456788710'),20,seed=24,cell=1.5,size=2.8,edge=(2,8))
rock('dokdo-jine','지네바위',poly('way/456788716'),9,seed=25,cell=1.3,size=2.4,edge=(1,4))
rock('dokdo-gim','김바위',poly('way/456788730'),12,seed=26,cell=1.1,size=2.1,edge=(1,5))
rock('dokdo-dak','닭바위',poly('way/456788705'),16,seed=27,cell=1.1,size=2.,edge=(2,6))
rock('dokdo-chutbal','춧발바위',poly('way/456788685'),14,seed=28,edge=(2,5))
rock('dokdo-gwonchong','권총바위',poly('way/456788719'),10,seed=29,edge=(1,4))
rock('dokdo-haenyeo','해녀바위',poly('way/456788686'),6,seed=30); rock('dokdo-cheotseom','첫섬',poly('way/503149144'),5,seed=31); rock('dokdo-jeoncha','전차바위',poly('way/456788684'),8,seed=32,edge=(1,4)); rock('dokdo-muloriwi','물오리바위',poly('way/456788683'),7,seed=33); rock('dokdo-miyeok','미역바위',poly('way/880490218'),4,seed=34,cell=.8,size=1.2)
rock('dokdo-buchae','부채바위',area_('way/590892220'),30,cell=1.1,size=1.9,edge=(2,9),spots=[(-2,-134,29),(4,-141,28),(-9,-127,20),(-18,-116,9),(12,-150,20),(19,-162,11),(24,-172,6)],horns=[(1,-138,3,6)],seed=35,bed=1.1)
rock('dokdo-sutdol-dong','숫돌바위',area_('way/1417231684').buffer(5).intersection(Ering),17,cell=.8,size=1.3,edge=(2,5),spots=[(-2,-82,17),(-5,-78,14),(2,-86,13),(-6,-84,10),(3,-79,10)],seed=36,bed=.5)
west=big(Ering.intersection(Polygon([(-70,-112),(-30,-128),(-8,-150),(12,-172),(0,-180),(-70,-140)])).difference(area_('way/590892220').buffer(1)).difference(PIER.buffer(1.5))); rock('dokdo-dock-rock','독도 부속 바위',west,8,cell=1.1,size=2.,edge=(1,4),seed=37)
for i,(k,h) in enumerate((('way/456788703',12),('way/456788727',9),('way/456788706',8),('way/456788687',6),('way/456788704',5),('way/456788678',6),('way/456788682',6),('way/456788691',5),('way/456788702',4),('way/1314616710',4),('way/1582542819',3),('way/1582542815',3),('way/1427056849',4),('way/1417231662',3),('way/456788688',3))): rock(f'dokdo-islet-{i+1}','독도 부속 바위',poly(k),h,seed=40+i,cell=1.1 if h>7 else .9,size=2. if h>7 else 1.5)
shelf=SHELF.intersection(Wring); c=np.round(np.array(big(shelf).centroid.coords[0]),1); isle('dokdo-shelf','서도 너럭바위',shelf,tuple(c),dict(spots=rel_([(-215,40,2.6),(-235,34,2.4),(-196,44,2.2),(-240,20,1.8),(-222,20,1.6),(-206,58,3.),(-226,58,4.),(-243,42,5.),(-256,20,3)],c),cell=1.4,size=2.4,edge=[.3,1.2],bed=.7,thick=[.8,1.8],mat='searock',turf=[2,99],seed=38,surf=1.),'너비는 지도, 높이는 추정')
def ground(id_,name,p,args,note=''):
    p=big(p); c=np.round(np.array(p.centroid.coords[0]),1); put(sid,*c,dict(id=id_,name=name,make='shingle',z=Z0,r=20,keep=1,clear=False,turn=-90,**(dict(note=note) if note else {}),args=dict(ring=loc(p,c,.5),**args)))
ground('dokdo-mongdol','독도 몽돌해안',beachE.buffer(4),dict(top=2.6,reach=12,cell=1.8,seed=4),'너비는 지도와 사진을 보고 정한 추정'); ground('dokdo-seodo-beach','서도 자갈밭',beachW.buffer(3),dict(top=2.2,reach=9,cell=1.8,seed=5),'너비는 지도와 사진을 보고 정한 추정')
# ---- built things stand on the ground that came out of the rock
dump_=lambda:None
from prev import load; import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector; import lib
if hasattr(lib,'flush'): lib.flush()
V,F,_=load(['dokdo-seodo','dokdo-dongdo','dokdo-mongdol','dokdo-seodo-beach','dokdo-shelf']); RM=RayMeshIntersector(trimesh.Trimesh(V,F,process=False))
def hz(p,r=1.0):
    p=np.asarray(p,float)[:,:2]; q=np.concatenate([p+d for d in np.array([(0,0),(r,0),(-r,0),(0,r),(0,-r)])]); z=np.full(len(q),.0); l,i,_=RM.intersects_location(np.c_[q,np.full(len(q),400.)],np.repeat([[0,0,-1.]],len(q),0),multiple_hits=False); z[i]=l[:,2]; return z.reshape(5,-1)
tour=json.load(open('../../public/dioramas/tours/tour-126106.json')); TP={p['osm']:(np.array(p['line']).reshape(-1,2)*[1,-1]) for p in tour['paths']}
def lay(q,c,step=2.):
    L=LineString(q); s=np.linspace(0,L.length,max(2,int(L.length/step)+1)); P=np.array([L.interpolate(t).coords[0] for t in s]); z=np.maximum(hz(P).max(0),2.4)+.2; k=np.ones(3)/3; z=np.maximum(z,np.convolve(np.pad(z,1,'edge'),k,'valid')); return [[round(float(a-c[0]),1),round(float(b-c[1]),1),round(float(h),1)] for (a,b),h in zip(P,z)]
zz=TP['way/614038781']; TP['way/614038781']=np.r_[zz[:9],[zz[a:a+4].mean(0) for a in range(9,len(zz)-7,2)],zz[-4:]]   # the short hairpins of the map would hang in the air, the ground here is not surveyed
c=(130.,-80.); PE=[(k,TP[k]) for k in('way/614758633','way/614758641','way/456788695','way/614036009','way/614036012','way/614038781','way/614055774','way/614057529','way/1417231663','way/1417231675','way/614758638')]; put(sid,*c,dict(id='dokdo-isabu-gil',name='독도이사부길',make='climb',z=Z0,r=8,keep=1,clear=False,turn=-90,note='자리는 지도, 높이는 만든 지형을 따랐고 동쪽 끝의 짧은 지그재그는 곧게 폈다',args=dict(paths=[lay(q,c) for k,q in PE],w=1.6)))
c=(-260.,120.); put(sid,*c,dict(id='dokdo-anyongbok-gil',name='독도안용복길',make='climb',z=Z0,r=8,keep=1,clear=False,turn=-90,args=dict(paths=[lay(TP['way/614047759'],c)],w=1.3)))
pc=np.array([-38.,-84.]); QR=lambda P:[[round(a-pc[0],1),round(b-pc[1],1),h] for a,b,h in P]; mp=lay([(43,-55.4),(35,-41),(42,-20.5),(46,-7)],pc)
put(sid,*pc,dict(id='dokdo-quay',name='독도 동도 접안시설',make='quay',z=Z0,r=40,keep=1,clear=False,turn=-90,note='윤곽과 길은 지도, 높이와 말뚝은 사진을 보고 정한 추정',args=dict(ring=loc(PIER,pc,.3),top=2.6,roads=[dict(path=QR([(-18,-97.5,2.62),(7,-99,3.),(21,-83.5,3.4),(43,-55.4,3.8)]),w=3.6),dict(path=mp,w=2.2)],gate=[[20.,-13.6,6.]])))
nc=np.round(np.array(NATO.centroid.coords[0]),1); put(sid,*nc,dict(id='dokdo-seodo-landing',name='서도나루터',make='quay',z=Z0,r=20,keep=1,clear=False,turn=-90,note='윤곽은 지도, 높이는 추정',args=dict(ring=loc(NATO,nc,.4),top=2.4,t=3.5,piles=8.)))
top=lambda a,b,r=4.:float(np.median(hz([(a,b)],r)))
bc=(150.,-65.); B=lambda x_,y_,rz,w,d,h,fl,mt,z=None:[round(x_-bc[0],1),round(y_-bc[1],1),rz,w,d,round((top(x_,y_) if z is None else z)+.3,1),h,fl,mt]
put(sid,*bc,dict(id='dokdo-light',name='독도등대',make='station',z=Z0,r=22,keep=1,clear=False,turn=-90,note='자리와 너비는 지도, 높이와 창 배열은 사진을 보고 정한 추정',args=dict(blocks=[B(168.3,-76.6,-10,11.5,12.4,9.6,3,'white'),B(162.5,-57.,-21.9,7.2,11.7,3.4,1,'white')],towers=[[16.2,-4.0,2.3,round(top(166.2,-69)+.3,1),12.6]],masts=[[29.,-23.,round(top(179,-88)-.5,1),round(top(179,-88)+20,1),1.9]],poles=[[23.,-26.,round(top(173,-91),1),7.]])))
put(sid,*bc,dict(id='dokdo-guard',name='독도경비대',make='station',z=Z0,r=20,keep=1,clear=False,turn=-90,note='자리와 너비는 지도, 높이와 창 배열은 사진을 보고 정한 추정',args=dict(blocks=[B(128.3,-63.,-11.3,13.6,18.4,7.6,2,'stone'),B(101.8,-69.2,-16,6.8,6.6,4.,1,'white')],masts=[[-18.,20.,round(top(132,-45)-.5,1),round(top(132,-45)+21,1),2.1]],poles=[[1.,-13.,round(top(151,-78),1),8.]])))
put(sid,*bc,dict(id='dokdo-sign-office',name='독도항로표지관리소',make='station',z=Z0,r=14,keep=1,clear=False,turn=-90,note='자리와 너비는 지도, 높이와 창 배열은 추정',args=dict(blocks=[B(193,-40.3,-10.3,13.4,13.4,7.2,2,'white')])))
put(sid,*bc,dict(id='dokdo-mangyangdae',name='망양대',make='station',z=Z0,r=8,keep=1,clear=False,turn=-90,note='자리는 지도, 모양은 추정',args=dict(blocks=[B(167.1,-181.,53.5,2.8,6.5,2.7,1,'white')],poles=[[16.,-114.,round(top(166,-179),1),7.]])))
lc=(-199.5,76.); put(sid,*lc,dict(id='dokdo-lodging',name='독도 주민숙소',make='station',z=Z0,r=12,keep=1,clear=False,turn=-90,note='자리와 층수는 지도, 높이와 창 배열은 추정',args=dict(blocks=[[0,0,9.,7.4,16.6,2.4,11.6,4,'white']])))

site=dict(main=dict(at=[-40,60],r=330,h=120),dist=800,still=False,infill=False,coast=[[[-900,-900],[900,-900],[900,900],[-900,900]]],skip=sorted({b['osm'] for b in tour['buildings']}),view=[185,-450,108,-8,50,44])
dump(site,f'sites/{sid}.json')
