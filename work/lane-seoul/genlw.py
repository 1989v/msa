"""region, site and landmark entries of Lotte World Tower"""
import json,sys,numpy as np
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
D='~/IdeaProjects/msa-diorama-seoul/portal-fe/'; SC=D+'scripts/diorama/'; sys.path.insert(0,SC)
import land, lotteground as G
SID='tour-2492348'; F0=.6; d=json.load(open(D+f'public/dioramas/tours/{SID}.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]; ring=lambda P:[[round(float(x),2),round(float(y),2)] for x,y in np.asarray(P)]
K=G.plan(); BL=K['block']; rel=land.Relief(d['origin']['lat'],d['origin']['lon'],450.); sm=lambda v,a,b:(lambda w:w*w*(3-2*w))(np.clip((v-a)/(b-a),0,1)); pins=[]
for x in np.arange(-192,400,12.):
    for y in np.arange(-204,312,12.):
        p=Point(x,y); n=float(rel.at(x,y)); q=p.distance(BL); z=F0-.13; z=z+(n-z)*sm(q,16,60)
        if abs(z-n)>.04: pins.append([float(x),float(y),round(float(z),2)])
PATHS=[p['osm'] for p in d['paths'] if p.get('osm') and len(p['line'])>2 and (lambda l:l.intersection(BL.buffer(1)).length>.6*l.length)(LineString(xy(p['line'])))]
AREAS=[a['osm'] for a in d['areas'] if a.get('osm') and len(a['ring'])>6 and a['kind']!='water' and Polygon(xy(a['ring'])).buffer(0).within(BL.buffer(3))]
B=[f'way/{i}' for i in(914963586,879571752,888605473,879798703,879798704,879798705,879798706,878620802,357630220,357630219,1173555915,1173555916,802071228,522900260)]
region={"name":"롯데월드타워","origin":{"lat":rel.lat,"lon":rel.lon},"zones":[ring(BL.exterior.coords[:-1])],"only":["-"],"skip":sorted(set(AREAS+B)),"style":"gung","soil":False,"face":-90,"pins":pins,
 "height":{"way/26281660":38.,"way/606461832":52.,"way/801844454":116.,"way/801844455":79.,"way/801844456":108.,"way/1417968061":148.,"way/1417968062":89.,"way/503503952":126.,"way/1423917781":130.,"way/357631365":38.,"way/868662287":22.,"way/1459210410":34.},
 "facade":{"way/1417968061":["glass",.9],"way/801844454":["apt",.5],"way/503503952":["glass",.15],"way/1423917781":["glass",.1],"way/1459210410":["glass",.2],"way/606461832":["office",.5],"way/801844455":["office",.3],"way/801844456":["office",.7]},
 "decks":[{"ring":ring(BL.buffer(-.15).exterior.coords[:-1]),"z":-7.2,"wall":"none"}],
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
L=K['lawns']; P_='needleleaved'; W_='broadleaved'
for k in L:
    if k[0]=='i': scatter(L[k].buffer(-.9),max(3,int(L[k].area/15)),P_,(.72,1.02),2.9,int(k[1:])+20)
scatter(L['corner'].buffer(-1),38,P_,(.7,1.),3.6,2); scatter(L['corner'].buffer(-1),9,W_,(.35,.5),3.,3); scatter(L['west'].buffer(-1),14,P_,(.75,1.),3.2,4); scatter(L['bend'].buffer(-1),9,P_,(.7,.95),3.2,5); scatter(L['foot'].buffer(-1.5),6,W_,(.35,.5),4.,6)
g=L['great'].buffer(-1.5); south=LineString([(117,-3),(143,-17),(161,-10),(192,8.5),(232,33),(269,55),(297,72)]); scatter(g.intersection(south.buffer(17)),64,P_,(.75,1.08),4.1,7); scatter(g.intersection(LineString([(299,76),(287,112)]).buffer(20)),16,P_,(.75,1.),4.2,8); scatter(g.intersection(LineString([(120,2),(128,28),(128,38)]).buffer(8)),8,P_,(.7,.95),4.2,9); scatter(g.intersection(LineString([(150,52),(222,84),(286,112)]).buffer(5)),15,W_,(.4,.6),6.,10)
scatter(L['court'].buffer(-3),11,W_,(.5,.8),6.5,11); scatter(L['stage'].buffer(-2),6,W_,(.45,.65),5.5,12); scatter(L['wedge'].buffer(-2),6,P_,(.7,.95),4.,13); scatter(L['grove'].buffer(-2),5,W_,(.6,.85),6.,14); scatter(L['north'].buffer(-1.2),5,W_,(.45,.6),5.,15)
for x,y in((14,58.5),(20,62),(27,66.5),(44,54),(58,42)): put(x,y,P_,.34)
# rows along the great roads and on the strip beside the lake
def row(Q,step,kind,s,jit=.5,z=None,seed=1):
    r=np.random.default_rng(seed); l=LineString(Q)
    for t in np.arange(2,l.length,step): q=np.array(l.interpolate(t).coords[0])+r.normal(0,jit,2); put(*q,kind,r.uniform(*s),z)
row([(-22,-133),(8,-176),(44,-226),(62,-250)],6.2,P_,(.75,1.05),1.4,seed=2); row([(-2,-132),(22,-165),(48,-205)],7.,P_,(.75,1.),1.6,seed=3); row([(-62,-170),(-40,-195),(-10,-236),(14,-270)],6.,P_,(.75,1.05),1.2,seed=4); row([(-78,-178),(-50,-208),(-22,-246)],7.5,P_,(.7,1.),1.6,seed=5); row([(62,-336),(84,-366),(110,-402)],8.5,P_,(.6,.8),.5,seed=6); row([(108,-302),(136,-340),(160,-376)],8.5,P_,(.6,.8),.5,seed=7)
row([(20,-133),(66,-106),(110,-80),(138,-70)],6.4,P_,(.7,1.),1.4,seed=8); row([(214,-36),(250,-10),(290,14)],7.5,W_,(.55,.75),1.2,seed=9)
site={"main":"lotte-tower","skip":PATHS,"view":[-205.,-560.,178.,34.,10.,196.],"hour":10.4,"plant":PLANT,"trees":5200,"pine":.34,"floors":[[ring(Polygon(xy(a['ring'])).buffer(0).simplify(.5).exterior.coords[:-1]),-6.2,20.] for a in d['areas'] if a['osm']=='relation/9856886']}
json.dump(site,open(SC+f'sites/{SID}.json','w'),ensure_ascii=False,indent=1)
def e(id,name,make,p=(0,0),**k): return {"id":id,"name":name,"make":make,"from":[SID,float(p[0]),float(p[1])],"face":-90,"args":{},"z":F0,**k}
c=np.mean(G.DECK,0).round(2); v=np.mean(G.PAV,0).round(2)
ENT=[{**e("lotte-tower","롯데월드타워","lottetower",(29.73,1.88),r=48,skip=B[:7],note="몸통의 굵기와 기계층의 높이는 솔기 쪽과 옆쪽에서 찍은 사진 두 장의 시점을 풀어 읽었다. 유리벽 안쪽은 만들지 않았다"),"face":-22},
 e("lotte-store","롯데월드몰 에비뉴엘동","lottestore",(-32.,24.),r=72,clear=False,skip=["way/357630220","way/1173555916"]),e("lotte-mall","롯데월드몰","lottemall",(135.,118.),r=95,clear=False,skip=["way/357630219","way/1173555915"],note="지붕과 벽의 높이는 공개된 단면 그림과 남서쪽에서 찍은 사진으로 맞추었다"),e("lotte-drum","","lottedrum",(240.,155.),r=62,clear=False),
 e("lotte-plaza","","lotteplaza",(40.,20.),r=150,clear=False,skip=["way/878620802"]),e("lotte-bridge","","lakebridge",c,r=60,clear=False,note="다리의 난간과 밑의 뼈대는 남서쪽에서 찍은 사진 한 장을 보고 만들었다"),e("lotte-pavilion","송파관광정보센터","lakepavilion",v,r=40,clear=False,skip=["way/802071228"])]
f=SC+'landmarks.json'; T=open(f).read().split('\n'); i=next(i for i,l in enumerate(T) if '"id": "lotte-tower"' in l); T=[l for l in T if '"id": "lotte-' not in l]; T[i:i]=[json.dumps(x,ensure_ascii=False)+',' for x in ENT]; json.loads('\n'.join(T)); open(f,'w').write('\n'.join(T))
print('pins',len(pins),'plants',len(PLANT),'skip',len(region['skip']),len(PATHS))
