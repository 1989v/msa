"""Larger brick buildings of the early 1900s: a courthouse behind a stone porch, a house ringed by arcades, a gothic chapel with a bell tower, a legation tower.
Same axes as masonry.py: front = -Y, x right, z up, metres, z=0 the ground before the door. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,hole,ogive,shape,wall,ring,dentil,strip,sash,frame_y,hip,pt
def moved(g,W,f,*a,**k): m=M(); f(m,*a,**k); g.merge(m,W)
def arcading(g,W,x0,x1,z0,z1,pitch,p,mat,y=0.,duty=.70,n=6):
    """row of small blind arches hanging under a cornice, standing p out of the plane y"""
    k=max(1,round((x1-x0)/pitch)); s=(x1-x0)/k; r=s*duty/2; sp=z1-(z1-z0)*.22-r; a=np.linspace(0,np.pi/2,n+1); L=np.c_[-s/2+0*a,a][:0]
    H_=np.c_[np.cos(a)*r,sp+np.sin(a)*r]; o=y-p
    for i in range(k):
        c=x0+s*(i+.5)
        for e in(-1,1):
            q=np.r_[[(e*s/2,z0+.0),(e*r,z0+.0)],np.c_[e*H_[:,0],H_[:,1]],[(0,z1),(e*s/2,z1)]]; poly(g,W,q+[c,0],o,mat)
            e_=np.r_[[(e*r,z0)],np.c_[e*H_[:,0],H_[:,1]]]
            for u,v in zip(e_[:-1],e_[1:]): A=((c+u[0],o,u[1]),(c+v[0],o,v[1]),(c+v[0],y,v[1]),(c+u[0],y,u[1])); quad(g,W,*(A[::-1] if e>0 else A),mat)
        quad(g,W,(c+r,y,z0),(c+s-r,y,z0),(c+s-r,o,z0),(c+r,o,z0),mat) if i<k-1 else None
def cornice(g,W,x0,x1,z0,z1,pitch,mat,lite,out=.42,trim='stone',lead='white'):
    """string course, blind arches, toothed course and a projecting cap from z0 up to z1"""
    h=z1-z0; bump(g,W,x0,x1,z0,z0+h*.05,.10,'timber'); bump(g,W,x0,x1,z0+h*.05,z0+h*.10,.05,trim)
    if lite: bump(g,W,x0,x1,z0+h*.45,z0+h*.76,.13,mat)
    else: arcading(g,W,x0,x1,z0+h*.14,z0+h*.70,pitch,.14,mat); dentil(g,W,x0,x1,z0+h*.70,h*.06,.20,.16,mat,h*.03)
    bump(g,W,x0-.10,x1+.10,z0+h*.79,z0+h*.88,out*.66,trim); bump(g,W,x0-.18,x1+.18,z0+h*.88,z0+h*.97,out,trim); bump(g,W,x0-.20,x1+.20,z0+h*.97,z1,out+.03,lead)
def shaft(g,x,y,z0,z1,r,mat='marble',seg=10,joints=3):
    """round column: square base, moulded foot, drums, leafy capital"""
    box(g,(x,y,z0+.06),(r*2.8,r*2.8,.12),0,I[mat]); h=z1-z0; P=[(r*1.3,z0+.12),(r*1.32,z0+.19),(r*1.08,z0+.24)]
    for i in range(joints): a,b=z0+.24+(h-.62)*i/joints,z0+.24+(h-.62)*(i+1)/joints; P+=[(r*(1-.05*i),a+.012),(r*(1-.05*i),b-.012),(r*(.955-.05*i),b)]
    P+=[(r*1.08,z1-.38),(r*.92,z1-.34),(r*1.0,z1-.22),(r*1.32,z1-.10),(r*1.36,z1-.08)]; lathe(g,P,seg,I[mat],c=(x,y,0),smooth=True,cap=False); box(g,(x,y,z1-.04),(r*2.9,r*2.9,.08),0,I[mat])
    for a in range(8): t=a*np.pi/4; box(g,(x+np.cos(t)*r*1.22,y+np.sin(t)*r*1.22,z1-.16),(r*.34,r*.34,.10),0,I[mat],T=None)
GLYPH=dict(S=[[(.9,.85),(.7,1),(.3,1),(.08,.84),(.1,.66),(.3,.55),(.7,.46),(.92,.32),(.9,.14),(.7,0),(.3,0),(.05,.15)]],E=[[(.85,1),(.1,1),(.1,0),(.85,0)],[(.1,.52),(.75,.52)]],O=[[(.5,1),(.16,.86),(.02,.5),(.16,.14),(.5,0),(.84,.14),(.98,.5),(.84,.86),(.5,1)]],U=[[(.08,1),(.08,.3),(.25,.05),(.5,0),(.75,.05),(.92,.3),(.92,1)]],L=[[(.1,1),(.1,0),(.8,0)]],
 M=[[(.04,0),(.04,1),(.5,.25),(.96,1),(.96,0)]],F=[[(.85,1),(.1,1),(.1,0)],[(.1,.52),(.72,.52)]],A=[[(0,0),(.5,1),(1,0)],[(.18,.34),(.82,.34)]],R=[[(.1,0),(.1,1),(.65,1),(.85,.86),(.85,.66),(.65,.52),(.1,.52)],[(.5,.52),(.9,0)]],T=[[(0,1),(1,1)],[(.5,1),(.5,0)]])
GLYPH.update({'서':[[(.30,.95),(.24,.55),(.02,.15)],[(.27,.62),(.52,.18)],[(.56,.55),(.86,.55)],[(.86,1),(.86,0)]],'울':[[(.5,1),(.3,.94),(.24,.82),(.32,.70),(.5,.66),(.68,.70),(.76,.82),(.7,.94),(.5,1)],[(.04,.54),(.96,.54)],[(.5,.54),(.5,.40)],[(.2,.34),(.8,.34),(.8,.18),(.2,.18),(.2,.0),(.84,.0)]],'시':[[(.32,.95),(.26,.55),(.02,.12)],[(.29,.62),(.56,.16)],[(.84,1),(.84,0)]],
 '립':[[(.08,.96),(.58,.96),(.58,.76),(.08,.76),(.08,.52),(.62,.52)],[(.84,1),(.84,.46)],[(.2,.38),(.2,0),(.84,0),(.84,.38)],[(.2,.2),(.84,.2)]],'미':[[(.06,.88),(.58,.88),(.58,.22),(.06,.22),(.06,.88)],[(.84,1),(.84,0)]],'술':[[(.5,1),(.4,.8),(.1,.66)],[(.48,.88),(.9,.66)],[(.04,.54),(.96,.54)],[(.5,.54),(.5,.40)],[(.2,.34),(.8,.34),(.8,.18),(.2,.18),(.2,.0),(.84,.0)]],'관':[[(.06,.94),(.54,.94),(.5,.60)],[(.28,.68),(.28,.44)],[(.0,.42),(.62,.46)],[(.80,1),(.80,.28)],[(.80,.64),(1.0,.64)],[(.18,.28),(.18,0),(.86,0)]]})
def lettering(g,W,text,x,z,h,mat='white',t=.05,w=.055,y=0.,gap=.24,word=.42):
    """raised letters built from strokes, standing in the plane y"""
    for c in text:
        if c==' ': x+=h*word; continue
        k=h*(1.0 if c>'~' else .70)
        for L in GLYPH[c]:
            for a,b in zip(L[:-1],L[1:]):
                a,b=np.array([x+a[0]*k,z+a[1]*h]),np.array([x+b[0]*k,z+b[1]*h]); d=b-a; l=np.hypot(*d); d/=l; bump(g,W@frame((*a[:1],y,a[1]),(d[0],0,d[1]),(0,1,0),(-d[1],0,d[0])),-w*.4,l+w*.4,-w/2,w/2,t,mat)
        x+=k+h*gap
    return x
def courthouse(lite=False):
    """three-storey brick front of 1928 with a raised middle, four arched lights on colonnettes, and a stone porch of three deep arches; the halls behind it are clad in pale stone"""
    S=H.Scene(); g=S.g('b'); B,C,G,D='brownbrick','marble','granite','stone'; hx,yf,yb=30.65,-18.9,22.3; mc,mh=.1,7.95; px=.70; fl=.66; ev=16.6; low=-1.6
    pairs=[v+4.55*k for k in range(5) for v in(.80,2.58)]
    # wings
    for s in(-1,1):
        L=hx-mh-s*mc; W=frame_y((mc-mh-L if s<0 else mc+mh,yf),(0,-1)); X=sorted(L-x if s<0 else x for x in pairs)
        A=[hole(x,1.92,.90,4.62,.45) for x in X]; U=[hole(x,6.33,.90,9.25) for x in X]; V=[hole(x,11.03,.90,13.84) for x in X]
        wall(g,W,0,L,low,5.5,A,B); wall(g,W,0,L,5.5,10.2,U,B); wall(g,W,0,L,10.2,ev-.1,V,B)
        for o in A+U+V:
            if lite: poly(g,W,shape(o),.2,'glass')
            else: sash(g,W,o,cols=2,rows=(2,2),mat='blackmetal',fan=False,pane='pane',f=.055)
            bump(g,W,o['x']-.52,o['x']+.52,o['s']-.10,o['s'],.05,B)
            if o['r'] and not lite: ring(g,W,o['x'],o['t']-.45,.46,.80,-90,90,15,[B],.03)
        bump(g,W,0,L,low,.66,.16,G); bump(g,W,0,L,.66,1.12,.10,G); bump(g,W,0,L,1.12,1.20,.13,D); bump(g,W,0,L,5.60,5.74,.09,'timber'); lite or dentil(g,W,0,L,5.46,.09,.06,.17,B,.05)
        cornice(g,W,0,L,15.0,ev,.50,B,lite)
        e=s*hx; Q=frame_y((e,yf if s>0 else yf+1.2),(s,0)); wall(g,Q,0,1.2,low,ev-.1,(),B); cornice(g,Q,0,1.2,15.0,ev,.50,B,lite); bump(g,Q,0,1.2,low,1.12,.10,G)
    # raised middle: flanking strips and a taller centre standing forward of them
    W=frame_y((mc-mh,yf-1.1),(0,-1)); wall(g,W,0,1.55,low,17.1,(),B); wall(g,W,2*mh-1.55,2*mh,low,17.1,(),B)
    for a,b in((0,1.55),(2*mh-1.55,2*mh)): cornice(g,W,a,b,15.7,17.3,.50,B,lite)
    for s in(-1,1):
        Q=frame_y((mc+s*mh,yf-1.1 if s>0 else yf+6),(s,0)); wall(g,Q,0,7.1,low,17.1,(),B); cornice(g,Q,0,7.1,15.7,17.3,.50,B,lite)
        Q=frame_y((mc+s*(mh-1.55),yf-1.45 if s>0 else yf+6),(s,0)); wall(g,Q,0,7.45,low,18.9,(),B); cornice(g,Q,0,7.45,17.2,19.0,.53,B,lite)
    w=2*(mh-1.55); W=frame_y((mc-w/2,yf-1.45),(0,-1)); m=w/2; X=[m+2.37*k for k in(-1.5,-.5,.5,1.5)]
    wall(g,W,0,w,low,5.5,(),G); sm=[hole(x,8.75,1.24,10.05) for x in X]; wall(g,W,0,w,5.5,10.8,sm,B); dw=[hole(px-mc+m+4.73*k,fl,2.9,4.3) for k in(-1,0,1)]; V=W@T((0,-.06,0)); wall(g,V,px-mc+m-7.85,px-mc+m+7.85,fl,6.72,dw,G,.3)
    for o in dw:
        poly(g,V,shape(o),.05,'glass'); lite or [strip(g,V,o['x']+u,fl,4.3,.06,.05,'steel',.05) for u in(-1.42,-.72,0,.72,1.42)]; lite or bump(g,V,o['x']-1.45,o['x']+1.45,3.1,3.55,.045,'steel',.05)
    for o in sm:
        lite and poly(g,W,shape(o),.2,'glass'); lite or sash(g,W,o,cols=4,rows=(1,1),mat='blackmetal',f=.05); lite or [bump(g,W,*q,.05,B) for q in((o['x']-.92,o['x']+.92,10.05,10.32),(o['x']-.92,o['x']-.64,8.7,10.05),(o['x']+.64,o['x']+.92,8.7,10.05))]
    A=[hole(x,12.15,1.26,15.05,.63) for x in X]; wall(g,W,0,w,10.8,18.9,A,B,.42)
    for o in A:
        x=o['x']; sp=14.42; ring(g,W,x,sp,.63,.86,-90,90,11,[D],.03); ring(g,W,x,sp,.86,1.20,-77,77,11,[C],.13); ring(g,W,x,sp,1.20,1.33,-62,62,9,[C],.22)
        for s in(-1,1): bump(g,W,*sorted((x+s*.63,x+s*.90)),12.15,sp,.03,C)
        if lite: poly(g,W,shape(o),.3,'pane'); bump(g,W,x-.95,x+.95,11.5,12.1,.40,D); continue
        sash(g,W,o,y=.34,cols=4,rows=(4,4),mat='blackmetal',f=.05,pane='pane'); ring(g,W,x,sp,.70,.80,-88,88,17,['timber',None],.05,edge=False)
        bump(g,W,x-.98,x+.98,12.03,12.15,.46,D); bump(g,W,x-.95,x+.95,11.50,11.62,.40,D); bump(g,W,x-.80,x+.80,11.36,11.50,.24,D); [bump(g,W,x+u-.05,x+u+.05,11.62,12.03,.42,D) for u in np.linspace(-.88,.88,8)]; bump(g,W,x-.94,x+.94,11.62,12.03,.34,'timber')
    for i in range(5):
        x=m+2.37*(i-2); bump(g,W,x-.30,x+.30,11.92,14.42,.05,C); lite or moved(g,W,shaft,x,-.20,12.08,14.44,.175)
    for s in(-1,1): bump(g,W,*sorted((m+s*(4.74+.30),m+s*(4.74+.62))),14.30,14.46,.16,C)
    cornice(g,W,0,w,17.2,19.0,.53,B,lite)
    # the halls behind
    Z=[(1.2,4.6),(6.5,9.2),(11.5,14.2)]; L=yb-yf-1.2
    for s in(-1,1):
        Q=frame_y((s*hx,yf+1.2 if s>0 else yb),(s,0)); X=[x for k in range(8) for x in(2.4+4.9*k,3.75+4.9*k)]
        for (a,b),(z0,z1) in zip(Z,((low,5.6),(5.6,10.4),(10.4,16.35))):
            O=[hole(x,a,.82,b) for x in X]; wall(g,Q,0,L,z0,z1,O,G); [poly(g,Q,shape(o),.2,'glass') if lite else sash(g,Q,o,cols=2,rows=(2,2),mat='blackmetal',fan=False,f=.05) for o in O]
        bump(g,Q,0,L,16.35,16.6,.06,D)
    Q=frame_y((hx,yb),(0,1)); wall(g,Q,0,2*hx,low,16.35,(),G); bump(g,Q,0,2*hx,16.35,16.6,.06,D); bump(g,Q,0,3.4,low,16.9,3.0,'facade_glass'); bump(g,Q,24.,39.4,2.6,15.8,3.6,'panel'); [bump(g,Q,25.2+3.7*i,26.9+3.7*i,4.2,15.2,3.66,c) for i,c in enumerate(('navy','navy','maroon','navy'))]
    g.add(np.array([(-hx,yf,16.42),(hx,yf,16.42),(hx,yb,16.42),(-hx,yb,16.42)]),[[0,1,2,3]],None,I['roof_grey'],.5)
    H.ashlar(g,np.eye(4),-26.6,26.6,yf+3.2,yb-3,16.3,19.0,'concrete','roof_grey'); H.ashlar(g,np.eye(4),mc-w/2,mc+w/2,yf-1.2,yf+6,17.,18.7,B,'roof_grey'); H.ashlar(g,np.eye(4),mc-mh,mc+mh,yf-.9,yf+6,16.2,17.05,B,'roof_grey')
    H.ashlar(g,np.eye(4),-14,8,2,14,19.0,21.3,'facade_glass','steel'); H.ashlar(g,np.eye(4),14,20,4,10,19.0,21.5,'concrete','roof_grey')
    if not lite: [box(g,(x,yf+5.6,18.45),(.05,.05,.8),0,I['steel']) for x in np.arange(-26,26.1,1.5)]; [box(g,(0,yf+5.6,z),(52,.04,.04),0,I['steel']) for z in(18.45,18.85)]
    # stone porch
    N=g if lite else S.g('porch'); pw,pf,pd=17.8,-26.2,1.05; W=frame_y((px-pw/2,pf),(0,-1)); c=pw/2; sp,r=3.46,1.40; pit=4.73; pb=yf-1.45
    def order(W,x,depth):
        """moulded surround of one arch and the column on either side"""
        for a,b,p,m_ in((1.40,1.62,.03,C),(1.62,1.84,.12,C),(1.84,2.04,.04,D),(2.04,2.26,.17,C),(2.26,2.36,.27,C)): ring(N,W,x,sp,a,b,-90,90,11 if b<2 else 13,[m_],p)
        if lite: return
        ring(N,W,x,sp,1.88,1.99,-88,88,41,['timber',None],.075,edge=False); ring(N,W,x,sp,1.95,2.03,-87,87,57,[C,None],.085,edge=False)
        for s in(-1,1):
            moved(N,W,shaft,x+s*1.70,-.17,fl+.36,sp+.04,.235,joints=4); bump(N,W,*sorted((x+s*1.40,x+s*1.98)),fl,sp,.03,C); bump(N,W,*sorted((x+s*2.06,x+s*2.34)),sp-.16,sp+.04,.24,C); bump(N,W,*sorted((x+s*2.10,x+s*2.30)),sp-.34,sp-.16,.13,D)
    O=[hole(c+pit*k,fl,2*r,sp+r,r) for k in(-1,0,1)]; wall(N,W,0,pw,low,7.5,O,G,pd); [order(W,o['x'],pd) for o in O]
    for x in(c-pit-r-.55,c-pit/2,c+pit/2,c+pit+r+.55): bump(N,W,x-.98 if abs(x-c)<4 else x-.62,x+.98 if abs(x-c)<4 else x+.62,fl-.05,fl+.36,.42,C)
    inn=W@T((pw,pd,0),rz=np.pi); wall(N,inn,pd,pw-pd,fl,6.7,[hole(pw-o['x'],fl,2*r,sp+r,r) for o in O],G,0.)
    bands=[(W,0,pw)]; dp=pb-pf
    for s in(-1,1):
        Q=frame_y((px+s*pw/2,pf if s>0 else pb),(s,0)); q=hole(dp/2+(.35 if s>0 else -.35),fl,2*r,sp+r,r); wall(N,Q,0,dp,low,7.5,[q],G,pd); order(Q,q['x'],pd); bands.append((Q,0,dp)); I2=Q@T((dp,pd,0),rz=np.pi); a,b=(0,dp-pd) if s>0 else (pd,dp); wall(N,I2,a,b,fl,6.7,[hole(dp-q['x'],fl,2*r,sp+r,r)],G,0.)
        [bump(N,Q,q['x']+u-.6,q['x']+u+.6,fl-.05,fl+.36,.42,C) for u in(-1.75,1.75)]
    for Q,a,b in bands:
        bump(N,Q,a-.0,b+.0,7.44,7.52,.05,C)
        if lite: bump(N,Q,a,b,7.52,7.95,.20,D)
        else: arcading(N,Q,a,b,7.30,8.02,.66,.24,D,duty=.66)
        bump(N,Q,a-.10,b+.10,8.02,8.12,.30,D); bump(N,Q,a-.18,b+.18,8.12,8.30,.40,C); bump(N,Q,a-.24,b+.24,8.30,8.40,.48,C)
        wall(N,Q,a,b,7.5,8.1,(),G)
    x0,x1=px-pw/2,px+pw/2; N.add(np.array([(x0,pf,8.36),(x1,pf,8.36),(x1,pb,8.36),(x0,pb,8.36)]),[[0,1,2,3]],None,I['roof_grey'],.5); N.add(np.array([(x0+pd,pb,6.7),(x1-pd,pb,6.7),(x1-pd,pf+pd,6.7),(x0+pd,pf+pd,6.7)]),[[0,1,2,3]],None,I['stucco'],.5)
    H.ashlar(N,np.eye(4),x0-.05,x1+.05,pf-.5,pb,low,fl,G,'slab')
    lite or lettering(N,W@T((0,-.42,0)),'서울시립미술관 SEOUL MUSEUM OF ART',.45,8.42,.42,'white')
    # steps between low blocks, and the kerbs that carry the ramp along the wings
    for i in range(4): H.ashlar(g,np.eye(4),px-7.4,px+7.6,pf-.5-.40*(4-i),pf-.4,low,fl-.165*(4-i)+.165,G,'slab')
    for a,b in((px-10.4,px-7.4),(px+7.6,px+10.8)): H.ashlar(g,np.eye(4),a,b,pf-1.95,pf+.2,low,.92,G,'granite')
    for a,b in((px+10.8,24.5),(-22.5,px-10.4)): H.ashlar(g,np.eye(4),a,b,yf-3.4,yf-3.0,low,.62,G,'granite'); H.ashlar(g,np.eye(4),a,b,yf-3.0,yf,low,.16,G,'slab')
    if not lite:
        V=np.array([(-24.5,yf-2.7,.35),(-11.6,yf-2.7,.35),(-11.6,yf-.6,1.15),(-24.5,yf-.6,1.15)]); g.add(V,[[0,1,2,3]],None,I['pane'],.4); [box(g,(x,yf-1.65,.77),(.05,2.3,.07),0,I['steel'],T=T((x,yf-1.65,.77),rx=.36)@T((-x,-yf+1.65,-.77))) for x in np.linspace(-24.5,-11.6,9)]
        box(g,(px+12.2,pf+.4,.38),(1.5,.7,.75),0,I['steel']); box(g,(px+12.2,pf+.3,.80),(1.5,.8,.10),0,I['white'],T=None)
    return S
def courthouse_(): return courthouse(True),courthouse(),[pt('archivolt',.7,-26.5,5.6),pt('corbeltable',4.8,-26.5,7.7),pt('colonnette',.1,-20.6,13.4),pt('corbeltable',-17,-19.1,15.9),pt('sash',9.6,-19.0,12.4)]
def urn(r=.085,h=.62): return [(r*.95,0),(r*.95,h*.10),(r*.62,h*.16),(r*1.12,h*.36),(r*1.05,h*.48),(r*.55,h*.74),(r*.52,h*.82),(r*.95,h*.88),(r*.95,h)]
def rail(g,W,x0,x1,z,h,y,lite,step=.30,mat='granite'):
    """stone balustrade between two piers: kerb, turned balusters, hand rail; y is its centre line"""
    bump(g,W,x0,x1,z,z+.10,.26,mat,y+.13); bump(g,W,x0,x1,z+h-.13,z+h,.30,mat,y+.15); quad(g,W,(x0,y+.15,z+h),(x1,y+.15,z+h),(x1,y+.15,z+h-.13),(x0,y+.15,z+h-.13),mat); k=max(2,int((x1-x0)/step))
    if lite: bump(g,W,x0+.08,x1-.08,z+.1,z+h-.13,.05,mat,y); return
    for i in range(k): moved(g,W,lathe,urn(.088,h-.23),7,I[mat],c=(x0+(x1-x0)*(i+.5)/k,y,z+.10),smooth=True,cap=False)
def veranda_house(lite=False):
    """two-storey brick house of 1901 ringed on three sides by arcades with stone balustrades, under one broad hipped roof with a dormer. eight bays deep, as the scale model shown inside the house has them"""
    S=H.Scene(); g=S.g('b'); R,K,G='brickred','greybrick','granite'; x1=11.55; y0,y1=-11.85,11.85; fl=1.36; f2=5.72; ev=9.66; t=.56; dep=2.75; low=-1.4
    rowz=[(fl,.92,2.42,4.02,4.86),(f2,.78,6.62,7.84,8.68)]   # floor, balustrade height, top of the grey foot, springing, crown
    def arcade(W,L,X,hide=()):
        """wall of piers at X (centres), both storeys"""
        p=.35; bump(g,W,0,L,low,1.0,.0,R); bump(g,W,0,L,1.0,fl-.02,.07,G); 
        for x in X:
            a,b=max(0,x-p-.04),min(L,x+p+.04); bump(g,W,a,b,low,1.0,.04,K)
        for a,b in zip(X[:-1],X[1:]): c=(a+b)/2; lite or poly(g,W,[(c-.28,.38),(c+.28,.38),(c+.28,.72),(c-.28,.72)],-.012,'dark'); lite or bump(g,W,c-.34,c+.34,.30,.38,.03,G)
        for k,(z,h,ft,sp,cr) in enumerate(rowz):
            top=5.3 if k==0 else ev; O=[]
            for a,b in zip(X[:-1],X[1:]):
                c,w=(a+b)/2,b-a-2*p
                if c in hide and k==0: O.append(hole(c,z,w,top-.3,0)); continue
                O.append(hole(c,z,w,cr,cr-sp))
            wall(g,W,0,L,z-.02,top,O,R,t)
            for o in O:
                if o['r']<=0: continue
                w,r=o['w'],o['r']; q=(w*w/4+r*r)/(2*r); a_=np.degrees(np.arcsin(w/2/q)); ring(g,W,o['x'],cr-q,q,q+.30,-a_,a_,17 if not lite else 7,[R],.045); lite or ring(g,W,o['x'],cr-q,q+.30,q+.37,-a_,a_,1,[K],.075)
                rail(g,W,o['x']-w/2,o['x']+w/2,z,h,.20,lite)
            for x in X:
                a,b=max(-.0,x-p),min(L,x+p); bump(g,W,a-.02,b+.02,z-.02,ft,.035,K); bump(g,W,a-.05,b+.05,ft-.10,ft,.06,K)
                for u,v,q in((sp-.20,sp-.12,.03),(sp-.12,sp-.02,.07),(sp-.02,sp+.05,.045)): bump(g,W,a-q*.6,b+q*.6,u,v,q,K)
        z=5.3; bump(g,W,0,L,z,z+.06,.05,R); lite or dentil(g,W,0,L,z+.06,.10,.10,.17,K,.06); lite and bump(g,W,0,L,z+.06,z+.22,.08,K); bump(g,W,-.05,L+.05,z+.22,z+.40,.14,G)
    # inner faces of the arcade walls and the piers seen from behind
    def back(W,L,X):
        Q=W@T((L,t,0),rz=np.pi)
        for k,(z,h,ft,sp,cr) in enumerate(rowz): wall(g,Q,t,L-t,z,(5.2 if k==0 else ev-.1),[hole(L-(a+b)/2,z,b-a-.7,cr,cr-sp) for a,b in zip(X[:-1],X[1:]) if min(L-t,L-(a+b)/2+(b-a-.7)/2)-(L-(a+b)/2)>.5 or 1],R,0.)
    L=2*x1; Xf=[.35,3.35,6.42,9.45,13.65,16.68,19.75,L-.35]; W=frame_y((-x1,y0),(0,-1)); arcade(W,L,Xf,hide=(11.55,)); 
    D=y1-y0; n=8; Xs=[.35+(D-.70)*i/n for i in range(n+1)]
    sides=[(W,L,Xf)]
    for s in(-1,1): Q=frame_y((s*x1,y0 if s>0 else y1),(s,0)); arcade(Q,D,Xs); sides.append((Q,D,Xs))
    # core with its windows and the veranda floors
    a,b,c=x1-dep,y0+dep,y1
    for (Q,l,wx,dr) in((frame_y((-a,b),(0,-1)),2*a,[x-dep for x in(4.9,7.9,15.2,18.2)],a),(frame_y((a,b),(1,0)),c-b,[1.6,4.7,7.8,10.9,14.0],None),(frame_y((-a,c),(-1,0)),c-b,[2.2,5.3,8.4,11.5,14.6],None)):
        for k,z in enumerate((fl,f2)):
            O=[hole(x,z+.75,1.02,z+2.86) for x in wx]; d=[] if dr is None else [hole(dr,z+.02,1.9 if k==0 else 1.02,z+2.9)]; wall(g,Q,0,l,z-.1,z+4.1,O+d,R,.2)
            for o in O: (poly(g,Q,shape(o),.15,'glass') if lite else sash(g,Q,o,.16,cols=3,rows=(2,2),mat='timber',fan=False)); lite or bump(g,Q,o['x']-.62,o['x']+.62,o['s']-.1,o['s'],.07,G); lite or bump(g,Q,o['x']-.60,o['x']+.60,o['t'],o['t']+.12,.03,K)
            for o in d:
                poly(g,Q,shape(o),.14,'timber'); w=o['w']; lite or [bump(g,Q,o['x']+e*w/4-w*.20,o['x']+e*w/4+w*.20,p,q,.03,'timber',.14) for e in(-1,1) for p,q in((z+.2,z+1.0),(z+1.15,z+2.6))]; lite or strip(g,Q,o['x'],z,z+2.9,.05,.05,'dark',.14)
            bump(g,Q,0,l,z+3.35,z+3.5,.05,K)
    for z,m in((fl,'slab'),(f2,'slab')):
        for x0,xx,yy0,yy1 in((-x1+.05,x1-.05,y0+.05,b),(-x1+.05,-a,b,c),(a,x1-.05,b,c)): g.add(np.array([(x0,yy0,z),(xx,yy0,z),(xx,yy1,z),(x0,yy1,z)]),[[0,1,2,3]],None,I[m],.5)
    for z in(5.25,ev-.12):
        for x0,xx,yy0,yy1 in((-x1+t,x1-t,y0+t,b),(-x1+t,-a,b,c),(a,x1-t,b,c)): g.add(np.array([(x0,yy1,z),(xx,yy1,z),(xx,yy0,z),(x0,yy0,z)]),[[0,1,2,3]],None,I['plaster'],.5); lite or box(g,((x0+xx)/2,yy0+.06,z-.08),(xx-x0,.10,.14),0,I['plaster'])
    lite or [back(*q) for q in sides]
    # north side
    Q=frame_y((x1,y1),(0,1)); X=(2.2,5.4,8.6,11.8,15.,18.2,20.8); O=[hole(x,z,1.02,z+2.1) for z in(2.1,6.5) for x in X]; wall(g,Q,0,L,low,5.4,O[:7],R); wall(g,Q,0,L,5.4,ev,O[7:],R); bump(g,Q,0,L,5.3,5.6,.06,K); bump(g,Q,0,L,1.0,fl-.02,.07,G)
    for o in O: poly(g,Q,shape(o),.2,'glass') if lite else sash(g,Q,o,cols=3,rows=(2,2),mat='timber',fan=False); lite or bump(g,Q,o['x']-.60,o['x']+.60,o['t'],o['t']+.12,.03,K)
    # roof
    hip(g,-x1,x1,y0,y1,ev,4.4,.98,'slate','timber','steel',lip=.24); 
    for x,y in((-7.4,.5),): H.ashlar(g,np.eye(4),x-.42,x+.42,y-.42,y+.42,10.5,13.7,R,'dark'); H.ashlar(g,np.eye(4),x-.50,x+.50,y-.50,y+.50,13.35,13.55,R,R); H.ashlar(g,np.eye(4),x-.46,x+.46,y-.46,y+.46,13.7,13.82,K,'dark')
    dy=y0+1.3; m=.86; box(g,(0,dy+3.,11.4),(2*m,6.,1.9),0,I['steel']); Q=frame_y((-m,dy),(0,-1)); o=hole(m,10.78,1.06,12.22); poly(g,Q,shape(o),-.03,'pane'); lite or sash(g,Q@T((0,-.26,0)),o,cols=3,rows=(2,2),mat='timber',fan=False,pane='pane'); lite or [bump(g,Q,x-.05,x+.05,10.5,12.35,.05,'timber') for x in(.05,2*m-.05)]
    e,f,z,h=m+.36,dy-.62,12.36,.52; V=np.array([(-e,f,z+.12),(e,f,z+.12),(e,dy+6.4,z+.12),(-e,dy+6.4,z+.12),(0,f+.95,z+.12+h),(0,dy+6.4,z+.12+h)]); g.add(V,[[0,1,4],[1,2,5,4],[3,0,4,5]],None,I['slate'],.5); box(g,(0,(f+dy+6.4)/2,z+.06),(2*e,dy+6.4-f,.12),0,I['blackmetal'])
    # porch over the front steps
    N=g if lite else S.g('porch'); pw,pf=4.30,y0-1.55; W=frame_y((-pw/2,pf),(0,-1)); o=hole(pw/2,fl,2.72,4.86,.92); dp=y0-pf
    def pier(W_,L,X,O):
        bump(N,W_,0,L,low,fl,.05,G); wall(N,W_,0,L,fl,5.3,O,K,.62)
        for a_,b_ in X:
            bump(N,W_,a_,b_,2.42,3.92,.02,R); bump(N,W_,a_-.02,b_+.02,2.30,2.42,.06,K)
            for u,v,q in((3.86,3.94,.04),(3.94,4.05,.08),(4.05,4.12,.05)): bump(N,W_,a_-q*.6,b_+q*.6,u,v,q,K)
        bump(N,W_,0,L,5.3,5.36,.05,K); lite or dentil(N,W_,0,L,5.36,.10,.10,.17,K,.06); bump(N,W_,-.06,L+.06,5.52,5.76,.16,G)
        w,r=2.72,.92
        for p in O:
            if p['w']>2: q=(w*w/4+r*r)/(2*r); a_=np.degrees(np.arcsin(w/2/q)); ring(N,W_,p['x'],4.86-q,q,q+.30,-a_,a_,17,[R],.05); ring(N,W_,p['x'],4.86-q,q+.30,q+.38,-a_,a_,1,[K],.08)
    pier(W,pw,[(0,.79),(pw-.79,pw)],[o])
    for s in(-1,1): Q=frame_y((s*pw/2,pf if s>0 else y0),(s,0)); pier(Q,dp,[(0,.62) if s>0 else (dp-.62,dp)],[hole(dp/2+(.18 if s>0 else -.18),2.6,.42,4.6,.21)]); poly(N,Q,shape(hole(dp/2+(.18 if s>0 else -.18),2.6,.42,4.6,.21)),.2,K)
    N.add(np.array([(-pw/2,pf,5.74),(pw/2,pf,5.74),(pw/2,y0+.3,5.74),(-pw/2,y0+.3,5.74)]),[[0,1,2,3]],None,I['slab'],.5); N.add(np.array([(-pw/2+.6,y0+t,5.2),(pw/2-.6,y0+t,5.2),(pw/2-.6,pf+.62,5.2),(-pw/2+.6,pf+.62,5.2)]),[[0,1,2,3]],None,I['plaster'],.5)
    for x,y in((-pw/2+.42,pf+.40),(pw/2-.42,pf+.40),(-pw/2+.42,y0-.02),(pw/2-.42,y0-.02)):
        for z0_,z1_,q,m in((5.74,6.0,.42,K),(6.0,7.0,.36,K),(7.0,7.08,.40,G),(7.08,7.24,.48,G)): H.ashlar(N,np.eye(4),x-q,x+q,y-q if y<y0-.1 else y-.1,y+q,z0_,z1_,m,G)
    rail(N,W,.78,pw-.78,5.80,1.05,.40,lite); [rail(N,frame_y((s*pw/2,pf if s>0 else y0),(s,0)),*((.78,dp-.1) if s>0 else (.1,dp-.78)),5.80,1.05,.42,lite) for s in(-1,1)]
    N.add(np.array([(-pw/2,pf,fl),(pw/2,pf,fl),(pw/2,y0+.1,fl),(-pw/2,y0+.1,fl)]),[[0,1,2,3]],None,I['slab'],.5)
    for i in range(7): H.ashlar(N,np.eye(4),-1.62,1.62,pf-.34*(7-i),pf+.1,low,fl-.195*(6-i)-.19,G,'slab')
    for s in(-1,1): a_,b_=sorted((s*1.62,s*2.15)); H.ashlar(N,np.eye(4),a_,b_,pf-1.0,pf,low,fl-.10,G,G); H.ashlar(N,np.eye(4),a_,b_,pf-2.3,pf-1.0,low,.45,G,G)
    Q=W@T((0,1.2,0)); bump(N,Q,pw/2-.62,pw/2+.62,4.18,4.62,.06,'gold'); bump(N,Q,pw/2-.57,pw/2+.57,4.22,4.58,.075,'signbg')
    if not lite:
        for x,y in((-x1+.2,y0-.10),(2.95,y0-.10),(x1-.2,y0-.10)): lathe(g,[(.055,0),(.055,ev)],8,I['steel'],c=(x,y,0),cap=False); box(g,(x,y-.35,ev-.02),(.13,.8,.10),0,I['steel'])
        for s in(-1,1): lathe(g,[(.16,0),(.42,.18),(.52,.42),(.55,.50),(.50,.50),(.46,.42)],12,I['timber'],c=(s*2.9,pf-1.9,0)); lathe(g,[(.46,.46),(.34,.66),(.1,.76)],10,I['bloomy'],c=(s*2.9,pf-1.9,0))
    return S
def veranda_house_(): return veranda_house(True),veranda_house(),[pt('arcade',6.9,-12.0,8.9),pt('balustrade',6.9,-12.0,2.1),pt('porch',0,-13.6,5.0),pt('dentil',9,-12.1,5.5)]
def panel(g,W,P,holes,y,mat,deep=.03):
    """flat board of outline P cut by holes, with the thickness of the cuts shown"""
    P=np.asarray(P,float); P=P if area(P)>0 else P[::-1]; Q=[np.asarray(h,float) for h in holes]; t,A=tri(P,[h[::-1] if area(h)>0 else h for h in Q]); up=lambda t:t if np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]])>0 else t[::-1]
    V=np.c_[A[:,0],np.full(len(A),y),A[:,1]]; F=[up(x) for x in t]; g.add(V@W[:3,:3].T+W[:3,3],[[int(i) for i in f] for f in F],[[tuple(A[int(i)]) for i in f] for f in F],I[mat],.5)
    for h in Q:
        h=h if area(h)>0 else h[::-1]
        for a,b in zip(h,np.roll(h,-1,0)): np.hypot(*(b-a))>1e-4 and quad(g,W,(a[0],y,a[1]),(b[0],y,b[1]),(b[0],y+deep,b[1]),(a[0],y+deep,a[1]),mat)
def cusped(x,z0,w,z1): r=w*.62; return shape(hole(x,z0,w,z1,r,True))
def lancet(g,W,o,y=.16,door=False,lite=False,lights=3):
    """pointed window in white timber: two sashes of cusped lights under a traceried head, or a panelled double door under the same head"""
    q=shape(o); x,w,s,t,r=o['x'],o['w'],o['s'],o['t'],o['r']; sp=t-r; poly(g,W,q,y+.05,'glass')
    if lite: strip(g,W,x,sp-.05,sp+.05,w,.05,'white',y); door and poly(g,W,[(x-w/2,s),(x+w/2,s),(x+w/2,sp),(x-w/2,sp)],y-.01,'white'); return
    f=.085; k=np.array([x,(s+t)/2]); inn=(q-k)*[1-2*f/w,1-2*f/(t-s)]+k
    for i in range(len(q)):
        a,b,c,d=q[i],q[(i+1)%len(q)],inn[(i+1)%len(q)],inn[i]
        if np.linalg.norm(b-a)>1e-4: quad(g,W,(a[0],y-.07,a[1]),(b[0],y-.07,b[1]),(c[0],y-.07,c[1]),(d[0],y-.07,d[1]),'white'); quad(g,W,(d[0],y-.07,d[1]),(c[0],y-.07,c[1]),(c[0],y,c[1]),(d[0],y,d[1]),'white')
    W_=w-2*f; H=shape(hole(x,sp+.04,W_,t-f*1.6,max(.1,t-f*1.6-sp-.04),True)); hh=t-sp; u=W_/5; holes=[cusped(x+u*i*1.02,sp+.12,u*.62,sp+.12+hh*(.66 if i==0 else .54 if abs(i)==1 else .22)) for i in range(-2,3)]; panel(g,W,H,[h for h in holes if h[:,1].max()<t-f*2.2],y-.01,'white',.05); strip(g,W,x,sp-.06,sp+.06,w,.08,'white',y)
    if door:
        for e in(-1,1):
            c=x+e*W_/4; bump(g,W,c-W_/4+.01,c+W_/4-.01,s,sp-.05,.03,'white',y)
            for a,b in((.10,.42),(.50,.86),(.90,.97)): [bump(g,W,c+d*W_/8-W_*.095,c+d*W_/8+W_*.095,s+(sp-s)*a,s+(sp-s)*b,.02,'edgewhite',y-.03) for d in(-1,1)]
        strip(g,W,x,s,sp,.03,.02,'dark',y-.03); return
    mid=s+(sp-s)*.48; l=W_/lights
    for a,b,d in((s+f*.8,mid,.0),(mid,sp-.05,.025)): panel(g,W,[(x-W_/2,a),(x+W_/2,a),(x+W_/2,b),(x-W_/2,b)],[cusped(x+l*(i-(lights-1)/2),a+.09,l*.74,b-.10) for i in range(lights)],y-.02-d,'white',.05+d)
def hood(g,W,o,mat,n=17,p=.05,w0=.0,w1=.26,lite=False):
    """bricks following a pointed opening"""
    a,b=(shape(dict(o,w=o['w']+2*w,t=o['t']+w*1.25,r=o['r']+w*1.25)) for w in(w0,w1)); a,b=a[2:],b[2:]
    for i in range(len(a)-1): quad(g,W,(a[i][0],-p,a[i][1]),(b[i][0],-p,b[i][1]),(b[i+1][0],-p,b[i+1][1]),(a[i+1][0],-p,a[i+1][1]),mat,.35+.3*(i%2)); quad(g,W,(b[i][0],-p,b[i][1]),(b[i][0],0,b[i][1]),(b[i+1][0],0,b[i+1][1]),(b[i+1][0],-p,b[i+1][1]),mat)
def buttress(g,W,x,z,w=.72,p=.46,mat='greybrick'):
    """grey brick buttress with a sloping stone cap"""
    bump(g,W,x-w/2,x+w/2,-1.4,z,p,mat); a,b=w/2+.05,p+.06
    quad(g,W,(x-a,-b,z),(x+a,-b,z),(x+a,-.02,z+.52),(x-a,-.02,z+.52),'stone'); bump(g,W,x-a,x+a,z-.10,z,b,'stone'); [quad(g,W,*(((x+s*a,-b,z),(x+s*a,0,z),(x+s*a,-.02,z+.52),(x+s*a,-.02,z+.52))[::s]),'stone') for s in(-1,1)]
def chapel(lite=False):
    """red brick gothic chapel of 1897: a gabled nave and transepts, low aisles filling the corners, pointed windows with white tracery and a square bell tower"""
    S=H.Scene(); g=S.g('b'); R,K,G='brickred','greybrick','granite'; low=-1.4; ux0,ux1=-13.,12.3; v0,v1=-10.75,11.3; vr=.6; hn=6.15; zr,zb,ze=10.9,6.0,5.1; n=2 if lite else 1
    def opening(W,o,door=False): lancet(g,W,o,door=door,lite=lite); lite or hood(g,W,o,R); door or bump(g,W,o['x']-o['w']/2-.10,o['x']+o['w']/2+.10,o['s']-.17,o['s'],.09,K)
    def round_(W,x,z,r):
        ring(g,W,x,z,r,r+.13,0,360,16,['white'],.05); lite or ring(g,W,x,z,r+.13,r+.33,0,360,28,[R],.07); a=np.radians(np.arange(0,360,30)); poly(g,W,np.c_[x+np.sin(a)*r,z+np.cos(a)*r],-.012,'glass')
        if not lite: h=np.radians(np.arange(6)*60+30); P=np.c_[x+np.sin(h)*r*.5,z+np.cos(h)*r*.5]; [bar2(W,P[i],P[(i+1)%6]) or bar2(W,P[i],np.array([x,z])+(P[i]-[x,z])*2) for i in range(6)]
    def bar2(W,a,b,w=.045,p=.045): d=(b-a)/np.hypot(*(b-a)); q=np.array([-d[1],d[0]])*w/2; poly(g,W,[a-q,b-q,b+q,a+q],-p,'white')
    def verge(W,P,z=0):
        """stepped brick under the slope of a gable and the dark board along its edge"""
        for a,b in zip(P[:-1],P[1:]):
            a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.hypot(*(b-a)); q=np.array([d[1],-d[0]]); q=q if q[1]<0 else -q
            for w0,w1,p,m in((.0,.16,.30,'blackmetal'),(.16,.30,.16,R),(.30,.42,.08,R)): f=[a+q*w0,b+q*w0,b+q*w1,a+q*w1]; poly(g,W,f,-p,m); e=[f[3],f[2]]; e=e if e[0][0]<e[1][0] else e[::-1]; quad(g,W,(e[0][0],0,e[0][1]),(e[1][0],0,e[1][1]),(e[1][0],-p,e[1][1]),(e[0][0],-p,e[0][1]),m)
            if not lite: L=np.hypot(*(b-a)); k=int(L/.24); [poly(g,W,[a+d*(L*(i+u)/k)+q*v for u,v in((.2,.42),(.7,.42),(.7,.52),(.2,.52))],-.06,R) for i in range(k)]
    def gable(W,P,O,round_at=None,band=None):
        """end wall of outline P (upper edge from left to right) with its openings"""
        P=np.array(P,float); L=P[-1][0]; zt=min(P[:,1].min(),5.05); wall(g,W,0,L,low,zt,O,R); poly(g,W,np.r_[[(0,zt),(L,zt)],P[::-1]],0,R); bump(g,W,0,L,low,.35,.10,G)
        if round_at: round_(W,*round_at)
        if band: x,z,w,h=band; q=[(x-w,z-h),(x-w*.45,z-h*.2),(x+w*.45,z-h*.2),(x+w,z-h)]; [poly(g,W,[a,b,(b[0],b[1]+.18),(a[0],a[1]+.18)],-.07,R) or quad(g,W,(a[0],0,a[1]),(b[0],0,b[1]),(b[0],-.07,b[1]),(a[0],-.07,a[1]),R) for a,b in zip(q[:-1],q[1:])]
        verge(W,P)
    # street front (+x): the nave gable with its shallow aisle beside it
    dv=v1-v0; W=frame_y((ux1,v0),(1,0)); V=lambda v:v-v0
    O=[hole(V(-4.75),1.2,.95,3.45,.60,True),hole(V(-2.3),1.0,1.2,3.95,.80,True),hole(V(vr),.95,1.45,4.85,1.0,True),hole(V(3.5),1.0,1.2,3.95,.80,True),hole(V(7.95),1.0,1.15,3.75,.76,True),hole(V(9.72),.30,1.25,3.85,.82,True)]
    top=[(0,ze),(V(vr-hn),zb),(V(vr),zr),(V(vr+hn),zb),(dv,ze)]; gable(W,top,O,(V(vr),6.3,.62),(V(vr),8.15,2.6,1.2)); [opening(W,o,i==5) for i,o in enumerate(O)]; buttress(g,W,V(6.55),3.35); buttress(g,W,dv-.37,3.35)
    # chancel end (-x)
    W=frame_y((ux0,v1),(-1,0)); O=[hole(x,1.6,1.2,4.5,.80,True) for x in(2.4,6.,16.,19.8)]; gable(W,[(dv-a,b) for a,b in top[::-1]],O,(v1-vr,6.3,.62),(v1-vr,8.15,2.6,1.2)); [opening(W,o) for o in O]
    # long sides: transept gable, then the aisle wall
    tu0,tu1,tz=ux0,-3.4,8.4; tc=(tu0+tu1)/2; th=(tu1-tu0)/2
    for s in(-1,1):
        vw=v0 if s<0 else v1; vt=vw+s*.32; N=(0,s); X=(lambda u:u-tu0) if s<0 else (lambda u:tu1-u); W=frame_y((tu0 if s<0 else tu1,vt),N); O=sorted([hole(X(tc),.95,1.62,4.85,1.06,True),hole(X(tc-2.75),1.0,1.25,3.95,.82,True),hole(X(tc+2.75),1.0,1.25,3.95,.82,True)],key=lambda o:o['x'])
        gable(W,[(0,ze-.1),(th,tz),(2*th,ze-.1)],O,None,(th,7.0,2.5,1.0)); [opening(W,o) for o in O]; buttress(g,W,X(tu1)+(-.36 if s<0 else .36),3.35); buttress(g,W,X(tu0)+(.36 if s<0 else -.36),3.35)
        for u,n_ in((tu0,(-1,0)),(tu1,(1,0))): Q=frame_y((u,(vt if s<0 else vw) if n_[0]>0 else (vw if s<0 else vt)),n_); wall(g,Q,0,.32,low,ze-.1,(),R)
        ue=8.1 if s<0 else ux1; W=frame_y((tu1 if s<0 else ue,vw),N); L=ue-tu1; Y=(lambda u:u-tu1) if s<0 else (lambda u:ue-u); us=[-.95,2.45,5.85] if s<0 else [-1.0,2.4,5.8,9.4]
        O=sorted([hole(Y(u),.30 if i==0 and s<0 else 1.0,1.12,3.45 if i==0 and s<0 else 3.85,.76,True) for i,u in enumerate(us)],key=lambda o:o['x']); wall(g,W,0,L,low,ze,O,R); [opening(W,o,o['s']<.5) for o in O]; bump(g,W,0,L,low,.35,.10,G); bump(g,W,0,L,ze-.30,ze-.02,.42,'edgewhite')
        # roofs of this side: aisle, nave slope, transept
        e=.55; sl=(zb-ze)/abs((vr+s*hn)-vw); quads=[((tu1-.2,vw+s*e,ze-e*sl),(ux1+.25,vw+s*e,ze-e*sl),(ux1+.25,vr+s*hn,zb),(tu1-.2,vr+s*hn,zb)),((ux0-.25,vr+s*hn,zb),(ux1+.25,vr+s*hn,zb),(ux1+.25,vr,zr),(ux0-.25,vr,zr))]
        for q in quads: q=q if s<0 else q[::-1]; P=np.array(q); L_=P[1][0]-P[0][0]; h=np.linalg.norm(P[2]-P[1]); g.add(P+[0,0,.10],[[0,1,2,3]],[[(0,0),(abs(L_),0),(abs(L_),h),(0,h)]],I['slate'],.5)
        k=(tz-ze+.1)/th; vi=vr+s*(zr-tz)*hn/(zr-zb)
        for d in(-1,1): u=tc+d*(th+.45); z=ze-.1-.45*k; zq=vr+s*(zr-max(z,zb))*hn/(zr-zb); P=np.array([(u,vt+s*.30,z),(tc,vt+s*.30,tz),(tc,vi,tz),(u,zq,z)]); P=P if np.cross(P[1]-P[0],P[2]-P[0])[2]>0 else P[::-1]; g.add(P+[0,0,.08],[[0,1,2,3]],None,I['slate'],.5)
        box(g,((tu1+ue)/2,vw+s*(e+.05),ze-e*sl+.02),(L,.16,.18),0,I['blackmetal']); lite or [lathe(g,[(.06,0),(.06,ze-.3)],8,I['blackmetal'],c=(u,vw+s*.13,0),cap=False) for u in((tu1+.35,4.15) if s<0 else (tu1+.35,4.1))]; box(g,(tc,vt-s*3,tz+.12),(.26,6.4,.16),0,I['blackmetal'])
    box(g,(0,vr,zr+.14),(ux1-ux0+.5,.30,.18),0,I['blackmetal'])
    for x,y,z0,z1,w in((-6.9,v0+3.0,6.5,11.6,.86),(ux1-1.2,vr+1.5,8.8,12.1,.80),(-6.9,v1-3.,6.5,11.4,.86)):
        H.ashlar(g,np.eye(4),x-w/2,x+w/2,y-w/2,y+w/2,z0,z1-.5,R,R)
        for a,b,p in((1.55,1.45,.05),(1.45,1.32,.10),(.55,.42,.06),(.42,.12,.14)): H.ashlar(g,np.eye(4),x-w/2-p,x+w/2+p,y-w/2-p,y+w/2+p,z1-a,z1-b,R,R)
        lathe(g,[(w*.55,z1-.12),(w*.42,z1+.08),(.02,z1+.16)],8,I[R],c=(x,y,0))
    # bell tower
    N=g if lite else S.g('tower'); ts=4.9; cx,cy=13.0-ts/2,-11.3+ts/2; z1,z2,z3=9.65,10.95,14.25
    for i,d in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
        d=np.array(d); a=np.array([cx,cy])+d*ts/2-np.array([-d[1],d[0]])*ts/2; W=frame_y(a,d); m=ts/2; O=[hole(m,.55,1.60,4.75,1.22,True)] if i<2 else []
        wall(N,W,0,ts,low,z1,O,R); bump(N,W,0,ts,low,.40,.10,G)
        if O:
            lancet(N,W,O[0],door=i==0,lite=lite); lite or hood(N,W,O[0],R,w1=.30); [buttress(N,W,x,3.1,.66,.52) for x in(.36,ts-.36)]
            for j in range(3 if i==0 else 0): H.ashlar(N,W,m-1.25-.28*j,m+1.25+.28*j,-.45-.34*j,.05,low,.52-.18*j,G,'slab')
        G_=N; ring(N,W,m,8.1,.66,.80,0,360,16,['white'],.06); lite or ring(N,W,m,8.1,.80,1.02,0,360,30,[R],.08); a_=np.radians(np.arange(0,360,30)); poly(N,W,np.c_[m+np.sin(a_)*.66,8.1+np.cos(a_)*.66],-.012,'glass')
        if not lite:
            h=np.radians(np.arange(6)*60+30); P=np.c_[m+np.sin(h)*.33,8.1+np.cos(h)*.33]
            for j in range(6):
                for p,q in((P[j],P[(j+1)%6]),(P[j],np.array([m,8.1])+(P[j]-[m,8.1])*2)): e=(q-p)/np.hypot(*(q-p)); o=np.array([-e[1],e[0]])*.024; poly(N,W,[p-o,q-o,q+o,p+o],-.05,'white')
        for z,p in((z1-.16,.07),(z1-.06,.12)):   # string course rising to a small gable
            q=[(-p,z),(m-.62,z),(m,z+.66),(m+.62,z),(ts+p,z)]
            for u,v in zip(q[:-1],q[1:]): poly(N,W,[u,v,(v[0],v[1]+.12),(u[0],u[1]+.12)],-p,R); quad(N,W,(u[0],0,u[1]),(v[0],0,v[1]),(v[0],-p,v[1]),(u[0],-p,u[1]),R)
        pr=.78; wall(N,W,0,pr,z1,z3+.35,(),R); wall(N,W,ts-pr,ts,z1,z3+.35,(),R); w=ts-2*pr; X=[pr+w*(j+.5)/4 for j in range(4)]; y=.16; A=[hole(x,z2,.50,13.25,.25) for x in X]; wall(N,W,pr,ts-pr,z1,z3,A,R,.22,y); [quad(N,W,*((((x,0,z1),(x,y,z1),(x,y,z3),(x,0,z3)))[::-1 if e<0 else 1]),R) for x,e in((pr,1),(ts-pr,-1))]
        for z,h,p in((10.30,.14,.02),(z2-.18,.16,.06)): bump(N,W,pr,ts-pr,z,z+h,p+.12,R,y)
        for o in A:
            poly(N,W,shape(o),y+.20,'dark'); lite or [quad(N,W,(o['x']-.24,y+.05,z),(o['x']+.24,y+.05,z),(o['x']+.24,y+.17,z+.10),(o['x']-.24,y+.17,z+.10),'timber') for z in np.arange(z2+.03,13.2,.125)]; lite or ring(N,W,o['x'],13.0,.25,.36,-90,90,9,[R],.03,y)
        bump(N,W,pr-.02,ts-pr+.02,12.28,12.44,.16,'timber',y); lite or [bump(N,W,X[0]-.35+j*.24,X[0]-.23+j*.24,13.72,13.95,.10,R,y) for j in range(int((w)/.24))]; bump(N,W,pr,ts-pr,13.95,z3,.14,R,y); bump(N,W,pr,ts-pr,z3,z3+.10,.22,'blackmetal',y); bump(N,W,0,pr,12.05,12.16,.05,R); bump(N,W,ts-pr,ts,12.05,12.16,.05,R)
        for x in(pr/2,ts-pr/2): poly(N,W,[(x-pr/2,z3+.35),(x+pr/2,z3+.35),(x,z3+.72)],0,R); bump(N,W,x-pr/2-.03,x+pr/2+.03,z3+.27,z3+.35,.05,R)
    N.add(np.array([(cx-ts/2,cy-ts/2,z3-.1),(cx+ts/2,cy-ts/2,z3-.1),(cx+ts/2,cy+ts/2,z3-.1),(cx-ts/2,cy+ts/2,z3-.1)]),[[0,1,2,3]],None,I['roof_grey'],.5)
    for a in(-1,1):
        for b in(-1,1): x,y=cx+a*(ts/2-.39),cy+b*(ts/2-.39); H.ashlar(N,np.eye(4),x-.38,x+.38,y-.38,y+.38,z3-.2,z3+.40,R,R); lathe(N,[(.36,z3+.38),(.20,z3+.72),(.20,z3+.78),(.11,z3+.86),(.17,z3+.98),(.14,z3+1.06),(.02,z3+1.28)],8,I['white'],c=(x,y,0))
    return S
def chapel_(): return chapel(True),chapel(),[pt('belltower',10.5,-11.5,12.6),pt('lancet',-8.2,-11.3,5.2),pt('tracery',2.45,-10.9,3.6),pt('buttress',8.5,-11.9,3.2)]
def legation_tower(lite=False):
    """white stuccoed watch tower of 1890: a tall base with arched doors, a plain middle and an open top storey of paired arched windows under a pediment on every side. the foot of the vanished main building still stands against it"""
    S=H.Scene(); g=S.g('b'); m,D='limewash','slatepaint'; z1,z2,z3,z4=5.10,9.08,12.76,14.30; b=2.02
    def cornice_(W,a,c,z,h,p,ends=.0):
        for u,v,q in((0,.35,p*.45),(.35,.6,p*.75),(.6,1.,p)): bump(g,W,a-q*ends,c+q*ends,z+h*u,z+h*v,q,m)
    def leaf(W,x,z0,w,zs,fan,two=False,y=.34):
        """panelled door under an arched head"""
        o=hole(x,z0,w,zs+w/2,w/2); poly(g,W,shape(o),y,D)
        if lite: return
        if fan: ring(g,W,x,zs+.02,.02,w/2-.07,-90,90,12,['glass'],.012,y); [quad(g,W,*[(x+np.sin(a)*r+np.cos(a)*e,y-.03,zs+.02+np.cos(a)*r-np.sin(a)*e) for r,e in((0,-.02),(0,.02),(w/2,.02),(w/2,-.02))],D) for a in np.radians((-60,-30,0,30,60))]
        else: [bump(g,W,x+s*w*.22-w*.15,x+s*w*.22+w*.15,zs+.02,zs+w*.30,.022,D,y) for s in(-1,1)]
        bump(g,W,x-w/2,x+w/2,zs-.06,zs+.03,.05,D,y); k=4 if two else 2; n=4 if fan else 3; h=(zs-z0-.16)/n
        for i in range(k):
            for j in range(n): c=x-w/2+w*(i+.5)/k; bump(g,W,c-w/k*.36,c+w/k*.36,z0+.10+h*j+.05,z0+.10+h*(j+1)-.05,.03,D,y)
        lathe(g,[(.035,0),(.045,.03),(.02,.06)],8,I['gold'],c=tuple((W@np.array([x+(-w*.40 if not two else .07),y-.09,z0+1.02,1]))[:3]))
    # base storey: south face with two doors, west face with one, the others plain
    x0,x1,y0,y1=-2.05,2.35,-2.42,3.45
    W=frame_y((x0,y0),(0,-1)); L=x1-x0; O=[hole(1.20,.05,1.02,3.55,.51),hole(3.10,.05,1.36,3.58,.68)]; wall(g,W,0,L,-1.2,z1-.2,O,m,.34); [leaf(W,o['x'],o['s'],o['w'],o['t']-o['r'],True,i==1) for i,o in enumerate(O)]
    bump(g,W,3.98,4.26,1.2,2.55,-.05,'plasterd') if not lite else None
    W=frame_y((x0,y1),(-1,0)); L=y1-y0; o=hole(y1+.45,.12,1.22,2.72,.61); wall(g,W,0,L,-1.2,z1-.2,[o],m,.22); poly(g,W,shape(o),.22,m); q=hole(o['x'],.12,1.0,2.58,.5); leaf(W,q['x'],q['s'],q['w'],q['t']-q['r'],False,False,.20); bump(g,W,o['x']-.72,o['x']+.72,.02,.12,.07,m); lite or ring(g,W,o['x'],2.11,.61,.70,-90,90,13,[m],.025)
    W=frame_y((x1,y0),(1,0)); wall(g,W,0,L,-1.2,z1-.2,(),m); W=frame_y((x1,y1),(0,1)); wall(g,W,0,x1-x0,-1.2,z1-.2,(),m)
    for p_,n_,l in(((x0,y0),(0,-1),x1-x0),((x1,y0),(1,0),y1-y0),((x1,y1),(0,1),x1-x0),((x0,y1),(-1,0),y1-y0)): W=frame_y(p_,n_); bump(g,W,-.10,l+.10,-1.2,-.04,.10,'granite'); bump(g,W,-.05,l+.05,-.04,.05,.05,'granite')
    W=frame_y((x0,y0),(0,-1)); cornice_(W,0,x1-x0,z1-.30,.30,.17,1); W=frame_y((x0,2.15),(-1,0)); cornice_(W,0,2.15-y0,z1-.30,.30,.17,1); W=frame_y((x1,y0),(1,0)); cornice_(W,0,y1-y0,z1-.30,.30,.17,1)
    g.add(np.array([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]),[[0,1,2,3]],None,I['roof_grey'],.5)
    # what is left of the walls that ran on from the tower: a parapet with capped piers, and a low stub
    for a,c,e,f,top in((x0,x0+.50,y1-.50,y1,6.22),(x1-.68,x1,y0,y0+.45,6.12)):
        H.ashlar(g,np.eye(4),a-.02,c+.02,e-.02,f+.02,0,top-.2,m,m); [H.ashlar(g,np.eye(4),a-v,c+v,e-v,f+v,top-.2+.2*u0,top-.2+.2*u1,m,m) for u0,u1,v in((0,.4,.06),(.4,1.,.13))]; H.ashlar(g,np.eye(4),a-.13,c+.13,e-.13,f+.13,z1-.22,z1,m,m)
    H.ashlar(g,np.eye(4),x0+.05,x0+.35,b,y1-.5,z1-.1,5.92,m,m); H.ashlar(g,np.eye(4),x0-.03,x0+.43,b,y1-.5,5.92,6.08,m,m); H.ashlar(g,np.eye(4),x1,3.02,-1.9,-1.45,-1.2,3.2,m,m); H.ashlar(g,np.eye(4),x1,3.07,-1.95,-1.40,3.2,3.32,m,m)
    # middle and top storeys, the same on the four sides
    for i,d in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
        d=np.array(d); W=frame_y(d*b-np.array([-d[1],d[0]])*b,d); L=2*b
        wall(g,W,0,L,z1-.05,z2-.36,(),m); bump(g,W,-.03,L+.03,5.86,5.94,.03,m); bump(g,W,-.045,L+.045,8.13,z2-.36,.045,m); cornice_(W,0,L,z2-.36,.36,.20,1)
        A=[hole(b+s*.86,10.,1.0,11.86,.5) for s in(-1,1)]; wall(g,W,0,L,z2-.02,12.48,A,m,.20,.07)
        for o in A:
            if lite: poly(g,W,shape(o),.2,'glass')
            else: sash(g,W,o,.20,cols=2,rows=(2,1),mat='white',fan=True)
            bump(g,W,o['x']-.56,o['x']+.56,9.84,10.0,.11,m,.07); lite or bump(g,W,o['x']-.56,o['x']+.56,9.74,9.84,.06,m,.07); r_=((.50,.60,.03),(.60,.76,.09),(.76,.88,.13)) if not lite else ((.50,.88,.10),); [ring(g,W,o['x'],11.36,u,v,-90,90,16 if not lite else 8,[m],q,.07) for u,v,q in r_]
        for a,c in((0,.62),(b-.31,b+.31),(L-.62,L)):
            bump(g,W,a,c,z2-.02,11.12,.07,m,.07)
            for u,v,q in((z2-.02,z2+.12,.05),(10.98,11.05,.03),(11.12,11.22,.05),(11.22,11.36,.09),(11.36,11.48,.14)): bump(g,W,a-q,c+q,u,v,q+.07,m,.07)
        cornice_(W,0,L,12.48,.28,.24,1)
        T_=[(0,12.76),(L,12.76),(L,13.02),(b,14.02),(0,13.02)]; poly(g,W,T_,.0,m)
        for s in(-1,1):
            for u,v,q in((0,.10,.10),(.10,.22,.22)): P=[(b,14.02+u),(b+s*(b+.16),12.98+u),(b+s*(b+.16),12.98+v),(b,14.02+v)]; P=P if s<0 else P[::-1]; poly(g,W,P,-q,m); quad(g,W,*[(P[k][0],-q if k_<2 else 0,P[k][1]) for k,k_ in((0,0),(1,1),(1,2),(0,3))] if s<0 else [(P[k][0],-q if k_<2 else 0,P[k][1]) for k,k_ in((2,0),(3,1),(3,2),(2,3))],m); quad(g,W,(b+s*(b+.16),-q,12.98+v),(b,-q,14.02+v),(b,.1,14.02+v),(b+s*(b+.16),.1,12.98+v),m) if s>0 else quad(g,W,(b,-q,14.02+v),(b+s*(b+.16),-q,12.98+v),(b+s*(b+.16),.1,12.98+v),(b,.1,14.02+v),m)
            lite or [bump(g,W,b+s*(.12+1.62*t_)-.045,b+s*(.12+1.62*t_)+.045,13.88-.86*t_,13.96-.86*t_,.07,m) for t_ in np.linspace(0,1,12)]
        if not lite: ring(g,W,b,13.28,0.,.10,0,360,12,[m],.03); ring(g,W,b,13.28,.10,.16,0,360,16,[m],.015); ring(g,W,b,13.28,.16,.24,0,360,18,[m],.05)
        bump(g,W,.5,L-.5,13.0,z4-.14,-.30,m); bump(g,W,.5,L-.5,z4-.14,z4,-.22,m)
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=sx*(b-.31),sy*(b-.31); H.ashlar(g,np.eye(4),x-.31,x+.31,y-.31,y+.31,12.8,14.36,m,m); H.ashlar(g,np.eye(4),x-.36,x+.36,y-.36,y+.36,14.36,14.42,m,m); H.ashlar(g,np.eye(4),x-.42,x+.42,y-.42,y+.42,14.42,14.54,m,m); lathe(g,[(.56,14.54),(.10,14.74),(.09,14.80),(.02,14.84)],4,I[m],c=(x,y,0),rot=np.pi/4,smooth=False)
    g.add(np.array([(-b,-b,13.5),(b,-b,13.5),(b,b,13.5),(-b,b,13.5)]),[[0,1,2,3]],None,I['roof_grey'],.5)
    return S
def legation_tower_(): return legation_tower(True),legation_tower(),[pt('pediment',0,-2.3,13.4),pt('archivolt',.86,-2.2,12.0),pt('stringcourse',0,-2.6,5.0)]
GLYPH.update({'배':[[(.06,.92),(.06,.22),(.42,.22),(.42,.92)],[(.06,.58),(.42,.58)],[(.62,1),(.62,0)],[(.90,1),(.90,0)],[(.62,.54),(.90,.54)]],'재':[[(.04,.88),(.48,.88)],[(.28,.88),(.02,.24)],[(.24,.62),(.48,.24)],[(.64,1),(.64,0)],[(.90,1),(.90,0)],[(.64,.54),(.90,.54)]],'학':[[(.18,1),(.46,1)],[(.04,.86),(.58,.86)],[(.31,.78),(.16,.66),(.31,.52),(.46,.66),(.31,.78)],[(.80,1),(.80,.42)],[(.80,.70),(1.,.70)],[(.16,.34),(.82,.34),(.82,0)]],
 '당':[[(.56,.94),(.10,.94),(.10,.52),(.58,.52)],[(.80,1),(.80,.42)],[(.80,.70),(1.,.70)],[(.5,.36),(.26,.28),(.20,.18),(.28,.06),(.5,0),(.72,.06),(.80,.18),(.74,.28),(.5,.36)]],'역':[[(.30,.94),(.10,.84),(.06,.68),(.14,.54),(.30,.48),(.46,.54),(.54,.68),(.48,.84),(.30,.94)],[(.82,1),(.82,.42)],[(.55,.80),(.82,.80)],[(.55,.60),(.82,.60)],[(.16,.34),(.82,.34),(.82,0)]],'사':[[(.32,.95),(.26,.55),(.02,.12)],[(.29,.62),(.56,.16)],[(.78,1),(.78,0)],[(.78,.54),(1.,.54)]],
 '박':[[(.08,.96),(.08,.50),(.54,.50),(.54,.96)],[(.08,.74),(.54,.74)],[(.80,1),(.80,.42)],[(.80,.70),(1.,.70)],[(.16,.34),(.82,.34),(.82,0)]],'물':[[(.22,1),(.78,1),(.78,.70),(.22,.70),(.22,1)],[(.04,.56),(.96,.56)],[(.5,.56),(.5,.42)],[(.2,.36),(.8,.36),(.8,.19),(.2,.19),(.2,.0),(.84,.0)]],'신':[[(.32,.96),(.26,.66),(.02,.40)],[(.29,.72),(.56,.42)],[(.82,1),(.82,.30)],[(.20,.30),(.20,0),(.86,0)]],
 '아':[[(.30,.86),(.10,.74),(.04,.52),(.10,.30),(.30,.20),(.50,.30),(.56,.52),(.50,.74),(.30,.86)],[(.78,1),(.78,0)],[(.78,.54),(1.,.54)]],'기':[[(.06,.90),(.54,.90),(.46,.50),(.06,.12)],[(.84,1),(.84,0)]],'념':[[(.10,.96),(.10,.52),(.56,.52)],[(.82,1),(.82,.42)],[(.56,.84),(.82,.84)],[(.56,.66),(.82,.66)],[(.20,.34),(.82,.34),(.82,0),(.20,0),(.20,.34)]]})
def rake(g,W,P,mats,lite=False):
    """boards along the two slopes of a gable: mats = [(from, to, how far out, material)], measured down from the slope"""
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        a,b=np.array(a,float),np.array(b,float)
        for w0,w1,p,m in mats:
            f=[(a[0],a[1]-w0),(b[0],b[1]-w0),(b[0],b[1]-w1),(a[0],a[1]-w1)]; poly(g,W,f,-p,m); u,v=(f[3],f[2]) if f[3][0]<f[2][0] else (f[2],f[3]); quad(g,W,(u[0],0,u[1]),(v[0],0,v[1]),(v[0],-p,v[1]),(u[0],-p,u[1]),m)
def seamed(g,P,mat,step=.62,lite=False):
    """sheet of standing-seam metal over the slope P: eave from left to right, then the ridge"""
    P=np.array(P,float); u=P[1]-P[0]; L=np.linalg.norm(u); u/=L; v=P[3]-P[0]; v-=u*(v@u); h=np.linalg.norm(v); v/=h; n=np.cross(u,v); g.add(P,[[0,1,2,3]],[[(float((p-P[0])@u),float((p-P[0])@v)) for p in P]],I[mat],.5)
    if lite: return
    W=np.eye(4); W[:3,:3]=np.c_[u,-n,v]; W[:3,3]=P[0]; lo=lambda z:(P[3]-P[0])@u*z/h; hi=lambda z:L+((P[2]-P[1])@u)*z/h
    for i in range(1,int(L/step)):
        x=i*step; zt=h
        if lo(h)>1e-3 and x<lo(h): zt=h*x/lo(h)
        if L-hi(h)>1e-3 and x>hi(h): zt=h*(L-x)/(L-hi(h))
        zt>.2 and bump(g,W,x-.022,x+.022,0,zt,.05,mat)
def college(lite=False):
    """three-storey brick school of 1916: half basement, paired sashes, a stone porch with paired columns, three gabled dormers in a metal roof"""
    S=H.Scene(); g=S.g('b'); R,K,B='brickred','stone','limewash'; X1,Y1=12.2,8.1; low=-1.2; ev=9.3; zr=15.1; k=(zr-9.72)/(Y1+.85); on=lambda y:zr-abs(y)*k; P=[9.65,5.15]; D=.76
    def win(W,x,s,t,w=.98,rows=(2,2),cols=2,sill=True): o=hole(x,s,w,t,.10); return o
    def dress(W,o,deep=.16,sill=True):
        poly(g,W,shape(o),deep,'glass') if lite else sash(g,W,o,deep,cols=2,rows=(2,2),mat='slateblue',fan=False,f=.09); sill and bump(g,W,o['x']-o['w']/2-.18,o['x']+o['w']/2+.18,o['s']-.15,o['s'],.09,K)
        if not lite and o['r']>0: r=o['r']; w=o['w']; q=(w*w/4+r*r)/(2*r); a=np.degrees(np.arcsin(w/2/q)); ring(g,W,o['x'],o['t']-q,q,q+.24,-a,a,11,[R],.018)
    def side(W,L,mid):
        c=L/2; xs=[c+s*p+e*D for s in(-1,1) for p in P for e in(-1,1)]+([c-.78,c+.78] if mid else []); xs.sort()
        B0=[hole(x,.18,.94,1.26) for x in xs if mid or abs(x-c)>3.6]; F1=[win(W,x,2.90,5.05) for x in xs]+([] if mid else [hole(c,1.32,2.0,4.30),hole(c-1.72,2.2,.62,4.28),hole(c+1.72,2.2,.62,4.28)]); F2=[win(W,x,6.80,8.80) for x in xs]+([] if mid else [hole(c+1.64*i,6.74,.74,8.12,.37) for i in(-1,0,1)])
        wall(g,W,0,L,low,1.77,B0,R); wall(g,W,0,L,1.77,6.0,F1,R); wall(g,W,0,L,6.0,ev,F2,R); bump(g,W,-.06,L+.06,1.77,1.98,.07,K)
        for o in B0: dress(W,o)
        for o in F1:
            if o['w']<1.9: dress(W,o,sill=True)
        for o in F2:
            if o['w']>.9: dress(W,o); continue
            poly(g,W,shape(o),.16,'glass') if lite else sash(g,W,o,.16,cols=2,rows=(2,2),mat='slateblue',f=.07); bump(g,W,o['x']-.55,o['x']+.55,o['s']-.15,o['s'],.09,K); sp=o['t']-o['r']
            ring(g,W,o['x'],sp,.54,.72,-90,90,1 if lite else 9,[K],.07); [bump(g,W,o['x']+e*.63-.11,o['x']+e*.63+.11,sp-.06,sp+.05,.09,K) for e in(-1,1)]; poly(g,W,[(o['x']-.09,sp+.50),(o['x']+.09,sp+.50),(o['x']+.13,sp+.88),(o['x']-.13,sp+.88)],-.12,K); lite or [quad(g,W,(o['x']+e*.11,-.12,sp+.5),(o['x']+e*.11,0,sp+.5),(o['x']+e*.11,0,sp+.88),(o['x']+e*.11,-.12,sp+.88),K)[::1] if False else None for e in(-1,1)]
        for z in(5.86,): bump(g,W,0,L,z,z+.07,.03,R); lite or dentil(g,W,0,L,z+.07,.11,.09,.17,R,.07); bump(g,W,0,L,z+.25,z+.32,.07,R)
        if mid: # stone hood over the middle pair
            for x in(c-1.36,c-.30,c+.30,c+1.36): bump(g,W,x-.13,x+.13,4.82,5.22,.20,K); bump(g,W,x-.11,x+.11,4.66,4.84,.12,K)
            bump(g,W,c-1.82,c+1.82,5.22,5.34,.28,K); bump(g,W,c-1.92,c+1.92,5.34,5.43,.36,K); q=[(c-1.98,5.44),(c,6.16),(c+1.98,5.44)]; rake(g,W,q,[(0,.17,.36,K)]); poly(g,W,[(c-1.6,5.43),(c+1.6,5.43),(c,6.02)],-.04,R)
            for a,b in zip(q[:-1],q[1:]): quad(g,W,(a[0],-.36,a[1]),(b[0],-.36,b[1]),(b[0],0,b[1]),(a[0],0,a[1]),K)
        for x in([.32,c+.92,L-.32] if not mid else [.32,c-1.9,L-.32]): lite or (lathe(g,[(.065,0),(.065,ev)],8,I['roofbrown'],c=tuple((W@np.array([x,-.13,low+1.25,1]))[:3]),cap=False),bump(g,W,x-.10,x+.10,8.62,8.98,.24,'roofbrown'))
    WF=frame_y((-X1,-Y1),(0,-1)); WB=frame_y((X1,Y1),(0,1)); side(WF,2*X1,False); side(WB,2*X1,True)
    # gable ends
    for s in(-1,1):
        W=frame_y((s*X1,-Y1 if s>0 else Y1),(s,0)); L=2*Y1; c=L/2; xs=[c+e*p for p in(1.7,5.2) for e in(-1,1)]; xs.sort(); B0=[hole(x,.18,.94,1.26) for x in xs]; F1=[win(W,x,2.90,5.05) for x in xs]; F2=[win(W,x,6.80,8.80) for x in xs]; F3=[win(W,c+e*1.0,10.4,12.1,.9) for e in(-1,1)]
        wall(g,W,0,L,low,1.77,B0,R); wall(g,W,0,L,1.77,6.0,F1,R); wall(g,W,0,L,6.0,ev+.2,F2,R); bump(g,W,-.06,L+.06,1.77,1.98,.07,K); [dress(W,o) for o in(*B0,*F1,*F2,*F3)]
        zz=lambda x:on(x-c)-.12; a,b=[p for p in((L/2-2.1),(L/2+2.1))]; poly(g,W,[(0,ev+.2),(a,ev+.2),(a,zz(a)),(0,zz(0))],0,R); poly(g,W,[(b,ev+.2),(L,ev+.2),(L,zz(L)),(b,zz(b))],0,R); wall(g,W,a,b,ev+.2,12.4,F3,R); poly(g,W,[(a,12.4),(b,12.4),(b,zz(b)),(c,zz(c)),(a,zz(a))],0,R)
        for z in(5.86,): bump(g,W,0,L,z,z+.07,.03,R); lite or dentil(g,W,0,L,z+.07,.11,.09,.17,R,.07); bump(g,W,0,L,z+.25,z+.32,.07,R)
        rake(g,W,[(-.85,on(Y1+.85)+.02),(c,zr+.02),(L+.85,on(Y1+.85)+.02)],[(0,.13,.62,'roofbrown'),(.13,.42,.52,B),(.42,.60,.16,B)])
    # roof and boxed eaves
    x0=X1+.62; e=Y1+.85
    for s in(-1,1): q=[(-x0,s*e,on(e)),(x0,s*e,on(e)),(x0,0,zr),(-x0,0,zr)]; q=q if s<0 else [q[1],q[0],q[3],q[2]]; seamed(g,q,'sheetgrey',lite=lite); W=frame_y((-x0 if s<0 else x0,s*Y1),(0,s)); bump(g,W,0,2*x0,ev-.10,ev+.10,.16,B); bump(g,W,0,2*x0,ev+.10,ev+.34,.74,B); bump(g,W,0,2*x0,ev+.34,ev+.56,.90,'roofbrown')
    box(g,(0,0,zr+.05),(2*x0,.30,.12),0,I['sheetgrey'])
    # chimneys on the ridge
    for x in(-3.7,3.1):
        Q=np.eye(4); H.ashlar(g,Q,x-.70,x+.70,-.45,.45,zr-1.4,17.0,R,R); H.ashlar(g,Q,x-.76,x+.76,-.51,.51,16.25,16.42,R,R)
        for i in range(4): H.ashlar(g,Q,x-.70+i*.40,x-.50+i*.40,-.48,.48,16.95,17.12,K,K)
        H.ashlar(g,Q,x-.86,x+.86,-.60,.60,17.10,17.26,K,K)
    # dormers
    N=g if lite else S.g('dormer')
    for s in(-1,1):
        for x,h in((-7.0,2.02),(0,2.24),(7.0,2.02)):
            W=frame_y((x-s*(-1)*h if s>0 else x-h,s*(Y1-1.0)),(0,s)); w=2*h; z0=on(Y1-1.0)-.05; zt=12.45; n=4; f=(w-.36)/n; O=[hole(.18+f*(i+.5),z0+.32,f-.16,zt-.12) for i in range(n)]; wall(N,W,0,w,z0-.3,zt+.05,O,B,.08); [poly(N,W,shape(o),.09,'glass') if lite else sash(N,W,o,.09,cols=2,rows=(2,2),mat=B,fan=False,f=.05) for o in O]; bump(N,W,-.05,w+.05,z0+.16,z0+.30,.10,'roofbrown')
            ov=.46; za=zt+.24; ap=za+.52*(h+ov); dep=lambda z:max(0,(Y1-1.0)-(zr-z)/k)
            for e in(-1,1): # cheeks
                xc=0 if e<0 else w; q=[(xc,0,z0),(xc,(Y1-1.0)-(zr-zt)/k,zt),(xc,0,zt)]; q=q if e>0 else q[::-1]; V=np.array(q); N.add(V@W[:3,:3].T+W[:3,3],[[0,1,2]],None,I['slateblue'],.5)
            bump(N,W,-ov,w+ov,zt+.05,zt+.14,ov-.14,B); bump(N,W,-ov-.03,w+ov+.03,zt+.14,za,ov,B); T_=[(-ov,za),(w+ov,za),(w/2,ap)]; poly(N,W,[(-ov+.35,za),(w+ov-.35,za),(w/2,ap-.18)],.02,'slateblue'); lite or [bump(N,W,w/2-(ap-.2-z)/.52+.05,w/2+(ap-.2-z)/.52-.05,z,z+.02,.03,B,.02) for z in np.arange(za+.12,ap-.45,.14)]
            rake(N,W@T((0,0,0)),[(-ov-.06,za+.02),(w/2,ap+.05),(w+ov+.06,za+.02)],[(0,.07,ov+.05,'roofbrown'),(.07,.30,ov,B)])
            for e in(-1,1):
                xa=w/2+e*(h+ov+.08); A=[(xa,-ov-.05,za),(w/2,-ov-.05,ap+.05),(w/2,dep(ap)+.05,ap+.05),(xa,dep(za)+.0,za)]; A=A if e<0 else [A[1],A[0],A[3],A[2]]; V=np.array(A)@W[:3,:3].T+W[:3,3]; n_=np.cross(V[1]-V[0],V[2]-V[0]); V=V if n_[2]>0 else V[::-1]; N.add(V+[0,0,.03],[[0,1,2,3]],None,I['roofbrown'],.5)
            for e in(-1,1): xa=w/2+e*(h+ov/2); q=[(xa-ov/2,-ov,zt+.14),(xa+ov/2,-ov,zt+.14),(xa+ov/2,dep(zt),zt+.14),(xa-ov/2,dep(zt),zt+.14)]; V=np.array(q)@W[:3,:3].T+W[:3,3]; V=V if np.cross(V[1]-V[0],V[2]-V[0])[2]<0 else V[::-1]; N.add(V,[[0,1,2,3]],None,I[B],.5); bump(N,W,xa-ov/2,xa+ov/2,zt+.14,za,-dep(zt),B)
    # porch
    N=g if lite else S.g('porch'); pf=-Y1-3.3; hw=3.2; fl=1.32; W=frame_y((-hw,pf),(0,-1)); dp=-Y1-pf
    for a,b in((0,hw-1.12),(hw+1.12,2*hw)): wall(N,W,a,b,low,fl-.16,(),R); bump(N,W,a-(.05 if a==0 else 0),b+(.05 if a>0 else 0),fl-.16,fl+.03,.06,K)
    for s in(-1,1): Q=frame_y((s*hw,pf if s>0 else -Y1),(s,0)); wall(N,Q,0,dp,low,fl-.16,(),R); bump(N,Q,-.05,dp,fl-.16,fl+.03,.06,K)
    N.add(np.array([(-hw,pf,fl),(hw,pf,fl),(hw,-Y1,fl),(-hw,-Y1,fl)]),[[0,1,2,3]],None,I['slab'],.5)
    col=[(-2.86,pf+.36),(-2.14,pf+.36),(2.14,pf+.36),(2.86,pf+.36),(-2.86,pf+1.16),(2.86,pf+1.16),(-2.86,-Y1-.30),(2.86,-Y1-.30)]
    for i,(x,y) in enumerate(col):
        H.ashlar(N,np.eye(4),x-.27,x+.27,y-.27,y+.27,fl,1.90,K,K); r=.20; za,zb=1.90,4.34; h=zb-za
        lathe(N,[(r*1.28,za),(r*1.28,za+.05),(r*1.10,za+.09),(r*.98,za+.13),(r*1.05,za+h*.32),(r*1.02,za+h*.55),(r*.80,zb-.36),(r*.92,zb-.34),(r*.92,zb-.30),(r*.82,zb-.27),(r*.84,zb-.19),(r*1.22,zb-.06),(r*1.24,zb)],8 if lite else 18,I[K],c=(x,y,0),smooth=True,cap=False)
    for a,b,y in((-1.88,-1.24,pf+.36),(1.24,1.88,pf+.36),(-2.6,-2.4,pf+.36),(2.4,2.6,pf+.36)): Q=frame_y((0,y-.09),(0,-1)); bump(N,Q,a,b,1.72,1.86,.0,K); H.ashlar(N,np.eye(4),a,b,y-.09,y+.09,1.72,1.86,K,K); b-a>.4 and H.ashlar(N,np.eye(4),(a+b)/2-.06,(a+b)/2+.06,y-.06,y+.06,fl,1.72,K,K)
    for s in(-1,1): H.ashlar(N,np.eye(4),s*1.12-.12,s*1.12+.12,pf+.22,pf+.50,fl,1.98,K,K)
    for i in range(8): H.ashlar(N,np.eye(4),-1.0,1.0,pf-.28*(7-i)-.0,pf+.12,low,fl-.165*(7-i)-.0,K,'slab')
    for s in(-1,1): # curbs beside the steps
        a,b=sorted((s*1.0,s*1.24)); V=np.array([(x,y,z) for x in(a,b) for y,z in((pf+.2,low),(pf-2.05,low),(pf-2.05,.30),(pf-1.75,.34),(pf-.05,1.60),(pf+.2,1.60))]); F=[[0,1,2,3,4,5][::1],[11,10,9,8,7,6],[1,7,8,2],[2,8,9,3],[3,9,10,4],[4,10,11,5]]; N.add(V,F,None,I[K],.5); lathe(N,[(.30,low),(.30,.34),(.10,.38)],10,I[K],c=(s*1.32,pf-2.05,0),cap=False)
    a,b=hw+.06,pf+.08; yb=-Y1
    H.ashlar(N,np.eye(4),-a,a,b,yb,4.34,4.80,B,B); H.ashlar(N,np.eye(4),-a-.36,a+.36,b-.42,yb,4.74,4.86,B,B); H.ashlar(N,np.eye(4),-a-.42,a+.42,b-.48,yb,4.86,4.98,B,'roofbrown')
    W=frame_y((-a-.42,b-.48),(0,-1)); w=2*(a+.42); zc=6.52; q=[(-.12,4.96),(w/2,zc),(w+.12,4.96)]; poly(N,W,[(.5,4.98),(w-.5,4.98),(w/2,zc-.24)],.16,'aggregate'); rake(N,W,q,[(0,.10,.10,'roofbrown'),(.10,.32,.03,B)]); rake(N,W,[(.62,5.02),(w/2,zc-.42),(w-.62,5.02)],[(0,.10,-.08,B)]); bump(N,W,.7,w-.7,5.02,5.12,.08,B,.16)
    for s in(-1,1): V=np.array([(s*(a+.54),b-.58,4.98),(0,b-.58,zc+.02),(0,yb,zc+.02),(s*(a+.54),yb,4.98)]); V=V if np.cross(V[1]-V[0],V[2]-V[0])[2]>0 else V[::-1]; N.add(V,[[0,1,2,3]],None,I['roofbrown'],.5)
    if not lite: # open book in the pediment
        for s in(-1,1): poly(N,W,[(w/2,5.40),(w/2+s*.30,5.48),(w/2+s*.30,5.80),(w/2,5.70)],.06,B)
    c=X1; bump(N,WF,c-1.05,c+1.05,4.30,4.42,.05,'slateblue',0); [bump(N,WF,c+e*1.02-.09,c+e*1.02+.09,fl,4.32,.03,'slateblue',.05) for e in(-1,1)]; bump(N,WF,c-1.0,c+1.0,3.72,3.84,.05,'slateblue',.12); poly(N,WF,[(c-1,fl),(c+1,fl),(c+1,4.3),(c-1,4.3)],.16,'glass'); strip(N,WF,c,fl,3.72,.10,.06,'steel',.16); lite or [strip(N,WF,c+e*.93,fl,3.72,.09,.06,'steel',.16) for e in(-1,1)]
    bump(N,WF,c-1.46,c+1.46,4.02,4.56,.10,'oak' if 'oak' in I else 'timber'); lite or lettering(N,WF,'배재학당역사박물관',c-1.30,4.20,.22,mat='white',t=.02,w=.030,y=-.10,gap=.30)
    return S
def college_(): return college(True),college(),[pt('pediment',0,-11.9,5.6),pt('dormer',7.0,-7.6,12.0),pt('archivolt',1.64,-8.3,8.5),pt('dentil',-9,-8.3,6.0)]
def newspaper(lite=False):
    """brick house of a street newspaper: four low storeys over a half basement, an arched cellar door under a porch and a balcony, a plain wing behind"""
    S=H.Scene(); g=S.g('b'); R,K,D='brickred','white','roof_green'; x0,x1=-17.2,-6.8; y0,y1=-10.1,10.1; low=-1.2; ev=13.1; c=(x0+x1)/2; fz=[2.67,5.27,7.95,10.62]; X=[-3.27,-1.80,-.32,1.16,2.64,4.12]
    def win(W,o,lintel=True): poly(g,W,shape(o),.17,'glass') if lite else sash(g,W,o,.17,cols=1,rows=(1,3),mat='blackmetal',fan=False,f=.05); w=o['w']; bump(g,W,o['x']-w/2-.16,o['x']+w/2+.16,o['s']-.15,o['s'],.10,K); lintel and bump(g,W,o['x']-w/2-.13,o['x']+w/2+.13,o['t'],o['t']+.17,.05,K)
    def bars(W,o):
        if lite: return
        w=o['w']; [strip(g,W,o['x']-w/2+w*(i+.5)/8,o['s']+.02,o['t']-.02,.022,.03,K,.03) for i in range(8)]; [bump(g,W,o['x']-w/2,o['x']+w/2,z,z+.022,.03,K,.02) for z in(o['s']+.16,(o['s']+o['t'])/2,o['t']-.18)]; q=[(0,-.36),(.17,0),(0,.36),(-.17,0)]
        for a,b in zip(q,q[1:]+q[:1]): a,b=np.array(a)+[o['x'],(o['s']+o['t'])/2],np.array(b)+[o['x'],(o['s']+o['t'])/2]; e=(b-a)/np.hypot(*(b-a)); n=np.array([-e[1],e[0]])*.014; poly(g,W,[a-n,b-n,b+n,a+n],-.02,K)
    W=frame_y((x0,y0),(0,-1)); L=x1-x0; m=L/2; pc=m+.42
    for k,z in enumerate(fz):
        O=[hole(m+x,z+(.62 if k==1 and i in(2,3) else 0),1.0 if i not in(2,3) else .92,z+1.42) for i,x in enumerate(X) if k>0 or i not in(2,3)]
        if k==0: O.append(hole(pc,2.2,1.55,4.05))
        O.sort(key=lambda o:o['x']); a,b=(low if k==0 else z-.92),(fz[k+1]-.92 if k<3 else ev); 
        if k==0: C=[hole(m+x,.55,.86,1.10) for x in X if abs(x-.42)>1.9]; wall(g,W,0,L,low,1.75,C,R); [poly(g,W,shape(o),.2,'dark') for o in C]; [bump(g,W,o['x']-.55,o['x']+.55,o['t'],o['t']+.17,.05,K) for o in C]; a=1.75
        wall(g,W,0,L,a,b,O,R)
        for o in O:
            if o['w']>1.4: poly(g,W,shape(o),.35,'glass'); bump(g,W,o['x']-.80,o['x']+.80,3.72,4.05,.05,'steel',.30); [strip(g,W,o['x']+e*.72,2.2,3.72,.10,.05,'steel',.30) for e in(-1,1)]
            else: win(W,o); k==0 and bars(W,o)
    for x in(.34,m-2.52,m+1.92,L-.34): bump(g,W,x-.34 if x<1 or x>L-1 else x-.20,x+.34 if x<1 or x>L-1 else x+.20,low if x<1 or x>L-1 else 4.45,ev-.25,.10,R)
    lite or [lathe(g,[(.05,0),(.05,z1-z0_)],8,I['timber'],c=(x0+x,y0-.12,z0_),cap=False) for x,z0_,z1 in((m+.42,6.9,ev),(pc-1.62,.2,6.1))]
    for s,n in((-1,(-1,0)),(1,(1,0)),(0,(0,1))): # flanks and back
        Q=frame_y((x0,y1) if s<0 else (x1,y0) if s>0 else (x1,y1),n); l=y1-y0 if s else L; xs=[l*(i+.5)/6 for i in range(6)] if s else [l*(i+.5)/4 for i in range(4)]
        for k,z in enumerate(fz): O=[hole(x,z,1.0,z+1.42) for x in xs]; wall(g,Q,0,l,low if k==0 else z-.92,fz[k+1]-.92 if k<3 else ev,O,R); [win(Q,o) for o in O]
        [bump(g,Q,x-.3,x+.3,low,ev-.25,.10,R) for x in(.3,l-.3)]
    hip(g,x0,x1,y0,y1,ev,.95,.42,'sheetgrey',D,D,lip=.34); q=np.eye(4)
    [bump(g,frame_y(p,n),-.42,l+.42,ev+.10+.08*i,ev+.13+.08*i,.485,'white') for p,n,l in(((x0,y0),(0,-1),L),((x0,y1),(-1,0),y1-y0),((x1,y0),(1,0),y1-y0)) for i in range(3)] if not lite else None
    # porch: arched cellar door below, open landing above it, balcony on top
    N=g if lite else S.g('porch'); pf=y0-1.75; hw=1.48; Q=frame_y((x0+pc-hw,pf),(0,-1)); w=2*hw; dp=y0-pf; o=hole(hw,0,1.34,1.78,.56); wall(N,Q,0,w,low,2.05,[dict(o,s=low)],R,.5); poly(N,Q,shape(dict(o,s=low)),.42,'maroon')
    r,ww=.56,1.34; qv=(ww*ww/4+r*r)/(2*r); aa=np.degrees(np.arcsin(ww/2/qv)); [ring(N,Q,hw,o['t']-qv,qv+.13*i,qv+.13*(i+1),-aa-3,aa+3,5 if lite else 21,[R],.09-.03*i) for i in range(3)]; lite or [bump(N,Q,hw+e*(.67+.065+.13*i)-.06,hw+e*(.67+.065+.13*i)+.06,low,o['t']-r+.02,.09-.03*i,R) for e in(-1,1) for i in range(3)]; lite or (strip(N,Q,hw,0,1.76,.03,.02,'dark',.42),[lathe(N,[(.04,0),(.04,.03)],8,I['blackmetal'],c=(x0+pc+e*.12,pf+.38,.85)) for e in(-1,1)])
    for e in(-1,1): F=frame_y((x0+pc+e*hw,pf if e>0 else y0),(e,0)); wall(N,F,0,dp,low,2.05,(),R); poly(N,F,[(0,2.05),(dp,2.05),(dp,2.2),(0,2.2)],-.03,K)
    H.ashlar(N,np.eye(4),x0+pc-hw-.05,x0+pc+hw+.05,pf-.05,y0,2.05,2.2,'stone','slab'); H.ashlar(N,np.eye(4),x0+pc-hw,x0+pc+hw,pf-.05,pf+.45,low,.05,'granite','slab')
    def slots(P,a,b,z,h,n,caps=True):
        """brick parapet with upright slots and stepped stone caps"""
        k=(b-a)/n; [bump(N,P,a+k*i-(.0 if i else 0)+.0,a+k*i+k*.52,z+.22,z+h-.26,.12,R,.12) for i in range(n)]; bump(N,P,b-k*.0-.001,b,z+.22,z+h-.26,.12,R,.12); bump(N,P,a,b,z,z+.22,.14,R,.13); bump(N,P,a,b,z+h-.26,z+h-.08,.16,R,.14); lite or poly(N,P,[(a,z+.2),(b,z+.2),(b,z+h-.2),(a,z+h-.2)],.13,'dark')
        for u,v,q in((a,b,0),(a,a+.42,.10),((a+b)/2-.2,(a+b)/2+.2,.10),(b-.42,b,.10)): bump(N,P,u-.03 if q else u,v+.03 if q else v,z+h-.08,z+h+.02+q*.6,.22,'stone',.17)
    slots(Q,.50,w-.50,2.2,.95,5)
    for e in(-1,1): F=frame_y((x0+pc+e*hw,pf if e>0 else y0),(e,0)); slots(F,.48 if e>0 else .1,dp-.1 if e>0 else dp-.48,2.2,.95,3); [H.ashlar(N,np.eye(4),x0+pc+e*hw-(.48 if e>0 else 0),x0+pc+e*hw+(0 if e>0 else .48),p,p+.48,2.2,4.36,R,R) for p in(pf,)]; H.ashlar(N,np.eye(4),x0+pc+e*hw-(.30 if e>0 else 0),x0+pc+e*hw+(0 if e>0 else .30),y0-.3,y0,2.2,4.36,R,R)
    H.ashlar(N,np.eye(4),x0+pc-hw-.16,x0+pc+hw+.16,pf-.18,y0,4.36,4.76,'edgewhite','slab'); N.add(np.array([(x0+pc-hw-.16,y0,4.35),(x0+pc+hw+.16,y0,4.35),(x0+pc+hw+.16,pf-.18,4.35),(x0+pc-hw-.16,pf-.18,4.35)]),[[0,1,2,3]],None,I['white'],.5); lite or [box(N,(x0+pc-hw+.35+i*.45,(pf+y0)/2,4.30),(.10,dp-.3,.12),0,I['white']) for i in range(6)]
    slots(Q@T((0,-.02,0)),-.05,w+.05,4.76,1.15,7)
    for e in(-1,1): F=frame_y((x0+pc+e*(hw+.05),pf if e>0 else y0),(e,0)); slots(F,.05,dp-.05,4.76,1.15,4)
    if not lite:
        for e in(-1,1): u=hw+e*(hw-.24); bump(N,Q,u-.13,u+.13,2.86,4.02,.05,'blackmetal')
        for j,t_ in enumerate('신아기념관'): lettering(N,Q,t_,.16,3.76-.215*j,.165,mat='edgewhite',t=.012,w=.022,y=-.05)
        for e in(-1,1): u=pc+e*2.02; bump(g,W,u-.13,u+.13,2.95,3.45,.26,'pane'); bump(g,W,u-.15,u+.15,3.45,3.53,.28,'white'); bump(g,W,u-.15,u+.15,2.90,2.96,.28,'white')
        box(N,(x0+pc,pf+.8,4.10),(.03,.03,.3),0,I['blackmetal']); lathe(N,[(.17,3.72),(.20,3.86),(.12,3.98),(.02,4.0)],10,I['pane'],c=(x0+pc,pf+.8,0),cap=False)
    # low wall along the pavement
    for a,b in((x0-1.8,x0+pc-hw),(x0+pc+hw,x1+.3)): H.ashlar(g,np.eye(4),a,b,pf+.15,pf+.45,low,.92,R,R); H.ashlar(g,np.eye(4),a-.02,b+.02,pf+.10,pf+.50,.92,1.06,'granite','granite')
    # plain wing
    g_=g if lite else S.g('wing'); wx0,wx1,wy0,wy1=x1,16.5,-7.6,2.2
    for p,n,l in(((wx0,wy0),(0,-1),wx1-wx0),((wx1,wy0),(1,0),wy1-wy0),((wx1,wy1),(0,1),wx1-wx0)):
        Q=frame_y(p,n); m_=max(2,round(l/2.6)); 
        for k in range(3): O=[hole(l*(i+.5)/m_,1.3+3.1*k,1.5,2.75+3.1*k) for i in range(m_)]; wall(g_,Q,0,l,low if k==0 else .55+3.1*k,.55+3.1*(k+1),O,'limewash'); [(poly(g_,Q,shape(o),.17,'glass') if lite else sash(g_,Q,o,.17,cols=2,rows=(1,2),mat='white',fan=False,f=.06),bump(g_,Q,o['x']-.85,o['x']+.85,o['s']-.1,o['s'],.07,'concrete')) for o in O]
    hip(g_,wx0+.42,wx1,wy0,wy1,9.85,.8,.42,'sheetgrey',D,D,lip=.30)
    return S
def newspaper_(): return newspaper(True),newspaper(),[pt('archivolt',-11.6,-12.0,1.6),pt('porch',-11.6,-12.0,4.6)]
GLYPH.update({'정':[[(.04,.94),(.50,.94)],[(.28,.94),(.04,.50)],[(.24,.72),(.52,.50)],[(.82,1),(.82,.40)],[(.56,.70),(.82,.70)],[(.5,.36),(.26,.28),(.20,.18),(.28,.06),(.5,0),(.72,.06),(.80,.18),(.74,.28),(.5,.36)]],'동':[[(.80,.96),(.22,.96),(.22,.70),(.82,.70)],[(.5,.70),(.5,.54)],[(.04,.52),(.96,.52)],[(.5,.38),(.26,.30),(.20,.19),(.28,.06),(.5,0),(.72,.06),(.80,.19),(.74,.30),(.5,.38)]],
 '극':[[(.16,.94),(.80,.94),(.78,.62)],[(.04,.52),(.96,.52)],[(.16,.34),(.80,.34),(.80,0)]],'장':[[(.04,.94),(.50,.94)],[(.28,.94),(.04,.50)],[(.24,.72),(.52,.50)],[(.78,1),(.78,.40)],[(.78,.70),(1.,.70)],[(.5,.36),(.26,.28),(.20,.18),(.28,.06),(.5,0),(.72,.06),(.80,.18),(.74,.28),(.5,.36)]]})
def theatre(gate=1.6):
    """small brick theatre: a long low street wall with a stone gate on stout columns, a court with steps behind it and two taller brick wings. x runs along the street wall, y goes in from it"""
    S=H.Scene(); g=S.g('b'); R,K='brickred','granite'; low=-1.4; h=4.9; gx0,gx1=gate-3.35,gate+3.35
    def body(ring,z1,holes={},top='concrete',flat='roof_grey',z0=low):
        """prism of brick over an outline, with a metal coping and a flat roof; holes: windows for each side"""
        Q=np.array(ring,float); Q=Q if area(Q)>0 else Q[::-1]; n=len(Q)
        for i in range(n):
            a,b=Q[i],Q[(i+1)%n]; L=np.hypot(*(b-a)); W=frame_y(a,((b-a)[1]/L,-(b-a)[0]/L)); O=[]
            for kind,x,s_,w,t in holes.get(i,[]): O.append(hole(x,s_,w,t))
            wall(g,W,0,L,z0,z1,O,R,.2); [sash(g,W,o,.2,cols=max(2,round(o['w']/1.1)),rows=(1,1),mat='steel',fan=False,f=.06) for o in O]; [bump(g,W,o['x']-o['w']/2-.1,o['x']+o['w']/2+.1,o['s']-.12,o['s'],.06,K) for o in O]
            bump(g,W,-.05,L+.05,z1-.02,z1+.16,.06,top); bump(g,W@T((0,.28,0)),0,L,z1-.45,z1+.14,.0,top)
        t_,_=tri(Q); g.add(np.c_[Q,np.full(n,z1-.30)],[[int(i) for i in x] for x in t_],None,I[flat],.5); g.add(np.c_[Q,np.full(n,z1+.15)],[],None,I[top],.5) if False else None
    # low street range either side of the gate
    body([(-15.25,0),(gx0,0),(gx0,6.6),(-7.5,7.4),(-7.0,5.2)],h); body([(gx1,0),(15.25,0),(17.4,2.3),(11.3,12.4),(gx1,8.6)],h,{0:[('w',7.4,.9,2.4,2.9)]})
    W=frame_y((-15.25,0),(0,-1)); wall(g,W,gx0+15.25,gx1+15.25,3.3,h,(),R,.4); bump(g,W,gx0+15.2,gx1+15.3,h-.02,h+.16,.06,'concrete'); H.ashlar(g,np.eye(4),gx0,gx1,.4,6.8,3.0,3.3,'concrete','concrete'); H.ashlar(g,np.eye(4),gx0,gx1,.4,6.8,h-.5,h-.3,'concrete','roof_grey')
    H.ashlar(g,np.eye(4),gx0-.72,gx1+.55,-.14,.46,2.74,3.36,K,K)
    for x0_,x1_ in((gx0-.62,gx0+.0),(gx1,gx1+.55)): H.ashlar(g,np.eye(4),x0_,x1_,-.05,.3,low,.72,K,K)
    for x,y in((gate-2.15,.16),(gate+1.85,.16),(gate-2.15,3.2),(gate+1.85,3.2)):
        lathe(g,[(.29,low),(.29,.05),(.265,.08),(.25,2.18)],20,I[K],c=(x,y,0),smooth=True,cap=False); H.ashlar(g,np.eye(4),x-.44,x+.44,y-.44,y+.44,2.30,2.76,K,K); V=np.array([(x+a*q,y+b*q,z) for q,z in((.26,2.14),(.44,2.32)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]); g.add(V,[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)],None,I[K],.5)
    bump(g,W,gate+15.25-1.45,gate+15.25+1.45,2.78,3.32,.20,'stone',.0); lettering(g,W,'정동극장',gate+15.25-1.13,2.92,.27,mat='blackmetal',t=.02,w=.045,y=-.20,gap=.85)
    g.add(np.array([(gx0,-.1,.03),(gx1,-.1,.03),(gx1,9.4,.03),(gx0,9.4,.03)]),[[0,1,2,3]],None,I['slab'],.5)
    for i in range(8): H.ashlar(g,np.eye(4),gate-2.6,gate+3.0,9.2+.34*i,12.6,low,.16*(i+1),K,K)
    H.ashlar(g,np.eye(4),gx0-1.5,gx1+1.,12.6,13.0,low,4.4,K,K); [bump(g,frame_y((gate-2.6-(1 if e<0 else 0),9.0),(0,-1)),0 if e<0 else 5.6,1 if e<0 else 6.6,low,1.5,-.0,R) for e in(-1,1)]; [H.ashlar(g,np.eye(4),a,b,9.0,12.6,low,1.55,R,K) for a,b in((gate-3.35,gate-2.6),(gate+3.,gate+3.35))]
    for x in(gate-1.9,gate+2.2): [box(g,(x,9.2+i*.34*2.2,.5+i*.35),(.05,.05,1.0),0,I['blackmetal']) for i in range(4)]
    # taller wings behind and to the left
    body([(-15.3,.3),(-7.4,5.4),(-7.5,7.45),(-16.,21.4),(-29.,23.)],7.4,{3:[('w',4+4.2*i,4.6,3.6,6.6) for i in range(3)]}); body([(-29.,23.),(-16.,21.4),(.28,31.2),(-3.9,38.1)],9.2,{1:[('w',3.2+4.1*i,5.4,3.4,8.2) for i in range(4)]})
    W=frame_y((-29.,23.),(-(23-.3)/np.hypot(22.7,13.7),-13.7/np.hypot(22.7,13.7))); L=np.hypot(22.7,13.7)
    H.ashlar(g,np.eye(4)@T((-21.2,10.6,0),rz=-1.03),-9.,9.,-2.6,2.6,7.2,9.0,'glass','roof_grey'); [box(g,(0,0,0),(.09,5.3,1.9),0,I['steel'],T=T((-21.2,10.6,8.1),rz=-1.03)@T((x,0,0))) for x in np.linspace(-9,9,11)]
    return S,None,[]
def cone_shrubs(spots,h=1.9,w=1.0,mat='leaf2'):
    """evergreens grown to a point. spots: [x, y, size]"""
    from sights import tuft
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(6)
    for x,y,k in spots:
        lathe(g,[(.05,-.4),(.04,h*k*.5)],6,I['bark'],c=(x,y,0),cap=False)
        for i in range(int(170*k)): u=1-r.random()**.62; a=r.random()*2*np.pi; q=w*k/2*(1-u)*r.uniform(.72,1.); tuft(g,(x+np.cos(a)*q,y+np.sin(a)*q,h*k*(.05+.9*u)),.15,mat,r)
    return S,None,[]
def terrace_steps(w=14.6,h=.84,n=5,wings=(10,10),tread=.62):
    """broad granite steps up to a forecourt, with the low retaining wall running on either side. origin: top edge, falling toward -y"""
    S=H.Scene(); g=S.g('b'); r=h/n; e=np.random.default_rng(3)
    for i in range(n):
        X=np.r_[-w/2,np.sort(e.uniform(-w*.45,w*.45,5)),w/2]; [H.ashlar(g,np.eye(4),a+.005,b-.005,-tread*(i+1),-tread*i+.3,-r*(i+1)-.5,-r*i+e.uniform(-.006,.006),'granite','slab') for a,b in zip(X[:-1],X[1:]) if b-a>.05]
    for s,l in zip((-1,1),wings):
        a,b=sorted((s*w/2,s*(w/2+l))); H.ashlar(g,np.eye(4),a,b,-tread*n-.15 if l<0 else -.55,.05,-h-1.2,.34,'granite','granite'); H.ashlar(g,np.eye(4),*sorted((s*w/2,s*(w/2+.9))),-tread*n-.1,.05,-h-1.2,.34,'granite','granite')
    return S,None,[]
MAKE={'courthouse':courthouse_,'legation_tower':legation_tower_,'chapel':chapel_,'veranda_house':veranda_house_,'college':college_,'newspaper':newspaper_,'theatre':theatre,'terrace_steps':terrace_steps,'cone_shrubs':cone_shrubs}
