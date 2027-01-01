import numpy as np, runpy, io, contextlib
from scipy.optimize import least_squares
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(__file__.replace('mt_tower','mt_cam'))
s=g['s']; p,a=s['p'],s['a']
def P2(c,P):
    X,Y,f,yaw,pit,rol=c; d=np.array(P,float)-[X,Y,1.6]; cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit); fw=np.array([sy*cp,cy*cp,sp]); r=np.array([cy,-sy,0]); u=np.cross(r,fw); r,u=r*np.cos(rol)+u*np.sin(rol),u*np.cos(rol)-r*np.sin(rol); w=d@fw; return 960+f*(d@r)/w,720-f*(d@u)/w
O=[((-(a+i*p),0,14.69),q) for i,q in enumerate([(625,218),(513,248),(402,274),(300,300),(205,326),(113,346)])]+[((-(a+i*p),0,13.17),q) for i,q in enumerate([(625,318),(510,348),(400,375)])]+[((-(a+1.5*p),0,z),q) for z,q in((11.52,(428,478)),(9.48,(425,622)),(8.03,(415,737)),(5.99,(400,890)))]
C=np.array([10,-10,1000,.1,.1,.1])
def r1(v): return np.ravel([np.subtract(P2(v*C,P),q) for P,q in O])
b=min((least_squares(r1,np.array([X,-14,1700,yaw,.25,0])/C) for X in(-2,4,10) for yaw in(-.8,-.5,-.2)),key=lambda r:r.cost); c=b.x*C; print('2016 camera',c.round(2),'err',np.abs(b.fun).mean().round(1),np.abs(b.fun).max().round(1))
# tower: centre (-k,k), radius r, bays at 0 and +-d, half width h, bead edges at +-e
def T(v,ang,z,R=0): k,r=v[0],v[1]+R; t=np.radians(-45+ang); return (-k+np.cos(t)*r,k+np.sin(t)*r,z)
obs2=[(-1,-1,918),(-1,1,1012),(0,-1,1118),(0,1,1200),(1,-1,1283),(1,1,1313)]; obs1=[(-1,-1,810),(-1,1,862),(0,-1,918),(0,1,965),(1,-1,1015),(1,1,1042)]
def r2(v):
    k,r,d,h,e=v; E=[P2(c,T(v,i*d+j*h,12.))[0]-x for i,j,x in obs2]+[g['proj'](s,T(v,i*d+j*h,12.))[0]-x for i,j,x in obs1]
    E+=[P2(c,T(v,-e,12.))[0]-900,P2(c,T(v,e,12.))[0]-1338,g['proj'](s,T(v,-e,12.))[0]-803,g['proj'](s,T(v,e,12.))[0]-1054]; return E
b=min((least_squares(r2,[k,r,40,10,60]) for k in(2,4,6) for r in(2.5,4,5)),key=lambda r:r.cost); v=b.x; print('tower k,r,bay,half,edge',v.round(2)); print(np.round(b.fun,0))
from itertools import product
def zz(ang,ys,xs=None):  # height at an angle from 2016 rows
    for n,y in ys.items():
        z=min(np.arange(3,24,.02),key=lambda z:abs(P2(c,T(v,ang,z))[1]-y)); print('  z',n,round(float(z),2))
zz(-v[2],dict(oval_top=42,oval_bot=132,win3_top=205,win3_bot=335,pan2_top=345,pan2_bot=432,win2_top=452,win2_bot=592,pan1_top=606,pan1_bot=700,win1_top=720,win1_bot=840)); 
def z1(ang,ys):
    for n,y in ys.items(): print('  1937',n,round(float(min(np.arange(-1,26,.02),key=lambda z:abs(g['proj'](s,T(v,ang,z))[1]-y))),2))
z1(-v[2],dict(oval_top=140,oval_bot=196,win3_top=240,win3_bot=322,win2_top=386,win2_bot=462,win1_top=528,win1_bot=592,parapet_top=600,parapet_bot=640,canopy=690,ground=862)); z1(0,dict(captop=45,cap_low=75,capbase=100))
for n,(x,z) in dict(end_round=(835,11),str_start=(700,12.9)).items():
    for y0 in(0,1.5): 
        X=min(np.arange(-12,2,.02),key=lambda q:abs(P2(c,(q,y0,z))[0]-x)); print(n,y0,round(float(X),2))
for x in(880,1062): print('postcard cap edges check',[round(float(R),2) for R in [min(np.arange(3,8,.02),key=lambda R:abs(max((g['proj'](s,(-v[0]+np.cos(t)*R,v[0]+np.sin(t)*R,18.5))[0] for t in np.linspace(0,6.28,90)))-1088))]])
R0=5.79; L=R0*np.pi/4
def G(u,y,z):
    if abs(u)<=L: t=-np.pi/4+u/R0; return (-R0+np.cos(t)*(R0-y),R0+np.sin(t)*(R0-y),z)
    return (-R0+u+L,y,z) if u<0 else (-y,R0+u-L,z)
def inv(px,y,z): return round(float(min(np.arange(-26,12,.01),key=lambda u:abs(P2(c,G(u,y,z))[0]-px))),2)
print('parapet',[inv(x,-.35,6.1) for x in(655,1500)],'flowers',[inv(x,-.35,5.7) for x in(690,773,853,1500)]); print('doors',[inv(x,0,2.) for x in(890,1030,1130,1240,1335,1390)],'niche',[inv(x,0,2.) for x in(685,755,1465,1510)],'posters',[inv(x,0,2.) for x in(0,220,230,460,515,630)])
rows=lambda u,y,d:{n:round(float(min(np.arange(-1,20,.02),key=lambda z:abs(P2(c,G(u,y,z))[1]-v))),2) for n,v in d.items()}
print('niche z',rows(-5.4,0,dict(top=1195,arch=1225,sill=1320,foot=1355)),'door z',rows(0,0,dict(top=1150)),'fascia',rows(-3.,-.5,dict(top=905,mid=945,bot=1005)),'canopy',rows(-3,-2.2,dict(edge=1040,low=1075)),'south canopy',rows(-14,-1.2,dict(top=1025,bot=1100)),'poster',rows(-8.5,0,dict(top=1145,bot=1440)))
print('letters',[inv(x,-.22,6.4) for x in(810,1070,1085,1455)])
