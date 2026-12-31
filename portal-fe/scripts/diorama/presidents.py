"""The hall of the presidents at Cheongnamdae: a smaller sister of the Blue House, granite walls under a teal hip-and-gable roof with white ridges, a balcony on square piers all round,
a porch on four round columns, and a double stair with a pine in a box between its flights. Sizes come from two photographs of the front whose cameras were solved together; sides and back are estimates.
Same axes as masonry.py: front = -Y, x right, z up, metres; the origin is the middle of the hall, z=0 its floor. `y_(r)`: metres behind the foot of the stairs. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,hole,shape,wall,frame_y,pt
from cheongnam import lib,light,frame as _f,tuft,rod
import works,prison
G,W_,T_,D='granite','cleanwall','halltile','dark'; E_=np.eye(4); PITCH=.42; FOOT=-5.
y_=lambda r:r-60.8
ease=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
block=lambda g,x0,x1,y0,y1,z0,z1,mat=G,top=None:H.ashlar(g,E_,x0,x1,y0,y1,z0,z1,mat,top or mat)
def face(g,V,mat,to,uv=None,smooth=False):
    """sheet of points turned so that it looks the way of `to`"""
    V=np.asarray(V,float); n=np.cross(V[1:,:-1]-V[:-1,:-1],V[:-1,1:]-V[:-1,:-1]).sum((0,1))
    if uv is None: a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[:,0],axis=0),axis=1))]; b=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[0],axis=0),axis=1))]; uv=np.stack(np.meshgrid(b,a),-1)
    grid(g,V,I[mat],uv=uv,smooth=smooth,flip=bool((n*np.asarray(to,float)).sum()>0))
def ridge(g,P,w,h,lite,mat=W_,dip=.25):
    """white plastered ridge along a line of points, a little wider at its foot"""
    P=np.asarray(P,float); sweep(g,[(-w/2*1.12,-dip),(w/2*1.12,-dip),(w/2,h*.25),(w/2,h),(-w/2,h),(-w/2,h*.25)],P,I[mat])
def palace_roof(S,g,A,B,X,F,ze,rise,lift,wall_,lite,fascia=.30,cap=(.46,.72),bend=.38,end=None,pins=True,c=(0.,0.),rows=True):
    """hip-and-gable roof. A, B: half size of the eaves; X: half length of the ridge; F: how far in from the front eave the gable starts; ze: tiles at the middle of the eave; rise to the ridge; lift of the corners;
    wall_: half width, half depth and height of the top of the wall the soffit runs to; end: height of the underside of the blocks at the corners"""
    cx,cy=c; pf=lambda d:rise*((1-bend)*(d/B)+bend*(d/B)**2); xh=lambda s:A-(A-X)*s; yh=lambda s:B-F*s; up=lambda u,s:lift*np.abs(u)**3.4*np.clip(1-s,0,1)**1.4
    fz=lambda x,d:ze+pf(d)+up(np.clip(x/xh(np.minimum(d/F,1)),-1,1),np.minimum(d/F,1)); sz=lambda y,s:ze+pf(F*s)+up(np.clip(y/yh(s),-1,1),s)
    nu=9 if lite else 25; ns=3 if lite else 5; ng=3 if lite else 8; q=.088*PITCH/.30
    for e in(-1,1):
        s=np.linspace(0,1,ns)[:,None]; u=np.linspace(-1,1,nu)[None]; x=xh(s)*u; d=s*F+0*u; face(g,np.stack([cx+x,cy+e*(B-d),fz(x,d)],-1),T_,(0,e*.3,1))
        d=np.linspace(F,B,ng)[:,None]+0*u; x=X*u+0*d; face(g,np.stack([cx+x,cy+e*(B-d),fz(x,d)],-1),T_,(0,e*.3,1))
        s=np.linspace(0,1,ns)[:,None]; y=yh(s)*u; face(g,np.stack([cx+e*(xh(s)+0*u),cy+y,sz(y,s+0*u)],-1),T_,(e*.3,0,1))
    # rows of round tiles with their end caps
    if not lite and rows:
        a=np.radians([180,140,105,75,40,0]); C=[]
        def row(P,side,fall):
            e=np.array([side*np.cos(t)*q+np.array([0,0,1.])*np.sin(t)*q for t in a]); P=np.array(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; grid(g,P[:,None]+e[None],I[T_],uv=np.stack([np.c_[np.cos(a)*q,np.full(6,l)] for l in L]),rnd=.5); f=(P[0]-P[1])/np.linalg.norm(P[0]-P[1]); x=side; C.append(frame(P[0]+[0,0,.02],x,np.cross(f,x),f)@T(s=PITCH/.30))
        for e in(-1,1):
            n=int(A/PITCH)
            for i in range(-n,n+1):
                x=i*PITCH; m=B if abs(x)<X-.2 else F*(A-abs(x))/(A-X)
                if m<.35: continue
                d=np.linspace(-.07,m,max(3,int(m/1.7)+2)); row(np.c_[cx+0*d+x,cy+e*(B-d),fz(x,np.clip(d,0,None))],np.array([-e*1.,0,0]) if e>0 else np.array([1.,0,0]),0)
            n=int(B/PITCH)
            for i in range(-n,n+1):
                y=i*PITCH; m=1. if abs(y)<B-F else (B-abs(y))/F
                if m<.08: continue
                s=np.linspace(-.01,m,max(3,int(m*(A-X)/1.7)+2)); row(np.c_[cx+e*(xh(s)),cy+0*s+y,sz(y,np.clip(s,0,None))],np.array([0,e*1.,0]),0)
        S.put('eavecap',C)
    # fascia, soffit
    u=np.linspace(-1,1,nu); hw,hd,zt=wall_
    for e in(-1,1):
        for V,o in((np.c_[cx+A*u,cy+e*np.full(nu,B),ze+up(u,0)],(0,e,0)),(np.c_[cx+e*np.full(nu,A),cy+B*u,ze+up(u,0)],(e,0,0))):
            o=np.array(o,float); face(g,np.stack([V-[0,0,fascia],V-[0,0,.02]]),W_,o); face(g,np.stack([V+o*.05-[0,0,.05],V+o*.05+[0,0,.03]]),T_,o)
            t=np.abs(o[1])>.5; K=np.c_[cx+hw*u,cy+e*np.full(nu,hd),np.full(nu,zt)] if t else np.c_[cx+e*np.full(nu,hw),cy+hd*u,np.full(nu,zt)]; b=V-[0,0,fascia]; face(g,np.stack([b,(b+K)/2+[0,0,.0],K]),W_,(0,0,-1))
            if not lite:   # joints between the panels of the soffit
                n=int((A if t else B)*2/2.2)
                for v in np.linspace(-1,1,n+1)[1:-1]:
                    p,r=[np.array([np.interp(v,u,M_[:,k]) for k in range(3)]) for M_ in(b,K)]; w=np.array([.011,0,0]) if t else np.array([0,.011,0]); face(g,[[p-w-[0,0,.012],p+w-[0,0,.012]],[r-w-[0,0,.012],r+w-[0,0,.012]]],'zincsteel',(0,0,-1))
    # ridges, gables
    w,h=cap; zr=ze+rise; x=np.linspace(-1,1,5 if lite else 15); ridge(g,np.c_[cx+(X+w*.35)*x,cy+0*x,zr-.02+.022*X*np.abs(x)**2.6],w,h,lite)
    for sx in(-1,1):
        for sy in(-1,1):
            d=np.linspace(F-.25,B-w*.3,3 if lite else 8); ridge(g,np.c_[np.full(len(d),cx+sx*(X+.0)),cy+sy*(B-d),fz(X,d)+(.022*X)*((d-F)/(B-F)).clip(0)**3],w,h*.86,lite)
            s=np.linspace(1.03,.0,3 if lite else 8); ridge(g,np.c_[cx+sx*xh(s),cy+sy*yh(s),ze+pf(F*s)+up(1,s)],w,h*.88,lite); k=np.array([sx*(A-X),sy*F]); k/=np.hypot(*k); a_=np.arctan2(k[1],k[0]); e_=end if end is not None else ze-fascia-.3; zc=ze+lift+h*.90; box(g,(cx+sx*(A-.12),cy+sy*(B-.10),(zc+e_)/2),(w*1.5,w*1.12,zc-e_),0,I[W_],T=T((cx+sx*(A-.12),cy+sy*(B-.10),0),rz=a_)@T((-cx-sx*(A-.12),-cy-sy*(B-.10),0)))
            if pins and not lite: S.put('guard',[T((cx+sx*xh(s),cy+sy*yh(s),float(ze+pf(F*s)+up(1,s)+h*.86))) for s in np.arange(.08,.98,.12)])
        W=frame_y((cx+sx*(X-w*.45),cy),(sx,0)); d=np.linspace(F,B,8); q_=[(y,z) for y,z in zip(d-B,fz(X,d)-.05)]; q_+=[(-y,z) for y,z in q_[::-1][1:]]; poly(g,W,q_+[(B-F,ze+pf(F)-.4),(F-B,ze+pf(F)-.4)],0,G); bump(g,W,F-B,B-F,ze+pf(F)+.1,ze+pf(F)+.42,.10,W_)
    if pins and not lite: S.put('guard',[T((cx+x*X,cy,float(zr-.02+.022*X*abs(x)**2.6+h))) for x in np.linspace(-.96,.96,18)])
def baluster(S):
    a=M(); box(a,(0,0,.03),(.19,.19,.06),0,I[G]); lathe(a,[(.055,.06),(.085,.14),(.085,.22),(.045,.29),(.05,.33),(.10,.38),(.10,.42)],8,I[G]); S.lib['rail_post']=('works',a)
def hall(lite=False):
    S=H.Scene(); g=S.g('b'); lib(S); baluster(S); yf,yk=y_(46.34),y_(75.3); hw=20.18; bay=4.35; bx,by0,by1=21.81,y_(41.58),y_(76.9); cz=(yf+yk)/2
    # ground storey: granite piers under the balcony, a wall with tall dark windows behind them, glazed doors in the middle
    H.ashlar(g,E_,-bx-1.4,bx+1.4,by0-1.6,by1+1.4,-1.1,0,G,'slab')
    px=[(-19.59+4.353*i) for i in range(10)]
    for x in px:
        if abs(x)>5.6 or 1: block(g,x-.45,x+.45,by0+.05,by0+.95,0,4.81)
        block(g,x-.45,x+.45,by1-.95,by1-.05,0,4.81)
    for y in np.linspace(by0+.5,by1-.5,8)[1:-1]:
        for s in(-1,1): block(g,s*19.59-.45,s*19.59+.45,y-.45,y+.45,0,4.81)
    lw=18.9; S_=frame_y((0,yf),(0,-1)); O=[hole(x,.0 if 0 else .12,2.7,3.55) for x in [s*(6.52+bay*i+2.18) for s in(-1,1) for i in range(3)]]; wall(g,S_,-lw,-6.0,0,4.85,[o for o in O if o['x']<0],G,.18); wall(g,S_,6.0,lw,0,4.85,[o for o in O if o['x']>0],G,.18)
    for o in O: light(g,S_,o,(1,1),.18,lite,mat='blackmetal',rail_=1.05)
    poly(g,S_,[(-6,3.62),(6,3.62),(6,4.85),(-6,4.85)],.0,'plaster')
    for a,b in((-5.9,-2.25),(-2.0,2.0),(2.25,5.9)): light(g,S_,hole((a+b)/2,0,b-a,3.62),(1,1.05,1.05,1),.05,lite,mat='zincsteel',door=True); [bump(g,S_,a+(b-a)*t-.0,a+(b-a)*t+.9*(b-a)/4,2.32,2.40,.05,'zincsteel',.05) for t in(0,.25,.5,.75)] if not lite else None
    for x in(-6,-2.12,2.12,6): bump(g,S_,x-.14,x+.14,0,4.85,.12,G)
    for w_,a,b in((frame_y((lw,0),(1,0)),yf,yk),(frame_y((0,yk),(0,1)),-lw,lw),(frame_y((-lw,0),(-1,0)),-yk,-yf)): n=int((b-a)/bay); c=(a+b)/2; X=[c+bay*(i-(n-1)/2) for i in range(n)]; Q=[hole(x,.12,2.7,3.55) for x in X]; wall(g,w_,a,b,0,4.85,Q,G,.18); [light(g,w_,o,(1,1),.18,lite,mat='blackmetal',rail_=1.05) for o in Q]
    # balcony all round
    for w_,a,b in((frame_y((0,by0),(0,-1)),-bx,bx),(frame_y((bx,0),(1,0)),by0,by1),(frame_y((0,by1),(0,1)),-bx,bx),(frame_y((-bx,0),(-1,0)),-by1,-by0)):
        poly(g,w_,[(a,4.81),(b,4.81),(b,6.46),(a,6.46)],0,G); bump(g,w_,a-.05,b+.05,6.40,6.50,.05,G); quad(g,w_,(a,0,6.50),(b,0,6.50),(b,.34,6.50),(a,.34,6.50),G); quad(g,w_,(b,.34,6.2),(a,.34,6.2),(a,.34,6.50),(b,.34,6.50),G); bump(g,w_,a+.05,b-.05,6.95,7.07,.0,G,.09) if lite else box(g,(0,0,0),(b-a-.1,.13,.12),0,I[G],T=w_@T(((a+b)/2,.17,7.01)))
        n=int(round((b-a)/1.09)); lite or S.put('rail_post',[w_@T((x,.17,6.50)) for x in np.linspace(a+.17,b-.17,n+1)])
        if not lite:
            for x in(px if abs(b-a)>40 else np.linspace(a+2.4,b-2.4,7)): bump(g,w_,x-.29,x+.29,5.36,5.94,.035,G); bump(g,w_,x-.17,x+.17,5.48,5.82,.06,G)
    for a,b,c,e in((-bx,bx,by0,yf),(-bx,bx,yk,by1),(-bx,-lw,yf,yk),(lw,bx,yf,yk)): quad(g,E_,(a,c,6.2),(b,c,6.2),(b,e,6.2),(a,e,6.2),G); quad(g,E_,(a,e,4.81),(b,e,4.81),(b,c,4.81),(a,c,4.81),W_)
    # upper storey: pilasters, lintels, a slit over every window
    for w_,a,b,n,p in((S_,-hw,hw,9,bay),(frame_y((hw,0),(1,0)),yf,yk,7,(yk-yf-1.)/7),(frame_y((0,yk),(0,1)),-hw,hw,9,bay),(frame_y((-hw,0),(-1,0)),-yk,-yf,7,(yk-yf-1.)/7)):
        c=(a+b)/2; X=[c+p*(i-(n-1)/2) for i in range(n)]; O=[hole(x,6.55,2.42,8.54) for x in X]; wall(g,w_,a,b,6.2,8.85,O,G,.20); Q=[hole(x,9.0,2.42,9.32) for x in X]; wall(g,w_,a,b,8.85,10.6,Q,G,.20)
        for o in O: light(g,w_,o,(1,1.25,1.25,1),.20,lite,mat='blackmetal',pane='curtainglass')
        for o in Q: poly(g,w_,shape(o),.20,'curtainglass'); lite or bump(g,w_,o['x']-1.21,o['x']+1.21,9.24,9.32,.05,'blackmetal',.20)
        bump(g,w_,a-.12,b+.12,10.02,10.56,.14,G)
        for i in range(n+1): x=c+p*(i-n/2); bump(g,w_,x-.25,x+.25,6.2,10.02,.13,G)
        if not lite: [bump(g,w_,x-p/2+.25,x+p/2-.25,9.58,9.95,.10,G) for x in X]; [bump(g,w_,x+s*1.62-.36+0,x+s*1.62+.36,6.2,9.58,.05,G) for x in X for s in(-1,1)]
    palace_roof(S,S.g('roof'),24.03,(77.93-43.67)/2,16.0,5.4,11.42,6.75,.95,(hw,(yk-yf)/2,10.56),lite,end=10.75,c=(0,cz),cap=(.50,.74))
    lite or [rod(g,(x,cz,18.8),(x,cz,20.6),.025,'metal',5) for x in(-15.6,0,15.6)]
    # porch
    cols=(-5.55,-2.16,2.16,5.55); yc=y_(32.6); yi=y_(41.0); p=S.g('porch')
    for x in cols:
        lathe(p,[(.50,0),(.50,4.30),(.60,4.34),(.60,4.48)],14 if not lite else 8,I[G],c=(x,yc,0),smooth=True)
        abs(x)>5 and lathe(p,[(.50,0),(.50,4.30),(.60,4.34),(.60,4.48)],14 if not lite else 8,I[G],c=(x,yi,0),smooth=True)
    y1=by0+.0; H.ashlar(p,E_,-6.05,6.05,yc-.45,yc+.45,4.46,5.26,W_,W_); [H.ashlar(p,E_,s*5.6-.45,s*5.6+.45,yc+.45,y1,4.46,5.26,W_,W_) for s in(-1,1)]; quad(p,E_,(-5.2,y1,4.62),(5.2,y1,4.62),(5.2,yc+.4,4.62),(-5.2,yc+.4,4.62),W_)
    yo,yb=y_(31.35),y_(41.5); palace_roof(S,p,6.95,(yb-yo)/2,4.85,2.75,5.52,2.05,.36,(6.05,(yb-yo)/2-1.0,5.24),lite,fascia=.22,cap=(.34,.46),end=5.02,pins=False,c=(0,(yo+yb)/2),bend=.30)
    w_=frame_y((0,yc-.45),(0,-1)); box(p,(0,0,0),(3.15,.10,.76),0,I['blackmetal'],T=w_@T((0,-.10,4.90))); lite or prison.letters(p,w_,'대통령기념관',lambda i:(-1.2+.48*i,4.90,0),.40,-.17,'edgewhite',.12)
    # paving round the hall, stairs
    e=y_(19.12); stair_(g,lite)
    return S
def stair_(g,lite):
    """two flights side by side with a landing, a recess for a potted pine between them, a terrace and one broad flight on its axis"""
    run=[(0.,FOOT)]; r=0.
    def steps(x0,x1,r0,z0,n,tread,h):
        for i in range(n): a=y_(r0+i*tread); b=y_(r0+n*tread)+.05; z=z0+(i+1)*h; W=frame_y((0,a),(0,-1)); quad(g,W,(x0,0,z-h),(x1,0,z-h),(x1,0,z),(x0,0,z),G); quad(g,E_,(x0,a,z),(x1,a,z),(x1,a+tread,z),(x0,a+tread,z),G); lite or quad(g,W,(x0,-.012,z-.035),(x1,-.012,z-.035),(x1,-.012,z),(x0,-.012,z),'stone')
    t=.33; h=.165
    for s in(-1,1):
        x0,x1=sorted((s*1.94,s*5.56)); steps(x0,x1,0,FOOT,15,t,h); z=FOOT+15*h; quad(g,E_,(x0,y_(4.95),z),(x1,y_(4.95),z),(x1,y_(7.),z),(x0,y_(7.),z),G); steps(x0,x1,7.,z,5,t,h)
        for a,b in((1.52,1.94),(5.56,5.98)):
            u,v=sorted((s*a,s*b)); K=[(-.42,FOOT-.6),(8.9,FOOT-.6),(8.9,-1.70+.78),(8.55,-1.70+.78),(6.95,z+.86),(4.9,z+.86),(-.42,FOOT+.80)]
            for W,q in((frame_y((v,0),(1,0)),[(y_(r_),z_) for r_,z_ in K]),(frame_y((u,0),(-1,0)),[(-y_(r_),z_) for r_,z_ in K])): poly(g,W,q,0,G)
            T_o=[(r_,z_) for r_,z_ in K[2:]]; w=.05
            for (r0,z0),(r1,z1) in zip(T_o[:-1],T_o[1:]): quad(g,E_,(u-w,y_(r1),z1),(v+w,y_(r1),z1),(v+w,y_(r0),z0),(u-w,y_(r0),z0),G); [quad(g,E_,*(c if k>0 else c[::-1]),G) for k,c in((1,((v+w,y_(r1),z1-.13),(v+w,y_(r0),z0-.13),(v+w,y_(r0),z0),(v+w,y_(r1),z1))),(-1,((u-w,y_(r1),z1-.13),(u-w,y_(r0),z0-.13),(u-w,y_(r0),z0),(u-w,y_(r1),z1))))]
            W=frame_y((0,y_(-.42)),(0,-1)); quad(g,W,(u,0,FOOT-.6),(v,0,FOOT-.6),(v,0,FOOT+.80),(u,0,FOOT+.80),G); quad(g,frame_y((0,y_(8.9)),(0,1)),(-v,0,-1.7),(-u,0,-1.7),(-u,0,-.92),(-v,0,-.92),G)
    W=frame_y((0,y_(4.9)),(0,-1)); poly(g,W,[(-1.54,-2.5),(1.54,-2.5),(1.54,-1.70),(-1.54,-1.70)],0,G); bump(g,W,-1.54,1.54,-2.62,-2.50,.06,G); poly(g,frame_y((0,y_(6.2)),(0,-1)),[(-1.54,FOOT),(1.54,FOOT),(1.54,-2.5),(-1.54,-2.5)],0,G); quad(g,E_,(-1.54,y_(6.2),-2.55),(1.54,y_(6.2),-2.55),(1.54,y_(4.9),-2.55),(-1.54,y_(4.9),-2.55),G); quad(g,E_,(-1.54,y_(-.4),FOOT+.02),(1.54,y_(-.4),FOOT+.02),(1.54,y_(6.2),FOOT+.02),(-1.54,y_(6.2),FOOT+.02),'slab')
    quad(g,E_,(-1.55,y_(4.9),-1.7),(1.55,y_(4.9),-1.7),(1.55,y_(8.65),-1.7),(-1.55,y_(8.65),-1.7),'slab'); H.ashlar(g,E_,-5.98,5.98,y_(8.65),y_(15.9),-2.6,-1.70,G,'slab'); steps(-4.02,4.02,15.8,-1.70,10,.33,.17); H.ashlar(g,E_,-4.4,4.4,y_(19.1),y_(31.2),-.6,.0,G,'slab')
    for s in(-1,1):
        u,v=sorted((s*4.02,s*4.40)); K=[(15.45,-2.4),(19.4,-2.4),(19.4,.22),(19.1,.22),(15.45,-1.48)]
        for W,q in((frame_y((v,0),(1,0)),[(y_(r_),z_) for r_,z_ in K]),(frame_y((u,0),(-1,0)),[(-y_(r_),z_) for r_,z_ in K])): poly(g,W,q,0,G)
        [quad(g,E_,(u,y_(r1),z1),(v,y_(r1),z1),(v,y_(r0),z0),(u,y_(r0),z0),G) for (r0,z0),(r1,z1) in zip(K[2:-1],K[3:])]; quad(g,frame_y((0,y_(15.45)),(0,-1)),(u,0,-2.4),(v,0,-2.4),(v,0,-1.48),(u,0,-1.48),G); quad(g,frame_y((0,y_(19.4)),(0,1)),(-v,0,0),(-u,0,0),(-u,0,.22),(-v,0,.22),G)
def hall_(): return hall(True),hall(),[pt('hallroof',-6.,y_(47.5),13.2),pt('presidentporch',0,y_(31.4),5.0),pt('halldeck',13.,y_(41.4),5.7),pt('squarepier',15.25,y_(41.5),2.4),pt('doublestair',-3.7,y_(3.),-3.4)]
# ---------------------------------------------------------------- the ground in front
LEFT=[(-21.3,-25.5),(-21.5,-21.5),(-22.,-8.6),(-22.2,2.9),(-22.7,13.4),(-22.6,21.6),(-20.,28.9),(-15.5,33.6),(-9.,35.2),(-4.,35.4)]; RIGHT=[(26.8,-25.5),(25.5,-22.),(22.6,-12.),(20.6,-3.),(19.7,4.),(20.4,13.4),(20.,22.2),(17.2,28.3),(11.8,32.9),(6.2,35.2),(4.,35.4)]
road=lambda r:FOOT+np.clip(.25+(np.asarray(r,float)+25.5)*.1055,.1,5.)
KERB=19.4
edge=lambda r:np.interp(r,[-33,-27,-20,-12,-6,-2,0,.5,.9,15.7,15.75],[17.8,17.5,17.,16.,14.5,12.,9.,6.4,5.8,5.8,4.2])
def lie(x,r):
    """height of the grass: a level lawn below a curved wall of boulders, a slope up to the level of the porch, the drives climbing at both sides, banks beyond"""
    x,r=np.broadcast_arrays(np.asarray(x,float),np.asarray(r,float)); a=np.abs(x); mid=np.interp(r,[.5,1.6,9.5,18.,40],[FOOT+1.05,FOOT+1.2,-1.62,-.08,-.04]); e=edge(r); t=np.clip((a-e)/(KERB-e),0,1); up=mid*(1-t)+road(r)*t+.50*np.clip(a-25.5,0,14.); return np.where(a<e-.02,np.where(r<.9,FOOT,mid),up)
def curve(P,n=3):
    P=np.array(P,float)
    for _ in range(n): Q=np.empty((2*len(P)-2,2)); Q[0::2]=P[:-1]*.75+P[1:]*.25; Q[1::2]=P[:-1]*.25+P[1:]*.75; P=np.r_[P[:1],Q,P[-1:]]
    return P
def strip_(g,P,w,z,mat,lite,off=0.):
    P=np.asarray(P); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; V=np.stack([np.c_[P+n*(off+k),np.broadcast_to(z,len(P))] for k in(-w/2,w/2)],1); V[...,1]=y_(V[...,1]); face(g,V,mat,(0,0,1),uv=np.stack([np.c_[np.full(len(P),k),L] for k in(-w/2,w/2)],1),smooth=True); return V
def needles(g,c,out,s,n,R,spread=(1,1,1)):
    """shoots of pine round a point: two crossed sprays each, growing outwards"""
    for _ in range(n):
        d=R.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2]); o=np.asarray(c)+d*np.asarray(spread)*R.uniform(.45,1.); u=d*.8+np.asarray(out,float); u/=np.linalg.norm(u); v=np.cross(u,R.normal(size=3)); v/=np.linalg.norm(v); k=s*.95*R.uniform(.8,1.2)
        for w in(v,np.cross(u,v)): w=w*k*.62; e=u*k; g.add([o-e*.5-w,o+e*1.5-w,o+e*1.5+w,o-e*.5+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['pinetuft'],.25+.75*float(R.random()))
def dishpine(g,x,y,z,h,w,lite,R):
    """trained pine with several stems and a flat, dish-shaped crown"""
    for i in range(6): a=i*1.047+R.uniform(-.2,.2); m=np.array([x+np.cos(a)*w*.15,y+np.sin(a)*w*.15,z+h*.42]); rod(g,(x+np.cos(a)*.06,y+np.sin(a)*.06,z-.1),m,.05,'bark',5); [rod(g,m,(x+np.cos(b)*w*k,y+np.sin(b)*w*k,z+h*.80),.026,'bark',4) for b,k in((a-.4,.36),(a+.1,.22),(a+.5,.40))]
    for _ in range(70 if lite else 1200): a=R.uniform(0,6.283); q=np.sqrt(R.random()); needles(g,(x+np.cos(a)*q*w/2,y+np.sin(a)*q*w/2,z+h*(.76+.22*np.sqrt(max(0,1-q*q))*R.uniform(.3,1.))),(0,0,.8),.32 if lite else .14,1,R,(.05,.05,.03))
def boxpine(g,x,y,z,lite,R):
    box(g,(x,y,z+.45),(1.70,1.10,.90),0,I['timber']); lite or [box(g,(x,y-.556,z+.08+.18*i),(1.72,.02,.012),0,I['dark']) for i in range(1,5)]; [box(g,(x+s*.84,y-.55,z+.46),(.08,.06,.94),0,I['timber']) for s in(-1,1)]; box(g,(x,y,z+.92),(1.5,.9,.04),0,I['duff'])
    rod(g,(x,y,z+.9),(x+.03,y,z+1.42),.075,'bark',7); E=[]
    for i in range(26): a=i*2.4; k=R.uniform(.25,.98); e=np.array([x+np.cos(a)*k*.86,y+np.sin(a)*k*.66,z+1.62+.95*(1-k**2)*R.uniform(.5,1.)+R.uniform(0,.25)]); rod(g,(x+.03,y,z+1.25+.02*i),e,.024,'bark',4); E.append(e)
    for _ in range(60 if lite else 640): d=R.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2])*1.15-.22; needles(g,np.array([x,y,z+1.66])+d*[.94,.74,.96]*R.uniform(.50,1.)**.7,d+[0,0,.35],.30 if lite else .17,1 if lite else 3,R,(.09,.09,.09))
def slabs(g,x0,x1,r0,r1,z,lite,R):
    """path of dark flat stones: rough oblongs laid across the way in uneven courses, grass in the joints, a ragged edge"""
    if lite: quad(g,E_,(x0,y_(r0),z+.03),(x1,y_(r0),z+.03),(x1,y_(r1),z+.03),(x0,y_(r1),z+.03),'flagstone'); return
    r=r0
    while r<r1:
        d=R.uniform(.34,.66); x=x0+R.uniform(-.22,.12)
        while x<x1-.18:
            w=R.uniform(.42,1.15); w=min(w,x1+R.uniform(-.1,.22)-x); j=lambda s:R.uniform(-s,s); c=[(x+.03+j(.03),r+.03+j(.04)),(x+w-.03+j(.03),r+.03+j(.04)),(x+w-.03+j(.05),r+d-.03+j(.05)),(x+.03+j(.05),r+d-.03+j(.05))]
            if w>.28:
                P=[]
                for (a,b),(e,f) in zip(c,c[1:]+c[:1]): P+=[(a+(e-a)*.14,b+(f-b)*.14),(a+(e-a)*.55+j(.02),b+(f-b)*.55+j(.02)),(a+(e-a)*.86,b+(f-b)*.86)]
                P=np.array(P); h=z+.022+R.uniform(0,.014); k=R.random(); V=np.c_[P[:,0],y_(P[:,1]),np.full(len(P),h)]; g.add(V,[list(range(len(V)))],[[(p[0]+k*9,p[1]) for p in P]],I['flagstone'],k); D=V-[0,0,.05]; n=len(V)
                for i in range(n): q=(i+1)%n; g.add([D[i],D[q],V[q],V[i]],[[0,1,2,3]],None,I['flagstone'],k)
            x+=w
        r+=d
def bushes(S,lite,R):
    """low rounded shrubs, set many times: leaves close over a dark middle"""
    from works import ball
    for k,(mat,n,s) in {'azalea':('azaleasprig',260,.085),'azalea2':('azaleasprig',260,.085),'boxbush':('boxsprig',240,.075)}.items():
        m=M(); ball(m,(0,0,.44),1.,'pineblade',(.60,.60,.36),6)
        for _ in range(26 if lite else n): d=R.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2])-.35; tuft(m,np.array([0,0,.42])+d*[1.,1.,.58]*R.uniform(.72,1.10),.24 if lite else s*R.uniform(.8,1.35),mat,R)
        S.lib[k]=('works',m)
def plant(S,key,x,r,w,h,R): S.put(key,[T((x,y_(r),float(lie(x,r))-.04),rz=R.uniform(0,6.28))@np.diag([w,w,h,1.])])
def stakedpine(S,lite,R):
    """garden pine a few years in its place: a bent stem, flat pads of needles one over another, three poles that hold it"""
    m=M(); P=np.array([[0,0,-.1],[.06,.02,.9],[-.04,.08,1.9],[.10,.02,2.9],[.02,-.06,3.8],[.08,0,4.5]]); [rod(m,p,q,.085-.011*i,'bark',4 if lite else 7) for i,(p,q) in enumerate(zip(P[:-1],P[1:]))]
    for z,a,q,w in((2.2,.4,1.05,.80),(2.7,2.7,1.15,.85),(3.1,4.6,1.0,.75),(3.5,1.4,.9,.70),(3.8,3.5,.85,.66),(4.2,5.4,.62,.62),(4.2,.6,.60,.60),(4.7,2.2,.08,.72)):
        o=np.array([np.interp(z-.35,P[:,2],P[:,i]) for i in(0,1)]+[z-.35]); e=np.array([np.cos(a)*q,np.sin(a)*q,z]); rod(m,o,e,.032,'bark',4)
        for _ in range(16 if lite else 150): t=R.uniform(0,6.283); k=np.sqrt(R.random()); needles(m,e+[np.cos(t)*k*w,np.sin(t)*k*w,.05+.20*(1-k*k)*R.random()],(0,0,.8),.34 if lite else .17,1,R,(.05,.05,.04))
    for a in(.5,2.6,4.7): rod(m,(np.cos(a)*1.0,np.sin(a)*1.0,-.1),(.05+np.cos(a)*.06,np.sin(a)*.06,1.75),.028,'pine',4)
    S.lib['stakedpine']=('works',m)
def forecourt(lite=False,planted=False):
    """lawn on two levels with a curved wall of boulders between them, two drives that climb to the porch, a path of flat stones, trained pines, the promenade along its foot"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(3); c=3. if lite else 1.; low=lambda X,Q:1.3*ease((np.abs(X)-31.)/5.)
    if planted: bushes(S,lite,R); stakedpine(S,lite,R); planting(S,g,lite,R); return S
    x=np.linspace(-19,19,3 if lite else 9); r=np.r_[-28.3,np.linspace(-26.,1.0,3 if lite else 9)]; X,Q=np.meshgrid(x,r); face(g,np.stack([X,y_(Q),FOOT-low(X,Q)],-1),'lawn',(0,0,1),smooth=True)
    r=np.r_[-28.3,np.arange(-27.,-.9,c),[-.5,0.,.5,.9,1.6,2.4],np.arange(3.,15.1,c),15.7,15.75,17.,18.,19.3]; t=np.linspace(0,1,8 if lite else 24)
    for s in(-1,1):
        e=edge(r)[:,None]; x=e+(36.-e)*t[None]**1.15; Q=np.repeat(r[:,None],len(t),1); z=lie(x,Q)-low(x,Q); V=np.stack([s*x,y_(Q),z],-1); V=np.concatenate([np.stack([s*(e[:,0]-.05),y_(r),np.full(len(r),FOOT-1.4)],-1)[:,None],V],1); face(g,V[:,1:],'lawn',(0,0,1),smooth=True); i=int(np.searchsorted(r,.9)); face(g,V[:i+1,:2],'duff',(-s,-1,.2)); face(g,V[i:,:2],G,(-s,0,0))
    r=np.arange(19.3,38.4,c); x=np.linspace(-36,36,18 if lite else 73); X,Q=np.meshgrid(x,r); face(g,np.stack([X,y_(Q),lie(X,Q)-low(X,Q)-np.where((np.abs(X)<4.3)&(Q>19.6),.3,0)],-1),'lawn',(0,0,1),smooth=True)
    for P in(LEFT,RIGHT):
        p=curve(P,2 if lite else 3); z=road(p[:,1])+.06; strip_(g,p,4.1,z,'slab',lite); [strip_(g,p,.18,z+.05,G,lite,off=s*2.13) for s in(-1,1)]
    quad(g,E_,(-23.6,y_(35.),.03),(23.6,y_(35.),.03),(23.6,y_(40.2),.03),(-23.6,y_(40.2),.03),'slab'); strip_(g,[(-47.,-29.5),(-41.,-27.4),(-34.,-26.),(-26.,-25.5),(0,-25.5),(31.5,-25.5)],5.3,FOOT+.05,'redpaver',lite)
    slabs(g,-1.22,1.22,-22.8,-.5,FOOT,lite,R); slabs(g,-3.6,3.6,-1.9,-.5,FOOT+.004,lite,R)
    # boulders along the edge of the upper lawn
    B_=[]; r_=np.linspace(-27.,.5,220); q=np.c_[edge(r_),r_][::-1]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    for s in(-1,1):
        for z,lo,hi,d in((-.10,.75,1.55,.34),(.28,.65,1.35,.14),(.62,.55,1.15,-.10)):
            u=.1+R.uniform(0,.4)
            while u<L[-1]-3:
                w=R.uniform(lo,hi); k=np.clip(1.25-u/(L[-1]*1.05),.0,1.); p=np.array([np.interp(u+w/2,L,q[:,0]),np.interp(u+w/2,L,q[:,1])]); v=np.array([np.interp(u+w/2+.2,L,q[:,0]),np.interp(u+w/2+.2,L,q[:,1])])-p; v/=np.linalg.norm(v); p=p+np.array([v[1],-v[0]])*(d+R.uniform(-.07,.07))
                if z<.5 or R.random()<.92*k: B_.append([s*p[0],y_(p[1]),FOOT+z*(.6+.4*k),w*1.16,R.uniform(.7,1.05),R.uniform(.36,.50),np.degrees(np.arctan2(v[1],s*v[0]))+R.uniform(-14,14)])
                u+=w*R.uniform(.92,1.04)
        for k in range(18): r0=-6+k*1.35; w=R.uniform(.7,1.3); s<0 and B_.append([s*(24.9+R.uniform(-.1,.3)),y_(r0),float(road(r0))-.12,w,R.uniform(.7,1.3),R.uniform(.45,.8),R.uniform(0,90)])
    b=works.boulders(B_,5)[0 if lite else 1]; [g.merge(q_) for q_ in b.m.values()]; return S
def planting(S,g,lite,R):
    """azaleas and clipped box on the bank, trained pines on the lawn and the boxed pine at the top"""
    for s in(-1,1):
        for x_ in np.arange(6.6,13.4,.70):
            for r_ in np.arange(2.1,6.9,.68):
                if R.random()<.95-.05*(x_-6.6): plant(S,'azalea' if R.random()<.5 else 'azalea2',s*(x_+R.uniform(-.2,.2)),r_+R.uniform(-.2,.2),R.uniform(.40,.54),R.uniform(.62,.95),R)
        [plant(S,'boxbush',s*x_,9.8+R.uniform(-.05,.05),.40,.78,R) for x_ in np.arange(7.8,14.9,.46)]
        dishpine(g,s*7.4,y_(23.5),-.08,2.2,3.5,lite,R)
    for x_,k in((-15.3,1.12),(-20.3,.95),(11.9,.90),(17.,1.0)): S.put('stakedpine',[T((x_,y_(26.2),-.04),rz=R.uniform(0,6.28),s=(k,k,k))])
    boxpine(g,0,y_(.55),FOOT,lite,R)
def forecourt_(planted=False): return forecourt(True,planted),forecourt(False,planted),[pt('boxedpine',0,y_(.5),FOOT+1.8)] if planted else []
MAKE={'presidents_hall':hall_,'presidents_court':forecourt_}
