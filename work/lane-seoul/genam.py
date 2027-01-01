"""서울 암사동 유적: 구역 파일, 장소 파일, landmarks.json 의 amsa-* 줄을 쓴다"""
import json,math,numpy as np,land
from shapely.geometry import LineString,Polygon,Point,MultiPoint
from shapely.ops import unary_union
B='tour-126519'; d=json.load(open(f'../../public/dioramas/tours/{B}.json')); o=(d['origin']['lat'],d['origin']['lon']); kx=111320*math.cos(math.radians(o[0])); R=land.Relief(o[0],o[1],450,[]); at=lambda x,y:round(float(R.at(x,y)),2); E_=[]
def add(i,name,make,xy,turn,args={},skip=(),z=None,**k):
    x,y=map(float,xy); e=dict(id='amsa-'+i,name=name,make=make,**{'from':[B,round(x,2),round(y,2)]},face=round(turn,1),args=args,turn=round(turn,1),**({'skip':list(skip)} if skip else {}),lat=round(o[0]+y/110574,7),lon=round(o[1]+x/kx,7),**k)
    if z is not None: e['z']=round(z,2)
    E_.append(e)
def soft(l,n=2):
    l=[np.array(p,float) for p in l]
    for _ in range(n): l=[l[0]]+[q for a,b in zip(l[:-1],l[1:]) for q in(a*.75+b*.25,a*.25+b*.75)]+[l[-1]]
    return [tuple(p) for p in l]
rib=lambda l,w,n=2:LineString(soft(l,n)).buffer(w/2,quad_segs=4)
def whole(p):
    if not p.interiors: return [p]
    c=p.interiors[0].centroid; x0,y0,x1,y1=p.bounds; from shapely.geometry import box; return [w for h in(box(x0-1,y0-1,c.x,y1+1),box(c.x,y0-1,x1+1,y1+1)) for q in getattr(p.intersection(h),'geoms',[p.intersection(h)]) if q.geom_type=='Polygon' for w in whole(q)]
def rings(g,least=1.5,grow=.12): return [[[round(x,2),round(y,2)] for x,y in w.simplify(grow).exterior.coords[:-1]] for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' for w in whole(p) if w.area>least]
def den(l,step=6.):
    out=[]
    for a,b in zip(l[:-1],l[1:]): m=max(1,round(math.dist(a,b)/step)); out+=[[a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m] for i in range(m)]
    return [[round(x,1),round(y,1),at(x,y)] for x,y in out+[list(l[-1])[:2]]]
# ---- 움집터: 두 길 사이에 서로 어긋나게 선 아홉 채와 체험 움집
SE=[(-3,207),(-10,198),(-46,157)]; NW=[(-3,207),(-14,222),(-57,162),(-46,157)]
to=lambda x,y,a,b:math.degrees(math.atan2(b-y,a-x)); seP=lambda x,y:LineString(SE).interpolate(LineString(SE).project(Point(x,y))).coords[0]
HUT=[(-17,211,3.3,3.4,.2,to(-17,211,-5,212)),(-13,205.4,3.05,3.2,.15,None),(-21.4,199.9,4.4,4.6,.3,None),(-28.6,193.4,3.2,3.3,.1,to(-28.6,193.4,-22,196)),(-22.4,190.2,3.1,3.3,.15,None),(-31,186.6,3.3,3.45,.3,None),(-36.6,180.4,3.25,3.4,.3,None),(-40.5,173,3.3,3.5,.2,None),(-47.2,165.6,3.2,3.3,.2,None)]
for i,(x,y,r,h,out,t) in enumerate(HUT): add(f'hut-{i+1}','움집','pithut',(x,y),to(x,y,*seP(x,y)) if t is None else t,dict(r=r,h=h,out=out,seed=i+1,door='open' if i in(2,6) else 'twigs',sign=i in(2,4,7),w=1.0 if r>4 else .86,dh=1.45 if r>4 else 1.28))
add('hut-try','체험 움집','pithut',(4.4,199.6),to(4.4,199.6,10,192),dict(r=3.7,h=3.8,out=.5,seed=21,door='open',w=1.0,dh=1.5))
# ---- 선사체험마을
c2=lambda x,y:(122+(x-1360)/11.25,372-(y-360)/11.25); c3=lambda x,y:(125+(x-360)/10.59,315-(y-1080)/10.59)
VH=[(1265,235,3.4,4.0,-40),(1353,172,3.7,4.4,-90),(1362,277,3.2,3.8,-150),(1342,580,3.8,4.6,80),(1313,670,3.2,3.8,150),(1405,657,3.5,4.2,60)]
for i,(x,y,r,h,t) in enumerate(VH): add(f'home-{i+1}','체험마을 움집','pithut',c2(x,y),t,dict(r=r,h=h,out=.25,seed=31+i,door='open' if i%2 else 'twigs'))
add('logs','움집 뼈대','hutframe',c2(1410,378),-90,dict(r=2.9,h=3.3))
TP=[c3(*p) for p in((343,985),(335,1040),(365,1092),(420,1105),(466,1130),(476,1172),(450,1222))]; e=np.array(TP[-1])-np.array(TP[-2]); tt=-112.; gx=np.array(TP[-1])+np.array([math.cos(math.radians(tt)),math.sin(math.radians(tt))])*1.35
T0=TP[3]; rel=lambda p:[round(p[0]-T0[0],2),round(p[1]-T0[1],2)]; add('tunnel','시간의 길','rocktunnel',T0,-90,dict(path=[rel(p) for p in TP],w=5.0,h=3.3,sign='시간의길',gate=[*rel(gx),tt]),z=at(*T0),clear=False,r=16)
add('tunnel-hut','','pithut',c3(338,937),142,dict(r=3.5,h=4.4,out=.1,seed=44,door='open',w=1.3,dh=1.9),clear=False)
# ---- 정문, 움집터 입구, 전시관
ga=math.degrees(math.atan2(66-82,15+17)); gp=(3.,72.); u=np.array([math.cos(math.radians(ga+90)),math.sin(math.radians(ga+90))]); inv=lambda p:[round(float((np.array(p)-gp)@u),2),round(float((np.array(p)-gp)@np.array([-u[1],u[0]])),2),0]
add('gate','서울 암사동 유적 정문','loggate',gp,ga,dict(rows=[[inv((1.6,69.0)),inv((1.0,60)),inv((-.6,49))],[inv((4.6,75.2)),inv((8.6,77.3))],[inv((17.6,80.6)),inv((23,82.4)),inv((29,80))]],board=[*inv((13.2,79.3))[:2],round(-72-(ga+90),1)+0,0],title='서울 암사동 유적'),z=at(*gp),clear=False)
add('arch','움집터 입구','logarch',(27.5,179.0),to(27.5,179,40,186),dict(sign='움집터 입구'),z=at(27.5,179),clear=False)
A=38.2; ax,ay=math.cos(math.radians(A)),math.sin(math.radians(A)); O=(30.1,244.5); mu=lambda x,y:(O[0]+x*ax-y*ay,O[1]+x*ay+y*ax)
z0=at(*mu(35,-6)); add('museum','암사동선사유적박물관','lowmuseum',mu(36.5,14.),A-90,dict(sign=['암사동','선사유적박물관']),['relation/16613430'],z=z0)
# ---- 길과 마당
W_=[([(3,72),(-17,82),(-9,117),(-1,115),(12,122),(16,138),(19,157),(32,178),(70,207),(106,234),(104,257),(96,268)],3.2),([(-9,117),(-19,129),(5,183)],2.8),([(34,179),(5,183),(10,201),(-3,207)],2.6),(SE,3.2),(NW,2.4),([(-17,82),(-82,10),(-102,21),(-98,39),(-114,45),(-135,61),(-166,52),(-182,55),(-189,74),(-165,103),(-133,141),(-78,210),(-57,162)],2.8)]
sand=unary_union([rib(*w) for w in W_]+[Polygon([(-8,108),(-9,100),(-7.5,93),(-13,87),(-27,88),(-43,92),(-44,84),(-30,76),(-22,73),(-12,76),(-2,70),(3,72),(1.5,80),(-1,92),(-3,100),(-4,108)]).buffer(1).buffer(-1)]+[Polygon([(90,281),(95,269.5),(98,260),(104,254),(122,253),(127,262),(118,267),(108.8,270),(100,279),(93,285)]).buffer(2)])
plaza=Polygon([(2.8,72.8),(12,76.3),(21.7,79.4),(26,72),(26.7,65.5),(21.7,53),(15,41),(10.5,31),(-.5,31),(1,42),(2.4,59)])
pave=Polygon([mu(*p) for p in((12,-5.6),(22.4,-5.6),(22.4,-10.6),(25.6,-10.6),(25.6,-11.5),(50,-10.6),(50,-4.8),(61.4,-4.8),(61.4,-8.7),(64.4,-8.7),(67,-14),(60,-19),(40,-20),(12,-18))])
wpath=[c2(1120,40),c2(1160,170),c2(1163,330),c2(1206,420),c2(1213,520),c2(1203,640),c3(182,745),c3(210,850),c3(225,990),c3(245,1090),c3(290,1185),c3(345,1262)]
tar=unary_union([rib(wpath,4.6),rib([c3(212,850),c3(330,872),c3(440,850),c3(478,745),c2(1512,640)],4.0),rib([c3(330,875),c3(440,868),c3(520,960),c3(562,1080),c3(575,1200),c3(540,1330),(140,283),(127,266)],4.6),rib([c2(1160,130),c2(1235,140),c2(1335,88),c2(1450,92)],3.6),rib([c3(345,1262),c3(440,1320),c3(535,1345)],3.4),rib([c3(520,960),c3(560,940)],5),rib([(151,335),(157,346),(158.8,358.5),(156.6,371.4),(158.4,385),(163,398),(170,410)],5.4)]); red=Point(c3(625,955)).buffer(6.2,quad_segs=10)
fd=np.array([math.cos(math.radians(tt)),math.sin(math.radians(tt))]); fn=np.array([-fd[1],fd[0]]); flag=Polygon([tuple(gx+fd*a+fn*b) for a,b in((-.2,-2.3),(-.2,2.3),(3.,3.4),(6.2,6.),(6.2,-6.),(3.,-3.4))]); tar=tar.difference(red.buffer(.3)).difference(flag.buffer(.02)); sand=sand.difference(plaza).difference(pave).difference(tar)
BW=[c3(75,725),c3(62,770),c3(112,850),c3(130,920),c3(118,1000),c3(140,1080)]; BR=soft([c2(1010,110),c2(1050,200),c2(1040,300),c2(1060,380),c2(1100,450),c2(1085,540),c2(1100,600),c2(1088,690)]+BW[1:],1); brook=LineString(BR).buffer(1.5,quad_segs=3).difference(tar)
add('brook','기억의 물길','brook',(0,0),-90,dict(line=den(BR,3.),w=2.7,ends=[[*c2(1085,548),8,4.2],[*c3(122,888),24,4.6]]),z=0,clear=False)
g=lambda k,p,t:[k,round(p[0],1),round(p[1],1),t,at(*p)]
for i,(k,p,t) in enumerate((('net',c2(1090,520),-60),('carry',c2(1048,250),-100),('hearth',c2(1300,415),-90),('hunter',c3(185,1010),-20),('sit',c2(1012,150),-60))): add(f'bronze-{i+1}','','bronzes',p,t,dict(kind=k),clear=False)
add('lodge','','lodge',(-26.3,40.8),-62,dict(w=12.,d=10.))
# 말뚝과 밧줄
off=lambda l,w,n=2:list(LineString(soft(l,n)).offset_curve(w).coords)
P1=[off(SE[1:],-2.0),off(SE[1:],2.0),off([(-14,222),(-57,162)],1.6)]; HP=[Point(h[0],h[1]).buffer(h[2]+.35) for h in HUT]
def free(l,rs): q=LineString(l).difference(unary_union(rs)); return [list(s.coords) for s in getattr(q,'geoms',[q]) if s.length>3]
doors=[Point(seP(h[0],h[1])).buffer(1.1) for h in HUT if h[5] is None]
add('posts','','logposts',(0,0),-90,dict(rows=[den(s) for l in P1 for s in free(l,HP)]+[den(s) for w in(1.9,-1.9) for s in free(off([(-19,129),(5,183)],w),[sand.buffer(-1.0) if 0 else Point(5,183).buffer(4)])]+[den(off([(31,179),(12,182)],w)) for w in(2.1,-2.1)]),z=0,clear=False)
lawn1=Polygon([c2(*p) for p in((1205,190),(1192,260),(1205,330),(1246,390),(1250,480),(1240,590),(1246,690))]+[c3(*p) for p in((262,808),(330,838),(400,828),(440,785),(452,725))]+[c2(*p) for p in((1492,590),(1498,480),(1476,420),(1478,300),(1440,250),(1420,130),(1390,112),(1330,106),(1262,138))]).buffer(-.2)
add('posts-2','','logposts',(0,0),-90,dict(rows=[den(list(p.simplify(.3).exterior.coords)) for p in[lawn1]],h=.85,every=3.4,mat='maroon',ropes=[.85,.45]),z=0,clear=False)
m2=lambda x,y:(172.5+x,380.+y); add('class','선사체험교실','classroom',m2(-10.2,-.2),177,dict(sign='선사체험교실'),z=at(*m2(-9,0)))
add('shade','','shade',(0,0),-90,dict(line=[[x,y,at(x,y)] for x,y in soft([(160.2,334),(160,324.4),(157.8,317.6),(154.7,313.4),(151.2,309.2)],2)]),z=0,clear=False)
hl=[den([tuple(gx+fd*a+fn*b*s) for a,b in((.1,3.6),(-1.2,5.2),(-4.6,6.8),(-9.,7.6))],1.5) for s in(-1,1)]
add('kerbs','','kerbs',(0,0),-90,dict(lines=[den(list(red.exterior.coords)),den(list(Polygon([mu(*p) for p in((26.2,-.9),(50,-.9),(50,-10),(26.2,-11))]).exterior.coords))],unit=1.5),z=0,clear=False)
# ---- 비닐하우스
G=[]
for b in d['buildings']:
    if b['kind']!='greenhouse': continue
    q=np.array(b['ring'],float).reshape(-1,2)*[1,-1]; r=np.array(Polygon(q).minimum_rotated_rectangle.exterior.coords)[:4]; a,c=r[1]-r[0],r[2]-r[1]; a,c=(a,c) if np.linalg.norm(a)>np.linalg.norm(c) else (c,a); L,w=np.linalg.norm(a),np.linalg.norm(c); m=r.mean(0); f=Polygon(q).area/(L*w); G.append((b['osm'],[round(m[0],1),round(m[1],1),at(*m),round(L*.98,1),round(w*max(f,.8),1),round(math.degrees(math.atan2(a[1],a[0])),1),max(1,round(w*max(f,.8)/6.6)),1 if m[0]<60 and m[1]>100 else (0,1,0,2)[len(G)%4]]))
for n,f in(('west',lambda p:p[0]<100 and p[1]>0),('east',lambda p:p[0]>=100),('south',lambda p:p[0]<100 and p[1]<=0)): s=[(i,p) for i,p in G if f(p)]; c=np.mean([p[:2] for _,p in s],0).round(); add('vinyl-'+n,'','vinyl',c,-90,dict(rows=[[round(p[0]-c[0],1),round(p[1]-c[1],1),round(p[2],2)]+p[3:] for _,p in s]),[i for i,_ in s],z=0,clear=False)
# ---- landmarks.json
L=open('landmarks.json').read().split('\n'); new=[json.dumps(e,ensure_ascii=False)+',' for e in E_]; out=[]; done=False
for l in L:
    if l.startswith(('{"id": "umjip-','{"id": "amsa-')):
        if not done: out+=new; done=True
        continue
    out.append(l)
assert done; json.loads('\n'.join(out)); open('landmarks.json','w').write('\n'.join(out))
def wr(p,d): open(p,'w').write('{\n'+',\n'.join(f' {json.dumps(k,ensure_ascii=False)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())+'\n}\n')
rng=np.random.default_rng(5); TR=[]; hard=unary_union([Point(172,380).buffer(14),sand,tar,plaza,pave,red,brook,flag,lawn1]+[Point(h[0],h[1]).buffer(h[2]) for h in HUT]+[Polygon([mu(*p) for p in((-1,-8),(74,-8),(75,35),(-1,35))])]); strip=Polygon([(-3,207),(-14,222),(-57,162),(-46,157)])
def tree(x,y,k,s,gap=1.6):
    if hard.distance(Point(x,y))>gap and strip.distance(Point(x,y))>0: TR.append([round(x,1),round(y,1),k,round(s*rng.uniform(.88,1.12),2)])
# 길 동쪽의 소나무와 큰 활엽수
for t in np.linspace(4,52,9): p=np.array([-10,198])+np.array([-36,-41])/54.56*t; n=np.array([.75,-.66]); t>32 and tree(*(p+n*rng.uniform(4.2,6.5)),'needleleaved' if rng.random()<.6 else 'broadleaved',rng.uniform(.9,1.15)); t>32 and tree(*(p+n*rng.uniform(10,14)+rng.normal(size=2)),'broadleaved',1.15)
for t in np.linspace(0,74,11): p=np.array([-14,222])+np.array([-43,-60])/73.8*t; n=np.array([-.81,.58]); tree(*(p+n*rng.uniform(5,8)),'broadleaved' if rng.random()<.6 else 'needleleaved',1.1)
clear=[[round(x,1),round(y,1),r] for x,y,r in [(*np.array(LineString([(-9,214),(-52,159)]).interpolate(s).coords[0]),11.) for s in range(0,70,8)]+[(*(np.array([-10,198])+np.array([-36,-41])/54.56*t+np.array([.75,-.66])*6),8.) for t in(2,10,18,26)]+[(172,380,17.),(155,316,8.)]+[(-52,150,9),(-58,143,9),(4.4,199.6,6)]+[(*c2(1345,y),13.) for y in(150,260,370,480,590,690)]+[(*c3(380,1080),13.),(*c3(430,1200),9.),(*c3(625,955),9.),(*mu(20,-12),9.),(*mu(38,-12),11.),(*mu(57,-12),10.),(*mu(36,-24),12.),(*mu(56,-22),10.),(*mu(16,-20),9.),(24,186,6.),(14,190,7.),(4,190,8.),(13,68,12.),(10,52,10.),(5,38,8.),(-6,82,8.)]]
along=lambda l,step,r:[(*LineString(l).interpolate(s).coords[0],r) for s in np.arange(0,LineString(l).length+step/2,step)]
clear+=[[round(x,1),round(y,1),r] for x,y,r in [c for l,w in W_ for c in along(soft(l),4.,w/2+1.5)]+along(BR,4.,3.5)+along(wpath,5.,4.)]
zone=[[-20,20],[40,75],[96,150],[150,245],[186,330],[200,452],[60,452],[-20,370],[-120,262],[-170,170],[-195,60],[-100,0]]
region=dict(name='서울 암사동 유적',origin=dict(lat=o[0],lon=o[1]),precinct=[],zones=[zone],style='minga',soil=False,face=-90,only=['tagged'],skip=[],woods=True,hedges=[dict(line=l,w=1.4,h=1.0) for l in hl],trees=TR)
wr('regions/amsa.json',region)
WAYS=[w['osm'] for w in d['paths'] if w['kind']=='footway' and w['osm'].split('/')[1] in {'468615824','468615826','468615829','468615831','468615833','468615835','468615838','468615840','468695282','468695355','468695369','468695488','468695498'}]
bed=lambda g,m,c,up:[dict(ring=r,mat=m,cell=2.,up=up,sharp=1) for r in rings(g)]
site=dict(main='amsa-hut-3',view=[-12.2,187.4,round(at(-12.2,187.4)+2.3,2),-20.4,199.0,round(at(-21,200)+2.0,2)],dirt=True,skip=WAYS+['relation/16613430']+[i for i,_ in G],infill=False,low_suburbs=True,clear=clear,beds=bed(sand,'soil',1.4,.05)+[dict(b,sharp=1) for b in bed(tar,'asphalt',2.,.035)]+bed(plaza,'blockpaver',1.4,.05)+bed(pave,'blockpaver',1.4,.06)+bed(red,'redpaver',1.,.07)+bed(flag,'slateflag',1.,.07)+bed(brook,'duff',1.,.03)+bed(lawn1,'lawn',1.5,.05))
wr(f'sites/{B}.json',site); print(len(E_),'nodes',len(TR),'trees',len(site['beds']),'beds',len(clear))
