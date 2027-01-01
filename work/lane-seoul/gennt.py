"""region, site and landmark entries of N Seoul Tower, from the frame whose origin is the axis of the tower"""
import json,sys,numpy as np
from shapely.geometry import Polygon,box,Point,LineString
from shapely.affinity import affine_transform
from shapely.ops import unary_union
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'; sys.path.insert(0,SC)
import land, namsanridge as NR
SID='tour-126535'; O=np.array([32.106,20.625]); A=15.3215; X_=np.array([np.cos(np.radians(A)),np.sin(np.radians(A))]); Y_=np.array([-X_[1],X_[0]])
G=lambda q:O+X_*q[0]+Y_*q[1]; L=lambda p:np.array([(np.asarray(p)-O)@X_,(np.asarray(p)-O)@Y_]); gl=lambda P:affine_transform(P,[X_[0],Y_[0],X_[1],Y_[1],*O])
def ring(P):
    Q=[]
    for x,y in np.array(P.exterior.coords)[:-1]:
        if not Q or np.hypot(x-Q[-1][0],y-Q[-1][1])>.15: Q.append([round(float(x),2),round(float(y),2)])
    return Q[:-1] if np.hypot(Q[0][0]-Q[-1][0],Q[0][1]-Q[-1][1])<.15 else Q
d=json.load(open(D+f'public/dioramas/tours/{SID}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]
AREA={a['osm']:Polygon([L(p) for p in xy(a['ring'])]).buffer(0) for a in d['areas'] if len(a['ring'])>6}; BLD={b['osm']:Polygon([L(p) for p in xy(b['ring'])]).buffer(0) for b in d['buildings']}
POD=BLD['relation/16474080'].buffer(0); PLZ=AREA['way/1214950319']
ST=NR.STEPS; lev=[13.30-NR.DROP*i for i in range(len(ST)+1)]; us=[-20.2]+[s[0]-.3 for s in ST]+[64.]
south=Polygon([(-20.2,36.2),(3.2,39.4),(9.4,36.4),(17.6,36.3),(19.8,36.),(15.8,45.2),(45.3,44.7),(52,47.5),(61.5,45.5),(69,47),(69,60),(61,66),(47,63.2),(30,68.5),(8,68.9),(-4.5,65.7),(-10.6,59.7),(-15.3,57.7),(-19.5,57.),(-20.1,42.4),(-20.4,42.4)]).buffer(0)
D_=[]      # name, outline, level, paving, wall
for k in range(len(lev)):
    q=south.intersection(box(us[k],30,us[k+1],75)); q=max(q.geoms,key=lambda a:a.area) if hasattr(q,'geoms') else q; D_.append((f's{k}',q,lev[k],'blockpaver','ashlar'))
D_.append(('court',Polygon([(-23.75,42.2),(-23.2,57.2),(-25.,66.),(-26.5,71.),(-29,68.4),(-32,67.1),(-38.2,67.1),(-46.1,66),(-47,60.3),(-46.3,53.5),(-41.5,50.7),(-35.9,50.7),(-25.6,49.2),(-25.4,42.2)]),14.8,'asphalt','ashlar'))
D_.append(('walk',Polygon([(-3.,76.2),(9.1,85.2),(11.4,82.8),(14.3,79.5),(10.,75.8),(0.,73.)]),8.2,'deckwood','ashlar'))
D_.append(('terrace',Polygon([(11.4,82.8),(9.3,85.4),(17.8,89),(28.5,88.4),(57.,73.6),(56.1,68.4),(62.4,65.4),(61.,66.6),(50.,68.),(30.,74.8),(14.3,79.5)]).buffer(0),6.7,'deckwood','ashlar'))
D_.append(('eastyard',Polygon([(30.3,-18.5),(30.3,4.),(50.4,4.),(50.4,-18.5)]),-5.,'blockpaver','ashlar'))
D_.append(('lowyard',Polygon([(50.6,-18.5),(50.6,-3.),(73.,-5.),(73.,-18.5)]),-6.9,'courtpave','ashlar'))
D_.append(('steps',Polygon([(30.2,-28.8),(30.2,-18.7),(73.,-18.7),(73.,-26.8),(47.,-26.8),(47.,-28.8)]),-7.5,'blockpaver','ashlar'))
D_.append(('parking',Polygon([(-37.4,-27.),(-16,-27.),(-16,-43),(-37.4,-43)]),-5.6,'asphalt','ashlar'))
D_.append(('yard',Polygon([(-66.6,-8.),(-49.7,-10.2),(-38.3,-8.5),(-38.3,5.),(-42.,8.),(-43.,17.),(-58.,22.),(-58.,2.),(-68.,2.)]),-3.2,'courtpave','none'))
D_.append(('grass',Polygon([(-38.4,-24.),(-58,-20.5),(-72,-18),(-77,-7.5),(-66.8,-8.2),(-49.7,-10.4),(-38.4,-8.7)]),-2.9,'lawn','none'))
rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450.)
# path in front of the beacon mounds and the yards of the cable car
bea=BLD['way/378371654']; bc=np.array(bea.centroid.coords[0]); m=np.array(bea.minimum_rotated_rectangle.exterior.coords); e=m[1:]-m[:-1]; e=e[np.argmax(np.hypot(*e.T))]; BA=float(np.degrees(np.arctan2(e[1],e[0])))%180; BA=BA-180 if BA>90 else BA; print('beacon uv',bc.round(1),'angle',round(BA,1),'size',np.hypot(*(m[1:]-m[:-1]).T).round(1))
PATH=13.85; R=lambda a:np.array([[np.cos(np.radians(a)),-np.sin(np.radians(a))],[np.sin(np.radians(a)),np.cos(np.radians(a))]])
fp=lambda P,c,a:Polygon([c+R(a)@np.array(p) for p in P]); D_.append(('beaconpath',fp([(-13,-9.5),(13,-9.5),(13,-2.4),(-13,-2.4)],bc,BA),PATH,'courtpave','none'))
CO,CA=L((-38.6,139.1)),11.2
LV=[(q,z) for _,q,z,_,_ in D_]+[(POD.buffer(-3.).difference(box(-16,27,10,40)),-7.5),(fp([(-9,2.6),(9,2.6),(9,9),(-9,9)],bc,BA),9.6),(fp([(-7,-14),(3,-14),(3,2),(-7,2)],CO,CA),12.5),(fp([(-7,3),(3,3),(3,22),(-7,22)],CO,CA),9.5),(fp([(7,-4),(17,-4),(17,24),(7,24)],CO,CA),1.5)]
pins=[]
for x in np.arange(-150,175,12.):
    for y in np.arange(-90,235,12.):
        p=Point(L((x,y))); n=float(rel.at(x,y)); ds=np.array([q.distance(p) for q,_ in LV]); zs=np.array([z for _,z in LV])
        ridge=np.clip(1-LineString([(-60,-10),(-20,20),(-30,60),(bc[0],bc[1]),(CO[0],CO[1])]).distance(p)/75,0,1); base=n+4.2*ridge**.7
        w=1/(np.maximum(ds,.05)/7)**3; w0=(7/24)**3; z=(w@zs+w0*base)/(w.sum()+w0)
        if abs(z-n)>.05: pins.append([float(x),float(y),round(float(z),2)])
region={"name":"남산서울타워","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[ring(gl(box(-90,-50,75,170)))],"only":["-"],"skip":["relation/16474080","way/238866254","way/1214950318","way/304260844","way/468254355","way/378371654","way/1555991263","way/1214950319","way/1214950314","way/1214950315","way/1214950320","way/1214950313"],"style":"gung","soil":False,"face":-90,"pins":pins,
 "decks":[{"ring":ring(gl(q)),"z":round(z-.14,2),"wall":w} for _,q,z,_,w in D_]}
json.dump(region,open(SC+'regions/namsan-tower.json','w'),ensure_ascii=False,indent=1)
BEDS=[{"ring":ring(gl(q.buffer(-.01))),"mat":mat,"sharp":1} for _,q,z,mat,_ in D_]
PLANT=[]; TAKEN=[]
def put(u,v,kind,s): q=G((u,v)); PLANT.append([round(float(q[0]),1),round(float(q[1]),1),kind,round(float(s),2)]); TAKEN.append((u,v))
def scatter(P,n,kind,s,gap=2.6,seed=1,keep=None):
    r=np.random.default_rng(seed); q=P if hasattr(P,'contains') else Polygon(P); x0,y0,x1,y1=q.bounds; k=0
    for _ in range(n*40):
        u,v=r.uniform(x0,x1),r.uniform(y0,y1)
        if q.contains(Point(u,v)) and (keep is None or not keep.contains(Point(u,v))) and all(np.hypot(u-a,v-b)>gap for a,b in TAKEN): put(u,v,kind,r.uniform(*s)); k+=1
        if k==n: break
KEEP=unary_union([q.buffer(4. if n in('court','s0','s1') else 2.) for n,q,_,_,_ in D_]+[POD.buffer(3.),fp([(-13,-17),(13,-17),(13,-2),(-13,-2)],bc,BA),fp([(-10,-8),(10,-8),(10,4),(-10,4)],bc,BA),fp([(-13,-19),(18,-19),(18,25),(-9,25)],CO,CA),*[b.buffer(2.) for b in BLD.values()]])
scatter([(-13,60.),(-4.5,67),(8,70.4),(30,70.2),(48,65),(60,68),(30,73),(12,77),(-1,71.5),(-16,64.)],20,'broadleaved',(.5,.8),3.6,1); scatter([(-13,60.),(-4.5,67),(8,70.4),(30,70.2),(48,65),(56,66.5),(30,72),(12,76),(-1,71.)],30,'broadleaved',(.2,.32),1.8,2)
def big(u,v,R_,z=None):       # one broad crown made of four trees
    a0=(u*7+v*3)%6.28
    for i in range(4): q=G((u+R_*.46*np.cos(a0+i*1.571),v+R_*.46*np.sin(a0+i*1.571))); PLANT.append([round(float(q[0]),2),round(float(q[1]),2),"broadleaved",round(R_*.172+.06*(i%2),2)]+([z] if z is not None else []))
    TAKEN.append((u,v))
big(-1.1,40.3,6.,12.4); big(17.1,43.4,5.6,10.6); big(19.,21.5,2.6,14.2)
for u,v,R_ in((-14.,66.5,6.),(-3.,70.5,6.),(11.,73.,5.5),(27.,71.6,5.5),(40.,66.5,6.),(31.,44.,7.),(29.,33.,6.),(-23.,30.,6.),(-29.5,41.5,5.5),(-30.,36.,6.5),(3.,88.,6.)): big(u,v,R_)
ROUND=unary_union([Point(0,0).buffer(73),Point(L((-38.,11.1))).buffer(36),Point(CO).buffer(38),Point(bc).buffer(17)])
SOUTH=box(-40,-46,30,-26); BIG=unary_union([Point(u,v).buffer(4.6) for u,v in TAKEN[-15:]])
scatter(ROUND.difference(SOUTH),420,'broadleaved',(.85,1.25),4.1,21,unary_union([KEEP,BIG])); scatter(ROUND.difference(SOUTH),60,'pine',(.8,1.1),3.6,22,KEEP); scatter(box(-15,-46,30,-31),16,'broadleaved',(.5,.75),3.6,23,KEEP)
PATHS=[f'way/{i}' for i in(383097726,394102602,1363800363,1363800364,1555991260,1555991259,1555991258,394102604)]
V=lambda e,t:[round(float(v),1) for v in(*G(e[:2]),e[2],*G(t[:2]),t[2])]
site={"main":"namsan-tower","skip":PATHS,"towers":False,"view":V((196,222,158),(-4,8,103)),"hour":10.2,"trees":17000,"pine":.14,"height":{"way/1554015589":3.2,"way/1554015590":3.,"way/1554014025":3.,"way/1573887524":3.,"way/1214950311":3.,"way/1214950312":3.},"beds":BEDS,"plant":PLANT}
json.dump(site,open(SC+f'sites/{SID}.json','w'),ensure_ascii=False,indent=1)
def e_(id,name,make,args={},p=(0,0),z=0.,turn=0.,**k): q=G(p); return {"id":id,"name":name,"make":make,"from":[SID,round(float(q[0]),2),round(float(q[1]),2)],"face":round(-90+A+turn,2),"args":args,**({"z":round(z,2)} if z is not None else {}),**k}
K=dict(clear=False); pc=np.array(BLD['way/1555991263'].centroid.coords[0]); mc=L((-38.,11.1))
ENT=[e_("namsan-tower","남산서울타워","seoultower",r=32,note="탑의 높이와 지름, 층의 자리는 항공 사진 한 장과 전망대 사진의 시점을 풀어 읽었다. 2025년에 걷어낸 탑신의 안테나 받침은 만들지 않았다"),e_("namsan-podium","","towerpodium",r=50,skip=["relation/16474080"],note="남쪽과 서쪽 면은 멀리서 찍은 사진 한 장으로 어림했다",**K),e_("namsan-plaza","","towerplaza",r=70,**K),
 e_("namsan-mast","","relaymast",p=mc,turn=-16.5,r=32,skip=["way/238866254","way/1214950318"],**K),
 e_("namsan-palgak","남산 팔각정","namsanpavilion",{"spec":{"w":8.6,"d":8.6,"nx":1,"ny":1,"sides":8,"roof":"moim","steps":0,"col":3.3,"base":.42,"over":2.1,"front":"O","ridge":"white"}},p=pc,z=14.8,turn=90,skip=["way/1555991263"]),
 e_("namsan-beacon","목멱산 봉수대","beaconmounds",p=bc,z=PATH,turn=BA,r=13,skip=["way/378371654"]),
 e_("namsan-cablecar","남산케이블카","namsancablecar",p=CO,turn=CA,r=34,skip=["way/304260844","way/468254355"],**K)]
f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "namsan-tower"' in l); T=[l for l in T if '"id": "namsan-' not in l]; T[i:i]=[json.dumps(x,ensure_ascii=False)+',' for x in ENT]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
print('pins',len(pins),'beds',len(BEDS),'plants',len(PLANT),'decks',len(region['decks']),'palgak',pc.round(1),'cable',CO.round(1))
