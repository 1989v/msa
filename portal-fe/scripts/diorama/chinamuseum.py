"""Museums and halls of a Chinatown: the old restaurant of grey brick with its courtyard, the culture hall with red columns and a glass arch, the history hall of pierced brick, the tall grey building with a gilt gateway, the temple behind its garden wall.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np
from kit import *
from parts import I
from masonry import pt,wall
from sights import rod
from seafront import quad,cap
from seomun import bx,put_,pane,wall_,word,parapet,gable
from sayuwon import ccw,side,lid
from steam import tube
from hwaseong import board
from chinatown import A_,E4,BACK,both,eaves,tiers,painted,board_ink,curls,vine,diaper,flower,plane,arch
from chinastreet import carved,ring_,glazed,lantern,lanterns,plainwall,clutter,fret
from chinahill import planter,treads
def segment(g,W,x,z,w,rise,t,mat,y,n=9,fill=None):
    """flat arch over an opening: a band t thick on the chord w, and the field under it"""
    r=(w*w/4+rise*rise)/(2*rise); a0=np.arcsin(w/2/r); a=np.linspace(-a0,a0,n); o=z+rise-r; P=lambda q:[(x+q*np.sin(b),y,o+q*np.cos(b)) for b in a]; A,B=P(r),P(r+t)
    for i in range(n-1): quad(g,put_(W,[A[i],A[i+1],B[i+1],B[i]]),mat)
    if fill: g.add(put_(W,[(x-w/2,y,z),(x+w/2,y,z)]+P(r)[::-1]),[list(range(n+2))],None,I[fill],.5)
# ---------------------------------------------------------------- the old restaurant
def noodlemuseum(w=19.4,d=25.,h=8.3,slope=.05):
    """two-storey restaurant of grey brick round a courtyard: flat arches of red brick, turquoise windows, painted half moons over the ground floor, three boards over the door. slope: fall of the street from right to left"""
    B='ashbrick'; X=np.linspace(-w/2+1.35,w/2-1.35,8); doors={1:1.35,6:1.5}
    def sash(g,fine,W,x,z0,z1,ww,y=.10):
        pane(g,W,x-ww/2,x+ww/2,z0,z1,'bayglass',y=y,rnd=.6); [bx(g,(x+s*(ww/2-.045),y-.05,(z0+z1)/2),(.09,.12,z1-z0),'tealpaint',W) for s in(-1,1)]; [bx(g,(x,y-.05,z),(ww,.12,.10),'tealpaint',W) for z in(z0+.05,z1-.05)]
        if fine: bx(g,(x,y-.04,(z0+z1)/2),(.06,.09,z1-z0),'tealpaint',W); [bx(g,(x,y-.04,z0+(z1-z0)*k),(ww,.08,.045),'tealpaint',W) for k in(.36,.68)]
    def make(g,fine):
        r=np.random.default_rng(2); q=ring_(-w/2,0,w/2,d); F=E4; fall=lambda x:-.12-slope*(w/2-x); holes=[dict(x=x,w=1.02,s=5.05,h=1.75) for x in X]
        # the street side, its openings cut into the brick
        for i,x in enumerate(X): pass
        Z=[(-1.3,1.15),(2.75,5.05),(6.80,h)]; edge=np.r_[-w/2,np.ravel([(x-.51,x+.51) for x in X]),w/2]
        for z0,z1 in Z: quad(g,[(-w/2,0,z0),(w/2,0,z0),(w/2,0,z1),(-w/2,0,z1)],B)
        for k,(z0,z1) in enumerate(((1.15,2.75),(5.05,6.80))):
            e=np.r_[-w/2,np.ravel([(x-(doors.get(i,1.0) if k==0 else 1.02)/2,x+(doors.get(i,1.0) if k==0 else 1.02)/2) for i,x in enumerate(X)]),w/2]
            for a,b in zip(e[::2],e[1::2]): quad(g,[(a,0,z0),(b,0,z0),(b,0,z1),(a,0,z1)],B); quad(g,[(b,0,z0),(b,.16,z0),(b,.16,z1),(b,0,z1)],B); quad(g,[(a,.16,z0),(a,0,z0),(a,0,z1),(a,.16,z1)],B)
        for i,x in enumerate(X):
            sash(g,fine,F,x,5.05,6.80,1.02); segment(g,F,x,6.92,1.30,.20,.24,'brickred',-.05); bx(g,(x,-.07,6.84),(1.36,.16,.09),'blackmetal'); bx(g,(x,-.05,4.98),(1.2,.14,.10),B)
            segment(g,F,x,3.12,1.75,.42,.16,'brickred',-.05,fill='moonpaint')
            r2=np.random.default_rng(40+i); R_=(1.75**2/4+.42**2)/(.84); arc=lambda u:3.12+.42-R_+np.sqrt(max(R_*R_-u*u,0))
            for m,h0,k in(('mooninkpale',.24,5),('moonink',.13,7)) if fine else (('mooninkpale',.22,4),):
                U=np.linspace(-.80,.80,k*2+1); H=h0*(.35+.9*r2.random(len(U)))*(1-(U/.95)**2); V=[(x+u,-.057 if m=='mooninkpale' else -.062,min(3.13+hh,arc(u)-.03)) for u,hh in zip(U,H)]
                for p,q_ in zip(V,V[1:]): quad(g,[(p[0],p[1],3.13),(q_[0],q_[1],3.13),q_,p],m)
            if i in doors:
                dw=doors[i]; bx(g,(x,.13,1.45),(dw,.05,2.9),'blackstone' if i==6 else 'tealpaint'); [bx(g,(x+s*(dw/2+.16),-.05,1.45),(.32,.20,2.95),'palestone') for s in(-1,1)]; bx(g,(x,-.05,2.95),(dw+.66,.20,.16),'palestone')
                if i==6: [bx(g,(x+s*(dw/2+.30),-.34,1.42),(.07,.66,2.45),'tealpaint',None) for s in(-1,1)]; fine and [bx(g,(x+s*(dw/2+.255),-.34,z),(.02,.5,.5),'bayglass') for s in(-1,1) for z in(1.3,2.1)]
                else: [bx(g,(x+s*.32,.08,1.95),(.48,.05,1.3),'yellow' if s>0 else 'discream') for s in(-1,1)]; [bx(g,(x,-.10-.32*(4-k)/2,fall(x)+.17*(k+.5)-.1),(2.3,.32*(4-k)+.1,.17+.2*(k==0)),'palestone') for k in range(4)]
            else: sash(g,fine,F,x,1.15,2.75,1.0); bx(g,(x,-.05,1.07),(1.25,.16,.14),'palestone'); bx(g,(x,-.04,2.82),(1.20,.14,.14),'palestone')
        bx(g,(0,-.03,-1.2),(w+.06,.14,3.9),'palestone')
        for z,t,o in((3.72,.16,.06),(4.16,.14,.06),(7.42,.14,.08),(7.92,.16,.16)): bx(g,(0,-o/2,z),(w+.1,o+.06,t),'brickred')
        if fine: [bx(g,(-w/2+.1+(w-.2)*i/(n-1),-.10-o,z),(.10,.14,.15),'brickred') for z,n,o in((7.58,76,0),(7.76,76,.03)) for i in range(n)]
        bx(g,(0,.05,8.16),(w+.3,.55,.26),'blackmetal'); bx(g,(0,.05,8.36),(w+.1,.4,.16),B)
        for x,t,gr,ink in((X[5]-.55,'特等料理','boomyellow','chinared'),(X[6],'共和春','blackmetal','goldpaint'),(X[7]-.35,'包辦會席','boomyellow','chinared')): z=4.62; board(g,T((x,-.24,z)),t,2.35,1.0,gr,ink,'plank',.06,e=.60 if len(t)==3 else .50); bx(g,(x,-.32,z+.58),(2.6,.42,.09),'blackmetal')
        for a,b,L in((q[1],q[2],d),(q[2],q[3],w),(q[3],q[0],d)): plainwall(g,fine,wall_(a,b),L,0,h,2,B,r,'tealpaint',2.9,1.0)
        lid(g,q,h-.55,'slatetile'); c=ring_(-w/2+6.,8.2,w/2-6.,d-6.6); [side(g,c[(i+1)%4],c[i],3.,h+.1,B) for i in range(4)]; bx(g,(0,(c[0][1]+c[2][1])/2,h-.53),(c[1][0]-c[0][0],c[2][1]-c[0][1],.03),'greypaver')
        for x0,y0,x1,y1 in((-w/2+.3,.4,w/2-.3,8.0),(-w/2+.3,d-6.4,w/2-.3,d-.3)): gable(g,ring_(x0,y0,x1,y1),h-.5,1.15,'slatetile',.5,.2)
        [gable(g,ring_(*v),h-.5,.95,'slatetile',.5,.1) for v in((-w/2+.3,8.,-w/2+5.9,d-6.4),(w/2-5.9,8.,w/2-.3,d-6.4))]
        # the terrace: level with the doors, its kerb of granite blocks grows to the left where the street drops, steps cut into it, and the name on two posts at the corner
        a,b,s0,s1=-w/2-5.2,w/2+.6,-6.9,-3.9; low=-3.1
        def slab(x0,x1,y0=-3.,y1=0.):
            quad(g,[(x0,y0,fall(x0)),(x1,y0,fall(x1)),(x1,y1,fall(x1)),(x0,y1,fall(x0))],'greypaver'); quad(g,[(x0,y0,low),(x1,y0,low),(x1,y0,fall(x1)),(x0,y0,fall(x0))],'granite'); quad(g,[(x0,y0-.03,fall(x0)-.16),(x1,y0-.03,fall(x1)-.16),(x1,y0-.03,fall(x1)+.02),(x0,y0-.03,fall(x0)+.02)],'palestone'); quad(g,[(x0,y0-.03,fall(x0)+.02),(x1,y0-.03,fall(x1)+.02),(x1,y0+.34,fall(x1)+.02),(x0,y0+.34,fall(x0)+.02)],'palestone')
        slab(a,s0); slab(s1,b); slab(s0,s1,-1.4); quad(g,[(a,3.4,low),(a,-3.,low),(a,-3.,fall(a)),(a,3.4,fall(a))],'granite'); quad(g,[(a,0,fall(a)),(-w/2,0,fall(-w/2)),(-w/2,3.4,fall(-w/2)),(a,3.4,fall(a))],'greypaver'); quad(g,[(-w/2,3.4,low),(a,3.4,low),(a,3.4,fall(a)),(-w/2,3.4,fall(-w/2))],'granite')
        for x,s in((s0,1),(s1,-1)): quad(g,[(x,-3.,low),(x,-1.4,low),(x,-1.4,fall(x)),(x,-3.,fall(x))][::s],'granite')
        top=fall((s0+s1)/2); [bx(g,((s0+s1)/2,-1.4-.32*(k+.5),(top-.18*(k+1)+low)/2),(s1-s0,.32,top-.18*(k+1)-low),'palestone') for k in range(5)]
        c=-w/2-2.3; f=fall(c); [bx(g,(c+s*1.35,-.5,f+1.35),(.14,.14,2.7),'chinared') for s in(-1,1)]; bx(g,(c,-.5,f+2.62),(2.9,.24,.56),'edgewhite'); word(g,E4,'짜장면박물관',c+.25,f+2.48,.28,'blackmetal',y=-.64)
        [(bx(g,(c-.95+.95*k,.5,f+1.05),(.84,.07,1.3),'blackmetal'),bx(g,(c-.95+.95*k,.45,f+1.05),(.70,.04,1.1),('tileblue','discream','boomyellow')[k])) for k in range(3)]
        for x in(a+.9,-2.,2.6,7.4):
            gz=(-.17-.117*(w/2-x)) ; L=[(x-.55,-3.6,gz),(x-.55,-3.6,gz+.62),(x-.42,-3.6,gz+.76),(x+.42,-3.6,gz+.76),(x+.55,-3.6,gz+.62),(x+.55,-3.6,gz)]; [rod(g,p,q_,.055,'blackmetal',6) for p,q_ in zip(L,L[1:])]; fine and [rod(g,(x+k-.05,-3.6,gz+.76),(x+k+.05,-3.6,gz+.76),.058,'edgewhite',6) for k in(-.2,.2)]
    F,N=both(make); return F,N,[pt('ct_noodleboard',X[6],-.35,4.62),pt('ct_halfmoon',X[2],-.12,3.3),pt('ct_dentil',X[3],-.2,7.7)]
# ---------------------------------------------------------------- the culture hall
def golddragon(g,fine,c,turn=0.,k=1.,mat='goldpaint'):
    """gilt dragon with its back arched over the ground, head raised. It looks to +x"""
    W=T(tuple(c),rz=turn,s=(k,k,k)); C=A_([(-4.3,.3,.5),(-3.7,.25,1.25),(-3.05,.1,1.75),(-2.3,-.05,1.45),(-1.8,-.1,.75),(-1.1,-.05,.45),(-.35,.05,.95),(.15,.1,1.75),(.25,.05,2.45),(.75,0,2.85)]); from scipy.interpolate import CubicSpline
    t=np.linspace(0,1,len(C)); u=np.linspace(0,1,42 if fine else 15); P=CubicSpline(t,C)(u); r=np.interp(u,[0,.15,.5,.8,1],[.05,.20,.34,.30,.27]); tube(g,put_(W,P),r*k,mat,12 if fine else 7)
    for i in range(2,len(u)-1,1 if fine else 2): a=P[i]+[0,0,0]; d=P[min(i+1,len(u)-1)]-P[i-1]; d/=np.linalg.norm(d); n=np.cross((0,1.,0),d); n=n if n[2]>0 or abs(d[2])>.9 else -n; n=-n if (i/len(u)>.72 and n[0]>0) else n; h=r[i]; b=.14 if fine else .3; g.add(put_(W,[a-d*b+n*h*.85,a+d*b+n*h*.85,a-d*b*.8+n*(h+.26),a+[0,.05,0]+n*h*.8]),[[0,1,2],[2,1,0]],None,I[mat],.5)
    H=W@T((1.05,0,3.0)); S=lambda x,z,rx,rz_,ry:lathe(g,[(0,-rz_),(rx*.7,-rz_*.7),(rx,0),(rx*.7,rz_*.7),(0,rz_)],10 if fine else 6,I[mat],c=put_(H,(x,0,z)),sy=ry/rx,cap=False)
    S(0,0,.42*k,.34*k,.34*k); bx(g,(.50,0,.05),(.75,.40,.24),mat,H); bx(g,(.44,0,-.26),(.62,.34,.12),mat,H@T((0,0,0),ry=.35)); bx(g,(.42,0,-.10),(.55,.26,.10),'chinared',H); lathe(g,[(0,-.1),(.13,0),(0,.1)],7,I[mat],c=put_(H,(.86,0,.16)),cap=False)
    for s in(-1,1): lathe(g,[(0,-.09),(.09,0),(0,.09)],7,I['edgewhite'],c=put_(H,(.28,s*.24,.20)),cap=False); tube(g,put_(H,[(-.05,s*.20,.25),(-.35,s*.30,.55),(-.75,s*.34,.72),(-1.0,s*.30,.98)]),A_([.07,.06,.045,.02])*k,mat,6); tube(g,put_(H,[(.75,s*.18,.0),(1.05,s*.35,.15),(1.15,s*.5,.5),(1.0,s*.6,.8)]),A_([.03,.025,.02,.01])*k,mat,5); [g.add(put_(H,[(-.25-.1*j,s*.30,.15-.2*j),(-.20-.1*j,s*.32,-.05-.2*j),(-.85-.1*j,s*.52,.10-.25*j)]),[[0,1,2],[2,1,0]],None,I[mat],.5) for j in range(3)]
    for i,s in((.30,-1),(.34,1),(.66,-1),(.70,1)): p=P[int(i*(len(u)-1))]; tube(g,put_(W,[p+[0,s*.18,0],p+[.25,s*.55,-.25],[p[0]+.05,s*.62,.30],[p[0]+.3,s*.66,.08]]),A_([.17,.14,.10,.07])*k,mat,7 if fine else 5); [tube(g,put_(W,[[p[0]+.3,s*.66,.08],[p[0]+.55,s*(.66+e),.12],[p[0]+.66,s*(.66+e*1.3),.02]]),A_([.05,.04,.01])*k,mat,4) for e in(-.14,0,.14)]
def culturehall(w=31.,d=25.,fh=4.15):
    """culture hall of five storeys: grey brick between red columns, painted beams at every floor, a round-arched window over the porch and three swept roofs"""
    H=fh*4+1.; c=6.7; col=(-w/2+.4,-c,c,w/2-.4)
    def make(g,fine):
        q=ring_(-w/2,0,w/2,d); [side(g,q[i],q[(i+1)%4],-1.,H,'greybrick') for i in(1,2,3)]; [quad(g,[(a,0,-1.),(b,0,-1.),(b,0,H),(a,0,H)],'greybrick') for a,b in((-w/2,-c+.5),(c-.5,w/2))]; B=['jadepaint','tealpaint']
        for s,W,L in((0,E4,w),(1,wall_(q[1],q[2]),d),(2,wall_(q[2],q[3]),w),(3,wall_(q[3],q[0]),d)):
            bays=[(-w/2+1.0,-c-.9),(c+.9,w/2-1.0)] if s==0 else [(.9+(L-1.8)*i/3,.9+(L-1.8)*(i+1)/3) for i in range(3)]
            for a,b in bays:
                for f in range(5):
                    z=1.+fh*f
                    if f and z<H+.1: painted(g,fine and s in(0,1,3),a-.5,b+.5,z-.46,z+.24,.24,'mintpaint','jadepaint','vine' if f%2 else 'diaper','goldpaint',W=W,seed=f,y=-.08,faces=(0,))
                    if f==4: continue
                    zc=z+fh*.50; x=(a+b)/2 if s==0 else (a+b)/2; ww=2.9 if s==0 else 2.6; hh=1.45; k=.42; O=[(x-ww/2+k,zc-hh/2),(x+ww/2-k,zc-hh/2),(x+ww/2,zc-hh/2+k),(x+ww/2,zc+hh/2-k),(x+ww/2-k,zc+hh/2),(x-ww/2+k,zc+hh/2),(x-ww/2,zc+hh/2-k),(x-ww/2,zc-hh/2+k)]; e=lambda t,y:[(x+(px-x)*(1+t/ww*2),y,zc+(pz-zc)*(1+t/hh*2)) for px,pz in O]
                    g.add(put_(W,e(.16,-.06)),[list(range(8))],None,I['palestone'],.4); g.add(put_(W,e(0,-.075)),[list(range(8))],None,I['deepglass'],.5); fine and [bx(g,(x+t,-.09,zc),(.06,.05,hh),'honeypanel',W) for t in(-.95,-.32,.32,.95)]; fine and [bx(g,(x,-.09,zc+t),(ww,.05,.06),'honeypanel',W) for t in(-.25,)]
            if s in(1,3): [lathe(g,[(.36,-.8),(.36,H+.2)],14 if fine else 7,I['chinapost'],c=put_(W,(x,-.10,0)),cap=False) for x in(L/3,L*2/3)]
        # the middle bay: curtain wall under a round arch
        r=c-1.35; zs=H-1.1-r; k=18 if fine else 9; a=np.linspace(np.pi,0,k+1); A=np.c_[r*np.cos(a),zs+r*np.sin(a)]; top=H
        for i in range(k): (x0,z0),(x1,z1)=A[i],A[i+1]; quad(g,[(x0,-.02,z0),(x1,-.02,z1),(x1,-.02,top),(x0,-.02,top)],'greybrick')
        [quad(g,[(s*(r if s>0 else c),-.02,0),(s*(c if s>0 else r),-.02,0),(s*(c if s>0 else r),-.02,top),(s*(r if s>0 else c),-.02,top)],'greybrick') for s in(-1,1)]; O=[(-r,.35,2.6),(r,.35,2.6)]+[(x,.35,z) for x,z in A[::-1]]; g.add(A_(O),[list(range(len(O)))],None,I['azureglass'],.5)
        for i in range(k): (x0,z0),(x1,z1)=A[i],A[i+1]; quad(g,[(x0*1.0,-.12,z0),(x1,-.12,z1),(x1*1.07,-.12,zs+(z1-zs)*1.07),(x0*1.07,-.12,zs+(z0-zs)*1.07)],'palestone'); quad(g,[(x0,.35,z0),(x1,.35,z1),(x1,-.12,z1),(x0,-.12,z0)],'palestone')
        [bx(g,(s*(r+.19),-.05,(zs+2.6)/2),(.38,.18,zs-2.6),'palestone') for s in(-1,1)]
        for x in np.arange(-4,5)*r/4.5: zt=zs+np.sqrt(max(0,r*r-x*x)); bx(g,(x,.30,(2.6+zt)/2),(.10,.14,zt-2.6),'honeypanel')
        for z in np.arange(3.6,zs+r-.3,1.15 if fine else 2.3): x=r if z<zs else np.sqrt(max(0,r*r-(z-zs)**2)); bx(g,(0,.31,z),(2*x,.10,.07),'honeypanel')
        for s in(-1,1): [pane(g,E4,s*(c+.95)-.42,s*(c+.95)+.42,1.9+fh*f,1.+fh*(f+1)-.7,'tealglass',y=-.05,rnd=.5,cell=(.84,1.1)) for f in range(4)]
        for x in col: lathe(g,[(.62,-.8),(.62,0),(.52,.10),(.52,H+.35)],18 if fine else 9,I['chinapost'],c=(x,-.25,0),cap=False)
        quad(g,[(-w/2,0,H),(w/2,0,H),(w/2,d,H),(-w/2,d,H)],'concrete'); parapet(g,q,H,.5,'greybrick')
        # roofs: a high one over the arch, lower ones at the sides and along the flanks
        for W,L,y in((E4,w,0),(T((0,d,0),rz=np.pi),w,0),(T((w/2,d/2,0),rz=np.pi/2),d,0),(T((-w/2,d/2,0),rz=-np.pi/2),d,0)):
            f0=W is E4; painted(g,fine and f0,-L/2-.1,L/2+.1,H-.1,H+.42,.5,'jadepaint','goldpaint','diaper','yellow',W=W,y=-.16,faces=(0,)); tiers(g,fine and f0,0,H+.42,L,.9,.85,.60,W=W,mat='greendk',trim='jadepaint',n=3,y=0.); parts=[(-(L/4+c/2)-.3,L/2-c+1.4),((L/4+c/2)+.3,L/2-c+1.4)] if f0 else [(0,L+2.4)]
            for x,l in parts: eaves(g,fine,x,H+1.32,l,3.6,1.5,(.75,.75),'slatetile',.86,y=.2,W=W,under='greendk',beasts=f0,disc='jadepaint',bare=True)
        bx(g,(0,1.2,H+1.5),(2*c+.6,2.6,2.2),'greendk'); painted(g,fine,-c-.3,c+.3,H+1.45,H+2.05,.4,'jadepaint','goldpaint','vine','yellow',y=-.2,faces=(0,)); tiers(g,fine,0,H+2.05,2*c+.6,.9,.85,.6,mat='greendk',trim='jadepaint',n=3,y=-.05); eaves(g,fine,0,H+2.95,2*c+3.4,5.4,2.1,(.95,.95),'slatetile',.70,y=1.1,under='greendk',beasts=True,disc='jadepaint')
        # porch
        for x in(-3.1,3.1): lathe(g,[(.34,0),(.34,.3),(.27,.42),(.27,3.9)],12 if fine else 7,I['goldpaint'],c=(x,-3.9,.45)); fine and [lathe(g,[(.28,z),(.33,z+.1),(.28,z+.2)],12,I['ochrebronze'],c=(x,-3.9,.45),cap=False) for z in np.arange(.6,3.8,.42)]
        treads(g,fine,-5.,5.,-6.2,-.02,.47,3,.34,'palestone'); bx(g,(0,-2.6,.2),(10.,5.2,.5),'greypaver'); pane(g,E4,-3.,3.,.5,3.2,'bayglass',y=-.35,cell=(1.,2.7)); fine and [fret(g,fine,T((0,-.45,0)),s*2.2-.75,s*2.2+.75,.6,2.9,'plank') for s in(-1,1)]; painted(g,fine,-3.7,3.7,4.3,4.95,.4,'jadepaint','goldpaint','vine','yellow',y=-3.9,faces=(0,)); bx(g,(0,-2.,4.6),(7.0,3.8,.3),'greendk')
        tiers(g,fine,0,4.95,7.4,1.,.7,.55,mat='greendk',trim='jadepaint',n=3,y=-3.7); eaves(g,fine,0,5.66,10.4,6.2,1.75,(.85,.85),'glazetile',.62,y=-2.4,under='greendk',beasts=True,disc='jadepaint'); bx(g,(0,-4.15,3.95),(3.2,.12,.62),'blackmetal'); word(g,E4,'한중문화관',0,3.72,.42,'goldpaint',y=-4.22)
        [golddragon(g,fine,(s*9.2,-7.2,.5),0 if s<0 else np.pi,1.05) for s in(-1,1)]; [bx(g,(s*9.2,-7.2,-.35),(9.4,1.5,1.5),'greypaver') for s in(-1,1)]
        for s in(-1,1): x=s*4.3; bx(g,(x,-5.6,.75),(.7,.7,.7),'palestone'); lathe(g,[(.30,0),(.34,.25),(.24,.6),(.30,.85),(.26,1.1),(0,1.25)],9 if fine else 6,I['palestone'],c=(x,-5.6,1.1),cap=False)
    F,N=both(make); return F,N,[pt('ct_hallarch',0,-.2,H-1.2),pt('ct_hallbeam',w/2-4.3,-.3,1.+fh*2),pt('ct_golddragon',-8.2,-7.6,3.2),pt('ct_hallporch',0,-5.,5.9)]
def historyhall(w=23.,d=11.5,h=9.2):
    """history hall of grey brick: a doorway between two fins of red brick, a shop-wide window and above it a screen of bricks laid with gaps"""
    def make(g,fine):
        q=ring_(-w/2,0,w/2,d); r=np.random.default_rng(6); [side(g,q[i],q[(i+1)%4],-.8,h,'greybrick') for i in(1,2,3)]; X=(-w/2,-6.9,-2.6,w/2); quad(g,[(-w/2,0,-.8),(w/2,0,-.8),(w/2,0,h),(-w/2,0,h)],'greybrick')
        for x in X[1:3]: bx(g,(x,-.35,h/2+.1),(.55,1.3,h+.9),'brickred')
        bx(g,(-4.75,-.3,h+.05),(3.8,1.2,.5),'palestone'); bx(g,(-4.75,-.2,4.35),(3.8,.8,.35),'palestone'); [pane(g,E4,x-.32,x+.32,5.2,7.4,'tealglass',y=-.03) for x in(-6.,-4.75,-3.5)]; bx(g,(-4.75,-.04,1.6),(3.2,.1,3.3),'blackmetal'); pane(g,E4,-6.0,-3.5,.1,2.6,'bayglass',y=-.10,cell=(.85,2.5)); word(g,E4,'인천화교역사관',-4.75,3.55,.30,'edgewhite',y=-.12)
        pane(g,E4,-1.9,w/2-.7,.35,3.9,'tealglass',y=-.03,cell=(1.25,3.5)); [bx(g,(x,-.07,2.1),(.09,.1,3.6),'blackmetal') for x in np.linspace(-1.9,w/2-.7,11)]; [bx(g,((w/2-2.6)/2,-.07,z),(w/2+1.3,.1,.1),'blackmetal') for z in(.35,2.9,3.9)]
        if fine:
            for j in range(18): [bx(g,(-1.6+.48*i+(j%2)*.24,-.05,5.0+.19*j),(.22,.05,.09),'slate') for i in range(25)]
        else: bx(g,((w/2-2.)/2,-.03,6.7),(w/2+1.2,.04,3.5),'slate')
        [pane(g,E4,x-.5,x+.5,1.0,3.0,'tealglass',y=-.03) for x in(-10.4,-8.6)]; lid(g,q,h-.3,'concrete'); parapet(g,q,h-.1,.35,'greybrick'); bx(g,(2.,-.3,h+.28),(w-5.,.9,.14),'blackmetal')
        bx(g,(-w/2-3.6,2.4,3.9),(7.4,3.6,.5),'concrete'); [bx(g,(-w/2-x,.9,1.8),(.5,.5,3.8),'greybrick') for x in(1.2,6.6)]; fret(g,fine,T((0,.62,0)),-w/2-7.2,-w/2-.1,4.2,5.3,'chinapost')
    F,N=both(make); return F,N,[pt('ct_brickscreen',5.,-.1,6.8)]
# ---------------------------------------------------------------- the tall grey building with a gilt gateway
def gildedgate(w=14.5,d=11.,n=5,fh=3.5):
    """restaurant building of grey brick with round brown columns and tiled eaves; a gilt gateway of three bays stands before its doors"""
    h=n*fh+.6; z0=4.4; c=-1.6
    def make(g,fine):
        r=np.random.default_rng(9); q=ring_(-w/2,0,w/2,d); [plainwall(g,fine,wall_(q[i],q[(i+1)%4]),L,0,h,n,'greybrick',r,'brownsteel') for i,L in((1,d),(2,w),(3,d))]; quad(g,[(-w/2,0,-1.5),(w/2,0,-1.5),(w/2,0,h),(-w/2,0,h)],'greybrick'); X=np.linspace(-w/2+.6,3.2,5)
        for f in range(1,n):
            for a,b in zip(X[:-1],X[1:]): z=fh*f+1.5; glazed(g,fine,E4,a+.32,b-.32,z,z+1.75,2,(),'brownsteel',.06,y=-.04,glass='tealglass',rnd=r.random())
        for x in X: lathe(g,[(.20,z0),(.20,h-.3)],12 if fine else 6,I['maroon'],c=(x,-.10,0),cap=False)
        k=20 if fine else 10; t=np.linspace(0,2*np.pi,k,endpoint=False); [g.add(A_([(5.3+rr*np.cos(a),y,fh*3+.3+rr*.8*np.sin(a)) for a in t]),[list(range(k))],None,I[m],.5) for rr,y,m in((1.0,-.03,'brownsteel'),(.90,-.05,'tealglass'))]
        for z,o in((fh*3+.05+1.0,1.0),(h-.1,1.5)): eaves(g,fine,0,z,w+1.4,o*2,.5,(.25,.25),'slatetile',.97,under='maroon',beasts=False,bare=True,disc='maroon')
        clutter(g,fine,q,h,'greybrick',r)
        # gateway
        pane(g,E4,-w/2+.3,w/2-.3,0,3.4,'blackstone',y=-.02); P=(c-4.1,c-1.9,c+1.9,c+4.1); Y=-1.15
        for x in P: bx(g,(x,Y,2.0),(.40,.40,4.0),'goldpaint'); bx(g,(x,Y,.3),(.62,.62,.6),'greypaver'); fine and [bx(g,(x,Y,z),(.46,.46,.10),'ochrebronze') for z in(.75,2.2,3.7)]; fine and curls(g,T((x,Y-.205,0),rx=0)@T((0,0,0),ry=np.pi/2),-3.4,-1.0,0,.15,0,'ochrebronze',.5)
        for a,b,z,hh in((P[0],P[1],3.3,.75),(P[2],P[3],3.3,.75),(P[1],P[2],4.0,.9)): painted(g,fine,a-.3,b+.3,z,z+hh,.34,'ochrebronze','goldpaint','vine','tilegold',y=Y,faces=(0,)); tiers(g,fine,(a+b)/2,z+hh,b-a+.6,.5,.45,.40,mat='ochrebronze',trim='goldpaint',n=2,y=Y); eaves(g,fine,(a+b)/2,z+hh+.48,b-a+1.5,1.9,.75,(.42,.42),'slatetile',.72,y=Y,under='ochrebronze',beasts=True)
        painted(g,fine,c-1.2,c+1.2,5.55,6.1,.3,'ochrebronze','goldpaint','diaper','tilegold',y=Y+.3,faces=(0,)); eaves(g,fine,c,6.2,3.4,1.5,.65,(.4,.4),'slatetile',.72,y=Y+.3,under='ochrebronze',beasts=True)
        x=5.0; bx(g,(x,-.25,1.6),(3.4,.4,3.2),'goldpaint'); bx(g,(x,-.47,1.3),(2.2,.05,2.6),'chinared'); [bx(g,(x+s*.55,-.51,1.3),(.85,.03,2.1),'pink') for s in(-1,1)]; painted(g,fine,x-1.8,x+1.8,3.1,3.8,.3,'ochrebronze','goldpaint','vine','tilegold',y=-.4,faces=(0,)); eaves(g,fine,x,3.95,4.4,1.5,.6,(.35,.35),'slatetile',.8,y=-.4,under='ochrebronze',beasts=True)
        t=np.linspace(0,np.pi,12); g.add(A_([(x+1.15*np.cos(a),-.06,4.75+1.05*np.sin(a)) for a in t]),[list(range(12))],None,I['ochrebronze'],.5); fine and [flower(g,E4,x+.55*np.cos(a),4.95+.5*np.sin(a),.30,'goldpaint','tilegold',-.09) for a in(.3,1.57,2.84)]; [bx(g,(a,-.4,1.2),(.05,.9,2.2),'plank') for a in(c-3.0,c+3.0)]
        bx(g,(0,-1.5,-.25),(w,3.2,.55),'greypaver'); [planter(g,fine,(x,-2.3,.03),.38) for x in(P[0]-.5,P[1]+.45,P[2]-.45,P[3]+.5)]
    F,N=both(make); return F,N,[pt('ct_gildedgate',c,-1.4,4.5)]
# ---------------------------------------------------------------- the small temple
def temple(w=13.,d=17.):
    """town temple: a yellow and blue wall with a red gate, a narrow court and the hall with dark columns and a gilt board"""
    def make(g,fine):
        gx=-3.6; h=2.9
        for a,b in((-w/2,gx-1.15),(gx+1.15,w/2)):
            x,l=(a+b)/2,b-a; bx(g,(x,0,h*.64),(l,.35,h*.72),'yellow'); bx(g,(x,0,h*.14-.3),(l,.37,h*.28+.6),'tileblue'); bx(g,(x,0,h+.12),(l,.5,.26),'blue'); eaves(g,fine,x,h+.28,l,1.3,.42,(0,0),'orangetile',.97,under='brickred',beasts=False,disc='orangetile')
        [bx(g,(gx+s*1.0,-.05,1.35),(.34,.5,2.9),'chinared') for s in(-1,1)]; bx(g,(gx,-.05,3.0),(2.5,.5,.9),'chinared'); board(g,T((gx,-.34,3.0)),'義善堂',1.9,.62,'blackmetal','goldpaint','plank',0.,e=.44); eaves(g,fine,gx,3.55,3.5,1.7,.75,(.4,.4),'orangetile',.78,under='chinared',beasts=True,disc='orangetile'); bx(g,(gx,1.2,1.25),(1.6,.06,2.5),'blackstone')
        for s in(-1,1): bx(g,(s*(w/2-.15),d/2,1.5),(.3,d,3.2),'creamrender'); eaves(g,fine,0,3.15,d-.5,1.,.35,(0,0),'orangetile',.97,W=T((s*w/2,d/2,0),rz=s*np.pi/2),under='brickred',beasts=False,disc='orangetile')
        quad(g,[(-w/2,.1,.03),(w/2,.1,.03),(w/2,d,.03),(-w/2,d,.03)],'greypaver'); y=8.2; z=3.7; X=(-5.2,-1.9,1.9,5.2); bx(g,(0,y+3.9,z/2),(w-1.2,6.4,z),'plank'); bx(g,(0,y+2.6,.12),(w-1.,9.,.3),'palestone')
        for x in X: lathe(g,[(.30,0),(.30,.2),(.19,.35),(.19,z)],10 if fine else 6,I['chinapost'],c=(x,y,.25)); abs(x)<2 and [bx(g,(x,y-.22,1.9),(.34,.06,2.7),'blackmetal')]
        for a,b in zip(X[:-1],X[1:]): glazed(g,fine,T((0,y+.7,0)),a+.3,b-.3,.35,2.7,4,(.45,),'chinapost',.10,y=0,glass='bayglass'); fine and fret(g,fine,T((0,y,0)),a+.2,b-.2,3.05,3.5,'jadepaint')
        painted(g,fine,-6.,6.,3.5,4.05,.36,'discream','blue','vine','chinared',y=y,faces=(0,)); board(g,T((0,y-.05,2.95)),'慈雲均霑',2.6,.85,'blackmetal','goldpaint','plank',.14,e=.5) if fine and 0 else bx(g,(0,y-.05,2.95),(2.6,.12,.85),'blackmetal'); bx(g,(0,y-.12,2.95),(2.0,.02,.45),'goldpaint')
        eaves(g,fine,0,4.15,w+.6,9.6,2.6,(.8,.8),'orangetile',.94,y=y+3.3,under='chinared',beasts=True,disc='orangetile')
        lathe(g,[(.16,0),(.34,.1),(.12,.35),(.14,.6),(.42,.72),(.50,1.0),(.46,1.15),(.56,1.22),(.50,1.26)],12 if fine else 7,I['bronze'],c=(0,y-2.,.28)); [tube(g,[(s*.5,y-2.,1.3),(s*.72,y-2.,1.5),(s*.62,y-2.,1.8)],.05,'goldpaint',5) for s in(-1,1)]
    F,N=both(make); return F,N,[pt('ct_templegate',-3.6,-.4,3.0),pt('ct_censer',0,5.7,1.6)]
# ---------------------------------------------------------------- restaurants up the street
def warrior(g,fine,c,turn=0.,k=1.):
    """clay soldier as tall as a man"""
    W=T(tuple(c),rz=turn,s=(k,k,k)); n=12 if fine else 6; L=lambda p,o=(0,0,0),sy=.72:lathe(g,[(r*k,z*k) for r,z in p],n,I['slate'],c=put_(W,o),sy=sy); bx(g,(0,0,.05),(.62,.46,.10),'greypaver',W); [L([(.11,.1),(.10,.35),(.13,.62)],(s*.12,0,0),1.) for s in(-1,1)]; L([(.30,.50),(.27,.72),(.22,1.02),(.27,1.28),(.24,1.42),(.08,1.48),(.07,1.56)]); L([(.05,1.52),(.105,1.60),(.11,1.72),(.07,1.82),(0,1.84)],sy=1.05); L([(0,1.80),(.06,1.84),(.05,1.94),(0,1.96)],(.03,.03,0),1.)
    for s in(-1,1): tube(g,put_(W,[(s*.27,0,1.36),(s*.35,-.02,1.10),(s*.28,-.20,.96)]),A_([.085,.075,.06])*k,'slate',7 if fine else 5)
    if fine: [bx(g,(.0,-.205-.01*(j%2),.62+.09*j),(.42-.02*abs(j-3),.03,.075),'greypaver',W) for j in range(7)]
def canopyhouse(w=21.,d=14.):
    """low restaurant: ochre walls with wide windows under a slate canopy edged in blue, an upper storey set back, and a red gate porch between two clay soldiers"""
    h=3.3; gx=-1.8
    def make(g,fine):
        r=np.random.default_rng(3); q=ring_(-w/2,0,w/2,d); [side(g,q[i],q[(i+1)%4],-.8,h,m) for i,m in((0,'ochrerender'),(1,'creamrender'),(2,'creamrender'),(3,'creamrender'))]
        for a,b in((-9.6,-7.0),(-6.4,-4.2),(.9,4.6),(5.4,7.6)): glazed(g,fine,E4,a,b,.85,2.55,3,(),'plank',.09,y=-.04,glass='innerglass',rnd=.8)
        bx(g,(0,-.10,h-.25),(w+.2,.30,.55),'chinared'); eaves(g,fine,0,h+.02,w+1.2,3.4,1.0,(.35,.35),'slatetile',.97,under='chinared',beasts=False,bare=True,disc='blue'); rod(g,(-w/2-.5,-1.72,h+.12),(w/2+.5,-1.72,h+.12),.045,'blue',5)
        u=ring_(-w/2+2.5,3.2,w/2-.8,d-.5); [side(g,u[i],u[(i+1)%4],h,h+3.0,'agedwood') for i in range(4)]; lid(g,q,h-.1,'concrete'); glazed(g,fine,T((0,3.2,0)),-w/2+3.,w/2-1.4,h+1.1,h+2.5,9,(),'plank',.07,y=-.03); eaves(g,fine,(u[0][0]+u[1][0])/2,h+3.,u[1][0]-u[0][0]+1.6,u[2][1]-u[1][1]+1.6,2.2,(.4,.4),'slatetile',.9,y=(u[0][1]+u[2][1])/2,under='chinared',beasts=True,disc='blue'); rod(g,(u[0][0]-.7,2.5,h+3.1),(u[1][0]+.7,2.5,h+3.1),.045,'blue',5)
        lathe(g,[(.34,0),(.34,2.9),(.48,3.0),(.48,3.35),(.30,3.45)],12 if fine else 7,I['corrugated' if 'corrugated' in I else 'greypaver'],c=(w/2-1.4,1.2,h+.5),cap=False)
        for s in(-1,1): bx(g,(gx+s*1.55,-.55,1.75),(.5,1.3,3.5),'chinared'); [bx(g,(gx+s*(1.55+.12*j),-.95-.10*j,3.1+.19*j),(.5+.24*j,.5+.2*j,.19),'chinared') for j in range(4)]
        bx(g,(gx,-.3,1.5),(2.6,.1,3.),'edgewhite'); bx(g,(gx,-.37,1.25),(1.7,.06,2.5),'goldpaint'); [bx(g,(gx+s*.41,-.41,1.25),(.72,.04,2.3),'bayglass') for s in(-1,1)]; bx(g,(gx,-.95,4.0),(4.4,1.0,.5),'chinared'); board(g,T((gx,-.62,3.22)),'萬多福',2.3,.72,'plank','goldpaint','ochrebronze',.08,e=.5); eaves(g,fine,gx,4.25,5.2,2.8,1.0,(.5,.5),'slatetile',.74,y=-.6,under='chinared',beasts=True,disc='edgewhite'); bx(g,(gx,-2.0,.02),(2.0,1.5,.03),'chinared')
        [warrior(g,fine,(gx+s*2.25,-1.35,.0),0,1.06) for s in(-1,1)]
        for a,b in((-w/2+.4,gx-2.9),(gx+3.2,w/2-.4)): bx(g,((a+b)/2,-.75,.45),(b-a,.5,.45),'amberwood'); bx(g,((a+b)/2,-1.25,.42),(b-a,.42,.07),'amberwood'); [bx(g,(x,-1.25,.2),(.08,.36,.4),'plank') for x in np.arange(a+.2,b,1.5)]; [lathe(g,[(0,0),(.26,.10),(.22,.36),(0,.46)],7 if fine else 5,I['boxsprig'],c=(x,-.75,.62),cap=False) for x in np.arange(a+.3,b,.46 if fine else .9)]
        [bx(g,(-w/2-.4+s*.95,-.6,3.6),(.14,.14,7.2),'chinapost') for s in(-1,1)]; board(g,T((-w/2-.4,-.60,6.3)),'福多萬',2.3,1.15,'redrender','yellow','chinapost',0.,e=.62); board(g,T((-w/2-.4,-.60,7.25)),'理料華中',2.3,.55,'redrender','yellow','chinapost',0.,e=.40)
        bx(g,(0,-1.6,-.22),(w,3.2,.4),'greypaver')
    F,N=both(make); return F,N,[pt('ct_warrior',gx+2.25,-1.7,1.3),pt('ct_corbelgate',gx,-1.4,4.1)]
def teahouse(w=15.,d=10.,fh=3.3):
    """two-storey tea house of dark timber: shops below, a gallery with a red railing above, a low slate roof"""
    h=2*fh
    def make(g,fine):
        r=np.random.default_rng(3); q=ring_(-w/2,0,w/2,d); [plainwall(g,fine,wall_(q[i],q[(i+1)%4]),L,0,h,2,'greypaver',r) for i,L in((1,d),(2,w),(3,d))]; n=6; X=np.linspace(-w/2+.15,w/2-.15,n+1); pane(g,E4,-w/2,w/2,0,fh,'blackstone',y=.9); pane(g,E4,-w/2,w/2,fh,h,'blackstone',y=1.7); bx(g,(0,.8,fh),(w,1.9,.24),'plank'); bx(g,(0,.5,.06),(w,1.1,.14),'greypaver'); bx(g,(0,0,h-.12),(w,.3,.30),'plank')
        for x in X: bx(g,(x,0,fh/2),(.20,.20,fh),'blackmetal'); bx(g,(x,0,fh*1.5),(.17,.17,fh),'plank')
        for i,(a,b) in enumerate(zip(X[:-1],X[1:])):
            glazed(g,fine,E4,a+.14,b-.14,.15,2.35,3,(.4,),'honeypanel' if i<2 else 'plank',.06,y=.6,glass='innerglass',rnd=r.random()); glazed(g,fine,E4,a+.14,b-.14,fh+.2,fh+2.3,3,(.4,),'plank',.06,y=1.5,glass='bayglass')
            [bx(g,((a+b)/2,-.02,fh+z),(b-a,.07,.07),'chinapost') for z in(.25,.95)]; [bx(g,(a+.1+(b-a-.2)*j/(9 if fine else 4),-.02,fh+.6),(.05,.05,.7),'chinapost') for j in range(10 if fine else 5)]; fine and fret(g,fine,E4,a+.1,b-.1,h-.62,h-.28,'plank',y=0)
        bx(g,(0,-.10,2.72),(w,.14,.62),'blackmetal'); [board(g,T((x,-.20,2.72)),t,l,.52,'blackmetal','goldpaint','plank',0.,e=.34) for x,t,l in((-5.2,'閣茶',2.6),(0,'春迎月山',4.2),(5.2,'樓香',2.6))]; eaves(g,fine,0,fh+.02,w+.5,1.2,.3,(.1,.1),'slatetile',.98,under='plank',beasts=False,bare=True,disc='plank')
        eaves(g,fine,0,h,w+1.7,d+1.9,1.9,(.28,.28),'slatetile',.94,y=d/2,under='plank',beasts=False,disc='plank'); bx(g,(0,d/2,h-.02),(w,d,.1),'plank'); bx(g,(0,-1.2,-.2),(w,2.4,.42),'greypaver')
    F,N=both(make); return F,N,[pt('ct_teagallery',2.,-.2,fh+.9)]
# ---------------------------------------------------------------- the station across the road
def incheonstation(w=27.,d=7.,h=7.6):
    """white station of the sixties: a high middle with a band of narrow windows between fins over a long canopy, lower wings, and its name in blue letters on the roof"""
    def make(g,fine):
        bx(g,(0,d/2,h/2-.3),(w,d,h+.6),'creamrender'); bx(g,(0,.1,h+.08),(w+.5,d*.1+.6,.34),'discream'); lid(g,ring_(-w/2,0,w/2,d),h,'concrete'); pane(g,E4,-w/2+3.2,w/2-3.6,4.55,6.55,'bayglass',y=-.03,cell=(.85,1.))
        for x in np.linspace(-w/2+3.2,w/2-3.6,13): bx(g,(x,-.22,5.55),(.30,.50,2.3),'creamrender')
        if fine: [bx(g,(x,-.10,5.55),(.10,.18,2.0),'edgewhite') for x in np.linspace(-w/2+3.2,w/2-3.6,37)]
        [bx(g,((-.4)/2,-.24,z),(w-6.4,.54,.24),'creamrender') for z in(4.42,6.68)]; bx(g,(.2,-.95,3.95),(w-4.2,2.1,.20),'discream'); pane(g,E4,-w/2+3.4,w/2-3.4,.05,3.1,'blackstone',y=-.02); bx(g,(0,-.14,3.42),(w-7.,.2,.62),'blackmetal'); bx(g,(1.6,-.26,3.42),(5.6,.06,.60),'deepblue' if 'deepblue' in I else 'blue'); word(g,E4,'인천역',1.0,3.26,.34,'edgewhite',y=-.30)
        for x0,x1,m in((-9.9,-7.7,'innerglass'),(-7.3,-5.0,'pumpkin' if 'pumpkin' in I else 'orangerender'),(-4.6,-3.0,'innerglass'),(4.3,6.0,'bayglass'),(7.2,9.6,'innerglass')): pane(g,E4,x0,x1,.1,2.85,m,y=-.05); bx(g,((x0+x1)/2,-.07,2.9),(x1-x0,.08,.1),'edgewhite')
        for x in(-2.4,.9,3.9): bx(g,(x,-.12,1.6),(.55,.35,3.2),'creamrender')
        for x0,x1,hh,s in((w/2,w/2+12.,5.6,3.),(-w/2-19.,-w/2,4.2,3.)):
            x=(x0+x1)/2; l=x1-x0; bx(g,(x,s+2.,hh/2-.3),(l,4.,hh+.6),'creamrender'); bx(g,(x,s-.1,hh+.06),(l+.2,.5,.26),'discream'); [pane(g,E4,a-.75,a+.75,1.1,2.5,'bayglass',y=s-.03) for a in np.arange(x0+2.,x1-1.,3.3)]; hh>5 and [pane(g,E4,a-.6,a+.6,3.7,4.8,'bayglass',y=s-.03) for a in np.arange(x0+2.,x1-1.,3.3)]; lid(g,ring_(x0,s,x1,s+4.),hh,'concrete')
        for x in(-3.6,-.9,1.8,4.5): rod(g,(x-1.,.3,h),(x-1.,.3,h+4.),.06,'blackmetal',5)
        [rod(g,(-5.6,.3,h+z),(4.4,.3,h+z),.045,'blackmetal',5) for z in(1.55,1.9,3.9)]; word(g,E4,'인천역',-.6,h+1.95,1.95,'blue',deep=.22,pitch=1.75,y=.12); bx(g,(-.6,.2,h+1.05),(8.4,.10,.06),'blue')
    F,N=both(make); return F,N,[pt('ct_station',-.6,0,h+2.9)]
MAKE=dict(noodlemuseum=noodlemuseum,culturehall=culturehall,historyhall=historyhall,gildedgate=gildedgate,chinatemple=temple,canopyhouse=canopyhouse,teahouse=teahouse,incheonstation=incheonstation)
