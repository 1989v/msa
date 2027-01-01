import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *
import numpy as np
from shapely.geometry import LineString,Polygon,Point,box
sid='tour-126438'; W=-8.; f=W-1.6
buf=lambda l,w,c=1:[[round(x,1),round(y,1)] for x,y in LineString(l).buffer(w,quad_segs=3,cap_style=c).simplify(.8).exterior.coords[:-1]]
# x, y, z of crest, z of foot, columns, foot out, hollow
P=[(75,-40,1,f,0,8,0),(40,-46,1,f,0,10,0),(5,-50,1.5,f,0,11,0),(-30,-54,4,f,0,12,0),(-62,-48,10,f,0,11,0),(-92,-36,16,f,.1,8,0),(-118,-18,20,f,.3,5,.5),(-142,-2,21,f,.3,3,1),(-163,14,20.5,f,.3,2,3),(-175,34,19,f,.25,1.5,6),(-176,54,17.5,f,.2,1,8),(-170,70,16,f,.2,1,9),(-160,79,15,f,.3,1,9),(-150,83,14.2,f,.45,1,7),(-141,83,14.0,f,.6,1,4),(-132,79,15.2,f,.6,1.5,2),(-123,69,16.5,f,.5,3,1),(-114,56,16.5,f,.3,5,0),(-104,46,16,f,.1,8,0),(-86,38,15,f,0,11,0),(-55,32,13,f,0,12,0),(-20,29,11,f,0,12,0),(20,23,9,f,0,11,0),(60,22,9,f,0,10,0),(95,19,10,f,0,9,0)]
cx,cy=-145,80
pool=[(-157,75),(-167,68),(-174,54),(-173,35),(-161,15),(-141,0),(-117,-16),(-92,-32),(-62,-40),(-52,-31),(-50,-18),(-64,-6),(-86,6),(-100,18),(-104,33),(-112,48),(-122,62),(-133,74),(-145,79)]
G=dict(path=[[*p[:3],p[3]-1.7,*p[4:6],round(p[6]*1.35,1)] for p in P],back=30.,seed=9,rows=26,rough=1.9,chunk=1.,cell=1.5,mat='mossrock',shelf='mossrock')
sys.path.insert(0,'.'); import sights,bake
face=bake.World(bake.soup(sights.bluff(**G)[0].m['b'])['p']).R; rq=np.random.default_rng(8)
def down(x,y,b,z1,side):
    e=np.array([math.cos(math.radians(b)),math.sin(math.radians(b))]); t=np.array([-e[1],e[0]]); zz=np.arange(z1,W+.1,-.9); lat=np.cumsum(rq.normal(size=len(zz)))*.13+side*np.linspace(0,1,len(zz)); out=-99.; L=[]
    c=was=0; free=False
    for z,c_ in zip(zz,lat):
        c+=(c_-was)*(.6 if free else 1); was=c_
        o=np.array([x,y])+t*c; q,_,_=face.intersects_location(np.array([[*(o+e*16),z]]),np.array([[-e[0],-e[1],0.]]),multiple_hits=False); h=float((q[0][:2]-o)@e) if len(q) else out
        n=max(h+.10,out-.10) if out>-90 else h+.10; free=out>-90 and n>h+.35; out=n; p=o+e*out; L.append([round(float(p[0]-cx),2),round(float(p[1]-cy),2),round(float(z),2)])
    L[-1][2]=W; return L
put(sid,cx,cy,dict(id='cheonjiyeon',name='천지연폭포',make='cascade',z=0,r=46,keep=10,clear=False,note='높이 22 m, 너비 12 m. 자리는 지도의 물길이 못으로 드는 곳. 물줄기 수와 간격은 사진에서 보이는 대로 어림했다',args=dict(rills=[[down(-153.4,80,-72,12.2,.5),.75,.5],[down(-155.6,79.6,-73,12.2,-.4),.45,.2],[down(-158.2,78.6,-75,12.4,.3),.9,.35]],streams=[[3.9,1.0,13.5,W,3.1,-62,2.2,0],[-1.6,2.0,13.3,W,1.1,-66,2.9,.15]],pool=[[[round(x-cx,1),round(y-cy,1)] for x,y in Polygon(pool).buffer(5.5,quad_segs=2).union(Polygon(pool).buffer(15,quad_segs=2).intersection(box(-230,-70,-78,130))).simplify(.8).exterior.coords[:-1]],W])))
put(sid,0,0,dict(id='cheonjiyeon-gorge',name='',make='bluff',z=0,r=20,keep=1,clear=False,note='골짜기 선은 지도의 물 외곽선을 따라 어림했다. 윗면 높이는 30 m 표고 자료와 폭포 높이에서 구했고 파인 깊이는 추정',args=G))
river=[(-62,-24),(-27,-26),(5,-20),(80,-14),(117,-17),(148,-22),(164,-32),(176,-54),(199,-106),(223,-125),(251,-128),(309,-126),(347,-122),(378,-138),(401,-162),(424,-208),(439,-237),(450,-280)]
z=lambda i:W-.5-i*.35
floors=[[[[p[0],p[1]] for p in P],W-1.6,15]]+[[buf(river[i:i+2],15),round(z(i),1)] for i in range(3,len(river)-1)]
bank=[(-98,30),(-96,20),(-80,10),(-58,0),(-30,-8),(5,-4),(40,0),(80,2),(80,8),(60,10),(20,10),(-22,14),(-58,17.5),(-84,24)]
up=[[(-115,197),(-152,130)],[(-152,130),(-161,100),(-150,88)]]
floors+= [[buf(up[0],9),16.],[buf(up[1],9),14.4]]
walk=[(-100,24),(-88,19),(-80,16),(-60,10),(-40,5),(-5,3),(31,2),(67,3)]
# the wood on the edge and on the wall, set out from the line of the cliff
rg=np.random.default_rng(12); ln=LineString([p[:2] for p in P]); C=np.array([ln.interpolate(s).coords[0] for s in np.arange(0,ln.length,1.)]); dn=np.gradient(C,axis=0); dn/=np.linalg.norm(dn,axis=1)[:,None]; nn=np.c_[-dn[:,1],dn[:,0]]; riv=LineString([(-145,70),(-150,88),(-161,100),(-152,130),(-115,197)]); fallat=np.array([-145,80.]); wood=[]; fo=np.interp(np.arange(len(C)),[ln.project(Point(p[:2])) for p in P],[p[5] for p in P])
def belt(a0,a1,gap,s0,s1,n,ok=lambda p,d:True):
    got=[]
    for _ in range(n):
        i=rg.integers(0,len(C)); p=C[i]+nn[i]*rg.uniform(a0,a1); d=np.hypot(*(p-fallat))
        if riv.distance(Point(p))<4.6 or not ok(p,d) or any(np.hypot(p[0]-q[0],p[1]-q[1])<gap for q in got): continue
        got.append(p); wood.append([round(float(p[0]),1),round(float(p[1]),1),'needleleaved' if rg.random()<.12 else 'broadleaved',round(float(rg.uniform(s0,s1)),2)])
belt(3.2,8,3.1,.95,1.35,6000); belt(8,20,3.8,1.1,1.5,6000); belt(1.3,3.8,1.05,.38,.62,12000); belt(-1.2,.2,1.4,.26,.42,4000,lambda p,d:d>75)
near_=lambda p,d:p[0]<-60 and np.hypot(p[0]+129,p[1]-64)>10.5 and (d>38 or (p[0]>-134 and d>12)); belt(-7,0,2.2,.55,1.0,6000,near_); belt(.9,1.7,1.5,.28,.46,5000,lambda p,d:5<d<=75)
far_=np.nonzero((C[:,0]<-92)&(C[:,1]<26)&(np.arange(len(C))<len(C)*.6))[0]; bankl=[[round(float(a),1),round(float(b),1)] for a,b in np.r_[C[far_]-nn[far_]*5.6,(C[far_]-nn[far_]*9.6)[::-1]][::3]]
for i in np.r_[far_,far_[::2]]:   # bushes on the boulders at the water's edge across the pool
    if rg.random()<.62: p=C[i]-nn[i]*rg.uniform(5.9,8.8); wood.append([round(float(p[0]),1),round(float(p[1]),1),'broadleaved',round(float(rg.uniform(.4,.8)),2)])
print('wood',len(wood))
dump(dict(main='cheonjiyeon',front=-50,dist=92,rises=[.1,.16,.24],hill=True,infill=False,towers=False,low=True,pine=.36,trees=9000,wild=True,view=[-117,27,W+6.2,-148,77,W+10.2],plant=wood,clear=[[round(float(a),1),round(float(b),1),3.4] for a,b in (C-nn*2.3)[150:int(ln.length)-90:3]],skip=['way/322121651'],
 floors=[[[[round(a,1),round(b,1)] for a,b in q],*h] for q,*h in floors],
 beds=[dict(ring=[list(p) for p in bank],mat='blacksand',cell=2.4,up=2.4,swell=.12),dict(ring=[[-36,-38],[-10,-37],[20,-34],[60,-29],[95,-29],[95,-36],[60,-42],[10,-46],[-30,-50]],mat='blacksand',cell=2.4,up=2.3,swell=.2),dict(ring=buf([(-66,-22)]+river[1:4]+[(95,-15.5)],9.5),mat='water',cell=3.2,up=1.3),dict(ring=buf([(90,-15)]+river[4:],9.5),mat='water',cell=3.2,up=.55),dict(ring=buf([(-113,300),(-106,242),(-115,197),(-152,130),(-161,103),(-156,99)],5.,2),mat='water',cell=3.,up=.45)],
 stones=[[bankl,95,1.4,2.7,'basalt',-.42],[[-130.5,63.5,.4],1,3.3,3.4,'tuff',-.18],[[-124,60,3.4],5,.9,1.7,'basalt',.1],[[-134,76,3],5,.6,1.3,'basalt',.1]]+[[[[round(float(a),1),round(float(b),1)] for a,b in np.r_[C[i:i+18]-nn[i:i+18]*(fo[i:i+18]+4)[:,None],(C[i:i+18]-nn[i:i+18]*(fo[i:i+18]+1.2)[:,None])[::-1]]],26,.5,1.9,'basalt',-.35] for i in range(150,int(ln.length)-90,17)]+[[[[-104,34],[-97,30],[-97,18],[-82,8],[-58,-2],[-62,-7],[-86,5],[-101,17]],70,.5,1.7,'basalt'],[[[-62,-36],[-46,-36],[-30,-32],[-30,-20],[-48,-15],[-64,-6]],130,1.4,2.7,'basalt',-.5],[[[-122,60],[-110,44],[-104,30],[-109,30],[-116,44],[-126,60]],14,1.1,2.4,'basalt',.1],[[[-30,-34],[60,-24],[100,-24],[100,-10],[60,-10],[0,-14],[-30,-18]],150,1.4,2.5,'basalt',-.5],[[[100,-34],[150,-34],[186,-70],[212,-130],[196,-130],[172,-64],[150,-14],[100,-10]],220,.4,1.5,'basalt'],[[[-122,204],[-108,204],[-140,130],[-140,92],[-164,92],[-168,130]],190,.4,1.5,'basalt']],
 scrub=[[[[-190,20],[-150,-14],[-100,-46],[-40,-62],[20,-60],[60,-50],[60,-34],[0,-38],[-60,-36],[-100,-22],[-140,4],[-166,24],[-176,50]],330,1.0,'broadleaved',6],[[[-112,58],[-100,38],[-60,22],[0,14],[60,8],[90,10],[90,30],[0,40],[-60,46],[-104,66]],280,1.0,'broadleaved',6],[[[-230,60],[-180,-20],[-110,-70],[-20,-90],[60,-80],[60,-50],[-40,-58],[-110,-34],[-176,10],[-188,60],[-170,100],[-200,130]],420,1.1,'broadleaved',3],[[[-150,150],[-138,90],[-100,66],[0,34],[80,30],[80,60],[0,70],[-90,110],[-120,170]],300,1.1,'broadleaved',3],[[[-128,88],[-114,74],[-106,58],[-98,62],[-110,88],[-124,100]],120,1.05,'broadleaved',3],[[[-230,60],[-180,-20],[-110,-70],[-20,-90],[60,-80],[60,-50],[-40,-58],[-110,-34],[-176,10],[-188,60],[-170,100],[-200,130]],420,1.1,'broadleaved',3],[[[-150,150],[-138,90],[-100,66],[0,34],[80,30],[80,60],[0,70],[-90,110],[-120,170]],300,1.1,'broadleaved',3]],
 trails=[dict(line=[[114,4,W+1.6],[113.5,-3,W+2.4],[113,-12,W+2.9],[112.5,-20,W+2.9],[112,-30,W+2.2]],w=3.,mat='slab',rail=1.1,rails='stone'),dict(line=[[x,y,W+1.25] for x,y in walk],w=2.6,mat='slab',rail=1.1,rails='steel')]),f'sites/{sid}.json')
