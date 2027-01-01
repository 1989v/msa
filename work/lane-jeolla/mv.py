import sys,os; sys.path.insert(0,'.')
from regionkit import *
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
ID='tour-125578'; O=dict(lat=37.259,lon=127.12); t=T()
d=json.load(open(f'../../public/dioramas/tours/{ID}.json')); RI={b['osm']:np.array(b['ring'],float).reshape(-1,2)*[1,-1] for b in d['buildings']}
P0=dict(paint='plain',steps=0,bare=True,wood='old',foot='fieldstone'); PL=dict(paint='plain',wood='old')
NB=[[-372,-122],[-330,-122],[-262,-108],[-215,-92],[-160,-74],[-100,-50],[-55,-32],[-20,-14],[20,8],[60,24],[95,38],[130,58],[165,76],[215,94],[290,110],[340,113],[352,98],[362,70],[365,40],[372,10],[385,-14],[425,-6],[432,60],[442,130],[420,180],[402,222],[350,262],[320,290],[280,290],[270,264],[200,264],[120,256],[95,246],[60,224],[30,216],[-4,276],[-32,272],[-36,200],[-46,150],[-115,112],[-180,126],[-240,162],[-285,150],[-265,110],[-222,70],[-246,22],[-302,-5],[-336,-70]]
SB=[[35,-66],[45,-86],[125,-76],[165,-56],[215,-46],[245,-62],[276,-42],[292,4],[334,8],[334,48],[262,46],[232,50],[200,48],[172,42],[150,30],[134,10],[114,-3],[92,-14],[74,-42]]
LANES=[[[-302,-98],[-274,-64],[-262,-52],[-236,-30],[-212,-36],[-184,-24],[-151,-25],[-135,-13],[-110,-9],[-85,-3],[-55,4],[-40,14],[-8,20],[22,14],[52,32],[76,46],[92,56],[120,76],[150,86],[182,90],[214,100],[232,101]],
 [[-135,-13],[-138,8],[-150,28],[-155,46],[-160,60],[-174,86],[-196,100],[-204,112]],
 [[-138,14],[-118,17],[-98,15],[-82,20],[-80,38],[-64,42],[-61,56],[-70,67],[-84,71],[-98,62],[-115,66],[-112,82],[-119,96]],
 [[4,18],[4,45],[4,70],[4,95],[4,132]],[[118,176],[118,210],[122,221],[150,222],[176,212],[173,175],[175,156],[180,130],[185,110],[200,97]],
 [[175,156],[200,161],[240,161],[274,168],[278,195],[274,236],[240,242],[196,240]],
 [[274,168],[300,181],[334,178],[350,169],[358,156]],
 [[214,100],[244,110],[280,108],[322,108],[346,104]],
 [[-40,14],[-42,46],[-44,70],[-44,112]],
 [[95,-15],[112,-7],[130,-1],[147,12],[166,30],[190,40],[226,46],[262,46]],[[95,-15],[74,-46],[58,-60],[38,-64]],[[262,46],[266,20],[262,-8],[232,-10]]]
# 관아
R=lambda k,parts:cut(ID,W+k,parts)
def part(k,i,q,b,turn,**v): e=f'{E}{k}{i}'; t.X.append(dict(id=e,rect=R(k,[q])[0])); t.H[e]=dict(bays=b,turn=turn,**{**dict(front='D'*b[0],back='W'*b[0],side='W'),**v})
part('539038187','a',(0,.355,.04,.96),[5,1],-79,front='WNWNW',back='DWDWD',roof='mat',base=.35,col=2.5,over=1.05,**P0)
part('539038187','b',(.645,1,.04,.96),[5,1],-79,front='WNWNW',back='DWDWD',roof='mat',base=.35,col=2.5,over=1.05,**P0)
part('539038187','c',(.355,.645,-.16,1.16),[3,2],-79,name='관아 문루',front='RRR',back='RRR',side='RR',floor=2.75,below='G',col=5.3,base=.35,over=1.6,roof='pal',steps=0,stair=0,**PL)
t.H[W+'539038191']=dict(name='관아 동헌',bays=[7,3],turn=-78,front='DDOOODD',back='W'*7,side='DWW',roof='pal',core='D',base=1.0,col=3.5,over=1.75,steps=2,**PL)
# 전통민속관
part('539045361','a',(.02,.335,.14,.78),[5,2],107,front='NWNWN',back='W'*5,side='W',roof='mat',base=.9,col=2.7,over=1.1,**{**P0,'foot':'plaster'})
part('539045361','b',(.665,.98,.14,.78),[5,2],107,front='NWNWN',back='W'*5,side='W',roof='mat',base=.9,col=2.7,over=1.1,**{**P0,'foot':'plaster'})
part('539045361','c',(.335,.665,.02,1.),[3,3],107,name='전통민속관',front='OWO',back='DDD',side='W',core='D',roof='pal',base=.95,col=4.0,over=1.7,steps=5,**PL)
# 한국관
KG=dict(paint='dan',base=1.0,over=1.5,steps=0)
part('766903681','a',(0,1,.32,1.),[9,4],109,name='한국관',front='D'*9,back='D'*9,side='D',roof='pal',col=3.6,**KG)
part('766903681','b',(.0,.39,.0,.36),[3,3],-71,front='DDD',back='D',side='D',roof='pal',col=3.2,**KG)
part('766903681','c',(.68,1,.0,.36),[3,3],-71,front='DDD',back='D',side='D',roof='pal',col=3.2,**KG)
# 완향루
t.H[W+'766903704']=dict(name='완향루',bays=[4,2],turn=-26,roof='pal',front='R',back='R',side='R',floor=1.35,below='O',stone_col=1.15,col=4.0,base=.25,podium=False,gap=[2,2.2],over=1.6,stair=0,steps=0,orn=2,paint='dan')
# 금련사
TM=dict(paint='dan')
t.H[W+'766903709']=dict(name='금련사 대웅전',bays=[3,3],turn=-46,roof='pal',front='DDD',back='W',side='DWW',base=1.1,col=4.0,over=1.9,steps=1,orn=3,**TM)
t.H[W+'766903710']=dict(name='금련사 동쪽 법당',bays=[3,2],turn=44,roof='mat',front='DDD',back='W',side='W',base=.6,col=3.0,over=1.4,steps=1,**TM)
t.H[W+'766903713']=dict(name='금련사 서쪽 법당',bays=[4,2],turn=-135,roof='pal',front='DDDD',back='W',side='W',base=.6,col=3.0,over=1.4,steps=1,**TM)
t.H[W+'766903712']=dict(name='금련사 누각',bays=[3,2],turn=142,roof='pal',front='R',back='R',side='R',floor=.95,below='O',col=3.9,base=.25,over=1.6,stair=0,steps=0,podium=False,gap=[0,2.0],orn=2,**TM)
t.H[W+'766903715']=dict(name='금련사 범종각',bays=[1,1],square=True,turn=-127,roof='moim',front='V',back='V',side='V',base=.4,col=3.3,over=1.6,steps=0,orn=2,**TM)
t.H[W+'766903711']=dict(name='금련사 천왕문',bays=[3,2],turn=-50,roof='mat',front='WOW',back='WOW',side='W',base=.4,col=3.2,over=1.3,steps=1,**TM)
t.H[W+'766903714']=dict(name='금련사 산신각',bays=[1,1],turn=-133,roof='mat',front='D',back='W',side='W',base=.5,col=2.8,over=1.2,steps=1,**TM)
# 장터
t.H[W+'766903684']=dict(name='대장간',bays=[6,3],turn=107,roof='cho',front='OODWOO',back='W'*6,side='W',core='D',base=.3,col=2.6,over=1.05,paint='plain',bare=True,wood='old',foot='fieldstone',steps=0)
part('539038204','a',(0,1,.12,.9),[16,3],139,name='장터',front='O'*16,back='W'*16,side='W',core='D',roof='mat',base=.3,col=3.3,over=1.5,**{**P0,'foot':'plaster'})
t.H[W+'539045317']=dict(bays=[10,4],turn=-79,front='D'*10,back='W'*10,side='W',roof='mat',base=.4,col=3.2,over=1.4,**{**P0,'foot':'plaster'})
for k,n in((539039610,'99칸 양반가'),(539039622,'한약방'),(539045349,'옹기생활관'),(539045295,'카페 다락방'),): t.H[W+str(k)]=dict(name=n,wings=[],**P0)
NAMED={k for k in t.H if k.startswith(W)}|{W+k for k in('539038187','539045361','766903681','539038204')}
ST=[766903683,766903684,766903685,539045342,539045344,539045346,539045347,539038206,539038207,539038209,539038211,539038212,539038214,539038215,539038217,539038218,539038219,766903686,766903687,766903689,766903690,766903691,766903692,766903693,766903694,766903695,539045263,539045265,539045274,539045275,539045349,539045268,766903688,766903696,766903697,766903698,766903699,766903719,766903720,766903737,766903738,539045335,539045336,539045338,539045333,766903722,766903723,539045331,766911351,766911352,766911353,766911354,766911356,766911357,539048704,539048705,539048706,539048707,766911345,766911346,539045329,766903706,766903707]
AM=[539045303,539045305,539045307,539045309,539045311,*range(766903649,766903680),766903642,766911338,766911341,766903740,766903672]
AM=[a for a in AM if a!=766903679 and W+str(a) in RI]; WORLD=[539039606,539039607,766903643,766903644,766903645,766903646,766903647]
B_=unary_union([Polygon(q).buffer(0) for q in RI.values()]); NZ=Polygon(NB); SZ=Polygon(SB); LN=unary_union([LineString(l) for l in LANES]); r=np.random.default_rng(11); TR=[]
OPEN=[[[18,140],[126,140],[126,170],[18,170]],[[186,28],[182,48],[222,52],[232,22],[200,14],[184,18]],[[-190,-6],[-214,-14],[-206,-36],[-176,-24]],[[196,150],[245,150],[245,168],[196,168]]]; OP=unary_union([Polygon(o) for o in OPEN])
BR=unary_union([LineString(q) for q in([[-50,-28],[-39,-55]],[[126,0],[108,36]],[[233,57],[226,97]],[[336,68],[361,73]],[[-173,-110],[-185,-80]])])
def tree(x,y,leaf,k,gap): 
    p=Point(x,y)
    if OP.distance(p)>1 and BR.distance(p)>15 and not(22<x<100 and 148<y<166) and B_.distance(p)>2.4 and LN.distance(p)>2.7 and all((x-q[0])**2+(y-q[1])**2>gap*gap for q in TR): TR.append([round(x,1),round(y,1),leaf,round(k,2)])
for l in LANES:   # old zelkovas and ginkgos stand along every way of the village
    L=LineString(l)
    for sg in(-1,1):
        q=L.offset_curve(sg*4.2)
        for s in np.arange(6,q.length,12.): p=q.interpolate(s+r.uniform(-4,4)); r.random()<.8 and tree(p.x,p.y,'broadleaved' if r.random()<.86 else 'needleleaved',float(r.uniform(.8,1.25)),10)
for _ in range(1500):
    x,y=r.uniform(-370,440),r.uniform(-120,275); p=Point(x,y)
    if (NZ.contains(p) and not(18<x<126 and 140<y<172) and not(352<x<420 and 72<y<108)) or SZ.contains(p): tree(x,y,'broadleaved' if r.random()<.82 else 'needleleaved',float(r.uniform(.65,1.15)),15)
TR3=[]
for _ in range(700):
    x,y=r.uniform(-262,104),r.uniform(-256,-50); p=Point(x,y)
    if Polygon([[-262,-120],[-100,-58],[34,-70],[98,-122],[108,-170],[60,-246],[-140,-258],[-196,-180]]).contains(p) and B_.distance(p)>3.4 and all((x-q[0])**2+(y-q[1])**2>18**2 for q in TR3) and not(-74<x<16 and -190<y<-136): TR3.append([round(x,1),round(y,1),'broadleaved',round(float(r.uniform(.55,.95)),2)])
print('trees',len(TR),len(TR3))
rv=max((np.array(a['ring'],float).reshape(-1,2)*[1,-1] for a in d['areas'] if a.get('osm')=='relation/18097269'),key=len); RV=Polygon(rv).buffer(0); edge=RV.buffer(1.5).exterior; REED=[]; s0=0.
while s0<edge.length:
    l=float(r.uniform(7,26)); from shapely.ops import substring; g=substring(edge,s0,min(edge.length,s0+l)).buffer(float(r.uniform(.8,2.)),cap_style='round').difference(RV).difference(unary_union([LineString(q).buffer(5) for q in([[-50,-28],[-39,-55]],[[126,0],[108,36]],[[233,57],[226,97]],[[336,68],[361,73]],[[-173,-110],[-185,-80]])])); s0+=l+float(r.uniform(4,30))
    REED+=[np.round(np.array(h.simplify(.3).exterior.coords),1).tolist() for h in getattr(g,'geoms',[g]) if h.area>4]
print('reed strips',len(REED))
br=lambda a,b:(np.round((np.array(a)+b)/2,2).tolist(),round(float(np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0]))),1),round(float(np.hypot(b[0]-a[0],b[1]-a[1])),1))
WK=[]
def wk(id,name,make,at,turn=-90,**k): WK.append(dict(id='mv-'+id,name=name,make=make,at=at,turn=turn,**k))
c,a,l=br((-50,-28),(-39,-55)); wk('pyeong','평석교','bridge',c,a,z=-2.35,args=dict(l=l+3,w=3.2,deep=2.6,arches=0,camber=.2,thick=.45,lanes=False),clear=False)
c,a,l=br((233,57),(226,97)); wk('jeju','제주목교','trestle',c,a,z=.75,args=dict(l=l+3,deep=4.4,poles=9),clear=False)
c,a,l=br((126,0),(108,36)); wk('mok2','나무다리','trestle',c,a,z=-.9,args=dict(l=l+3,deep=2.8,poles=0),clear=False)
c,a,l=br((336,68),(361,73)); wk('mok3','나무다리','trestle',c,a,z=1.5,args=dict(l=l+3,w=3.,deep=2.8,poles=0),clear=False)
c,a,l=br((-173,-110),(-185,-80)); wk('west','돌다리','bridge',c,a,args=dict(l=l,w=5.,deep=2.6,arches=0,camber=.2,thick=.5,lanes=False),clear=False)
wk('boat','황포돛배','sailboat',[42,-22],-60,clear=False)
wk('cloth','염색천거리','streamers',[-39,53],args=dict(at=[[-6.2,-8,0,20],[-6.4,-2,0,-10],[-6.2,4,0,30],[-6.4,10,0,0],[-1.4,-5,0,160],[-1.2,1,0,200],[-1.4,7,0,170],[-1.2,13,0,190]]))
wk('swing','그네','ropeswing',[58,-74],-60)
wk('table','장터 마당 탁자','tables',[372,86],-131,args=dict(nx=9,ny=4,off=[[2,1],[6,2],[4,0],[7,3],[1,3]]))
wk('pag','금련사 삼층석탑','pagoda',[-51.5,341.5],-46,args=dict(base=[[2.0,.25],[1.7,.75],[1.9,.16]],body=[[1.0,1.05],[.86,.42],[.74,.36]],roof=[1.9,1.65,1.4],rise=.26,finial=.75)); wk('lan','금련사 석등','lantern',[-46.5,336],-46,args=dict(h=2.9))
D=dict(name='한국민속촌',origin=O,zones=[NB,SB],style='minga',soil=True,face=-75,homes=True,walling='field',open=OPEN,lanes=LANES,deepest=26,village=dict(max=900,share=1,thatch=.35,straw=[W+str(k) for k in ST],tiled=[W+str(k) for k in(*range(539045277,539045299),*range(539038187,539038205),*range(539039610,539039617),*range(539045313,539045325),539045354,539045356,539045358,539045360,539045361,539045363,539048703,*range(766903724,766903736))]),trees=TR,extra=t.X,
 modern=[W+'766903638',W+'766903639',W+'766903640',W+'766903641',W+'766911347',W+'766911348',W+'766911349'],halls={k:v for k,v in t.H.items() if '7669037' not in k or k[-2:] not in('09','10','11','12','13','14','15')},works=[w for w in WK if '금련사' not in w['name']],
 walls=[dict(line=[[42,162],[33,160.5],[29,184],[27,212],[60,221],[86,225],[92,200],[101,180],[98,171]],h=2.1,style='heritage'),
  dict(line=[[196,194],[195,238],[272,242]],h=2.1,style='heritage'),dict(line=[[196,190],[198,166],[238,162]],h=2.1,style='heritage'),dict(line=[[246,162],[272,170],[274,196]],h=2.1,style='heritage')])
TZ=[[-110,315],[-80,312],[-40,312],[-18,332],[-20,362],[-44,374],[-84,384],[-108,378]]
D2=dict(name='금련사',origin=O,zones=[TZ],style='sa',soil=True,face=-46,halls={k:v for k,v in t.H.items() if k not in D['halls']},works=[w for w in WK if '금련사' in w['name']],trees=[])
import cv2
def box4(k):
    (cx,cy),(w,h),a=cv2.minAreaRect(RI[W+str(k)].astype(np.float32)); w,h,a=(w,h,a) if w>=h else (h,w,a+90); best=None
    for n in(a-90,a+90):
        f=np.array([np.cos(np.radians(n)),np.sin(np.radians(n))]); p=np.array([cx,cy])+f*(h/2+.6); hit=LineString([p,p+f*22]).intersection(B_); c=22. if hit.is_empty else Point(p).distance(hit)
        if best is None or c>best[0]: best=(c,n)
    return (float(cx),float(cy)),w,h,(best[1]+180)%360-180
SHOP={766903642:('키즈게임앤카페',dict(roof='clay',trim='white',turret='clay',gables=3,dormers=3)),766903668:('전자게임장',dict(roof='redroof',trim='blue',gables=1)),766903649:('토이빌리지',dict(roof='navy',trim='blue',gables=2,arched=True)),766903652:('민속반점',dict(roof='navy',trim='navy',gables=1,wall='white')),766911338:('네컷포토샵',dict(roof='redroof',trim='yellow',gables=1)),766903650:('위니비니',dict(roof='redroof',trim='yellow',gables=1,arched=True)),539045305:('범퍼카',dict(roof='roof_grey',trim='yellow',gables=2,dormers=0))}
WORLD_=dict(wall='white',trim='white',roof='redroof',arched=True,cloth_=('white','redroof'))
LOOK=[dict(roof='redroof',trim='green'),dict(roof='navy',trim='blue'),dict(roof='redroof',trim='yellow'),dict(roof='roof_grey',trim='redroof'),dict(roof='redroof',trim='white',arched=True)]
RIDE={766903663,766903664,766903662,766903667,539045309,766903671}; OLD={766903657,766903659}
wk2=[]
for i,k in enumerate([*AM,*WORLD]):
    if k in RIDE|OLD: continue
    c,w,h,n=box4(k); nm,arg=SHOP.get(k,('세계민속관',WORLD_) if k in WORLD else ('놀이마을 상점',LOOK[(k*7)%5])); arg=dict(arg); arg.setdefault('gables',max(1,int(w/15))); wk2.append(dict(id=f'mv-s{k%100000}',name=nm,make='cottage',at=[round(v,2) for v in c],turn=round(n,1),args=dict(w=round(w-1.,1),d=round(h-1.,1),h=3.6 if h<14 else 4.2,seed=i,**arg)))
ride=lambda id,name,kind,at,R,turn=-90,**k:wk2.append(dict(id='mv-r'+id,name=name,make='fairground',at=list(at),turn=turn,args=dict(at=[[kind,0,0,0,0,R]]),**k))
ride('1','회전목마','carousel',(-61.7,-182.6),6.6); ride('2','바운스스핀','chairs',(-24.7,-142.2),6.2); ride('3','크레이지스윙','pendulum',(-12.4,-154.5),8.5,-26); ride('4','매직티컵','cups',(5.4,-167.8),6.6); ride('5','드롭앤트위스트','drop',(-30,-171),24.); ride('6','바이킹','ship',(-39,-147),7.2,-70); ride('7','미니바이킹','ship',(-84.7,-158.2),4.2,-17); ride('8','드롭앤트위스트 미니','drop',(-93,-168),9.)
th=np.linspace(0,2*np.pi,25); wk2.append(dict(id='mv-r9',name='패밀리코스터',make='coaster',at=[-18,-228],turn=-90,args=dict(path=[[round(float(34*np.cos(v)*(1+.12*np.sin(3*v))),1),round(float(9.5*np.sin(v)+2.5*np.sin(2*v)),1)] for v in th],h=9.5,mat='steel'),clear=True))
wk2.append(dict(id='mv-totem',name='세계민속관 토템폴',make='totems',at=[-176,-128],turn=-60,args=dict(at=[[-4,0,0],[4,0,0]])))
OH=dict(paint='plain',wood='old',foot='plaster',roof='mat',steps=0,base=.4,over=1.2,col=3.3)
D3=dict(name='한국민속촌 놀이마을',origin=O,zones=[[[-272,-120],[-215,-100],[-160,-78],[-100,-54],[-55,-36],[-38,-52],[34,-66],[50,-90],[98,-120],[112,-170],[96,-196],[90,-240],[60,-250],[-60,-262],[-140,-262],[-176,-258],[-196,-180],[-262,-170]]],style='minga',soil=True,
 halls={W+'766903659':dict(name='귀신전',bays=[9,3],turn=-71,front='WWDDODDWW',back='W'*9,side='W',**OH),W+'766903657':dict(name='전설의고향',bays=[6,4],turn=18,front='WWOODW',back='W'*6,side='W',**OH)},works=wk2,trees=[t for t in TR3],
 yard=[[[-240,-120],[-190,-106],[-120,-78],[-40,-60],[30,-88],[70,-125],[90,-150],[72,-172],[40,-206],[-60,-216],[-130,-200],[-186,-182],[-250,-172]]],face=-70)
POND=dict(name='완향루',origin=O,zones=[[[-18,158],[-4,152],[8,151],[21,168],[6,180],[-8,184],[-18,178]]],style='sa',soil=False,face=-26,bank=.8,channels=[dict(ring=[[16.5,168.9],[8.4,154.7],[-1.6,160.4],[6.3,174.2]],holes=[[[4.8,165.5],[4.7,162.8],[5.6,161.7],[7.2,161.1],[9.2,161.5],[10.9,164.6],[10.7,166.2],[10.2,167.2],[9.0,168.1],[7.6,168.4],[6.5,167.8],[5.5,166.9]]],depth=1.1)],halls={W+'766903704':D['halls'].pop(W+'766903704')},trees=[[8,164.8,'needleleaved',.36]])
GR=unary_union([Polygon(q).buffer(13) for q in RI.values() if NZ.contains(Point(q.mean(0))) or SZ.contains(Point(q.mean(0)))]+[LineString(l).buffer(9) for l in LANES]+[Polygon([[18,140],[126,140],[126,172],[18,172]])]).intersection(unary_union([NZ,SZ])).simplify(1.); GR=[np.round(np.array(g.exterior.coords),1).tolist() for g in getattr(GR,'geoms',[GR])]; D2['yard']=[[[-84,322],[-60,316],[-34,318],[-26,336],[-30,356],[-52,366],[-70,358],[-84,336]]]; D['yard']=[[[346,104],[358,92],[372,44],[428,102],[424,130],[398,162],[352,140]],[[2,136],[16,146],[30,150],[70,146],[122,150],[124,178],[98,170],[60,160],[36,154],[20,152],[2,142]]]
save('한국민속촌','minsokchon',[POND,D,D2,D3])
json.dump(dict(id=ID),open(f'sites/{ID}.json','w')) if not os.path.exists(f'sites/{ID}.json') else None
site(ID,main='관아 동헌',hill=True,view=[-10,-100,36,-40,60,0],infill=False,dirt=False,fresh=True,still=True,grass=GR,reeds=REED,reed=.8)
