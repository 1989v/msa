"""Dongdaemun Design Plaza: one aluminium skin over three buildings, the roofs of turf and the walkable roof set into it, and the sunken plaza under its overhang.
The models share the frame of the site: x east, y north, z in metres above the plaza on the ground floor. The widest outline of the skin is the mapped outline of the building; the outlines of the feet and the
heights of edge, underside and roof were read from the plans, sections and elevations the architects published."""
import numpy as np, hanok as H, functools
from scipy.interpolate import RBFInterpolator,splprep,splev
from scipy.ndimage import gaussian_filter1d,minimum_filter1d
from scipy.spatial import Delaunay,cKDTree
from shapely.geometry import Polygon,LineString,LinearRing,Point
from shapely.ops import unary_union
import shapely
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4); SKIN,CAST='alupanel','fairface'
PU,PV=1.62,1.22          # size of a sheet of the skin, along and across the building
# ---------------------------------------------------------------- outlines
OUT=[(-83.3,27.1),(-82.,31.9),(-80.1,36.8),(-74.9,46.7),(-68.7,56.4),(-52.5,78.3),(-45.7,85.4),(-38.2,91.9),(-30.3,96.4),(-21.9,100.),(-12.8,102.4),(-3.8,104.4),(-.6,105.4),(.6,106.4),(.9,107.3),(.2,108.9),(-4.6,112.5),(-9.3,116.3),(-10.8,117.9),(-12.,119.7),(-13.,121.7),(-13.7,126.),(-13.7,128.4),(-12.8,132.9),(-9.,146.9),(0.,179.5),(9.4,213.6),(15.1,224.9),(21.4,235.1),(24.6,238.8),(28.3,241.4),(32.9,242.9),(37.4,242.7),(41.8,240.9),(45.,237.3),(46.7,233.4),(55.5,204.),(57.8,195.6),(58.2,186.9),(58.2,160.),(58.2,122.3),(58.,112.9),(57.2,103.5),(55.3,94.4),(52.3,85.6),(48.1,77.),(42.1,69.2),(35.4,63.3),(27.6,58.9),(5.,47.1),(-16.6,35.9),(-17.8,34.4),(-18.,32.7),(-17.,31.4),(-15.1,31.1),(20.,34.5),(55.,37.9),(86.8,40.9),(90.5,40.9),(93.9,39.4),(95.7,37.7),(100.2,32.),(101.6,27.7),(101.4,24.4),(100.,21.5),(96.9,18.2),(89.7,13.3),(82.,9.),(54.,-3.6),(25.4,-16.3),(12.9,-21.9),(-1.6,-27.2),(-9.2,-29.2),(-16.9,-30.4),(-26.2,-30.7),(-35.6,-29.4),(-44.7,-26.1),(-53.,-21.3),(-65.5,-11.9),(-76.3,-.7),(-79.2,3.1),(-81.4,7.2),(-82.8,12.),(-83.8,17.1),(-83.8,22.)]
# feet: x, y, height of the ground they stand on
HALL=[(34,241,-.3),(20,229,-.3),(10,208,-.2),(5,190,0),(3.2,185,0),(8,182.6,0),(8,170.4,0),(1.2,168,0),(-1,163,0),(-5,147,0),(-9,130,0),(-11,124,0),(-9,117,0),(-3,114,0),(10,110.5,0),(26,106,0),(40,101,0),(49,98.5,0),(55,101,0),(57,110,0),(57,130,0),(56.6,166,0),(56,169.5,0),(51,171.5,0),(51,181.5,0),(56,184,0),(55,196,0),(52,210,0),(47,225,-.2),(42,236,-.3)]
MUSE=[(10,97.5,-4.8),(22,94.5,-2.3),(32,89,0),(38,82,0),(40,76,0),(38,68,0),(32,62,0),(20,55.5,0),(0,45.5,0),(-12,39.5,0),(-18,37.5,0),(-26,37,0),(-32.5,40,0),(-35.3,45,-7.5),(-36.3,50,-7.5),(-34,60,-7.5),(-30.5,71,-7.5),(-27,81,-7.5),(-22.5,89,-7.5),(-14.5,95.5,-7.5),(-4,98,-7.4)]
LAB=[(-41,20,0),(-36.5,21.2,0),(-20,24.5,0),(10,28,0),(40,31,0),(47,29.4,0),(50,26.6,0),(56,27,0),(61,31,0),(66,34,.3),(80,35.2,1.6),(91,36,3.),(97,28.5,4.),(95,15.,4.4),(80,8,4.1),(66,3,3.7),(57,3,3.5),(50,0,3.4),(47,-3,3.3),(44,-9,3.2),(30,-15,3.),(5,-24.5,2.3),(-5,-27,2.),(-12,-23.,1.8),(-17,-22.5,1.6),(-24,-25,1.3),(-32,-26.5,.9),(-38,-21,-1.5),(-44,-14.5,-4.5),(-50.5,-7.5,-7.2),(-53.5,0,-7.5),(-54,6,-7.5),(-52,12.5,-7.5),(-46.5,17.5,-7.4),(-43.5,19.,-2.)]
# glazed openings in the walls: foot, from, to, height
OPEN=[(0,(8.,182.),(8.,171.),4.1),(0,(51.,172.),(51.,181.),4.1),(1,(-15.5,95.),(-10.,97.2),3.4),(1,(-26.,37.2),(-19.,37.5),3.6),(2,(-38.,20.9),(-31.5,22.3),3.6),(2,(50.5,26.6),(56.,27.),3.4),(2,(-22.8,-24.6),(-17.3,-22.6),3.6),(2,(56.5,2.9),(50.5,.5),3.2),(2,(-52.6,11.),(-47.2,17.),3.2)]
# roofs of turf and the walkable roof
TURF=[[(34.6,238.),(30.5,236.6),(26.,232.),(20.,221.),(13.,205.),(3.,163.),(-6.,125.),(-5.8,121.),(-1.,120.),(3.,122.),(21.,151.),(38.,178.),(47.,182.4),(49.,185.5),(50.4,192.),(47.5,206.),(42.5,225.),(39.,235.)],[(53.6,181.6),(50.4,181.9),(40.,175.),(24.,151.5),(5.2,121.),(4.2,117.6),(6.4,113.2),(22.,106.6),(43.,101.4),(48.5,102.4),(51.,106.),(54.,115.),(54.3,150.)],[(-30.,84.),(-36.,68.),(-42.,50.),(-43.,40.5),(-39.,35.),(-30.,35.4),(5.,52.),(34.,70.),(37.,77.),(35.,83.),(25.,89.),(10.,93.6),(-8.,94.),(-20.,91.6)]]
WALK=[(-41,17),(-30.,25.4),(-20.5,31.5),(-15.,31.6),(40.,36.2),(88.,41.),(103.,38.),(103.,15.),(92.,15.2),(80,10.6),(55,16.5),(20,9.4),(0,4),(-14,.5),(-32,9)]
# heights: x, y, value
TOP=[(34,236,8.6),(33,225,9.6),(30,203,11.2),(26,177,13.8),(22,150,16.6),(19,130,18.7),(20,116,18.3),(-6,130,16.),(3,130,17.6),(34,130,17.5),(44,130,15.6),(52,130,13.2),(58,130,11.3),(-13,130,14.6),(3,177,12.2),(10,177,13.2),(40,177,12.6),(50,177,10.3),(58,177,8.6),(10,210,9.8),(20,210,10.6),(45,210,9.2),(54,208,7.9),(24,236,8.),(45,235,7.6),(4,104,15.5),(12,103,15.9),(25,101,15.3),(42,100,13.),(56,103,11.3),(-9,119,16.4),
 (-34,56,25.6),(-21,62,25.6),(-7,69,24.8),(11,77,21.6),(29,86,17.3),(43,92,14.),(54,96,12.3),(-10,49,24.4),(-11,44,22.6),(10,56,21.8),(30,66,17.8),(45,80,14.2),(-20,92,20.6),(-5,97,18.),(-35,82,22.2),(-50,70,22.4),(-60,45,22.8),(-48,50,24.6),(-75,46,20.),(-45,85,19.),
 (-52,8,27.1),(-34,-8,26),(-4,-15,22.9),(16,-12,20),(40,-1,16.4),(60,7,12.7),(78,9.,9.),(92,13,6.8),(-66,20,24.8),(-60,-2,25.6),(-83,20,20),(-70,-7,21.6),(-45,28,26.2),(-58,28,25.8),(-40,38,25.9),(-41,17,20),(-32,9,21.6),(-14,.5,21.4),(0,4,19.2),(20,8,16.6),(40,13,13.2),(55,16.5,11),(70,13,9.6),(80,10,8.3),(92,15.5,6.6),(-20,32,18.),(-28,27,18.6),(-26,37,21.4),(-30,43,25.2),(-22,-27,23.4),(-22,-31,22.6),(0,-26,21.6),(25,-15,18.8),(45,-7,15.2),(65,1.5,11.8),(82,9,8.2)]
EDGE=[(36,243,5.4),(10,213,6.8),(0,179,8.),(-9,147,9.6),(-13.7,126,10.8),(-9.3,116.3,11.8),(.9,107.3,12.6),(-3.8,104.4,13.2),(-22,100,14.),(-45.7,85.4,13.8),(-68.7,56.4,12.2),(-80,37,11.6),(-83.8,20,11.5),(-76,-.7,11.7),(-53,-21.3,13.6),(-35.6,-29.4,16.6),(-16.9,-30.4,18.4),(-1.6,-27.2,18.),(25.4,-16.3,15.2),(54,-3.6,10.6),(82,9,6.9),(97,18,5.9),(101.6,27.7,5.8),(90,41,7.),(55,37.9,9.3),(20,34.5,12.8),(-15,31.1,15.8),(-18,33,15.4),(-16.6,35.9,15.8),(5,47.1,16.6),(27.6,58.9,15.),(42,69.2,12.2),(52,85.6,10.1),(57.2,103.5,9.2),(58.2,122,8.1),(58.2,187,6.2),(55.5,204,5.8),(46.7,233,5.4)]
DEEP=[(36,243,4),(9,213,4),(-9,147,6),(-13.7,126,6.5),(-3.8,104.4,9),(-22,100,15),(-52,78,22),(-80,37,28),(-83.8,20,28),(-70,-7,24),(-44,-26,12),(-17,-30.4,7.5),(25,-16,8),(54,-3.6,6),(82,9,3.),(101,27,2.5),(20,34.5,2.5),(-18,33,4.5),(5,47,10),(42,69,11),(57,103.5,10),(58,122,9),(58,187,7)]
UNDER=[(36,243,3.2),(9,213,4.4),(0,179,5.),(-9,147,5.8),(-13,126,6.2),(0,107,8.8),(30,98,8.4),(55,94,7.8),(-22,100,8.6),(-52,78,8.2),(-80,37,8),(-83,20,7.9),(-60,10,7.9),(-60,40,8),(-70,-7,7.4),(-44,-26,7.6),(-25,31,9.6),(-17,-30,8.6),(25,-16,7.6),(54,-3.6,6.6),(82,9,5.2),(98,20,4.9),(90,40,4.8),(55,37,5.6),(20,34,7.6),(5,47,9.),(42,69,7.8),(58,122,5.2),(58,177,4.9),(52,210,4.)]
FLOOR=[(-38,18,13.6),(-20,25,13.3),(0,15,12.4),(16,22,11.),(46,26,8.6),(70,28,7.),(86,30,6.1),(101,28,5.5),(30,10,10.2),(20,34,11.4),(55,37,8.2),(60,16,8.),(90,16,6.)]
def _field(C,s=2.):
    C=np.asarray(C,float); f=RBFInterpolator(C[:,:2],C[:,2],kernel='thin_plate_spline',smoothing=s); return lambda P:f(np.atleast_2d(np.asarray(P,float))[:,:2])
top,edge,deep,under,floor_=(functools.lru_cache(None)(lambda C=C,s=s:_field(C,s)) for C,s in((TOP,2.),(EDGE,1.),(DEEP,4.),(UNDER,2.),(FLOOR,1.)))
# ---------------------------------------------------------------- rings of points
def ring(P,step=2.1,tight=.5,soft=.02,far=False):
    """closed smooth curve through P, its points closer together where it turns sharply; further columns of P are carried along"""
    P=np.asarray(P,float); d=len(P[0]); Q=np.r_[P,P[:1]]; w=np.hypot(*np.diff(Q[:,:2],axis=0).T); u=np.r_[0,np.cumsum(w)]; L=u[-1]; n=int(L/.1); t=np.linspace(0,L,n,endpoint=False)
    C=np.stack([np.interp(t,u,Q[:,i]) for i in range(d)],1); k=10.; C=np.stack([gaussian_filter1d(C[:,i],k if i<2 else 7.,mode='wrap') for i in range(d)],1)
    T_=np.gradient(np.r_[C[-3:,:2],C[:,:2],C[:3,:2]],axis=0)[3:-3]; a=np.unwrap(np.arctan2(T_[:,1],T_[:,0])); cv=np.abs(gaussian_filter1d(np.gradient(np.r_[a[-9:]-round((a[-1]-a[0])/(2*np.pi))*2*np.pi,a,a[:9]+round((a[-1]-a[0])/(2*np.pi))*2*np.pi]),4.)[9:-9])/np.hypot(*T_.T)
    h=np.clip(.34/np.maximum(cv,1e-6),tight,step); s=np.cumsum(np.hypot(*T_.T)/h); m=max(12,int(round(s[-1]))); j=np.searchsorted(s,np.arange(m)/m*s[-1]); return C[np.minimum(j,n-1)]
def normals(R):
    """unit normals of a closed ring that point to its left"""
    t=np.roll(R[:,:2],-1,0)-np.roll(R[:,:2],1,0); t/=np.linalg.norm(t,axis=1)[:,None]; return np.c_[-t[:,1],t[:,0]]
def ccw(R): R=np.asarray(R,float); return R if area(R[:,:2])>0 else R[::-1]
def dense(P,step=.3):
    L=LinearRing(np.asarray(P,float)[:,:2]); return np.array([L.interpolate(s).coords[0] for s in np.arange(0,L.length,step)])
class Far:
    """distance to a ring that is exact beside it and has no crease in the middle between two sides"""
    def __init__(s,R,z=None): s.L=LinearRing(R[:,:2]); s.Q=dense(R,.6); s.h=s.L.length/len(s.Q); s.R=R
    def __call__(s,P):
        P=np.asarray(P,float)[:,:2]; e=shapely.distance(shapely.points(P),s.L); o=np.empty(len(P))
        for i in range(0,len(P),800): r2=((P[i:i+800,None]-s.Q[None])**2).sum(2); o[i:i+800]=((s.h*np.maximum(r2,1e-4)**-3).sum(1)/(3*np.pi/8))**-.2
        k=np.clip((e-.6)/1.4,0,1); k=k*k*(3-2*k); return e*(1-k)+np.maximum(o,e*.6)*k
def foot_(P,*a):
    """outline of a foot, kept a little inside the widest outline of the skin"""
    r=ccw(ring(P,*a)); I_=Polygon(ring(OUT,.8,.4)).buffer(-1.3); b=LinearRing(I_.exterior.coords)
    for i in np.flatnonzero(~shapely.contains(I_,shapely.points(r[:,:2]))): r[i,:2]=b.interpolate(b.project(Point(r[i,:2]))).coords[0]
    return r[np.hypot(*(r[:,:2]-np.roll(r[:,:2],1,0)).T)>.08]
def lifted(k,r):
    """outline of foot k with the height at which the skin starts over its glazed openings"""
    r=r.copy(); r_=np.c_[r,r[:,2]]; L=LinearRing(r[:,:2]); s=np.array([L.project(Point(p)) for p in r[:,:2]])
    for j,a,b,h in OPEN:
        if j!=k: continue
        u,v=sorted((L.project(Point(a)),L.project(Point(b)))); inn=(s>=u)&(s<=v) if v-u<L.length/2 else (s>=v)|(s<=u); r_[inn,2]+=h
    return r_
@functools.lru_cache(None)
def shapes():
    o=ccw(ring(OUT,.8,.4)); O=Polygon(o); F=[lifted(k,foot_(P,.8,.4)) for k,P in enumerate((HALL,MUSE,LAB))]
    W=Polygon(WALK).buffer(1.5).buffer(-1.5).intersection(O.buffer(-.9)); W=ccw(ring(np.array(W.exterior.coords)[:-1],.8,.4)); T_=[ccw(ring(P,.8,.4)) for P in TURF]; return dict(out=o,O=O,feet=F,walk=W,turf=T_,dout=Far(o),dfeet=[Far(f) for f in F],kd=[cKDTree(f[:,:2]) for f in F])
# ---------------------------------------------------------------- heights
def up(P):
    """roof side of the skin"""
    S=shapes(); d=S['dout'](P); zn=edge()(P); W=np.maximum(deep()(P),1.5); t=np.clip(d/W,0,1); g=(1-(1-t)**1.9)**.60; return zn+(top()(P)-zn)*g
def low(P):
    """underside and walls of the skin, down to the feet of the three buildings"""
    S=shapes(); P=np.asarray(P,float)[:,:2]; d=S['dout'](P); D=np.stack([f(P) for f in S['dfeet']],1); o=np.sort(D,1); d1,d2=o[:,0],o[:,1]; w_=np.maximum(d1,.05)**-2.; zf=np.stack([S['feet'][i][S['kd'][i].query(P)[1],2] for i in range(3)],1); w=np.maximum(D,.02)**-4.; z0=(zf*w).sum(1)/w.sum(1)
    zn,zu=edge()(P),under()(P); A,V=16.,9.; k=np.minimum(1,np.minimum((d1+d)/(A+V),((d1+d2)*.5/A)**1.)); k=np.maximum(k,.02); ga=1-(1-np.clip(d1/(A*k),0,1))**2.6; gb=(1-(1-np.clip(d/(V*k),0,1))**2)**.62; return z0+(zu-z0)*ga+(zn-zu)*(1-gb)
# ---------------------------------------------------------------- triangles between rings
GLASS='coatedglass'
def reach(P,N,others,most):
    """how far each point can go along its normal before something else is nearer than where it came from"""
    D=np.full(len(P),most); own=LinearRing(P); alive=np.ones(len(P),bool); G=unary_union([LinearRing(o[:,:2]) for o in others]) if others else None
    for t in np.arange(.25,most+.01,.25):
        q=shapely.points(P+N*t); bad=shapely.distance(q,own)<t*.90
        if G is not None: bad|=shapely.distance(q,G)<t*1.06
        hit=alive&bad; D[hit]=np.maximum(t-.25,.12); alive&=~bad
        if not alive.any(): break
    return D
def calm(D,n=3): return np.minimum(D,gaussian_filter1d(minimum_filter1d(D,2*n+1,mode='wrap'),n,mode='wrap'))
def strip(P,N,D,fr): return [P+N*(D*f)[:,None] for f in fr]
def fill(region,bounds,step,gap=.62):
    """points and triangles that fill a region; bounds are its rings in order and come first among the points"""
    B=np.concatenate(bounds); x0,y0,x1,y1=region.bounds; h=step*.866; X=[]
    for j,y in enumerate(np.arange(y0,y1,h)): x=np.arange(x0+(j%2)*step/2,x1,step); X.append(np.c_[x,np.full(len(x),y)])
    X=np.concatenate(X); sh=shapely.points(X); X=X[shapely.contains(region,sh)&(shapely.distance(sh,region.boundary)>step*gap)]; V=np.r_[B,X]; t=Delaunay(V+np.random.default_rng(1).normal(0,1e-5,V.shape)).simplices; c=V[t].mean(1); ok=shapely.contains(region,shapely.points(c)); a=V[t]; ar=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); t=t[ok&(np.abs(ar)>1e-4)]; ar=ar[ok&(np.abs(ar)>1e-4)]; t[ar<0]=t[ar<0][:,::-1]
    e={(min(a,b),max(a,b)) for q in t for a,b in((q[0],q[1]),(q[1],q[2]),(q[2],q[0]))}; i=0; miss=0
    for b in bounds: n=len(b); miss+=sum((min(i+j,i+(j+1)%n),max(i+j,i+(j+1)%n)) not in e for j in range(n)); i+=n
    return V,t,miss
class Sheet:
    """points of the skin with their triangles, given in plan"""
    def __init__(s): s.P=[]; s.n=0; s.F=[]
    def pts(s,P): s.P.append(np.asarray(P,float)[:,:2]); i=np.arange(len(P))+s.n; s.n+=len(P); return i
    def band(s,a,b):
        """triangles between two rings of equally many points, a outside (to the right) and b to the left"""
        j=np.roll(np.arange(len(a)),-1); s.F+=[np.c_[a,a[j],b[j]],np.c_[a,b[j],b]]
    def area_(s,region,idx,step,down=False):
        P=np.concatenate(s.P); V,t,miss=fill(region,[P[i] for i in idx],step); k=sum(len(i) for i in idx); new=s.pts(V[k:]); m=np.r_[np.concatenate(idx),new]; s.F.append(m[t][:,::-1] if down else m[t]); return miss
UPR,LOR,FTR=(.02,.065,.14,.25,.40,.60,.80,1.),(.03,.10,.22,.42,.70,1.),(.10,.24,.44,.70,1.)
@functools.lru_cache(None)
def sheets(lite=False):
    S=shapes(); st=(4.6,1.3) if lite else (2.0,.55); o=ccw(ring(OUT,*st)); N=normals(o); hol=[S['walk'],*S['turf']]; ho=[ccw(ring(r[::4],st[0],st[1])) for r in hol]; up_,lo_=Sheet(),Sheet(); fr=lambda f:f[1::2] if lite else f
    D=calm(reach(o[:,:2],N,hol,9.)*.62); a=up_.pts(o); prev=a
    for R in strip(o[:,:2],N,D,fr(UPR)): b=up_.pts(R); up_.band(prev,b); prev=b
    last=np.concatenate(up_.P)[prev]; hi=[up_.pts(r) for r in ho]; reg=Polygon(last).buffer(0)
    for r in ho: reg=reg.difference(Polygon(r[:,:2]))
    m1=up_.area_(reg,[prev,*hi],st[0]*1.5)
    feet=[lifted(k,foot_(P,*st)) for k,P in enumerate((HALL,MUSE,LAB))]; D=calm(reach(o[:,:2],N,feet,6.)*.45); a2=lo_.pts(o); prev=a2; rows=strip(o[:,:2],N,D,fr(LOR))
    for R in rows: b=lo_.pts(R); lo_.band(b,prev); prev=b
    reg=Polygon(rows[-1]).buffer(0); ids=[prev]; foot=[]
    for k,f in enumerate(feet):
        n=-normals(f); D=calm(reach(f[:,:2],n,[g for j,g in enumerate(feet) if j!=k]+[o],6.)*.45); p=lo_.pts(f); foot.append(p); pr=p
        for R in strip(f[:,:2],n,D,fr(FTR)): b=lo_.pts(R); lo_.band(pr,b); pr=b
        reg=reg.difference(Polygon(R).buffer(0)); ids.append(pr)
    m2=lo_.area_(reg,ids,st[0]*1.4,True); return dict(up=up_,lo=lo_,o=o,holes=ho,hi=hi,feet=feet,foot=foot,miss=(m1,m2))

# ---------------------------------------------------------------- rows and columns of sheets
def along(R,P):
    """position along a ring of the point nearest to P, that point, and the direction of the ring there"""
    Q=dense(R,.1); u=np.arange(len(Q))*.1; t=np.roll(Q,-3,0)-np.roll(Q,3,0); t/=np.linalg.norm(t,axis=1)[:,None]; i=cKDTree(Q).query(P)[1]; return u[i],Q[i],t[i],len(Q)*.1
def climb(f,a,b,za,n=12):
    """length of the way over the surface f from a to b"""
    t=np.linspace(0,1,n+1)[1:]**1.9; q=a[:,None]+(b-a)[:,None]*t[None,:,None]; z=f(q.reshape(-1,2)).reshape(len(a),n); z=np.c_[za,z]; d=np.linalg.norm(b-a,axis=1)[:,None]*np.diff(np.r_[0,t])[None]; return np.hypot(d,np.diff(z,axis=1)).sum(1)
def sheeting(P,F,f,R,sign,zr):
    """corner coordinates in sheets: along the ring R and over the surface away from it"""
    u,q,t,L=along(R,P); v=sign*climb(f,q,P,zr(q)); c=P[F].mean(1); uc,qc,tc,_=along(R,c); U=u[F]; dU=(U-uc[:,None]+L/2)%L-L/2; near=np.abs(dU)<np.maximum(4.,1.6*np.linalg.norm(P[F]-c[:,None],axis=2)); pr=((P[F]-qc[:,None])*tc[:,None]).sum(2); dU=np.where(near,dU,pr); n=round(L/PU); return np.stack([(uc[:,None]+dU)/L*n-200*np.round(uc[:,None]/L*n/200),v[F]/PV],2)
def parted(P,F,cost):
    """triangles cut along the lines where the field of least cost changes, and the field each piece lies in, so that two lays of sheets meet on a clean line"""
    C=cost(P); l=C.argmin(1); V=list(P); K={}; out=[]; lab=[]
    def on(a,b):
        k=(min(a,b),max(a,b))
        if k not in K: x,y=l[k[0]],l[k[1]]; u=C[k[0],x]-C[k[0],y]; v=C[k[1],x]-C[k[1],y]; t=np.clip(u/(u-v) if abs(u-v)>1e-9 else .5,.04,.96); K[k]=len(V); V.append(P[k[0]]+(P[k[1]]-P[k[0]])*t)
        return K[k]
    for t in F:
        a=l[t]
        if a[0]==a[1]==a[2]: out.append(t); lab.append(a[0]); continue
        if len(set(a))==3:
            m=[on(t[i],t[(i+1)%3]) for i in range(3)]; V.append(np.mean([V[x] for x in m],0)); c=len(V)-1
            for i in range(3): out+=[[t[i],m[i],c],[t[i],c,m[i-1]]]; lab+=[a[i]]*2
            continue
        i=next(i for i in range(3) if a[(i+1)%3]==a[(i+2)%3]); p,q,r=t[i],t[(i+1)%3],t[(i+2)%3]; x,y=on(p,q),on(p,r); out+=[[p,x,y],[x,q,r],[x,r,y]]; lab+=[a[i],l[q],l[q]]
    return np.array(V),np.array([list(map(int,t)) for t in out]),np.array(lab)
def skin(g,lite=False):
    s=sheets(lite); S=shapes(); o=s['o']; n=len(o); ze=edge()(o)
    Pu,Fu=np.concatenate(s['up'].P),np.concatenate(s['up'].F); zu=up(Pu); zu[:n]=ze; Uu=sheeting(Pu,Fu,up,S['out'],1,edge())
    Pl,Fl=np.concatenate(s['lo'].P),np.concatenate(s['lo'].F); fields=lambda q:(lambda D,d:np.c_[.786*D,d-2.*np.clip(15-(D.min(1)+d),0,None)])(np.stack([f(q) for f in S['dfeet']],1),S['dout'](q)); Pl,Fl,lb=parted(Pl,Fl,fields); zl=low(Pl); zl[:n]=ze; Ul=sheeting(Pl,Fl,low,S['out'],-1,edge())
    for i,f in zip(s['foot'],s['feet']): zl[i]=f[:,2]
    for k,f in enumerate(S['feet']):
        m=lb==k
        if m.any(): Ul[m]=sheeting(Pl,Fl[m],low,f[:,:2],1,lambda q,f=f:f[cKDTree(f[:,:2]).query(q)[1],2])
    m=np.r_[np.arange(n),np.arange(n,len(Pl))+len(Pu)-n]; V=np.r_[np.c_[Pu,zu],np.c_[Pl,zl][n:]]; F=np.r_[Fu,m[Fl]]; U=np.concatenate([Uu,Ul]); g.add(V,F.tolist(),list(U),I[SKIN],.5,True); return s
def patch(g,R,f,mat,step,dz=0.,uv=1.,smooth=True,holes=()):
    """surface at the heights f inside the ring R"""
    reg=Polygon(R[:,:2])
    for h in holes: reg=reg.difference(Polygon(h[:,:2]))
    V,t,_=fill(reg,[R[:,:2],*[h[:,:2] for h in holes]],step); z=f(V)+dz; P=np.c_[V,z]; g.add(P,t.tolist(),[V[q]*uv for q in t],I[mat],.5,smooth)
def rim(g,R,f,w,h,mat,inn=True,closed=True,dz=0.):
    """kerb of width w and height h along a ring, on its left or right"""
    N=normals(R)*(1 if inn else -1); a=np.c_[R[:,:2],f(R[:,:2])+dz]; b=np.c_[R[:,:2]+N*w,f(R[:,:2]+N*w)+dz]; e=np.array([0,0,h]); P=np.stack([a,a+e,b+e,b],1); P=np.r_[P,P[:1]] if closed else P; grid(g,P,I[mat],smooth=False,rnd=.5,flip=not inn)
def walkway(g,s,lite):
    """the walkable roof in its trough: slabs, the white kerb round them, and the glazed or clad face under the edge of the skin"""
    R=s['holes'][0]; F_=floor_(); zl=up(R[:,:2]); zf=F_(R[:,:2]); hi=zl-zf; m=ccw(R)[:,:2]; patch(g,R,F_,'courtpave',7. if lite else 4.)
    B=np.c_[R[:,:2],np.minimum(zf,zl-.05)]; T_=np.c_[R[:,:2],np.maximum(zl,zf+.02)]; n=len(R); N=normals(R)
    for i in range(n):
        j=(i+1)%n; h=max(T_[i,2]-B[i,2],T_[j,2]-B[j,2]); k=GLASS if h>2.4 else 'cleanwhite'; L=np.linalg.norm(R[j,:2]-R[i,:2]); g.add(np.array([B[j],B[i],T_[i],T_[j]]),[[0,1,2,3]],[[(0,0),(L/1.5,0),(L/1.5,1),(0,1)] if k==GLASS else [(0,0),(L,0),(L,h),(0,h)]],I[k],.5)
        if k==GLASS and not lite: c=(B[i]+T_[i])/2; a=np.arctan2(N[i,1],N[i,0]); box(g,(0,0,0),(.07,.07,T_[i,2]-B[i,2]),0,I['cleanwhite'],rnd=.5,T=T((*(c[:2]+N[i]*.05),c[2]),a))
    rim(g,R,lambda P:F_(P),.55,.34,'cleanwhite')
def glazing(g,lite):
    """glass in the openings of the walls, with posts"""
    for k,a,b,h in OPEN:
        r=foot_((HALL,MUSE,LAB)[k],.8,.4); L=LinearRing(r[:,:2]); u,v=sorted((L.project(Point(a)),L.project(Point(b)))); u-=.9; v+=.9; n=max(2,int((v-u)/1.5)); q=np.array([L.interpolate(t).coords[0] for t in np.linspace(u,v,n+1)]); z=r[cKDTree(r[:,:2]).query(q)[1],2]; t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[-t[:,1],t[:,0]]; q=q+N*.12
        for i in range(n): L_=np.linalg.norm(q[i+1]-q[i]); g.add(np.array([(*q[i],z[i]),(*q[i+1],z[i+1]),(*q[i+1],z[i+1]+h+.5),(*q[i],z[i]+h+.5)]),[[0,1,2,3]],[[(i,0),(i+1,0),(i+1,1),(i,1)]],I[GLASS],.5)
        if lite: continue
        for i in range(n+1): box(g,(0,0,0),(.08,.13,h+.3),0,I['postdark'],rnd=.5,T=T((*(q[i]-N[i]*.04),z[i]+h/2+.1),np.arctan2(t[i,1],t[i,0])))
def _shell(lite):
    S=H.Scene(); s=skin(S.g('skin'),lite); g=S.g('roof')
    for R in s['holes'][1:]: patch(g,R,up,'lawn',8. if lite else 4.5,.10); rim(g,R,up,.34,.16,'zincwhite')
    walkway(g,s,lite); glazing(S.g('g'),lite); return S
def skinhall(): return _shell(True),_shell(False),[pt('alu',-83.,20.,12.5,(-1.,0,0)),pt('ddpturf',20.,160.,17.3,(0,0,1.)),pt('ddpwalk',30.,23.,11.,(0,0,1.))]
MAKE=dict(skinhall=skinhall)
