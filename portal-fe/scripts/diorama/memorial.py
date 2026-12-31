"""Independence Hall of Korea: the great tiled hall on its terrace, the monument of two blades, the exhibition halls, the field of flags and what stands between them.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import face,rod,flag
from works import beam
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
def prism(*a,**k): import landmarks as L; return L.prism(*a,**k)
def poly3(g,P,mat,rnd=.5):
    """flat polygon given counter-clockwise from outside, uv in metres"""
    P=np.asarray(P,float); u=P[1]-P[0]; u/=np.linalg.norm(u); n=np.cross(u,P[2]-P[0]); n/=np.linalg.norm(n); v=np.cross(n,u); o=P[0]*[1,1,0]; q=np.c_[(P-o)@u,(P-o)@v]; g.add(P,[list(range(len(P)))] if len(P)<5 else [[int(i) for i in t] for t in tri(q)[0]],[q] if len(P)<5 else [q[list(map(int,t))] for t in tri(q)[0]],I[mat],rnd)
def taper(g,A,B,mat,top=None):
    """solid between two outlines of as many points, lower A and upper B, counter-clockwise from above"""
    A,B=np.asarray(A,float),np.asarray(B,float); n=len(A)
    for i in range(n): j=(i+1)%n; poly3(g,[A[i],A[j],B[j],B[i]],mat)
    if top: poly3(g,B,top)
# ------------------------------------------------------------------ the hall
FL=7.4                                              # floor above the square in front
LX,DY,SPAN=55.3,38.6,50.9                           # half length and half depth of the roof, where the sloping ridges run
EAVE,RIDGE=26.2,46.0                                # tiles at the eave and under the ridge, midway along
AXES=(7.6,22.7,34.8,45.3)                           # column axes counted from the middle: the five inner bays are wide, the outer two narrow
def profile(v): return EAVE+(RIDGE-EAVE)*(.62*v+.38*v**2.2)
def skin(x,v,down=0.):
    """point of the roof at x, v from the eave (0) to the ridge (1)"""
    x,v=np.broadcast_arrays(np.asarray(x,float),np.asarray(v,float)); a=np.abs(x)/LX; return np.stack([x,-DY*(1-v)+0*x,profile(v)+1.15*a**3*(1-v)+2.1*a**2.2*v-down],-1)
def pillar(g,x,y,z0,z1,r,n): t=np.array([0,.2,.42,.7,1.]); lathe(g,[(r*k,z0+(z1-z0)*q) for q,k in zip(t,(1.,1.04,1.02,.93,.80))],n,I['granite'],c=(x,y,0),cap=False)
def blossom():
    """capital: a fluted core and four broad petals that open upward"""
    m=M(); lathe(m,[(.86,0),(.86,.22),(.72,.30)],12,I['white'],cap=False); [box(m,(0,0,1.45),(a,b,2.5),0,I['white']) for a,b in((1.15,.62),(.62,1.15))]
    P=cat([(.45,.25)],bez((.45,.25),(1.15,.35),(1.72,.85),(1.80,1.75),n=6),[(1.80,2.30),(1.42,2.30),(1.38,1.95)],bez((1.38,1.95),(1.25,1.25),(.95,.95),(.45,.90),n=5))
    for k in range(4): extrude(m,P,1.15,I['white'],T=T(rz=k*np.pi/2))
    box(m,(0,0,2.72),(2.0,2.0,.24),0,I['white']); return m
SIGN={'dok':((.12,.95,.88,.95),(.12,.95,.12,.70),(.12,.70,.88,.70),(.5,.68,.5,.50),(.02,.48,.98,.48),(.12,.28,.88,.28),(.88,.28,.88,0)),
 'rip':((.06,.96,.62,.96),(.62,.96,.62,.80),(.06,.80,.62,.80),(.06,.80,.06,.62),(.06,.62,.66,.62),(.88,1,.88,.52),(.16,.42,.16,0),(.88,.42,.88,0),(.16,.22,.88,.22),(.16,.02,.88,.02)),
 'gi':((.06,.88,.58,.88),(.58,.88,.56,.52),(.56,.52,.16,.06),(.88,1,.88,0)),
 'nyeom':((.08,.96,.08,.60),(.08,.60,.60,.60),(.88,1,.88,.50),(.60,.90,.88,.90),(.60,.74,.88,.74),(.2,.38,.88,.38),(.2,.38,.2,.02),(.88,.38,.88,.02),(.2,.02,.88,.02)),
 'gwan':((.06,.94,.58,.94),(.58,.94,.58,.66),(.32,.76,.32,.54),(.02,.52,.70,.52),(.84,1,.84,.34),(.84,.68,1,.68),(.16,.34,.16,.04),(.16,.04,.92,.04))}
def nameboard(g,y,z,w=9.2,h=2.25):
    A=T((0,y,z),rx=.12); box(g,(0,0,0),(w-.3,.20,h-.3),0,I['signbg'],T=A); [box(g,(0,-.06,s*(h/2-.12)),(w,.34,.26),0,I['pine'],T=A) for s in(-1,1)]; [box(g,(s*(w/2-.12),-.06,0),(.26,.34,h),0,I['pine'],T=A) for s in(-1,1)]; e=h*.60
    for i,k in enumerate(SIGN):
        x=(i-2)*w*.182
        for a,b,c,d in SIGN[k]: p,q=np.array([x+(a-.5)*e,(b-.5)*e]),np.array([x+(c-.5)*e,(d-.5)*e]); l=np.linalg.norm(q-p); u=(q-p)/l; m=(p+q)/2; box(g,(0,0,0),(l+.17,.05,.18),0,I['white'],T=A@frame((m[0],-.13,m[1]),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
def patriots(tris):
    """group of nine figures surging up out of a wave of drapery behind a man with his arm stretched out"""
    from sdf import S as D; from landmarks import solid
    s=D((-1.15,-.75,0),(1.25,.75,2.32),.024); E,L=s.E,s.L; x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]
    s.u(s.box((0,0,.10),(.95,.55,.10),.02),.02); E((.05,.0,.30),(.92,.50,.26),.10); E((-.15,.05,.75),(.66,.40,.52),.14); E((.0,.08,1.15),(.42,.30,.45),.14)
    def body(c,lean,k=1.,arm=None,turn=0):
        a=np.array(c,float); u=np.array([np.sin(lean),-.12,np.cos(lean)]); w=np.array([np.cos(lean)*np.cos(turn),np.sin(turn),-np.sin(lean)]); hip,ch,hd=a,a+u*.30*k,a+u*.56*k
        L(hip,ch,.105*k,.13*k,.05); L(ch-w*.13*k,ch+w*.13*k,.075*k,.075*k,.04); L(ch,hd,.05*k,.05*k,.02); E(hd,(.066*k,.075*k,.085*k),.012); L(hip,hip-u*.42*k+w*.08*k,.09*k,.055*k,.05); L(hip,hip-u*.40*k-w*.12*k,.09*k,.055*k,.05)
        for q,t in zip((-1,1),arm or ((-.2,-.1,-.24),(.2,-.1,-.22))): sh=ch+w*.15*k*q; e=sh+np.array(t)*k; L(sh,e,.052*k,.042*k,.03); L(e,e+np.array([t[0]*.7,t[1]-.08,t[2]*.5+.05])*k,.042*k,.030*k,.02); E(e+np.array([t[0]*.75,t[1]-.09,t[2]*.5+.06])*k,(.04*k,)*3,.01)
    body((.26,-.02,1.48),.30,1.12,((-.20,.02,-.10),(.26,-.04,.18))); body((-.14,-.05,1.32),.22,1.0,((-.2,-.05,.02),(.2,-.1,-.1))); body((.10,-.22,1.02),.18,.92); body((-.42,-.12,.98),.16,.95,((-.2,-.1,-.05),(.16,-.12,-.12))); body((.46,-.16,.92),.34,.95,((-.12,-.14,-.1),(.22,-.06,.06)))
    body((-.16,-.34,.62),.14,.95); body((-.62,-.22,.56),.10,.95,((-.16,-.05,-.18),(.16,-.12,.02))); body((.34,-.36,.52),.24,.90,((-.16,-.1,-.12),(.2,-.1,.04))); body((.72,-.18,.46),.36,.85)
    for i in range(9): a=-1+.24*i; L((a,-.30+.05*np.sin(i),.22),(a*.45-.15,.05,1.05+.05*(i%3)),.085,.05,.09)     # folds that sweep up behind the figures
    s.d-=(.012*np.clip((1.3-z)/.3,0,1)*np.abs(np.cos(np.pi*(x*3.1-z*2.0+y*1.3)))**1.6).astype(np.float32); s.d=np.maximum(s.d,.002-z); return solid(s,6.,'white',tris)
def _flag(w,fine,ph): m=M(); _cloth(m,w,w*2/3,fine,ph); return m
def _banner(w):
    m=M(); m.merge(_flag(w,True,0.),T((-w/2,0,0))); return m
def nation_hall(flags=True):
    F,N=H.Scene(),H.Scene(); X=[s*a for a in AXES for s in(-1,1)]; r3=np.random.default_rng(11)
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); lib=lambda n,m:S.lib.setdefault(n,('m',m)); inst=lambda n,A:S.put(n,A)
        # tiles: a grooved bed with a rib over every joint, the rows beyond the sloping ridges laid crosswise
        pitch=.77; nx=2*int(SPAN/pitch)-3; xs=(np.arange(nx)-(nx-1)/2)*pitch; vs=np.linspace(0,.985,11 if fine else 9); ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(skin(0,vs),axis=0),axis=1))]
        for s in(-1,1):
            k=np.array([1,-s,1.]) if s>0 else np.ones(3); xg=np.linspace(-SPAN,SPAN,21); P_=np.stack([skin(xg,v) for v in vs])*k; uv=np.stack([np.stack([np.full(len(xg),l/.92),xg/pitch+(.5 if nx%2 else 0)],1) for l in ln]); face(g,P_-[0,0,.10 if fine else -.06],'tilecj' if fine else 'roofpatj',(0,0,1),uv=uv,smooth=True)
            for e in(-1,1):   # crosswise rows
                q=np.linspace(0,.985,13); a,b=skin(e*(SPAN-.2),q)*k,skin(e*LX,q)*k-[0,0,.55]; m_=np.stack([a,(a+b)/2+[0,0,.10],b],1); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]; face(g,m_-[0,0,.08 if fine else -.04],'tilecj' if fine else 'roofpatj',(0,0,1),uv=np.stack([np.stack([np.array([0,2.2,4.4])/.92,np.full(3,l/pitch)],1) for l in L_]),smooth=True)
                if fine:
                    for l in np.arange(.4,L_[-1],pitch):
                        c0=np.array([np.interp(l,L_,a[:,i]) for i in range(3)]); c1=np.array([np.interp(l,L_,b[:,i]) for i in range(3)])+np.array([e*.12,0,0]); d=c1-c0; w=np.linalg.norm(d); y_=np.array([np.interp(l+.1,L_,a[:,i])-np.interp(l-.1,L_,a[:,i]) for i in range(3)]); y_/=np.linalg.norm(y_); inst('rib_x',frame(c0,d/w,y_*(1 if np.cross(d/w,y_)[2]>0 else -1),np.cross(d/w,y_)*np.sign(np.cross(d/w,y_)[2])))
            if fine:
                a=np.linspace(0,np.pi,5)
                for x in xs:
                    C=skin(x,vs)*k; t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n_=np.cross([1.,0,0],t); n_*=np.sign(n_[:,2:]); P_=C[:,None]+np.array([1.,0,0])*(np.cos(a)*.245)[None,:,None]+n_[:,None]*(np.sin(a)*.25)[None,:,None]; face(g,P_,'tilej',(0,0,1),uv=np.stack([np.stack([np.full(5,l/.92),a*.25],1) for l in ln]),smooth=True,rnd=r3.uniform(.05,.95))
                    inst('tip',T(C[0]+[0,s*.05,.02]))
        if not fine:
            q=vs[::2]
            for s in(-1,1):
                k=np.array([1,-s,1.]) if s>0 else np.ones(3)
                for x in xs[::2]: C=skin(x,q)*k; face(g,np.stack([C+[-.42,0,-.02],C+[0,0,.36],C+[.42,0,-.02]],1),'tilej',(0,0,1),rnd=r3.uniform(.1,.9))
        if fine:
            m=M(); a=np.linspace(0,np.pi,4); d=np.array([0,4.75]); face(m,np.array([[(u,np.cos(q)*.24,np.sin(q)*.25) for q in a] for u in d]),'tilej',(0,0,1),uv=np.array([[(u/.92,q*.25) for q in a] for u in d]),smooth=True); m.add(np.r_[[(4.75,0,0)],[(4.75,np.cos(q)*.27,np.sin(q)*.27) for q in np.linspace(-np.pi,np.pi,9)[:-1]]],[[0,1+i,1+(i+1)%8] for i in range(8)],None,I['tilecj'],.05); lib('rib_x',m)
            m=M(); q=np.arange(10)/10*2*np.pi
            for o in(-1,1): m.add(np.r_[[(0,o*.10,0)],np.c_[np.cos(q)*.30,np.full(10,o*.10),np.sin(q)*.30]],[[0,1+i,1+(i+1)%10][::1 if o<0 else -1] for i in range(10)],None,I['tilecj'],.05)
            lathe_=np.c_[np.cos(q)*.30,np.sin(q)*.30]; m.add(np.r_[np.c_[lathe_[:,0],np.full(10,-.10),lathe_[:,1]],np.c_[lathe_[:,0],np.full(10,.10),lathe_[:,1]]],[[i,10+i,10+(i+1)%10,(i+1)%10] for i in range(10)],None,I['tilecj'],.1)
            u=np.linspace(-1,1,7); top=np.c_[.385+u*.20,.02+0*u]; bot=np.c_[.385+u*.20,-.12-.20*np.cos(u*np.pi/2)**.8]; extrude(m,np.r_[top,bot[::-1]],.12,I['tilecj']); lib('tip',m)
        # eaves: a pale band under the tiles, a broad flat underside, then the dark ceiling with its rafters
        xe=np.linspace(-LX+.25,LX-.25,23); v1=1-(DY-6.2)/DY
        for s in(-1,1):
            k=np.array([1,-s,1.]) if s>0 else np.ones(3); o=np.array([0,-s,0]) if s>0 else np.array([0,1.,0]); E0=skin(xe,0.)*k+[0,0,-.28]; row=[E0+o*.10,E0+o*.32-[0,0,1.0],E0+o*.62-[0,0,1.12]]; face(g,np.stack(row[:2]),'white',(0,s,0)); face(g,np.stack([E0+[0,0,.22],E0+o*.10]),'dark',(0,0,-1))
            face(g,np.stack([row[1],row[2],row[2]+o*5.4+[0,0,.05]]),'concrete',(0,0,-1)); face(g,np.stack([row[2]+o*5.4+[0,0,.05],row[2]+o*5.5+[0,0,1.5]]),'dark',(0,-s,0))
            q=np.linspace(.13,.97,7); face(g,np.stack([skin(np.linspace(-49,49,5),v,2.5) for v in q])*k,'blackmetal',(0,0,-1),smooth=True)
            if fine: [[beam(g,a,b,.34,.85,'concrete') for a,b in zip(R_[:-1],R_[1:])] for x in np.arange(-46.5,46.6,1.55) for R_ in[skin(x,np.linspace(.14,.96,5),2.1)*k]]
            for e in(-1,1):   # verge boards
                q=np.linspace(0,1,13); a=skin(e*(LX-.25),q)*k-[0,0,.72]; face(g,np.stack([a,a-[e*.25,0,1.25]],1),'white',(e,0,0),smooth=True); face(g,np.stack([a-[e*.25,0,1.25],a-[e*5.2,0,1.45]],1),'concrete',(0,0,-1),smooth=True); face(g,np.stack([a-[e*5.2,0,1.45],a-[e*5.2,0,-.2]],1),'dark',(-e,0,0))
        # ridges
        S_=np.array([(-.80,-1.0),(.80,-1.0),(.80,1.55),(1.0,1.60),(1.0,2.35),(-1.0,2.35),(-1.0,1.60),(-.80,1.55)]); C=skin(np.linspace(-44.5,44.5,15),1.)*[1,0,1]; sweep(g,S_,C,I['white']); [face(g,np.stack([C+[0,e*1.35,-.95],C+[0,e*1.35,-.15],C+[0,e*.7,.05]]),'tilecj',(0,e,.4)) for e in(-1,1)]
        for e in(-1,1):
            c=skin(e*48.6,1.); box(g,(c[0],0,c[2]+1.1),(9.0,2.3,5.2),0,I['white']); box(g,(c[0]-e*.2,0,c[2]+3.85),(8.0,1.5,.35),0,I['white']); lathe_m=M(); lathe(lathe_m,[(1.15,0),(1.15,.35)],14,I['concrete']); g.merge(lathe_m,frame((e*53.0,0,c[2]+2.5),(0,1,0),(0,0,1),(1,0,0)) if e>0 else frame((e*53.0-.35,0,c[2]+2.5),(0,1,0),(0,0,1),(1,0,0)))
            for s in(-1,1):
                k=np.array([1,-s,1.]) if s>0 else np.ones(3); q=np.linspace(.085,.985,12); C=skin(e*SPAN,q)*k; sweep(g,np.array([(-.72,-.5),(.72,-.5),(.72,1.35),(.88,1.42),(.88,1.95),(-.88,1.95),(-.88,1.42),(-.72,1.35)]),C,I['white'],smooth=False); a=C[0]; box(g,(a[0],a[1]+s*.45,a[2]+.85),(1.9,1.5,2.5),0,I['white']); box(g,(a[0],a[1]+s*1.5,a[2]+.35),(1.5,.9,1.3),0,I['white'])
        # gables: a dark board with a window high under the ridge, open below
        for e in(-1,1):
            q=np.linspace(.56,.99,6); a=skin(e*45.8,q,2.6); P_=np.r_[a[:,1:],(a[:,1:]*[-1,1])[::-1]]; A=frame((e*45.8,0,0),(0,e*1.,0),(-e*1.,0,0),(0,0,1.)); extrude(g,P_*[e,1] if e<0 else P_,.4,I['blackmetal'],T=A)
            for u in(-3.,0,3.): box(g,(u,-.25,38.2),(2.4,.12,3.4),0,I['glass'],T=A); [box(g,(u+w,-.34,38.2),(.26,.2,3.9),0,I['white'],T=A) for w in(-1.35,1.35)]
            [box(g,(0,-.34,z),(9.2,.2,.28),0,I['white'],T=A) for z in(36.4,40.)]; box(g,(e*45.3,0,33.0),(1.2,34,1.5),0,I['white'])
        # columns, capitals, beams
        lib('cap',blossom()); seg=14 if fine else 8
        for x in X:
            for y in(-29.,-21.4,21.4,29.): z0=FL+(2.9 if abs(x)>30 and y<-20 else 0); pillar(g,x,y,z0,FL+15.,1.08,seg); inst('cap',T((x,y,FL+15.)))
            for y in(-9.,9.):
                if abs(x)>10 or y>0: pillar(g,x,y,FL,FL+23.,1.12,seg); inst('cap',T((x,y,FL+23.)))
        A_=sorted(X)
        for y in(-29.,-21.4,21.4,29.):
            for a,b in zip(A_[:-1],A_[1:]): c=(a+b)/2; w=b-a-1.75; box(g,(c,y,FL+12.5),(w,1.25,.82),0,I['white']); box(g,(c,y,FL+13.66),(w,1.34,1.46),0,I['white'])
            box(g,(0,y,FL+18.2),(97,1.5,1.1),0,I['blackmetal'])
        for y in(-9.,9.): box(g,(0,y,FL+20.4),(92,1.2,1.6),0,I['white']); box(g,(0,y,FL+26.3),(97,1.5,1.2),0,I['blackmetal'])
        for x in X: [box(g,(x,s*25.2,FL+13.4),(1.1,6.2,1.7),0,I['white']) for s in(-1,1)]; [box(g,(x,s*15.2,FL+14.),(1.0,11.2,1.6),0,I['white']) for s in(-1,1)]; [beam(g,(x,s*22,FL+18.),(x,s*9.6,FL+25.6),1.0,1.2,'blackmetal') for s in(-1,1)]
        rod(g,(-49,-31.4,FL+18.7),(49,-31.4,FL+18.7),.10,'white',4); nameboard(g,-30.6,FL+15.95) if fine else (box(g,(0,-30.6,FL+15.95),(9.2,.3,2.25),0,I['signbg']))
        if fine:   # lattice above the beams, front and back
            for y in(-28.,28.):
                for a,b in zip(A_[:-1],A_[1:]): [box(g,(x,y,FL+16.),(.13,.10,3.2),0,I['blackmetal']) for x in np.arange(a+1.6,b-1.3,.62)]; [box(g,((a+b)/2,y,z),(b-a-2.,.10,.13),0,I['blackmetal']) for z in np.arange(FL+14.8,FL+17.6,.62)]
        # inside: floor, relief wall, the group of figures, stone rooms at both ends with glazed fronts
        for s in(-1,1):
            x0,x1=sorted((s*31.,s*46.6)); H.ashlar(g,np.eye(4),x0,x1,-16.,27.,FL-.2,FL+10.4,'granite','concrete'); box(g,(s*39,-16.15,FL+6.9),(12.4,.3,7.),0,I['glass'])
            if fine: [box(g,(s*39+u,-16.34,FL+6.9),(.16,.14,7.),0,I['blackmetal']) for u in np.linspace(-6.2,6.2,8)]; [box(g,(s*39,-16.34,FL+z),(12.4,.14,.16),0,I['blackmetal']) for z in(3.4,5.6,7.9,10.3)]
        H.ashlar(g,np.eye(4),-30.9,30.9,24.6,26.,FL-.2,FL+11.2,'granite','granite')
        if fine:
            rr=np.random.default_rng(3); [box(g,(x,24.5,FL+z),(rr.uniform(.8,2.2),.22,rr.uniform(1.4,3.2)),0,I['granite']) for x in np.arange(-26,26.1,2.4) for z in[3.2+2.2*abs(np.sin(x*.31))+rr.uniform(-.4,.4)]]
        g.merge(patriots(9000 if fine else 1500),T((0,9.,FL+1.5),s=5.2)); fine and [box(g,(-30.86,-2,FL+5.4),(.10,10.4,7.),0,I['white']),g.merge(_banner(9.6),frame((-30.78,-2.,FL+5.4),(0,1.,0),(-1.,0,0),(0,0,1.)))]; H.ashlar(g,np.eye(4),-6.6,6.8,4.6,13.4,FL-.1,FL+1.5,'granite','slab')
        # terrace with a notch for the steps
        top=[(-54,-67),(-30.2,-67),(-27.2,-52),(27.2,-52),(30.2,-67),(54,-67),(54,-44),(63.4,-44),(63.4,34),(-63.4,34),(-63.4,-44),(-54,-44)]; bot=[(x*1.012,y-(1.1 if y<-60 else 0)) for x,y in top]
        taper(g,[(*p,-3.) for p in bot],[(*p,FL) for p in top],'granite'); fl=lambda x0,x1,y0,y1:grid(g,np.array([[(x,y,FL) for x in np.linspace(x0,x1,max(2,int((x1-x0)/(3.2 if fine else 8))+1))] for y in np.linspace(y0,y1,max(2,int((y1-y0)/(3.2 if fine else 8))+1))]),I['blockpaver'],uv=np.array([[(x,y) for x in np.linspace(x0,x1,max(2,int((x1-x0)/(3.2 if fine else 8))+1))] for y in np.linspace(y0,y1,max(2,int((y1-y0)/(3.2 if fine else 8))+1))]),smooth=False,flip=False); fl(-54,54,-52,-44); fl(-63.4,63.4,-44,34); [poly3(g,[(q[0],q[1],FL) for q in(P_ if s>0 else [(-x,y) for x,y in P_][::-1])],'blockpaver') for s in(-1,1) for P_ in[[(30.2,-67),(54,-67),(54,-52),(27.2,-52)]]]
        n1,n2=19,23; r=FL/(n1+n2); y=-52.
        for i in range(n1+n2):
            d=.355 if i!=n1-1 else 4.7; w=27.25+(-52-y)/20*3.6; z=FL-r*(i+1); cuts=np.r_[-w,np.sort(r3.uniform(-w*.9,w*.9,7 if fine else 0)),w]; [box(g,((a+b)/2,y-d/2+.1,z-.53),(b-a,d+.2,.98),0,I['steel']) for a,b in zip(cuts[:-1],cuts[1:])]; [box(g,((a+b)/2,y-d/2+.08,z-.022),(b-a-.02,d+.22,.045),0,I['ashlar']) for a,b in zip(cuts[:-1],cuts[1:])]; y-=d
        for s in(-1,1):   # walls that close the flight below the terrace
            P_=np.array([(-66.5,FL),(-66.5,-1.),(-74.2,-1.),(-74.2,.7),(-68.,FL-.35)]); x0,x1=sorted((s*30.6,s*33.2)); V=np.array([(x+(s*.35 if q>-67 else s*.9 if q<-72 else s*.5),q,z) for x in(x0,x1) for q,z in P_]); n=len(P_); t_=[[int(i) for i in t] for t in tri(P_)[0]]
            for o,x in((0,x0),(n,x1)): [poly3(g,V[[i+o for i in t]] if (np.cross(V[t[1]+o]-V[t[0]+o],V[t[2]+o]-V[t[0]+o])[0]>0)==(o>0) else V[[i+o for i in t[::-1]]],'granite') for t in t_]
            [poly3(g,[V[i],V[(i+1)%n],V[n+(i+1)%n],V[n+i]] if np.dot(np.cross(V[(i+1)%n]-V[i],V[n+i]-V[i]),(V[i]+V[(i+1)%n])/2-V[:n].mean(0))>0 else [V[n+i],V[n+(i+1)%n],V[(i+1)%n],V[i]],'granite') for i in range(n)]
        # sloping relief panel in the middle of the upper flight and the plinth before it
        taper(g,[(-5.6,-61.4,3.),(5.6,-61.4,3.),(5.2,-52.,3.),(-5.2,-52.,3.)],[(-5.2,-60.6,FL-2.3),(5.2,-60.6,FL-2.3),(4.8,-52.6,FL+.12),(-4.8,-52.6,FL+.12)],'granite','granite'); box(g,(0,-62.,4.35),(12.2,1.3,1.1),0,I['white'])
        if fine:
            for i in range(26): u=r3.uniform(-4.2,4.2); q=r3.uniform(.12,.88); lathe(g,[(.62,-.06),(.45,.05),(.02,.09)],8,I['granite'],sx=r3.uniform(.7,1.5),sy=.55,c=(u,-60.6+8*q,FL-2.3+2.42*q),cap=False)
        # raised platforms under the outer bays, with four slits each
        for s in(-1,1):
            q=[(28.2,-41.8),(47.6,-41.8),(47.6,-16),(28.2,-16)]; u=[(28.7,-40.6),(47.6,-40.6),(47.6,-16),(29.2,-16)]; fl=lambda P,z:[(s*x,y,z) for x,y in(P if s>0 else P[::-1])]; taper(g,fl(q,FL-.1),fl(u,FL+2.9),'granite','lawn'); taper(g,fl([(28.7,-40.6),(47.6,-40.6),(47.6,-40.),(28.7,-40.)],FL+2.8),fl([(28.7,-40.6),(47.6,-40.6),(47.6,-40.),(28.7,-40.)],FL+3.5),'granite','granite')
            [box(g,(s*(39.5+u),-41.05,FL+1.75),(.55,.5,1.7),0,I['dark'],T=None) for u in(-4.6,-1.6,1.4,4.4)]
            # leaning stone mass at each end, a lower upright block behind it
            q=[(46.6,-47.),(63.4,-47.),(63.4,6.),(46.6,6.)]; u=[(46.6,-33.5),(55.4,-33.5),(55.4,2.),(46.6,2.)]; taper(g,fl(q,FL-.05),fl(u,FL+11.6),'granite','concrete'); u=[(46.6,2.),(60.,2.),(60.,32.),(46.6,32.)]; taper(g,fl(u,FL-3.),fl(u,FL+7.8),'granite','concrete'); [box(g,(s*60.,y,FL+5.2),(.3,1.1,1.6),0,I['glass']) for y in(8,11,18,21)]
            [box(g,(s*(50+a),-27+b,FL+12.4),(1.5,1.5,1.7),0,I['granite']) for a,b in((0,0),(2.1,0),(0,2.4),(2.1,2.4)) if fine]
            # circular planters at the front corners, one of them round a glazed lift
            c=(s*46.,-61.2,0); prism(g,[(c[0]+np.cos(a)*5.4,c[1]+np.sin(a)*5.4) for a in np.arange(20)/20*2*np.pi],FL-.1,FL+1.0,'granite','stone'); prism(g,[(c[0]+np.cos(a)*4.5,c[1]+np.sin(a)*4.5) for a in np.arange(16)/16*2*np.pi],FL,FL+1.03,'granite','lawn' if s>0 else 'blockpaver')
            if s<0: lathe(g,[(2.0,FL+1),(2.0,FL+6.6)],14,I['pane'],c=c,cap=False); [rod(g,(c[0]+np.cos(a)*2.05,c[1]+np.sin(a)*2.05,FL+1),(c[0]+np.cos(a)*2.05,c[1]+np.sin(a)*2.05,FL+6.6),.07,'white',4) for a in np.arange(8)*np.pi/4]; lathe(g,[(2.05,FL+3.6),(2.12,FL+3.7),(2.05,FL+3.8)],14,I['white'],c=c,cap=False); lathe(g,[(2.0,FL+6.5),(2.7,FL+6.7),(2.7,FL+7.25),(.3,FL+7.4)],14,I['copper'],c=c)
            else: [lathe(g,[(.2,FL+.9),(1.25,FL+1.5),(1.35,FL+2.2),(.8,FL+2.9),(.05,FL+3.1)],10,I['grass'],c=(c[0]+a,c[1]+b,0),sx=k_,sy=k_) for a,b,k_ in((0,0,1.1),(1.7,.6,.7),(-1.4,1.0,.75),(.3,-1.7,.7))]
            # rails and flags
            for a,b in(((s*30.8,-66.4),(s*53.4,-66.4)),((s*53.4,-66.4),(s*53.4,-48))):
                a,b=np.array(a),np.array(b); m_=max(2,int(np.linalg.norm(b-a)/(2.2 if fine else 5))); Q=[(*(a+(b-a)*i/m_),FL) for i in range(m_+1)]; [box(g,(p[0],p[1],FL+.5),(.09,.09,1.),0,I['white']) for p in Q]; [beam(g,(*p[:2],FL+h),(*q_[:2],FL+h),.08,.08,'white') for p,q_ in zip(Q[:-1],Q[1:]) for h in(.55,1.)]
            for y0,y1,z0,z1 in((-52.4,-58.2,FL,FL-r*17),(-63.6,-71.0,FL-r*20,.2)): rod(g,(s*21,y0,z0+.95),(s*21,y1,z1+.95),.05,'steel',5); [rod(g,(s*21,y0+(y1-y0)*t,z0+(z1-z0)*t-.1),(s*21,y0+(y1-y0)*t,z0+(z1-z0)*t+.95),.04,'steel',4) for t in(0,.5,1)]
            if flags:
                for i in range(6): x=s*(31.6+i*3.5); rod(g,(x,-49.,FL),(x,-49.,FL+7.2),.06,'white',6 if fine else 4); (g.merge(_flag(2.1,fine,i*1.3+s),T((x+.06,-49.,FL+6.4))) if fine else box(g,(x+1.1,-49.,FL+6.4),(2.1,.03,1.4),0,I['white']))
                rod(g,(s*37.6,-55.6,FL),(s*37.6,-55.6,FL+16.),.13,'white',8 if fine else 5); lathe(g,[(.05,FL+16),(.22,FL+16.2),(.04,FL+16.45)],8,I['gold'],c=(s*37.6,-55.6,0)); 
                if s<0: g.merge(_flag(4.2,fine,.6),T((-37.45,-55.6,FL+14.4)))
                else: box(g,(37.75+2.1,-55.6,FL+14.5),(4.2,.05,2.8),0,I['navy']); [box(g,(37.75+2.1+u,-55.66+.12*(o>0),FL+14.5+w),(a,.02,b),0,I['white']) for o in(0,1) for u,w,a,b in((-.3,.45,.7,.16),(.1,.2,.7,.16),(-.1,-.55,2.2,.26))]
    return F,N,[pt('yongmaru',12,-1.2,RIDGE+1.2,(0,-1,.2)),pt('naerimmaru',SPAN,-20,float(skin(SPAN,.48)[2])+2.2,(.3,-1,.5)),pt('changbang',-15,-29.8,FL+13.5)]
# ------------------------------------------------------------------ the monument
def nation_tower(h=51.3):
    """two hands of stone rising side by side: inner edges that step back course by course, outer edges that swell into a pleated wing, a carved panel between them over the way through"""
    S=H.Scene(); g=S.g('b'); lv=[0,4.6,10,17,20.5,24,27.4,30.8,34.2,37.5,40.8,44,47.2,h]; inn=[1.45,1.45,.95,1.25,1.6,1.95,2.3,2.62,2.92,3.2,3.45,3.66,3.84]; dep=lambda z:3.15-.85*z/h; out=lambda z:5.65 if z<29 else 5.65-.85*(z-29)/(h-29)
    for s in(-1,1):
        o=lambda P:[(s*x,y,z) for x,y,z in(P if s>0 else P[::-1])]
        for z0,z1,i in zip(lv[:-1],lv[1:],inn): f=lambda z,dz=0.:[(i,-dep(z),z+dz),(out(z),-dep(z),z),(out(z),dep(z),z),(i,dep(z),z+dz)]; taper(g,o(f(z0-(2 if z0==0 else 0))),o(f(z1,-1.1 if z1==h else 0.)),'granite','granite')
        # the wing: a wedge that springs from the outer side, stepped underneath like folded cloth
        zz=np.linspace(4.2,8.6,9); a=np.linspace(.55,4.1,9)
        for i in range(8): k=lambda r,z:[(out(z)-.02,-dep(z)+.04,z),(out(z)+r,-.5,z),(out(z)+r,.5,z),(out(z)-.02,dep(z)-.04,z)]; taper(g,o(k(a[i],zz[i])),o(k(a[i]+.10,zz[i+1])),'granite','granite'); poly3(g,o(k(a[i],zz[i]))[::-1],'granite')
        q=[(z,4.1*(1-((z-8.6)/21.)**.92)) for z in np.linspace(8.6,29.6,8)]
        for (z0,r0),(z1,r1) in zip(q[:-1],q[1:]): k=lambda r,z,t:[(out(z)-.02,-dep(z)+.04,z),(out(z)+r,-t,z),(out(z)+r,t,z),(out(z)-.02,dep(z)-.04,z)]; taper(g,o(k(r0,z0,.5*r0/4.1+.02)),o(k(max(r1,.01),z1,.5*max(r1,0)/4.1+.02)),'granite')
    H.ashlar(g,np.eye(4),-2.55,2.55,-3.5,3.5,5.0,10.0,'granite','granite'); H.ashlar(g,np.eye(4),-1.46,1.46,-2.9,2.9,-.4,.02,'granite','blockpaver')
    for e in(-1,1):   # frames of the carvings
        [box(g,(x,e*3.56,7.5),(.22,.16,4.9),0,I['granite']) for x in(-2.42,2.42)]; [box(g,(0,e*3.56,z),(4.9,.16,.22),0,I['granite']) for z in(5.12,9.88)]
    for k in range(14):   # front: lines that whirl round the two halves of the taegeuk
        a0=k*2*np.pi/14; r=np.linspace(.42,3.3,16); a=a0+1.55*np.log(r/.42); P_=np.c_[r*np.cos(a),0*r-3.52,7.5+r*np.sin(a)]; P_=P_[(np.abs(P_[:,0])<2.28)&(np.abs(P_[:,2]-7.5)<2.28)]
        if len(P_)>2: sweep(g,np.array([(-.12,0),(0,.13),(.12,0)]),P_,I['granite'],up=(0,-1.,0),cap=False)
    t=np.linspace(-1,1,13); [sweep(g,np.array([(-.10,0),(0,.14),(.10,0)]),np.c_[c*.42*np.sin((t+1)*np.pi/2)*1.,0*t-3.52,7.5+.42*t],I['granite'],up=(0,-1.,0),cap=False) for c in(1,)]
    for k in range(5):    # back: the rose of Sharon
        a=np.pi/2+k*2*np.pi/5; u=np.linspace(-1,1,5); c=np.array([np.cos(a),np.sin(a)]); n=np.array([-c[1],c[0]]); P_=np.array([[(*(c*r+n*w*x)[:1],3.52+.20*np.sin(min(1.,(r-.2)/1.9)*np.pi)*(1-.45*x*x)+.05,7.5+(c*r+n*w*x)[1]) for x in u] for r,w in((.25,.12),(.8,.62),(1.4,.98),(1.9,.80),(2.15,.25))]); face(g,P_,'granite',(0,1.,0),smooth=True)
    lathe_=M(); lathe(lathe_,[(.34,0),(.26,.3),(.10,.42)],10,I['granite']); g.merge(lathe_,frame((0,3.5,7.5),(1.,0,0),(0,0,-1.),(0,1.,0)))
    return S,None,[]
# ------------------------------------------------------------------ exhibition halls
def exhibition(ring,mods,h=6.2,doors=(),low=()):
    """windowless stone blocks stepping up to flat-topped roofs with a skylight on each. ring: outline on the ground; mods: middle of each roof; doors: [x, y, bearing, width]; low: outlines of the low passages between two halls"""
    from shapely.geometry import Polygon,box as rect
    S=H.Scene(); g=S.g('b'); q=np.array(ring,float); q=q if area(q)>0 else q[::-1]; prism(g,q,-3.,h,'granite','concrete'); n=len(q); A,B=13.7,8.9; M_=np.array(mods,float); at=lambda x,y,F:frame((x,y,0),(-np.sin(np.radians(F)),np.cos(np.radians(F)),0),(-np.cos(np.radians(F)),-np.sin(np.radians(F)),0),(0,0,1.))
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); d=(b-a)/max(L,1e-6); W=frame((*a,0),(*d,0),(-d[1],d[0],0),(0,0,1.)); box(g,(L/2,.12,h+.28),(L+.02,.36,.56),0,I['ashlar'],T=W); box(g,(L/2,-.05,h-.55),(L,.12,.14),0,I['concrete'],T=W)
        if L>8: k=int((L-2)/2.1); box(g,(L/2,.02,1.05),(L-1.6,.10,1.1),0,I['glass'],T=W); [box(g,(1+(L-2)*(j+.5)/k,-.03,1.05),(.5,.16,1.1),0,I['ashlar'],T=W) for j in range(k)]
        if L>5: [box(g,(x,.02,h*.52),(.55,.10,h*.55),0,I['glass'],T=W) for x in(.9,L-.9)]
    for i,(x,y) in enumerate(M_):
        e=[A,A,A,A]   # -x +x -y +y: shorter towards a neighbour
        for j,(u,v) in enumerate(M_):
            if j!=i and abs(u-x)<32 and abs(v-y)<4: e[1 if u>x else 0]=min(A,abs(u-x)/2-.25)
            if j!=i and abs(v-y)<32 and abs(u-x)<4: e[3 if v>y else 2]=min(A,abs(v-y)/2-.25)
        lo=[(x-e[0],y-e[2]),(x+e[1],y-e[2]),(x+e[1],y+e[3]),(x-e[0],y+e[3])]; up=[(x-min(B,e[0]-1),y-min(B,e[2]-1)),(x+min(B,e[1]-1),y-min(B,e[2]-1)),(x+min(B,e[1]-1),y+min(B,e[3]-1)),(x-min(B,e[0]-1),y+min(B,e[3]-1))]
        prism(g,lo,h-.1,h+2.1,'granite','granite'); taper(g,[(*p,h+2.1) for p in lo],[(*p,h+6.) for p in up],'ashlar','concrete'); c=np.array(up); w,d=np.ptp(c[:,0]),np.ptp(c[:,1]); m_=c.mean(0); [box(g,(m_[0],m_[1]+s*(d/2-.2),h+6.3),(w,.4,.6),0,I['ashlar']) for s in(-1,1)]; [box(g,(m_[0]+s*(w/2-.2),m_[1],h+6.3),(.4,d-.8,.6),0,I['ashlar']) for s in(-1,1)]
        box(g,(x,y,h+6.35),(9.4,9.4,.9),0,I['white']); a=4.5; V=np.array([(x-a,y-a,h+6.8),(x+a,y-a,h+6.8),(x+a,y+a,h+6.8),(x-a,y+a,h+6.8),(x-a*.0-2.2,y,h+8.2),(x+2.2,y,h+8.2)]); [poly3(g,[V[k] for k in f],'pane') for f in((0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4))]; [beam(g,V[a_],V[b_],.16,.12,'white') for a_,b_ in((0,4),(1,5),(2,5),(3,4),(4,5))]; [beam(g,(x+t,y+s*a,h+6.85),(x+np.clip(t,-2.2,2.2),y,h+8.25),.10,.08,'white') for t in(-2.2,0,2.2) for s in(-1,1)]
    P_=Polygon(q).buffer(0)
    for i in range(len(M_)):
        for j in range(i):
            c=(M_[i]+M_[j])/2; d=np.abs(M_[i]-M_[j])
            if np.hypot(*d)<32: w,l=(min(d[0]-20,5.),17.) if d[0]>d[1] else (17.,min(d[1]-20,5.)); H.ashlar(g,np.eye(4),c[0]-abs(w)/2,c[0]+abs(w)/2,c[1]-abs(l)/2,c[1]+abs(l)/2,h-.1,h+4.4,'granite','concrete')
    for x,y,F,w in doors:   # entrance: a deep porch under a plain slab
        W=at(x,y,F); box(g,(0,-.10,2.3),(w,.5,4.6),0,I['dark'],T=W); box(g,(0,-2.4,5.1),(w+3,5.4,1.1),0,I['ashlar'],T=W); [box(g,(s*(w/2+.9),-2.4,2.),(1.2,5.2,5.4),0,I['ashlar'],T=W) for s in(-1,1)]; [box(g,(u,-.42,1.9),(.14,.16,3.8),0,I['steel'],T=W) for u in np.linspace(-w/2+.4,w/2-.4,max(3,int(w/1.7)))]; box(g,(0,-.4,3.85),(w-.6,.18,.18),0,I['steel'],T=W); H.ashlar(g,W,-w/2-1.6,w/2+1.6,-7.,.2,-2.6,.12,'granite','slab')
    for r in low: r=np.array(r,float); prism(g,r,-3.,4.2,'granite','concrete')
    return S,None,[]
def domed_theatre(ring,r=14.7):
    S=H.Scene(); g=S.g('b'); q=np.array(ring,float); prism(g,q,-3,5.4,'granite','concrete'); lathe(g,[(17.2,5.3),(17.2,8.2),(15.6,8.9)],14,I['white'],cap=False,smooth=False); m=40; a=np.arange(m+1)/m*2*np.pi; ph=np.linspace(0,np.pi/2,7); P_=np.array([[(np.cos(t)*r*np.cos(p),np.sin(t)*r*np.cos(p),8.6+4.2*np.sin(p)) for t in a] for p in ph]); face(g,P_,'sheetroof',(0,0,1.),smooth=True,rnd=(11.5)/16)
    V=np.array([(np.cos(t)*17.2,np.sin(t)*17.2) for t in a]); [poly3(g,[(*V[i],5.3),(*V[i+1],5.3),(*V[i+1],8.2),(*V[i],8.2)],'white') for i in range(m)]; [poly3(g,[(*V[i],8.2),(*V[i+1],8.2),(*(V[i+1]*.86),8.75),(*(V[i]*.86),8.75)],'white') for i in range(m)]
    for i in range(0,m,2): C=np.array([(np.cos(a[i])*(r+.06)*np.cos(p),np.sin(a[i])*(r+.06)*np.cos(p),8.66+4.24*np.sin(p)) for p in ph]); sweep(g,np.array([(-.09,-.05),(.09,-.05),(.09,.10),(-.09,.10)]),C,I['white'],cap=False)
    lathe(g,[(.9,12.7),(.9,13.2),(.1,13.6)],10,I['white']); return S,None,[]
def open_theatre(r0=23.,r1=45.,half=50.,rows=11,rise=5.2,F=90.):
    """fan of brick benches climbing away from a round stage, two red aisles, white walls at the ends. origin: middle of the straight front, F: bearing of the fan"""
    S=H.Scene(); g=S.g('b'); f=np.radians(F); m=26; a=np.radians(np.linspace(-half,half,m+1))+f; P=lambda r,t,z:(r*np.cos(t),r*np.sin(t),z); aisle={7,8,17,18}
    for k in range(rows):
        R0,R1=r0+(r1-r0)*k/rows,r0+(r1-r0)*(k+1)/rows; z0,z1=rise*k/rows,rise*(k+1)/rows
        for i in range(m): c='brickred' if i in aisle else 'brickwall'; poly3(g,[P(R0,a[i],z0),P(R0,a[i+1],z0),P(R0,a[i+1],z1),P(R0,a[i],z1)][::-1],c); poly3(g,[P(R0,a[i],z1),P(R1,a[i],z1),P(R1,a[i+1],z1),P(R0,a[i+1],z1)],c)
        if k%2: [box(g,(0,0,0),(.42,(R0)*(a[1]-a[0])*.96,.10),0,I['timber'],T=T(P(R0+.45,(a[i]+a[i+1])/2,z1+.05),rz=(a[i]+a[i+1])/2)) for i in range(m) if i not in aisle]
    for i in range(m): poly3(g,[P(r1,a[i],-2),P(r1,a[i+1],-2),P(r1,a[i+1],rise+.5),P(r1,a[i],rise+.5)],'granite'); poly3(g,[P(r1-.5,a[i],rise),P(r1-.5,a[i],rise+.5),P(r1-.5,a[i+1],rise+.5),P(r1-.5,a[i+1],rise)],'granite'); poly3(g,[P(r1-.5,a[i],rise+.5),P(r1,a[i],rise+.5),P(r1,a[i+1],rise+.5),P(r1-.5,a[i+1],rise+.5)],'granite')
    for s,t in((-1,a[0]),(1,a[-1])):
        n=np.array([-np.sin(t),np.cos(t)])*s; A_,B_=np.array(P(r0-3,t,0))[:2],np.array(P(r1,t,0))[:2]; lo=[(*A_,-2),(*B_,-2),(*(B_+n*1.1),-2),(*(A_+n*1.1),-2)]; hi=[(*A_,1.3),(*B_,rise+1.1),(*(B_+n*1.1),rise+1.1),(*(A_+n*1.1),1.3)]; taper(g,lo if s<0 else lo[::-1],hi if s<0 else hi[::-1],'white','white')
    n,v=np.array([np.cos(f),np.sin(f)]),np.array([np.sin(f),-np.cos(f)]); E_=[np.array(P(r1,t,0))[:2] for t in(a[0],a[-1])]; front=[v*34.,-v*34.]; floor=[front[0]*1.,E_[0],*[np.array(P(r0,t,0))[:2] for t in a],E_[1],front[1]*1.]; prism(g,floor if area(np.array(floor))>0 else floor[::-1],-1.,.10,'granite','brickwall')
    for p,q in zip(front,E_): u=(q-p)/np.linalg.norm(q-p); L=np.linalg.norm(q-p); box(g,(0,0,.9),(L,.7,2.6),0,I['white'],T=T((*((p+q)/2),0),rz=np.arctan2(u[1],u[0])))
    box(g,(0,0,.02),(.8,68.,.5),0,I['granite'],T=T((0,0,0),rz=f)); return S,None,[]
# ------------------------------------------------------------------ flags, bridge, awnings, gatehouse, aircraft
def _cloth(m,w,h,fine,ph):
    """the national flag in a light wind, both sides, hoisted at x = 0 with its middle at z = 0"""
    n=8 if fine else 2; at=lambda x,z:np.array([x-.05*w*(x/w)**2,.10*w*np.sin(x/w*4.4+ph)*(x/w)**.7-.04*z,z-.10*w*(x/w)**1.6]); X=np.linspace(0,w,n+1); wv=lambda x,z:(lambda i:(lambda f:at(X[i],z)*(1-f)+at(X[i+1],z)*f)((x-X[i])/(X[i+1]-X[i])))(int(np.clip(x/w*n,0,n-1))); t=np.arctan2(2,3); R_=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); d=h/2
    for i in range(n): V=[wv(X[i],-h/2),wv(X[i+1],-h/2),wv(X[i+1],h/2),wv(X[i],h/2)]; m.add(np.array(V),[[0,1,2,3],[3,2,1,0]],None,I['white'],.5)
    def put(q,mat,o):
        q=np.asarray(q,float); C=np.array([wv(u+w/2,v) for u,v in q]); e=(.016 if fine else .035)*o; k=len(q); [m.add(C+[0,s*e,0],[[0,i,i+1][::1 if s<0 else -1] for i in range(1,k-1)],None,I[mat],.5) for s in(-1,1)]
    def disc(c,r,a0,a1,k,mat,o):
        t_=np.linspace(a0,a1,k+1); q=[(0.,0.)]+[(f*np.cos(b),f*np.sin(b)) for f in((.5,1.) if fine else (1.,)) for b in t_]; C=np.array([wv(*((R_@np.array([c+r*u,r*v]))+[w/2,0])) for u,v in q]); F=[[0,1+i,2+i] for i in range(k)]+([[1+i,k+2+i,k+3+i,2+i] for i in range(k)] if fine else [])
        [m.add(C+[0,s*(.012 if fine else .035)*o,0],[f[::1 if s<0 else -1] for f in F],None,I[mat],.5) for s in(-1,1)]
    k=8 if fine else 4; disc(0,d/2,0,np.pi,k,'red',1); disc(0,d/2,np.pi,2*np.pi,k,'blue',1)
    if fine: disc(-d/4,d/4,np.pi,2*np.pi,6,'red',2); disc(d/4,d/4,0,np.pi,6,'blue',2)
    for sx,sy in((-1,1),(1,1),(-1,-1),(1,-1)):
        e=np.array([np.cos(t)*sx,np.sin(t)*sy]); v=np.array([-e[1],e[0]])
        for i in range(3 if fine else 1): c=e*(d*(.80+.17*i) if fine else d*.97); b=d/16 if fine else d*.16; put([c+e*u+v*z for u,z in((-b,-d/4),(b,-d/4),(b,d/4),(-b,d/4))] if np.cross(e,v)>0 else [c+e*u+v*z for u,z in((-b,-d/4),(-b,d/4),(b,d/4),(b,-d/4))],'dark',1)
def flag_field(cols=20,rows=41,step=1.7,h=4.5,skip=5,seed=3):
    """close ranks of national flags on poles, all blown the same way"""
    F,N=H.Scene(),H.Scene(); r=np.random.default_rng(seed); at=[(i,j) for j in range(rows) for i in range(cols)][:cols*rows-skip]
    for S,fine in((F,False),(N,True)):
        for k in range(4 if fine else 1): m=M(); lathe(m,[(.040,-.4),(.026,h)],5 if fine else 3,I['sheetgrey'],cap=False); c=M(); _cloth(c,1.4,.94,fine,k*1.5); m.merge(c,T((.04,0,h-.58))); fine and lathe(m,[(.02,h),(.07,h+.07),(.01,h+.16)],5,I['gold']); S.lib[f'flag{k}']=('m',m)
        q=np.random.default_rng(seed); S.g('b').add(np.array([(0,0,-.5),(.01,0,-.5),(0,.01,-.5)]),[[0,1,2]],None,I['white'],.5)
        for i,j in at: S.put(f'flag{int(q.integers(4)) if fine else 0}',T(((i-(cols-1)/2)*step+q.uniform(-.06,.06),(j-(rows-1)/2)*step+q.uniform(-.06,.06),q.uniform(-.25,.05)),rz=q.normal(0,.22)))
    return F,N,[]
def taegeuk_bridge(l=44.,w=7.,z=1.35,step=3.1):
    """low white bridge on square piers; round openings with a whirl in the parapet, lotus buds on the posts. runs along y, z: height of the floor over the banks"""
    F,N=H.Scene(),H.Scene(); n=int(round(l/step)); st=l/n
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); box(g,(0,0,z-.35),(w,l,.7),0,I['concrete']); box(g,(0,0,z+.02),(w-1.,l,.08),0,I['slab']); [box(g,(s*(w/2-.1),0,z-.05),(.5,l+.1,.34),0,I['white']) for s in(-1,1)]
        for y in np.arange(-l/2+5,l/2-4,7.4): [box(g,(x,y,z-2.4),(.8,.9,3.6),0,I['concrete']) for x in(-w/2+1,0,w/2-1)]
        m=M(); box(m,(0,0,.62),(.34,.34,1.24),0,I['white']); lathe(m,[(.15,1.24),(.23,1.34),(.24,1.48),(.16,1.68),(.03,1.86)],9 if fine else 5,I['white']); S.lib['bud']=('m',m); m=M(); L_=st-.36
        if fine:
            for e in(-1,1):   # two round openings to a bay, each with an S across it
                c=e*L_/4; a=np.linspace(0,2*np.pi,13)[:-1]; o=np.array([(-L_/4,.12),(L_/4,.12),(L_/4,1.06),(-L_/4,1.06)]); hole=np.c_[.36*np.cos(a),.59+.36*np.sin(a)]; t,v=tri(o,[hole])
                for s in(-1,1): m.add(np.c_[v[:,0]+c,np.full(len(v),s*.09),v[:,1]],[[int(i) for i in (f if (np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0)==(s<0) else f[::-1])] for f in t],None,I['white'],.5)
                m.add(np.r_[np.c_[hole[:,0]+c,np.full(12,-.09),hole[:,1]],np.c_[hole[:,0]+c,np.full(12,.09),hole[:,1]]],[[i,12+i,12+(i+1)%12,(i+1)%12] for i in range(12)],None,I['white'],.5)
                u=np.linspace(-1,1,9); sweep(m,np.array([(-.045,-.08),(.045,-.08),(.045,.08),(-.045,.08)]),np.c_[c+.15*np.sin(u*np.pi),0*u,.59+.37*u],I['white'],up=(0,-1.,0),cap=False)
        else: box(m,(0,0,.25),(L_,.18,.28),0,I['white']); [box(m,(x,0,.6),(.3,.18,.6),0,I['white']) for x in(-L_/2+.15,0,L_/2-.15)]
        box(m,(0,0,1.12),(L_,.26,.16),0,I['white']); box(m,(0,0,.08),(L_,.24,.14),0,I['white']); S.lib['whirl']=('m',m)
        for s in(-1,1): [S.put('bud',T((s*(w/2-.1),-l/2+st*i,z+.1))) for i in range(n+1)]; [S.put('whirl',T((s*(w/2-.1),-l/2+st*(i+.5),z+.1),rz=np.pi/2)) for i in range(n)]
    return F,N,[]
def sails(at=((0,0),(0,11.5)),w=9.,d=8.4,h=4.6):
    """white tent roofs drawn up to a mast at each corner over the deck by the water"""
    S=H.Scene(); g=S.g('b')
    for x,y in at:
        u=np.linspace(-1,1,9); X,Y=np.meshgrid(u,u,indexing='ij'); k=1-.16*(1-Y**2)*np.abs(X)**2; k2=1-.16*(1-X**2)*np.abs(Y)**2; Z=h+1.5*(1-np.maximum(np.abs(X),np.abs(Y)))**.8*.9+.75*np.abs(X*Y)**2; P_=np.stack([x+X*w/2*k,y+Y*d/2*k2,Z],-1); face(g,P_,'white',(0,0,1.),smooth=True); face(g,P_-[0,0,.03],'white',(0,0,-1.),smooth=True)
        for a in(-1,1):
            for b in(-1,1): rod(g,(x+a*(w/2+.1),y+b*(d/2+.1),-.5),(x+a*(w/2+.1),y+b*(d/2+.1),h+1.15),.10,'white',6); rod(g,(x+a*(w/2+.1),y+b*(d/2+.1),h+1.1),(x+a*(w/2+2.2),y+b*(d/2+1.6),0),.02,'steel',3)
        [box(g,(x+a*2.4,y,.45),(.5,5.6,.10),0,I['pine']) for a in(-1,1)]; [box(g,(x+a*2.4,y+b,.2),(.4,.14,.42),0,I['pine']) for a in(-1,1) for b in(-2.4,0,2.4)]
    return S,None,[]
def long_gate(l=88.,d=8.8,h=6.2,bays=9):
    """entrance building: a flat roof on broad piers with openings to walk through and glazed rooms at both ends"""
    S=H.Scene(); g=S.g('b'); H.ashlar(g,np.eye(4),-l/2-1,l/2+1,-d/2-1.2,d/2+1.2,h-1.5,h,'granite','concrete'); H.ashlar(g,np.eye(4),-l/2,l/2,-d/2,d/2,-1.,.12,'granite','slab'); X=np.linspace(-l/2,l/2,bays+1)
    for i,x in enumerate(X): H.ashlar(g,np.eye(4),x-1.1,x+1.1,-d/2,d/2,0,h-1.4,'granite','granite')
    for i,(a,b) in enumerate(zip(X[:-1],X[1:])):
        if i in(0,1,bays-2,bays-1): [box(g,((a+b)/2,y,2.6),(b-a-2.2,.2,4.4),0,I['glass']) for y in(-d/2+.8,d/2-.8)]; [box(g,(x,y,2.6),(.14,.3,4.4),0,I['white']) for x in np.linspace(a+1.2,b-1.2,5) for y in(-d/2+.75,d/2-.75)]
        else: [box(g,((a+b)/2+u,0,.55),(.5,2.2,1.1),0,I['steel']) for u in(-2.2,0,2.2)]
    return S,None,[]
def transport(span=29.,l=19.4):
    """twin-engined transport plane on its tail wheel. nose to -y"""
    S=H.Scene(); g=S.g('b'); m=M(); y=np.array([0,.4,1.3,2.8,4.5,8.5,11.5,14.5,17.2,19.]); r=np.array([.12,.55,.95,1.22,1.30,1.30,1.18,.86,.48,.16]); zc=np.array([-.15,-.12,-.05,0,0,0,.08,.26,.46,.6]); a=np.arange(12)/12*2*np.pi; P_=np.array([[(R*np.cos(t),Y,Z+R*1.05*np.sin(t)) for t in np.r_[a,a[:1]]] for Y,R,Z in zip(y,r,zc)]); c=P_.mean(1,keepdims=True); face(m,P_,'slate',away(P_,c),smooth=True)
    def wing(x0,x1,y0,y1,c0,c1,z0,z1,t0,t1,mat='metal'):
        for s in(-1,1): q=lambda x,y,c,z,t:[(s*x,y,z),(s*x,y+c*.3,z+t/2),(s*x,y+c,z),(s*x,y+c*.3,z-t/2)]; A_,B_=np.array(q(x0,y0,c0,z0,t0)),np.array(q(x1,y1,c1,z1,t1)); face(m,np.stack([np.r_[A_,A_[:1]],np.r_[B_,B_[:1]]]),mat,away(np.stack([np.r_[A_,A_[:1]],np.r_[B_,B_[:1]]]),(A_.mean(0)+B_.mean(0))/2)); m.add(B_,[[0,1,2,3],[3,2,1,0]],None,I[mat],.5)
    wing(0,4.4,4.9,4.9,4.4,4.4,-.95,-.95,.8,.75); wing(4.4,span/2-.6,4.9,7.1,4.4,1.6,-.95,.35,.75,.25); wing(0,4.1,15.6,16.3,2.7,1.2,.55,.55,.3,.12)
    V=np.array([(0,14.,.9),(0,15.7,3.9),(0,16.7,4.1),(0,18.6,1.6),(0,18.4,.6)]); [m.add(V+[s*.08,0,0],[[0,1,2][::s],[0,2,3][::s],[0,3,4][::s]],None,I['slate'],.5) for s in(-1,1)]
    for s in(-1,1):
        e=M(); lathe(e,[(.25,0),(.72,.25),(.78,1.2),(.62,2.6),(.2,3.6)],12,I['slate']); m.merge(e,frame((s*2.9,2.9,-.75),(1.,0,0),(0,0,-1.),(0,1.,0))); [box(m,(0,0,0),(.24,.06,3.3),0,I['blackmetal'],T=T((s*2.9,2.8,-.75),ry=b)) for b in(.4,.4+np.pi/3,.4+2*np.pi/3)]; box(m,(s*2.9,4.4,-1.8),(.16,.16,1.6),0,I['steel']); w=M(); lathe(w,[(.55,-.18),(.55,.18)],12,I['blackmetal']); m.merge(w,frame((s*2.9,4.3,-2.5),(0,1.,0),(0,0,1.),(1.,0,0)))
        [box(m,(s*(1.25 if Y<4 else 1.29),Y,.32),(.08,.45,.34),0,I['glass']) for Y in(1.9,4.9,6.2,7.5,8.8,10.1)]
    box(m,(0,1.75,.92),(1.5,.7,.42),0,I['glass']); g.merge(m,T((0,-8.,3.),rx=-.19)); return S,None,[]
def away(P_,c):
    n=np.asarray(P_,float); return (n[:-1,:-1]+n[1:,1:])/2-(np.asarray(c,float)[:-1] if np.ndim(c)==3 else np.asarray(c,float))
def ruin():
    """what is left of a pulled-down headquarters: its spire, a dark stone rotunda with a copper lantern, stands in a sunken round court of four terraces faced with the old blocks"""
    F,N=H.Scene(),H.Scene(); D=4.6; R_=(15.4,12.9,10.4,7.9); Zt=(.12,-1.05,-2.2,-3.4); m=36; a=np.arange(m+1)/m*2*np.pi; P=lambda r,t,z:(r*np.cos(t),r*np.sin(t),z)
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); q=np.random.default_rng(3)
        for k,(r1,z1) in enumerate(zip(R_,Zt)):
            z0=(Zt+(-D,))[k+1]; r0=(R_+(0.,))[k+1]
            for i in range(m):
                t0,t1=a[i],a[i+1]; o=q.uniform(-.05,.07) if fine else 0; poly3(g,[P(r1+.5,t0,z1+o),P(r1+.5,t1,z1+o),P(r1,t1,z1+o),P(r1,t0,z1+o)],'stone',q.random()); poly3(g,[P(r1,t0,z1+o),P(r1,t1,z1+o),P(r1,t1,z0-.1),P(r1,t0,z0-.1)],'granite',q.random()); poly3(g,[P(r1,t0,z0),P(r1,t1,z0),P(r0+.4,t1,z0),P(r0+.4,t0,z0)] if k<3 else [P(r1,t0,z0),P(r1,t1,z0),(0,0,z0)],'lawn' if i%5 or k==3 else 'soil')
                if k==0: poly3(g,[P(r1+.5,t0,-1),P(r1+.5,t1,-1),P(r1+.5,t1,z1+o),P(r1+.5,t0,z1+o)],'granite')
            for t in(-2.3,.75,2.5):   # stairs from terrace to terrace
                n=5; [box(g,(0,0,0),(.36,2.4,z1-z0-(z1-z0)*(i+.5)/n),0,I['stone'],T=T(P(r1-.18-.34*i,t+.03*k,z0+(z1-z0-(z1-z0)*(i+.5)/n)/2),rz=t+.03*k)) for i in range(n)]
        z=-D; L=lambda p,mat,n=16,**k:lathe(g,[(r,z+h) for r,h in p],n if fine else 8,I[mat],**k); L([(2.9,0),(2.9,.18)],'slab'); L([(2.25,.1),(2.25,.75),(2.05,.95),(2.05,1.15)],'slate'); L([(1.25,1.1),(1.25,4.1)],'dark',cap=False); L([(2.0,4.0),(2.05,4.35),(2.2,4.5),(2.2,4.75),(1.9,4.85),(1.85,5.2),(1.5,5.75),(1.15,5.95)],'slate')
        for t in np.arange(12)*np.pi/6: lathe(g,[(.27,z+1.1),(.24,z+1.3),(.21,z+3.75),(.30,z+4.02)],8 if fine else 5,I['slate'],c=(1.72*np.cos(t),1.72*np.sin(t),0),cap=False)
        for t in np.arange(4)*np.pi/2: A_=T((0,0,z),rz=t); box(g,(0,-1.0,6.55),(1.5,.5,1.35),0,I['slate'],T=A_); box(g,(0,-1.27,6.5),(.55,.06,.9),0,I['dark'],T=A_); lathe(g,[(.14,z+5.9),(.14,z+7.2)],6,I['slate'],c=(1.05*np.cos(t+np.pi/4),1.05*np.sin(t+np.pi/4),0))
        L([(1.35,7.15),(1.38,7.35),(.95,7.45)],'slate'); L([(.85,7.4),(.95,7.6),(.72,7.75),(.80,8.2),(.55,8.35),(.50,9.6),(.60,9.7),(.60,9.85)],'copper'); L([(.52,9.8),(.46,10.2),(.26,10.5),(.05,10.75)],'goldleaf'); fine and [box(g,(0,-.52,8.95),(.10,.08,1.1),0,I['copper'],T=T((0,0,z),rz=t)) for t in np.arange(10)*np.pi/5]
    return F,N,[]
def broken_columns(r=9.,n=26,seed=4):
    """round floor of white stone with drums, capitals and fallen shafts standing about on it"""
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); a=np.arange(28)/28*2*np.pi; prism(g,np.c_[r*np.cos(a),r*np.sin(a)],-.8,.14,'granite','slab'); at=[(0,0)]
    while len(at)<n:
        t,k=q.uniform(0,6.283),r*1.45*np.sqrt(q.uniform(.03,1.)); p=(k*np.cos(t),k*np.sin(t))
        if min(np.hypot(p[0]-x,p[1]-y) for x,y in at)>2.3: at.append(p)
    for i,(x,y) in enumerate(at):
        k=i%5 if i else 0; rz=q.uniform(0,3.1); z=.12 if np.hypot(x,y)<r else -.02; o=T((x,y,z),rz=rz)
        if k==0: h=3.4 if i==0 else q.uniform(1.1,2.2); box(g,(0,0,.18),(1.3,1.3,.40),0,I['stone'],T=o); lathe(g,[(.56,.36),(.50,.5),(.47,h)],12,I['granite'],c=(x,y,z)); i==0 and box(g,(0,0,h+.35),(1.1,1.1,.8),0,I['stone'],T=o)
        elif k==1: m=M(); lathe(m,[(.48,0),(.46,2.3)],12,I['granite']); g.merge(m,T((x,y,z+.46),rz=rz,rx=np.pi/2))
        elif k==2: box(g,(0,0,.32),(1.7,.95,.66),0,I['granite'],T=o); box(g,(.1,0,.75),(1.9,1.15,.22),0,I['stone'],T=o)
        elif k==3: m=M(); lathe(m,[(.44,0),(.46,.25),(.52,.32),(.50,.62),(.62,.92),(.74,1.15)],12,I['granite'],cap=False); box(m,(0,0,1.26),(1.35,1.35,.24),0,I['stone']); [lathe(m,[(.02,1.02),(.17,1.05),(.17,1.18)],8,I['granite'],c=(.62*u,.62*v,0)) for u in(-1,1) for v in(-1,1)]; g.merge(m,o)
        else: box(g,(0,0,.5),(.95,.95,1.05),0,I['granite'],T=o); box(g,(0,0,1.08),(1.12,1.12,.16),0,I['stone'],T=o)
    return S,None,[]
def glass_way(l=52.,w=9.,h=4.2,step=4.):
    """covered walk between two halls: steel frames under a shallow glass vault, open at the sides. runs along x"""
    S=H.Scene(); g=S.g('b'); n=int(round(l/step)); X=np.linspace(-l/2,l/2,n+1); a=np.linspace(np.pi*.86,np.pi*.14,7); r=w/2/np.cos(np.pi*.14); arc=np.c_[r*np.cos(a),h+r*(np.sin(a)-np.sin(a[0]))*.8]
    P_=np.array([[(x,p[0],p[1]) for p in arc] for x in X]); face(g,P_,'pane',(0,0,1.),smooth=True); face(g,P_-[0,0,.05],'pane',(0,0,-1.),smooth=True)
    for x in X: [rod(g,(x,p[0],p[1]),(x,q[0],q[1]),.09,'white',5) for p,q in zip(arc[:-1],arc[1:])]; [rod(g,(x,s*w/2,-.3),(x,s*w/2,h),.12,'white',6) for s in(-1,1)]
    [rod(g,(-l/2,s*w/2,h),(l/2,s*w/2,h),.10,'white',5) for s in(-1,1)]; H.ashlar(g,np.eye(4),-l/2-.4,l/2+.4,-w/2-.4,w/2+.4,-1.5,.10,'granite','slab'); return S,None,[]
def museum_office(w=30.,d=12.,h=4.,floors=1,wall='white',door=0.,plant=1):
    """flat-roofed service building with a band of windows to each storey, a glazed entrance under a slab and a parapet. front = -y"""
    S=H.Scene(); g=S.g('b'); z1=h*floors; E_=np.eye(4); H.ashlar(g,E_,-w/2,w/2,-d/2,d/2,-1.5,z1+.7,wall,'concrete')
    for a,b,L,y in((0,0,w,d/2),(np.pi,0,w,d/2),(np.pi/2,0,d,w/2),(-np.pi/2,0,d,w/2)):
        W=T((0,0,0),rz=a); box(g,(0,-y-.03,z1+.62),(L+.16,.22,.24),0,I['concrete'],T=W); box(g,(0,-y-.02,.18),(L+.06,.10,.5),0,I['granite'],T=W); n=max(2,int((L-1.6)/1.9)); st=(L-1.6)/n
        for k in range(floors): z=h*k+h*.56; box(g,(0,-y-.01,z),(L-1.6,.08,h*.42),0,I['glass'],T=W); [box(g,(-L/2+.8+st*i,-y-.05,z),(.12,.16,h*.42),0,I[wall],T=W) for i in range(n+1)]; box(g,(0,-y-.08,z-h*.22),(L-1.3,.24,.12),0,I['concrete'],T=W)
    box(g,(door,-d/2-.10,1.35),(3.4,.24,2.7),0,I['dark']); [box(g,(door+u,-d/2-.26,1.35),(.10,.10,2.7),0,I['steel']) for u in(-1.65,-.55,.55,1.65)]; box(g,(door,-d/2-1.1,3.05),(5.2,2.4,.30),0,I['concrete']); [rod(g,(door+u,-d/2-2.1,0),(door+u,-d/2-2.1,2.95),.09,'steel',6) for u in(-2.3,2.3)]; box(g,(door,-d/2-1.2,-.4),(5.4,2.6,1.),0,I['slab'])
    [box(g,(w*(-.3+.32*i),d*.12,z1+1.25),(w*.13,d*.26,1.3),0,I['concrete']) for i in range(plant)]; return S,None,[]
def stone_lawn(w=40.,l=150.,n=1200,seed=5,keep=()):
    """dark flat stones let into a lawn, no two alike in size. keep: x0, x1, y0, y1 of patches without stones"""
    F,N=H.Scene(),H.Scene(); r=np.random.default_rng(seed); at=[]
    while len(at)<n:
        x,y=r.uniform(-w/2,w/2),r.uniform(-l/2,l/2)
        if not any(a<x<b and c<y<d for a,b,c,d in keep): at.append((x,y,r.uniform(.55,1.25),r.uniform(.6,1.),r.uniform(0,6.28)))
    for S,fine in((F,False),(N,True)):
        q=np.random.default_rng(seed)
        for k in range(5):
            m=M(); c=9 if fine else 6; a=np.sort((np.arange(c)+q.uniform(-.3,.3,c))/c*2*np.pi); R=q.uniform(.40,.58,c); P_=np.c_[R*np.cos(a),R*np.sin(a)]
            if fine: prism(m,P_,-.10,.035,'slate','slate')
            else: poly3(m,np.c_[P_,np.full(c,.035)],'slate')
            S.lib[f'st{k}']=('m',m)
        S.g('b').add(np.array([(0,0,-.5),(.01,0,-.5),(0,.01,-.5)]),[[0,1,2]],None,I['slate'],.5)
        for i,(x,y,k,e,t) in enumerate(at): A_=T((x,y,0),rz=t); A_[:3,0]*=k; A_[:3,1]*=k*e; S.put(f'st{i%5}',A_)
    return F,N,[]
MAKE=dict(nation_hall=nation_hall,nation_tower=nation_tower,exhibition=exhibition,domed_theatre=domed_theatre,open_theatre=open_theatre,flag_field=flag_field,taegeuk_bridge=taegeuk_bridge,sails=sails,long_gate=long_gate,transport=transport,museum_office=museum_office,stone_lawn=stone_lawn,glass_way=glass_way,ruin=ruin,broken_columns=broken_columns)
