"""region, site and landmark entries of the National Museum of Korea, from the frame of its front wall"""
import json,os,sys,numpy as np
from shapely.geometry import Polygon,box,Point,LineString
from shapely.affinity import affine_transform
from shapely.ops import unary_union
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'; sys.path.insert(0,SC)
import land
SID='tour-129703'; O=np.array([12.23,283.65]); X_=np.array([271.63-12.23,266.42-283.65]); X_/=np.linalg.norm(X_); Y_=np.array([-X_[1],X_[0]]); A=float(np.degrees(np.arctan2(X_[1],X_[0])))
U=5.2; LOW=.7; PROM=0.; WATER=-.72
G=lambda q:O+X_*q[0]+Y_*q[1]; L=lambda p:np.array([(np.asarray(p)-O)@X_,(np.asarray(p)-O)@Y_]); gl=lambda P:affine_transform(P,[X_[0],Y_[0],X_[1],Y_[1],*O])
r2=lambda P:[[round(float(x),2),round(float(y),2)] for x,y in P]; ring=lambda P:r2(np.array(P.exterior.coords)[:-1])
d=json.load(open(D+f'public/dioramas/tours/{SID}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]
AREA={a['osm']:Polygon(xy(a['ring'])).buffer(0) for a in d['areas'] if len(a['ring'])>6}; BLD={b['osm']:Polygon(xy(b['ring'])).buffer(0) for b in d['buildings']}
pond=AREA['relation/5685380']; pond=Polygon(pond.exterior).buffer(2).buffer(-2); isle=AREA['way/382079364'].buffer(3,join_style='round').buffer(-3).buffer(.6)
import museumgrounds as MG
PL_=Polygon(MG.POND+MG.QUAY[1:-2]).buffer(0); pond=gl(PL_)
RI,LE=[tuple(p) for p in MG.RIGHT],[tuple(p) for p in MG.LEFT]
off=lambda P,o:[tuple(p) for p in np.array(LineString(P).parallel_offset(o,'left').coords)]
# level pieces of ground in the frame of the wall: outline and height above the upper court
D_={}
D_['court']=([(7.5,-52.1),(67.8,-46.5),(67.8,-52.4),(72.,-55.5),(152.,-49.),(158.,-44.),(296.,-41.),(300.,-36.),(300.,112.),(-112.,112.),(-112.,2.4),(-95.4,2.4),(-95.4,-30.7),(-60.,-29.6),(-60.,-41.),(-27.,-41.),(-27.,-40.9),(3.4,-40.9)],0.)
D_['bank']=([*MG.CURVE[:-1],(51.2,-77.1),(59.2,-79.1),(65.4,-82.1),(67.1,-81.),(79.6,-94.3),(87.3,-90.6),(94.9,-86.1),(103.,-81.6),(113.,-71.),(98.3,-74.5),(89.,-81.5),(69.,-60.8),(72.,-55.6),(67.6,-52.5),(67.6,-46.9),(7.5,-52.4),(-7.7,-57.5),(-12.9,-59.4),(-26.8,-70.8),(-31.5,-76.9),(-38.3,-86.7),(-40.,-90.8),(-41.3,-94.1),(-43.1,-102.9),(-37.2,-113.7)],MG.MID)
D_['roof']=([(-73,-102),(-77,-115),(-132,-122),(-133,-119),(-137,-119),(-142,-110)],-3.25)
D_['landing']=([(-42.8,-70.4),(-33.4,-61.2),(-34.6,-50.),(-27.,-46.2),(-75.,-46.),(-75.,-71.),(-62.,-71.),(-55.2,-75.),(-44.6,-71.6)],-3.)
D_['tubs']=([(-44.9,-72.),(-50.,-82.8),(-57.7,-104.4),(-61.5,-104.4),(-55.6,-91.),(-50.,-77.6)],-2.62)
D_['lowbed']=([(-33.3,-60.9),(-20.2,-52.2),(-19.8,-46.5),(-26.8,-46.2),(-34.3,-50.2)],-1.78)
D_['highbed']=([(-19.8,-51.9),(-12.2,-47.9),(3.2,-41.1),(-26.8,-41.1),(-26.8,-45.9),(-19.8,-46.2)],.42)
D_['terrace']=([(-94.9,-30.2),(-.9,-27.4),(-.8,-25.2),(-4.3,-25.2),(-4.3,-19.8),(-.8,-19.8),(-.5,-14.9),(-.5,-.2),(-23.,-.2),(-23.,2.3),(-94.9,2.3)],1.3)
for n,(a,b,c,e) in enumerate(MG.TEABOX): D_[f'box{n}']=([(a+.3,b+.3),(c-.3,b+.3),(c-.3,e-.3),(a+.3,e-.3)],MG.PROM+.33)
D_['longbed']=([(122.4,-13.2),(221.6,-13.2),(221.6,-3.8),(122.4,-3.8)],.40)
WD=Polygon([*MG.CURVE,(52.,-84.),(40.,-110.),(0.,-125.),(-20.,-124.)]).buffer(0).union(PL_.buffer(7.5).intersection(Polygon([(-42,-128),(-31.1,-124.05),(-20,-122),(20,-140),(60,-150),(90,-140),(112,-126),(112,-178),(-50,-178)]))).difference(PL_.buffer(.3)); WD=max(WD.geoms,key=lambda q:q.area) if hasattr(WD,'geoms') else WD; D_['walk']=(list(WD.exterior.coords)[:-1],MG.PROM)
LC=Polygon([(-82,-121.4),(-60,-113.3),(-43.2,-103.),(-41.3,-94.),(-38.2,-86.5),(-49.1,-81.7),(-49.95,-82.8),(-57.6,-104.5),(-61.7,-105.),(-55.6,-91),(-50,-77.6),(-55.2,-75.),(-62.2,-71.1),(-75,-71),(-76,-100)]).buffer(0).difference(unary_union([Polygon(D_[k][0]).buffer(.02) for k in('roof','tubs','landing','bank')])); LC=max(LC.geoms,key=lambda q:q.area) if hasattr(LC,'geoms') else LC; D_['lowcourt']=([tuple(p) for p in LC.exterior.coords][:-1],MG.LOW)
WK={'court':{'wall':'ashlar'}}
PO={k:gl(Polygon(p).buffer(0)) for k,(p,_) in D_.items()}; up=PO['court']
rel=land.Relief(d['origin']['lat'] if isinstance(d['origin'],dict) else d['origin'][0],d['origin']['lon'] if isinstance(d['origin'],dict) else d['origin'][1],450.)
lowcourt=gl(Polygon([(-84,-122),(-60,-113),(-44,-107),(-38,-90),(-26,-62),(0,-48),(-26,-44),(-76,-44),(-77,-100)])); stairs_=gl(Polygon(RI+LE[::-1]))
sm=lambda v,a,b:(lambda w:w*w*(3-2*w))(np.clip((v-a)/(b-a),0,1)); pins=[]
for x in np.arange(-150-12*3,420,12.):
    for y in np.arange(30,450,12.):
        p=Point(x,y); u,v=L((x,y)); n=float(rel.at(x,y)); dp=pond.distance(p); z=n
        if v<20: z=LOW+(n-LOW)*sm(lowcourt.distance(p),8,60) if u<30 else n
        w=sm(dp,15,70 if u>100 else 46); z=PROM+(z-PROM)*w if dp<75 and up.distance(p)>.01 and lowcourt.distance(p)>6 else z
        q=up.distance(p)
        if q>0 and (u>125 or v>0): z=(U-.05)+(z-U+.05)*sm(q,13,60)
        if up.contains(p): z=U-.06 if v>-34 else PROM
        if v>-36 and v<-26 and u<-60: z=U-.05+(n-U+.05)*sm(-u,62,112)
        if dp<15 and not PL_.contains(Point(u,v)) and v<-20: z=PROM
        if isle.contains(p) or isle.distance(p)<9 and pond.contains(p): z=.15
        if abs(z-n)>.04: pins.append([float(x),float(y),round(float(z),2)])
inner=unary_union([gl(box(-114,-130,300,114)),box(-140,95,110,260)])
PATHS=[p['osm'] for p in d['paths'] if p.get('osm') and (lambda q:LineString(q).intersection(inner).length>.45*LineString(q).length)(xy(p['line']))]
WALLS=["way/1148427374","way/1148427375","way/1148427376","way/382079376"]
CR=np.array(ring(PO['court'])); own=LineString([(-60.,-41.),(-27.,-41.),(3.4,-40.9),(7.5,-52.1),(67.8,-46.5),(67.8,-52.4),(72.,-55.5),(152.,-49.),(158.,-44.),(296.,-41.),(300.,-36.)]).buffer(.6); WK['court']['edges']={str(i):'none' for i in range(len(CR)) if own.contains(Point(L((CR[i]+CR[(i+1)%len(CR)])/2)))}; print(WK['court']['edges'])
region={"name":"국립중앙박물관","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[ring(gl(box(-112,-50,296,112)))],"only":["-"],"skip":["relation/5685380","way/382079364","way/168364800","way/382079395","way/382079397","way/382079399","way/382079393","way/1591327876","way/1591327875","way/1591327878","way/1136701068","way/1214947852","way/1148427377","way/306203111",*WALLS],"style":"gung","soil":False,"face":-94,"pins":pins,"height":{"way/307680462":17.,"way/680353177":9.},"facade":{"way/307680462":["glass",.35],"way/680353177":["glass",.2]},
 "decks":[{"ring":ring(p),"z":round(U+D_[k][1]-.02,2),**WK.get(k,{"wall":"none"})} for k,p in PO.items() if k not in('lowbed','highbed','terrace','longbed')]+[{"ring":ring(PO[k]),"z":round(U+D_[k][1]-.02,2),"wall":"none"} for k in('lowbed','highbed','terrace','longbed')],
 "channels":[{"ring":ring(pond.simplify(.12)),"holes":[ring(isle.simplify(.1))],"top":WATER,"depth":.7}]}
json.dump(region,open(SC+'regions/museum-yongsan.json','w'),ensure_ascii=False,indent=1)
BEDS=[]; PLANT=[]; rg=np.random.default_rng(17); TAKEN=[]
def bed(P,mat,**k):
    P=P if isinstance(P,Polygon) else gl(Polygon(P).buffer(0))
    for q in(P.geoms if hasattr(P,'geoms') else [P]):
        if q.area>2: BEDS.append({"ring":ring(q.simplify(.05)),"mat":mat,"sharp":1,**k})
def put(u,v,kind,s): q=G((u,v)); PLANT.append([round(float(q[0]),1),round(float(q[1]),1),kind,round(float(s),2)]); TAKEN.append((u,v))
def scatter(P,n,kind,s,gap=2.6,seed=1):
    r=np.random.default_rng(seed); q=Polygon(P); x0,y0,x1,y1=q.bounds; k=0
    for _ in range(n*40):
        u,v=r.uniform(x0,x1),r.uniform(y0,y1)
        if q.contains(Point(u,v)) and all(np.hypot(u-a,v-b)>gap for a,b in TAKEN): put(u,v,kind,r.uniform(*s)); k+=1
        if k==n: break
loc=lambda P:affine_transform(P,(lambda M:[M[0,0],M[0,1],M[1,0],M[1,1],*(-M@O)])(np.array([X_,Y_])))
pl=loc(pond); bed(gl(WD.buffer(-.02)),'courtpave')
path=LineString([(-37.8,-106.),(-34.6,-94.5),(-27.,-80.6),(-18.,-71.6),(-9.,-65.2),(2.,-60.9),(16.,-57.6),(32.,-57.),(51.,-57.9),(56.,-59.5),(66.,-62.5),(84.,-83.5),(90.,-85.5),(103.,-78.)]).buffer(1.25,join_style='mitre')
mid=Polygon(D_['bank'][0]).buffer(-.3); bed(gl(mid.difference(path).buffer(0)) if 0 else gl(Polygon(D_['bank'][0]).buffer(-.35)),'duff'); bed(gl(path.intersection(mid).buffer(0)),'courtpave',up=.10); bed([(68.,-61.5),(88.6,-83.),(98.,-75.6),(98.5,-79.),(88.,-87.5),(80.,-91.),(68.5,-78.5),(62.,-76.),(61.5,-66.)],'courtpave',up=.12)
bed(gl(LC.buffer(-.02)),'courtpave')
bed(Polygon(D_['landing'][0]).buffer(-.02) and gl(Polygon(D_['landing'][0])),'courtpave')
for k in('tubs','lowbed','highbed','terrace','box0','box1'): bed(gl(Polygon(D_[k][0]).buffer(-.05)),'duff')
bed([(-94.,-14.),(-34.5,-14.6),(-5.,-15.),(-5.,-.3),(-23.,-.3),(-23.,2.2),(-94.,2.2)],'courtpave',up=.10); bed([(-46.5,-26.),(-34.5,-25.6),(-4.4,-24.9),(-4.4,-20.1),(-34.,-19.),(-46.5,-19.)],'courtpave',up=.10)
CB=Polygon(D_['court'][0]).buffer(0).difference(unary_union([box(-.2,-40.4,299,0),box(-60,-40.4,0,-31),box(-113,-.1,263,113),box(262,7,294,66),Polygon(D_['terrace'][0]).buffer(.6)])).buffer(-.01); [bed(gl(q),'courtpave') for q in(CB.geoms if hasattr(CB,'geoms') else [CB]) if q.area>6]; bed(gl(Polygon(D_['roof'][0]).buffer(-.3)),'courtpave')
bed([(156,-29),(272,-16.4),(290,-17),(294,-23),(289,-27),(285,-34),(141,-35)],'lawn')
bed([(296.5,-5.),(222.5,-.3),(262.,-.3),(296.5,6.)],'courtpave') if 0 else None
IS=loc(isle); bed(gl(IS.buffer(-.55)),'duff'); RO=unary_union([LineString([L(p) for p in xy(p_['line'])]).buffer(2.) for p_ in d['paths'] if p_['osm'] not in PATHS and len(p_['line'])>2])
far=PL_.buffer(46).intersection(Polygon([(-34,-128),(-20,-122),(60,-130),(103,-82),(150,-49.6),(190,-44),(190,-230),(-60,-230),(-60,-134)])).difference(unary_union([WD.buffer(.3),PL_.buffer(1.2),Polygon(D_['bank'][0]).buffer(.5),RO,*[loc(b).buffer(1.) for b in BLD.values() if loc(b).distance(PL_)<60]]))
for q in(far.geoms if hasattr(far,'geoms') else [far]): q.area>25 and bed(gl(Polygon(q.exterior)),'lawn')
# pines stand in a line on the bank, smaller trees and bushes between them
for u,v,s in MG.PINES+MG.LOWPINES: TAKEN.append((u,v))
for u,v,s in((24.6,-54.,.62),(28.4,-52.8,.7),(32.6,-54.4,.58),(36.6,-52.4,.72),(40.8,-54.,.62),(45.,-51.8,.7),(49.4,-53.6,.6),(53.,-50.8,.66),(58.6,-50.4,.6),(64.,-50.,.55)): put(u,v,'broadleaved',s)
scatter([(-31,-95),(-22,-79),(-12,-71.2),(0,-64),(20,-59.6),(20,-58.9),(0,-62.6),(-12,-68.6),(-24,-78.6),(-32,-94)],12,'broadleaved',(.24,.36),1.8,3); scatter([(20,-55.6),(54,-55.8),(54,-50.4),(20,-52.6)],14,'broadleaved',(.26,.42),1.9,4); scatter([(-20,-65),(2,-53.5),(20,-52.5),(20,-55.8),(2,-59.4),(-18,-69.5)],12,'broadleaved',(.26,.4),1.9,5); scatter([(20,-61),(54,-62),(54,-59.6),(20,-59.2)],9,'broadleaved',(.2,.3),1.8,6)
for u,v,s in((-52.4,-83.6,.42),(-55.3,-91.5,.44),(-58.,-100.4,.40),(-30.4,-56.2,.5),(-24.4,-50.8,.55),(-15.6,-46.4,.5),(-8.,-43.6,.52),(-22.,-43.6,.6)): put(u,v,'needleleaved',s)
scatter([(-92,-29),(-50,-28.4),(-50,-20.5),(-92,-20.5)],9,'needleleaved',(.4,.6),4.,10); scatter([(-32,-18.6),(-6,-16.6),(-6,-15.6),(-32,-17.)],8,'broadleaved',(.22,.3),2.2,11); scatter([(-74,-40.2),(-28,-40.2),(-28,-42.2),(-74,-42.2)],0,'broadleaved',(.2,.3),2.,12)
scatter([(150,-33),(282,-32),(286,-25),(272,-19),(160,-29)],14,'broadleaved',(.55,.8),7.,13); scatter([(150,-33),(282,-32),(286,-25),(272,-19),(160,-29)],8,'needleleaved',(.7,.95),6.,14)
scatter([(34,-131),(40,-130),(58,-140),(76,-141.5),(78,-149),(60,-154),(46,-154),(40,-146),(33,-141)],26,'broadleaved',(.2,.34),2.1,15); scatter([(42,-133),(74,-142),(74,-150),(50,-152),(42,-142)],7,'needleleaved',(.45,.62),3.6,16)
LW=[q for q in(far.geoms if hasattr(far,'geoms') else [far]) if q.area>60]
for n,q in enumerate(LW): scatter(list(q.buffer(-2.).exterior.coords) if q.buffer(-2.).geom_type=='Polygon' and not q.buffer(-2.).is_empty else [(0,0),(1,0),(1,1)],int(q.area/95),'broadleaved',(.5,.85),5.5,40+n)
site={"main":"nmk","skip":PATHS,"empty":[ring(gl(box(-112,-42,298,112))),ring(gl(Polygon([(-86,-124),(-60,-116),(-36,-112),(-20,-100),(50,-88),(80,-97),(106,-82),(150,-52),(150,-38),(-112,-38)])))],"view":None,"hour":10.6,"beds":BEDS,"plant":PLANT,"reeds":[ring(gl(Polygon([(30,-138),(33,-131),(38,-129.4),(44,-133),(40,-141),(46,-153),(43,-153)])))],"reed":.95,"fresh":True}
V=lambda e,t:[round(float(v),1) for v in(*G(e[:2]),e[2]+U,*G(t[:2]),t[2]+U)]; site["view"]=V((6.,-168,4.2),(66,-20,8.))
json.dump(site,open(SC+f'sites/{SID}.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,args={},p=(0,0),z=0.,turn=0.,**k): q=G(p); return {"id":id,"name":name,"make":make,"from":[SID,round(float(q[0]),2),round(float(q[1]),2)],"face":round(-90+A+turn,2),"args":args,**({"z":round(U+z,2)} if z is not None else {}),**k}
K=dict(clear=False)
ENT=[e("nmk","국립중앙박물관","museumyard",skip=["way/168364800"],r=170,note="벽과 통창, 계단, 유리 벽의 자리와 높이는 방문객 사진 열세 장의 시점을 함께 풀어 읽었다. 지붕과 북쪽 면은 지도의 윤곽에서 추정했다"),e("nmk-west","국립중앙박물관 서관","museumwest",r=60,**K),e("nmk-east","국립중앙박물관 동관","museumeast",r=110,**K),
 e("nmk-stairs","","museumstairs",r=60,**K),e("nmk-bank","","museumbank",r=90,**K),e("nmk-court","","museumcourt",r=150,**K)]
pc=np.array(L(BLD['way/382079399'].centroid.coords[0])); ENT.append(e("nmk-celadon","청자정","celadonpavilion",p=pc,z=MG.WATER+2.53,r=8,skip=["way/382079399"],**K))
bc=np.array(L(BLD['way/382079393'].centroid.coords[0])); ENT.append(e("nmk-bosingak","옛 보신각 동종","museumbell",p=bc,z=None,flat=9,skip=["way/382079393"],**K))
PG={'안흥사오층석탑':dict(base=[[2.3,.25],[1.9,.75],[2.1,.14]],body=[[1.15,1.1],[1.0,.38],[.9,.32],[.8,.28],[.7,.25]],roof=[2.0,1.8,1.6,1.4,1.2],t=.12,rise=.22,finial=.5),
 '홍제동 오층석탑':dict(base=[[1.9,.22],[1.5,.60]],body=[[1.0,.95],[.86,.40],[.76,.36],[.66,.30],[.56,.26]],roof=[1.7,1.5,1.32,1.14,.96],t=.11,rise=.2,finial=.0),
 '천수사오층석탑':dict(base=[[2.0,.22],[1.6,.70],[1.8,.12]],body=[[1.0,.9],[.88,.34],[.78,.30],[.68,.26],[.58,.22]],roof=[1.75,1.56,1.36,1.18,1.],t=.11,rise=.2,finial=.5),
 '원주 영전사지 보제존자탑':dict(base=[[2.6,.28],[2.1,.7],[2.3,.14],[1.5,.95],[1.7,.14]],body=[[.95,.85],[.84,.32],[.74,.28]],roof=[1.7,1.48,1.28],t=.13,rise=.24,finial=.7),
 '갈항사삼층석탑':dict(base=[[2.6,.25],[2.2,.5],[2.35,.12],[1.6,.9],[1.8,.12]],body=[[1.05,.95],[.9,.36],[.78,.32]],roof=[1.85,1.62,1.4],t=.14,rise=.24,finial=.2),
 '남계원칠층석탑':dict(base=[[3.3,.3],[2.6,1.0],[2.9,.18]],body=[[1.55,1.1],[1.4,.52],[1.3,.48],[1.2,.44],[1.1,.40],[1.,.36],[.9,.33]],roof=[2.5,2.3,2.15,2.0,1.85,1.7,1.55],t=.17,rise=.26,finial=.5)}
ex=json.load(open('~/.cache/msa-diorama/osmx/tour-129703.json'))
for n,p in enumerate(q for q in ex['points'] if q['name'] in PG): ENT.append(e(f"nmk-pagoda{n}",p['name'],"pagoda",PG[p['name']],p=L(p['p']),z=None,flat=5,**K))
def write():
    f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "nmk"' in l); T=[l for l in T if '"id": "nmk' not in l]; T[i:i]=[json.dumps(x,ensure_ascii=False)+',' for x in ENT]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
write(); print('pins',len(pins),'beds',len(BEDS),'plants',len(PLANT),'decks',len(region['decks']))
