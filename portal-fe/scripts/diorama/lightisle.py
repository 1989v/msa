"""A wooded island with a lighthouse on top, joined to the harbour by a breakwater (Odongdo, Yeosu): the lighthouse and its yard, the warships on the square, the long hall by the quay, the causeway and the footbridge beside it.
Same axes as works.py: front = -Y, x right, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from works import pt
from sights import rod
from steam import tube
def both(f):
    """the model seen from afar and the one seen close by"""
    out=[]
    for fine in(False,True): S=H.Scene(); f(S,S.g('b'),fine); out.append(S)
    return out
def ringwall(g,prof,mat,n=8,ph=0.,rnd=.5,c=(0,0),uv=1.):
    """walls of an n-sided tower. prof: radius of the corners and height, going up"""
    a=ph+np.arange(n)*2*np.pi/n; R=[np.c_[c[0]+r*np.sin(a),c[1]-r*np.cos(a),np.full(n,z)] for r,z in prof]
    for (r0,z0),(r1,z1),A,B in zip(prof,prof[1:],R,R[1:]):
        w=2*max(r0,r1)*np.sin(np.pi/n); d=np.hypot(z1-z0,r1-r0); g.add(np.r_[A,B],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],[[(i*w*uv,z0*uv),((i+1)*w*uv,z0*uv),((i+1)*w*uv,(z0+d)*uv),(i*w*uv,(z0+d)*uv)] for i in range(n)],I[mat],rnd)
def side(ph,k,r0,z0,r1,z1,n=8):
    """frame of a leaning side of the tower: x along it, y into it, z up it, origin at the middle of its foot"""
    a=ph+(k+.5)*2*np.pi/n; c=np.cos(np.pi/n); tilt=np.arctan2((r0-r1)*c,z1-z0); return T((r0*c*np.sin(a),-r0*c*np.cos(a),z0),rz=a)@T(rx=-tilt)
PH=np.radians(-7.5)
def octolight():
    """white eight-sided lighthouse, 27 m: a skirted foot, a tapering shaft with blue window frames, an eight-sided lookout on ribs, and a round drum with the lantern under a dome. The lift stands behind it, tied to the shaft by landings"""
    def make(S,g,fine):
        n=8; L='wallwhite'; lit='cleanwhite'
        ringwall(g,[(4.05,-.6),(4.05,.10)],'edgewhite',ph=PH); ringwall(g,[(4.05,.10),(3.55,.101)],'edgewhite',ph=PH); ringwall(g,[(3.92,.10),(3.92,.42),(3.5,.421)],'postdark',ph=PH)   # the dark bench round the foot
        ringwall(g,[(3.57,.35),(2.80,3.50),(2.70,3.62),(2.70,3.68)],L,ph=PH); ringwall(g,[(2.70,3.66),(2.39,9.9),(2.06,14.9)],L,ph=PH)
        ringwall(g,[(2.06,14.75),(4.42,15.24)],'soffitpat' if False else 'wallpale',ph=PH,rnd=.35); ringwall(g,[(4.42,15.24),(4.50,15.24),(4.50,15.38),(4.68,15.42),(4.78,15.62),(4.78,16.02),(4.40,16.16),(4.31,16.26)],'wallpale',ph=PH,rnd=.45)
        for k in range(n):   # ribs that carry the lookout
            a=PH+k*np.pi/4; d=np.array([np.sin(a),-np.cos(a)]); W=T((0,0,0),rz=a); p=[(1.9,14.0),(4.3,15.02),(4.3,15.26),(1.9,14.95)]; u=.13
            V=[(x*u,-r,z) for x in(-1,1) for r,z in p]; V=np.c_[np.array(V),np.ones(8)]@W.T; g.add(V[:,:3],[[0,1,2,3],[7,6,5,4],[0,4,5,1],[3,2,6,7]],None,I['wallpale'],.4)
        ringwall(g,[(4.20,16.1),(4.30,17.72)],'aquaglass',ph=PH,rnd=.42)
        for k in range(n):
            W=side(PH,k,4.31,16.26,4.42,17.72); w=2*4.31*np.sin(np.pi/8); q=lambda x,z,sx,sz,m='cleanwhite',y=-.01,t=.07:box(g,(x,y,z),(sx,t,sz),0,I[m],.5,T=W); H_=1.46
            [q(e*(w/2-.05),H_/2,.11,H_) for e in(-1,1)]; q(0,.03,w,.07); q(0,H_-.03,w,.07); q(0,H_*.66,w,.05); q(0,H_*.33,.05,H_*.66)
            for e in(-.25,.25): q(e*w*.98,H_*.83,.045,H_*.33)
            q(-.01,H_*.83,.045,H_*.33)
            if fine: [q(x*w,H_*.83,.26*w*.86,.05,'cleanwhite',-.05) for x in(-.125,.125)]; q(-.125*w,H_*.82,.20*w,.26*H_,'dark',-.03,.04)
        ringwall(g,[(4.45,17.66),(4.60,17.72),(4.60,17.98),(4.48,18.08),(1.7,18.16)],'wallpale',ph=PH,rnd=.5)
        lathe(g,[(1.95,18.0),(1.86,21.18),(1.98,21.22),(1.98,21.36),(1.40,21.38)],28,I[L],smooth=False,rnd=.5)
        lathe(g,[(1.38,21.3),(1.38,23.25)],24,I['aquaglass'],smooth=True,cap=False,rnd=.5)
        for a in np.arange(12)*np.pi/6+.1: rod(g,(1.41*np.sin(a),-1.41*np.cos(a),21.3),(1.41*np.sin(a),-1.41*np.cos(a),23.3),.035,'cleanwhite',4)
        lathe(g,[(1.50,23.2),(1.56,23.26),(1.56,23.40),(1.48,23.46),(1.40,23.78),(1.18,24.18),(.84,24.50),(.44,24.70),(.34,24.72),(.36,24.86),(.28,25.06),(.10,25.18),(.0,25.2)],28,I[L],smooth=True,rnd=.55)
        lathe(g,[(.05,25.1),(.05,26.55),(.13,26.6),(.13,26.78),(.0,26.84)],8,I['steel']); rod(g,(0,0,26.8),(0,0,27.15),.014,'steel',4)
        lathe(g,[(.35,21.5),(.52,22.0),(.52,22.7),(.32,23.0)],14,I['glass'])
        t=np.linspace(0,2*np.pi,33); [tube(g,np.c_[2.02*np.sin(t),-2.02*np.cos(t),np.full(33,z)],.022,'postdark',5) for z in(22.32,21.86)]; [rod(g,(2.02*np.sin(a),-2.02*np.cos(a),21.3),(2.02*np.sin(a),-2.02*np.cos(a),22.32),.018,'postdark',4) for a in t[:-1:2]]
        a=.62; W=T(rz=a); ld=lambda y0,z0,y1,z1,k_:([rod(g,(W@[e*.2,-y0,z0,1])[:3],(W@[e*.2,-y1,z1,1])[:3],.022,'cleanwhite',4) for e in(-1,1)],[rod(g,(W@[-.2,-(y0+(y1-y0)*f),z0+(z1-z0)*f,1])[:3],(W@[.2,-(y0+(y1-y0)*f),z0+(z1-z0)*f,1])[:3],.014,'cleanwhite',4) for f in np.linspace(0,1,k_)])
        ld(2.02,18.1,2.02,22.5,16 if fine else 8); ld(1.62,21.4,1.62,24.2,10 if fine else 5)
        for a,h_ in((-1.05,1.5),(-.72,1.9),(1.0,1.2),(2.4,1.5),(3.6,1.6)):   # aerials on the edge of the roof
            p=np.array([3.3*np.sin(a),-3.3*np.cos(a),18.1]); d=np.array([.28*np.sin(a),-.28*np.cos(a),h_]); beam(S,p,p+d,.20,.24,'steel'); [rod(g,p+d*(.6+.12*k),p+d*(.6+.12*k)+[.45*np.cos(a),.45*np.sin(a),.05],.02,'steel',4) for k in(0,1,2)] if fine else None
        for z in(5.4,8.0,10.6,13.2):   # blue frames with a small crown on the side away from the yard
            f=(z-3.66)/(14.9-3.66); W=side(PH,-2,2.70,3.66,2.06,14.9); y=(z-3.66); q=lambda c,s,m_='skypaint',r_=.3:box(g,c,s,0,I[m_],r_,T=W); q((0,.05,y),(.62,.06,1.05),'dark'); [q((e*.40,-.06,y),(.17,.26,1.32),'tubeblue') for e in(-1,1)]; q((0,-.06,y-.62),(.97,.26,.17),'tubeblue'); q((0,-.06,y+.62),(1.12,.28,.17),'tubeblue'); q((0,-.06,y+.80),(.26,.28,.28),'tubeblue')
        LW=T((-2.7,3.3,0),rz=.10)   # the lift, with flared eaves, and the landings to the shaft
        q=lambda c,s,m_=L,r_=.45:box(g,c,s,0,I[m_],r_,T=LW); q((0,0,7.3),(2.0,2.2,15.2)); q((0,0,15.0),(2.2,2.4,.3),'wallpale')
        for z in(4.3,7.0,9.7,12.4): q((-1.18,0,z),(.5,2.3,.10),'wallpale'); q((1.45,-.7,z),(1.3,.22,.26),'postgrey'); q((1.45,.5,z),(1.3,.22,.26),'postgrey'); q((1.5,-.1,z-.02),(1.2,1.3,.14),'postgrey')
        q((1.65,-.75,7.4),(.26,.26,14.6),'postgrey'); q((1.65,.55,7.4),(.26,.26,14.6),'postgrey'); [q((-.55,-1.12,z),(.26,.05,.34),'concrete') for z in(5.6,8.4,11.2,13.6)]
        q=lambda c,s,m_=L,r_=.5:box(g,c,s,0,I[m_],r_)   # the way in at the left of the foot
        q((-3.72,-1.15,3.12),(2.2,2.7,.36)); q((-2.95,-2.38,1.5),(.68,.24,3.1)); q((-4.50,-2.38,1.5),(.62,.24,3.1)); q((-3.70,-2.38,.55),(1.0,.24,1.2)); q((-3.7,-2.34,2.85),(1.0,.24,.5)); q((-3.72,-.9,1.4),(1.7,2.0,2.8),'dark'); [q((-3.70+e*.52,-2.44,1.9),(.07,.22,1.5),'tubeblue') for e in(-1,1)]
        [q((-4.84,-1.15+e*1.22,1.5),(.16,.20,3.2),'tubeblue') for e in(-1,1)]; q((-4.84,-1.15,3.15),(.16,2.64,.34),'tubeblue')
    F,N=both(make); return F,N,[pt('odlantern',0,-1.5,22.4),pt('oddeck',0,-4.7,17.0),pt('odlift',-3.9,3.0,10.)]
def beam(S,a,b,w,h,mat):
    """straight bar of a rectangular section between two points"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=np.cross([0,0,1.],d); u=np.array([1.,0,0]) if np.linalg.norm(u)<1e-6 else u/np.linalg.norm(u); v=np.cross(d,u); M_=np.eye(4); M_[:3,0]=u; M_[:3,1]=v; M_[:3,2]=d; M_[:3,3]=(a+b)/2; box(S.g('b'),(0,0,0),(w,h,l),0,I[mat],.5,T=M_)
def hornrow(n=4,step=4.3,l=8.4,h=4.3):
    """row of white horns that rise out of the edge of the yard and bend over it, each a tapering fin on a tube. x along the row, the tips lean to +y"""
    def make(S,g,fine):
        for k in range(n):
            x=(k-(n-1)/2)*step; t=np.linspace(0,1,22 if fine else 10); y=-l*.5+l*t; z=h*(1-(1-t)**1.9)+.15; w=1.25*(1-t)**.8+.10; C=np.c_[np.full(len(t),x),y,z]; d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.cross([1.,0,0],d)
            tube(g,C,.085,'cleanwhite',7); A,B=C-nn*.02,C-nn*w[:,None]*.9; s=np.array([.05,0,0])
            for e in(-1,1): P=np.stack([A+e*s,B+e*s*.5]); grid(g,P,I['cleanwhite'],smooth=True,rnd=.5,flip=e<0)
            tube(g,B,.05,'cleanwhite',5); box(g,(x,-l*.5-.1,.25),(.5,.9,.9),0,I['concrete'],.45); e_=C[-1]; box(g,(e_[0],e_[1]-.25,e_[2]+.12),(.12,.6,.10),0,I['steel'],.5) if fine else None
    F,N=both(make); return F,N,[pt('odhorns',0,0,h)]
def snail(l=2.3):
    """big red snail to sit on"""
    def make(S,g,fine):
        k=l/2.3; m=M(); a=np.linspace(0,2*np.pi,25 if fine else 13); C=np.array([(-1.15,0,.12,.05),(-1.0,0,.18,.16),(-.5,0,.26,.26),(.1,0,.30,.30),(.55,0,.42,.30),(.72,0,.80,.25),(.80,0,1.12,.23),(.86,0,1.32,.20),(.90,0,1.42,.02)])*k; P=C[:,:3]; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross([0,1.,0],d); R=np.array([[c+np.array([0,1.,0])*np.cos(t)*r*1.05+v*np.sin(t)*r for t in a] for c,r,v in zip(P,C[:,3],u)]); grid(g,R,I['postred'],smooth=True,rnd=.5)
        t=np.linspace(0,np.pi*4.6,70 if fine else 30); r=.74*k*np.exp(-t/9.5)
        for e in(-1,1): Q=np.c_[-.28*k+r*np.cos(t+2.2),e*(.16*k+.30*k*(1-r/(.74*k))),.86*k+r*np.sin(t+2.2)*e*e]; tube(g,Q,.0+.10*k,'postred',6)
        b=np.linspace(0,2*np.pi,23); th=np.linspace(-np.pi/2,np.pi/2,9); G=np.array([[(-.28*k+.78*k*np.cos(v)*np.cos(p),.40*k*np.sin(v),.86*k+.78*k*np.cos(v)*np.sin(p)) for p in b] for v in th]); grid(g,G,I['postred'],smooth=True,rnd=.42,flip=True)
        for e in(-1,1): rod(g,(.86*k,e*.10*k,1.34*k),(.92*k,e*.17*k,1.86*k),.045*k,'postred',6); lathe(g,[(.0,-.13*k),(.10*k,-.06*k),(.12*k,.02*k),(.08*k,.10*k),(.0,.13*k)],10,I['postred'],c=(.93*k,e*.18*k,1.92*k))
    F,N=both(make); return F,N,[]
def compass(r=3.3):
    """round of pale and dark stone let into the paving, with the points of the compass"""
    S=H.Scene(); g=S.g('b')
    def fan(R0,R1,z,mat,rnd,a0=0,a1=2*np.pi,n=40): a=np.linspace(a0,a1,n+1); P=np.array([[(q*np.cos(t),q*np.sin(t),z) for t in a] for q in(R0,R1)]); grid(g,P,I[mat],smooth=False,rnd=rnd,flip=True,uv=P[...,:2])
    fan(r*.80,r,.03,'darkgranite',.4); fan(.01,r*.80,.03,'palegranite' if 'palegranite' in I else 'granite',.6)
    for k in range(8):
        a=k*np.pi/4; l=r*(.74 if k%2==0 else .5); w=r*(.13 if k%2==0 else .09); d=np.array([np.cos(a),np.sin(a)]); n=np.array([-d[1],d[0]])
        for e,mt in((1,'darkgranite'),(-1,'redpave' if k%2==0 else 'greypaver')): V=[(0,0,.045),(*(d*l),.045),(*(d*w*1.2+n*w*e),.045)]; g.add(V,[[0,1,2] if e<0 else [0,2,1]],None,I[mt],.5)
    return S,None,[]
MAKE=dict(octolight=octolight,hornrow=hornrow,snail=snail,compass=compass)
