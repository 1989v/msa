import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; from udo_coast import *
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union,substring
sid='tour-127336'; RISE=[[190,-215,120,13],[-308,-342,46,24]]; rel=land.Relief(d['origin']['lat'],d['origin']['lon'],500,rise=[tuple(r) for r in RISE],hill=True); z0=rel.z0; sea=-z0
E0=Polygon(np.r_[q,[[380,700],[-700,700],[-700,-179]]]).buffer(0); O=E0.buffer(-23).buffer(23); O=O if O.geom_type=='Polygon' else max(O.geoms,key=lambda g:g.area)
beach=Polygon([(246,205),(262,222),(262,268),(284,300),(300,312),(330,330),(262,332),(228,300),(218,240),(232,210)]); land_=O.difference(beach).buffer(-9).buffer(9)
b=np.array((land_ if land_.geom_type=='Polygon' else max(land_.geoms,key=lambda g:g.area)).exterior.coords); b=b if Polygon(b).exterior.is_ccw else b[::-1]
a=np.hypot(b[:,0]+392,b[:,1]+182).argmin(); b=np.roll(b[:-1],-a,0); e=np.hypot(b[:,0]-372,b[:,1]-302).argmin(); foot=LineString(b[:e+1]); L=foot.length; print('len',round(L))
st=3.; f=np.array([foot.interpolate(s).coords[0] for s in np.arange(0,L,st)]); f=gaussian_filter1d(f,9/st,axis=0,mode='nearest'); t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]
cave=lambda x,y,r,h:h*np.exp(-(np.hypot(f[:,0]-x,f[:,1]-y)/r)**4); hol=np.max([cave(-228,-318,26,15),cave(-78,-392,36,16),cave(268,296,12,7),cave(290,95,14,6),cave(285,-70,18,8),cave(300,-285,16,6),cave(200,-460,16,5)],0)
fo=8+3*np.sin(np.arange(len(f))*st/47.)+0*hol; h=np.array([rel.at(*(f[:,:].T+n.T*k)) for k in(14,24,34)]); top=gaussian_filter1d(np.maximum(h[1],h[0])+2.5,14/st); top=np.maximum(top,sea+7); fade=np.clip(np.minimum(np.arange(len(f)),np.arange(len(f))[::-1])*st/50,0.25,1); top=sea+(top-sea)*fade
c=f+n*fo[:,None]; k=slice(None,None,7); P=np.c_[c,top,np.full(len(f),sea-.8),.12+0*top,fo,hol][k].round(1); print(len(P),P[:,2].min(),P[:,2].max())
put(sid,0,0,dict(id='udo-cliff',name='우도봉 절벽',make='bluff',z=0,r=60,keep=1,clear=False,note='발치는 지도의 해안선, 윗면 높이는 30 m 표고 자료. 해식동굴 자리는 사진과 해안선의 만입으로 잡았고 파인 깊이와 층의 두께는 추정',args=dict(path=P.tolist(),cell=2.6,rows=20,back=20.,hold=True,seed=31,rough=1.5,bed=1.7,dip=.035,mat='basalt')))
put(sid,192,-156,dict(id='udo-light',name='우도등대',make='harbour',r=10,flat=14,turn=-90,note='높이 16 m 는 확인하지 못한 값',args=dict(h=16.,sides=20,r=2.2,house=False)))
put(sid,181,-178,dict(id='udo-light-old',name='',make='harbour',r=7,turn=-90,clear=False,note='1906년에 불을 켠 옛 등탑. 자리와 크기 추정',args=dict(h=7.5,sides=16,r=1.6,house=False)))
hull=Polygon(np.r_[f,[[380,700],[-700,700]]]).buffer(1.); rocks=[np.array(p.simplify(1.5).exterior.coords).round(1).tolist()[:-1] for p in getattr(E0.difference(hull).difference(beach.buffer(3)).buffer(-.8).buffer(1.6),'geoms',[]) if p.area>30 and p.centroid.x>-470]; print('reefs',len(rocks))
B=E0.intersection(beach.buffer(8)).difference(hull.buffer(.5)).buffer(-.6); B=B if B.geom_type=='Polygon' else max(B.geoms,key=lambda g:g.area); B=np.array(B.exterior.coords).round(1).tolist()[:-1]
POND=land.ring(next(a['ring'] for a in d['areas'] if a['osm'].endswith('7193'))).round(1).tolist(); PZ=float(np.median(rel.raw(*np.array(POND).T)))-z0; print('pond',PZ+z0)
band=lambda a0,a1,x0,x1:(np.r_[(f+n*a0)[(f[:,0]>x0)&(f[:,0]<x1)],(f+n*a1)[(f[:,0]>x0)&(f[:,0]<x1)][::-1]]).round(1)[::4].tolist()
dump(dict(main=dict(at=[245,-70],r=120,h=60),front=44,dist=400,rises=[.09,.16,.25],coast=True,hill=True,rise=RISE,infill=False,towers=False,low=True,pine=.6,height={'way/1300180850':4},
 grass=[[190,-150,125],[205,20,110],[190,150,90],[120,-330,120],[60,-420,120],[-120,-330,90],[250,-330,90],[170,-470,80],[-250,-330,90],[60,-80,60],[300,-255,80],[20,-545,75],[-235,-190,70],[-75,-520,60],[320,-120,60]],
 floors=[[POND,round(PZ,1),24,1]],
 reef=rocks,reefs=dict(cell=2.4,mat='basalt'),beds=[dict(ring=B,mat='blacksand',low=True,cell=2.4,up=.5,swell=.25)],
 stones=[[B,60,.6,2.2,'basalt']]+[[r,int(min(50,Polygon(r).area/25)),.8,3.,'basalt'] for r in rocks[:14]],
 scrub=[[band(1,13,-420,400),4200,.3,'broadleaved',9],[[[120,-260],[215,-120],[205,40],[190,200],[150,200],[165,0],[110,-160]],260,.22,'broadleaved',1.5]],
 trails=[dict(line='way/242803892',w=2.,mat='bark',rail=1.05,rails='bark'),dict(line='way/242803898',w=2.,mat='bark',rail=1.05,rails='bark')]),f'sites/{sid}.json')
