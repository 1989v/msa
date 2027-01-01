import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *; import dem,numpy as np,land
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Polygon
sid='tour-264590'; s,d,x=dem.place(sid); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],600,hill=True); z0=rel.z0; c=np.array([-60.,-70.]); K=np.arange(0,360,7.5); I=lambda *p:np.interp(K,[q[0] for q in p],[q[1] for q in p])
e=np.c_[np.cos(np.radians(K)),np.sin(np.radians(K))]; r=np.arange(110,420,5.); H=np.array([rel.raw(*(c[:,None]+v[:,None]*r)) for v in e]); rr=gaussian_filter1d(r[H.argmax(1)],.8,mode='wrap'); top=H.max(1)
z=gaussian_filter1d(top,.5,mode='wrap')+I((0,9),(45,6),(90,5),(130,8),(155,18),(180,24),(235,24),(260,12),(300,8),(360,9))
st=I((0,.12),(40,.15),(60,.6),(75,.8),(130,.75),(150,.7),(165,.9),(250,.95),(270,.7),(300,.35),(330,.15),(360,.12)); out=I((0,70),(45,70),(75,95),(130,120),(180,145),(235,140),(260,135),(300,110),(330,80),(360,70)); rf=rr+out
ri=rr-I((0,95),(60,70),(120,75),(180,135),(225,140),(270,105),(330,100),(360,95)); si=I((0,.12),(60,.2),(120,.35),(160,.6),(235,.6),(270,.35),(320,.15),(360,.12)); cr=I((0,.45),(45,.5),(90,.75),(130,.7),(170,.9),(240,.9),(290,.6),(330,.4),(360,.45))
at=lambda R:np.array([float(rel.raw(*(c+v*q))) for v,q in zip(e,R)]); zi=np.minimum(at(ri),z-6); zf=at(rf)
ring=np.c_[c+e*rr[:,None],z-z0,c+e*rf[:,None],zf-z0,st,c+e*ri[:,None],zi-z0,si,cr].round(2); print('rim',z.min().round(),z.max().round(),'at',K[z.argmax()],'east',z[0].round())
put(sid,0,0,dict(id='baengnokdam',name='백록담',make='crater',z=0,r=330,keep=1,clear=False,note='정상 해발 1,947 m, 깊이 108 m. 가장자리 선은 30 m 표고 자료의 능선이고, 서쪽 봉우리 높이는 기록에 맞춰 올렸다. 바위의 간격과 크기는 추정',args=dict(ring=ring.tolist(),seed=21,cell=3.1,rows=[42,26],relief=8.5,crown=7,bed=.35,mat='tuff',turf=.74,block=[24,12],wash=0,ribs=.42,inside=2.2)))
P=lambda A0,A1,f0,f1,n=9:[(c+np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])*np.interp(a%360,K,R)*f).round(1).tolist() for R,f,A in((rr,f1,np.linspace(A0,A1,n)),(rr,f0,np.linspace(A1,A0,n))) for a in A]
lake=Polygon(land.ring([a for a in d['areas'] if a['kind']=='water'][0]['ring'])).buffer(-9).buffer(18).buffer(-9); L=lambda b:[[round(a,1),round(q,1)] for a,q in lake.buffer(b).simplify(.6).exterior.coords[:-1]]
put(sid,216,-133,dict(id='baengnokdam-deck',name='백록담 동능정상',make='lookout',up=.6,turn=-100,r=16,clear=False,note='나무 관람 데크. 자리는 지도의 정상 점, 폭과 단 수는 추정',args=dict(w=26,tiers=4,d=2.2,rise=.5)))
put(sid,205,-122,dict(id='baengnokdam-stone',name='',make='monolith',up=0,r=3,clear=False,note='정상석. 크기는 추정',args=dict(rocks=[[0,0,0,1.5,.7,1.9,1.4,.05]],ivy=0)))
way=lambda k:next(land.ring(p['line']) for p in d['paths'] if p['osm'].endswith(k))
dump(dict(main='baengnokdam',front=-14,dist=640,rises=[.26,.34,.42],hill=True,infill=False,suburbs=0,forest=False,grass=[[0,0,880]],wild=True,skip=['way/1120713335','way/1120713336'],
 floors=[[L(0),.3,10]],
 beds=[dict(ring=L(13),mat='scoria',cell=2.4,up=.22,swell=.1),dict(ring=L(0),mat='water',cell=2.6,up=.55)],
 stones=[[L(11),70,.3,1.,'tuff'],[P(-62,55,.52,1.0),3200,.45,2.2,'tuff'],[P(-60,60,1.0,1.22),500,.5,2.2,'tuff'],[P(150,250,.55,.8),260,.6,3.,'tuff']],
 scrub=[[P(215,320,.52,.97,14),1300,.34,'needleleaved',1.8],[P(-50,50,.6,1.0),500,.17,'broadleaved',2],[P(-60,60,1.05,1.7),900,.2,'broadleaved',2],[P(60,140,1.15,2.6),2600,.46,'needleleaved',1.8],[P(255,325,1.25,2.3),2000,.46,'needleleaved',1.8],[P(145,255,1.42,2.1),2200,.46,'needleleaved',1.6],[P(20,60,1.5,2.4),500,.36,'needleleaved',1.6],[P(325,380,1.6,2.2),500,.36,'needleleaved',1.6],[P(60,150,.5,.95),160,.2,'broadleaved',2]],
 trails=[dict(line=way(k).round(1).tolist() if False else [p['osm'] for p in d['paths'] if p['osm'].endswith(k)][0],w=2.2,mat='bark',rail=1.05,rails='bark') for k in('8551','8555','8554')]),f'sites/{sid}.json')
