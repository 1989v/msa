"""region, site and landmark entries of the temple below the towers: python jw.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['S']+'/jw']; import rock,juwang; from rock import DZ,AT,S_,E_; from scipy.interpolate import LinearNDInterpolator; from shapely.geometry import Polygon,Point
SID='tour-126020'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; A_=lambda q:np.asarray(q,float); rg=np.random.default_rng(12); R1=lambda q,n=2:[round(float(v),n) for v in q]; h_=lambda z:round(z-DZ,2)   # h_: height counted from the yard -> from the scene centre
P={}; ax=rock.ax; fr=lambda p,t:(lambda q:A_(p)+A_(q)[...,:1]*[np.cos(np.radians(t+90)),np.sin(np.radians(t+90))]+A_(q)[...,1:2]*[np.cos(np.radians(t+180)),np.sin(np.radians(t+180))])
# the slope with the towers
X,Y,Z,G,m=rock.ground()
for i,j in np.argwhere(m): P[int(i),int(j)]=h_(G[i,j])
# the yard, from the heights of the cameras and the halls
K=[(20,-30,0),(6,-44,-.3),(37,-36,.1),(32,-40,0),(26,-7,0),(45,-20,.1),(47,-27,.1),(40,-5,.1),(30,8,.3),(50,-45,0),(46,-55,-.5),(40,-64,-1.),(37,-72,-1.6),(39,-84,-2.6),(50,-78,-2.4),(58,-88,-2.4),(50,-94,-2.8),(1,-33,-.1),(8,-32,0),(-5,-40,-.2),(-1,-36,-.1),(-4,0,-.1),(-12,6,0),(-10,18,.3),(12,14,.3),(2,41,.2),(20,30,.7),(8,-58,-1.9),(-6,-52,-2.2),(-12,-62,-2.5),(4,-66,-2.2),(-16,-46,-2.4),(-20,-30,-1.8),(22,-66,-1.6),(16,-50,-.4),(28,-56,-.6),(20,-84,-2.6),(30,-96,-3.),
 (72.6,-18.3,2.4),(64,-17,1.2),(66,-26,1.8),(63,-3,.8),(54.7,-9.7,.1),(50,-3,.1),(59,-17,.3),(48.5,-16,0),(57,16,1.4),(59,31,2.6),(50,26,1.2),(70,5,4.2),(82,-20,7),(80,-38,8),(80,-60,8.5),(78,-78,7),(66,-60,.4),(70,-64,1.4),(68,-80,-.2),(62,-42,1.4),(56,-36,.5)]
PG=Polygon([(-22,-96),(56,-98),(70,-92),(80,-78),(82,-58),(80,-36),(82,-18),(74,8),(68,36),(48,40),(22,40),(4,46),(-14,40),(-20,16),(-20,-8),(-26,-30),(-22,-50),(-30,-70)])
inside=[(i,j) for i in range(len(ax)) for j in range(len(ax)) if PG.contains(Point(ax[i],ax[j]))]; near=[(i,j) for i in range(len(ax)) for j in range(len(ax)) if 0<PG.distance(Point(ax[i],ax[j]))<16]
Kx=A_([*K,*[(ax[i],ax[j],rock.dem(ax[i],ax[j])) for i,j in near]]); IN=LinearNDInterpolator(Kx[:,:2],Kx[:,2])
for i,j in inside: P[i,j]=h_(float(IN(ax[i],ax[j])))
# things in the yard stand on the ground as it was baked: it runs between corners 12 m apart and is levelled round the halls
import pickle; pk,gf=os.environ['DIORAMA_WORK']+f'/{SID}/site.pkl',os.environ['S']+'/jw/ground.npy'   # a bake that stops leaves no site file: the last good ground is kept beside this script
if os.path.exists(pk): np.save(gf,pickle.load(open(pk,'rb'))['o']['mesh']['ground']['p'])
g_=np.load(gf); g_=np.unique(g_[(abs(g_[:,0]-25)<90)&(abs(g_[:,1]+25)<100)].round(2),axis=0); BG=LinearNDInterpolator(g_[:,:2],g_[:,2]); zy=lambda x,y:float(BG(x,y))
pins=[[round(float(ax[i]),3),round(float(ax[j]),3),round(z,2)] for (i,j),z in P.items()]
# halls that the map lacks or has in another place, from photos
GW=((47.2,7.9),-146.4); SU=((57.,-63.3),-165.5); MY=((63.4,-78.2),-170.); SN=((72.6,-18.3),-149.4); SI=((59.,30.7),-146.); JG=((-6.6,-41.6),-110.); MU=((49.2,-85.5),-84.); BO=((54.7,-9.7),-146.); YO=((-4.,.3),-78.)
ex=lambda k,p,w,d:dict(id='extra/'+k,rect=[*p[0],w,d,p[1]+90])
extra=[ex('bogwang',BO,18.7,12.),ex('yosa',YO,28.2,13.2),ex('gwaneum',GW,15.4,11.),ex('susun',SU,16.2,7.4),ex('myeongbu',MY,12.2,8.6),ex('sansin',SN,6.4,4.9),ex('side',SI,8.4,7.2),ex('jong',JG,5.6,5.2),ex('mural',MU,11.4,10.2),ex('shop',((6.4,-99.5),8.),15.,13.),ex('ticket',((-7.4,-64.6),17.),8.,6.6)]
ring=lambda p,x0,y0,x1,y1:[R1(q) for q in fr(*p)([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])]
decks=[dict(ring=ring(GW,-9.6,-8.4,9.6,7.2),z=h_(.8),wall='field'),dict(ring=ring(SU,-9.8,-6.2,23.,6.5),z=h_(-.45),wall='field'),dict(ring=ring(SN,-5.,-4.4,5.,4.),z=h_(2.5),wall='field')]
st=lambda i,p,x,y,z,w,h,run:dict(id=i,name='',make='stairs',at=R1(fr(*p)([x,y])),turn=p[1],z=h_(z),clear=False,args=dict(w=w,h=h,run=run))
works=[dict(id='djs-pagoda',name='대전사 삼층석탑',make='pagoda',at=[43.4,-16.8],turn=-146,args=dict(base=[[2.1,.16],[1.28,.52],[1.45,.10],[.98,.50],[1.12,.09]],body=[[.66,.56],[.57,.25],[.49,.22]],roof=[1.16,1.0,.86],t=.10,rise=.17,steps=4,finial=.52)),
 st('djs-st1',GW,0,-8.4,.8,7.4,.8,1.9),st('djs-st2',SN,0,-4.4,2.5,2.2,2.0,3.6),st('djs-st3',SU,0,-6.2,-.45,2.4,.5,1.),
 dict(id='djs-st4',name='',make='stairs',at=[4.6,-44.4],turn=-121,z=h_(-.1),clear=False,args=dict(w=14.,h=1.9,run=4.6))]
F=lambda p,x,y,z:[*R1(fr(*p)([x,y])),h_(z)]
def potrow(a,b,n,y=0): return [[*R1(A_(a)+(A_(b)-a)*(i+.5)/n+rg.normal(0,.05,2)),round(zy(*(A_(a)+(A_(b)-a)*(i+.5)/n)),2),round(float(rg.uniform(.94,1.06)),2)] for i in range(n)]
tubs=[[*q[:3],round(q[3]*.80,2),1] for q in potrow((-1.8,-20.2),(6.5,-15.4),15)]+[[*q[:3],round(q[3]*.80,2)] for q in potrow((-.3,-30.2),(9.3,-26.),14)+potrow((-2.3,-21.2),(-.9,-29.6),13)+potrow((7.5,-17.6),(10.9,-25.),11)]; fn=fr(*YO)
bay=[1.34]+[3.26]*7; post=np.r_[0,np.cumsum(bay)]-sum(bay)/2
yard_=dict(boards=[[*F(BO,0,-5.35,5.9),-146,2.3,.85,'殿光普'],[*F(GW,0,-4.35,5.45),-146.4,2.,.72,'殿音觀'],[*F(SU,1.535,-2.86,1.78),-165.5,1.5,.46,'堂禪修']],
 couplets=[[*F(GW,x,-3.87,1.95),-146.4,2.2] for x in(-5.78,-2.05,2.05,5.78)]+[[*F(BO,x,-3.95,1.3),-146,2.5] for x in(-6.85,-2.35,2.35,6.85)]+[[*F(SU,x,-2.72,.0),-165.5,2.05] for x in(-3.07,0.,3.07,6.14)]+[[*F(MY,x,-2.85,.05),-170.,2.05] for x in(-4.35,-1.45,1.45,4.35)]+[[*F(YO,x,-4.92,.55),-78.,1.85] for x in post[1:]],tubs=tubs,leaves=[[*F(BO,0,-3.56,1.48),-146,[[v,.90] for v in(-6.03,-5.12,-4.21,-3.31,3.31,4.21,5.12,6.03)]+[[v,1.06] for v in(-1.62,-.54,.54,1.62)],2.46],[*F(GW,0,-3.66,1.86),-146.4,[[v,1.] for v in(-4.95,-3.94,-2.94,2.94,3.94,4.95)]+[[v,.89] for v in(-1.35,-.45,.45,1.35)],2.],[*F(SN,0,-1.51,3.11),-149.4,[[v,.79] for v in(-1.49,-.68,.68,1.49)],1.54]],crowns=[[49.3,-64.9,round(zy(49.3,-64.9),2),1.55]],studies=[[*F(SU,0,-2.47,-.33),-165.5,[3.07]*4],[*F(MY,0,-2.57,-.25),-170.,[2.9]*3]],revets=[[*R1(fr(*SU)([-9.8,-6.2])),*R1(fr(*SU)([22.6,-6.2])),round(h_(-.45)-2.5,2),2.5]],fronts=[[*F(YO,0,-4.63,.25),-78.,bay,[1,7],[0]]],
 tables=[[x,y,round(zy(x,y),2),t] for x,y,t in((37.5,2.,35),(32.5,7.,20),(29.,12.,40))],shrubs=[[x,y,round(zy(x,y),2),e] for x,y,e in((14.6,-13.,.5),(16.4,-14.6,.42),(17.6,-13.6,.6),(19.3,-16.,.5),(21.,-17.2,.45),(21.6,-15.4,.62),(24.4,-20.4,.5),(25.,-18.9,.42),(15.8,-12.1,.38),(44.3,-50.,.55),(44.6,-53.4,.48),(44.,-56.,.6),(45.2,-64.,.5),(45.4,-67.,.62),(45.6,-70.6,.46),(45.8,-13.7,.5),(50.,-24.6,.55),(38.8,-4.2,.5),(60.6,-22.6,.82),(64.,-22.5,.6),(41.4,-15.2,.72),(51.6,-22.8,.5))],screens=[[*R1(fn([-10.2,-6.8])),*R1(fn([10.8,-6.8])),round(zy(*fn([0,-6.8])),2),1.55]],
 kerbs=[dict(line=[[*q,round(zy(*q),2)] for q in A_(l).round(2).tolist()]) for l in([(42.5,-48.),(41.,-53.),(43.,-58.),(46.5,-57.5),(46.,-51.),(42.5,-48.)],[(44.,-62.),(43.2,-69.),(45.4,-73.),(48.6,-70.),(47.6,-62.),(44.,-62.)],[(13.,-14.8),(19.6,-18.6),(24.4,-22.6),(26.4,-19.),(21.,-13.4),(14.,-10.6),(13.,-14.8)])])
BEDS=('tubs','tables','kerbs','screens','shrubs','crowns'); half=lambda on:{k_:v for k_,v in yard_.items() if (k_ in BEDS)==on}   # what grows and stands in the yard, and what hangs on the halls
works+=[dict(id='djs-yard',name='',make='templeyard',at=[0,0],turn=-90,z=0,r=90,keep=1,clear=False,args=half(True)),dict(id='djs-fronts',name='',make='templeyard',at=[0,0],turn=-90,z=0,r=90,keep=1,clear=False,args=half(False)),
 dict(id='djs-lamps',name='',make='furnish',at=[0,0],turn=-90,z=0,r=90,keep=1,clear=False,args=dict(lamps=[[x,y,round(zy(x,y),2),t] for x,y,t in((26.6,-24.4,40),(36.,7.5,30))]))]
bush=[[50.1,-70.6,'broadleaved',.2],[50.6,-72.6,'broadleaved',.17]]
trees=[[x,y,k,s] for x,y,k,s in((23.6,-16.8,'broadleaved',.40),(30.,20.,'broadleaved',1.5),(40.5,20.5,'broadleaved',1.6),(25.,26.,'broadleaved',1.5),(74.5,-9.,'broadleaved',2.1),(79.,-16.,'broadleaved',2.2),(81.,-25.,'broadleaved',2.1),(70.,1.,'broadleaved',1.9),(64.,12.,'broadleaved',1.6),(70.5,-31.,'broadleaved',1.5),(77.,-34.,'broadleaved',2.),(69.,-45.,'broadleaved',1.6),(72.,-56.,'broadleaved',1.8),(75.,-68.,'broadleaved',1.7),(77.,-80.,'broadleaved',1.7),(72.,-91.,'broadleaved',1.5),(16.,22.,'broadleaved',1.5),(9.,27.,'broadleaved',1.6),(21.,14.,'broadleaved',1.2),(-21.,-6.,'broadleaved',1.4),(-15.,-26.,'broadleaved',1.2))]+bush
# pines on the heads and ledges of the towers, standing on the finished rock
ar=rock.args(shrubs=.026); FA,NE,_=juwang.tuffwall(**ar); g=NE.m['b']; V=np.concatenate(g.v); Q=np.array(g.f); c=V[Q].mean(1); n=np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]); a=np.linalg.norm(n,axis=1); up=n[:,2]/(a+1e-9); print('rock',len(Q),len(FA.m['b'].f),'bushes',sum(len(x) for x in NE.inst.values()))
top=[]; sd=c[:,:2]-AT; s,d=sd@S_,sd@E_
for t in rock.T: L=A_(t['line']); top.append((L[:,0].min(),L[:,0].max(),L[:,1].max(),t['front'][-1][1]-6,t['back'][0][1]))
head=np.zeros(len(c),bool)
for l,r,z,f,b in top: head|=(s>l)&(s<r)&(d>f)&(d<b)&(c[:,2]>z-13)&(c[:,2]<z+3)
low=lambda p:float(rock.dem(p[0],p[1])); pines=[]
for ok,gap,size in((head&(up>.62),4.2,(.30,.52)),(~head&(up>.72),6.5,(.20,.36))):
    for i in rg.permutation(np.nonzero(ok)[0]):
        p=c[i]
        if np.sin(p[0]*.21+1.)+np.sin(p[1]*.27)+np.sin((p[0]+p[2])*.13)<-.15+.5*rg.random(): continue   # in loose clumps, with bare rims between them
        if all(np.hypot(p[0]-q[0],p[1]-q[1])>gap*(.7 if q[3]<.35 else 1) for q in pines if abs(q[4]-p[2])<14): pines.append([*R1(p[:2],1),'needleleaved' if rg.random()<.86 else 'broadleaved',round(float(rg.uniform(*size)),2),round(float(p[2])-.35-DZ,1)])
# the wood closes up to the foot of both rocks
def wood(x0,x1,y0,y1,gap,skip,z=False):
    o=[]
    for x in np.arange(x0,x1,gap):
        for y in np.arange(y0,y1,gap):
            p=A_([x,y])+rg.uniform(-.42,.42,2)*gap
            if not skip(p): o.append([*R1(p,1),'needleleaved' if rg.random()<.62 else 'broadleaved',round(float(rg.uniform(.9,1.45)),2)]+([round(low(p)-DZ-.4,1)] if z else []))
    return o
def onrock(p):
    a,b=(p-AT)@S_,(p-AT)@E_; return any(A_(t['line'])[:,0].min()-4<a<A_(t['line'])[:,0].max()+4 and t['front'][0][1]-3<b<t['back'][0][1]+3 for t in rock.T)
import jgr
def onjg(p):
    a,b=(p-jgr.AT)@jgr.S_,(p-jgr.AT)@jgr.E_; return any(A_(t['line'])[:,0].min()-5<a<A_(t['line'])[:,0].max()+5 and t['front'][0][1]-4<b<t['back'][0][1]+4 for t in jgr.T)
from scipy.spatial import cKDTree
import jgr,juwang; FJ,_,_=juwang.tuffwall(**jgr.args(shrubs=.0,grow=2.3)); JV=cKDTree(np.concatenate(FJ.m['b'].v)[:,:2])
nearjg=lambda p:JV.query(p)[0]<4.5   # clear of the rock itself, not of the box round it
rt=np.random.default_rng(12); behind=[[*R1(fr(*p)([x+rt.uniform(-1.6,1.6),y+rt.uniform(-1.4,1.4)])),'needleleaved' if rt.random()<.2 else 'broadleaved',round(float(rt.uniform(1.0,1.5)),2)] for p,y0,x0,x1 in((SU,8.6,-16.,8.),(MY,9.2,-7.,16.)) for y in(y0,y0+6.,y0+12.) for x in np.arange(x0,x1,5.2)]; trees+=behind
trees+=[[round(float(x),1),round(float(y),1),'broadleaved',round(float(rt.uniform(.5,.9)),2)] for x,y in rt.uniform((-88,-200),(-28,10),(60,2)) if x<-34-.18*(y+40) or y>-30 and x<-46]
foot=wood(196,442,178,442,8.5,onrock)+wood(-300,-90,452,560,8.5,onjg,True)+wood(-350,-180,536,700,8.5,nearjg,True); print('trees round the rocks',len(foot)); pines+=foot
print('trees on the rock',len(pines),'pins',len(pins))
w=lambda q:[R1(p,1) for p in q]
halls={'extra/bogwang':dict(bays=[3,3],front='DDD',back='W',side='W',name='보광전',roof='mat',steps=2,orn=0,turn=-146,base=.9,col=3.75,wall='ochre'),
 'extra/gwaneum':dict(bays=[3,2],front='DDD',back='W',side='W',name='관음전',roof='pal',steps=1,turn=-146.4,base=.75,col=2.8,wall='ochre',leaf='jade'),
 'extra/yosa':dict(w=round(sum(bay),2),d=9.2,nx=8,ny=3,along=bay,front='WWWWWWWW',back='WWWWWWWW',side='WWW',name='대전사 요사채',roof='pal',steps=0,turn=-78,base=.25,col=2.35,over=2.,pitch=.48,bare=True,paint='red',wall='ochre'),
 'extra/susun':dict(w=12.28,d=4.9,nx=4,ny=2,front='WWWW',back='WWWW',side='WW',name='수선당',roof='mat',steps=0,turn=-165.5,base=.12,col=2.35,over=1.4,bare=True,paint='red',wall='ochre'),
 'extra/myeongbu':dict(w=8.7,d=5.1,nx=3,ny=2,front='WWW',back='WWW',side='WW',name='명부전',roof='mat',steps=0,turn=-170,base=.2,col=2.25,over=1.9,wall='ochre'),
 'extra/sansin':dict(bays=[2,2],front='DD',back='W',side='W',name='산령각',roof='mat',steps=0,turn=-149.4,base=.3,col=2.2,wall='ochre',leaf='jade'),
 'extra/side':dict(bays=[3,2],front='DDD',back='W',side='W',roof='pal',steps=0,turn=-146,base=.5,wall='ochre'),
 'extra/jong':dict(bays=[1,1],front='O',back='O',side='O',roof='pal',steps=0,turn=-110,base=.35,col=1.9),
 'extra/mural':dict(bays=[3,3],front='DDD',back='W',side='W',roof='pal',steps=1,turn=-84,base=.7,col=3.6,wall='ochre'),
 'way/1227968695':dict(bays=[3,2],front='DDD',back='W',side='W',roof='mat',steps=0,turn=-59,base=.6,paint='plain'),
 '검표소':dict(bays=[2,2],roof='mat',steps=0,turn=17,front='DD',back='W',side='W',base=.3,paint='plain'),'extra/ticket':dict(bays=[3,2],roof='mat',steps=0,turn=17,front='DDD',back='W',side='W',base=.3,paint='plain',name='상의매표소'),'extra/shop':dict(bays=[4,3],front='DWWD',back='W',side='W',roof='pal',steps=0,turn=8,base=.2,col=2.6,bare=True,paint='plain')}
reg=dict(name='대전사',origin=dict(lat=o['lat'],lon=o['lon']),around=[[36.396866,129.14578,108]],style='sa',soil=False,face=-146,woods=[[[185,150],[449,150],[449,449],[185,449]]],skip=['way/376622631','way/376622632','way/376622633','way/1227947954','way/1218645042','way/1227967919','way/1227967920'],lawn=[[(-47,18),(-34,-26),(-26,-58),(-23,-86),(-15,-113),(-9,-126),(-3,-165),(-3,-212),(-105,-212),(-98,-120),(-84,-40),(-78,30),(-52,42)],[(57,-100),(62,-95),(70.5,-82),(62.5,-50),(66,-38),(72,-28),(81,-20),(76,-9),(69,-2),(70,16),(80,14),(90,-16),(82,-50),(80,-84),(70,-112),(46,-112),(47,-100)]],extra=extra,
 yard=[w([(-9,-13),(-6,-28),(-9,-41),(6,-50),(24,-60),(33,-74),(30,-90),(46,-95),(56,-80),(52,-56),(57,-42),(62,-26),(64,-18),(60,-2),(54,14),(34,17),(12,17),(4,13),(11,-8)])],
 slab=[[[41.79,-7.55],[51.86,-22.47],[53.93,-21.08],[43.86,-6.15]]],decks=decks,pins=pins,works=works,trees=trees+[t for t in pines if max(abs(t[0]),abs(t[1]))<449],outer=[t for t in pines if max(abs(t[0]),abs(t[1]))>=449],halls=halls,walls=[dict(line=[R1(fn(q)) for q in l],h=h,t=t,style=k) for l,h,t,k in(([(-13.9,-3.4),(-19.,-4.2),(-30.,-3.)],1.35,.5,'rubble'),([(14.6,-6.),(18.5,-9.6),(21.,-15.)],.8,.6,'field'))])
json.dump([reg],open('regions/daejeonsa.json','w'),ensure_ascii=False)
site=json.load(open('sites/tour-126020.json')); site.update(clear=[[28.75,-32.03,20],[14.95,-43.75,12],[44,-34,14],[40,-60,12],[44,-66,10],[42,-80,12],[20,-10,12],[2,-76,24],[16,-58,16]]+[[*R1(A_(AT)+S_*(t['line'][0][0]+t['line'][-1][0])/2+E_*(t['front'][0][1]+t['back'][0][1])/2,1),round(min(t['line'][-1][0]-t['line'][0][0],t['back'][0][1]-t['front'][0][1])/2+1,1)] for t in rock.T],trees=17000,pine=.66,thick=[[215,285,150]],main='extra/bogwang',view=[0,-80,19,55.4,-9.1,25.3])
json.dump(site,open('sites/tour-126020.json','w'),ensure_ascii=False,indent=1)
L=json.load(open('landmarks.json')); i=next(k for k,l in enumerate(L) if l['id']=='juwang-giam'); rx,ry=270.,330.
g2=dict(ar); g2['at']=R1([AT[0]-rx,AT[1]-ry]); g2['ground']=[round(ar['ground'][0]-rx,2),round(ar['ground'][1]-ry,2),*ar['ground'][2:]]
k=111320*np.cos(np.radians(o['lat'])); L[i]=dict(id='juwang-giam',name='기암',make='tuffwall',z=-DZ,r=150,keep=1,clear=False,turn=-90,beyond=40,note='윤곽은 대전사 마당에서 찍은 사진을 재서 옮겼다. 거리와 꼭대기 높이는 사진 여러 장과 알려진 해발 높이로 맞춘 추정이다',args=g2,lat=round(o['lat']+ry/110574,7),lon=round(o['lon']+rx/k,7))
WEST=[0,1,2,3,14,15,16]; EAST=[q for q in range(len(ar['towers'])) if q not in WEST]; L=[l for l in L if l['id']!='juwang-giam-east']; i=next(k_ for k_,l in enumerate(L) if l['id']=='juwang-giam')   # two files, which meet in the cleft beside the highest peak
L.insert(i+1,{**L[i],'id':'juwang-giam-east','name':'','args':{**{k_:v for k_,v in g2.items() if k_!='marks'},'only':EAST}}); L[i]['args']={**g2,'only':WEST}; i+=1
import jgr; rx,ry=-120.,520.; g3=jgr.args(shrubs=.022,grow=2.3); g3['at']=R1([g3['at'][0]-rx,g3['at'][1]-ry]); g3['ground'][:2]=[round(g3['ground'][0]-rx,2),round(g3['ground'][1]-ry,2)]; L=[l for l in L if l['id']!='juwang-janggun']
L.insert(i+1,dict(id='juwang-janggun',name='장군봉 암벽',make='tuffwall',z=-DZ,r=170,keep=1,clear=False,turn=-90,beyond=200,note='윤곽은 대전사 마당에서 찍은 사진을, 거리는 30 m 높이 자료를 따랐다. 사진 세 장의 능선과 맞춰 봤다. 뒤쪽은 추정이다',args=g3,lat=round(o['lat']+ry/110574,7),lon=round(o['lon']+rx/k,7)))
open('landmarks.json','w').write('[\n'+',\n'.join(json.dumps(l,ensure_ascii=False) for l in L)+'\n]\n')
