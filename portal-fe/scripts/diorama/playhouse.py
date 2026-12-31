"""A theatre of 1936 on a street corner: two tiled fronts with pointed windows, a round tower between them covered in moulded terracotta, and a tall glass drum added on the roof.
Sizes come from two photographs of the corner, a postcard of 1937 and a picture of 2016, whose cameras were solved separately.
Same axes as masonry.py: front = -Y, x right, z up, metres. The fronts are laid out flat along u (x), y into the building, and then wrapped round the corner."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,hole,shape,wall,ring,sash,frame_y,pt
from brickhalls import panel,lettering,GLYPH
from cathedral import band,grown,line
GLYPH.update({'명':[[(.06,.96),(.48,.96),(.48,.54),(.06,.54),(.06,.96)],[(.84,1),(.84,.44)],[(.60,.86),(.84,.86)],[(.60,.64),(.84,.64)],[(.5,.38),(.28,.30),(.22,.19),(.28,.07),(.5,0),(.74,.07),(.80,.19),(.74,.30),(.5,.38)]],
 '예':[[(.24,.86),(.08,.70),(.06,.48),(.12,.28),(.24,.18),(.36,.28),(.42,.48),(.40,.70),(.24,.86)],[(.68,1),(.68,0)],[(.92,1),(.92,0)],[(.46,.62),(.68,.62)],[(.46,.40),(.68,.40)]],
 'Y':[[(0,1),(.5,.48),(1,1)],[(.5,.48),(.5,0)]],'N':[[(.08,0),(.08,1),(.92,0),(.92,1)]],'H':[[(.08,0),(.08,1)],[(.92,0),(.92,1)],[(.08,.5),(.92,.5)]],'D':[[(.1,0),(.1,1),(.55,1),(.86,.8),(.94,.5),(.86,.2),(.55,0),(.1,0)]],
 'G':[[(.92,.82),(.72,1),(.36,1),(.1,.8),(.04,.5),(.1,.2),(.36,0),(.72,0),(.92,.16),(.92,.46),(.6,.46)]]})
F,TW,TM,B_,ST='faience','paletile','mosaic','blackmetal','granite'; W0=frame_y((0,0),(0,-1)); K=1.09
R0,RT,RE=5.79,5.3,1.2; L=R0*np.pi/4; A0,P_=8.55,1.8; SOUTH,EAST=29.25,41.5; TOP=16.69
def bend(g,m,fn):
    """copy the flat mesh m into g with every point moved by fn"""
    if not m.v: return
    o=M(); o.v=[fn(np.concatenate(m.v))]; o.f,o.uv,o.mat,o.rnd,o.sm,o.n=m.f,m.uv,m.mat,m.rnd,m.sm,m.n; g.merge(o)
def street(V):
    """u=0 on the corner, the south front to the left and the east front to the right, joined by a quarter circle"""
    u,y,z=V.T; t=-np.pi/4+np.clip(u,-L,L)/R0; r=R0-y; e=np.maximum(-u-L,0); f=np.maximum(u-L,0); return np.c_[-R0+np.cos(t)*r-e,R0+np.sin(t)*r+f,z]
def drum(V): u,y,z=V.T; t=-np.pi/4+u/RT; return np.c_[-R0+np.cos(t)*(RT-y),R0+np.sin(t)*(RT-y),z]
def wing(V):
    """front whose wall turns away in a small round end past u=0"""
    u,y,z=V.T; t=np.maximum(u,0)/RE; r=RE-y; return np.c_[-7.4+np.minimum(u,0)+np.sin(t)*r,RE-np.cos(t)*r,z]
def run(m,prof,U,mat,rnd=.5,smooth=False):
    """moulding: the outline prof [(y,z)] from bottom to top, drawn along the stations U"""
    q=np.array(prof,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    for a,b in zip(U[:-1],U[1:]):
        for i in range(len(q)-1): m.add([(a,*q[i]),(b,*q[i]),(b,*q[i+1]),(a,*q[i+1])],[[0,1,2,3]],[[(a,s[i]),(b,s[i]),(b,s[i+1]),(a,s[i+1])]],I[mat],rnd,smooth)
def stations(a,b,lo,hi,n): return sorted({a,b}|{x for x in np.linspace(lo,hi,n+1) if a<x<b})
def oval(m,x,z,w,h,y,mat,n=14): a=np.arange(n)/n*2*np.pi; poly(m,W0,np.c_[x+np.cos(a)*w/2,z+np.sin(a)*h/2],y,mat)
def oring(m,x,z,w,h,b,p,mat,n=14):
    a=np.linspace(0,2*np.pi,n+1); band(m,W0,np.c_[x+np.cos(a)*(w/2+b),z+np.sin(a)*(h/2+b)][:-1],np.c_[x+np.cos(a)*w/2,z+np.sin(a)*h/2][:-1],0,mat,p)
def dome(m,x,z,w,h,p,mat,seg=8):
    """raised oval boss"""
    a=np.linspace(0,2*np.pi,seg+1); R=[(1,0.),(.80,.62),(.42,.94)]; P=np.array([[(x+np.cos(t)*w/2*r,-p*d,z+np.sin(t)*h/2*r) for t in a] for r,d in R]); grid(m,P,I[mat],smooth=True,flip=True); poly(m,W0,P[-1][:-1][:,[0,2]],-p*.94,mat)
def curl(m,x,z,r,a,turn,mat=F):
    """scroll in low relief: three arcs that wind inwards"""
    for i,k in enumerate((1.,.66,.36)): t=a+turn*i*150; ring(m,W0,x,z,r*k-.028,r*k,*(sorted((t,t+turn*190))),4,[mat],.035)
def beads(m,x,z0,z1,r,y,lite,step=.30):
    """turned shaft: long drums between pairs of beads"""
    if lite: bump(m,W0,x-r,x+r,z0,z1,r,F,y+r*.2); return
    n=max(1,round((z1-z0)/step)); h=(z1-z0)/n; P=[]
    for i in range(n): z=z0+h*i; P+=[(r*.72,z),(r*1.0,z+h*.10),(r*1.0,z+h*.20),(r*.62,z+h*.28),(r*.86,z+h*.42),(r*.86,z+h*.74),(r*.62,z+h*.90)]
    lathe(m,P+[(r*.7,z1)],8,I[F],c=(x,y,0),cap=False)
def tower(g,lite):
    m=M(); e=3.265; bays=(-2.437,0,2.437); hb=.66; n=16 if lite else 40; z0,z1=5.2,17.35; top=[(15.35,16.66)]; win=[(12.48,14.33),(9.22,10.98),(6.25,7.68)]; pan=[(11.28,12.28),(7.94,8.95)]
    for a,b in((-4.95,-e),(e,4.95)): run(m,[(0,z0),(0,z1)],np.linspace(a,b,3 if lite else 7),TW)
    for c in bays:
        E=np.linspace(0,2*np.pi,15)[:-1]; cut=[np.array([(c-.55,a),(c+.55,a),(c+.55,b),(c-.55,b)]) for a,b in win]+[np.c_[c+np.cos(E)*.36,16.0+np.sin(E)*.62]]
        k=.13; no=lambda a,b:np.array([(c-.46+k,a),(c+.46-k,a),(c+.46-k,a+k),(c+.46,a+k),(c+.46,b-k),(c+.46-k,b-k),(c+.46-k,b),(c-.46+k,b),(c-.46+k,b-k),(c-.46,b-k),(c-.46,a+k),(c-.46+k,a+k)])
        N=[no(*q) for q in pan]; panel(m,W0,[(c-hb,z0),(c+hb,z0),(c+hb,z1),(c-hb,z1)],cut+N,-.02,F,.05)
        for q in N: poly(m,W0,q,.03,TM)
        for a,b in win:
            for (p,q) in(((c-.55,a),(c+.55,a)),((c+.55,a),(c+.55,b)),((c+.55,b),(c-.55,b)),((c-.55,b),(c-.55,a))): quad(m,W0,(p[0],.03,p[1]),(q[0],.03,q[1]),(q[0],.22,q[1]),(p[0],.22,p[1]),F)
            poly(m,W0,[(c-.55,a),(c+.55,a),(c+.55,b),(c-.55,b)],.22,'glass'); t=a+(b-a)*.30
            for x0,x1,s0,s1 in((c-.55,c+.55,a,a+.06),(c-.55,c+.55,b-.06,b),(c-.55,c-.49,a,b),(c+.49,c+.55,a,b),(c-.5,c+.5,t-.03,t+.03)): bump(m,W0,x0,x1,s0,s1,.07,B_,.22)
        oval(m,c,16.0,.72,1.24,.14,'glass'); quadring=[(c+np.cos(t)*.36,16.0+np.sin(t)*.62) for t in E]; [quad(m,W0,(b[0],.14,b[1]),(a[0],.14,a[1]),(a[0],.0,a[1]),(b[0],.0,b[1]),F) for a,b in zip(quadring,quadring[1:]+quadring[:1])]
        if lite: continue
        oring(m,c,16.0,.72,1.24,.07,.07,F)
        for s in(-1,1):
            for x,z,r,a in((.44,16.98,.15,0),(.50,16.60,.10,90),(.46,15.42,.12,180),(.40,15.12,.16,90),(.14,15.10,.11,200),(.52,15.80,.07,0)): curl(m,c+s*x,z,r,a if s>0 else -a,s)
        for z in(15.08,16.98): oring(m,c,z,.10,.16,.03,.05,F,8)
        a,b=pan[0]; z=(a+b)/2; bump(m,W0,c-.17,c+.17,z-.19,z+.19,.05,F,.03); [ring(m,W0,c+s*.055,z+.04,.02,.062,-100,100,4,[F],.03,-.02) for s in(-1,1)]; poly(m,W0,[(c-.11,z+.03),(c,z-.13),(c+.11,z+.03)],-.045,F)
        for a,b in win: bump(m,W0,c-hb,c+hb,a-.10,a-.02,.07,F,-.02); bump(m,W0,c-hb,c+hb,b+.03,b+.09,.045,F,-.02)
    for c in(-1.2185,1.2185):
        w=1.2185-hb; run(m,[(-.03,z0),(-.03,z1)],[c-w,c,c+w],F)
        for i in range(14):
            z=6.32+.80*i
            if lite: dome(m,c,z,.40,.58,.09,F,6); continue
            m2=M(); dome(m2,c,z,.40,.58,.10,F,10); oring(m2,c,z,.47,.66,.055,.05,F,12); [curl(m2,c+s*.24,z+.40,.06,0 if s>0 else 180,s) for s in(-1,1)]; bump(m2,W0,c-.05,c+.05,z+.36,z+.44,.06,F); bend(m,m2,lambda V:V+[0,-.03,0])
        if not lite:
            for s in(-1,1): beads(m,c+s*.40,z0+.9,z1-.5,.035,-.05,False,.115); bump(m,W0,c+s*.40-.06,c+s*.40+.06,z1-.55,z1-.1,.09,F,-.03)
        bump(m,W0,c-w,c+w,z1-.28,z1-.08,.10,F,-.03)
    for x in[c+s*(hb+.075) for c in bays for s in(-1,1)]: beads(m,x,z0+.8,z1-.1,.078,-.05,lite)
    for x in(-e+.02,e-.02): bump(m,W0,x-.05,x+.05,z0,z1,.05,F)
    run(m,[(0,z1),(-.08,z1+.06),(-.08,z1+.14)],np.linspace(-4.95,4.95,n),F)
    bend(g,m,drum); m=M(); U=np.linspace(-np.pi*RT,np.pi*RT,25 if lite else 57); a=4.95
    run(m,[(0,15.6),(0,17.5)],[u for u in np.linspace(a,2*np.pi*RT-a,17 if lite else 37)],TW)
    run(m,[(0,17.42),(-.08,17.50),(-.12,17.70),(-.22,17.88),(-.38,18.02),(-.46,18.10),(-.46,18.46),(-.38,18.50),(-.38,18.72),(.05,18.76)],U,F); bend(g,m,drum); c=(-R0,R0); t=U[:-1]/RT-np.pi/4; R=RT-.05
    poly(g,frame((c[0],c[1],18.76),(1,0,0),(0,0,-1),(0,1,0)),np.c_[np.cos(t)*R,np.sin(t)*R],0,'concrete')
def front(g,length,ups,lows,lite,mirror=False):
    """one street front above the canopy, from the round end beside the tower to its far edge; distances are from the corner"""
    m=M(); far=7.4-length; arc=np.linspace(0,1.72,4 if lite else 9); U=[far]+list(arc)
    LO=[7.4-d for d in lows]; frame_=lambda x:shape(hole(x,5.2,1.50,11.90,1.16,True))
    wall(m,W0,far,0,5.2,12.80,[hole(x,5.2,1.50,11.90,1.16,True) for x in LO],TW,.05); run(m,[(0,5.2),(0,12.80)],arc,TW)
    for x in LO:
        a=hole(x,9.48,1.04,11.52,.80,True); b=hole(x,5.99,1.04,8.03); q=[(x-.44,8.24),(x+.44,8.24),(x+.44,9.28),(x-.44,9.28)]; r=[(x-.44,5.26),(x+.44,5.26),(x+.44,5.82),(x-.44,5.82)]
        panel(m,W0,frame_(x),[shape(a),shape(b),q,r],-.05,F,.10); poly(m,W0,q,.05,TM); poly(m,W0,r,.05,TM); band(m,W0,frame_(x),frame_(x),0,F,.05) if False else None
        e=frame_(x); [quad(m,W0,(p[0],-.05,p[1]),(s[0],-.05,s[1]),(s[0],.05,s[1]),(p[0],.05,p[1]),F) for p,s in zip(np.roll(e,-1,0),e) if np.hypot(*(s-p))>1e-4]
        for o,rows in((a,(2,1)),(b,(1,2))):
            k=shape(o); [quad(m,W0,(s[0],.05,s[1]),(p[0],.05,p[1]),(p[0],.24,p[1]),(s[0],.24,s[1]),F) for p,s in zip(np.roll(k,-1,0),k) if np.hypot(*(s-p))>1e-4]
            poly(m,W0,k,.24,'glass') if lite else sash(m,W0,o,.24,3,rows,B_,True,pane='glass',f=.06)
        if not lite: z=8.76; bump(m,W0,x-.17,x+.17,z-.19,z+.19,.05,F,.05); [ring(m,W0,x+s*.055,z+.04,.02,.062,-100,100,4,[F],.03,0) for s in(-1,1)]; bump(m,W0,x-.60,x+.60,5.88,5.97,.06,F,-.05); bump(m,W0,x-.60,x+.60,9.36,9.46,.06,F,-.05)
    # string course, small windows between pilasters, arcaded cornice
    run(m,[(0,12.74),(-.07,12.78),(-.17,12.86),(-.20,12.95),(-.17,13.04),(-.10,13.09),(0,13.12)],U,F)
    UP=[7.4-d for d in ups]; ho=[hole(x,13.20,.72,14.69,.60,True) for x in UP]; wall(m,W0,far,0,13.10,15.34,ho,TM,.20); run(m,[(0,13.10),(0,15.34)],arc,TM)
    for x,o in zip(UP,ho):
        poly(m,W0,shape(o),.20,'glass') if lite else sash(m,W0,o,.20,3,(1,1),B_,True,pane='glass',f=.05); band(m,W0,grown(o,.13),shape(o),0,F,.06)
    for x in[x+P_/2 for x in UP]+[UP[-1]-P_/2]:
        if x-.2<far: continue
        w=.17; bump(m,W0,x-w,x+w,13.12,14.98,.09,F); bump(m,W0,x-w-.05,x+w+.05,14.98,15.08,.13,F); bump(m,W0,x-w-.09,x+w+.09,15.08,15.24,.17,F); bump(m,W0,x-w-.05,x+w+.05,13.12,13.26,.13,F)
        if not lite: [bump(m,W0,x+k-.028,x+k+.028,13.32,14.92,.03,F,-.09) for k in(-.12,-.04,.04,.12)]; [bump(m,W0,x+k-.03,x+k+.03,15.0,15.22,.03,F,-.17) for k in(-.16,-.05,.05,.16)]
    run(m,[(0,15.24),(-.10,15.28),(-.12,15.42),(-.06,15.44),(-.06,16.02),(-.46,16.04),(-.50,16.10),(-.50,16.20),(-.42,16.24),(-.44,16.34),(-.52,16.46),(-.54,16.62),(-.46,TOP),(.40,TOP)],U,F)
    n=int((1.45-far)/.45); s=(1.45-far)/n
    for i in range(n+1):
        x=far+s*i
        if lite:
            if i%2==0: bump(m,W0,x-.07,x+.07,15.50,16.02,.26,F,-.06)
            continue
        bump(m,W0,x-.075,x+.075,15.74,16.02,.30,F,-.06); bump(m,W0,x-.065,x+.065,15.60,15.74,.20,F,-.06); bump(m,W0,x-.05,x+.05,15.48,15.60,.11,F,-.06)
        if i<n:
            q=x+s/2; r=s/2-.075; t=np.linspace(np.pi,0,7); P=np.c_[q+np.cos(t)*r,15.80+np.sin(t)*r]; poly(m,W0,np.r_[P,[(x+s-.075,16.03),(x+.075,16.03)]],-.34,F); [quad(m,W0,(b[0],-.34,b[1]),(a[0],-.34,a[1]),(a[0],-.06,a[1]),(b[0],-.06,b[1]),F) for a,b in zip(P[:-1],P[1:])]
    k=M(); bend(k,m,wing); g.merge(k,np.array([[0,-1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1.]])) if mirror else g.merge(k)
def flower(m,x,z,r,y):
    """eight leaves round a boss, in relief"""
    for i in range(8):
        a=i*np.pi/4; d,q=np.array([np.cos(a),np.sin(a)]),np.array([-np.sin(a),np.cos(a)]); l=r*(1. if i%2==0 else 1.18); P=[d*r*.22,d*l*.60-q*r*.20,d*l,d*l*.60+q*r*.20]; c=d*l*.58; P=[p+[x,z] for p in P]; c=c+[x,z]
        for a_,b_ in zip(P,P[1:]+P[:1]): m.add([(a_[0],y,a_[1]),(b_[0],y,b_[1]),(c[0],y-.045,c[1])],[[0,1,2]],None,I[F],.5)
    dome(m,x,z,r*.44,r*.44,.05-y,F,6)
def ground(g,lite):
    """street floor in stone, the glass canopy, the stone shelf over it and the parapet that carries the name"""
    m=M(); a,b=-(L+SOUTH-R0),L+EAST-R0; n=10 if lite else 24; S=lambda p,q:stations(p,q,-L,L,n); doors=(-2.45,0,2.45); N=(-5.4,5.4)
    niche=lambda x:hole(x,1.12,.66,2.06,.40,True); D=[hole(x,-.05,1.36,3.0) for x in doors]
    X=[a,-6.4,-4.4]+[-3.55,-1.35,1.35,3.55]+[4.4,6.4,b]
    for p,q in zip(X[:-1],X[1:]):
        H=[o for o in D+[niche(x) for x in N] if p<o['x']<q]
        if H and H[0] in D: x=H[0]['x']; [run(m,[(0,-.6),(0,3.0)],S(u,v),ST) for u,v in((p,x-.68),(x+.68,q))]; run(m,[(0,3.0),(0,4.6)],S(p,q),ST)
        elif H: wall(m,W0,p,q,-.6,4.6,H,ST,.30)
        else: run(m,[(0,-.6),(0,4.6)],S(p,q),ST)
    run(m,[(-.10,-.6),(-.10,.42),(0,.48)],S(a,doors[0]-.8),'stone'); run(m,[(-.10,-.6),(-.10,.42),(0,.48)],S(doors[2]+.8,b),'stone')
    for x in doors:
        for s in(-1,1): quad(m,W0,*[(x+s*.68,y,z) for y,z in(((0,-.1),(.7,-.1),(.7,3.),(0,3.)) if s<0 else ((.7,-.1),(0,-.1),(0,3.),(.7,3.)))],ST)
        poly(m,W0,[(x-.68,-.1),(x+.68,-.1),(x+.68,3.),(x-.68,3.)],.7,'glass'); quad(m,W0,(x-.68,0,3.),(x+.68,0,3.),(x+.68,.7,3.),(x-.68,.7,3.),ST)
        for u in(-.66,0,.66): bump(m,W0,x+u-.035,x+u+.035,-.05,3.,.06,'steel',.7)
        for z in(.12,2.28,2.96): bump(m,W0,x-.68,x+.68,z-.04,z+.04,.06,'steel',.7)
        if not lite: [bump(m,W0,x+s*.10-.015,x+s*.10+.015,.75,1.55,.10,'metal',.66) for s in(-1,1)]
    for x in N:
        o=niche(x); poly(m,W0,shape(o),.30,'glass'); band(m,W0,grown(o,.17),shape(o),0,'stone',.09); bump(m,W0,x-.62,x+.62,.98,1.10,.16,'stone'); bump(m,W0,x-.50,x+.50,.80,.98,.10,'stone')
        if lite: continue
        band(m,W0,grown(o,.27),grown(o,.19),0,'stone',.05); [ring(m,W0,x+s*.46,2.02,.05,.13,-150,150,6,['stone'],.08) for s in(-1,1)]; [ring(m,W0,x+s*.24,2.30,.05,.12,-160,120,6,['stone'],.08) for s in(-1,1)]; bump(m,W0,x-.10,x+.10,2.36,2.46,.13,'stone'); dome(m,x,2.58,.22,.24,.14,'stone'); bump(m,W0,x-.03,x+.03,2.68,2.84,.07,'stone')
    # poster cases on the south front, shop windows on the east
    for x,w,z0,z1 in((-10.4,3.3,.10,2.98),(-14.1,3.3,.10,2.98),(-17.8,3.3,.10,2.98),(-21.5,3.3,.10,2.98),(-7.25,1.35,.30,2.95)):
        poly(m,W0,[(x-w/2,z0),(x+w/2,z0),(x+w/2,z1),(x-w/2,z1)],-.13,'glass'); [bump(m,W0,x+p,x+q,r,s,.18,'metal') for p,q,r,s in((-w/2-.09,-w/2,z0-.09,z1+.09),(w/2,w/2+.09,z0-.09,z1+.09),(-w/2,w/2,z0-.09,z0),(-w/2,w/2,z1,z1+.09))]
    for i in range(9):
        x=8.7+3.4*i; poly(m,W0,[(x-1.45,.15),(x+1.45,.15),(x+1.45,3.),(x-1.45,3.)],-.03,'glass'); [bump(m,W0,x+p-.04,x+p+.04,.15,3.,.09,'steel') for p in(-1.45,0,1.45)]; [bump(m,W0,x-1.45,x+1.45,z-.04,z+.04,.09,'steel') for z in(.15,2.3,3.)]
    # shelf and parapet
    run(m,[(0,4.50),(-.50,4.52),(-.52,4.58),(-.52,4.92),(-.60,4.96),(-.60,5.10),(-.52,5.16),(0,5.28)],S(a,b),'sheetgrey')
    if not lite: [bump(m,W0,x-.012,x+.012,4.54,5.14,.004,'dark',-.60) for x in np.arange(a+1.2,b,1.2)]
    e=6.25; run(m,[(-.02,5.20),(-.36,5.24),(-.36,5.32),(-.30,5.34),(-.30,6.00),(-.38,6.03),(-.40,6.14),(-.12,6.16),(-.12,5.2)],S(-e,e),F)
    for s in(-1,1): poly(m,W0@frame((s*e,0,0),(0,s*1.,0),(-s*1.,0,0),(0,0,1)),[(-.38,5.2),(-.12,5.2),(-.12,6.16),(-.38,6.16)] if s<0 else [(-.38,5.2),(-.12,5.2),(-.12,6.16),(-.38,6.16)],0,F)
    q=18; w=2*e/q
    for i in range(q+1): bump(m,W0,-e+w*i-.07,-e+w*i+.07,5.34,6.0,.06,F,-.30)
    if not lite:
        for i in range(q): flower(m,-e+w*(i+.5),5.67,.24,-.302); [bump(m,W0,-e+w*(i+.5)-.27,-e+w*(i+.5)+.27,z-.012,z+.012,.03,F,-.30) for z in(5.38,5.96)]
        lettering(m,W0,'명동예술극장',-4.25,6.16,.42,'orange',.06,.062,-.22,.10); lettering(m,W0,'MYEONGDONG THEATER',-1.25,6.16,.42,'orange',.06,.05,-.22,.14)
    # canopy: a steel box with a glass face along both fronts, and radiating blades with glass over the doors
    for p,q in((a+.4,-7.),(7.,b-.4)): run(m,[(0,3.62),(-1.15,3.62),(-1.15,4.30),(0,4.36)],S(p,q),'steel'); [ (poly(m,W0,[(x+.05,3.78),(x+2.85,3.78),(x+2.85,4.20),(x+.05,4.20)],-1.155,'glass'),bump(m,W0,x-.03,x+.03,3.62,4.3,.03,'blackmetal',-1.15)) for x in np.arange(p,q-2.8,2.9)]
    run(m,[(-.45,3.74),(-2.35,3.92)],S(-7.,7.),'glass'); run(m,[(-2.35,3.92),(-.45,3.76)],S(-7.,7.),'glass')
    for d,z in((.62,3.74),(1.5,3.82),(2.35,3.90)): run(m,[(-d,z-.07),(-d-.07,z-.07),(-d-.07,z+.03),(-d,z+.03)],S(-7.,7.),'steel')
    for x in np.linspace(-7.,7.,9): m.add([(x-.03,-.5,3.42),(x-.03,-2.42,3.80),(x-.03,-2.42,3.90),(x-.03,-.5,3.76),(x+.03,-.5,3.42),(x+.03,-2.42,3.80),(x+.03,-2.42,3.90),(x+.03,-.5,3.76)],[[1,0,3,2],[4,5,6,7],[0,1,5,4],[1,2,6,5]],None,I['steel'],.5)
    bend(g,m,street)
def glassdrum(g,lite):
    """oval hall of glass standing on the roof: panes between steel bars, a metal shoulder and a sunken skylight"""
    c=np.array([(1-21.3)/K,(8+18.2)/K]); a,b,t=10.6,16.9,np.radians(6.8); z0,z1,z2=15.8,26.8,29.4; n=32 if lite else 60; X=np.array([np.cos(t),np.sin(t)]); Y=np.array([-np.sin(t),np.cos(t)])
    th=np.linspace(0,2*np.pi,n+1); at=lambda s,k=1.,off=(0,0):np.array([c+X*(np.cos(q)*a*k+off[0])+Y*(np.sin(q)*b*k+off[1]) for q in s]); q=at(th); rows=5 if lite else 6; Z=np.linspace(z0,z1,rows+1)
    for i in range(n):
        p,r=q[i],q[i+1]
        for j in range(rows): g.add([(*p,Z[j]),(*r,Z[j]),(*r,Z[j+1]),(*p,Z[j+1])],[[0,1,2,3]],None,I['curtainglass'],.1+.8*((i*7+j*5)%9)/9)
        if lite and i%2: continue
        d=(p-c)/np.linalg.norm(p-c); box(g,(*(p+d*.04),(z0+z1)/2),(.09,.09,z1-z0),0,I['steel'],T=None)
    for z in Z[1:]:
        o=q+(q-c)/np.linalg.norm(q-c,axis=1)[:,None]*.07; [g.add([(*o[i],z-.05),(*o[i+1],z-.05),(*o[i+1],z+.05),(*o[i],z+.05)],[[0,1,2,3]],None,I['steel'],.5) for i in range(n)]
    S=[(1.,z1),(1.0,z1+.5),(.965,z1+1.3),(.88,z1+2.05),(.74,z2)]; P=np.array([[(*v,z) for v in at(th,k)] for k,z in S]); grid(g,P,I['sheetgrey'],smooth=True,flip=True)
    hk=.42; off=(0,-b*.22); In=at(th,hk,off); Out=at(th,.74); [g.add([(*Out[i],z2),(*Out[i+1],z2),(*In[i+1],z2-.1),(*In[i],z2-.1)],[[0,1,2,3]],None,I['sheetgrey'],.5) for i in range(n)]
    [g.add([(*In[i+1],z2-1.4),(*In[i],z2-1.4),(*In[i],z2-.1),(*In[i+1],z2-.1)],[[0,1,2,3]],None,I['steel'],.5) for i in range(n)]; m0=In[:-1].mean(0); [g.add([(*In[i],z2-1.4),(*In[i+1],z2-1.4),(*m0,z2-1.1)],[[0,1,2]],None,I['glass'],.5) for i in range(n)]
def annex(g,x0,x1,y0,y1,h,lite,mat,open_=(1,1,1,1)):
    """plain neighbour that shares the plot: rendered walls, rows of square windows, a flat roof"""
    for (o,out,w),on in zip((((x0,y0),(0,-1),x1-x0),((x1,y0),(1,0),y1-y0),((x1,y1),(0,1),x1-x0),((x0,y1),(-1,0),y1-y0)),open_):
        W=frame_y(o,out); n=max(1,int(w/2.6)); s=w/n; f=max(1,round(h/3.3)); d=h/f
        if not on: poly(g,W,[(0,-.6),(w,-.6),(w,h),(0,h)],0,mat); continue
        for j in range(f):
            H=[hole(s*(i+.5),d*j+(.35 if j==0 else 1.0),s-(.35 if j==0 else 1.0),d*j+2.55) for i in range(n)]; wall(g,W,0,w,-.6 if j==0 else d*j,d*(j+1),H,mat,.16)
            for q in H: poly(g,W,shape(q),.16,'glass'); lite or [bump(g,W,q['x']+k*q['w']/2-.03,q['x']+k*q['w']/2+.03,q['s'],q['t'],.05,B_,.16) for k in(-.97,0,.97)]
        bump(g,W,0,w,h-.02,h+.45,.06,'concrete')
    poly(g,frame((0,0,h+.05),(1,0,0),(0,0,-1),(0,1,0)),[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],0,'roof_grey')
def playhouse(lite=False):
    S=H.Scene(); g=S.g('b'); q=M(); tower(q,lite); ups=[A0+P_*i for i in range(12)]; lows=[A0+P_*(1.5+2*i) for i in range(6)]; front(q,SOUTH,ups,lows[:6],lite); front(q,EAST,[A0+P_*i for i in range(18)],[13.35+2*P_*i for i in range(8)],lite,True); ground(q,lite); glassdrum(q,lite)
    # the two plain back walls and the roof
    for o,out,w in(((0,EAST),(0,1),SOUTH),((-SOUTH,EAST),(-1,0),EAST)): W=frame_y(o,out); poly(q,W,[(0,-.6),(w,-.6),(w,TOP),(0,TOP)],0,TW); bump(q,W,0,w,TOP-.3,TOP+.02,.10,F); poly(q,W@frame((w,0,0),(-1,0,0),(0,-1,0),(0,0,1)),[(0,TOP-1.),(w,TOP-1.),(w,TOP),(0,TOP)],-.35,'concrete')
    e=.35; poly(q,frame((0,0,TOP-.75),(1,0,0),(0,0,-1),(0,1,0)),[(-SOUTH+e,e),(-7.4,e),(-e,7.4),(-e,EAST-e),(-SOUTH+e,EAST-e)],0,'roof_grey')
    for x,y,w,d,h in((-6.,31.,4.4,6.,2.4),(-4.6,20.,2.2,3.2,1.5),(-26.6,5.,3.,3.4,1.6)): box(q,(x,y,TOP-.75+h/2),(w,d,h),0,I['sheetgrey'])
    V=[v*K+[21.3,-18.2,0] for v in q.v]; q.v=V; g.merge(q)
    annex(g,-17.8,-4.8,-27.2,-18.9,10.4,lite,'plaster'); annex(g,-17.8,-10.7,-18.9,-8.,10.4,lite,'plaster',(0,0,0,1)); annex(g,-21.5,-10.7,-8.,7.,13.6,lite,'plasterd',(1,0,1,1)); return S
def at_(p): p=np.array(p,float)*[K,K,K]+[21.3,-18.2,0]; return p
def playhouse_():
    r=np.sqrt(.5); T=lambda ang,z,out:at_((-R0+np.cos(np.radians(ang-45))*(RT+out),R0+np.sin(np.radians(ang-45))*(RT+out),z)); return playhouse(True),playhouse(),[pt('lancet',*at_((-(A0+1.5*P_),-.1,10.6))),pt('corbeltable',*at_((-(A0+.5*P_),-.5,15.9))),pt('medallion',*T(13.2,12.0,.15),(r,-r,0)),pt('oculus',*T(-26.3,16.0,.1),(.32,-.95,0)),pt('parapet',*T(4,5.9,1.),(r,-r,0))]
MAKE={'playhouse':playhouse_}
