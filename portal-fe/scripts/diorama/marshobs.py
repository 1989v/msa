"""The observatory of the Suncheon bay wetland as seen from its lawn: a round glass tower held by louvred belts, the silver dome on a pale drum that breaks through the upper belt, the dark metal box beside it, the slanting glass roof at its foot and the white frames of the exhibition hall.
The outline of the hall comes from the map; heights, belts, dome, stairs and frames are read from one photograph taken on the lawn to the west.
x east, y north, z up, metres; the tower stands on the origin. Angles in degrees, 0 = east, 90 = north, 180 = towards the lawn. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from cheongnam import rod
UP=np.array([0,0,1.]); cs=lambda a:np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
GLASS,BELT=10.75,11.35                                    # radii of the glass and of the louvres
Z0,Z1,Z2,Z3,Z4=.30,9.9,12.0,14.5,17.7                     # floor, lower belt, upper glass, upper belt, top of the louvres
DRUM=(-5.1,4.2); DRUMR,DOMER=4.9,4.28; DRUMTOP,CUT=20.6,16.0; NOTCH=(131,153)
LOWPOSTS,INPOSTS=(213.5,254.),(35,80,125,170,305,350)
def ring(g,prof,mat,a0=0,a1=360,n=72,c=(0,0),rnd=.5,inside=False):
    """surface of revolution, smooth around and crisp along the profile. prof: [radius, height] upwards for a wall seen from outside"""
    k=max(2,int(round(n*abs(a1-a0)/360))); a=np.radians(np.linspace(a0,a1,k+1)); d=np.c_[np.cos(a),np.sin(a)]
    for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]): grid(g,np.stack([np.c_[c[0]+d[:,0]*r,c[1]+d[:,1]*r,np.full(k+1,z)] for r,z in((r0,z0),(r1,z1))]),I[mat],rnd=rnd,flip=not inside)
def quad(g,P,mat,rnd=.5,uv=None,both=False):
    P=np.asarray(P,float); u=P[1]-P[0]; L=np.linalg.norm(u); u=u/L; n=np.cross(u,P[-1]-P[0]); v=np.cross(n,u); v/=np.linalg.norm(v)+1e-9; w=[(float((p-P[0])@u),float((p-P[0])@v)) for p in P] if uv is None else uv; i=list(range(len(P))); g.add(P,[i,i[::-1]] if both else [i],[w,w[::-1]] if both else [w],I[mat],rnd)
def slab(g,Q,z0,z1,mat,top=None,rnd=.5):
    """upright walls over a plan with a flat top"""
    Q=np.asarray(Q,float); Q=Q if area(Q)>0 else Q[::-1]; [quad(g,[(*p,z0),(*q,z0),(*q,z1),(*p,z1)],mat,rnd) for p,q in zip(Q,np.roll(Q,-1,0))]
    if top: t_,v=tri(Q); g.add(np.c_[v,np.full(len(v),z1)],[[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t_],[v[f].tolist() for f in t_],I[top],rnd)
class Face:
    """a stretch of wall: s along it, z up, o out of it. The outside lies to the right when one walks from a to b"""
    def __init__(s,g,a,b): s.g=g; s.a=np.asarray(a,float); d=np.asarray(b,float)-s.a; s.L=float(np.linalg.norm(d)); s.d=d/s.L; s.n=np.array([s.d[1],-s.d[0]]); s.rz=np.arctan2(s.d[1],s.d[0])
    def at(s,t,o=0.): return s.a+s.d*t+s.n*o
    def box(s,t0,t1,z0,z1,o0,o1,mat,rnd=.5): box(s.g,(0,0,0),(t1-t0,o1-o0,z1-z0),0,I[mat],rnd,T=T((*s.at((t0+t1)/2,(o0+o1)/2),(z0+z1)/2),rz=s.rz))
    def sheet(s,t0,t1,z0,z1,o,mat,rnd=.5): quad(s.g,[(*s.at(t0,o),z0),(*s.at(t1,o),z0),(*s.at(t1,o),z1),(*s.at(t0,o),z1)],mat,rnd,uv=[(t0,z0),(t1,z0),(t1,z1),(t0,z1)])
def louvres(g,z0,z1,fine,a0=0,a1=360,notch=None,pitch=.236):
    """belt of horizontal boards before a dark hollow, with an upright behind the joints of the boards"""
    span=lambda z:[(a0,a1)] if not(notch and z>CUT-.1) else [(a0+NOTCH[1],a0+360+NOTCH[0])]; n=84 if fine else 48
    for lo,hi in([(z0,min(z1,CUT)),(CUT,z1)] if notch else [(z0,z1)]): [ring(g,[(BELT-.27,lo),(BELT-.27,hi)],'umber',b0,b1,n,rnd=.2) for b0,b1 in span((lo+hi)/2)]
    k=int(round((z1-z0)/pitch)); h=(z1-z0)/k
    for i in range(k):
        z=z0+i*h; q=.35+.3*((i*7)%5)/4
        for b0,b1 in span(z):
            ring(g,[(BELT-.27,z+.01),(BELT,z+.02),(BELT,z+h*.62),(BELT-.27,z+h*.70)] if fine else [(BELT-.05,z+.02),(BELT,z+h*.62)],('faience','boomyellow','faience')[i*5%3],b0,b1,n,rnd=q)
            if fine and b1-b0<359: [quad(g,[(*(cs(b)*(BELT-.27)),z),(*(cs(b)*BELT),z),(*(cs(b)*BELT),z+h*.62),(*(cs(b)*(BELT-.27)),z+h*.62)],'umber',both=True) for b in(b0,b1)]
    if fine:
        for a in np.arange(a0+3.5,a1,7.06):
            hi=CUT if notch and NOTCH[0]<a%360<NOTCH[1] else z1; box(g,(0,0,0),(.05,.05,hi-z0),0,I['umber'],.3,T=T((*(cs(a)*(BELT-.015)),(z0+hi)/2),rz=np.radians(a)))
def curtain(g,z0,z1,rails,fine,step=7.5,a0=0,a1=360,bars='tawnymetal',w=.075):
    ring(g,[(GLASS,z0),(GLASS,z1)],'clearpane',a0,a1,72 if fine else 48)
    for i,a in enumerate(np.arange(a0,a1-.01,step)):
        if fine or i%2==0: box(g,(0,0,0),(.13,w,z1-z0),0,I[bars],.5,T=T((*(cs(a)*GLASS),(z0+z1)/2),rz=np.radians(a)))
    for z in rails: ring(g,[(GLASS-.05,z-.035),(GLASS+.065,z-.035),(GLASS+.065,z+.035),(GLASS-.05,z+.035)] if fine else [(GLASS+.05,z-.03),(GLASS+.05,z+.03)],bars,a0,a1,72 if fine else 48)
def stair(g,fine):
    """the white stairs that climb along the inside of the glass"""
    legs=[(266,226,Z0,3.0),(226,216,3.0,3.0),(216,112,3.0,8.2),(112,70,8.2,Z2)]
    for a0,a1,z0,z1 in legs:
        n=max(2,int(abs(a1-a0)/(2.6 if fine else 8))); a=np.linspace(a0,a1,n+1); z=np.linspace(z0,z1,n+1); E=lambda r,dz:np.array([[*(cs(b)*r),h+dz] for b,h in zip(a,z)])
        for r,o in((9.0,False),(7.5,True)): grid(g,np.stack([E(r,-.42),E(r,.10)]),I['cleanwhite'],rnd=.8,flip=o); grid(g,np.stack([E(r,-.42),E(r,.10)]),I['cleanwhite'],rnd=.8,flip=not o)
        grid(g,np.stack([E(7.5,-.42),E(9.0,-.42)]),I['cleanwhite'],rnd=.5); grid(g,np.stack([E(7.5,-.42),E(9.0,-.42)]),I['cleanwhite'],rnd=.5,flip=True); grid(g,np.stack([E(7.5,.02),E(9.0,.02)]),I['precast'],rnd=.5,flip=True)
        if fine:
            for dz in(.45,.75,1.05): P=E(8.95,dz); [rod(g,p,q,.022,'cleanwhite',4) for p,q in zip(P[:-1],P[1:])]
            for b,h in zip(a[::2],z[::2]): rod(g,(*(cs(b)*8.95),h),(*(cs(b)*8.95),h+1.05),.022,'cleanwhite',4)
def inside(g,fine):
    """what shows through the glass: floors, a pale core, columns, the stairs, the blue of the exhibits and the desks of the upper floor"""
    n=48 if fine else 24; ring(g,[(GLASS-.1,Z0),(0.01,Z0)],'precast',n=n); ring(g,[(2.3,Z0),(2.3,Z3)],'panelwhite',n=24); ring(g,[(10.5,Z0),(10.5,Z1)],'panelwhite',-88,66,n,inside=True); ring(g,[(.01,Z1-.05),(GLASS-.1,Z1-.05)],'cleanwhite',n=n); ring(g,[(GLASS-.1,Z2),(.01,Z2)],'precast',n=n); ring(g,[(.01,Z3-.02),(GLASS+.55,Z3-.02)],'cleanwhite',n=n); ring(g,[(GLASS,Z1),(BELT-.02,Z1)],'umber',n=n)
    ring(g,[(2.3,4.0),(9.9,4.0),(9.9,4.35),(2.3,4.35)],'cleanwhite',62,172,n)
    for a in INPOSTS: ring(g,[(.28,Z0),(.28,Z1)],'cleanwhite',c=cs(a)*9.55,n=12)
    for k in range(8): ring(g,[(.31,Z2),(.31,Z3)],'cleanwhite',c=cs(170+45*k)*9.5,n=12)
    stair(g,fine)
    ring(g,[(6.3,Z0),(6.3,3.1)],'tubeblue',186,236,n,rnd=.8); ring(g,[(6.5,Z0),(6.5,1.5)],'tubeblue',170,250,n,rnd=.4)
    r=np.random.default_rng(7)
    for a in range(20,380,24): t=a+r.uniform(-5,5); box(g,(0,0,0),(.7,r.uniform(.9,1.7),.95),0,I['drumgrey'],float(r.random()),T=T((*(cs(t)*8.6),Z2+.48),rz=np.radians(t)))
    if fine:
        for z in(Z2+.42,Z2+.74,Z2+1.05): ring(g,[(10.15,z-.02),(10.19,z),(10.15,z+.02)],'satinsteel')
        for a in np.arange(0,360,9.): rod(g,(*(cs(a)*10.15),Z2),(*(cs(a)*10.15),Z2+1.05),.024,'satinsteel',4)
def dome(g,fine):
    """drum clad in pale upright boards, the silver half-sphere in gores, and the shutter that runs over its crown from the south-west"""
    c=np.array(DRUM); r=np.random.default_rng(3); n=60 if fine else 24
    for i in range(n): a=360/n*i; ring(g,[(DRUMR,CUT-.02),(DRUMR,DRUMTOP)],('honeyroof','precast')[i%2],a,a+360/n,n,c,rnd=float(r.uniform(.3,.75)))
    ring(g,[(DRUMR-1.6,CUT-.02),(DRUMR,CUT-.02)],'umber',n=n,c=c); ring(g,[(DRUMR,DRUMTOP),(DRUMR+.13,DRUMTOP+.02),(DRUMR+.13,DRUMTOP+.17),(DOMER-.1,DRUMTOP+.20)],'duskpaint',n=n,c=c)
    z0=DRUMTOP+.20; ring(g,[(DOMER+.05,z0),(DOMER+.05,z0+.28),(DOMER,z0+.30)],'satinsteel',n=n,c=c); z0+=.30; e=np.radians(np.linspace(0,90,13 if fine else 7)); m=30 if fine else 20
    for i in range(m): a=np.radians(np.linspace(360/m*i,360/m*(i+1),3)); P=np.array([[[c[0]+DOMER*np.cos(v)*np.cos(b),c[1]+DOMER*np.cos(v)*np.sin(b),z0+DOMER*np.sin(v)] for b in a] for v in e]); grid(g,P,I['metal'],rnd=float(r.uniform(.35,.65)),flip=True)
    if fine:
        for i in range(m): P=[np.array([*(c+cs(360/m*i)*(DOMER+.006)*np.cos(v)),z0+(DOMER+.006)*np.sin(v)]) for v in e[:-1]]; [rod(g,p,q,.018,'concrete',4) for p,q in zip(P[:-1],P[1:])]
    d,w=cs(222),1.62; s=np.array([-d[1],d[0]]); V=np.radians(np.linspace(-2,113,19 if fine else 10)); X=np.linspace(-w,w,7 if fine else 5)
    at=lambda R,v,x:np.array([*(c+(d*np.cos(v))*np.sqrt(R*R-x*x)+s*x),z0+np.sin(v)*np.sqrt(R*R-x*x)]); O=np.array([[at(DOMER+.30,v,x) for x in X] for v in V]); grid(g,O,I['postgrey'],rnd=.6,flip=True)
    for x,f in((-w,False),(w,True)): P=np.array([[at(DOMER+.38,v,x) for v in V],[at(DOMER-.05,v,x) for v in V]]); grid(g,P,I['drumgrey'],rnd=.2,flip=f,smooth=False); grid(g,P,I['drumgrey'],rnd=.2,flip=not f,smooth=False)
    for x in(-w,w): [rod(g,at(DOMER+.34,p,x),at(DOMER+.34,q,x),.085,'drumgrey',4) for p,q in zip(V[:-1],V[1:])]
    if fine:
        for v in V[2:-1:3]: [rod(g,at(DOMER+.31,v,p),at(DOMER+.31,v,q),.022,'drumgrey',4) for p,q in zip(X[:-1],X[1:])]
        [rod(g,at(DOMER+.31,p,0.),at(DOMER+.31,q,0.),.018,'drumgrey',4) for p,q in zip(V[:-1],V[1:])]
    box(g,(0,0,0),(.22,6.2,.20),0,I['drumgrey'],.4,T=T((*(c+d*(DOMER+.22)),z0+.02),rz=np.radians(222)))
    for x in(-w,w): p=at(DOMER+.34,V[-1],x); rod(g,p,p+np.array([*(-d*1.7),.10]),.10,'drumgrey',4)
def box_(g,fine):
    """the dark metal box: its back follows the round of the tower, its straight side opens towards the dome"""
    R,zb,zt=11.05,Z4-.3,21.95; ring(g,[(R,zb),(R,zt)],'postgrey',219,304,n=72,rnd=.45)
    if fine: [box(g,(0,0,0),(.05,.03,zt-zb),0,I['postgrey'],.2,T=T((*(cs(a)*(R+.015)),(zb+zt)/2),rz=np.radians(a))) for a in np.arange(222,304,3.1)]
    A,B,C=cs(219)*R,np.array([-3.0,-2.9]),cs(304)*R; top=[A,*[cs(a)*R for a in np.linspace(225,298,10)],C,(2.,-3.2),B]; t_,v=tri(np.array(top)); g.add(np.c_[v,np.full(len(v),zt)],[[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t_],[v[f].tolist() for f in t_],I['concrete'],.4)
    F=Face(g,B,A); L=F.L; F.box(L-.55,L,zb,zt,-.5,.02,'drumgrey',.3); F.box(0,L-.55,zt-.85,zt,-.5,.02,'drumgrey',.3); F.sheet(0,L-.55,zb,zt-.85,-.5,'stucco'); F.box(0,L,zt,zt+.07,-.3,.07,'postgrey')
    q=Face(g,(2.,-3.2),B); q.sheet(0,q.L,zb,zt,0,'drumgrey'); q=Face(g,C,(2.,-3.2)); q.sheet(0,q.L,zb,zt,0,'drumgrey')
    w=Face(g,(-1.6,.6),(-3.4,-3.3)); w.sheet(0,w.L,Z4-.2,DRUMTOP-.1,0,'stucco'); w.box(0,w.L,DRUMTOP-.1,DRUMTOP+.08,-3.,.12,'concrete'); w.box(.6,w.L-.2,Z4-.05,Z4+.85,-.02,.03,'smokeglass')
    if fine: [w.box(t,t+.06,Z4-.05,Z4+.85,0,.06,'cleanwhite') for t in np.arange(.6,w.L-.2,.9)]
def leanto(g,fine):
    """the slanting roof of green glass over the rooms below the lawn, in front of it a timber rail"""
    P3,P4,P1,P2=[np.array(p,float) for p in((-14.5,.3,.42),(-18.4,6.9,.42),(-11.6,14.2,3.85),(-7.5,9.6,3.85))]; lerp=lambda a,b,t:a+(b-a)*t; n=8; nr=np.cross(P4-P3,P2-P3); nr=nr/np.linalg.norm(nr); nr=nr if nr[2]>0 else -nr
    r=np.random.default_rng(5)
    for i in range(n): a,b,c,d=lerp(P3,P4,i/n),lerp(P3,P4,(i+1)/n),lerp(P2,P1,(i+1)/n),lerp(P2,P1,i/n); quad(g,[b,a,d,c] if np.cross(a-b,d-a)[2]>0 else [a,b,c,d],'tileaqua',float(r.uniform(.3,.7)))
    for i in range(n+1): a,b=lerp(P3,P4,i/n),lerp(P2,P1,i/n); rod(g,a+nr*.03,b+nr*.03,.035 if 0<i<n else .10,'drumgrey' if 0<i<n else 'duskpaint',4)
    for (i0,i1,t0,t1) in((3.1,5.2,.70,.80),(4.7,6.8,.86,.95)): q=[lerp(lerp(P3,P4,i/n),lerp(P2,P1,i/n),t)+nr*.05 for i,t in((i1,t0),(i0,t0),(i0,t1),(i1,t1))]; quad(g,q,'drumgrey',.5,both=True)
    for a,b in((P3,P2),(P1,P4),(P2,P1),(P4,P3)):
        q=[(*a[:2],-.4),(*b[:2],-.4),b-UP*.06,a-UP*.06]; quad(g,q,'duskpaint',.4,both=True)
    F=Face(g,(-19.7,7.5),(-15.9,-1.7)); k=6
    for i in range(k+1): t=F.L*i/k; F.box(t-.13,t+.13,-.4,1.28,-.13,.13,'duskpaint',.3+.08*(i%4))
    for z,h in((.28,.12),(.62,.09),(1.02,.14)): F.box(0,F.L,z-h/2,z+h/2,-.05,.05,'duskpaint',.5)
    if fine:
        for i in range(k): [F.box(t-.05,t+.05,.34,1.0,-.03,.03,'duskpaint',.6) for t in F.L*(i+np.array([.3,.5,.7]))/k]
def letters(F,text,t,z,e,o,mat='umber',lean=.055):
    """raised letters of a sign, e high, along a wall from t on"""
    from prison import syllable,JAMO
    for i,c in enumerate(text):
        if c==' ': continue
        P=[(x0+(x1-x0)*p,z0+(z1-z0)*q,x0+(x1-x0)*r,z0+(z1-z0)*u) for k,(x0,z0,x1,z1) in(('ㄱ',(.02,.44,.50,.96)),('ㅐ',(.56,.38,1,1)),('ㅅ',(.18,0,.86,.32))) for p,q,r,u in JAMO[k]] if c=='갯' else syllable(c)
        for s in P: p,q=(np.array(s).reshape(2,2)*[.86,1.]-[.43,.5])*e+[t+i*e*1.02,z]; d=q-p; L=np.linalg.norm(d); d/=L; X=np.array([*(F.d*d[0]),d[1]]); N=np.array([*F.n,0.]); box(F.g,(0,0,0),(L+e*.13,.07,e*.15),0,I[mat],.3,T=frame((*F.at((p+q)[0]/2,o),(p+q)[1]/2),X,N,np.cross(X,N)))
def bay(F,t0,t1,text,fine,top=13.2,foot=.3,low=4.2):
    """white frame with an open strip under its beam, a name board and a field of dark timber"""
    W='cleanwhite'; F.box(t0,t0+.7,0,top,-.5,.75,W,.8); F.box(t1-.7,t1,0,top,-.5,.75,W,.8); F.box(t0+.7,t1-.7,top-.75,top,-.5,.75,W,.8); F.sheet(t0+.7,t1-.7,top-2.0,top-.75,-.45,'umber')
    F.box(t0+.7,t1-.7,top-3.9,top-2.0,-.3,.42,'panelwhite',.6); F.box(t0+.7,t1-.7,low,top-3.9,-.3,.36,'hanokwood',.75); F.sheet(t0+.7,t1-.7,foot,low,.08,'stucco')
    if fine:
        for t in np.arange(t0+1.2,t1-.9,.62): F.box(t-.05,t+.05,top-2.0,top-.75,-.3,-.05,'stucco' if int(t*3)%3 else W,.6)
        for z in np.arange(low+.25,top-3.95,.25): F.box(t0+.72,t1-.72,z-.012,z+.012,.35,.375,'umber',.3)
        e=min(.92,(t1-t0-2.4)/(len(text)*1.02)); letters(F,text,(t0+t1)/2-(len(text)-1)*e*.51,top-2.9,e,.46)
def hall(g,body,fine):
    """exhibition hall: a wall of pale grey sheet that bends away from the tower, white frames with name boards, timber fields and cream walls between, and the open frames and the long room on its roof"""
    top=13.2; q=np.asarray(body,float); q=q if area(q)>0 else q[::-1]; near=lambda p:int(np.argmin(np.linalg.norm(q-np.array(p),axis=1))); n=len(q); t_,v=tri(q); g.add(np.c_[v,np.full(len(v),top-.6)],[[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t_],[v[f].tolist() for f in t_],I['concrete'],.5)
    c,e,h1,h2,h3,s0,s1,s2=[near(p) for p in((10.8,-20.6),(26.2,-33.3),(30.4,-40.4),(34.2,-40.6),(48.6,-52.8),(13.1,-18.4),(10.3,-14.7),(11.6,-10.3))]; done=set()
    def face(i,j):   # the outline runs so that the outside lies to the right
        for a,b in((i,j),(j,i)):
            if (a+1)%n==b: done.add(a); return Face(g,q[a],q[b]),a!=i
        raise ValueError((i,j))
    F,far=face(c,e); back=far; u=lambda t0,t1:(F.L-t1,F.L-t0) if back else (t0,t1)
    bay(F,*u(0,11.6),'갯벌 갈대 철새의 낙원',fine); F.sheet(0,F.L,0,top-.6,0,'stucco')
    F.box(*u(11.6,14.6),5.5,top-1.2,-.1,.12,'hallpanel'); F.box(*u(14.6,15.3),0,17.6,-.5,.75,'cleanwhite',.8); F.box(*u(15.3,F.L),top-1.0,top-.3,-.3,.55,'cleanwhite',.8); F.box(*u(15.3,17.0),3.4,top-1.0,-.1,.16,'hallpanel'); F.box(*u(16.2,19.0),6.6,top-.2,.1,1.5,'hanokwood',.8); F.box(*u(19.2,F.L),3.4,top-1.0,-.1,.16,'hallpanel'); F.box(*u(17.2,17.6),3.6,6.2,-.05,.06,'smokeglass')
    G,_=face(e,h1); G.sheet(0,G.L,0,top-.6,0,'stucco'); G.box(0,G.L,top-1.0,top-.3,-.3,.4,'cleanwhite',.8); [G.box(G.L*t-.3,G.L*t+.3,3.4,8.6,-.05,.06,'smokeglass') for t in(.3,.7)]
    G,_=face(h1,h2); G.sheet(0,G.L,0,top-.6,0,'hallpanel'); G.box(0,G.L,top-1.0,top-.3,-.3,.4,'cleanwhite',.8)
    K,back=face(h2,h3); u=lambda t0,t1:(K.L-t1,K.L-t0) if back else (t0,t1); K.sheet(0,K.L,0,top-.6,0,'stucco'); bay(K,*u(6.2,K.L),'순천만 자연생태관',fine); K.box(*u(0,6.2),top-1.0,top-.3,-.3,.4,'cleanwhite',.8); K.box(*u(.6,2.6),3.4,top-1.0,-.1,.14,'hallpanel')
    G,_=face(c,s0); G.sheet(0,G.L,0,top,0,'cleanwhite',.8)
    for a,b in((s0,s1),(s1,s2)):
        G,_=face(a,b); G.sheet(0,G.L,1.9,top,0,'hallpanel'); G.box(0,G.L,0,1.9,-.1,.05,'precast'); G.box(0,G.L,top,top+.12,-.2,.08,'postgrey')
        if fine: [G.box(t-.02,t+.02,1.9,top,0,.035,'hallpanel',.2) for t in np.arange(.45,G.L,.45)]
    for i in range(n):
        if i in done: continue
        G=Face(g,q[i],q[(i+1)%n]); G.sheet(0,G.L,0,top-.2,0,'cleanwhite' if i%2 else 'stucco',.6); G.box(0,G.L,top-.5,top,-.25,.25,'cleanwhite',.8)
        for t in np.arange(2.4,G.L-1.6,4.6): G.box(t-1.1,t+1.1,2.6,5.6,-.05,.05,'smokeglass'); G.box(t-1.1,t+1.1,7.6,9.8,-.05,.05,'smokeglass')
    # on the roof
    long=[(14.6,-11.),(23.6,-9.6),(33.,-18.),(39.,-24.),(31.,-31.),(25.,-29.5),(15.2,-20.6)]; slab(g,long,top-.6,16.9,'stucco'); over=np.mean(long,0)+(np.array(long)-np.mean(long,0))*1.10; slab(g,over,16.9,17.45,'concrete','concrete'); m=Face(g,long[-1],long[0]) if area(long)>0 else Face(g,long[0],long[-1])
    for t in np.arange(1.2,m.L-.8,2.3): m.box(t-.7,t+.7,top+.2,15.6,-.03,.04,'smokeglass')
    a=[np.array(p) for p in((10.9,-10.6),(11.,-14.5),(13.2,-18.2),(16.5,-20.8))]; b=[p+np.array(d)*2.6 for p,d in zip(a,((1,.1),(1,.1),(.8,.5),(.5,.85)))]   # curved canopy on thin posts
    for z,f_ in((15.35,True),(15.0,False)): grid(g,np.array([[(*p,z),(*q_,z)] for p,q_ in zip(a,b)]),I['cleanwhite'],rnd=.6,smooth=False,flip=f_)
    for f_ in(False,True): grid(g,np.array([[(*p,15.0) for p in a],[(*p,15.35) for p in a]]),I['bowlconcrete'],rnd=.5,flip=f_)
    for p,q_ in zip(a,b): ring(g,[(.18,top-.6),(.18,15.)],'cleanwhite',c=p+(q_-p)*.27,n=10)
    f=lambda t,o:F.at(F.L-t if far else t,o)
    for t,o in((.35,-.3),(.35,-6.2),(9.2,-6.2),(14.95,-6.2)): box(g,(0,0,0),(.75,.75,5.2),0,I['cleanwhite'],.8,T=T((*f(t,o),top+2.2),rz=F.rz))
    for (t0,o0),(t1,o1),z in(((.35,-.3),(.35,-6.2),17.35),((.35,-.3),(14.95,-.3),16.2),((.35,-6.2),(14.95,-6.2),17.35),((14.95,-.3),(14.95,-6.2),17.2),((9.2,-.3),(9.2,-6.2),16.2)):
        p,q_=f(t0,o0),f(t1,o1); d=q_-p; box(g,(0,0,0),(np.linalg.norm(d)+.7,.55,.75),0,I['cleanwhite'],.8,T=T((*((p+q_)/2),z),rz=np.arctan2(d[1],d[0])))
def observatory(body):
    """body: outline of the exhibition hall, the tower on the origin"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); inside(g,fine); curtain(g,Z0,Z1,(Z0+.05,.95,1.66,4.35,6.2,8.1,Z1-.05),fine); curtain(g,Z2,Z3,(Z2+.04,Z3-.04),fine,step=11.25,bars='cleanwhite',w=.045)
        ring(g,[(GLASS+.05,-.6),(GLASS+.05,Z0),(GLASS-.1,Z0)],'precast'); louvres(g,Z1,Z2,fine); louvres(g,Z3,Z4,fine,notch=True); louvres(g,2.7,4.2,fine,86,172.5); ring(g,[(BELT-.3,Z2),(GLASS-.1,Z2+.02)],'concrete'); ring(g,[(GLASS,Z3),(BELT-.02,Z3)],'umber',n=48)
        ring(g,[(BELT,Z4),(BELT-.3,Z4+.02),(BELT-.3,Z4-.5),(.01,Z4-.5)],'concrete',n=48)
        for a in LOWPOSTS: ring(g,[(.33,-.3),(.33,Z1)],'cleanwhite',c=cs(a)*(GLASS+.12),n=16,rnd=.8)
        ring(g,[(12.9,-.6),(12.9,.72),(12.6,.72),(12.6,-.6)],'precast',176,232); [ring(g,[(12.5,-.6),(12.5,.30-.15*i),(11.6,.30-.15*i)],'panelwhite',233+i*5,238+i*5) for i in range(4)]
        dome(g,fine); box_(g,fine); leanto(g,fine); hall(g,body,fine); out.append(S)
    return out[0],out[1],[pt('marshobservatory',DRUM[0]-2.,DRUM[1]+.5,23.6)]
MAKE=dict(wetlandtower=observatory)
