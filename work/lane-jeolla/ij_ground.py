import json
"""paving, roads, car parks, trees and the smaller houses of Imjingak, read off the aerial view (metres east and north of the centre)"""
import os,numpy as np
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
from shapely.prepared import prep
S=os.environ['S']; f=S+'/ij/ground.npz'
if os.path.exists(f):
    from scipy.interpolate import RegularGridInterpolator as G; n=np.load(f); _g=G((n['ax'],n['ax']),n['z'],bounds_error=False,fill_value=None); gz=lambda x,y:float(_g((x,y))); NX,NZ=(n['nodes'],n['nz']) if 'nodes' in n else (None,None)
else: gz=lambda x,y:0.; NX=None
rnd=lambda q:[[round(float(a),2),round(float(b),2)] for a,b in q]
strip=lambda line,w:rnd(LineString(line).buffer(w/2,cap_style=2,join_style=2).exterior.coords[:-1])
circle=lambda x,y,r,n=28:rnd([(x+r*np.cos(a),y+r*np.sin(a)) for a in np.arange(n)/n*2*np.pi])
# ---- pale paving
LOCOPLAZA=[(-99,35),(-96,36.5),(-88,33),(-74,29),(-60,25),(-46,20),(-45,14),(-50,2),(-57,7),(-62,14),(-74,18),(-88,22),(-94,24.5)]
BELL=[(-66,50),(-60,38),(-50,27),(-38,20.5),(-14,23.5),(-24,27),(-31,33),(-37,42),(-38,52),(-34,66),(-30,69),(-20,73),(-16,76),(-20,83),(-27,87),(-34,91),(-46,94),(-58,87),(-64,78),(-61,66),(-66,58)]
YARD=[(-117,47),(-100,43),(-84,38),(-71,33),(-74,29.2),(-88,33.2),(-96,36.7),(-99,35),(-114,41)]
CENTRE=[(-27,95),(-44,103),(-34,91),(-18,82),(-8,73),(3,69),(24,54),(28,58),(-20,90)]
HALLWALK=[(-8.5,3.5),(-22.5,-50),(-20,-58),(-3,-66),(6,-62),(20,-24),(22,-9),(10,-3)]
ALTARWALK=[(-44.5,13),(-50.5,14),(-62,-28),(-66,-42),(-60,-44)]
GARDEN=[strip([(20,-25),(32,-33),(43,-42),(55,-48)],2.6),strip([(35,-37),(33,-45)],1.6),strip([(31,-53),(28,-62)],1.6),strip([(9,-62),(20,-64),(30,-65)],2.2),circle(32,-49,4.),circle(74,-57,13.5),strip([(55,-48),(62,-53)],3.4),circle(118,-50,8.),strip([(88,-60),(100,-62),(112,-68),(125,-70)],4.),circle(133,-72,9.),strip([(130,-62),(150,-70),(158,-72)],5.)]
COURT=[(157,-66),(185,-73),(180,-99),(152,-92)]
USPLAZA=[circle(257,-53,10.),strip([(238,-53),(276,-53)],4.6),strip([(257,-34),(257,-72)],4.6)]
BANK=[strip([(-89,3),(-87,-5),(-86,-15),(-91,-22),(-97,-28)],2.6),strip([(-151,28),(-147,22),(-137,20),(-121,20),(-111,24)],2.4),strip([(-104,53),(-92,62),(-85,85)],3.6)]
JET=[[(259,39),(281,37),(281,78),(285,84),(277,109),(262,136),(269,105),(276,80),(269,55)]]
JET=[(258,37),(262,50),(267,60),(275,78),(270,92),(264,112),(262,125),(270,125),(277,110),(285,87),(284.5,78),(283,58),(282,38)]
APRONS=dict(west=[[LOCOPLAZA,'pavecast',3.],[YARD,'pavecast',3.],[BELL,'paveblock',0],[CENTRE,'greypaver',0],[HALLWALK,'paveblock',0],[ALTARWALK,'pavecast',3.]],
 bank=[[q,'pavesand',0] for q in BANK],
 garden=[[q,'paveblock',0] for q in GARDEN[:4]]+[[GARDEN[4],'plazastone',0],[circle(74,-57,16.4,40),'paveblock',0],[GARDEN[6],'paveblock',0],[GARDEN[7],'pavesand',0],[GARDEN[8],'paveblock',0],[GARDEN[9],'plazastone',0],[GARDEN[10],'paveblock',0]],
 east=[[USPLAZA[0],'plazastone',0],[USPLAZA[1],'redpave',0],[USPLAZA[2],'redpave',0],[JET,'pavewash',4.],[circle(290.5,43,6.),'plazastone',0]],tower=[[circle(377,-121,20.,44),'redpave',0]])
slab=[rnd(Polygon(q).buffer(-.7).exterior.coords[:-1]) for v in APRONS.values() for q,_,_ in v if Polygon(q).buffer(-.7).geom_type=='Polygon' and not Polygon(q).buffer(-.7).is_empty]+[strip([(154,-82),(182,-86)],3.),strip([(170,-69),(167,-96)],3.)]
# ---- asphalt
WEST=[(-41,12),(-8.5,4),(-22.5,-50.5),(-30,-59),(-52,-53),(-58,-46)]
JUNCTION=[(-46,20),(-38,24),(-20,23),(-11,18),(-15,9),(-8.5,4),(-41,12),(-45,2)]
MAIN=[(-15,11),(-8,9.5),(20,3.5),(55,-3.5),(61,-1),(70,-4),(84,-13),(112,-22.5),(126,-29.5),(152,-37),(170,-34),(200,-32),(225,-30),(245,-22),(262,-14),(262,-32),(247,-36),(239,-46),(239,-60),(247,-70),(225,-62),(195,-54),(165,-47),(140,-41),(118,-34),(95,-26),(72,-20),(58,-18),(30,-10.5),(22,-8),(10,-3),(-8.5,3.5)]
BYPASS=strip([(62,0),(45,13),(30,25),(26,34),(28,42),(40,61)],8.)
UPTO=strip([(26,37),(14,29),(0,23),(-16,19)],6.)
EASTLOT=[(-25,94),(24,58),(36,50),(33,34),(38,28),(62,12),(80,22),(92,40),(105,52),(122,80),(138,100),(142,116),(150,128),(175,166),(180,200),(60,215),(22,160)]
asphalt=[WEST,JUNCTION,MAIN,BYPASS,UPTO,EASTLOT]
flip=lambda q:[round(float(v),2) for p in q for v in(p[0],-p[1])]
more=dict(areas=[dict(kind='parking',ring=flip(q),osm=f'x/{i}') for i,q in enumerate(asphalt)])
# ---- trees
WOODS=[[(-95,19),(-80,17),(-66,12),(-60,4),(-62,-6),(-82,-4),(-92,3)],[(-84,-6),(-70,-9),(-72,-46),(-92,-48),(-94,-30),(-82,-18)],[(-150,-24),(-134,-19),(-112,-24),(-99,-31),(-98,-44),(-120,-38),(-150,-30)],[(-92,45),(-74,38),(-59,39),(-68,50),(-68,58),(-63,66),(-66,78),(-62,92),(-84,97),(-88,72)],
 [(-12,13),(-4,25),(10,28),(24,22),(40,12),(57,1),(38,2.5),(10,8.5)],[(66,12),(84,33),(94,34),(112,12),(118,-8),(100,-10),(78,-2)],[(24,-20),(56,-22),(68,-30),(60,-42),(50,-40),(38,-31)],[(36,-60),(58,-56),(60,-66),(70,-73),(44,-75),(32,-68)],[(90,-30),(112,-38),(108,-46),(108,-57),(92,-56),(86,-44)],[(80,-78),(110,-74),(124,-82),(134,-88),(130,-98),(84,-86)],[(160,-20),(240,-10),(240,-20),(215,-27),(180,-27),(160,-22)],[(128,-44),(155,-50),(152,-62),(138,-62),(140,-52)],[(142,-98),(180,-104),(178,-112),(140,-106)],
 [(-58,-53),(-34,-60),(-34,-64),(-60,-57)],[(-44,104),(-24,146),(-30,148),(-56,110)]]
KEEP=[LineString([(-105,42),(-46,20)]).buffer(4)]
houses=[]   # outlines no tree may stand in, filled below
trees=[]
def plant():
    r=np.random.default_rng(9); no=prep(unary_union([Polygon(q).buffer(.6) for q in [*(a for v in APRONS.values() for a,_,_ in v),*slab,*asphalt]]+KEEP+[Polygon(h).buffer(2.) if not hasattr(h,'buffer') else h for h in houses])); P=[]
    for k,q in enumerate(WOODS):
        g=Polygon(q).buffer(0); x0,y0,x1,y1=g.bounds; d=5.6 if k in(5,10) else 4.9
        for _ in range(int(g.area/d/d*9)):
            p=(r.uniform(x0,x1),r.uniform(y0,y1)); 
            if g.contains(Point(p)) and not no.contains(Point(p)) and all((p[0]-a)**2+(p[1]-b)**2>d*d for a,b,*_ in P): P.append((*p,k))
    for x,y,k in P:
        pine=r.random()<{4:.55,6:.6,7:.5,8:.3,3:.12}.get(k,.12); trees.append([round(x,1),round(y,1),'needleleaved' if pine else 'broadleaved',round(float(r.uniform(.50,.86) if pine else r.uniform(.62,1.15)),2)])
    # single trees beside the plazas
    for x,y,l,s in((-52,-4,'broadleaved',.7),(-54,2,'broadleaved',.62),(-61,-36,'broadleaved',.8),(-64,-40,'broadleaved',.75),(-36,60,'broadleaved',.5),(-39,45,'broadleaved',.45),(-34,34,'broadleaved',.5),(12,40,'broadleaved',.8),(16,46,'broadleaved',.75),(17,52,'broadleaved',.7),(97,55,'broadleaved',.8),(101,48,'broadleaved',.7),(22,-44,'needleleaved',.7),(26,-55,'needleleaved',.62),(16,-55,'broadleaved',.7),(44,-52,'needleleaved',.66),(-140,16,'broadleaved',.8),(-120,17,'broadleaved',.9),(-113,20,'broadleaved',.8),(-127,24,'broadleaved',.7),(-150,33,'broadleaved',.7),(-160,20,'broadleaved',.9)): trees.append([x,y,l,s])
    return trees
# ---- car parks: d along the rows, n across them towards the north-east
d=np.array([.817,-.577]); n=np.array([.577,.817])
def row(p,q,deep,pitch,share,kind='car',side=1,o=(0,0)): p,q=np.array(p,float),np.array(q,float); z=[gz(*(v+np.array(o)*0)) for v in(p,q)]; return [round(float(v),2) for v in(p[0],p[1],z[0]+.02,q[0],q[1],z[1]+.02,deep,pitch)]+[share,kind,side]
def along(p,l): p=np.array(p,float); return tuple(p),tuple(p+d*l)
west=[row((-44.5,-8),(-20.3,-14.5),7.,3.45,.3,side=-1),row((-49,-22),(-27,-28.5),7.,3.3,.55,side=1),row((-54.5,-39),(-28.5,-46),5.4,2.6,.85,side=-1),row((-51,-51),(-31,-57),5.2,2.6,.6,side=1)]
east=[row(*along((34.5,32.),31),12.8,4.35,.75,'coach'),row(*along((50.5,57.5),36),5.2,2.55,.6),row(*along((56.6,66.),38),5.2,2.55,.35,side=1),row(*along((62.5,74.5),36),9.5,3.6,.8,'coach'),row(*along((73,89),42),5.2,2.55,.3),row(*along((79,97.5),42),5.2,2.55,.2),
 row(*along((8.,92.),42),12.5,3.6,.62,'coach'),row(*along((17.,117.),44),12.5,3.6,.72,'coach'),row(*along((76,118.),52),5.2,2.55,.35),row(*along((82,126.5),52),5.2,2.55,.4),row(*along((38,158.),52),5.2,2.45,.95),row(*along((44,166.5),50),5.2,2.45,.8),row(*along((48,180.),60),5.2,2.45,.8),row(*along((54,188.),60),5.2,2.45,.5),row(*along((104,150.),40),5.2,2.55,.2),row(*along((110,158.),40),5.2,2.55,.25)]
sol=lambda p,q,w:[p[0],p[1],round(gz(*p),2),q[0],q[1],round(gz(*q),2),w]
solar=[sol((33.5,143.5),(72.5,116.),7.4),sol((38.6,150.6),(77.6,123.),7.4)]
def centred(rows,o,z): return [[r[0]-o[0],r[1]-o[1],round(r[2]-z,2),r[3]-o[0],r[4]-o[1],round(r[5]-z,2),*r[6:]] for r in rows]
def lot(id,name,rows,o,r,solar=(),seed=5):
    z=round(gz(*o),2); return dict(id=id,name=name,make='carpark',at=list(o),turn=0,z=z,clear=False,flat=False,r=r,args=dict(rows=[[round(v,2) if isinstance(v,float) else v for v in q] for q in centred(rows,o,z)],solar=[[round(a-b,2) for a,b in zip(q,(o[0],o[1],z,o[0],o[1],z))]+[q[6]] for q in solar],seed=seed))
def house(id,name,make,at,turn,r,z=None,out=None,extra=None,far=0,**args):
    args.update(extra or {})
    if out is not None: houses.append(out)
    return dict(id=id,name=name,make=make,at=list(at),turn=turn,z=round(gz(*at) if z is None else z,2),r=r,clear=False,args=args,**(dict(beyond=far,keep=8) if far else {}))
def aprons():
    W=[]
    if NX is None: return W
    for k,v in APRONS.items():
        P=np.concatenate([np.array(q) for q,_,_ in v]); lo,hi=P.min(0),P.max(0); i0,j0=[int((a+450)//12) for a in lo]; i1,j1=[int((a+450)//12)+2 for a in hi]; o=(round(float(lo[0]+hi[0])/2),round(float(lo[1]+hi[1])/2)); z=round(gz(*o),2)
        W.append(dict(id=f'ij-pave-{k}',name='',make='apron',at=list(o),turn=0,z=z,clear=False,flat=False,r=round(float(np.abs(P-o).max())+2,1),args=dict(floors=[[rnd(np.array(q)-o),m,s] for q,m,s in v],ground=[float(NX[i0]-o[0]),float(NX[j0]-o[1]),12.,(NZ[i0:i1+1,j0:j1+1]-z).round(2).tolist()])))
    return W
def nodes(o,R,z): i0,j0=[int((a-R+450)//12) for a in o]; i1,j1=[int((a+R+450)//12)+2 for a in o]; return [float(NX[i0]-o[0]),float(NX[j0]-o[1]),12.,(NZ[i0:i1+1,j0:j1+1]-z).round(2).tolist()]
# ---- the peace park on the hill, read from the aerial picture
NURI_POND=[(176,338),(186,334.5),(196,332),(209,322.5),(225,311),(240,300.5),(254,291),(266,282.5),(274,276),(277,268),(277.5,256),(277,246),(278,238),(279,230),(284,230),(289,236),(297,238),(303,243),(306.5,251),(307.8,262),(305.5,272),(300,280.5),(292,285),(284,287.5),(274,290),(265,295),(257,302),(252,310),(249,320),(248,332),(247,343),(243,352),(236,359),(228,363.5),(219,362.5),(212,357),(207,350),(202,344),(195,342),(187,343.5),(177,346.5)]
NURI_DECK=[(277.5,272),(277.5,245),(281,240.5),(287,239.5),(292.5,243),(296,249),(297.5,256),(297.5,265),(296,272),(292,277.5),(286,279.5),(280.5,277.5)]
WHEELS=[[(303.5,284),(312,291),(316,287),(308,279.5)],[(319.5,285),(325,289.5),(328,284),(322,280)],[(322.5,279.5),(330,282.5),(332.5,276.5),(325,274)],[(306,279),(317,284),(319.5,278),(309,273)],[(311.5,272.5),(320,276),(322,268),(313,264.5)],[(322,272),(328.5,274.5),(330,266.5),(324,264)],[(312,264),(330,266),(331.5,258),(312.5,256)],[(313,255.5),(324,258),(325,251.5),(315,250)],[(319,250.4),(342,262.6),(342.8,261),(319.8,248.9)]]
POND=[(-99.5,18),(-106,15),(-114,13.8),(-122,12),(-126.5,10.5),(-128.5,8.8),(-133,9),(-136,11.8),(-139,14),(-144,14),(-147,12.6),(-153,13.4),(-155,9.5),(-158,6.5),(-160,1),(-158,-7),(-154,-12),(-150,-17.5),(-146,-20),(-140,-16),(-132,-13.5),(-122,-15.5),(-115,-19),(-107,-22),(-98,-23.5),(-95,-17),(-94,-8),(-95,0),(-98.5,5),(-96,11)]
def nuri():
    def flat(q): q=np.array(q); c=q.mean(0); f=lambda x,y:gz(x,y)-gz(310,268); A=np.array([[1,*(p-[310,268])] for p in q]); k=np.linalg.lstsq(A,np.array([f(*p) for p in q]),rcond=None)[0]; return [(q-[310,268]).round(2).tolist(),k.round(4).tolist()]
    zs=gz(287,260); P=lambda x,y,z:[round(x-287,2),round(y-260,2),round(z-zs,2)]
    edge=[(281.5,282.5,4.2),(290,279.8,5.2),(297.6,274.3,5.0),(296.8,262,6.2),(300.6,250.8,4.6),(295.6,241.6,5.0),(286.2,236.6,4.2),(279.6,247.5,6.2),(279.2,261,7.2),(278.4,273.,6.2)]
    W=[house('nuri-stage','평화누리 야외공연장','tentstage',(287,260),0,34,edge=[P(x,y,zs+h) for x,y,h in edge],tips=[0,1,2,4,5,6],peaks=[[2.5,12.5],[4.5,-10.5]],house=[-14.4,-2.,7.6,31.,5.6,4.6],deck=(np.array(NURI_DECK)-[287,260]).round(2).tolist(),
        bridges=[[P(284.5,278,zs+.1),P(284.8,291,gz(284.8,291)+.12),1.9],[P(296.5,251.5,zs+.1),P(311,248.3,gz(311,248.3)+.12),1.9],[P(288,241,zs+.1),P(288.6,229,gz(288.6,229)+.12),1.9]]),
      house('nuri-wheels','바람의 언덕 바람개비','pinwheels',(310,268),0,38,fields=[flat(q) for q in WHEELS]),
      house('nuri-giant1','통일 부르기','reedman',(338.5,380),180,7,h=10.4,w=3.9,seed=1),house('nuri-giant2','통일 부르기','reedman',(332,362.5),180,7,h=9.4,w=4.0,seed=2),house('nuri-giant3','통일 부르기','reedman',(326.5,347),180,7,h=6.6,w=4.0,seed=3,cut=2.6),house('nuri-giant4','통일 부르기','reedman',(322,331.5),180,4,h=2.4,w=3.4,seed=4,cut=6.6),
      house('nuri-shade','','sunshelters',(345,270),0,75,extra=dict(at=[[x-345,y-270,round(gz(x,y)-gz(345,270),2),a] for x,y,a in((320,327,-12),(372,302.5,-28),(381,241.5,8),(337,205,-25),(356,270,4))]))]
    a=np.radians(-102.5); c=np.array([221.,345.5]); z=POND2+1.25; M_=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); L=lambda x,y,h:[*(M_@(np.array([x,y])-c)).round(2).tolist(),round(h-z,2)]
    W.append(house('nuri-cafe','평화누리 물 위 카페','pondcafe',c.tolist(),-102.5+180,24,z=z,bridges=[[[-p for p in L(227,355,0)[:2]]+[0.],[-p for p in L(229,366,0)[:2]]+[round(gz(229,366)-z+.1,2)],2.2],[[-p for p in L(219.5,336.5,0)[:2]]+[0.],[-p for p in L(208.5,320,0)[:2]]+[round(gz(208.5,320)-z+.1,2)],2.2]]))
    return W
POND2=-8.35
def hillpaths():
    """the brick walks of the hill as strips of their own surface"""
    import os; from shapely.geometry import LineString
    e=json.load(open('../../public/dioramas/tours/tour-127548.json')); out=[]
    for p in e['paths']:
        q=np.array(p.get('line') or p.get('points') or p.get('ring'),float).reshape(-1,2)*[1,-1]
        if p.get('kind') in('footway','path','pedestrian','steps','track') and ((q[:,0]>195)&(q[:,1]>155)).mean()>.6 and np.linalg.norm(q,axis=1).min()<440: b=LineString(q+[1.2,1.6]).buffer(1.55,cap_style=2,join_style=1,resolution=3); out.append(np.array(b.exterior.coords).round(1).tolist()[:-1])
    return out
def built():
    HALLRING=[(-13,2),(-26,-50),(-20,-60),(-2,-66),(22,-22),(20,-2)]; houses.append(HALLRING); houses.append(circle(-46,75,12)); houses.append([(-73,-15),(-60,-8),(-52,-36),(-66,-42)])
    W=[lot('ij-lot-west','임진각 앞 주차장',west,(-38,-28),34),lot('ij-lot-coach','대형 버스 주차장',east[:4],(66,50),40,seed=8),lot('ij-lot-north','임진각 주차장',east[4:8],(48,102),48,seed=9),lot('ij-lot-far','임진각 주차장',east[8:],(88,150),66,solar,seed=10)]
    W+=[house('ij-tour','한반도생태평화종합관광센터','tourcentre',(-22.5,120),60.6,26,out=[(-55,100),(-24,93),(0,133),(-21,145)]),
     house('ij-gondola','임진각평화곤돌라 승강장','cablestation',(15,172),57.3,28,out=[(-12,166),(10,199),(38,178),(18,146)]),
     house('ij-nuri','생생누리','whitehall',(-6,49),0,24,ring=[[-20,-12],[11,-18],[20,10],[-11,17]],h=7.8,out=[(-26,37),(5,31),(14,59),(-17,66)]),
     house('ij-cable','파주임진각평화곤돌라','gondolaline',(-120,258),0,620,z=0.,far=470,rope=[[126.7,-75.5,13.6],[120.3,-71.9,13.9],[85.3,-51.,17.5],[-223.1,133.5,42.],[-538.6,342.9,36.],[-554.2,352.2,30.]],towers=[[85.3,-51.,-5.4,17.6],[-223.1,133.5,-12.,42.1],[-538.6,342.9,-10.,36.1]]),
     house('ij-ring','손을 맞잡은 사람들 조형물','ringofpeople',(257,-53),0,7),
     house('ij-tower','기념탑','wartower',(377,-121),0,17),
     house('ij-usmon','미국군 참전기념비','usforces',(74,-57),-115,15,z=gz(74,-57)+.45),
     house('ij-jet','F-4 팬텀 전투기','phantom',(292.5,77.3),-100,10),
     house('ij-sign','임진각 표지탑','signpillar',(311,-72),90,5),
     house('ij-song','망향의 노래비','songstone',(-60,7),70,4,out=circle(-60,7,5)),
     house('ij-pond','연못 정자','hexpavilion',(-97.4,1.5),0,5,z=-6.5,out=circle(-97.4,1.5,5),lift=.55,depth=1.9),
     house('ij-mika','미카3형 244호 증기기관차','mika',(138.9,-27.4),-108,14,z=-.56,out=[(128,-20),(154,-27),(151,-38),(125,-31)]),
     house('ij-rail','장단역 옛 선로','railstrip',(-71,27.5),0,28,line=[[x+71,y-27.5,round(gz(x,y)+.08-gz(-71,27.5),2)] for x,y in zip(np.linspace(-113,-47,12).round(2).tolist(),np.linspace(43.6,18.1,12).round(2).tolist())]),
     house('ij-boards','','showboards',(-70,15),0,26,extra=dict(at=[[x+70,y-15,round(gz(x,y)+.07-gz(-70,15),2),a] for x,y,a in((-63,20,66),(-68,18.2,66),(-73.5,20.8,66),(-79,23.4,66),(-86,26.5,66),(-58,16,-20))],boxes=[[x+70,y-15,round(gz(x,y)+.07-gz(-70,15),2),66] for x,y in((-50,9),(-50.8,5.5),(-49.4,12.5))])),
     house('ij-bunker','지하벙커전시관 BEAT 131','bunker131',(-93.5,39.),-14,6,out=circle(-93,39,6)),
     house('ij-hut','매점','kiosk_',(14,-69),-14,9,w=13.,d=7.,h=3.1,wall='sheetgrey',out=[(5,-64),(22,-68),(20,-76),(3,-72)]),
     house('ij-shuttle','셔틀버스 매표소','kiosk_',(26.5,47),57,6,w=8.6,d=3.,h=2.7,wall='postred',roof='postred',over=.4,out=circle(26,47,6))]
    rides=[['carousel',154,36,6.],['carousel',98,37,5.5],['cups',133,63,7.],['ship',115,58,7.],['chairs',137,32,7.5]]
    o=(130,48); z=gz(*o); W.append(dict(id='ij-rides',name='평화랜드',make='fairground',at=list(o),turn=0,z=round(z,2),clear=False,flat=False,r=44,args=dict(at=[[k,x-o[0],y-o[1],round(gz(x,y)-z,2),0 if k!='ship' else 60,R] for k,x,y,R in rides])))
    [houses.append(circle(x,y,R+2)) for _,x,y,R in rides]
    if NX is not None: W.append(house('ij-jetyard','','jetyard',(292.5,77.3),165,16))
    ISLES=[[(-144,5.5),(-141.8,9),(-138.8,8.6),(-135.8,3),(-139,.8),(-142.4,2.4)],[(-115,-9.5),(-111.5,-13.3),(-107.8,-10),(-109,-6.4),(-112,-8.6)]]
    for i,q in enumerate(ISLES): o=np.mean(q,0).round(1).tolist(); W.append(dict(id=f'ij-isle{i}',name='',make='islet',at=o,turn=0,z=-7.35,clear=False,flat=False,r=6,args=dict(ring=(np.array(q)-o).round(2).tolist(),rocks=3-i,seed=2+i)))
    trees.append([-111.,-10.2,'needleleaved',.34,-6.95]); trees.append([-140.,5.2,'needleleaved',.30,-6.95]); trees.append([-137.6,3.4,'broadleaved',.26,-7.0])
    W+=nuri()
    u=np.array([-.951,.309]); m=np.array([.309,.951])
    for k,s in enumerate(np.arange(-13,15,3.6)): p=np.array([138.9,-27.4])+u*s+m*(5.6+.7*(k%2)); trees.append([*p.round(1).tolist(),'needleleaved' if k%3 else 'broadleaved',round(.62+.07*((k*5)%4),2)])
    W.append(house('ij-letters','임진각 글자 조형물','bigletters',(43,-16.5),172,7,out=[(34,-20),(52,-22),(52,-9),(35,-8)],rows=[['임진각',2.1,1.98,2.55,.14,.42],['IMJINGAK',1.5,0,1.62,.17,.42]]))
    drape=lambda a,b,o,m=1.5: [[round(float(x-o[0]),2),round(float(y-o[1]),2),round(gz(x,y)-gz(*o)+.085,3)] for x,y in np.linspace(a,b,max(2,int(np.hypot(*(np.array(b)-a))/m)+1))]
    o=(38,-6); L=[['yellow',.14,drape((17.5,-1.2),(61,-9.2),o)],['yellow',.14,drape((20,-4.6),(58,-12.2),o)]]+[['yellow',.14,drape((x,-1.2-.184*(x-17.5)),(x+3.4,-4.6-.2*(x+3.4-20)),o)] for x in np.arange(18.6,55,1.55)]+[['white',.13,drape((22,-9.6),(57,-17.6),o)]]
    c=np.array([20.5,33.]); a1=np.array([.97,-.24]); a2=np.array([-.24,-.97]); L+=[['white',.48,drape(c+a2*s-a1*2.1,c+a2*s+a1*2.1,o,2.)] for s in np.arange(-5.5,6,1.05)]
    W.append(house('ij-paint','','paintlines',o,0,42,lines=L))
    W.append(house('ij-quay','','quaywall',(-97,-2),0,16,z=-6.28,line=[[-99.3+97,11.5+2],[-98.9+97,4.6+2],[-95.6+97,-.4+2],[-94.6+97,-8+2],[-95.4+97,-15+2]][::-1],h=1.5))
    q=np.array(POND); q=q if np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])>0 else q[::-1]; i=int(np.argmin(np.hypot(*(q-[-96.5,0]).T))); q=np.roll(q,-i-2,0)[:-3]; o=(-126,-3)
    W.append(house('ij-pond-stones','','rubble',o,0,36,z=-7.35,line=(q-o).round(2).tolist(),k=[.72,1.35],rows=[[.80,.02],[.35,.50],[-.20,.92]]))
    return W+aprons()
