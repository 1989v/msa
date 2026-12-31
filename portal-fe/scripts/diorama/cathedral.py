"""A brick gothic cathedral on a cross-shaped plan: a west tower standing over an open porch, a tall nave between low aisles, transepts, and a five-sided apse with a low ring of rooms round it.
Sizes come from one photograph taken square to the long side, its camera solved together with the published length, width and heights.
Same axes as masonry.py: front = -Y, x right, z up, metres, z=0 the ground before the door. u runs from the front of the tower to the back. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,hole,shape,wall,ring,dentil,sash,hip,frame_y,pt
from brickhalls import panel,arcading,seamed,rake,rail
R,K,S_,C,G,D,V_='rosebrick','ashbrick','stone','copper','granite','dark','patina'; HALF=34.
FRONT=frame_y((0,0),(0,-1))
def face(d,out):
    """wall plane at distance d along out; the wall coordinate is x at the front, and y or -y on the sides"""
    o=np.array(out,float); return frame_y(tuple(o*d),out)
def plate(g,W,P,cut,y,mat):
    """panel() for a window plate: refuses openings that touch each other or the edge, which would come out bricked up"""
    from shapely.geometry import Polygon
    assert Polygon(P,cut).is_valid,('openings run into the edge of the plate',np.round(np.ptp(P,axis=0),2)); panel(g,W,P,cut,y,mat,.004)
def grown(o,k): return shape(dict(o,w=o['w']+2*k,t=o['t']+k*1.25,r=o['r']+k*1.25))
loop=lambda q:np.r_[q[1:],q[:1]]
def band(g,W,A,B,y,mat,p=0.,arc=False):
    """bricks laid round an opening between outline A and the smaller outline B, in the plane y and standing p out of it"""
    A,B=loop(A),loop(B); n=range(1,len(A)-2) if arc else range(len(A)-1)
    for i in n:
        a,b,c,d=B[i],A[i],A[i+1],B[i+1]; quad(g,W,(a[0],y-p,a[1]),(b[0],y-p,b[1]),(c[0],y-p,c[1]),(d[0],y-p,d[1]),mat,.35+.3*(i%2))
        if p>.02: quad(g,W,(b[0],y-p,b[1]),(b[0],y,b[1]),(c[0],y,c[1]),(c[0],y-p,c[1]),mat); quad(g,W,(a[0],y,a[1]),(a[0],y-p,a[1]),(d[0],y-p,d[1]),(d[0],y,d[1]),mat)
def splay(g,W,A,y0,B,y1,mat):
    """side of an opening from outline A at depth y0 to outline B at depth y1"""
    A,B=loop(A),loop(B); [quad(g,W,(B[i][0],y1,B[i][1]),(A[i][0],y0,A[i][1]),(A[i+1][0],y0,A[i+1][1]),(B[i+1][0],y1,B[i+1][1]),mat) for i in range(len(A)-1)]
def circle(x,z,r,n=20): a=np.arange(n)/n*2*np.pi; return np.c_[x+np.cos(a)*r,z+np.sin(a)*r]
def line(g,W,a,b,w,y,mat): a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.hypot(*(b-a)); q=np.array([-d[1],d[0]])*w/2; poly(g,W,[a-q,b-q,b+q,a+q],y,mat)
def leaded(g,W,x,s,w,t,y,lite):
    """pointed light: dark glass held by iron bars, with a pattern of diamonds in the lead"""
    o=hole(x,s,w,t,w*1.02,True); poly(g,W,shape(o),y,'glass')
    if lite: return
    sp=t-w*1.02; n=max(2,round((sp-s)/.82)); h=(sp-s)/n
    for i in range(n+1):
        z=s+h*i; i and bump(g,W,x-w/2,x+w/2,z-.022,z+.022,.03,'blackmetal',y)
        if i<n: c=z+h/2; P=[(x,z+.04),(x+w*.42,c),(x,z+h-.04),(x-w*.42,c)]; [line(g,W,P[j],P[(j+1)%4],.018,y-.012,'metal') for j in range(4)]; ring(g,W,x,c,w*.15,w*.15+.02,0,360,8,['metal'],.012,y,False)
    line(g,W,(x,sp+.04),(x,t-.12),.018,y-.012,'metal')
def light(g,W,o,y,deep,lite,x,s,w,t):
    """one pointed light cut through the plate at depth y"""
    l=hole(x,s,w,t,w*1.02,True); splay(g,W,shape(l),y,shape(l),y+deep,K); leaded(g,W,x,s,w,t,y+deep,lite)
    if not lite: band(g,W,grown(l,.12),shape(l),y,K,.03)
def twin(g,W,o,off,w,top,rc,rr,lite,hood=True):
    """window of two pointed lights under a round one, set back in a pointed recess with a moulded brick edge and a hood"""
    A,B=shape(o),grown(o,-.13); x=o['x']; y,deep=.17,.12; n=10 if lite else 20
    if hood: band(g,W,grown(o,.40),grown(o,.25),0,K,.10,True)
    band(g,W,grown(o,.25),A,0,K,.012)
    if lite: splay(g,W,A,0,A,y,K); poly(g,W,A,y,K); [poly(g,W,shape(hole(x+e*off,o['s'],w,top,w,True)),y-.02,'glass') for e in(-1,1)]; poly(g,W,circle(x,rc,rr,n),y-.02,'glass'); return
    if hood: [bump(g,W,x+e*(o['w']/2+.33)-.11,x+e*(o['w']/2+.33)+.11,o['t']-o['r']-.16,o['t']-o['r'],.13,S_) for e in(-1,1)]
    splay(g,W,A,0,B,.09,K); band(g,W,B,grown(o,-.17),.09,K); B=grown(o,-.17); splay(g,W,B,.09,B,y,K)
    cut=[shape(hole(x+e*off,o['s']+.02,w,top,w*1.02,True)) for e in(-1,1)]; plate(g,W,B,cut+[circle(x,rc,rr,n)],y,R); [light(g,W,o,y,deep,lite,x+e*off,o['s']+.02,w,top) for e in(-1,1)]
    ring(g,W,x,rc,rr,rr+.13,0,360,n,[K],.04,y); Q=circle(x,rc,rr,n); [quad(g,W,(b[0],y,b[1]),(a[0],y,a[1]),(a[0],y+deep,a[1]),(b[0],y+deep,b[1]),K) for a,b in zip(Q,np.roll(Q,-1,0))]; poly(g,W,Q,y+deep,'glass')
    for a in(45,135): d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])*rr; line(g,W,(x-d[0],rc-d[1]),(x+d[0],rc+d[1]),.03,y+deep-.02,'metal')
    bump(g,W,x-.06,x+.06,o['s'],top-w*.95,.07,K,y); sill(g,W,x,o['s'],o['w'])
def sill(g,W,x,s,w): a=w/2+.22; quad(g,W,(x-a,-.12,s-.14),(x+a,-.12,s-.14),(x+a,.17,s+.03),(x-a,.17,s+.03),'slate'); bump(g,W,x-a,x+a,s-.22,s-.14,.12,'slate')
def rose(g,W,x,z,r,lite,rings=(.16,.34,.52),y=.20,petals=8):
    """wheel window: a ring of petals round a small eye, inside three steps of moulded brick"""
    n=16 if lite else 28; q=circle(x,z,r,n); poly(g,W,q,y+.10,'glass')
    for i,(a,b) in enumerate(zip((0,)+rings[:-1],rings)): ring(g,W,x,z,r+a,r+b,0,360,n if lite else 40,[K],.02+.045*i)
    [quad(g,W,(b[0],0,b[1]),(a[0],0,a[1]),(a[0],y+.10,a[1]),(b[0],y+.10,b[1]),K) for a,b in zip(q,np.roll(q,-1,0))]
    if lite: ring(g,W,x,z,r*.2,r*.32,0,360,8,[S_],.0,y); return
    cut=[]
    for i in range(petals):
        t=2*np.pi*(i+.5)/petals; d=np.array([np.cos(t),np.sin(t)]); v=np.array([-d[1],d[0]]); m=np.radians(np.linspace(-90,90,7)); h=r*.86*np.sin(np.pi/petals)*.82
        cut.append(np.array([[x,z]]+[[x,z]])[:0].reshape(0,2)); cut[-1]=np.array([np.array([x,z])+d*r*.40-v*h*.34]+[np.array([x,z])+d*(r*.90-h+np.cos(a)*h)+v*np.sin(a)*h for a in m]+[np.array([x,z])+d*r*.40+v*h*.34])
    panel(g,W,q,cut+[circle(x,z,r*.22,12)],y,S_,.08); ring(g,W,x,z,r*.22,r*.34,0,360,16,[S_],.05,y)
def pier(g,W,x,w,steps,low,lite=False,top=None):
    """buttress in grey brick on a granite foot, set back at each sloping ledge: steps=[(height, how far out)] from the foot up"""
    z=low
    for i,(h,p) in enumerate(steps):
        m=G if i==0 else K; k=.07 if i==0 else 0; bump(g,W,x-w/2-k,x+w/2+k,z,h,p,m); q=steps[i+1][1] if i+1<len(steps) else 0; d=p-q; rise=min(.9,d*1.15) if i else .10
        a=w/2+.04+k; quad(g,W,(x-a,-p-.05,h),(x+a,-p-.05,h),(x+a,-q,h+rise),(x-a,-q,h+rise),S_); bump(g,W,x-a,x+a,h-.10,h,p+.05,S_)
        for s in(-1,1): e=((x+s*a,-p-.05,h),(x+s*a,-q,h),(x+s*a,-q,h+rise),(x+s*a,-q,h+rise)); quad(g,W,*(e if s>0 else (e[1],e[0],e[2],e[3])),S_)
        z=h
def course(g,W,x0,x1,z,lite,p=.12):
    """moulded string course over a row of brick teeth"""
    lite or dentil(g,W,x0,x1,z-.20,.09,p*.55,.22,K,.05); bump(g,W,x0,x1,z-.08,z+.05,p,K); quad(g,W,(x0,-p,z+.05),(x1,-p,z+.05),(x1,0,z+.15),(x0,0,z+.15),'slate')
def eaves(g,W,x0,x1,z,lite,out=.42):
    """brick teeth under a copper gutter"""
    bump(g,W,x0,x1,z-.42,z-.30,.10,K); lite or dentil(g,W,x0,x1,z-.30,.13,.17,.30,K,.07); bump(g,W,x0,x1,z-.10,z+.02,.26,'slate'); bump(g,W,x0-.05,x1+.05,z,z+.15,out,'blackmetal')
def slope(g,P,lite,step=.62,mat=V_):
    P=np.array(P,float); P=P if np.cross(P[1]-P[0],P[3]-P[0])[2]>0 else P[[1,0,3,2]]; seamed(g,P,mat,step,lite)
def cross(g,x,y,z,h=.9,mat=S_,t=.12,turn=0.):
    F=T((x,y,z),rz=turn); box(g,(0,0,h/2),(t,t,h),0,I[mat],T=F); box(g,(0,0,h*.66),(h*.62,t*.9,t),0,I[mat],T=F)
    for p in((0,0,h),(-h*.31,0,h*.66),(h*.31,0,h*.66)): box(g,p,(t*1.7,t*1.2,t*1.7),0,I[mat],T=F)
def pinnacle(g,x,y,z0,z1,w,lite=False,crossed=False):
    """square brick stem under a steep copper cap"""
    m=z0+(z1-z0)*.48; H.ashlar(g,np.eye(4),x-w/2,x+w/2,y-w/2,y+w/2,z0,m,K,K); H.ashlar(g,np.eye(4),x-w/2-.05,x+w/2+.05,y-w/2-.05,y+w/2+.05,m,m+.10,S_,S_); q=2**.5
    lathe(g,[(w*.56*q,m+.10),(w*.30*q,m+(z1-m)*.55),(.02,z1)],4,I[C],c=(x,y,0),rot=np.pi/4,smooth=False)
    if not lite: [box(g,(x+np.cos(a)*w*.40,y+np.sin(a)*w*.40,m+(z1-m)*.36),(.10,.10,.14),0,I[C]) for a in(np.pi/4,3*np.pi/4,-np.pi/4,-3*np.pi/4)]
    if crossed: cross(g,x,y,z1-.05,.42,'blackmetal',.05)
def octagon(g,cx,cy,r,z0,z1,mat):
    """eight walls at distance r from the middle; returns their frames"""
    h=r*np.tan(np.pi/8); O=[]
    for i in range(8): a=i*np.pi/4; d=np.array([np.cos(a),np.sin(a)]); W=frame_y((cx+d[0]*r,cy+d[1]*r),d); poly(g,W,[(-h,z0),(h,z0),(h,z1),(-h,z1)],0,mat); O.append(W)
    return O,h
def cone(g,cx,cy,L,n,mat,lite,phase=0.,step=.5):
    """many-sided roof: L=[(distance of the sides from the middle, height)]"""
    k=1/np.cos(np.pi/n); a=(np.arange(n+1)+.5)*2*np.pi/n+phase; at=lambda r,t,z:(cx+np.cos(t)*r*k,cy+np.sin(t)*r*k,z)
    for (r0,z0),(r1,z1) in zip(L[:-1],L[1:]):
        for t,u in zip(a[:-1],a[1:]): seamed(g,np.array([at(r0,t,z0),at(r0,u,z0),at(r1,u,z1),at(r1,t,z1)]),mat,step,lite or r0<.5)
def stair_turret(g,cx,cy,lite):
    octagon(g,cx,cy,1.42,-1.2,.85,G); octagon(g,cx,cy,1.36,.85,6.0,K); octagon(g,cx,cy,1.27,6.0,15.6,K); O,h=octagon(g,cx,cy,1.18,15.6,20.45,K)
    for r,z in((1.42,6.0),(1.33,15.6)): lathe(g,[(r*1.12,z-.10),(r*1.12,z+.04),(1.15*1.08,z+.22)],8,I[S_],c=(cx,cy,0),rot=np.pi/8,smooth=False,cap=False)
    for i,W in enumerate(O): poly(g,W,[(-.13,18.6),(.13,18.6),(.13,19.7),(-.13,19.7)],-.012,D); lite or [bump(g,W,-.19,.19,19.7,19.84,.05,S_),bump(g,W,-.19,.19,18.5,18.6,.05,S_)]
    for z in((3.3,8.6,12.6) if not lite else ()): [ (poly(g,W@T((0,-(1.36 if z<6 else 1.27)+1.18,0)),[(-.12,z),(.12,z),(.12,z+1.25),(-.12,z+1.25)],-.012,D),bump(g,W@T((0,-(1.36 if z<6 else 1.27)+1.18,0)),-.18,.18,z+1.25,z+1.38,.04,S_)) for i,W in enumerate(O) if i in(6,)]
    lathe(g,[(1.30,20.2),(1.46,20.42),(1.46,20.52),(1.60,20.60),(1.60,20.74)],8,I['slate'],c=(cx,cy,0),rot=np.pi/8,smooth=False,cap=False); cone(g,cx,cy,[(1.50,20.72),(.03,24.15)],8,V_,True); cross(g,cx,cy,24.0,.75,'blackmetal',.09)
def west_porch(g,W,lite):
    """porch between the buttresses: five receding rings of grey and red brick over slender shafts, a steep gable with three quatrefoils, and a crest of stone crosses"""
    y=-.62; o=[hole(0,.72,2.5+.40*i,4.80+.27*i,1.62+.27*i,True) for i in range(6)]; X=2.64; B=shape(o[5])
    P=np.r_[[(-X,.72),(B[0][0],.72)],B[2:][::-1],[(B[1][0],.72),(X,.72),(X,6.25),(-X,6.25)]]; poly(g,W,P,y,K); [quad(g,W,*q,K) for q in(((-X,0,.72),(-X,y,.72),(-X,y,6.25),(-X,0,6.25)),((X,y,.72),(X,0,.72),(X,0,6.25),(X,y,6.25)))]
    for i in range(5):
        a,b=shape(o[5-i]),shape(o[4-i]); d=y+.17*i; splay(g,W,a,d,a,d+.17,K); band(g,W,a,b,d+.17,(R,K)[i%2])
        if not lite:
            for e in(-1,1): xx=e*(o[5-i]['w']/2-.085); m=M(); lathe(m,[(.12,.98),(.12,1.08),(.085,1.16),(.085,2.98),(.12,3.06),(.13,3.16)],8,I[K],c=(xx,d+.085,0),cap=False); g.merge(m,W)
    z=3.18
    for e in(-1,1): x0,x1=sorted((e*1.25,e*2.35)); bump(g,W,x0,x1,z,z+.14,.0,S_,y+.80); lite or [bump(g,W,*sorted((e*(o[5-i]['w']/2-.20),e*(o[5-i]['w']/2+.0))),z-.02,z+.14,.12,S_,y+.17*i+.12) for i in range(5)]; bump(g,W,*sorted((e*1.25,e*X)),.0,.98,-y+.10,G)
    Wg=W@T((0,y,0)); g0,ap=4.55,7.45; b=grown(o[5],.0); arch=b[2:]; zc=lambda x:ap-(ap-g0)*abs(x)/2.5
    top=[p for p in arch if p[1]>g0+.02]; q=np.r_[[(2.5,g0)],[(0,ap)],[(-2.5,g0)],[(top[-1][0],g0+.02)],np.array(top)[::-1],[(top[0][0],g0+.02)]]; poly(g,Wg,q,-.10,K)
    rake(g,Wg,[(-2.62,g0-.1),(0,ap+.08),(2.62,g0-.1)],[(.0,.20,.24,S_),(.20,.34,.17,K)],lite)
    for x,zz in((0,6.62),(-.27,6.14),(.27,6.14)): ring(g,Wg,x,zz,.15,.25,0,360,16,[S_],.16); poly(g,Wg,circle(x,zz,.16,12),-.115,'slate'); lite or [poly(g,Wg,circle(x+np.cos(a)*.105,zz+np.sin(a)*.105,.055,8),-.13,S_) for a in np.arange(4)*np.pi/2+np.pi/4]
    for e in(-1,1):
        x0,x1=sorted((e*1.05,e*X)); bump(g,Wg,x0,x1,6.10,6.30,.12,S_)
        if not lite: arcading(g,Wg,*sorted((e*1.35,e*X)),4.95,6.0,.52,.07,K,n=5)
        for i in range(3): c=e*(1.25+.52*i); lite or ring(g,Wg,c,6.64,.17,.27,90,270,8,[S_],.16); lite or ring(g,Wg,c+.26,6.64,.03,.13,-90,90,6,[S_],.16); bump(g,Wg@T((0,-.02,0)),c-.06,c+.06,6.30,6.72,.12,S_); cross(g,*(Wg@np.array([c,-.09,6.66,1]))[:3],.44,'white',.10)
    H.ashlar(g,W,-X,X,y-.10,.0,6.24,6.30,K,K); cross(g,*(Wg@np.array([0,-.12,ap,1]))[:3],1.0,'white',.13)
def tower(g,lite):
    """west tower: open porch below, tall window, clock, belfry, and a copper spire between small corner lanterns"""
    c=3.6; y0=.9-HALF; cy=y0+c; low=-1.2; bx=3.12; L=[(0,-1),(1,0),(-1,0),(0,1)]
    for i,d in enumerate(L):
        W=frame_y((d[0]*c,cy+d[1]*c),d); back=i==3; o=hole(0,.72,2.5,4.95,1.68,True)
        if not back:
            wall(g,W,-c,c,low,6.55,[hole(0,.72,2.5 if i else 4.5,4.95 if i else 6.15,1.68 if i else 2.97,True)],R,.02)
            if i: band(g,W,grown(o,.40),shape(o),0,K,.05); band(g,W,grown(o,.54),grown(o,.42),0,K,.12,True); splay(g,W,shape(o),0,shape(o),1.0,K)
            else: west_porch(g,W,lite)
            bump(g,W,-c,-1.36 if i else -2.6,low,.85,.10,G); bump(g,W,1.36 if i else 2.6,c,low,.85,.10,G)
            w=hole(0,7.86,2.5,17.45,2.15,True); wall(g,W,-c,c,6.55,19.6,[w],R,.02); twin(g,W,w,.57,.92,15.75,16.42,.46,lite); course(g,W,-c,c,6.55,lite)
            for e in(-1,1): pier(g,W,e*bx,.95,[(.92,1.0),(6.5,.88),(12.75,.76),(19.6,.62),(23.5,.46)],low,lite)
        else: wall(g,W,-c,c,12.,19.6,(),R)
        wall(g,W,-c,c,19.6,24.15,(),R); course(g,W,-c,c,19.6,lite)
        z=22.; ring(g,W,0,z,1.12,1.30,0,360,24 if lite else 40,[K],.05); ring(g,W,0,z,1.30,1.50,0,360,24 if lite else 40,[K],.11); ring(g,W,0,z,.96,1.12,0,360,28,['white'],.14); poly(g,W,circle(0,z,.98,24),-.03,'limewash')
        for h in range(12): a=np.radians(h*30); line(g,W,(np.sin(a)*.70,z+np.cos(a)*.70),(np.sin(a)*.88,z+np.cos(a)*.88),.07,-.05,D)
        line(g,W,(0,z),(.42,z-.30),.07,-.06,D); line(g,W,(-.08,z+.03),(.66,z-.22),.045,-.07,D)
        A=[hole(e*.76,24.62,1.2,28.75,1.30,True) for e in(-1,1)]; wall(g,W,-c,c,24.15,30.55,A,R,.02); course(g,W,-c,c,24.2,lite)
        for o in A:
            band(g,W,grown(o,.17),shape(o),0,K,.02); band(g,W,grown(o,.34),grown(o,.20),0,K,.10,True); splay(g,W,shape(o),0,shape(o),.5,K); poly(g,W,shape(o),.5,D)
            for j in range(4 if lite else 7): zz=24.72+j*(.98 if lite else .56); h=.62 if lite else .36; quad(g,W,(o['x']-.6,.10,zz),(o['x']+.6,.10,zz),(o['x']+.6,.44,zz+h),(o['x']-.6,.44,zz+h),'timber'); bump(g,W,o['x']-.6,o['x']+.6,zz-.05,zz,.03,'timber',.12)
        for e in(-1,1): bump(g,W,e*(c-.40)-.40,e*(c-.40)+.40,24.3,30.15,.10,K); lite or [bump(g,W,e*(c-.40)+k-.06,e*(c-.40)+k+.06,24.5,29.7,.17,K) for k in(-.30,.30)]; bump(g,W,e*(c-.40)-.46,e*(c-.40)+.46,29.7,30.0,.20,S_)
        lite or arcading(g,W,-c+.8,c-.8,29.72,30.18,.42,.12,K,n=4); bump(g,W,-c-.12,c+.12,30.15,30.38,.22,K); bump(g,W,-c-.30,c+.30,30.38,30.58,.38,'slate'); bump(g,W,-c-.42,c+.42,30.58,30.78,.50,C)
    g.add(np.array([(-4.05,cy-4.05,30.78),(4.05,cy-4.05,30.78),(4.05,cy+4.05,30.78),(-4.05,cy+4.05,30.78)]),[[0,1,2,3]],None,I[C],.5)
    # porch inside: floor, walls, ceiling and the bronze door
    a,b=c-1.0,.72; F=face(-(cy+a),(0,-1)); poly(g,F,[(-a,b),(a,b),(a,6.2),(-a,6.2)],0,K); g.add(np.array([(-c,cy-c-.7,b),(c,cy-c-.7,b),(c,cy+c,b),(-c,cy+c,b)]),[[0,1,2,3]],[[(0,0),(7,0),(7,7),(0,7)]],I[G],.5); g.add(np.array([(-a,cy-a,6.2),(-a,cy+a,6.2),(a,cy+a,6.2),(a,cy-a,6.2)]),[[0,1,2,3]],None,I[K],.5)
    q=hole(0,b,2.1,4.35,1.5,True); band(g,F,grown(q,.45),shape(q),0,K,.10); poly(g,F,shape(q),-.02,'glass'); bump(g,F,-1.03,1.03,b,2.85,.06,'bronze'); lite or [bump(g,F,e*.51-.42,e*.51+.42,b+.12+j*.68,b+.70+j*.68,.10,'bronze') for e in(-1,1) for j in range(3)]
    # steps on three sides
    for j in range(4): e=.36*j; H.ashlar(g,np.eye(4),-4.35-e,4.35+e,y0-1.25-e,y0+c*2-1.6,-1.2,.70-.175*j,G,'slab')
    [H.ashlar(g,np.eye(4),x-.28,x+.28,y0-1.75,y0-1.2,0,.82,'white','white') for x in(-2.35,2.35)]
    # crown
    z=30.78; k=2.72
    for sx in(-1,1):
        for sy in(-1,1):
            X,Y=sx*k,cy+sy*k; w=.86
            for d in L:
                W=frame_y((X+d[0]*w,Y+d[1]*w),d); o=hole(0,z+.25,.82,33.55,.75,True); wall(g,W,-w,w,z,34.1,[o],R,.02); band(g,W,grown(o,.15),shape(o),0,K,.04); poly(g,W,shape(o),.30,D); splay(g,W,shape(o),0,shape(o),.30,K)
                bump(g,W,-w-.06,w+.06,34.05,34.22,.12,S_); bump(g,W,-w-.10,w+.10,34.22,34.36,.17,C); lite or [bump(g,W,e*.62-.09,e*.62+.09,z+.1,33.2,.10,R) for e in(-1,1)]; lite or [bump(g,W,e*.62-.14,e*.62+.14,33.2,33.36,.15,S_) for e in(-1,1)]
            q=2**.5; lathe(g,[(w*.80*q,34.36),(w*.46*q,36.2),(.03,38.6)],4,I[C],c=(X,Y,0),rot=np.pi/4,smooth=False); cross(g,X,Y,38.5,.62,'blackmetal',.07)
            for ax in(-1,1):
                for ay in(-1,1): lathe(g,[(.17,34.36),(.17,35.05),(.24,35.10),(.02,36.1)],4,I[C],c=(X+ax*.70,Y+ay*.70,0),rot=np.pi/4,smooth=False)
    for d in L:
        W=frame_y((d[0]*3.05,cy+d[1]*3.05),d); o=hole(0,z+.2,.90,33.7,.85,True); wall(g,W,-.86,.86,z,34.0,[o],R,.02); band(g,W,grown(o,.16),shape(o),0,K,.05); poly(g,W,shape(o),.25,'maroon'); splay(g,W,shape(o),0,shape(o),.25,K); poly(g,W,[(-.95,33.9),(.95,33.9),(0,36.35)],-.01,K); rake(g,W,[(-1.10,33.75),(0,36.5),(1.10,33.75)],[(0,.24,.20,S_)],lite)
        for e in(-1,1): m=M(); lathe(m,[(.13,z),(.10,z+.2),(.10,33.0),(.15,33.15)],8,I[R],c=(e*.70,-.12,0),cap=False); g.merge(m,W)
        ring(g,W,0,34.75,.16,.26,0,360,12,[S_],.05); poly(g,W,circle(0,34.75,.16,10),-.03,D); cross(g,*(W@np.array([0,0,36.4,1]))[:3],.5,'blackmetal',.07,0 if d[1] else np.pi/2)
        for e in(-1,1): P=W@np.array([[e*1.0,-.12,33.8,1],[0,-.12,36.42,1],[0,2.2,36.42,1],[e*1.0,2.2,33.8,1]]).T; P=P.T[:,:3]; P=P if np.cross(P[1]-P[0],P[2]-P[0])[2]>0 else P[::-1]; g.add(P,[[0,1,2,3]],None,I[C],.5)
        for e in(-1,1): Q=[(e*.86,0,z),(e*.86,1.2,z),(e*.86,1.2,34.),(e*.86,0,34.)]; quad(g,W,*(Q if e>0 else [Q[1],Q[0],Q[3],Q[2]]),R)
    cone(g,0,cy,[(3.05,z+.02),(2.72,32.6),(2.38,35.0),(2.02,38.0),(1.62,40.6),(.24,46.0)],8,C,lite)
    for a in range(4):
        t=a*np.pi/2+np.pi/4; W=T((0,cy,0),rz=t+np.pi/2)@T((0,-1.72,0)); W=W@np.eye(4); poly(g,W,[(-.36,39.2),(.36,39.2),(.36,40.3),(0,40.85),(-.36,40.3)],-.12,D); [bump(g,W,e*.40-.05,e*.40+.05,39.1,40.3,.16,C) for e in(-1,1)]
        for e in(-1,1): P=np.array([[e*.62,-.42,40.10],[0,-.42,40.95],[0,.55,40.95],[e*.62,.55,40.10]]); P=(np.c_[P,np.ones(4)]@W.T)[:,:3]; P=P if np.cross(P[1]-P[0],P[2]-P[0])[2]>0 else P[::-1]; g.add(P,[[0,1,2,3]],None,I[C],.5); g.add(P[::-1]-[0,0,.05],[[0,1,2,3]],None,I['slate'],.5)
    lathe(g,[(.24,45.9),(.34,46.15),(.40,46.4),(.30,46.7),(.16,46.9),(.10,47.6),(.05,49.0),(.045,51.3)],8,I[C],c=(0,cy,0))
    box(g,(0,cy,50.3),(1.9,.07,.07),0,I['blackmetal']); box(g,(0,cy,49.9),(.07,.07,2.8),0,I['blackmetal']); lite or [box(g,(x,cy,z_),(.16,.09,.16),0,I['blackmetal']) for x,z_ in((-.95,50.3),(.95,50.3),(0,51.3),(-.45,50.3),(.45,50.3))]
    for x in(-5.42,5.42): stair_turret(g,x,7.8-HALF,lite)
def cathedral(lite=False):
    S=H.Scene(); g=S.g('b'); N=g if lite else S.g('tower'); Y=lambda u:u-HALF; low=-1.2; back=-2.6
    hn,ha,ht,hx=5.0,11.1,13.9,13.35; ut0,ut1,uc=40.5,49.3,44.9; bay=5.15; b0=9.43; un=57.8; ridge=23.45; ze=19.05; kn=(ridge-ze)/(hn+.0); kt=(ridge-ze)/4.4
    tower(N,lite)
    for s in(-1,1):
        V=lambda a,b:sorted((s*Y(a),s*Y(b)))
        # clerestory
        W=face(hn,(s,0)); us=[12.0+bay*i for i in range(6)]
        for (a,b),cs in(((8.2,ut0),us),((ut1,un),[52.2,55.95])):
            O=[hole(s*Y(u),14.15,2.3,18.05,1.95,True) for u in cs]; wall(g,W,*V(a,b),12.2,ze,O,R,.02); [twin(g,W,o,.50,.82,16.45,17.12,.42,lite) for o in O]; eaves(g,W,*V(a,b),ze-.18,lite); bump(g,W,*V(a,b),13.35,13.62,.14,'slate')
        for u in [b0+bay*i for i in range(1,6)]+[9.75,40.1,54.1]: pier(g,W,s*Y(u),.52,[(13.7,.30),(18.35,.26)],13.2,lite)
        slope(g,[(s*(hn+.5),Y(8.2),ridge-kn*(hn+.5)),(s*(hn+.5),Y(un),ridge-kn*(hn+.5)),(0,Y(un),ridge),(0,Y(8.2),ridge)],lite)
        # aisles
        W=face(ha,(s,0)); sl=.62; top=13.42; zr=lambda d:top-sl*(d-hn)
        for a,b,cs,sill_,apex,L0 in((b0,35.3,[12.0+bay*i for i in range(5)],4.05,8.5,low),(ut1,58.5,[52.3,56.1],5.15,8.6,back)):
            O=[hole(s*Y(u),sill_,2.3,apex,1.95,True) for u in cs]; wall(g,W,*V(a,b),L0,9.45,O,R,.02); [twin(g,W,o,.50,.82,apex-1.60,apex-.93,.42,lite) for o in O]; bump(g,W,*V(a,b),L0,.72,.10,G); course(g,W,*V(a,b),sill_-.25,lite); eaves(g,W,*V(a,b),9.42,lite)
        for u in [b0+bay*i for i in range(1,5)]+[35.0]: pier(g,W,s*Y(u),.74,[(.80,.82),(3.75,.70),(8.55,.52)],low,lite)
        for u in(54.2,): pier(g,W,s*Y(u),.70,[(4.9,.70),(8.7,.52)],back,lite); pinnacle(g,s*(ha+.05),Y(u),9.3,12.8,.55,lite,True)
        e=ha+.50; slope(g,[(s*e,Y(9.7),zr(e)),(s*e,Y(40.5),zr(e)),(s*hn,Y(40.5),top),(s*hn,Y(9.7),top)],lite); slope(g,[(s*e,Y(ut1),zr(e)),(s*e,Y(58.75),zr(e)),(s*hn,Y(58.75),top),(s*hn,Y(ut1),top)],lite)
        for u in(12.0,22.3,32.6):   # three-cornered roof vents
            d=9.75; z0=zr(d); h=1.62; w=1.55; F=face(d,(s,0)); c=s*Y(u); poly(g,F,[(c-w,z0),(c+w,z0),(c,z0+h)],.10,'timber'); bump(g,F,c-w,c+w,z0-.02,z0+.10,.10,K); rake(g,F,[(c-w-.22,z0-.12),(c,z0+h+.14),(c+w+.22,z0-.12)],[(0,.17,.24,'timber')],lite); lite or [bump(g,F,c-(w-.12)*(1-j/6),c+(w-.12)*(1-j/6),z0+.15+j*h/6,z0+.22+j*h/6,.0,'slate',.07) for j in range(5)]
            for q in(-1,1): p=[(s*(d+.24),Y(u)+q*(w+.22),z0-.12),(s*(d+.24),Y(u),z0+h+.14),(s*(hn+(top-z0-h-.14)/sl),Y(u),z0+h+.14),(s*(hn+(top-z0+.12)/sl),Y(u)+q*(w+.22),z0-.12)]; P=np.array(p); P=P if np.cross(P[1]-P[0],P[2]-P[0])[2]>0 else P[::-1]; g.add(P+[0,0,.03],[[0,1,2,3]],None,I[V_],.5)
            cross(g,s*(d+.12),Y(u),z0+h+.1,.55,'blackmetal',.07,np.pi/2)
        # front of the aisle: door, sloping parapet of rings, corner pier with four small pinnacles
        W=FRONT@T((0,Y(b0),0)); X=lambda x:s*x; zt=lambda x:14.05-.56*(x-hn); f=[(X(hn),low),(X(ha),low),(X(ha),zt(ha)-.95),(X(hn),zt(hn)-.95)]
        o=hole(X(8.15),.55,1.62,4.05,1.35,True); a,b=sorted((X(hn),X(ha))); wall(g,W,a,b,low,9.6,[o],R,.02); poly(g,W,[(X(hn),9.6),(X(ha),9.6),(X(ha),zt(ha)-.9),(X(hn),zt(hn)-.9)],0,R); course(g,W,a,b,9.75,lite); bump(g,W,a,b,low,.72,.10,G)
        band(g,W,grown(o,.36),shape(o),0,K,.05); band(g,W,grown(o,.52),grown(o,.38),0,K,.13,True); splay(g,W,shape(o),0,shape(o),.35,K); poly(g,W,shape(o),.34,R); bump(g,W,o['x']-.80,o['x']+.80,.55,2.75,.03,'maroon',.33); bump(g,W,o['x']-.81,o['x']+.81,2.75,2.95,.10,S_,.33); lite or [bump(g,W,o['x']+i*.39-.31,o['x']+i*.39+.31,.70+j*.68,1.28+j*.68,.03,'maroon',.30) for i in(-1,1) for j in range(3)]
        for j in range(2): H.ashlar(g,np.eye(4),o['x']-1.2-.3*j,o['x']+1.2+.3*j,Y(b0)-.7-.35*j,Y(b0),low,.36-.18*j,G,'slab')
        for h0,h1,p,m in((-.95,-.80,.14,S_),(.0,.17,.16,S_)): q=[(X(hn),zt(hn)+h0),(X(ha),zt(ha)+h0),(X(ha),zt(ha)+h1),(X(hn),zt(hn)+h1)]; poly(g,W,q,-p,m); A,B=(q[0],q[1]) if s>0 else (q[1],q[0]); quad(g,W,(A[0],.22,A[1]),(B[0],.22,B[1]),(B[0],-p,B[1]),(A[0],-p,A[1]),m); A,B=(q[3],q[2]) if s>0 else (q[2],q[3]); quad(g,W,(A[0],-p,A[1]),(B[0],-p,B[1]),(B[0],.22,B[1]),(A[0],.22,A[1]),m)
        poly(g,W,[(X(hn),zt(hn)-.8),(X(ha),zt(ha)-.8),(X(ha),zt(ha)),(X(hn),zt(hn))],.10,D if lite else K)
        for i in range(8): x=hn+.38+i*.76; ring(g,W,X(x),zt(x)-.40,.24,.37,0,360,8 if lite else 14,[S_],.0,.0); lite or [ring(g,W,X(x)+np.cos(t)*.13,zt(x)-.40+np.sin(t)*.13,.05,.10,0,360,8,[S_],-.03) for t in np.arange(4)*np.pi/2]
        w0,w1=sorted((X(10.55),X(12.0))); q0=Y(b0)-.75
        for z0,z1,k in((low,.80,.10),(.80,3.75,.0),(3.75,8.6,-.08),(8.6,10.35,-.16)): H.ashlar(g,np.eye(4),w0-k,w1+k,q0-k,q0+1.45+k,z0,z1,G if z0<0 else K,S_); H.ashlar(g,np.eye(4),w0-k-.05,w1+k+.05,q0-k-.05,q0+1.5+k,z1-.12,z1,S_,S_)
        for ax in(.38,1.07): [pinnacle(g,w0+ax,q0+ay,10.35,12.45,.42,lite,True) for ay in(.38,1.07)]
        # side entrance in the corner of the transept
        za=zr(hx+.45); W=face(hx,(s,0)); u0=35.25; o=hole(s*Y(37.8),.95,1.45,3.55,1.15,True); wall(g,W,*V(u0,ut0),low,za,[o],R,.02); band(g,W,grown(o,.34),shape(o),0,K,.05); band(g,W,grown(o,.48),grown(o,.36),0,K,.12,True); splay(g,W,shape(o),0,shape(o),.35,K); poly(g,W,shape(o),.34,R); bump(g,W,o['x']-.70,o['x']+.70,.95,2.45,.02,'maroon',.33); bump(g,W,o['x']-.73,o['x']+.73,2.45,2.62,.08,S_,.33)
        rose(g,W,s*Y(37.8),5.55,.72,lite); eaves(g,W,*V(u0,ut0),za-.20,lite); [pier(g,W,s*Y(u),.55,[(.80,.60),(3.3,.42),(za-.75,.30)],low,lite) for u in(u0+.30,ut0-.35)]; bump(g,W,*V(u0,ut0),low,.72,.10,G)
        F=face(-Y(u0),(0,-1)); a,b=sorted((X(ha),X(hx))); poly(g,F,[(X(ha),low),(X(hx),low),(X(hx),za),(X(ha),zr(ha))],0,R); bump(g,F,a,b,low,.72,.10,G); pier(g,F,X(hx-.30),.55,[(.80,.60),(3.3,.42),(za-.75,.30)],low,lite)
        e2=hx+.55; slope(g,[(s*e2,Y(u0-.35),zr(e2)),(s*e2,Y(ut0),zr(e2)),(s*(ha+.4),Y(ut0),zr(ha+.4)),(s*(ha+.4),Y(u0-.35),zr(ha+.4))],lite)
        for j in range(5): t=.34*j; a,b=sorted((s*(hx-.1),s*(hx+.9+t))); H.ashlar(g,np.eye(4),a,b,Y(37.8)-1.15-t,Y(37.8)+1.15+t,low,.93-.186*j,G,'slab')
        # transept: gable wall and the two walls beside it
        W=face(ht,(s,0)); o=hole(s*Y(uc),6.2,4.2,14.85,3.5,True); a,b=V(ut0,ut1); apex=23.75; foot=19.9; wall(g,W,a,b,back,ze,[o],R,.02); poly(g,W,[(a,ze),(b,ze),(b,foot-.15),(s*Y(uc),apex-.2),(a,foot-.15)],0,R); bump(g,W,a,b,back,.72,.12,G)
        x=s*Y(uc); band(g,W,grown(o,.52),grown(o,.34),0,K,.13,True); band(g,W,grown(o,.34),shape(o),0,K,.03); A,B=shape(o),grown(o,-.22); splay(g,W,A,0,B,.16,K); y=.22; subs=[hole(x+q*.98,6.22,1.80,12.95,1.75,True) for q in(-1,1)]; lights=[(x+q*.98+r*.46,.74) for q in(-1,1) for r in(-1,1)]
        if lite: splay(g,W,B,.16,B,y,K); poly(g,W,B,y,K); [poly(g,W,shape(hole(c,6.22,w,11.75,w,True)),y-.02,'glass') for c,w in lights]; [poly(g,W,circle(x+q*.98,12.32,.40,10),y-.02,'glass') for q in(-1,1)]; poly(g,W,circle(x,13.55,.62,12),y-.02,'glass')
        else:
            splay(g,W,B,.16,B,y,K); cut=[shape(hole(c,6.22,w,11.75,w*1.02,True)) for c,w in lights]+[circle(x+q*.98,12.32,.40,16) for q in(-1,1)]+[circle(x,13.55,.74,20)]; plate(g,W,B,cut,y,R); [light(g,W,o,y,.12,lite,c,6.22,w,11.75) for c,w in lights]
            for q in(-1,1): c=x+q*.98; ring(g,W,c,12.32,.40,.52,0,360,18,[K],.04,y); poly(g,W,circle(c,12.32,.42,16),y+.10,'glass'); [line(g,W,(c-np.cos(t)*.4,12.32-np.sin(t)*.4),(c+np.cos(t)*.4,12.32+np.sin(t)*.4),.03,y+.08,'metal') for t in(np.pi/4,3*np.pi/4)]
            [band(g,W@T((0,y,0)),grown(q,.12),shape(q),0,K,.05,True) for q in subs]; ring(g,W,x,13.55,.74,.90,0,360,24,[K],.06,y); poly(g,W,circle(x,13.55,.76,20),y+.12,'glass'); ring(g,W,x,13.55,.16,.26,0,360,12,[S_],.03,y); [line(g,W,(x+np.cos(t)*.24,13.55+np.sin(t)*.24),(x+np.cos(t)*.74,13.55+np.sin(t)*.74),.10,y-.01,S_) for t in np.arange(8)*np.pi/4]
            [bump(g,W,x+c-.06,x+c+.06,6.2,11.1,.07,K,y) for c in(-.98,0,.98)]; sill(g,W,x,6.2,4.2)
        rake(g,W,[(a-.15,foot),(x,apex),(b+.15,foot)],[(0,.36,.22,S_),(.36,.50,.12,K)],lite); m_=[(a-.15,foot),(x,apex),(b+.15,foot)]
        for p,q in zip(m_[:-1],m_[1:]): quad(g,W,(p[0],-.22,p[1]),(q[0],-.22,q[1]),(q[0],.45,q[1]),(p[0],.45,p[1]),S_); poly(g,face(-(ht-.45),(-s,0)),[(-p[0],p[1]-1.4),(-q[0],q[1]-1.4),(-q[0],q[1]),(-p[0],p[1])],0,R)
        cross(g,s*(ht+.05),Y(uc),apex-.05,1.05,S_,.15,np.pi/2)
        for u,n in((ut0,-1),(ut1,1)):
            z0=low if n<0 else back; F=frame_y((0,Y(u)),(0,n)); lo,hi=sorted((-n*s*4.8,-n*s*ht)); wall(g,F,lo,hi,z0,ze+.05,(),R); eaves(g,F,lo,hi,ze-.18,lite)
            steps=[(.80,.98),(5.6,.82),(12.2,.66),(18.75,.50)]; pier(g,W,s*(Y(u)-n*.47),.92,steps,z0,lite); pier(g,F,-n*s*(ht-.47),.92,steps,z0,lite)
            for dx,dy in((.18,-.42),(-.55,.18)): pinnacle(g,s*(ht+dx),Y(u)+n*(dy+.1),18.9,21.45,.50,lite,True)
            slope(g,[(s*(ht-.4),Y(uc)+n*4.8,ridge-kt*4.8),(s*(kt*4.8/kn),Y(uc)+n*4.8,ridge-kt*4.8),(0,Y(uc),ridge),(s*(ht-.4),Y(uc),ridge)],lite)
        # end wall of the choir aisle with its round window
        F=face(Y(58.5),(0,1)); t=-s; poly(g,F,[(t*hn,back),(t*ha,back),(t*ha,zr(ha)),(t*hn,zr(hn))],0,R); rose(g,F,t*8.0,7.6,.62,lite,(.14,.28)); pier(g,F,t*(ha-.4),.72,[(4.9,.66),(8.7,.48)],back,lite); pier(g,face(ha,(s,0)),s*Y(58.1),.72,[(4.9,.66),(8.7,.48)],back,lite); pinnacle(g,s*(ha-.1),Y(58.4),9.3,12.6,.5,lite,True)
        pinnacle(g,s*(hn+.12),Y(58.0),18.3,21.6,.62,lite,True)
    # apse: five sides with one tall window each
    A=[(hn*np.cos(t),Y(un)+5.2*np.sin(t)) for t in np.linspace(0,np.pi,6)]; E=[((hn+.52)*np.cos(t),Y(un)+5.72*np.sin(t)) for t in np.linspace(0,np.pi,6)]
    for i in range(5):
        p,q=np.array(A[i]),np.array(A[i+1]); L_=np.hypot(*(q-p)); d=(q-p)/L_; W=frame_y(tuple(p),(d[1],-d[0])); o=hole(L_/2,8.2,1.75,17.75,1.5,True); wall(g,W,0,L_,5.,ze,[o],R,.02); twin(g,W,o,.355,.58,16.35,16.86,.28,lite); eaves(g,W,-.05,L_+.05,ze-.18,lite); course(g,W,0,L_,7.85,lite)
        P=np.array([(*E[i],ridge-kn*(hn+.5)),(*E[i+1],ridge-kn*(hn+.5)),(0,Y(un)+.01,ridge),(0,Y(un),ridge)]); seamed(g,P,V_,.62,lite)
    for i,(x,y) in enumerate(A): t=np.pi*i/5; W=frame_y((x,y),(np.cos(t),np.sin(t))); pier(g,W,0,.86,[(7.8,.62),(13.2,.52),(18.3,.42)],4.4,lite)
    box(g,(0,Y((8.3+un)/2),ridge+.03),(.24,un-8.3,.14),0,I[V_]); [box(g,(s*ht/2,Y(uc),ridge+.03),(ht-.8,.24,.14),0,I[V_]) for s in(-1,1)]; cross(g,0,Y(un),ridge,1.1,'blackmetal',.10)
    # low ring of rooms round the choir
    n=9; u0=52.7; ro=15.2; ez=3.45; O=[(14.7,Y(ut1))]+[(14.9*np.cos(t),Y(u0)+ro*np.sin(t)) for t in np.linspace(0,np.pi,n+1)]+[(-14.7,Y(ut1))]; In=[(ha,Y(ut1)),(ha,Y(53)),(ha,Y(57)),(ha-.3,Y(58.5)),(7.0,Y(58.6)),(2.4,Y(62.7)),(-2.4,Y(62.7)),(-7.0,Y(58.6)),(-ha+.3,Y(58.5)),(-ha,Y(57)),(-ha,Y(53)),(-ha,Y(ut1))]
    for i in range(len(O)-1):
        p,q=np.array(O[i]),np.array(O[i+1]); L_=np.hypot(*(q-p)); d=(q-p)/L_; W=frame_y(tuple(p),(d[1],-d[0])); k=2 if L_>4 else 1; X=[L_*(j+.5)/k for j in range(k)]; hs=[hole(x,.55,.95,2.55,.85,True) for x in X]; wall(g,W,0,L_,back,ez,hs,R,.02); bump(g,W,0,L_,back,-.55,.12,G); eaves(g,W,-.05,L_+.05,ez-.05,lite,.36)
        for h in hs: band(g,W,grown(h,.18),shape(h),0,K,.04); splay(g,W,shape(h),0,shape(h),.22,K); leaded(g,W,h['x'],.55,.95,2.55,.22,True); lite or sill(g,W,h['x'],.55,.95)
        pier(g,W,0,.62,[(-.45,.66),(2.7,.48)],back,lite); a,b=np.array(In[i]),np.array(In[i+1]); z=lambda v,c:ez+.05+min(3.2,.62*np.hypot(*(np.array(v)-c))); e=np.array([d[1],-d[0]])*.40
        P=np.array([(*(p+e),ez+.02),(*(q+e),ez+.02),(*b,z(b,q)),(*a,z(a,p))]); g.add(P,[[0,1,2],[0,2,3]],[[(0,0),(L_,0),(L_,3)],[(0,0),(L_,3),(0,3)]],I[V_],.5)
        if not lite: [bar_(g,P[0]+(P[1]-P[0])*t,P[3]+(P[2]-P[3])*t) for t in np.linspace(0,1,int(L_/.62)+1)[:-1]]
    return S
def bar_(g,a,b): d=b-a; l=np.linalg.norm(d); d=d/l; x=np.cross(d,(0,0,1.)); x/=np.linalg.norm(x); n=np.cross(x,d); box(g,(0,0,l/2),(.05,.05,l),0,I[V_],T=frame((a+b)/2-d*l/2+n*.03,x,n,d))
def cathedral_(): return cathedral(True),cathedral(),[pt('cheomtap',0,4.5-HALF-1.3,42.),pt('jongtap',0,-33.2,27.),pt('archivolt',1.4,-33.8,5.2),pt('buttress',3.12,-34.0,10.),pt('clerestory',5.1,17.15-HALF,16.2,(1,0,0)),pt('rosewindow',13.4,37.8-HALF,5.55,(1,0,0)),pt('lancet',13.8,uT-HALF,9.,(1,0,0)),pt('pinnacle',14.2,40.1-HALF,21.,(1,0,0))]
uT=44.9
def sides(x0,x1,y0,y1):
    """frames of the four walls of a block, wall coordinate from its middle: front, right, back, left"""
    cx,cy=(x0+x1)/2,(y0+y1)/2; return [(frame_y((cx,y0),(0,-1)),(x1-x0)/2),(frame_y((x1,cy),(1,0)),(y1-y0)/2),(frame_y((cx,y1),(0,1)),(x1-x0)/2),(frame_y((x0,cy),(-1,0)),(y1-y0)/2)]
def rectory(lite=False):
    """three-storey brick priests' house: a skirt roof runs round it under the top floor, and the gable is hung with the same dark red shingles"""
    S=H.Scene(); g=S.g('b'); w,d=14.4,38.6; a,b=w/2,d/2; M_='roofbrown'; low=-1.2; R='brickred'; ez,ap=11.55,14.9; F=sides(-a,a,-b,b)
    cols=[[-3.4,3.4],[-15.6,-14.0,-9.6,-5.2,-1.0,3.2,7.4,11.6,14.4],[-3.4,3.4],[-14.4,-10.,-5.8,-1.6,2.6,6.8,11.,15.]]
    for i,(W,h) in enumerate(F):
        for z0,z1,s,t in((.95,4.7,2.05,3.75),(4.7,8.0,5.35,7.1),(8.0,ez,9.05,10.7)):
            O=[hole(x,s,1.12,t) for x in cols[i] if not(i==1 and z0<1 and -11<x<-4)]; wall(g,W,-h,h,z0,z1,O,R,.16)
            for o in O: (poly(g,W,shape(o),.16,'glass') if lite else sash(g,W,o,.16,2,(3,1),'white',False)); bump(g,W,o['x']-.68,o['x']+.68,s-.10,s,.10,S_); lite or (z0<1 and [bump(g,W,o['x']-.52+k*.17,o['x']-.50+k*.17,s,t,.05,'white',.06) for k in range(7)])
        bump(g,W,-h,h,low,.95,.06,R); bump(g,W,-h-.08,h+.08,.95,1.10,.10,S_)
        P=[(-h-.95,-1.0,7.72),(h+.95,-1.0,7.72),(h,.02,8.62),(-h,.02,8.62)]; quad(g,W,*P,M_); bump(g,W,-h-.98,h+.98,7.42,7.74,1.02,'maroon'); quad(g,W,(h+.9,-1.0,7.43),(-h-.9,-1.0,7.43),(-h,0,7.43),(h,0,7.43),'white'); lite or [bump(g,W@T((0,0,0)),x-.05,x+.05,7.36,7.46,.98,'maroon') for x in np.linspace(-h,h,int(h))]
        bump(g,W,-h-.1,h+.1,ez-.32,ez,.12,'maroon'); lite or [bump(g,W,x-.05,x+.05,low+1,ez-.3,.12,'blackmetal') for x in(-h+.28,h-.28)]
    k=(ap-ez)/(a+.55)
    for s in(-1,1):
        P=np.array([(s*(a+.55),-b-.5,ez-.02),(s*(a+.55),b+.5,ez-.02),(0,b+.5,ap),(0,-b-.5,ap)]); P=P if s>0 else P[[1,0,3,2]]; g.add(P,[[0,1,2,3]],[[(0,0),(d,0),(d,8),(0,8)]],I[M_],.5); g.add(P[::-1]-[0,0,.14],[[0,1,2,3]],None,I['maroon'],.5)
        W=F[1 if s>0 else 3][0]; bump(g,W,-b-.55,b+.55,ez-.16,ez+.02,.62,'blackmetal')
        for z in np.arange(ez+.35,ap-.1,.36) if not lite else (): xx=(ap-z)/k; box(g,(s*xx,0,z),(.05,d+.9,.05),0,I[M_])
        for y in(-9.,5.): zz=ez+1.15; xx=(ap-zz)/k; W2=frame_y((s*(xx+.2),y),(s,0)); wall(g,W2,-.62,.62,zz-.45,zz+.42,[hole(0,zz-.2,.8,zz+.25)],M_,.1); poly(g,W2,[(-.4,zz-.2),(.4,zz-.2),(.4,zz+.25),(-.4,zz+.25)],.1,D); q=np.array([(-.8,-.3,zz+.42),(.8,-.3,zz+.42),(.8,1.9,zz+.75),(-.8,1.9,zz+.75)]); quad(g,W2,*q,M_)
    for W,h in(F[0],F[2]):
        poly(g,W,[(-a-.45,ez),(a+.45,ez),(0,ap-.08)],-.16,M_); rake(g,W@T((0,-.16,0)),[(-a-.6,ez-.04),(0,ap+.06),(a+.6,ez-.04)],[(0,.16,.36,'white')],lite); bump(g,W@T((0,-.16,0)),-.55,.55,ez+1.25,ez+2.15,.05,S_)
        for x in(-3.3,3.3): bump(g,W@T((0,-.16,0)),x-.9,x+.9,ez+.35,ez+.95,.10,S_); lite or [bump(g,W@T((0,-.16,0)),x-.85,x+.85,ez+.42+j*.13,ez+.47+j*.13,.13,'metal') for j in range(4)]
    W=F[1][0]; x0,x1=-10.4,-5.0; bump(g,W,x0,x1,low,1.05,2.7,R); bump(g,W,x0-.1,x1+.1,1.05,1.18,2.8,S_); bump(g,W,x0-.4,x1+.5,4.05,4.32,3.2,'white'); quad(g,W,(x0-.4,-3.2,4.32),(x1+.5,-3.2,4.32),(x1+.5,0,4.62),(x0-.4,0,4.62),'seamgrey'); poly(g,W,[(x0+1.6,1.15),(x1-1.6,1.15),(x1-1.6,3.6),(x0+1.6,3.6)],-.02,D); bump(g,W,x0+2.5,x0+2.9,1.15,3.6,.06,'white')
    for x in(x0+.35,x1-.35): bump(g,W@T((0,-2.1,0)),x-.34,x+.34,1.15,4.06,.35,S_)
    for j in range(6): bump(g,W,x1+.33*j,x1+.33*(j+1)+.02,low,1.02-.17*j,2.5,G)
    for i in range(6): lite or bump(g,W@T((0,-2.72,0)),x0-6.6+i*1.05,x0-5.7+i*1.05,.95,2.2,.12,'blackmetal')
    return S
def coste_hall(lite=False):
    """hall of dark brown brick: arched loggias on two floors at the corner facing the church, a low arcade beside it, a grey seamed roof above"""
    S=H.Scene(); g=S.g('b'); B,E='brownbrick','greybrick'; low=-1.2; Z='seamgrey'
    def arch(W,o,back=1.7,glass='glass'):
        e=.36 if o['w']>1 else .13; ring(g,W,o['x'],o['t']-o['r'],o['w']/2,o['w']/2+e,-90,90,9 if lite else 15,[E,'slate'],.06); bump(g,W,o['x']-o['w']/2-e,o['x']-o['w']/2,o['t']-o['r']-.22,o['t']-o['r'],.09,E); bump(g,W,o['x']+o['w']/2,o['x']+o['w']/2+e,o['t']-o['r']-.22,o['t']-o['r'],.09,E); glass and poly(g,W,shape(o),back,glass)
    def rnd(x,s,w,t): return hole(x,s,w,t,w/2)
    # long hall: tall panels between piers, lean-to roof, higher body behind
    x0,x1=-25.,0.; y0=-7.2; W,h=sides(x0,x1,y0,11.7)[0]; O=[hole(-h+2.2+i*3.45,1.0,1.45,5.9) for i in range(7)]; wall(g,W,-h,h,low,6.6,O,B,.35)
    for o in O: poly(g,W,shape(o),.35,'glass'); bump(g,W,o['x']-.72,o['x']+.72,1.0,3.4,.0,'concrete',.26); bump(g,W,o['x']-.05,o['x']+.05,3.4,5.9,.03,'blackmetal',.33); bump(g,W,o['x']-1.05,o['x']-.72,.6,6.2,.05,E); bump(g,W,o['x']+.72,o['x']+1.05,.6,6.2,.05,E); bump(g,W,o['x']-1.05,o['x']+1.05,5.9,6.2,.05,E)
    for i,(W,h) in enumerate(sides(x0,x1,y0,11.7)[1:]): O=[rnd(-h+2.2+j*3.4,1.4,1.3,4.6) for j in range(int((2*h-2)/3.4))] if i<2 else []; wall(g,W,-h,h,low,6.6,O,B,.3); [(arch(W,o,.3)) for o in O]
    for W,h in sides(x0+3.4,x1,y0+3.8,8.6): wall(g,W,-h,h,6.,12.1,(),B); bump(g,W,-h,h,11.7,12.1,.10,E)
    for p in([(x0-.4,y0-.45,6.5),(x1,y0-.45,6.5),(x1,y0+3.85,8.7),(x0+3.4,y0+3.85,8.7)],[(x1,12.1,6.5),(x0-.4,12.1,6.5),(x0+3.4,8.55,8.3),(x1,8.55,8.3)],[(x0-.4,12.1,6.5),(x0-.4,y0-.45,6.5),(x0+3.4,y0+3.85,8.7),(x0+3.4,8.55,8.3)]): seamed(g,np.array(p,float),Z,.6,lite)
    bump(g,sides(x0-.4,x1,y0-.45,12.1)[0][0],-12.7,12.7,6.32,6.54,.05,'blackmetal')
    # corner block with the loggias
    c0,c1,d0,d1=0.,6.6,-11.7,8.6; F=sides(c0,c1,d0,d1)
    for i,(W,h) in enumerate(F):
        X=(-1.5,1.5) if i==0 else (-8.3,-5.2) if i==1 else (5.2,8.3); ob=[rnd(X[0]-.1,1.75,2.35,4.0),rnd(X[1]+.1,1.75,1.75,3.75)] if i else [rnd(0,.15,3.0,4.05)]
        up=[rnd(x,5.75,2.15,8.1) for x in X]; sm=[rnd((X[0]+X[1])/2+k*1.05,9.95,.78,11.4) for k in(-1,0,1)]
        if i==2: ob=up=sm=[]
        wall(g,W,-h,h,low,5.1,ob,B,.42); wall(g,W,-h,h,5.1,9.15,up,B,.42); wall(g,W,-h,h,9.15,12.4,sm,B,.3)
        for o in ob: arch(W,o,2.2,D); i and rail(g,W,o['x']-o['w']/2,o['x']+o['w']/2,1.75,.85,.18,lite,.34)
        for o in up: arch(W,o,2.2,D); rail(g,W,o['x']-o['w']/2,o['x']+o['w']/2,5.75,.85,.18,lite,.34)
        for o in sm: arch(W,o,.3,D); bump(g,W,o['x']-.48,o['x']+.48,9.82,9.95,.12,E)
        for z in(5.1,9.2): bump(g,W,-h,h,z,z+.16,.09,E); lite or dentil(g,W,-h,h,z-.12,.09,.07,.2,E,.03)
        bump(g,W,-h-.1,h+.1,12.15,12.42,.30,'blackmetal'); lite or bump(g,W,h-.55,h-.42,low+1,12.2,.12,'blackmetal')
    P=[(c0-.4,d0-.4),(c1+.4,d0-.4),(c1+.4,8.9),(x0+3.,8.9)]; zt=15.4; rx=(c0+c1)/2
    # roof over the high body and the corner block
    e=.45; hip(g,x0+3.4,x1+6.6,y0+3.8,8.6,12.1,2.9,e,Z,'white','blackmetal',.18); 
    if not lite:
        a,b_,c,d=x0+3.4-e,x1+6.6+e,y0+3.8-e,8.6+e; q=min(b_-a,d-c)/2; z0=12.28
        for x in np.arange(a+.6,b_,.62): t=min(1,(x-a)/q,(b_-x)/q); [bar_z(g,np.array([x,y_,z0]),np.array([x,y_+(q*t)*s,z0+2.9*t])) for y_,s in((c,1),(d,-1))]
    Q=np.array([(c0-.35,d0-.35,12.42),(c1+.35,d0-.35,12.42),(c1+.35,d1,12.42),(c0-.35,d1,12.42)]); m=np.array([(c0+c1)/2,d0+3.0,14.0]); r=np.array([(c0+c1)/2,-2.4,14.0]); [g.add(np.array(p),[list(range(len(p)))],[[(0,0),(6,0),(3,3)] if len(p)==3 else [(0,0),(8,0),(8,3),(0,3)]],I[Z],.5) for p in([Q[0],Q[1],m],[Q[1],Q[1]*[1,0,1]+[0,-2.4,0],r,m],[Q[0]*[1,0,1]+[0,-2.4,0],Q[0],m,r])]
    # wing beyond it with the low arcade in front
    x2=24.8; F=sides(c1,x2,-6.4,6.2); W,h=F[0]; O=[hole(-h+3.+i*3.9,6.7,1.0,8.2) for i in range(4)]; wall(g,W,-h,h,low,9.6,O,B,.2); [poly(g,W,shape(o),.2,'glass') for o in O]
    for W,h in F[1:]: O=[hole(-h+2.4+i*3.4,s,1.1,s+1.6) for i in range(int((2*h-2)/3.4)) for s in(2.,)]; wall(g,W,-h,h,low,9.6,O,B,.2); [poly(g,W,shape(o),.2,'glass') for o in O]
    for W,h in F: bump(g,W,-h-.1,h+.1,9.35,9.7,.12,E)
    hip(g,c1-2.,x2,-6.4,6.2,9.5,2.5,.45,Z,'white','blackmetal',.18); lite or [bar_z(g,np.array([x,y_,9.7]),np.array([x,y_+6.75*min(1,(x2+.45-x)/6.75)*q,9.7+2.5*min(1,(x2+.45-x)/6.75)])) for x in np.arange(c1+.5,x2,.62) for y_,q in((-6.85,1),(6.65,-1))]
    y=-9.4; W,h=sides(c1,x2-1.5,y,-6.4)[0]; O=[rnd(-h+2.15+i*4.15,.12,2.5,3.45) for i in range(4)]; wall(g,W,-h,h,low,4.2,O,B,.4); [arch(W,o,2.6,D) for o in O]; bump(g,W,-h,h,4.2,4.42,.14,E); W2,h2=sides(c1,x2-1.5,y,-6.4)[1]; wall(g,W2,-h2,h2,low,4.3,(),B)
    seamed(g,np.array([(c1,y-.5,4.40),(x2-1.2,y-.5,4.40),(x2-1.2,-6.4,5.5),(c1,-6.4,5.5)]),'claytile',.32,lite)
    return S
def bar_z(g,a,b):
    d=b-a; l=np.linalg.norm(d); d=d/l; x=np.array([1.,0,0]); box(g,(0,0,l/2),(.05,.06,l),0,I['seamgrey'],T=frame((a+b)/2-d*l/2,x,np.cross(d,x),d))
def noticeboard(n=4,w=1.5,h=1.5):
    """row of glazed notice cases on short legs under a flat canopy"""
    S=H.Scene(); g=S.g('b'); L=n*w; [box(g,(x,0,1.15),(.07,.07,2.3),0,I['blackmetal']) for x in np.linspace(-L/2,L/2,n+1)]; box(g,(0,0,2.34),(L+.4,.8,.08),0,I['blackmetal'])
    for i in range(n): x=-L/2+w*(i+.5); box(g,(x,0,1.35),(w-.08,.12,h),0,I['white']); box(g,(x,-.07,1.35),(w-.2,.02,h-.14),0,I['glass'])
    return S,None,[]
MAKE={'cathedral':cathedral_,'rectory':lambda:(rectory(True),rectory(),[]),'coste_hall':lambda:(coste_hall(True),coste_hall(),[]),'noticeboard':noticeboard}
