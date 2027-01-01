"""서대문: 구역 파일, 장소 파일, landmarks.json 의 prison-* 줄을 한 번에 다시 쓴다"""
import json,math,os,sys,numpy as np; sys.path.insert(0,'.'); import land
A='tour-130152'; o=(37.574303895,126.9555345762); B='tour-128622'; ob=(37.5746723659,126.9573421635); kx=111320*math.cos(math.radians(o[0])); sh=np.array([(ob[1]-o[1])*kx,(ob[0]-o[0])*110574])
MAIN,NE,GATE,EXE,HAN=-2.3,-3.0,-3.9,-.8,2.7
FL=[[[[-52,44],[-62,24],[-52,-2],[-36,-10],[-26,-24],[-20,-40],[-6,-48],[14,-58],[32,-82],[60,-90],[78,-66],[62,-22],[50,6],[40,44],[10,82],[-8,78]],MAIN],
 [[[56,-4],[84,4],[80,38],[36,102],[18,104],[46,46]],NE],[[[98,-6],[86,-20],[108,-54],[126,-60],[134,-6],[108,34],[96,40],[94,10]],GATE],[[[32,-98],[46,-90],[62,-106],[52,-128],[32,-112]],EXE]]
Z_=[[96,42],[33,121],[-1,94],[-62,46],[-64,22],[-52,-4],[-34,-10],[-9,-32],[14,-60],[30,-84],[33,-101],[46,-118],[58,-128],[98,-82],[126,-50],[132,0]]
region=dict(name='서대문형무소',origin=dict(lat=o[0],lon=o[1]),precinct=[],zones=[[[96,42],[33,121],[-1,94],[-62,46],[-64,22],[-52,-4],[-34,-10],[-9,-32],[14,-60],[30,-84],[33,-101],[46,-118],[58,-128],[98,-82],[126,-50],[132,0]]],style='modern',soil=True,modern=['way/607879741'],skip=['way/447956855','way/1565053433','way/1565053434','way/1565036849'],yard=[],
 lawn=[[[-3.2,-10.6],[6.6,-23.4],[33.5,-2.6],[23,10.8]],[[-35,26],[-15.5,3],[9,23.2],[8,24]],[[-34,43],[-15,62],[12.5,31.8+6]],[[14.5,-35],[43,-13.5],[62,-34],[72,-60],[50,-82],[34,-80],[18,-58]],[[70,-30],[88,-46],[104,-68],[92,-80],[74,-60]],[[64,-88],[84,-72],[94,-80],[66,-114]]],
 trees=[[-26,57,'broadleaved',1.3],[80,-52,'broadleaved',1.0],[86,-62,'broadleaved',.9],[78,-88,'broadleaved',1.2],[90,-76,'broadleaved',1.0],[70,-96,'broadleaved',1.1],[30,-9.5,'broadleaved',.5],[-22,28,'broadleaved',.5],[-6,46,'broadleaved',.6]])
from shapely.geometry import Polygon,box as bx
from shapely.ops import unary_union
Y=Polygon(Z_).buffer(0).difference(unary_union([Polygon(q).buffer(0) for q in region['lawn']])); cuts=sorted({round(Polygon(q).representative_point().x,1) for q in region['lawn']}); XS=[-90,*cuts,140]
for a,b in zip(XS[:-1],XS[1:]):
    p=Y.intersection(bx(a,-200,b,200)); region['yard']+=[[[round(x,1),round(y,1)] for x,y in g.exterior.coords[:-1]] for g in getattr(p,'geoms',[p]) if g.geom_type=='Polygon' and g.area>2]
    assert all(not g.interiors for g in getattr(p,'geoms',[p])),(a,b)
def ground():
    z=land.Relief(*o,450,[],[],[],False) if False else land.Relief(o[0],o[1],450,[])
    for q,h in FL: z.strand(np.array(q,float),z=h,fill=True)
    z.settle(); return z
rel=ground(); at=lambda x,y:round(float(rel.at(x,y)),2)
def dense(P,step=9.):
    out=[P[0]]
    for a,b in zip(P[:-1],P[1:]): n=max(1,round(math.dist(a,b)/step)); out+=[[round(a[0]+(b[0]-a[0])*i/n,1),round(a[1]+(b[1]-a[1])*i/n,1)] for i in range(1,n+1)]
    return [[*p,at(*p)] for p in out]
E_=[]
def add(i,name,make,xy,turn,args={},skip=(),**k):
    x,y=xy; E_.append(dict(id=i,name=name,make=make,**{'from':[A,x,y]},face=turn,args=args,turn=turn,**({'skip':list(skip)} if skip else {}),lat=round(o[0]+y/110574,7),lon=round(o[1]+x/kx,7),**k))
C='cellblock'; W=lambda *n:[f'way/{i}' for i in n]
add('prison-0','12옥사',C,(5.1,52.5),-138.3,dict(L=42.6,n=19,lamps=4,link=8.),W(196064788))
add('prison-1','9옥사',C,(24.6,-20.4),-52.5,dict(L=38.2,n=17,lamps=3),W(196064794))
add('prison-2','10옥사',C,(3.78,6.45),-50.8,dict(L=36.4,n=16,lamps=3,annex=8.,banner=[5.4,2.05,8.4]),W(196064796))
add('prison-4','11옥사',C,(-13.4,32.6),-93.7,dict(L=54.,n=25,lamps=5,link=10.),W(196064800))
add('prison-hub','중앙사','guardhub',(32.1,24.4),-49.2,{},W(196064787,196064789))
add('prison-hall','서대문형무소 보안과청사','office',(67.3,16.9),-140.3,dict(sign='서대문형무소역사전시관'),W(196064790))
add('prison-3','공작사','shed',(-46,11.1),39.7,dict(w=29.6,d=10.7,eave=6.9,rise=2.7,sides=[[[1.4,3.0,1.0,8],[4.6,6.1,1.0,8]]]*2,ends=[[[-3.1,4.5,1.75,5.75],[0,4.5,1.75,5.75],[3.1,4.5,1.75,5.75],[-2.6,1.5,1.75,2.7],[1.6,0,2.4,2.5]],[[0,0,2.4,2.6]]],cope='granite',block=True,piers=9,roof='slate',vents_=False),W(196064797))
add('prison-lepers','한센병사','shed',(-19.4,-31.3),40.2,dict(w=11.7,d=8.4,eave=3.0,rise=2.5,sides=[[[1.0,2.3,1.1,4]]]*2,ends=[[],[]],eaves=.6,vents_=False),W(1564887981),on='중앙사',up=round(3.0-at(32.1,24.4),2))
add('prison-kitchen','취사장','shed',(44.3,74.7),-140.4,dict(w=41.4,d=9.4,eave=4.1,rise=2.9,sides=[[[1.5,2.6,1.1,12]]]*2,ends=[[[0,0,1.8,2.4]],[[0,0,1.8,2.4]]],cope='granite',roof='slate',brick='sagoe',teeth_=True,monitor=[.82,1.25]),W(607879742))
add('prison-women','여옥사','shed',(109.7,10.2),-139.5,dict(w=13.6,d=9.4,eave=4.3,rise=2.6,sides=[[[2.35,3.65,.95,5]]]*2,ends=[[[0,0,1.2,2.2]],[[0,0,1.2,2.2]]],cope='edgewhite',lamps=1,lantern_=[3.2,1.3]),W(196064801))
add('prison-5','','shed',(103.1,-33.3),39.4,dict(w=53.2,d=8.6,eave=3.7,rise=2.3,sides=[[[1.4,2.6,.95,18]]]*2,ends=[[[0,0,1.8,2.3]],[[0,0,1.8,2.3]]],cope='edgewhite'),W(777882486))
ring=[(45.7,-91.2),(33.9,-101.3),(46.4,-117.7),(58.8,-107.9)]; c=np.mean(ring,0)
add('prison-6','사형장','gallows',(round(float(c[0]),1),round(float(c[1]),1)),-90,dict(ring=[[round(float(x-c[0]),2),round(float(y-c[1]),2)] for x,y in ring],at=[-3.0,1.6],turn=-52.7,door=[1,.80]),W(607879740,1564887983))
add('prison-fan','격벽장','fanyard',(53.2,-38.8),-90,{},W(1564887982))
add('prison-gate','','maingate',(99.5,38.),41.2,dict(sign='서대문형무소역사관',tower=[-7.0,1.62]),W(1565083661))
add('prison-watch','망루','brick_lookout',(-72,38),-90,dict(base=False,r=1.45,top=8.6,sill=5.4))
E_[-1]['from']=[A,-72,38]
def wl(i,line,**a): add(i,'','yardwall',(0,0),-90,dict(line=line,**a),on='중앙사',up=round(-at(32.1,24.4),2),clear=False)
wl('prison-wall-west',dense([[96,42],[92,47],[33,121],[-1,94],[-79,29],[50,-130],[55,-137]]),humps=[[8,4.2,1.4]])
wl('prison-wall-east',dense([[132,0],[105.2,31.5]]),humps=[[33.6,4.2,1.4]])
E_.append(None); E_.pop()
BANK=[(-29,-8),(-22,-12.5),(-13.5,-20),(-7.5,-30),(-8.5,-40),(-15,-48)]
def low(x,y,k=4.5): return min(at(x,y),MAIN+.1)
add('prison-bank','','revet',(0,0),-90,dict(line=[[x,y,z,3.0] for (x,y),z in zip(BANK[::-1],[at(-15,-48),at(-8.5,-40),MAIN,MAIN,MAIN,at(-29,-8)])],back=[[-33,-9],[-39,-24],[-35,-42],[-22,-52]],stair=[-11.5,-50.5,at(-11.5,-50.5),-17.2,-46.6,3.0,1.9]),clear=False); E_[-1].update(on='중앙사',up=round(-at(32.1,24.4),2))
F=lambda i,line,xy:add(i,'','palisade',xy,-90,dict(line=[[round(x-xy[0],1),round(y-xy[1],1)] for x,y in line],h=1.05,mat='timber',step=.3),clear=False)
F('prison-fence-1',[[-15.5,3],[-35,26],[-6,24.3]],(-20,18)); F('prison-fence-2',[[-34,43],[-15,62],[10,38.5]],(-15,50)); F('prison-fence-3',[[-3.2,-10.6],[6.6,-23.4]],(1.7,-17))
F('prison-fence-4',[[-15,-46.2],[-9.6,-39.6],[-8.6,-30],[-14.2,-20.6],[-22.4,-13.4]],(-19.4,-31.3)); E_[-1].update(on='중앙사',up=round(3.0-at(32.1,24.4),2))
add('prison-poplar','통곡의 미루나무','poplar',(43.5,-86.5),-90,dict(h=17.))
LP=[(49,-8,40),(57,-24,85),(63,-40,85),(67,-58,85),(66,-76,60),(28,-62,-40),(12,-44,-50),(-2,-24,-50),(-24,-3,-50),(-40,-2,-45),(80,-30,-50),(94,-3,-50),(88,30,-50),(60,46,-50),(34,60,-50)]
BN=[(53,3,-140+90),(47.5,-9.5,130),(70,-31,-140),(61.5,-52,85+180),(90,14,40)]
add('prison-yard','','furnish',(0,0),-90,dict(lamps=[[x,y,at(x,y),t] for x,y,t in LP],benches=[[x,y,at(x,y),t] for x,y,t in BN]),on='중앙사',up=round(-at(32.1,24.4),2),clear=False)
u=np.array([.769,.639]); n=np.array([.639,-.769]); c0=np.array([67.3,16.9])+u*13.6
for j,s in enumerate((-1,1)): add(f'prison-flag-{j}','','flagpole',tuple((c0+n*s*5.1).round(1).tolist()),40,dict(h=9.,cloth=['edgewhite','sheetroof'][j]),clear=False)
L=[l for l in open('landmarks.json').read().split('\n')]; keep=[]; pos=None
for l in L:
    if l.startswith('{"id": "prison-'): pos=len(keep) if pos is None else pos; continue
    keep.append(l)
keep[pos:pos]=[json.dumps(e,ensure_ascii=False)+',' for e in E_]; open('landmarks.json','w').write('\n'.join(keep)); json.loads(open('landmarks.json').read())
def dump(p,d): open(p,'w').write(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
one=lambda v:v
def wr(p,d): open(p,'w').write('{\n'+',\n'.join(f' {json.dumps(k,ensure_ascii=False)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())+'\n}\n')
wr('regions/seodaemun.json',region)
off=lambda q:[[round(x-sh[0],1),round(y-sh[1],1)] for x,y in q]
wr(f'sites/{A}.json',dict(main='prison-hall',view=[58,-52,13,52,14,5],floors=[[q,h,2.,True] for q,h in FL],skip=['way/447956855','way/1565053433','way/1565053434','way/1565036849'],clear=[[112,46,18],[104,56,12]]))
print(sh.round(1),at(32,24),at(99,38),at(46,-104),at(-72,38),[at(x,y) for x,y in((0,0),(-46,11),(-20,-30),(10,-60))])
