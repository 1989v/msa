"""region, site and landmark entries of Dongdaemun Design Plaza"""
import json,sys,numpy as np
from shapely.geometry import Polygon,Point,LineString
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'; sys.path.insert(0,SC)
import land, ddpground as G, ddppark as K
SID='tour-2470006'; F0=-2.0; d=json.load(open(D+f'public/dioramas/tours/{SID}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]; ring=lambda P:[[round(float(x),2),round(float(y),2)] for x,y in np.asarray(P)]
SITE=Polygon(G.SITE); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450.); sm=lambda v,a,b:(lambda w:w*w*(3-2*w))(np.clip((v-a)/(b-a),0,1)); pins=[]; E=SITE.exterior
for x in np.arange(-240,330,12.):
    for y in np.arange(-180,396,12.):
        p=Point(x,y); n=float(rel.at(x,y)); q=p.distance(SITE); near=E.interpolate(E.project(p)).coords[0] if q>0 else (x,y); z=F0+float(G.lev([near])[0])-(.03 if q>0 else 0); z=z+(n-z)*sm(q,14,80)
        if abs(z-n)>.04: pins.append([float(x),float(y),round(float(z),2)])
PATHS=[p['osm'] for p in d['paths'] if p.get('osm') and len(p['line'])>2 and (lambda l:l.intersection(SITE.buffer(1)).length>.5*l.length)(LineString(xy(p['line'])))]
AREAS=[a['osm'] for a in d['areas'] if a.get('osm') and len(a['ring'])>6 and Polygon(xy(a['ring'])).buffer(0).within(SITE.buffer(2))]
B=['relation/10647068','way/754311137','way/754311138','way/759409648','way/759409649','way/759409650']
region={"name":"동대문디자인플라자","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[ring(SITE.exterior.coords[:-1])],"only":["-"],"skip":sorted(set(AREAS+B)),"style":"gung","soil":False,"face":-90,"pins":pins,"height":{"way/382947007":29.,"way/400847803":88.,"way/784514944":78.,"way/348649722":38.,"way/400847804":36.,"way/400847805":42.,"way/400847806":30.,"way/626423078":24.,"way/628936822":13.,"way/400847789":17.},"facade":{"way/382947007":["office",.35],"way/400847803":["office",.7],"way/358284628":["glass",.2],"relation/10755246":["glass",.35],"way/607077066":["glass",.5],"way/358283250":["office",.2],"way/400847801":["glass",.65]},"decks":[{"ring":ring(SITE.exterior.coords[:-1]),"z":-12.5,"wall":"none"}]}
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
scatter([(53.6,246.6),(55.6,251.6),(57.6,252.6),(60.4,246),(56.4,242)],16,'broadleaved',(.14,.2),.9,9)
# street trees on the two long sides
for L in([(-84,90.5),(-62,128),(-34,176),(-8,221),(14,259)],[(46,266),(108,228.5),(150,203.5)],[(-4,-51),(-50,-33),(-98,-14.5)]):
    l=LineString(L)
    for t in np.arange(3,l.length,9.): q=np.array(l.interpolate(t).coords[0]); put(*q,'broadleaved',rg.uniform(.5,.68))
site={"main":"ddp","skip":PATHS,"view":[-158.,-26.,46.,0.,62.,2.],"hour":15.2,"plant":PLANT,"trees":2600}
json.dump(site,open(SC+f'sites/{SID}.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,p=(0,0),**k): return {"id":id,"name":name,"make":make,"from":[SID,float(p[0]),float(p[1])],"face":-90,"args":{},"z":F0,**k}
ENT=[e("ddp","동대문디자인플라자(DDP)","skinhall",r=150,skip=["relation/10647068"],note="외피의 윤곽과 높이는 설계사가 공개한 평면, 입면, 단면 열다섯 장에서 읽어 이었다. 판의 나눔은 사진의 줄눈 흐름을 따랐고 낱장의 크기는 실제와 다르다"),
 e("ddp-plaza","","ddpplaza",(-45.,60.),r=110,clear=False),e("ddp-park","동대문역사문화공원","ddppark",(98.,150.),r=130,clear=False,skip=["way/754311137","way/754311138"]),e("ddp-gardens","동대문운동장기념관","ddpgardens",(165.,120.),r=95,clear=False,skip=B[3:])]
f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "ddp"' in l); T=[l for l in T if '"id": "ddp' not in l]; T[i:i]=[json.dumps(x,ensure_ascii=False)+',' for x in ENT]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
print('pins',len(pins),'plants',len(PLANT),'skip',len(region['skip']),len(PATHS))
