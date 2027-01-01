"""region, site and landmark entries of the temple below the towers: python jw.py (run in scripts/diorama)"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['S']+'/jw']; import rock,juwang; from rock import DZ,AT,S_,E_; from scipy.interpolate import LinearNDInterpolator; from shapely.geometry import Polygon,Point
SID='tour-126020'; SS=json.load(open(f'../../public/dioramas/tours/{SID}.json')); o=SS['origin']; A_=lambda q:np.asarray(q,float); rg=np.random.default_rng(12); R1=lambda q,n=2:[round(float(v),n) for v in q]; h_=lambda z:round(z-DZ,2)   # h_: height counted from the yard -> from the scene centre
P={}; ax=rock.ax; fr=lambda p,t:(lambda q:A_(p)+A_(q)[...,:1]*[np.cos(np.radians(t+90)),np.sin(np.radians(t+90))]+A_(q)[...,1:2]*[np.cos(np.radians(t+180)),np.sin(np.radians(t+180))])
# the slope with the towers
X,Y,Z,G,m=rock.ground()
for i,j in np.argwhere(m): P[int(i),int(j)]=h_(G[i,j])
# the yard, from the heights of the cameras and the halls
K=[(20,-30,0),(6,-44,-.3),(37,-36,.1),(32,-40,0),(26,-7,0),(45,-20,.1),(47,-27,.1),(40,-5,.1),(30,8,.3),(50,-45,0),(46,-55,-.5),(40,-64,-1.),(37,-72,-1.6),(39,-84,-2.6),(50,-78,-2.4),(58,-88,-2.4),(50,-94,-2.8),(1,-33,-.1),(8,-32,0),(-5,-38.5,-1.5),(-1,-36,-.6),(-4,0,-.1),(-12,6,0),(-10,18,.3),(12,14,.3),(2,41,.2),(20,30,.7),(8,-58,-1.9),(-6,-52,-2.2),(-12,-62,-2.5),(4,-66,-2.2),(-16,-46,-2.4),(-20,-30,-1.8),(22,-66,-1.6),(16,-50,-.4),(28,-56,-.6),(20,-84,-2.6),(30,-96,-3.),
 (72.6,-18.3,2.4),(64,-17,1.2),(66,-26,1.8),(63,-3,.8),(54.7,-9.7,.1),(50,-3,.1),(59,-17,.3),(48.5,-16,0),(57,16,1.4),(59,31,2.6),(50,26,1.2),(70,5,4.2),(82,-20,7),(80,-38,8),(80,-60,8.5),(78,-78,7),(66,-60,.4),(70,-64,1.4),(68,-80,-.2),(62,-42,1.4),(56,-36,.5)]
PG=Polygon([(-22,-96),(56,-98),(70,-92),(80,-78),(82,-58),(80,-36),(82,-18),(74,8),(68,36),(48,40),(22,40),(4,46),(-14,40),(-20,16),(-20,-8),(-26,-30),(-22,-50),(-30,-70)])
inside=[(i,j) for i in range(len(ax)) for j in range(len(ax)) if PG.contains(Point(ax[i],ax[j]))]; near=[(i,j) for i in range(len(ax)) for j in range(len(ax)) if 0<PG.distance(Point(ax[i],ax[j]))<16]
Kx=A_([*K,*[(ax[i],ax[j],rock.dem(ax[i],ax[j])) for i,j in near]]); IN=LinearNDInterpolator(Kx[:,:2],Kx[:,2])
for i,j in inside: P[i,j]=h_(float(IN(ax[i],ax[j])))
zy=lambda x,y:h_(float(IN(x,y)))
pins=[[round(float(ax[i]),3),round(float(ax[j]),3),round(z,2)] for (i,j),z in P.items()]
# halls that the map lacks or has in another place, from photos
GW=((47.2,7.9),-146.4); SU=((57.,-63.3),-165.5); MY=((63.4,-78.2),-170.); SN=((72.6,-18.3),-149.4); SI=((59.,30.7),-146.); JG=((-4.9,-38.5),-122.); MU=((51.2,-87.2),-84.); BO=((54.7,-9.7),-146.); YO=((-3.2,.2),-76.6)
ex=lambda k,p,w,d:dict(id='extra/'+k,rect=[*p[0],w,d,p[1]+90])
extra=[ex('bogwang',BO,18.7,12.),ex('yosa',YO,26.2,11.6),ex('gwaneum',GW,15.4,11.),ex('susun',SU,16.2,7.4),ex('myeongbu',MY,12.2,8.6),ex('sansin',SN,6.4,4.9),ex('side',SI,8.4,7.2),ex('jong',JG,8.6,8.2),ex('mural',MU,11.4,10.2)]
ring=lambda p,x0,y0,x1,y1:[R1(q) for q in fr(*p)([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])]
decks=[dict(ring=ring(GW,-9.6,-8.4,9.6,7.2),z=h_(.8),wall='field'),dict(ring=ring(SU,-9.8,-6.2,23.,6.5),z=h_(0.),wall='field'),dict(ring=ring(SN,-5.,-4.4,5.,4.),z=h_(2.5),wall='field')]
st=lambda i,p,x,y,z,w,h,run:dict(id=i,name='',make='stairs',at=R1(fr(*p)([x,y])),turn=p[1],z=h_(z),clear=False,args=dict(w=w,h=h,run=run))
works=[dict(id='djs-pagoda',name='대전사 삼층석탑',make='pagoda',at=[43.4,-16.8],turn=-146,args=dict(base=[[2.1,.16],[1.28,.52],[1.45,.10],[.98,.50],[1.12,.09]],body=[[.66,.56],[.57,.25],[.49,.22]],roof=[1.16,1.0,.86],t=.10,rise=.17,steps=4,finial=.52)),
 st('djs-st1',GW,0,-8.4,.8,7.4,.8,1.9),st('djs-st2',SN,0,-4.4,2.5,2.2,2.0,3.6),st('djs-st3',SU,0,-6.2,0.,2.4,.9,1.8),
 dict(id='djs-st4',name='',make='stairs',at=[4.6,-44.4],turn=-121,z=h_(-.1),clear=False,args=dict(w=14.,h=1.9,run=4.6))]
F=lambda p,x,y,z:[*R1(fr(*p)([x,y])),h_(z)]
def potrow(a,b,n,y=0): return [[*R1(A_(a)+(A_(b)-a)*(i+.5)/n+rg.normal(0,.12,2)),round(zy(*(A_(a)+(A_(b)-a)*(i+.5)/n)),2),round(float(rg.uniform(.85,1.1)),2)] for i in range(n)]
tubs=[[*q[:3],round(q[3]*.82,2)] for q in potrow((-8.3,-11.2),(5.6,-7.9),17)]+potrow((-1.5,-27.5),(10.6,-24.6),13)+[[*q[:3],round(q[3]*.9,2)] for q in potrow((-8.9,-12.4),(-3.1,-26.6),15)+potrow((6.6,-8.8),(12.,-23.4),14)]; fn=fr(*YO)
yard_=dict(boards=[[*F(BO,0,-5.35,5.55),-146,2.3,.85,'普光殿'],[*F(GW,0,-4.35,5.25),-146.4,2.,.72,'觀音殿']],
 couplets=[[*F(GW,x,-3.72,2.1),-146.4,2.3] for x in(-5.,-1.7,1.7,5.)]+[[*F(BO,x,-3.95,1.3),-146,2.5] for x in(-6.85,-2.35,2.35,6.85)]+[[*F(SU,x,-3.02,.55),-165.5,1.9] for x in(-7.2,-4.3,-1.45,1.45,4.3,7.2)]+[[*F(MY,x,-3.25,.6),-170.,1.95] for x in(-5.,-1.7,1.7,5.)],tubs=tubs,
 tables=[[x,y,round(zy(x,y),2),t] for x,y,t in((37.5,2.,35),(32.5,7.,20),(29.,12.,40))],screens=[[*R1(fn([-9.5,-6.9])),*R1(fn([9.,-6.9])),round(zy(*fn([0,-6.9])),2),1.75]],
 kerbs=[dict(line=[[*q,round(zy(*q),2)] for q in A_(l).round(2).tolist()]) for l in([(42.5,-48.),(41.,-53.),(43.,-58.),(46.5,-57.5),(46.,-51.),(42.5,-48.)],[(44.,-62.),(43.2,-69.),(45.4,-73.),(48.6,-70.),(47.6,-62.),(44.,-62.)],[(13.,-14.8),(19.6,-18.6),(24.4,-22.6),(26.4,-19.),(21.,-13.4),(14.,-10.6),(13.,-14.8)])])
works+=[dict(id='djs-yard',name='',make='templeyard',at=[0,0],turn=-90,z=0,r=90,keep=1,clear=False,args=yard_),
 dict(id='djs-lamps',name='',make='furnish',at=[0,0],turn=-90,z=0,r=90,keep=1,clear=False,args=dict(lamps=[[x,y,round(zy(x,y),2),t] for x,y,t in((26.6,-24.4,40),(36.,7.5,30))]))]
bush=[[x,y,'broadleaved',s] for x,y,s in((44.5,-50.5,.34),(44.3,-55.,.42),(45.5,-65.,.40),(46.3,-69.,.3),(15.,-13.2,.22),(17.2,-15.2,.30),(19.5,-15.8,.24),(21.6,-17.8,.34),(23.2,-20.4,.26),(24.6,-18.6,.2))]+[[x,y,'needleleaved',s] for x,y,s in((45.6,-13.6,.22),(51.6,-22.8,.24),(61.,-24.,.3),(64.,-22.5,.26))]
trees=[[x,y,k,s] for x,y,k,s in((23.6,-16.8,'broadleaved',.52),(30.,20.,'broadleaved',1.5),(40.5,20.5,'broadleaved',1.6),(25.,26.,'broadleaved',1.5),(74.5,-9.,'broadleaved',2.1),(79.,-16.,'broadleaved',2.2),(81.,-25.,'broadleaved',2.1),(70.,1.,'broadleaved',1.9),(64.,12.,'broadleaved',1.6),(70.5,-31.,'broadleaved',1.5),(77.,-34.,'broadleaved',2.),(69.,-45.,'broadleaved',1.6),(72.,-56.,'broadleaved',1.8),(75.,-68.,'broadleaved',1.7),(77.,-80.,'broadleaved',1.7),(72.,-91.,'broadleaved',1.5),(16.,22.,'broadleaved',1.5),(9.,27.,'broadleaved',1.6),(21.,14.,'broadleaved',1.2),(-21.,-6.,'broadleaved',1.4),(-15.,-26.,'broadleaved',1.2))]+bush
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
        if all(np.hypot(p[0]-q[0],p[1]-q[1])>gap*(.7 if q[3]<.35 else 1) for q in pines if abs(q[4]-p[2])<14): pines.append([*R1(p[:2],1),'needleleaved' if rg.random()<.86 else 'broadleaved',round(float(rg.uniform(*size)),2),round(float(p[2])-.35-DZ,1)])
print('trees on the rock',len(pines),'pins',len(pins))
w=lambda q:[R1(p,1) for p in q]
halls={'extra/bogwang':dict(bays=[3,3],front='DDD',back='W',side='W',name='보광전',roof='mat',steps=2,orn=0,turn=-146,base=.9,col=3.75,wall='ochre'),
 'extra/gwaneum':dict(bays=[3,2],front='DDD',back='W',side='W',name='관음전',roof='pal',steps=1,turn=-146.4,base=.75,col=2.8,wall='ochre',leaf='jade'),
 'extra/yosa':dict(bays=[8,3],front='WDDDDDDW',back='W',side='W',name='대전사 요사채',roof='pal',steps=0,turn=-76.6,base=.45,col=2.5,paint='red',wall='ochre'),
 'extra/susun':dict(bays=[7,2],front='DWDDDWD',back='W',side='W',name='수선당',roof='mat',steps=0,turn=-165.5,base=.3,col=1.95,wall='ochre',leaf='jade'),
 'extra/myeongbu':dict(bays=[3,2],front='DDD',back='W',side='W',name='명부전',roof='mat',steps=0,turn=-170,base=.35,col=2.1,wall='ochre',leaf='jade'),
 'extra/sansin':dict(bays=[2,2],front='DD',back='W',side='W',name='산령각',roof='mat',steps=0,turn=-149.4,base=.3,col=2.2,wall='ochre',leaf='jade'),
 'extra/side':dict(bays=[3,2],front='DDD',back='W',side='W',roof='pal',steps=0,turn=-146,base=.5,wall='ochre'),
 'extra/jong':dict(bays=[1,1],front='O',back='O',side='O',roof='pal',steps=1,turn=-122,base=.7,col=2.7),
 'extra/mural':dict(bays=[3,3],front='DDD',back='W',side='W',roof='pal',steps=1,turn=-84,base=.7,col=3.6,wall='ochre'),
 'way/1227968695':dict(bays=[3,2],front='DDD',back='W',side='W',roof='mat',steps=0,turn=-59,base=.6,paint='plain'),
 '검표소':dict(bays=[2,2],roof='mat',steps=0,turn=17,front='DD',back='W',side='W',base=.3,paint='plain'),'상의매표소':dict(bays=[3,2],roof='mat',steps=0,turn=17,front='DDD',back='W',side='W',base=.3,paint='plain')}
reg=dict(name='대전사',origin=dict(lat=o['lat'],lon=o['lon']),around=[[36.396866,129.14578,92]],style='sa',soil=False,face=-146,skip=['way/376622631','way/376622632','way/376622633','way/1227947954','way/1218645042'],extra=extra,
 yard=[w([(-9,-13),(-6,-28),(-9,-41),(6,-50),(24,-60),(33,-74),(30,-90),(46,-95),(56,-80),(52,-56),(57,-42),(62,-26),(64,-18),(60,-2),(54,14),(34,17),(12,17),(4,13),(11,-8)])],
 slab=[[[41.79,-7.55],[51.86,-22.47],[53.93,-21.08],[43.86,-6.15]]],decks=decks,pins=pins,works=works,trees=trees+pines,halls=halls)
json.dump([reg],open('regions/daejeonsa.json','w'),ensure_ascii=False)
site=json.load(open('sites/tour-126020.json')); site.update(clear=[[28.75,-32.03,20],[14.95,-43.75,12],[44,-34,14],[40,-60,12],[42,-80,12],[20,-10,12],[2,-76,24],[16,-58,16]]+[[*R1(A_(AT)+S_*(t['line'][0][0]+t['line'][-1][0])/2+E_*(t['front'][0][1]+t['back'][0][1])/2,1),round(min(t['line'][-1][0]-t['line'][0][0],t['back'][0][1]-t['front'][0][1])/2+1,1)] for t in rock.T],trees=17000,pine=.66,thick=[[215,285,150]],main='extra/bogwang',view=[0,-80,19,55.4,-9.1,25.3])
json.dump(site,open('sites/tour-126020.json','w'),ensure_ascii=False,indent=1)
L=json.load(open('landmarks.json')); i=next(k for k,l in enumerate(L) if l['id']=='juwang-giam'); rx,ry=270.,330.
g2=dict(ar); g2['at']=R1([AT[0]-rx,AT[1]-ry]); g2['ground']=[round(ar['ground'][0]-rx,2),round(ar['ground'][1]-ry,2),*ar['ground'][2:]]
k=111320*np.cos(np.radians(o['lat'])); L[i]=dict(id='juwang-giam',name='기암',make='tuffwall',z=-DZ,r=150,keep=1,clear=False,turn=-90,beyond=40,note='윤곽은 대전사 마당에서 찍은 사진을 재서 옮겼다. 거리와 꼭대기 높이는 사진 여러 장과 알려진 해발 높이로 맞춘 추정이다',args=g2,lat=round(o['lat']+ry/110574,7),lon=round(o['lon']+rx/k,7))
open('landmarks.json','w').write('[\n'+',\n'.join(json.dumps(l,ensure_ascii=False) for l in L)+'\n]\n')
