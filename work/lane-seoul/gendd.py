"""region, site and landmark entries of Dongdaemun Design Plaza"""
import json,sys,numpy as np
from shapely.geometry import Polygon,Point,LineString
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'; sys.path.insert(0,SC)
sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul'); import land, ddpground as G, ddppark as K, dd_roads
SID='tour-2470006'; F0=-2.0; d=json.load(open(D+f'public/dioramas/tours/{SID}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]; ring=lambda P:[[round(float(x),2),round(float(y),2)] for x,y in np.asarray(P)]
SITE=Polygon(G.SITE); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450.); sm=lambda v,a,b:(lambda w:w*w*(3-2*w))(np.clip((v-a)/(b-a),0,1)); pins=[]; E=SITE.exterior
RD,ROAD,CROSS,LAMPS,CARS,hgt=dd_roads.build(d,rel,xy,SITE,G.lev,F0); import cityroads; zr=cityroads.lie([l[3] for l in RD]); hz=lambda x,y:F0+float(zr([(x,y)])[0])
for x in np.arange(-444,445,12.):
    for y in np.arange(-444,445,12.):
        p=Point(x,y); n=float(rel.at(x,y)); q=p.distance(SITE); z=hgt(x,y) if q>0 else F0+float(G.lev([(x,y)])[0]); e=ROAD.distance(p)
        if q>0 and e<16: z=min(z,hz(x,y)-.22)*(1-sm(e,5,16))+z*sm(e,5,16)
        if abs(z-n)>.04: pins.append([float(x),float(y),round(float(z),2)])
PATHS=[p['osm'] for p in d['paths'] if p.get('osm') and len(p['line'])>2 and (lambda l:l.intersection(SITE.buffer(1)).length>.5*l.length)(LineString(xy(p['line'])))]
AREAS=[a['osm'] for a in d['areas'] if a.get('osm') and len(a['ring'])>6 and Polygon(xy(a['ring'])).buffer(0).within(SITE.buffer(2))]
NB=dict(west=['way/358284628','way/358288326'],northwest=['way/358283250','way/348649722','way/607077066','relation/10755246','way/776622662','way/380096905'],south=['way/400847801','way/400847800','way/760457865'],east=['way/382947007','way/400847803','way/784514944','way/979717525','way/400847804'])
SMALL=[b['osm'] for b in d['buildings'] if b.get('osm') and (lambda q:q.area<220 and any(np.hypot(q.centroid.x-x,q.centroid.y-y)<9 for x,y in((-194,-68),(-234.6,-10.8))))(Polygon(xy(b['ring'])).buffer(0))]; NB['west']+=SMALL; print('round footprints',SMALL)
B=['relation/10647068','way/754311137','way/754311138','way/759409648','way/759409649','way/759409650']
region={"name":"동대문디자인플라자","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[ring(SITE.exterior.coords[:-1])],"only":["-"],"skip":sorted(set(AREAS+B+sum(NB.values(),[]))),"style":"gung","soil":False,"face":-90,"pins":pins,"height":{"way/400847805":24.,"way/400847806":14.,"way/626423078":14.,"way/628936822":13.,"way/400847789":17.},"facade":{"way/1486098253":["glass",.3],"way/400847802":["office",.8]},"decks":[{"ring":ring(SITE.exterior.coords[:-1]),"z":-12.5,"wall":"none"}]}
json.dump(region,open(SC+'regions/dongdaemun-ddp.json','w'),ensure_ascii=False,indent=1)
PLANT=[]; TAKEN=[]; rg=np.random.default_rng(8)
LW,LE=K.west_(),K.east_(); HF=[(Polygon(r).buffer(0),K.hill(r,p)) for r,p in K.HILLS]+[(Polygon(LW[0]).buffer(0),LW[1]),(Polygon(LE[0]).buffer(0),LE[1]),(Polygon(K.G11).buffer(0),lambda P:np.full(len(P),K.GROVE+.14)),(Polygon(K.G13).buffer(0),lambda P:np.full(len(P),K.YARD+.14))]
def zat(x,y): return next((float(f(np.array([[x,y]]))[0]) for q,f in HF if q.contains(Point(x,y))),float(G.lev([(x,y)])[0]))
def put(x,y,kind,s,z=None): PLANT.append([round(float(x),1),round(float(y),1),kind,round(float(s),2),round(F0+(zat(x,y) if z is None else z)-.04,2)]); TAKEN.append((x,y))
def scatter(P,n,kind,s,gap,seed):
    r=np.random.default_rng(seed); q=Polygon(P).buffer(0); x0,y0,x1,y1=q.bounds; k=0
    for _ in range(n*60):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if q.contains(Point(x,y)) and all(np.hypot(x-a,y-b)>gap for a,b in TAKEN): put(x,y,kind,r.uniform(*s)); k+=1
        if k==n: break
# gardens: pines of the photographs, clipped bushes
for x,y,s in((147,138.5,.55),(150.5,139.5,.62),(159.5,158.5-4,.5),(163.,147.5-3.4,.55),(184.5,133,.5),(137.5,157,.5),(175.5,172.4-3.5,.5)): put(x,y,'needleleaved',s)
for x,y,s in((186,147.,.3),(144.5,159.5,.3),(151,121,.3),(178.5,64,.3),(160.,80,.35)): put(x,y,'broadleaved',s)
for x,y,s in((171.,56.5,.62),(173.,54.,.6),(169.8,53.6,.55),(186.5,58,.5),(182,80,.45)): put(x,y,'needleleaved',s)
# rows along the paths and beds on the lawns
for L,step,off in(([(118,80),(133,79),(140,62),(152,38)],7.5,0),([(64,101),(77,103),(92,119),(92,132),(82,152),(71,171)],8.,1.6),([(105,133),(97,143),(87,160),(79,178)],8.,3.),([(129,140),(126,166),(123,175),(110,186)],8.,1.5),([(100,97),(118,93.5),(129,92)],7.5,0),([(196,110),(199.5,130),(199,150),(194,166)],8.,0)):
    l=LineString(L)
    for t in np.arange(2,l.length,step):
        q=np.array(l.interpolate(t).coords[0]); put(*(q+rg.normal(0,.5,2)),'broadleaved',rg.uniform(.5,.72))
scatter(K.LAWNA,7,'broadleaved',(.45,.65),6.,1); scatter(K.LAWNB,6,'needleleaved',(.55,.75),4.5,2); scatter(K.LAWND,10,'needleleaved',(.55,.8),4.5,3); scatter(K.LAWND,6,'broadleaved',(.3,.5),3.5,4); scatter(K.LAWNC,22,'broadleaved',(.45,.75),6.5,5); scatter(K.LAWNC,14,'needleleaved',(.55,.8),5.5,6); scatter(K.LAWNE,6,'broadleaved',(.45,.65),5.,7)
# street trees on the two long sides
for L in([(-84,90.5),(-62,128),(-34,176),(-8,221),(14,259)],[(46,266),(108,228.5),(150,203.5)],[(-4,-51),(-50,-33),(-98,-14.5)]):
    l=LineString(L)
    for t in np.arange(3,l.length,9.): q=np.array(l.interpolate(t).coords[0]); put(*q,'broadleaved',rg.uniform(.5,.68))
r=np.random.default_rng(6)
for x,y in((-196,-44),(-201,-36),(-206,-28),(-211,-21),(-193,-50),(-204,-40),(-198,-52),(-216,-20)): PLANT.append([float(x),float(y),'needleleaved',round(float(r.uniform(.18,.3)),2),round(F0+52.2,2)])
for L in([(-150,24),(-141,44),(-122,78),(-112,106)],[(-98,142),(-78,178)],[(-52,236),(-42,256),(-38,300),(-40,345)],[(-70,-74),(-20,-94),(30,-114)],[(150,222),(112,243),(64,268)]):
    l=LineString(L)
    for t in np.arange(2,l.length,9.5):
        q=np.array(l.interpolate(t).coords[0])
        if ROAD.distance(Point(*q))<1.1: o=ROAD.exterior if hasattr(ROAD,'exterior') else min((g.exterior for g in ROAD.geoms),key=lambda e:e.distance(Point(*q))); c=np.array(o.interpolate(o.project(Point(*q))).coords[0]); q=c+(c-q)/max(np.hypot(*(c-q)),.1)*1.6*(1 if ROAD.contains(Point(*q)) else -1)
        if ROAD.distance(Point(*q))>1. and not SITE.contains(Point(*q)): PLANT.append([round(float(q[0]),1),round(float(q[1]),1),'broadleaved',round(float(rg.uniform(.42,.6)),2),round(hgt(*q)-.05,2)])
site={"main":"ddp","skip":PATHS,"view":[-40.,236.,58.,-4.,52.,2.],"hour":15.2,"plant":PLANT,"trees":2600}
json.dump(site,open(SC+f'sites/{SID}.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,p=(0,0),**k): return {"id":id,"name":name,"make":make,"from":[SID,float(p[0]),float(p[1])],"face":-90,"args":{},"z":F0,**k}
ENT=[e("ddp","동대문디자인플라자(DDP)","skinhall",r=150,skip=["relation/10647068"],note="외피의 윤곽과 높이는 설계사가 공개한 평면, 입면, 단면 열다섯 장에서 읽어 이었다. 판의 나눔은 사진의 줄눈 흐름을 따랐고 낱장의 크기는 실제와 다르다"),
 e("ddp-plaza","","ddpplaza",(-45.,60.),r=110,clear=False),e("ddp-park","동대문역사문화공원","ddppark",(98.,150.),r=130,clear=False,skip=["way/754311137","way/754311138"]),e("ddp-gardens","동대문운동장기념관","ddpgardens",(165.,120.),r=95,clear=False,skip=B[3:]),
 *[e(f"ddp-{n}","",f"ddp{n}",c,r=r,clear=False,skip=NB[n],note="둘레의 큰 건물은 사진과 지도 윤곽으로 만든 배경 모형이다") for n,c,r in(("west",(-190.,10.),270),("northwest",(-100.,230.),200),("south",(-45.,-80.),190),("east",(165.,215.),170))],
 e("ddp-roads","","cityroads",(0.,0.),r=430,clear=False,args=dict(lines=RD,without=[ring(SITE.exterior.coords[:-1])],across=CROSS)),e("ddp-lamps","","citylamps",(0.,0.),r=420,clear=False,args=dict(at=LAMPS)),e("ddp-traffic","","citytraffic",(0.,0.),r=420,clear=False,args=dict(at=CARS))]
f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "ddp"' in l); T=[l for l in T if '"id": "ddp' not in l]; T[i:i]=[json.dumps(x,ensure_ascii=False)+',' for x in ENT]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
print('pins',len(pins),'plants',len(PLANT),'skip',len(region['skip']),len(PATHS))
