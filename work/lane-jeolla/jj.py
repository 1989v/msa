import sys,os; sys.path.insert(0,'.')
from regionkit import *
t=T(); O=(35.8182727649,127.1536126138); F=-74; C=[80,-429]; at=frame(C,F); G=27.4
P0=dict(paint='plain',steps=0,bare=True,wood='old',foot='fieldstone')
t.H['오목대']=dict(w=12.9,d=7.1,nx=5,ny=4,at=C,turn=F,roof='pal',steps=0,orn=2,front='RRRRR',back='RRRRR',side='RRRR',floor=1.25,below='O',stone_col=1.0,col=3.6,base=.18,podium=False,gap=[3,3.3],over=1.75,stair=0,paint='dan',flat=False)
t.H['extra/omok-bi']=dict(name='태조고황제주필유지비',w=2.5,d=2.5,nx=1,ny=1,at=[56,-445.8],turn=F,roof='pal',steps=0,front='D',back='G',side='G',stone_col=.75,col=2.8,base=.2,over=1.3,stair=0,paint='dan',flat=False)
for k,n in((425282025,'최명희문학관'),(425282024,'전주부채문화관'),(473274953,'전주전통술박물관'),(473511563,'전주공예품전시관'),(473467002,'부경당'),(473467018,'전주전통한지원')): t.H[f'way/{k}']=dict(name=n,wings=[],**P0)
A=[[-226,-432],[-284,-117],[-146,-76],[-73,-58],[-14,-38],[-1,-60],[5,-94],[21,-196],[82,-181],[96,-178],[95,-240],[91,-281],[100,-300],[111,-335],[86,-337],[39,-351],[-14,-367],[-89,-390],[-163,-412]]
B=[[-228,-441],[-163,-419],[-90,-396],[-14,-373],[-7,-381],[-10,-419],[-9,-449],[-226,-449]]
import json
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
d=json.load(open('../../public/dioramas/tours/tour-264284.json')); XY=lambda v:np.array(v,float).reshape(-1,2)*[1,-1]; WL={p['osm']:LineString(XY(p['line'])) for p in d['paths'] if len(p['line'])>3}; HB=unary_union([Polygon(XY(b['ring'])).buffer(0) for b in d['buildings'] if len(b['ring'])>7]); cars=unary_union([l.buffer(3.4) for p in d['paths'] for l in[WL.get(p['osm'])] if l is not None and p['kind'] in('residential','living_street','unclassified','service','tertiary')])
TR=[]; r=np.random.default_rng(3)
for w,off,step,leaf,k in(('way/28603023',5.0,10.5,'broadleaved',.95),('way/34383845',4.3,12.,'needleleaved',.72),('way/34383851',4.4,12.,'broadleaved',.8)):
    for sg in(-1,1):
        q=WL[w].offset_curve(sg*off)
        for s in np.arange(4,q.length,step): p=q.interpolate(s+r.uniform(-1.5,1.5)); HB.distance(p)>1.9 and cars.distance(p)>.3 and TR.append([round(p.x,1),round(p.y,1),leaf,round(k*float(r.uniform(.8,1.15)),2)])
print('street trees',len(TR))
D=dict(name='전주 한옥마을',origin=dict(lat=O[0],lon=O[1]),zones=[A,B],style='minga',soil=True,face=-75,village=dict(max=700,share=1,thatch=0),homes=True,deepest=30,
 walks={'way/28603023':3.4,'way/34383845':2.6,'way/34383851':2.6,'way/35394265':1.6},trees=TR,modern=['way/473511642','way/473467130'],halls=t.H)
E_=dict(name='오목대',origin=dict(lat=O[0],lon=O[1]),zones=[[[44,-449],[44,-428],[56,-416],[70,-414],[92,-411],[101,-424],[98,-449]]],style='sa',soil=False,face=F,
 level=[[80,-429,15,G],[62,-436,13,G],[56,-446,9,G]],
 skip=['way/382872999'],extra=[dict(id='extra/omok-bi',rect=[56,-445.8,4.6,4.6,0])],
 works=[dict(id='jj-omok-st',name='오목대 돌계단',make='stairs',at=at(-7.05,0),turn=F-90,args=dict(w=3.0,h=1.42,run=2.9),z=G+1.45,clear=False,beyond=-5)],
 yard=[[[50,-449],[50,-430],[60,-424],[72,-425],[72,-436],[88,-440],[88,-449]]],rails=[dict(line=[[50.4,-449.4],[50,-441],[61.4,-439.2],[62.2,-449.4]],h=.8,step=2.4,mat='red')],halls={k:t.H.pop(k) for k in('오목대','extra/omok-bi')})
D['halls']=t.H
import json
save('전주 한옥마을','jeonju-hanok',[D,E_])
site('tour-264284',main='오목대',hill=True,low=[[-55,-300,430,7.2]],view=[106,-440,41,-40,-318,3],clear=[[80,-429,17],[62,-434,12],[62,-404,16],[78,-396,14],[56,-420,13],[92,-408,14],[96,-440,12]])
s=json.load(open('sites/tour-264284.json')); [s.pop(k,None) for k in('round','dist','rises')]; json.dump(s,open('sites/tour-264284.json','w'),ensure_ascii=False,indent=1); print(s)
