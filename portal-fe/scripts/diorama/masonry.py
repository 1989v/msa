"""Brick buildings of the 1900s: walls with real openings, arches of alternating bricks, dentil courses, sash windows, timber porches.
Wall frame W: x along the wall, y into the building, z up, so the outer face is y=0 and mouldings stand at negative y.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import face
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
def poly(g,W,P,y,mat,rnd=.5):
    """flat outline [(x,z)] facing out at depth y, with uv in metres"""
    P=np.asarray(P,float); P=P if area(P)>0 else P[::-1]; t,_=tri(P); up=lambda t:t if np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])>0 else t[::-1]
    V=np.c_[P[:,0],np.full(len(P),y),P[:,1]]; g.add(V@W[:3,:3].T+W[:3,3],[[int(i) for i in up(x)] for x in t],[[tuple(P[int(i)]) for i in up(x)] for x in t],I[mat],rnd)
def quad(g,W,a,b,c,d,mat,rnd=.5):
    """four corners counter-clockwise seen from outside, uv in metres"""
    V=np.array([a,b,c,d],float); u,v=np.linalg.norm(V[1]-V[0]),np.linalg.norm(V[3]-V[0]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0,0),(u,0),(u,v),(0,v)]],I[mat],rnd)
def bump(g,W,x0,x1,z0,z1,p,mat,y=0.,cap=True):
    """block standing p out of the plane y: front, sides, top and underside"""
    o=y-p; r=rng.random()*.3+.35; V=np.array([(x0,o,z0),(x1,o,z0),(x1,o,z1),(x0,o,z1),(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]); F=[[0,1,2,3],[4,0,3,7],[1,5,6,2]]+([[3,2,6,7],[4,5,1,0]] if cap else [])
    U=[[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],[(0,z0),(p,z0),(p,z1),(0,z1)],[(0,z0),(p,z0),(p,z1),(0,z1)]]+([[(x0,0),(x1,0),(x1,p),(x0,p)]]*2 if cap else []); g.add(V@W[:3,:3].T+W[:3,3],F,U,I[mat],r)
def head(w,spring,rise,n=12):
    """arch from the right springing to the left one: a half circle when rise is half the width, a flat rect when 0"""
    if rise<=0: return np.array([(w/2,spring),(-w/2,spring)])
    r=(w*w/4+rise*rise)/(2*rise); a=np.arcsin(min(1.,w/2/r)); a=np.pi-a if rise>w/2+1e-6 else a; t=np.linspace(a,-a,n+1); return np.c_[np.sin(t)*r,spring+rise-r+np.cos(t)*r]
def ogive(w,spring,rise,n=8):
    """pointed arch: two arcs meeting over the middle"""
    R=(rise*rise+w*w/4)/w; a=np.linspace(0,np.arctan2(rise,R-w/2),n+1); q=np.c_[w/2-R+R*np.cos(a),spring+R*np.sin(a)]; return np.r_[q,(q[:-1]*[-1,1])[::-1]]
def hole(x,sill,w,top,rise=0,pointed=False): return dict(x=x,s=sill,w=w,t=top,r=rise,p=pointed)
def shape(o,grow=0.):
    """outline of an opening, counter-clockwise from the lower left"""
    h=(ogive if o.get('p') else head)(o['w'],o['t']-o['r'],o['r']); q=np.r_[[(-o['w']/2,o['s']),(o['w']/2,o['s'])],h if o['r']>0 else h]
    if grow: c=np.array([0,(o['s']+o['t'])/2]); q=(q-c)*[1+2*grow/o['w'],1+2*grow/(o['t']-o['s'])]+c
    return q+[o['x'],0]
def wall(g,W,x0,x1,z0,z1,holes=(),mat='brickred',deep=.26,y=0.):
    """one storey of masonry with openings cut through it and their reveals"""
    O=sorted(holes,key=lambda o:o['x']); X=[x0]+[(a['x']+a['w']/2+b['x']-b['w']/2)/2 for a,b in zip(O[:-1],O[1:])]+[x1]
    if not O: poly(g,W,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y,mat); return
    for o,a,b in zip(O,X[:-1],X[1:]):
        q=shape(o)
        if o['s']>z0+1e-3: poly(g,W,[(a,z0),(b,z0),(b,o['s']),(a,o['s'])],y,mat)
        poly(g,W,np.r_[[(a,o['s'])],[q[0]],q[2:][::-1],[q[1]],[(b,o['s']),(b,z1),(a,z1)]],y,mat)
        s=0.
        for i in range(len(q)):
            p,r=q[i],q[(i+1)%len(q)]; L=np.linalg.norm(r-p)
            if L<1e-4: continue
            V=np.array([(p[0],y,p[1]),(r[0],y,r[1]),(r[0],y+deep,r[1]),(p[0],y+deep,p[1])]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0,s),(0,s+L),(deep,s+L),(deep,s)]],I['granite' if i==0 else mat],.5); s+=L
def ring(g,W,x,z,r0,r1,a0,a1,n,mats,p,y=0.,edge=True):
    """arch or roundel of n wedge stones between angles a0..a1 (degrees from the zenith, clockwise), standing p out"""
    A=np.radians(np.linspace(a0,a1,n+1)); at=lambda r,a,d:(x+np.sin(a)*r,d,z+np.cos(a)*r)
    for i,(a,b) in enumerate(zip(A[:-1],A[1:])):
        m=mats[i%len(mats)]
        if m is None: continue
        k=max(1,int(np.ceil((b-a)/.26))); T_=np.linspace(a,b,k+1)
        for u,v in zip(T_[:-1],T_[1:]):
            quad(g,W,at(r0,u,y-p),at(r0,v,y-p),at(r1,v,y-p),at(r1,u,y-p),m)
            if edge: quad(g,W,at(r1,u,y-p),at(r1,v,y-p),at(r1,v,y),at(r1,u,y),m); quad(g,W,at(r0,u,y),at(r0,v,y),at(r0,v,y-p),at(r0,u,y-p),m)
def dentil(g,W,x0,x1,z,h=.10,p=.10,step=.15,mat='brickred',shelf=.07):
    """toothed brick course under a thin projecting shelf"""
    n=max(1,int((x1-x0)/step)); w=(x1-x0)/n; [bump(g,W,x0+w*(i+.24),x0+w*(i+.76),z,z+h,p,mat,cap=True) for i in range(n)]; bump(g,W,x0,x1,z+h,z+h+shelf,p+.03,mat)
def strip(g,W,x,z0,z1,w,p,mat,y): bump(g,W,x-w/2,x+w/2,z0,z1,p,mat,y)
def sash(g,W,o,y=.20,cols=3,rows=(2,2),mat='white',fan=True,bars=0,f=.075,pane='glass'):
    """hung timber window filling an opening: frame, meeting rails, glazing bars, a fan in the head; bars: upright iron bars in front"""
    q=shape(o); m=q.mean(0); x,w,s,t,r=o['x'],o['w'],o['s'],o['t'],o['r']; sp=t-r; poly(g,W,q,y,pane)
    k=np.array([x,(s+t)/2]); inn=(q-k)*[1-2*f/w,1-2*f/(t-s)]+k; e=y-.07
    for i in range(len(q)):
        a,b,c,d=q[i],q[(i+1)%len(q)],inn[(i+1)%len(q)],inn[i]
        if np.linalg.norm(b-a)>1e-4: quad(g,W,(*a[[0]],e,a[1]),(b[0],e,b[1]),(c[0],e,c[1]),(d[0],e,d[1]),mat); quad(g,W,(d[0],e,d[1]),(c[0],e,c[1]),(c[0],y,c[1]),(d[0],y,d[1]),mat)
    lo,hi=s+f,sp if r>0 else t-f; mid=lo+(hi-lo)*rows[0]/sum(rows); strip(g,W,x,mid-.03,mid+.03,w-2*f,.06,mat,y)
    if r>0: strip(g,W,x,hi-.03,hi+.03,w-2*f,.06,mat,y)
    for i in range(1,cols): strip(g,W,x-w/2+f+(w-2*f)*i/cols,lo,hi,.032,.035,mat,y)
    for a,b,n in((lo,mid,rows[0]),(mid,hi,rows[1])): [strip(g,W,x,a+(b-a)*j/n-.016,a+(b-a)*j/n+.016,w-2*f,.035,mat,y) for j in range(1,n)]
    if r>=w*.4 and fan:
        ring(g,W,x,sp,w*.20,w*.20+.035,-90,90,1,[mat],.035,y,False)
        for a in(-60,-20,20,60): u=np.radians(a); n=np.array([np.cos(u),-np.sin(u)])*.016; d=np.array([np.sin(u),np.cos(u)]); P=[d*w*.22-n+[x,sp],d*w*.22+n+[x,sp],d*(w/2-f)+n+[x,sp],d*(w/2-f)-n+[x,sp]]; poly(g,W,P,y-.03,mat)
    if bars:
        z1=t-r*.75; [strip(g,W,x-w/2+w*(i+.5)/bars,s+.02,z1,.026,.026,mat,y-.10) for i in range(bars)]; [strip(g,W,x,s+(z1-s)*j/4-.02,s+(z1-s)*j/4+.02,w,.03,mat,y-.085) for j in range(1,5)]
def post(g,x,y,z0,z1,r=.15,mat='paint'):
    """square timber column with a moulded base, a tapering shaft and a scrolled capital"""
    q=np.pi/4; k=2**.5; L=[(r*1.45,z0),(r*1.45,z0+.09),(r*1.18,z0+.13),(r*1.18,z0+.17),(r,z0+.20),(r*.86,z1-.36),(r*1.05,z1-.35),(r*1.05,z1-.31),(r*.86,z1-.30),(r*.92,z1-.20),(r*1.25,z1-.08),(r*1.5,z1-.07),(r*1.5,z1)]
    lathe(g,[(a*k,z) for a,z in L],4,I[mat],c=(x,y,0),smooth=False,rot=q)
    for a in range(4): t=a*np.pi/2+q; m=M(); lathe(m,[(.045,-.03),(.045,.03)],8,I[mat]); g.merge(m,frame((x+np.cos(t)*r*1.36,y+np.sin(t)*r*1.36,z1-.13),(0,0,1),(np.cos(t),np.sin(t),0),(-np.sin(t),np.cos(t),0)))
def frame_y(p,out):
    """wall frame whose outer face looks along out"""
    o=np.asarray(out,float); return frame((*p,0) if len(p)==2 else p,(-o[1],o[0],0),(-o[0],-o[1],0),(0,0,1))
def hip(g,x0,x1,y0,y1,z,rise,over,mat,soffit,gutter='blackmetal',lip=.30,ribs=0,step=.62,flat=0.):
    """hipped roof over a rectangle: boarded eaves on brackets, a deep gutter board, slopes ending in a ridge"""
    a,b,c,d=x0-over,x1+over,y0-over,y1+over; e=min(b-a,d-c)/2; q=[(a,c),(b,c),(b,d),(a,d)]; cx,cy=(a+b)/2,(c+d)/2; rx,ry=max(0,(b-a)/2-e),max(0,(d-c)/2-e); zt=z+lip; R=[(cx-rx,cy-ry),(cx+rx,cy-ry),(cx+rx,cy+ry),(cx-rx,cy+ry)]
    g.add(np.array([(*p,z) for p in q[::-1]]),[[0,1,2,3]],[[tuple(p) for p in q[::-1]]],I[soffit],.5)
    for i in range(4):
        p,r=np.array(q[i]),np.array(q[(i+1)%4]); L=np.linalg.norm(r-p); W=frame_y(p,((r-p)[1]/L,-(r-p)[0]/L)); bump(g,W,-.04,L+.04,z-.02,zt,.05,gutter); bump(g,W,-.08,L+.08,zt-.09,zt+.03,.10,gutter)
        u,v=R[i],R[(i+1)%4]; P=[(*p,zt),(*r,zt),(*v,zt+rise),(*u,zt+rise)]; s=np.hypot(e,rise); g.add(np.array(P),[[0,1,2,3]] if np.hypot(*np.subtract(u,v))>1e-6 else [[0,1,2]],[[(0,0),(L,0),(L-e,s),(e,s)]] if np.hypot(*np.subtract(u,v))>1e-6 else [[(0,0),(L,0),(e,s)]],I[mat],.5)
        if ribs: n=int((L-2*over)/step); [bump(g,W@T((0,over,0)),over+(L-2*over)*(j+.5)/n-.07,over+(L-2*over)*(j+.5)/n+.07,z-.16,z-.01,over*.84,soffit) for j in range(n)]
    for i in range(4): p,r=np.array([*q[i],zt+.02]),np.array([*R[i],zt+rise+.02]); d_=r-p; L=np.linalg.norm(d_); z_=d_/L; x_=np.cross(z_,(0,0,1.)); x_/=np.linalg.norm(x_); m=M(); lathe(m,[(.10,0),(.10,L)],6,I[gutter],cap=False); g.merge(m,frame(p,x_,np.cross(z_,x_),z_))
    if max(rx,ry)>.1: box(g,(cx,cy,zt+rise+.03),(2*rx+.2,2*ry+.2,.16),0,I[gutter])
def chimney(g,x,y,z0,z1,w=1.05,d=.85,mat='brickred'):
    H.ashlar(g,np.eye(4),x-w/2,x+w/2,y-d/2,y+d/2,z0,z1,mat,'dark'); H.ashlar(g,np.eye(4),x-w/2-.12,x+w/2+.12,y-d/2-.12,y+d/2+.12,z0,z0+.35,'granite','granite')
    for k,(a,b,p) in enumerate(((.72,.60,.05),(.60,.42,.11),(.42,.22,.17),(.22,.10,.10))): H.ashlar(g,np.eye(4),x-w/2-p,x+w/2+p,y-d/2-p,y+d/2+p,z1-a,z1-b,mat,mat)
def consulate(lite=False):
    """two-storey brick consulate of 1900: storeys parted by toothed courses, pale brick bands, arches of red and pale bricks, a boarded porch on paired square columns and a pedimented attic over the middle bay"""
    S=H.Scene(); g=S.g('b'); B,C,G,V='brickred','edgewhite','granite','paint'; hx,hy=12.05,7.05; mid=3.22; out=.60; ev=10.32
    def courses(W,a,b,gap=()):
        bump(g,W,a,b,-1.4,.17,.10,G); bump(g,W,a,b,.81,.98,.05,G)
        bump(g,W,a,b,5.24,5.32,.06,B); bump(g,W,a,b,5.32,5.52,.03,B)
        if lite: bump(g,W,a,b,5.52,5.70,.11,B)
        else: dentil(g,W,a,b,5.52,.11,.08,.155,B)
        bump(g,W,a,b,5.80,5.87,.08,B)
    def bands(W,a,b,z,h,skip):
        X=[a]+[v for s in sorted(skip) for v in s]+[b]
        for u,v in zip(X[::2],X[1::2]):
            if v-u>.03: bump(g,W,u,v,z,z+h,.012,C,cap=False)
    def low(W,x):
        """ground-floor window with its flat arch, roundel and vent"""
        o=hole(x,1.92,.98,3.97,.26); lite or sash(g,W,o,bars=7,rows=(2,2)); lite and poly(g,W,shape(o),.2,'glass')
        r=(o['w']**2/4+.26**2)/(2*.26); a=np.degrees(np.arcsin(.49/r)); ring(g,W,x,3.97-r,r+.0,r+.33,-a-7,a+7,9,[C,B],.025); bump(g,W,x-.13,x+.13,3.95,4.36,.06,G)
        for s in(-1,1): bump(g,W,*sorted((x+s*.52,x+s*.83)),3.46,3.80,.03,G)
        bump(g,W,x-.74,x+.74,1.76,1.92,.10,G); ring(g,W,x,4.82,.12,.265,0,360,24,[C,None],.012,edge=False)
        if not lite: poly(g,W,[(x-.17,.24),(x+.17,.24),(x+.17,.50),(x-.17,.50)],-.004,'dark'); ring(g,W,x,.44,.17,.36,-80,80,7,[C,B],.02)
        return o
    def high(W,x):
        """first-floor window with its round arch and keystone"""
        o=hole(x,6.64,.92,8.58,.46); lite or sash(g,W,o); lite and poly(g,W,shape(o),.2,'glass'); c=8.12
        ring(g,W,x,c,.47,.80,-90,90,13,[C,B],.025); lite or ring(g,W,x,c,.80,.89,-90,90,1,[B],.07)
        q=[(x-.13,8.56),(x+.13,8.56),(x+.21,9.12),(x-.21,9.12)]; poly(g,W,q,-.12,G); bump(g,W,x-.21,x+.21,9.04,9.16,.13,G); bump(g,W,x-.17,x+.17,9.16,9.50,.06,B); [quad(g,W,(x+s*.13,-.12 if s>0 else 0,8.56),(x+s*.13,0 if s>0 else -.12,8.56),(x+s*.21,0 if s>0 else -.12,9.06),(x+s*.21,-.12 if s>0 else 0,9.06),G) for s in(-1,1)]
        bump(g,W,x-.68,x+.68,6.50,6.64,.13,G)
        if not lite: [bump(g,W,x+s*.32-.09,x+s*.32+.09,6.12,6.50,.09,B) for s in(-1,1)]; [bump(g,W,x+s*.32-.15,x+s*.32+.15,6.36,6.50,.11,B) for s in(-1,1)]
        return o
    def side(W,L,wins,piers,doors=(),hide=()):
        """a whole wall: windows at wins, pilasters [from, to] on the upper storey"""
        O=[low(W,x) for x in wins if x not in hide]; wall(g,W,0,L,-1.4,5.3,O+list(doors),B); U=[high(W,x) for x in wins]; wall(g,W,0,L,5.3,ev,U,B); courses(W,0,L)
        sk=[(x-.60,x+.60) for x in wins if x not in hide]+[(o['x']-o['w']/2-.05,o['x']+o['w']/2+.05) for o in doors if o['t']>1.8]
        bands(W,0,L,1.78,.15,sk); bands(W,0,L,3.47,.15,[(a-.24,b+.24) for a,b in sk]); bands(W,0,L,3.255,.07,[(a-.36,b+.36) for a,b in sk])
        for a,b in piers: bump(g,W,a,b,5.87,9.62,.09,B)
        E=[(b,c) for (a,b),(c,d) in zip(piers[:-1],piers[1:])]
        for a,b in E:
            w=[x for x in wins if a<x<b]; bands(W,a,b,6.50,.13,[(x-.68,x+.68) for x in w]); bands(W,a,b,7.76,.08,[(x-.49,x+.49) for x in w])
            if lite: bump(g,W,a,b,9.5,9.62,.09,B)
            else:
                dentil(g,W,a,b,9.44,.11,.09,.155,B); X=[a]+[v for x in w for v in(x-.92,x+.92)]+[b]; [dentil(g,W,u,v,7.98,.07,.05,.13,B,.05) for u,v in zip(X[::2],X[1::2])]
        bump(g,W,-.05,L+.05,9.62,9.72,.09,B); bump(g,W,-.05,L+.05,10.10,ev,.07,B)
    # front: a plain wall either side of the middle bay
    F=frame_y((-hx,-hy),(0,-1)); L=2*hx; Lm=hx-mid; X1=[hx-9.70,hx-5.37]
    for s in(-1,1):
        W=F if s<0 else F@T((hx+mid,0,0)); w=X1 if s<0 else sorted(Lm-x for x in X1); p=[(0,.62),(4.17,4.79),(Lm-.05,Lm)]; side(W,Lm,w,p if s<0 else [(Lm-b,Lm-a) for a,b in p[::-1]])
    # the other three walls
    D=2*hy; w3=[hy-4.35,hy,hy+4.35]; pr=[(0,.62),(hy-2.48,hy-1.87),(hy+1.87,hy+2.48),(D-.62,D)]
    side(frame_y((-hx,hy),(-1,0)),D,w3,pr); side(frame_y((hx,-hy),(1,0)),D,w3,pr,hide=(hy,hy+4.35))
    w5=[hx-9.7,hx-5.37,hx,hx+5.37,hx+9.7]; side(frame_y((hx,hy),(0,1)),L,w5,[(0,.62),(4.17,4.79),(8.9,9.5),(L-9.5,L-8.9),(L-4.79,L-4.17),(L-.62,L)])
    # middle bay
    W=frame_y((-mid,-hy-out),(0,-1)); w=2*mid; do=hole(mid,.90,2.24,3.58,.34); P1,P2=1.75,w-1.75; wall(g,W,0,w,-1.4,5.3,[do],B,.34); courses(W,0,w); bands(W,0,w,1.78,.15,[(mid-1.5,mid+1.5)]); bands(W,0,w,3.47,.15,[(mid-1.9,mid+1.9)])
    r=(1.12**2+.34**2)/(2*.34); a=np.degrees(np.arcsin(1.12/r)); ring(g,W,mid,3.58-r,r,r+.36,-a,a,11,[C,B],.03); bump(g,W,mid-.15,mid+.15,3.56,4.02,.08,G); [bump(g,W,*sorted((mid+s*1.14,mid+s*1.48)),3.0,3.42,.04,G) for s in(-1,1)]; [bump(g,W,*sorted((mid+s*1.12,mid+s*1.5)),.17,1.22,.10,G) for s in(-1,1)]
    poly(g,W,shape(do),.34,'dark')
    for s,ajar in((-1,0),(1,1)):   # two leaves: glazed above, panelled below
        J=W@T((mid+s*1.10,.30,0),rz=(1.25 if ajar else 0.)); u=lambda x:-s*x; k=lambda x0,x1,z0,z1,p,m,y=0.:bump(g,J,*sorted((u(x0),u(x1))),z0,z1,p,m,y); k(0,1.08,.92,3.18,.05,'door'); k(.16,.92,2.02,3.02,.012,'glass',-.05); [k(.16+i*.38,.48+i*.38,1.12,1.84,.025,'door',-.05) for i in(0,1)]; [k(.40+i*.24,.43+i*.24,2.02,3.02,.03,'door',-.05) for i in(0,1)]
    for s in(-1,1):   # side cheeks
        Q=frame_y((-mid,-hy),(-1,0)) if s<0 else frame_y((mid,-hy-out),(1,0)); wall(g,Q,0,out,-1.4,10.6,(),B); courses(Q,0,out); bands(Q,0,out,1.78,.15,()); bands(Q,0,out,3.47,.15,())
    cz=8.28; big=hole(mid,6.64,2.16,cz+1.08,1.08); wall(g,W,0,w,5.3,10.62,[big],B,.16); K=W@T((0,.16,0)); prs=[hole(mid+s*.53,6.64,.80,8.60,.40) for s in(-1,1)]; wall(g,K,mid-1.08,mid+1.08,6.64,cz+1.08,prs,'stone',.16)
    for o in prs: sash(g,K,o,.14) if not lite else poly(g,K,shape(o),.14,'glass'); ring(g,K,o['x'],8.20,.40,.47,-90,90,1,['stone'],.035)
    bump(g,K,mid-.13,mid+.13,6.64,8.14,.05,'stone'); bump(g,K,mid-.17,mid+.17,8.14,8.24,.08,'stone'); ring(g,K,mid,8.98,0.,.30,0,360,24,['stone'],.05); bump(g,W,mid-1.35,mid+1.35,6.48,6.64,.12,G)
    ring(g,W,mid,cz,1.10,1.40,-90,90,1,[B],.05); ring(g,W,mid,cz,1.40,1.49,-90,90,1,[B],.09); [bump(g,W,*sorted((mid+s*1.06,mid+s*1.50)),8.10,8.28,.08,'stone') for s in(-1,1)]
    poly(g,W,[(mid-.13,9.30),(mid+.13,9.30),(mid+.20,9.86),(mid-.20,9.86)],-.17,G); bump(g,W,mid-.21,mid+.21,9.86,10.0,.20,G); bump(g,W,mid-.15,mid+.15,10.0,10.5,.13,G); [quad(g,W,(mid+s*.13,-.17 if s>0 else 0,9.3),(mid+s*.13,0 if s>0 else -.17,9.3),(mid+s*.20,0 if s>0 else -.17,9.86),(mid+s*.20,-.17 if s>0 else 0,9.86),G) for s in(-1,1)]
    for s in(-1,1): bump(g,W,*sorted((mid+s*.15,mid+s*.42)),10.30,10.50,.12,G); bump(g,W,*sorted((mid+s*.42,mid+s*.62)),10.42,10.50,.10,G)
    for a,b in((0,P1),(P2,w)):   # pilasters with a sunk panel
        c=(a+b)/2+(.0); p0,p1=c-.30,c+.30; [bump(g,W,x0,x1,5.87,10.62,.12,B) for x0,x1 in((a,p0),(p1,b))]; bump(g,W,p0,p1,9.42,10.62,.12,B); bump(g,W,p0-.12,p1+.12,9.34,9.47,.16,'stone'); bump(g,W,p0,p1,5.87,6.5,.12,B)
        lite or dentil(g,W@T((0,-.12,0)),a,b,9.92,.10,.07,.14,B,.05); bump(g,W,a-.04,b+.04,10.52,10.72,.20,'timber'); bump(g,W,a-.14,b+.14,10.72,10.86,.30,V); bump(g,W,a-.24,b+.24,10.86,11.02,.42,V); bump(g,W,a-.28,b+.28,11.02,11.07,.46,'blackmetal')
    lite or dentil(g,W,P1,mid-.25,9.88,.10,.07,.14,B,.05); lite or dentil(g,W,mid+.25,P2,9.88,.10,.07,.14,B,.05); bump(g,W,P1,P2,10.52,10.72,.10,'timber'); bump(g,W,P1,P2,10.72,10.86,.18,V); bump(g,W,P1,P2,10.86,11.02,.30,V); bump(g,W,P1,P2,11.02,11.07,.34,'blackmetal')
    H.ashlar(g,np.eye(4),-mid-.2,mid+.2,-hy-out-.3,-hy+3.2,10.6,11.06,V,'timber')
    # attic: three piers, two shuttered lights, a pediment, low side parapets
    A=W@T((mid,.05,0)); wall(g,A,-1.98,1.98,11.06,12.55,(),V); [bump(g,A,x-.33,x+.33,11.06,12.30,.12,V) for x in(-1.65,0,1.65)]; [bump(g,A,x-.38,x+.38,11.06,11.26,.16,V) for x in(-1.65,0,1.65)]; [bump(g,A,x-.38,x+.38,12.24,12.42,.17,V) for x in(-1.65,0,1.65)]
    for s in(-1,1): bump(g,A,s*.83-.42,s*.83+.42,11.12,12.12,.03,'maroon'); [bump(g,A,s*.83+u*.45-.05,s*.83+u*.45+.05,11.08,12.24,.06,V) for u in(-1,1)]; bump(g,A,s*.83-.50,s*.83+.50,12.12,12.24,.07,V)
    bump(g,A,-2.02,2.02,12.42,12.64,.12,V); bump(g,A,-2.10,2.10,12.64,12.74,.20,V); bump(g,A,-2.24,2.24,12.74,12.88,.32,V)
    for k,(h_,p,x) in enumerate(((13.86,.32,2.24),(13.70,.22,2.02),(13.55,.12,1.80))): m=[(-x,12.88),(x,12.88),(0,h_)]; q=[(-x+.32,12.88),(x-.32,12.88),(0,h_-.15)]; poly(g,A,[m[0],q[0],q[2],m[2]],-p,V); poly(g,A,[q[1],m[1],m[2],q[2]],-p,V); [quad(g,A,(q[a][0],-p,q[a][1]),(q[a][0],0,q[a][1]),(q[b][0],0,q[b][1]),(q[b][0],-p,q[b][1]),V) for a,b in((2,0),(1,2))]
    poly(g,A,[(-2.0,12.88),(2.0,12.88),(0,13.6)],-.02,V)
    for s in(-1,1):   # roof of the attic running back
        e=np.array([(s*2.32,-.36,12.84),(0,-.36,13.94),(0,3.6,13.94),(s*2.32,3.6,12.84)]); e=e if s<0 else e[::-1]; e=e[[0,3,2,1]] if s<0 else e[[0,3,2,1]]; n=np.cross(e[1]-e[0],e[2]-e[0]); e=e if n[2]>0 else e[::-1]; g.add(e@A[:3,:3].T+A[:3,3],[[0,1,2,3]],[[(0,0),(4,0),(4,2.6),(0,2.6)]],I['timber'],.5)
        o=np.array([(s*2.32,-.36,12.84),(0,-.36,13.94),(0,-.36,13.86),(s*2.24,-.36,12.80)]); o=o if np.cross((o[1]-o[0])[[0,2]],(o[2]-o[0])[[0,2]])>0 else o[::-1]; quad(g,A,*o,'timber')
        Q=A@frame_y((s*1.98,0 if s>0 else 3.6),(s,0)); wall(g,Q,0,3.6,11.06,12.9,(),V); bump(g,Q,0,3.6,12.64,12.88,.2,V)
        x0,x1=sorted((s*1.98,s*3.42)); H.ashlar(g,A,x0,x1,.02,.40,11.06,11.62,V,V); H.ashlar(g,A,x0,x1,-.06,.48,11.62,11.74,V,V); q0,q1=sorted((s*2.86,s*3.36)); H.ashlar(g,A,q0,q1,-.12,.50,11.06,11.74,V,V); H.ashlar(g,A,q0-.07,q1+.07,-.19,.57,11.74,11.86,V,V); H.ashlar(g,A,q0-.03,q1+.03,-.15,.53,11.86,11.95,'timber','timber')
        lite or [bump(g,A,*sorted((s*2.10+s*i*.38,s*2.40+s*i*.38)),11.16,11.52,.03,V,.02) for i in(0,1)]
    # roof and chimneys
    hip(g,-hx,hx,-hy,hy,ev,2.55,1.08,'slate','timber','blackmetal',ribs=0 if lite else 1); chimney(g,-3.3,hy-9.6,11.4,14.6); chimney(g,8.1,hy-9.6,11.2,14.6); chimney(g,-8.1,hy-4.4,11.2,14.4)
    # single-storey room against the east wall
    H.ashlar(g,np.eye(4),hx,hx+2.5,-2.1,hy-.05,-1.4,3.5,B,'timber'); hip(g,hx,hx+2.5,-2.1,hy-.05,3.5,.55,.28,'slate','timber','blackmetal',lip=.16)
    for y in(.4,3.6): q=frame_y((hx+2.5,0),(1,0)); window_=hole(y,1.3,.9,2.9,0); poly(g,q,shape(window_),-.01,'glass'); bump(g,q,y-.6,y+.6,1.15,1.3,.09,G); bump(g,q,y-.6,y+.6,2.9,3.12,.03,C); lite or [strip(g,q,y+u,1.3,2.9,.04,.03,V,-.01) for u in(-.43,-.14,.14,.43)]; lite or [strip(g,q,y,1.3+j*.53,1.34+j*.53,.9,.03,V,-.01) for j in range(4)]
    # porch
    f=-hy-out-5.35+.60; px=2.96; bk=-hy-out-.02; N=g if lite else S.g('porch'); cr=.155
    for s in(-1,1):
        a,b=sorted((s*1.24,s*3.05)); q=[(a,b,f-.10,f+1.55)]; rr=(*sorted((s*2.30,s*3.05)),bk-1.15,bk)
        for x0,x1,y0,y1 in q+[rr]:
            H.ashlar(N,np.eye(4),x0-.10,x1+.10,y0-.10,y1+(.10 if y1<bk else 0),-1.4,-.18,G,G); H.ashlar(N,np.eye(4),x0,x1,y0,y1,-.18,.74,G,G); H.ashlar(N,np.eye(4),x0-.04,x1+.04,y0-.04,y1+(.04 if y1<bk else 0),.56,.76,G,G)
            for W_,l in((frame_y((x0,y0),(0,-1)),x1-x0),(frame_y((x1,y0),(1,0)),y1-y0),(frame_y((x0,y1),(-1,0)),y1-y0)): l>1.3 and (bump(N,W_,.30,l-.30,.22,.55,.012,B),bump(N,W_,.46,l-.46,-.17,.22,.012,B)); 1.0<l<=1.3 and bump(N,W_,.26,l-.26,-.17,.55,.012,B)
            H.ashlar(N,np.eye(4),x0+.04,x1-.04,y0+.04,y1-.02,.76,1.16,V,V); H.ashlar(N,np.eye(4),x0-.02,x1+.02,y0-.02,y1,.76,.86,V,V); H.ashlar(N,np.eye(4),x0-.05,x1+.05,y0-.05,y1,1.16,1.27,V,V)
        for x,y in((s*2.68,f+.22),(s*1.60,f+.22),(s*2.68,f+1.25),(s*2.68,bk-.22),(s*2.68,bk-.92)):
            post(N,x,y,1.27,3.66,cr,V); lite or [bump(N,frame_y((x,y),d)@T((0,-.30,0)),-.14,.14,.90,1.12,.02,V) for d in((0,-1),(s,0))]
    bx,fy=2.82,f+.08; ez=4.88; ro=.95
    for (p,o,l,ps) in(((-bx,fy),(0,-1),2*bx,[0,1.22,2.82,4.42,5.64]),((bx,fy),(1,0),bk-fy,[0,1.55,3.05,bk-fy]),((-bx,bk),(-1,0),bk-fy,[0,1.70,3.20,bk-fy])):
        W_=frame_y(p,o); bump(N,W_,0,l,3.66,3.90,.05,V); wall(N,W_,0,l,3.66,ez,(),V); poly(N,W_@T((0,.18,0)),[(l,3.66),(0,3.66),(0,ez),(l,ez)],0,V); quad(N,W_,(0,.18,3.66),(l,.18,3.66),(l,-.05,3.66),(0,-.05,3.66),V); bump(N,W_,0,l,4.76,ez,.05,V); [bump(N,W_,max(0,x-.09),min(l,x+.09),3.90,4.76,.06,V) for x in ps]
        if lite: continue
        for a,b in zip(ps[:-1],ps[1:]):
            n=max(2,int((b-a-.36)/.19)); X=np.linspace(a+.24,b-.24,n); [bump(N,W_,x-.006,x+.006,3.92,4.74,.006,'granite',cap=False) for x in (X[:-1]+X[1:])/2]
            for x in X: [poly(N,W_,[(x-.016,z0),(x+.016,z0),(x+.022,z1),(x-.022,z1)],-.008,'dark') for z0,z1 in((4.02,4.24),(4.34,4.40),(4.46,4.60))]
            m=(a+b)/2; [poly(N,W_,[(x-.045,3.90),(x+.045,3.90),(x,3.955)],-.055,V) for x in np.arange(a+.14,b-.1,.09)]
    x0,x1,y0,y1=-bx-ro,bx+ro,fy-ro,-hy-out; zt=5.24; zr=zt+.62
    N.add(np.array([(x0,y1,ez),(x1,y1,ez),(x1,y0,ez),(x0,y0,ez)]),[[0,1,2,3]],[[(x0,y1),(x1,y1),(x1,y0),(x0,y0)]],I[V],.5); e=(x1-x0)/2
    k_=1.7; P=np.array([(x0,y0,zt),(x1,y0,zt),(x1,y1,zt),(x0,y1,zt),(x0+k_,y0+k_,zr),(x1-k_,y0+k_,zr),(x1-k_,y1,zr),(x0+k_,y1,zr)]); N.add(P,[[0,1,5,4],[1,2,6,5],[3,0,4,7],[4,5,6,7]],None,I['slate'],.5)
    for p,o,l in(((x0,y0),(0,-1),x1-x0),((x1,y0),(1,0),y1-y0),((x0,y1),(-1,0),y1-y0)):
        W_=frame_y(p,o); bump(N,W_,-.04,l+.04,ez+.02,zt+.02,.05,'blackmetal'); bump(N,W_,-.07,l+.07,zt-.06,zt+.04,.10,'blackmetal'); bump(N,W_,.10,l-.10,4.72,ez+.02,-.10,V,.0); poly(N,W_,[(.12,4.70),(l-.12,4.70),(l-.12,ez+.02),(.12,ez+.02)],.11,V)
        if not lite: n=int((l-.3)/.17); [poly(N,W_,[(.15+(l-.3)*i/n,4.71),(.15+(l-.3)*(i+.5)/n,4.60),(.15+(l-.3)*(i+1)/n,4.71)],.108,V) for i in range(n)]; [poly(N,W_,[(.15+(l-.3)*(i+.5)/n+u*.02,4.76+v*.02) for u,v in((0,-1),(1,0),(0,1),(-1,0))],.106,'dark') for i in range(n)]; n2=max(2,int(l/1.5)); [bump(N,W_,.12+(l-.24)*i/n2-.05,.12+(l-.24)*i/n2+.05,4.78,ez,-.80,V,.12) for i in range(n2+1)]
    # steps up to the door and the floor of the porch
    for i in range(4): y_=bk-.05-.95-.34*(3-i); H.ashlar(g,np.eye(4),-1.62,1.62,y_,bk+.02,-.4,.90-.2*(3-i),G,'slab')
    H.ashlar(g,np.eye(4),-1.9,1.9,f-.12,bk,-1.2,.04,G,'slab')
    if not lite: W_=W; bump(g,W_,mid+1.62,mid+2.42,1.95,2.72,.03,'white'); [bump(g,W_,mid+1.70+i*.26,mid+1.90+i*.26,2.02,2.64,.036,'stone') for i in range(3)]
    for x in(-3.32,3.32): m=M(); lathe(m,[(.055,0),(.055,10.1)],8,I['blackmetal'],cap=False); g.merge(m,T((x*1.02,-hy-.12,.1)))
    return S
def consulate_(): return consulate(True),consulate(),[pt('pediment',0,-7.95,13.2),pt('voussoir',-5.37,-7.12,8.75),pt('dentil',-9.7,-7.2,5.6),pt('porch',0,-12.6,4.3),pt('keystone',0,-7.85,9.6),pt('sash',-9.7,-7.1,7.4)]
def yard_gate(w=5.6,h=3.0):
    """two brick gate piers with stone feet and caps, and a timber paling either side"""
    S=H.Scene(); g=S.g('b')
    for s in(-1,1):
        x=s*(w/2+.45); H.ashlar(g,np.eye(4),x-.50,x+.50,-.50,.50,-.8,.45,'granite','granite'); H.ashlar(g,np.eye(4),x-.42,x+.42,-.42,.42,.45,h-.42,'brickred','brickred')
        for z0,z1,p,m in((h-.42,h-.30,.05,'granite'),(h-.30,h-.10,.11,'granite'),(h-.10,h,.04,'granite')): H.ashlar(g,np.eye(4),x-.42-p,x+.42+p,-.42-p,.42+p,z0,z1,m,m)
        n=11; X=x+s*(.62+np.arange(n)*.24); [box(g,(a,0,.62),(.10,.05,1.5+(.10 if i%2 else 0)),0,I['timber']) for i,a in enumerate(X)]; [box(g,(x+s*(.5+n*.12),.05,z),(n*.24+.2,.07,.10),0,I['timber']) for z in(.35,1.05)]
    W=T((-(w/2+.45),-.42,0)); bump(g,W,-.20,.20,1.75,2.10,.02,'white'); bump(g,T((w/2+.45,-.42,0)),-.17,.17,.75,2.45,.05,'pine')
    return S,None,[]
def grand_steps(w=5.2,h=4.6,run=9.2,n=27,flare=4):
    """long flight of granite steps between sloping cheek walls; the lowest steps widen round the corners. origin: top edge, falling toward -y"""
    S=H.Scene(); g=S.g('b'); t=run/n; r=h/n; r2=np.random.default_rng(4)
    for i in range(n):
        k=max(0,i-(n-1-flare)); e=w/2+(.55+.42*k if k else 0); z=-r*i; y=-t*i
        if k: a=np.linspace(0,np.pi/2,7); q=np.r_[[(e,.2)],np.c_[e-.5+.5*np.cos(a),-t*k+.0-.5*np.sin(a)]]; q=np.r_[q,(q*[-1,1])[::-1]]; q=q+[0,y-t+t*k]; import landmarks as L; L.prism(g,q,z-r-.6,z-r,'ashlar','slab')
        else:
            c=np.sort(r2.uniform(-w*.42,w*.42,2)); X=[-w/2,*c,w/2]; [H.ashlar(g,np.eye(4),a+.006,b-.006,y-t-.02,y+.12,z-r-.35,z-r+r2.uniform(-.008,.008),'ashlar','slab') for a,b in zip(X[:-1],X[1:])]
    m=n-flare; lo,hi=-r*m,0
    for s in(-1,1):
        x0,x1=sorted((s*w/2,s*(w/2+.42))); P=np.array([(.3,.32),(.3,-1.2),(-t*m,lo-1.2),(-t*m,lo+.30)]); V=np.array([(x,y,z) for x in(x0,x1) for y,z in P]); g.add(V,[[0,1,2,3],[7,6,5,4],[0,3,7,4],[3,2,6,7]],[[(y,z) for y,z in P],[(y,z) for y,z in P[::-1]],[(0,0),(run,0),(run,.4),(0,.4)],[(0,0),(1.4,0),(1.4,.4),(0,.4)]],I['granite'],.5)
        H.ashlar(g,np.eye(4),x0-.14,x1+.14,-t*m-.55,-t*m+.12,lo-1.2,lo+.86,'granite','granite')
    return S,None,[]
def forecourt(ring,fall=((0.,0.),(-24.,-1.05)),lay=(),mat='aggregate',joints=6.2):
    """paved yard falling evenly toward -y. fall: [y, height] along the slope; lay: [outline, material] of strips let into it"""
    from shapely.geometry import Polygon,box as rect
    S=H.Scene(); g=S.g('b'); Y,Z=np.array(fall[::-1],float).T; up=lambda q,e:np.c_[q,np.interp(np.asarray(q)[:,1],Y,Z)+e]; P=Polygon(ring); x0,y0,x1,y1=P.bounds
    def sheet(p,m,e):
        for q in getattr(p,'geoms',[p]):
            if q.is_empty or q.geom_type!='Polygon' or q.area<.02: continue
            r=[np.array(k.coords)[:-1] for k in(q.exterior,*q.interiors)]; t,A=tri(r[0],r[1:]); F=[[int(i) for i in (k if np.cross(A[k[1]]-A[k[0]],A[k[2]]-A[k[0]])>0 else k[::-1])] for k in t]; g.add(up(A,e),F,[[tuple(A[i]) for i in f] for f in F],I[m],.5)
    cut=Polygon()
    for q,m in lay: sheet(Polygon(q).intersection(P),m,.0); cut=cut.union(Polygon(q))
    n,k=int(np.ceil((x1-x0)/joints)),int(np.ceil((y1-y0)/joints)); b=.006
    for i in range(n):
        for j in range(k): sheet(rect(x0+i*joints+b,y0+j*joints+b,x0+(i+1)*joints-b,y0+(j+1)*joints-b).intersection(P).difference(cut),mat,.0)
    sheet(P.buffer(-.02),'soil',-.02); q=np.array(P.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]
    for a,c in zip(q,np.roll(q,-1,0)): A=up(np.array([a,c]),0.); g.add(np.array([A[0]-[0,0,1.6],A[1]-[0,0,1.6],A[1],A[0]]),[[0,1,2,3]],[[(0,0),(np.linalg.norm(c-a),0),(np.linalg.norm(c-a),1.6),(0,1.6)]],I['granite'],.5)
    return S,None,[]
def escarp(foot,brow,cell=.42,cap=True):
    """retaining wall of squared stones laid cornerwise, with a grassed bank rising behind it. foot: [x, y, base, top] along the wall seen from below, left to right; brow: [x, y, z] of the upper edge of the bank, as many points"""
    from shapely.geometry import Polygon
    S=H.Scene(); g=S.g('b'); F,U=np.array(foot,float),np.array(brow,float); r=np.random.default_rng(8); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(F[:,:2],axis=0),axis=1))]; pool=['stone','ashlar','ashlar','ashlar','slab','cliff']; J=lambda i,j:np.array([np.sin(i*12.9+j*78.2)*.5,np.sin(i*39.3+j*11.1)*.5])*cell*.30
    for a,b,s0,s1 in zip(F[:-1],F[1:],L[:-1],L[1:]):
        d=(b-a)[:2]/(s1-s0); W=frame_y(a[:2],(d[1],-d[0]))@T((-s0,0,0)); q=Polygon([(s0,a[2]),(s1,b[2]),(s1,b[3]),(s0,a[3])]); poly(g,W,np.array(q.exterior.coords)[:-1],.0,'mud'); h=cell/2**.5; z0,z1=min(a[2],b[2]),max(a[3],b[3])
        for i in range(int(s0/h)-1,int(s1/h)+2):
            for j in range(int(np.floor(z0/h))-1,int(z1/h)+2):
                if (i+j)%2: continue
                o=Polygon([np.array([a_,b_])*h+J(a_,b_) for a_,b_ in((i,j-1),(i+1,j),(i,j+1),(i-1,j))]).intersection(q)
                if o.is_empty or o.geom_type!='Polygon' or o.area<.01: continue
                P=np.array(o.exterior.coords)[:-1]; P=P if area(P)>0 else P[::-1]; c=P.mean(0); I_=c+(P-c)*.90; P=c+(P-c)*.955; m=pool[r.integers(len(pool))]; e=r.uniform(.03,.055); rd=r.random(); poly(g,W,I_,-e,m,rd); [quad(g,W,(p[0],0,p[1]),(t[0],0,t[1]),(v[0],-e,v[1]),(u[0],-e,u[1]),m,rd) for p,t,u,v in zip(P,np.roll(P,-1,0),I_,np.roll(I_,-1,0))]
        if cap: V=np.array([(s0,-.06,a[3]),(s1,-.06,b[3]),(s1,.34,b[3]),(s0,.34,a[3])]); f=lambda *q:quad(g,W,*[(V[i][0],V[i][1],V[i][2]+z) for i,z in q],'granite'); f((0,-.02),(1,-.02),(1,.14),(0,.14)); f((0,.14),(1,.14),(2,.14),(3,.14)); f((2,-.4),(3,-.4),(3,.14),(2,.14))
    n=5
    for i in range(len(F)-1):
        A=[[F[j,:2]*(1-t)+U[j,:2]*t for t in np.linspace(0,1,n)] for j in(i,i+1)]; Z=[[F[j,3]-.02+(U[j,2]-F[j,3]+.02)*(t**.8) for t in np.linspace(0,1,n)] for j in(i,i+1)]
        face(g,np.array([[(*p,z) for p,z in zip(a,b)] for a,b in zip(A,Z)]),'lawn')
    return S,None,[]
MAKE={'escarp':escarp,'forecourt':forecourt,'consulate':consulate_,'yard_gate':yard_gate,'grand_steps':grand_steps}
