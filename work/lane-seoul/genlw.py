"""region, site and landmark entries of Lotte World Tower"""
import json,sys,numpy as np
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'; sys.path.insert(0,SC)
import land, lotteground as G
SID='tour-2492348'; F0=.6; d=json.load(open(D+f'public/dioramas/tours/{SID}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]; ring=lambda P:[[round(float(x),2),round(float(y),2)] for x,y in np.asarray(P)]
K=G.plan(); BL=K['block']; rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450.); sm=lambda v,a,b:(lambda w:w*w*(3-2*w))(np.clip((v-a)/(b-a),0,1)); pins=[]
sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul'); import lw_roads
RD,RP,CROSS,ISLE,hz=lw_roads.build(d,rel,xy,G,F0,BL); print('roads',len(RD),'crossings',len(CROSS),'islands',len(ISLE))
import cityroads; zmesh=cityroads.lie([o[3] for o in RD])      # the ground has to stay under the road as it is drawn, not as the map lies
for x in np.arange(-438,444,12.):
    for y in np.arange(-438,444,12.):
        p=Point(x,y); n=float(rel.at(x,y)); q=p.distance(BL); z=F0-.13; z=z+(n-z)*sm(q,16,60)
        e=RP.distance(p); z=min(z,min(hz(x,y),F0+float(zmesh([[x,y]])[0]))-.24)*(1-sm(e,9,18))+z*sm(e,9,18) if e<18 else z
        if abs(z-n)>.04: pins.append([float(x),float(y),round(float(z),2)])
PATHS=[p['osm'] for p in d['paths'] if p.get('osm') and len(p['line'])>2 and (lambda l:l.intersection(BL.buffer(1)).length>.6*l.length)(LineString(xy(p['line'])))]
AREAS=[a['osm'] for a in d['areas'] if a.get('osm') and len(a['ring'])>6 and a['kind']!='water' and Polygon(xy(a['ring'])).buffer(0).within(BL.buffer(3))]
B=[f'way/{i}' for i in(914963586,879571752,888605473,879798703,879798704,879798705,879798706,878620802,357630220,357630219,1173555915,1173555916,802071228,522900260)]
region={"name":"롯데월드타워","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[ring(BL.exterior.coords[:-1])],"only":["-"],"skip":sorted(set(AREAS+B)),"style":"gung","soil":False,"face":-90,"pins":pins,
 "height":{"way/26281660":38.,"way/606461832":52.,"way/801844454":116.,"way/801844455":79.,"way/801844456":108.,"way/1417968061":148.,"way/1417968062":89.,"way/503503952":126.,"way/1423917781":130.,"way/357631365":38.,"way/868662287":22.,"way/1459210410":34.},
 "facade":{"way/1417968061":["glass",.9],"way/801844454":["apt",.5],"way/503503952":["glass",.15],"way/1423917781":["glass",.1],"way/1459210410":["glass",.2],"way/606461832":["office",.5],"way/801844455":["office",.3],"way/801844456":["office",.7]},
 "decks":[{"ring":ring(BL.buffer(-.15).exterior.coords[:-1]),"z":-7.2,"wall":"none"}]+[{"ring":ring(lw_roads.slot(i).exterior.coords[:-1]),"z":-7.6,"wall":"none"} for i in(0,1)],
 "willows":[[125.8,-103.,1.25],[226.,-50.,1.15],[290.,-9.5,1.1],[92.,-122.,.9],[58.5,-176.,1.],[330.,18.,1.],[88.,-243.,1.05],[250.,-262.,1.],[-82.,-253.,.9]]}
json.dump(region,open(SC+'regions/lotte-tower.json','w'),ensure_ascii=False,indent=1)
PLANT=[]; TAKEN=[]; rg=np.random.default_rng(8)
def put(x,y,kind,s,z=F0+.1): PLANT.append([round(float(x),1),round(float(y),1),kind,round(float(s),2)]+([] if z is None else [round(z,2)])); TAKEN.append((x,y))
def scatter(q,n,kind,s,gap,seed,z=F0+.1):
    r=np.random.default_rng(seed); q=q if hasattr(q,'contains') else Polygon(q).buffer(0); x0,y0,x1,y1=q.bounds; k=0
    for _ in range(n*60):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if q.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b in TAKEN): put(x,y,kind,r.uniform(*s),z); k+=1
        if k==n: break
L=K['lawns']; P_='pine'; W_='broadleaved'
for k in L:
    if k[0]=='i': scatter(L[k].buffer(-.9),max(3,int(L[k].area/15)),P_,(.72,1.02),2.9,int(k[1:])+20)
scatter(L['corner'].buffer(-1),38,P_,(.7,1.),3.6,2); scatter(L['corner'].buffer(-1),9,W_,(.35,.5),3.,3); scatter(L['west'].buffer(-1),14,P_,(.75,1.),3.2,4); scatter(L['bend'].buffer(-1),9,P_,(.7,.95),3.2,5); scatter(L['foot'].buffer(-1.5),6,W_,(.35,.5),4.,6)
g=L['great'].buffer(-1.5); south=LineString([(117,-3),(143,-17),(161,-10),(192,8.5),(232,33),(269,55),(297,72)]); scatter(g.intersection(south.buffer(17)),64,P_,(.75,1.08),4.1,7); scatter(g.intersection(LineString([(299,76),(287,112)]).buffer(20)),16,P_,(.75,1.),4.2,8); scatter(g.intersection(LineString([(120,2),(128,28),(128,38)]).buffer(8)),8,P_,(.7,.95),4.2,9); scatter(g.intersection(LineString([(150,52),(222,84),(286,112)]).buffer(5)),15,W_,(.4,.6),6.,10)
scatter(L['court'].buffer(-3),11,W_,(.5,.8),6.5,11); scatter(L['stage'].buffer(-2),6,W_,(.45,.65),5.5,12); scatter(L['wedge'].buffer(-2),6,P_,(.7,.95),4.,13); scatter(L['grove'].buffer(-2),5,W_,(.6,.85),6.,14); scatter(L['north'].buffer(-1.2),5,W_,(.45,.6),5.,15)
TAKEN+=[c[:2] for c in G.CONES]
GROVE=dict(west=[],north=[],lawn=[])
for x,y,k,s,*z in [p for p in PLANT if p[2]==P_]:
    GROVE['lawn' if x>62 and y<125 else 'north' if y>99 else 'west'].append([x,y,.1,int(x*37+y*91)%360,round(1.05+.5*(s-.7)/.38,2)])
PLANT=[p for p in PLANT if p[2]!=P_]
print({k:len(v) for k,v in GROVE.items()})
# the wood round the two lakes: pines along the road, broadleaved trees on the banks
WATER=unary_union([Polygon(xy(a['ring'])).buffer(0) for a in d['areas'] if a['kind']=='water']); PARK=unary_union([Polygon(xy(a['ring'])).buffer(0) for a in d['areas'] if a['osm'] in('way/73533846','way/1418196292')])
WALK=unary_union([LineString(xy(p['line'])).buffer(2.1 if p['kind'] in('footway','cycleway') else 2.6) for p in d['paths'] if p['kind'] in('footway','cycleway','steps','pedestrian','service','residential')])
LAMPS=[]; SLOT=unary_union([lw_roads.slot(i,1.) for i in(0,1)])
for o in RD:
    if o[2]!='main': continue
    l=LineString([a[:2] for a in o[3]])
    for s in np.arange(9,l.length-4,31.):
        a,b=np.array(l.interpolate(s-.5).coords[0]),np.array(l.interpolate(s+.5).coords[0]); v=(b-a)/np.hypot(*(b-a)); q=(a+b)/2+np.array([v[1],-v[0]])*(o[0]/2+.9); P=Point(*q)
        if RP.contains(P) or BL.contains(P) or max(abs(q))>440 or any(np.hypot(*(q-np.array(c[:2])))<16 for c in LAMPS): continue
        LAMPS.append([round(float(q[0]),1),round(float(q[1]),1),round(hz(*q)-F0-.1,2),int(np.degrees(np.arctan2(v[0],-v[1])))])
import lw_traffic; BEDS,MEDIAN,CARS=lw_traffic.build(RD,CROSS,ISLE,SLOT,BL,G.DECK); GROVE['median']=MEDIAN; print('beds',len(BEDS),'median pines',len(MEDIAN),'cars',len(CARS),{k:sum(c[4]==k for c in CARS) for k in 'cvtbg'})
HOUSE=unary_union([Polygon(xy(b['ring'])).buffer(3.) for b in d['buildings'] if Polygon(xy(b['ring'])).is_valid]); DECK=Polygon(G.DECK).buffer(5); PV=Polygon(G.PAV).buffer(9)
LAND=PARK.difference(unary_union([WATER.buffer(2.4),RP.buffer(2.),WALK,HOUSE,BL.buffer(1),DECK,PV,SLOT.buffer(2)])).intersection(Polygon([(-445,-445),(445,-445),(445,445),(-445,445)]))
SONG=unary_union([LineString([a[:2] for a in o[3]]) for o in RD if o[2]=='main']).intersection(Polygon([(-140,20),(-60,-180),(20,-300),(140,-420),(190,-380),(90,-280),(0,-130),(-80,0)]))
MALLSIDE=LAND.intersection(Polygon([(-20,-135),(40,-150),(360,60),(330,90),(190,10),(98,-58)]))
GREEN=[]; r_=np.random.default_rng(21)
def wood(area,n,gap,conifer,size,seed,bag=None):
    r=np.random.default_rng(seed); x0,y0,x1,y1=area.bounds; P=np.c_[r.uniform(x0,x1,n*14),r.uniform(y0,y1,n*14)]; import shapely; P=P[shapely.contains_xy(area,P[:,0],P[:,1])]; C={}; k=0
    for q in GREEN: C.setdefault((int(q[0]//8),int(q[1]//8)),[]).append(q)
    for x,y in P:
        a,b=int(x//8),int(y//8)
        if any(np.hypot(x-q[0],y-q[1])<gap for i in(-1,0,1) for j in(-1,0,1) for q in C.get((a+i,b+j),())): continue
        C.setdefault((a,b),[]).append((x,y)); GREEN.append((x,y)); k+=1
        if r.random()<conifer: (GROVE.setdefault('street',[]).append([round(float(x),1),round(float(y),1),round(float(hz(x,y))-F0-.1 if RP.distance(Point(x,y))<9 else float(land_z(x,y))-F0-.1,2),int(r.integers(360)),round(float(r.uniform(1.15,1.6)),2)]) if bag else PLANT.append([round(float(x),1),round(float(y),1),'needleleaved',round(float(r.uniform(.62,.9)),2)]))
        else: PLANT.append([round(float(x),1),round(float(y),1),'broadleaved',round(float(r.uniform(*size)),2)])
        if k==n: break
PZ={(p[0],p[1]):p[2] for p in pins}
def land_z(x,y):
    a=(x+450)/12; b=(y+450)/12; i,j=int(a),int(b); u,v=a-i,b-j; f=lambda i,j:PZ.get((-450.+12*i,-450.+12*j),float(rel.at(-450+12*i,-450+12*j))); return (f(i,j)*(1-u)+f(i+1,j)*u)*(1-v)+(f(i,j+1)*(1-u)+f(i+1,j+1)*u)*v
wood(LAND.intersection(SONG.buffer(26)),95,4.6,1.,(.5,.8),31,True); wood(MALLSIDE,95,4.6,.35,(.62,.95),32); wood(LAND,1700,4.4,.13,(.78,1.28),33)
# street trees on the far pavements
EDGE=RP.buffer(2.6).exterior if hasattr(RP.buffer(2.6),'exterior') else max(RP.buffer(2.6).geoms,key=lambda a:a.area).exterior; n0=len(PLANT); KEEP=unary_union([BL.buffer(4),WATER.buffer(4),HOUSE,DECK,WALK,RP.buffer(1.5),SLOT.buffer(2)]+[LineString(c).buffer(5) for c in CROSS])
NEARMAIN=unary_union([LineString([a[:2] for a in o[3]]).buffer(16) for o in RD if o[2]=='main'])
for s in np.arange(0,EDGE.length,8.5):
    p=EDGE.interpolate(s)
    if max(abs(p.x),abs(p.y))>440 or KEEP.contains(p) or not NEARMAIN.contains(p) or any(np.hypot(p.x-q[0],p.y-q[1])<6 for q in GREEN): continue
    PLANT.append([round(p.x,1),round(p.y,1),'broadleaved',round(float(r_.uniform(.5,.68)),2)]); GREEN.append((p.x,p.y))
print('street trees',len(PLANT)-n0,'lamps',len(LAMPS)); print('lake side trees',len(GREEN),{k:len(v) for k,v in GROVE.items()})
site={"main":"lotte-tower","skip":PATHS,"view":[-205.,-560.,178.,34.,10.,196.],"hour":10.4,"plant":PLANT,"trees":5200,"river":-6.3,"river_to":900,"pondtone":[.08,.19,.22],"level":True,"openwater":[[[-300,-464],[-300,-545],[-130,-545],[-60,-500],[-60,-464]]],"pine":.34,"floors":[[ring(Polygon(xy(a['ring'])).buffer(0).simplify(.5).exterior.coords[:-1]),-6.2,20.] for a in d['areas'] if a['osm']=='relation/9856886']}
json.dump(site,open(SC+f'sites/{SID}.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,p=(0,0),**k): return {"id":id,"name":name,"make":make,"from":[SID,float(p[0]),float(p[1])],"face":-90,"args":{},"z":F0,**k}
c=np.mean(G.DECK,0).round(2); v=np.mean(G.PAV,0).round(2)
# the lake as one sheet of water, and its bank beyond the detailed square
OUT=[(-379.2,-449.),(-366,-480),(-366,-560),(-356,-588),(-215,-588),(-165,-562),(-110,-540),(-78,-520),(-55,-500),(-25,-475),(6.4,-449.)]; LK=[a for a in d['areas'] if a['kind']=='water']; LAKE=unary_union([Polygon(xy(a['ring'])).buffer(0) for a in LK]+[Polygon(OUT)]).buffer(.5); HOLE=[Polygon(xy(h)).buffer(-.5) for a in LK for h in a.get('holes',[])]
LAKES=[g.simplify(.15) for g in(LAKE.geoms if hasattr(LAKE,'geoms') else [LAKE])]; HOLES=[ring(h.exterior.coords[:-1]) for h in HOLE]+[ring(i.coords[:-1]) for g in LAKES for i in g.interiors]; TIP=[(-268,-440),(-259,-454.5),(-243,-460),(-218,-463),(-192,-462),(-166,-457.5),(-149,-451),(-141,-440)]; HOLES.append(ring(Polygon(TIP).buffer(1.).exterior.coords[:-1]))
BX=(-480.,-650.); BANK=[[round(float(rel.at(x,y))+.45,1) for x in np.arange(BX[0],481,40.)] for y in np.arange(BX[1],-399,20.)]; BANK=np.array(BANK)
from scipy.interpolate import RegularGridInterpolator as RGI
bank=RGI((BX[1]+20.*np.arange(BANK.shape[0]),BX[0]+40.*np.arange(BANK.shape[1])),BANK,bounds_error=False,fill_value=None); wl=Polygon(OUT); OT=[]; r5=np.random.default_rng(55)
for _ in range(9000):
    x,y=r5.uniform(-120,360),r5.uniform(-604,-456); dw=wl.distance(Point(x,y))
    if dw<4 or any(np.hypot(x-a[0],y-a[1])<5.6 for a in OT): continue
    k=min(dw/18,1); k=k*k*(3-2*k); OT.append([round(x,1),round(y,1),'needleleaved' if r5.random()<.14 else 'broadleaved',round(float(r5.uniform(.75,1.25)),2),round(float(-6.2+(float(bank((y,x)))+6.2)*k)-.2,2)])
    if len(OT)>=230: break
region['outer']=OT; json.dump(region,open(SC+'regions/lotte-tower.json','w'),ensure_ascii=False,indent=1); print('outer trees',len(OT))
print('lake',round(LAKE.area),len(LAKES),'holes',len(HOLES))
# paving round the gold towers: flush with the kerb at the road, then falling to the ground
import lottecity; POD=lottecity.POD; GP=Polygon(POD).convex_hull.union(Polygon(POD).buffer(7)).union(Polygon([(-213,152),(-190,125),(-178,107),(-150,103),(-120,105),(-88,114),(-66,176),(-88,226),(-222,232)])).buffer(3).buffer(-3).difference(RP.buffer(.25)); GP=(max(GP.geoms,key=lambda a:a.area) if hasattr(GP,'geoms') else GP).simplify(.2)
GC=np.array((-150.,175.)); GX0,GY0,GX1,GY1=(GP.bounds[0]-6,GP.bounds[1]-6,GP.bounds[2]+12,GP.bounds[3]+12)
GZ=[[round(float(max(land_z(x,y)-F0+.10,float(zmesh([[x,y]])[0])+.13-.016*RP.distance(Point(x,y)))),2) for x in np.arange(GX0,GX1,6.)] for y in np.arange(GY0,GY1,6.)]; print('forecourt',round(GP.area),len(GZ),len(GZ[0]),min(map(min,GZ)),max(map(max,GZ)))
ENT=[{**e("lotte-tower","롯데월드타워","lottetower",(29.73,1.88),r=200,skip=B[:7],note="몸통의 굵기와 기계층의 높이는 솔기 쪽과 옆쪽에서 찍은 사진 두 장의 시점을 풀어 읽었다. 유리벽 안쪽은 만들지 않았다"),"face":-22},
 e("lotte-store","롯데월드몰 에비뉴엘동","lottestore",(-32.,24.),r=165,clear=False,skip=["way/357630220","way/1173555916"]),e("lotte-mall","롯데월드몰","lottemall",(135.,118.),r=185,clear=False,skip=["way/357630219","way/1173555915"],note="지붕과 벽의 높이는 공개된 단면 그림과 남서쪽에서 찍은 사진으로 맞추었다"),e("lotte-drum","","lottedrum",(240.,155.),r=210,clear=False),
 e("lotte-plaza","","lotteplaza",(40.,20.),r=150,clear=False,skip=["way/878620802"]),*[{**e(f"lotte-pines-{k}","","lottepines",r=60 if k!="lawn" else 75,clear=False),"from":[SID,*(m:=np.mean(np.array(v)[:,:2],0).round(1)).tolist()],"args":{"at":[[round(p[0]-float(m[0]),1),round(p[1]-float(m[1]),1),*p[2:]] for p in v]}} for k,v in GROVE.items()],
 e("lotte-roads","","cityroads",(0.,0.),r=430,clear=False,args=dict(lines=RD,mat="cityasphalt",paint=1.35,merge=True,pave='slabpave',decks=[G.DECK],without=[ring(BL.exterior.coords[:-1]),*[ring(lw_roads.slot(i).exterior.coords[:-1]) for i in(0,1)]],across=[x for x in CROSS if LineString(x).distance(Polygon(G.DECK))>1],islands=ISLE)),
 *[e(f"lotte-underpass-{i}","","underpass",lw_roads.UNDER[i][1],r=60,clear=False,args=dict(axis=[[round(a-b,2) for a,b in zip(lw_roads.UNDER[i][0],lw_roads.UNDER[i][1])],[0,0]],half=lw_roads.HALF,fall=5.6,mat="cityasphalt",top=[round(hz(*p)-F0,2) for p in lw_roads.UNDER[i]])) for i in(0,1)],
 e("lotte-beds","","streetbeds",(0.,0.),r=300,clear=False,args=dict(beds=BEDS)),e("lotte-traffic","","streetcars",(0.,0.),r=420,clear=False,args=dict(at=CARS),note="차의 자리는 지어냈다"),
 e("lotte-forecourt","","slabcourt",GC,r=60,clear=False,args=dict(ring=ring(np.array(GP.exterior.coords[:-1])-GC),hole=ring(np.array(lottecity.STAND.simplify(.1).exterior.coords[:-1])-GC),heights=GZ,step=6.,origin=[float(GX0-GC[0]),float(GY0-GC[1])])),
 e("lotte-lamps","","citylamps",(0.,0.),r=420,clear=False,args=dict(at=LAMPS)),
 e("lotte-isletip","","islandtip",(-204.,-447.),r=70,beyond=20,clear=False,z=0.,note="네모 밖으로 나간 섬의 끝. 모양은 남쪽에서 찍은 사진으로 어림했다"),
 e("lotte-lake","","lakesheet",(0.,0.),r=480,beyond=20,clear=False,z=0.,args=dict(rings=[ring(g.exterior.coords[:-1]) for g in LAKES],holes=HOLES,level=-6.08)),
 e("lotte-lakebank","","outerbank",(0.,0.),r=480,beyond=60,clear=False,z=0.,args=dict(ring=[[-448,-449.5],[448,-449.5],[448,-620],[-448,-620]],lake=ring(Polygon(OUT).buffer(.5).exterior.coords[:-1]),heights=BANK.tolist(),step=[40.,20.],origin=list(BX),foot=-6.2),note="네모 밖의 호수 기슭은 사진과 땅 높이 자료로 어림했다"),
 e("lotte-bridge","","lakebridge",c,r=60,clear=False,z=G.BRIDGE,note="다리의 난간과 밑의 뼈대는 남서쪽에서 찍은 사진 한 장을 보고 만들었다"),e("lotte-neighbours","","lotteneighbours",(0.,40.),r=480,clear=False,skip=["way/1417968061","way/503503952","way/1423917781","way/1459210410","way/606461832","way/26281660"],note="둘레의 큰 건물은 사진 한 장과 지도 윤곽으로 만든 배경 모형이다"),
 e("lotte-pavilion","송파관광정보센터","lakepavilion",v,r=40,clear=False,skip=["way/802071228"])]
f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "lotte-tower"' in l); T=[l for l in T if '"id": "lotte-' not in l]; T[i:i]=[json.dumps(x,ensure_ascii=False)+',' for x in ENT]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
print('pins',len(pins),'plants',len(PLANT),'skip',len(region['skip']),len(PATHS))
