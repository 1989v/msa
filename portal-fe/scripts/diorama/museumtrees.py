"""Planting on the bank between the pond and the great wall of the National Museum of Korea, and the peak with its tower that shows through the opening of the wall.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres. The planting shares the origin of nationalmuseum.py; the peak stands on its own."""
import numpy as np, hanok as H
from shapely.geometry import LineString,Point,Polygon
from kit import *
from parts import I
from drive import fan,rod,branch
from steelmuseum import clump
from museumgrounds import MID,PROM,CURVE,RIGHT,TEABOX,IVY,IVYTOP,side
A_=lambda *v:np.array(v,float)
WALLFOOT=LineString([(-43.,-99.),(-41.6,-94.),*map(tuple,RIGHT),(67.8,-46.5)]); EDGE=LineString([tuple(p) for p in CURVE[:-2]])
WALK=LineString([(-37.8,-106.),(-34.6,-94.5),(-27.,-80.6),(-18.,-71.6),(-9.,-65.2),(2.,-60.9),(16.,-57.6),(32.,-57.),(51.,-57.9),(56.,-59.5)])
STEPS=Polygon([(54.,-58.),(69.,-58.),(69.,-51.),(54.,-51.)])
def pads(S,lite):
    """round cushions of needles, one metre in half width, set many times over"""
    R=np.random.default_rng(5)
    for j in range(1 if lite else 3):
        m=M()
        for _ in range(9 if lite else 36):
            b,s=R.uniform(0,6.283),np.sqrt(R.random()); d=R.uniform(-.45,1.); z=.40*(1-s*s)**.5*d; fan(m,(np.cos(b)*s*.92,np.sin(b)*s*.92,z),(np.cos(b)*s,np.sin(b)*s,.55 if d>0 else -.1),(.56 if lite else .282)*R.uniform(.8,1.2),R)
        S.lib[f'needlepad{j}']=('m',m)
def pine(lite,seed,h,start,wide,limbs,lean,flat=1.,size=1.):
    """a pine as its wood and the places of its cushions: the crown is fullest a third of the way up and closes to a blunt top"""
    R=np.random.default_rng(seed); m=M(); P_=[]; t=np.linspace(0,1,10); a0=R.uniform(0,6.28); P=np.c_[lean*(1.4*t-.5*t*t)+.014*h*np.sin(t*6+seed),.018*h*np.sin(t*4.4+seed*2),-.2+h*.95*t]; q=.0155*h*(1-.72*t); q[0]*=1.4
    if lite: [rod(m,a,b,k,'bogwood' if i<4 else 'flakebark',4) for i,(a,b,k) in enumerate(zip(P[:-1:2],P[1::2],q[::2]))]; rod(m,P[0],P[-1],q[4],'bogwood',4)
    else: branch(m,P[:6],q[:6],9,'bogwood',.12,seed); branch(m,P[5:],q[5:],7,'flakebark',.06,seed+1)
    for i in range(limbs):
        u=(i+.5)/limbs; k=start+(1-start)*u; p=A_(*[np.interp(k,t,P[:,j]) for j in range(3)]); a=a0+i*2.399+R.normal()*.3; l=wide*h*np.interp(u,[0,.18,.42,.78,1.],[.60,.96,1.,.62,.26])*R.uniform(.78,1.18); o=A_(np.cos(a),np.sin(a),0); n=A_(-o[1],o[0],0); rise=l*(-.02+.42*u)
        v=np.linspace(0,1,3 if lite else 4)[:,None]; B=p+o*l*v+A_(0,0,rise)*v-A_(0,0,l*.10)*np.sin(np.pi*v); w=np.linspace(.0052*h*(1.1-.6*u),.014,len(v))
        [rod(m,x,y,c,'flakebark',3) for x,y,c in zip(B[:-1],B[1:],w)] if lite else branch(m,B,w,4,'flakebark',0.,seed+i)
        for f,e,s in((1.,0.,1.),(.70,.34,.86),(.66,-.36,.86),(.36,.06,.74)):
            if f<.5 and l<1.5: continue
            r=(.48+.17*l)*s*size*R.uniform(.88,1.14); P_.append(T(p+o*l*f+n*l*e+A_(0,0,rise*f+R.uniform(.0,.26))) @ T((0,0,0),rz=R.uniform(0,6.28),s=(r,r,r*flat*R.uniform(.85,1.2))))
    for z,s in((.97,.62),(1.01,.46)): r=s*size*h**.3*.62; P_.append(T(P[-1]*A_(1,1,0)+A_(0,0,h*z),s=(r,r,r*1.1)))
    return m,P_
def crown(lite,seed,h,r,stems,n,foot=.30):
    """a broad-leaved tree or a bush of many stems as its wood and the places of its tufts of leaves"""
    R=np.random.default_rng(seed); m=M(); Q=[]; c=A_(0,0,h*(.5+foot/2)); H_=h*(1-foot)/2
    for i in range(n):
        d=R.normal(size=3); d/=np.linalg.norm(d); f=R.uniform(.55,.98); p=c+d*A_(r,r,H_)*f; Q.append(p)
    for i in range(stems):
        a=i*6.283/stems+R.normal()*.4; e=c+A_(np.cos(a)*r*.62,np.sin(a)*r*.62,H_*R.uniform(.1,.7)); b=A_(np.cos(a),np.sin(a),0)*(.05 if foot>.2 else .16); k=A_(*(b[:2]*1.2),h*foot*.9) if foot>.2 else b+A_(0,0,.1); w=.013*h
        if lite: rod(m,b*0-A_(0,0,.1),e,w*.8,'bark',3)
        else: branch(m,np.array([b-A_(0,0,.2),k,(k+e)/2+R.normal(size=3)*.1,e]),[w*1.3,w,w*.6,.012],5,'bark',0.,seed+i)
    return m,Q
def _along(line,start,stop,step,off,R,jit=.5):
    """places beside a line, off metres to its right, unevenly spaced"""
    s=start
    while s<stop:
        p,q=A_(*line.interpolate(s-.3).coords[0]),A_(*line.interpolate(s+.3).coords[0]); d=(q-p)/np.linalg.norm(q-p); yield (p+q)/2+A_(d[1],-d[0])*(off+R.uniform(-jit,jit)); s+=step*R.uniform(.72,1.3)
def _trees(lite):
    S=H.Scene(); pads(S,lite); R=np.random.default_rng(31); k_=1 if lite else 3; X=WALLFOOT.project(Point(10.5,-51.8)); E=WALLFOOT.project(Point(66.,-46.6)); W0=EDGE.project(Point(22.8,-60.7))
    for j in range(k_):
        for n,mix in(('bright',('boxsprig','sprig',.66)),('deep',('boxsprig','pinetuft',.86))): clump(S,f'{n}leaf{j}',15 if lite else 46,.27 if lite else .169,(.66,.66,.46),mix,R)
    wood={}
    def setpine(x,y,z,kind,seed,h,*a,**k):
        key=(kind,seed)
        if key not in wood: wood[key]=pine(lite,seed,h,*a,**k); S.lib[f'{kind}wood{seed}']=('m',wood[key][0])
        g=T((x,y,z),rz=R.uniform(0,6.28),s=(R.uniform(.92,1.08),)*3); S.put(f'{kind}wood{seed}',g); [S.put(f'needlepad{R.integers(k_)}',g@p) for p in wood[key][1]]
    def setcrown(x,y,z,kind,seed,h,r,stems,n,foot,leaf,s=1.):
        key=(kind,seed)
        if key not in wood: wood[key]=crown(lite,seed,h,r,stems,n,foot); S.lib[f'{kind}wood{seed}']=('m',wood[key][0])
        g=T((x,y,z),rz=R.uniform(0,6.28),s=(s*R.uniform(.9,1.1),)*3); S.put(f'{kind}wood{seed}',g); [S.put(f'{leaf if R.random()<.8 else ("deep" if leaf=="bright" else "bright")}leaf{R.integers(k_)}',g@T(p,rz=R.uniform(0,6.28),s=(R.uniform(.9,1.25),)*3)) for p in wood[key][1]]
    clear=lambda p,d=1.5:WALK.distance(Point(p))>d and not STEPS.contains(Point(p)); DONE=[]
    free=lambda p,d:all(np.hypot(*(p-q))>d for q in DONE)
    # two rows of tall pines, those at the back the taller
    for off,step,sizes in((1.9,5.0,(13.4,11.6,14.3,12.4)),(4.4,7.4,(10.2,12.,8.8))):
        for i,p in enumerate(_along(WALLFOOT,4.,X,step,off,R)):
            if clear(p,1.4) and free(p,2.0): h=sizes[i%len(sizes)]; DONE.append(p); setpine(*p,MID,'tallpine',int(h*10),h,(.40,.34,.44)[i%3],.19,21,(.5,.9,.3,1.2)[i%4],size=1.13)
    # spreading pines over the edge of the bank and in the beds by the walk
    for i,(x,y,z,h) in enumerate([(-30.6,-97.4,MID,4.6),(-24.6,-80.4,MID,4.2),(-9.4,-68.4,MID,4.8),(6.6,-61.4,MID,4.4),(13.6,-60.6,MID,5.4),(19.4,-54.6,MID,6.2),(24.4,-59.4,MID,4.8),(28.6,-54.8,MID,5.8),(44.6,-59.6,MID,4.2)]+[(x,y,PROM+.33,k*6.6) for x,y,k in((7.6,-68.8,.60),(13.4,-66.4,.5),(20.6,-67.6,.64),(31.2,-67.6,.60),(38.4,-66.4,.52),(44.6,-67.6,.62))]):
        h_=(4.4,5.6)[h>4.9]; DONE.append(A_(x,y)); setpine(x,y,z,'lowpine',int(h_*10)+i%2,h_,.34,.44,11,1.5,flat=.74,size=1.05)
    # round trees and bushes in front of the wall, closer together towards the east
    for i,p in enumerate(_along(WALLFOOT,X-2.,E,4.0,2.1,R)):
        if clear(p,1.2) and free(p,1.6): DONE.append(p); k=i%3; setcrown(*p,MID,'roundtree',k,(6.0,5.2,6.8)[k],(1.9,1.7,2.1)[k],5,30,.28,'bright' if i%4 else 'deep',(1.22,1.06,1.34,1.12)[i%4])
    for i,p in enumerate(_along(WALLFOOT,7.,X,6.2,3.1,R,.9)):
        if clear(p,1.3) and free(p,1.3): DONE.append(p); k=i%3; setcrown(*p,MID,'roundtree',k,(6.0,5.2,6.8)[k],(1.9,1.7,2.1)[k],5,30,.28,'deep',.9)
    for a,b,step,off,line,z in((3.,X,1.9,1.1,WALLFOOT,MID),(3.,X,2.3,3.4,WALLFOOT,MID),(X,E,2.5,4.2,WALLFOOT,MID),(6.,W0,4.6,-2.0,EDGE,MID),(W0,EDGE.length-3.,2.9,-1.7,EDGE,MID)):
        for i,p in enumerate(_along(line,a,b,step,off,R)):
            if clear(p,1.35) and free(p,1.15): DONE.append(p); k=i%3; setcrown(*p,z,'bankbush',k,(2.9,2.3,3.4)[k],(1.15,1.05,1.3)[k],5,13,.10,('bright','deep','bright','deep','deep')[i%5],R.uniform(.72,1.1))
    for x0,y0,x1,y1 in TEABOX:
        for _ in range(max(2,int(abs(x1-x0)/3.2))):
            p=A_(R.uniform(min(x0,x1)+.9,max(x0,x1)-.9),R.uniform(min(y0,y1)+.7,max(y0,y1)-.7))
            if free(p,1.1): DONE.append(p); k=int(R.integers(3)); setcrown(*p,PROM+.33,'bankbush',k,(2.9,2.3,3.4)[k],(1.15,1.05,1.3)[k],5,13,.10,'deep',R.uniform(.42,.62))
    # creeper over the whole face of the wall and a clipped hedge along its top
    P,top,st=np.array(IVY)[2:],np.array(IVYTOP)[2:],1.0 if lite else .56     # the body of the wall stands .55 in front of its line
    for p,q,a,b in zip(P[:-1],P[1:],top[:-1],top[1:]):
        W,L=side(p,q)
        for x in np.arange(.1,L,st):
            z1=a+(b-a)*x/L
            for z in np.r_[np.arange(z1+.05,MID-.2,-st)]: S.put(f'{"bright" if R.random()<.34 else "deep"}leaf{R.integers(k_)}',W@T((x+R.normal()*.14,-.66,z+R.normal()*.12),s=(.74*st/.56,.34,1.0*st/.56)))
            for y in(-.28,.2): S.put(f'{"bright" if R.random()<.4 else "deep"}leaf{R.integers(k_)}',W@T((x+R.normal()*.06,y,z1+.34+R.normal()*.03),s=(.9*st/.56,.72,.95)))
    return S
def trees(): return _trees(True),_trees(False),[]
# ---------------------------------------------------------------- the peak to the north
def _peak():
    """Namsan as it is seen from three kilometres off: tower, relay mast and the banded house below them. z=0 is the foot of the tower; its front looks south"""
    S=H.Scene(); g=S.g('b'); L=lambda P,mat,n=20:lathe(g,P,n,I[mat],smooth=False)
    L([(6.2,-16),(5.4,12),(4.9,50),(4.6,97)],'cleanwhite'); L([(4.6,95.5),(8.6,98.6),(11.9,101.)],'cleanwhite'); L([(12.2,101),(12.5,104.2)],'smokeglass'); L([(12.9,104.2),(12.9,105.4),(12.3,105.5)],'cleanwhite'); L([(12.3,105.4),(12.3,109.)],'smokeglass'); L([(12.8,109.),(12.8,110.4),(10.3,111.2)],'cleanwhite')
    L([(10.2,111),(10.3,114.6)],'smokeglass'); L([(10.8,114.6),(10.8,116),(10.2,116.1)],'cleanwhite'); L([(10.1,116),(10.1,120.)],'smokeglass'); L([(10.6,120),(10.6,121.4),(7.,123.),(6.8,126.4),(3.4,127.4),(3.2,131.)],'cleanwhite')
    for i,z in enumerate(np.linspace(131,236,12)[:-1]): q=np.interp(z,[131,190,191,236],[2.3,1.5,1.0,.5]); L([(q,z),(q*.96,z+9.55)],'postred' if i%2==0 else 'cleanwhite',6)
    x,y=-70.1,-9.5     # the older mast, painted red and white
    for i,z in enumerate(np.linspace(14,112,10)[:-1]): q=np.interp(z,[14,40,112],[3.4,1.7,.5]); q2=np.interp(z+10.9,[14,40,112],[3.4,1.7,.5]); lathe(g,[(q,z),(q2,z+10.9)],4,I['cleanwhite' if i%2==0 else 'postred'],c=(x,y,0),smooth=False)
    box(g,(x-1,y-16,9),(24,12,16),0,I['terracotta'],rnd=.5); box(g,(20,-62,-2),(56,18,24),0,I['cleanwhite'],rnd=.5); [box(g,(20,-62,z),(56.6,18.6,2.5),0,I['smokeglass'],rnd=.5) for z in(-7,-2,3,8)]; box(g,(-16,-52,4),(18,14,14),0,I['cleanwhite'],rnd=.5)
    return S
def peak(): return _peak(),None,[]
MAKE=dict(museumtrees=trees,farpeak=peak)
