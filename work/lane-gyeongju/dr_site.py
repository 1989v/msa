import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/tools'))
from regionkit import *; sys.path.insert(0,os.environ['S']); from lanewalls import lanewalls; O=json.load(open('../../public/dioramas/tours/tour-1492402.json'))['origin']; at0=(-60,60)
M=next(json.loads(l.rstrip().rstrip(','))['args']['at'] for l in open('landmarks.json') if '"daereungwon-mounds"' in l)
t=T(); D=dict(roof='mat',steps=1,side='W')
t.new('1492402001',[235.9,-276.1],14.2,8.8,-61,3,2,name='대릉원 정문',paint='dan',roof='mat',steps=1,front='OOO',back='OOO',side='W',core='G',mid=3.2,base=.35,col=3.9,flat=[0,0,16])
t.new('1492402002',[-153.7,173.4],9.2,5.6,107,3,1,name='대릉원 후문',paint='dan',roof='mat',steps=0,front='WGW',back='WGW',base=.3,col=3.)
t.new('1492402003',[94.6,37.2],5.2,4.4,0,1,1,name='대릉원 동쪽 문',roof='mat',steps=0,front='G',back='G',base=.25,col=2.8)
t.H['way/1301227386']=dict(name='연못가 정자',bays=[1,1],turn=138,roof='pal',steps=0,front='O',back='O',side='O',base=.5,col=2.7,over=1.0)
G=W+'617334606'
gx=lambda w,p:[round(p[0]+w*np.cos(np.radians(29)),1),round(p[1]+w*np.sin(np.radians(29)),1)]; mg=(235.9,-276.1)
walls=[[[92.4,170],[89,234],[72,252],[-145,182],[-146,176],[-149.4,174.6]],[[-158.2,171.8],[-161,170],[-168,174],[-231,156],[-236,148],[-242,63],[-168,-20],[-85,-120],[17,-230],[57,-256],[74,-264],[126,-265],[163,-268],[214,-278],gx(-6,mg)],[gx(6,mg),[267,-259],[270,-252],[219,-214],[186,-184],[127,-83],[114,-53],[103,-21],[96,6],[94.8,34.4]],[[94.4,40],[92.8,160]]]
from shapely.geometry import Polygon
zone=[[-242,63],[-236,148],[-231,156],[-168,174],[-145,182],[72,252],[89,234],[94.6,37],[96,6],[114,-53],[127,-83],[186,-184],[219,-214],[270,-252],[267,-259],[240,-279],[232,-284],[214,-278],[163,-268],[126,-265],[74,-264],[57,-256],[17,-230],[-85,-120],[-168,-20]]
r=np.random.default_rng(5); clear=[(x+at0[0],y+at0[1],max(rx,ry)*1.12) for x,y,rx,ry,_,_ in M]+[(-58,86,48),(-58,119,48),(-188,63,28)]
park=Polygon(zone).buffer(-4); wood=Polygon([(76,-246),(78,-217),(92,-203),(102,-160),(113,-80),(127,-83),(186,-185),(219,-214),(262,-250),(240,-266),(214,-274),(163,-264),(126,-261),(80,-260)]); from shapely.geometry import Point,LineString
d=json.load(open('../../public/dioramas/tours/tour-1492402.json')); from shapely.ops import unary_union
paths=unary_union([LineString(np.array(p['line'],float).reshape(-1,2)*[1,-1]).buffer(2.4) for p in d['paths'] if len(p['line'])>3]); pond=Polygon([(-156,97),(-144,107),(-139,114),(-135,114),(-121,103),(-126,93),(-136,82),(-135,79),(-112,65),(-116,61),(-127,59),(-141,60),(-146,64),(-148,68)]).buffer(2.5)
trees=[]; pts=[]
def put(n,area,kind,size,gap):
    x0,y0,x1,y1=area.bounds; k=0
    for _ in range(n*40):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if not area.contains(Point(x,y)) or paths.contains(Point(x,y)) or pond.contains(Point(x,y)) or any(np.hypot(x-a,y-b)<c for a,b,c in clear) or any((x-a)**2+(y-b)**2<gap*gap for a,b in pts): continue
        if any(np.hypot(x-a,y-b)<9 for a,b in((235.9,-276.1),(-153.7,173.4),(94.6,37.2),(-129.7,54.3),(-190,34),(76,-160))): continue
        pts.append((x,y)); kd=kind if isinstance(kind,str) else kind[int(r.random()<.55)]; trees.append([round(x,1),round(y,1),kd,round(r.uniform(*size),2)]); k+=1
        if k>=n: break
put(130,wood,'needleleaved',(.85,1.35),6.2); put(150,park.difference(wood),('broadleaved','needleleaved'),(.6,1.1),9.)
W_=[[x,y,s] for x,y,s in[(-146,90,8.),(-141,70,5.),(-130,100,5.),(-124,64,4.)]]
sys.path.insert(0,'.'); from sights import bell
TT=[[x,y,round(22*float(bell(np.hypot(x,y)/37.5))-.4,2),h,R,q] for x,y,h,R,q in[(-17,-13,13,7.5,.55),(14,-19,14,8,.6),(24,4,12,7,.5),(4,20,13,7.5,.55),(-22,9,11,6.5,.45),(-4,-28,10,6,.42)]]
works=[dict(id='hwangnam-daechong',name='황남대총',make='twin_mound',at=[-58,100],turn=0,r=60,clear=False,args=dict(l=112.,w=76.)),dict(id='drw-sign',name='대릉원 현판',make='nameboard',at=[round(235.9+4.3*np.cos(np.radians(-61)),2),round(-276.1+4.3*np.sin(np.radians(-61)),2)],turn=-61,clear=False,args=dict(words=['dae','reung','won'],z=4.35)),dict(id='cheonmachong',name='천마총',make='tomb_door',at=[-188,63],turn=-97,r=28,clear=False),
 dict(id='bonghwangdae-trees',name='봉황대 느티나무',make='oldtree',at=[-174.9,360.3],turn=-90,clear=False,args=dict(at=TT)),dict(id='drw-lily',name='대릉원 연못 수련',make='lilypads',at=[-143,84],turn=-90,clear=False,args=dict(at=[[a+143,b-84,c,.55] for a,b,c in W_]))]
save('대릉원','daereungwon',dict(name='대릉원',origin=O,zones=[zone],style='minga',soil=False,face=-61,walls=[dict(line=[[round(float(v),1) for v in p] for p in w],h=2.3) for w in walls],extra=t.X,skip=[G,'way/42435919'],halls=t.H,works=works,rocks=[[[-166,120],[-104,120],[-104,52],[-166,52]]],
  paved=[[[-199,39],[-180,39],[-176,30],[-184,24],[-196,25],[-201,33]],[[222,-272],[236,-262],[252,-284],[240,-296]]],trees=trees))
Z=[[[-450,122],[-250,100],[-245,62],[-170,-22],[-87,-122],[15,-232],[56,-259],[74,-267],[212,-282],[224,-292],[240,-450],[-450,-450]]]
save('황남동 한옥마을','hwangnam-dong',dict(name='황남동 한옥마을',origin=O,zones=Z,style='minga',soil=False,face=-90,village=dict(max=420,share=.9,thatch=0),walls=lanewalls('tour-1492402',[[-258,60],[-246,62],[-170,-24],[-88,-124],[14,-234],[56,-262],[56,-330],[-262,-330]],off=2.6,h=1.7,every=22.)))
json.dump(dict(main='hwangnam-daechong',dist=175,view=[-236,58,46,-72,92,4],infill=False,towers=False,low=True,suburbs=3600,pine=.6,skip=[G,'way/42435919','way/1167498406'],clear=[[round(a,1),round(b,1),round(c,1)] for a,b,c in clear]),open('sites/tour-1492402.json','w'),indent=1); print(len(trees))
