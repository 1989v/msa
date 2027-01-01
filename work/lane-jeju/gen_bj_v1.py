import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *
import numpy as np; sys.path.insert(0,os.getcwd()); import land
from shapely.geometry import LineString,Point,Polygon
sid='tour-126472'; d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); way={p['osm']:land.ring(p['line']) for p in d['paths']}; A,B='way/1230512979','way/1230512980'
TX,TY=-86.,-62.5; loop=way[A]; W=3.4
put(sid,TX,TY,dict(id='bija-millennium',name='새천년 비자나무',make='veteran',r=8,clear=False,keep=9,note='높이 14 m, 수관 너비 15 m. 자리는 지도의 산책로 갈래 끝으로 추정, 둘레와 가지 모양은 추정',args=dict(h=14.,spread=15.,girth=6.,stems=3,limbs=5,seed=11,cards=70,size=.50)))
ring_=lambda r,a0,a1,n=15:[[round(TX+r*np.cos(a),1),round(TY+r*np.sin(a),1)] for a in np.radians(np.linspace(a0,a1,n))]
# old trees near the walk, at irregular distance
r=np.random.default_rng(6); L=LineString(loop); S_=L.length; E=[]
for s in np.arange(6,S_,11.):
    p=np.array(L.interpolate(s).coords[0]); q=np.array(L.interpolate(min(s+1,S_)).coords[0])-p; n=np.array([-q[1],q[0]])/(np.hypot(*q)+1e-9); c=p+n*r.choice([-1,1])*r.uniform(5.,11.)
    if np.hypot(*(c-[TX,TY]))<13 or L.distance(Point(c))<4.4 or any(np.hypot(c[0]-e[0],c[1]-e[1])<9 for e in E) or np.hypot(*(c-[TX,TY]))>185 or max(abs(c))>440: continue
    E.append([round(float(c[0]),1),round(float(c[1]),1),round(float(r.uniform(9,13)),1),round(float(r.random()*6.28),2)])
print('elders',len(E),'loop',round(S_))
F=np.radians(-40); u=np.array([np.cos(F),np.sin(F)]); from shapely.ops import unary_union
gap=unary_union([Point(TX,TY).buffer(17),LineString([(TX,TY),(TX+u[0]*46,TY+u[1]*46)]).buffer(8)]+[L.buffer(3.2),LineString(way[B]).buffer(7)]+[Point(e[0],e[1]).buffer(4) for e in E]); wood=Point(TX+20,TY+10).buffer(215).difference(gap); wood=[p for p in getattr(wood,'geoms',[wood]) if p.area>300]; cover=[]
for p in wood:   # an outline with holes is cut into strips without any
    for x in np.arange(p.bounds[0],p.bounds[2],24):
        from shapely.geometry import box
        c=p.intersection(box(x,p.bounds[1],x+24,p.bounds[3])); cover+=[[[round(a,1),round(b,1)] for a,b in Polygon(g.exterior).simplify(.8).exterior.coords[:-1]] for g in getattr(c,'geoms',[c]) if g.geom_type=='Polygon' and g.area>60 and not g.interiors]
print('cover',len(cover))
fern=Point(TX,TY).buffer(27).difference(unary_union([LineString(way[B]).buffer(2.3),L.buffer(2.7)])); fern=getattr(fern,'geoms',[fern])
side=lambda k,w0,w1:[[round(x,1),round(y,1)] for x,y in np.r_[np.array(L.parallel_offset(w0,k).coords),np.array(L.parallel_offset(w1,k).coords)[::-1]].clip(-446,446)]
strips=[side(k,2.6,9.) for k in('left','right') if L.parallel_offset(9.,k).geom_type=='LineString' and L.parallel_offset(2.6,k).geom_type=='LineString']; print('strips',len(strips))
near=[TX,TY,190]
dump(dict(main='bija-millennium',front=float(sys.argv[1]) if len(sys.argv)>1 else -40,dist=37,rises=[.22,.34,.5],hill=True,infill=False,towers=False,low=True,pine=.74,trees=9000,
 clear=[[e[0],e[1],3.4] for e in E]+[[TX,TY,17]]+[[round(TX+u[0]*k,1),round(TY+u[1]*k,1),8] for k in range(14,47,6)]+[[-70,-61,7],[-60,-59,7],[-51,-57,7],[-62,-73,9]],elders=E,grass=[[-284,168,70],[-371,45,55],[-135,355,140],[-327,416,85],[400,300,120],[411,100,95],[271,241,50],[241,-56,95],[340,-310,200],[154,-205,75],[30,-415,60]],
 trails=[dict(line=A,w=W,mat='scoria'),dict(line=B,w=2.6,mat='scoria'),dict(line=ring_(6.4,-60,240),w=1.8,mat='bark',rail=1.05,rails='bark')],
 dykes=[dict(line=A,off=W/2+.35,h=.45,near=near,gap=.06),dict(line=A,off=-W/2-.35,h=.45,near=near,gap=.06,seed=5),dict(line=B,off=1.65,h=.45),dict(line=B,off=-1.65,h=.45,seed=7)],
 scrub=[[q,2600,.16,'broadleaved'] for q in strips]+[*[[[[round(a,1),round(b,1)] for a,b in g.exterior.coords[:-1]],int(g.area),.10,'broadleaved'] for g in fern if g.area>30],[[TX+u[0]*32,TY+u[1]*32,17],900,.10,'broadleaved']]+[[q,int(Polygon(q).area/52)+1,.86,'needleleaved'] for q in cover]),f'sites/{sid}.json')
