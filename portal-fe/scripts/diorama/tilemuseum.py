"""A museum of cut stone under tiled roofs: hipped roofs on concrete eaves, walls banded with brick reliefs and small square stones,
an entrance behind a folded timber canopy, and the terrace, steps and garden round it.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I, PITCH, RT
from masonry import poly,quad,bump,wall,hole
from rampart import lay,beds,cell
from prison import letters
from sights import rod
from square import deck
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
def side(p,q):
    """frame of a wall from p to q: x along it, y inwards, z up; the outside lies on its right hand"""
    d=np.asarray(q,float)-np.asarray(p,float); L=float(np.hypot(*d)); d/=L; return frame((*p,0),(*d,0),(-d[1],d[0],0),(0,0,1)),L
WALL,TRIM,MOULD,SOFFIT='granite','oldgranite','oldgranite','oldgranite'
# ---------------------------------------------------------------- roofs
class Roof:
    """hipped tile roof over the walls x0..x1, y0..y1. eave: height of the tiles at the middle of the eaves; ridge: half length of the main ridge, for ends steeper than the long sides; west: where the roof runs into another one on its west side; cut: the part of each eave that is there, without an upturned corner where it is cut"""
    def __init__(s,x0,x1,y0,y1,eave,over=2.3,rise=4.,ridge=None,sag=.22,lift=1.1,reach=9.,west=None):
        a,b=(x1-x0)/2,(y1-y0)/2; s.turn=b>a; s.wa,s.wb=(b,a) if s.turn else (a,b); s.over=over; s.A,s.B=s.wa+over,s.wb+over; s.X=s.A-s.B if ridge is None else ridge; s.c=((x0+x1)/2,(y0+y1)/2); s.eave,s.rise,s.sag,s.L,s.aR,s.bR=eave,rise,sag,lift,reach/s.B,.55; s.box=(x0,x1,y0,y1); s.cut={} if west is None else {0:(west-s.c[0],s.A),2:(-s.A,s.c[0]-west),3:(0,0)}
    def W(s,k): return T((*s.c,0),rz=(k+(1 if s.turn else 0))*np.pi/2)
    def dims(s,k): return (s.A,s.B,0.,s.X) if k%2==0 else (s.B,s.A-s.X,s.X,0.)      # half length of the eave, depth, where the slope starts, half length of its top
    def z(s,k,u,t):
        a0,d,y,x=s.dims(k); v=1-np.asarray(t,float); a=(a0-np.abs(u))/(a0-x); e=s.cut.get(k); a=a if e is None else np.where(np.where(np.asarray(u)<0,e[0]>-a0,e[1]<a0),9.,a); return s.eave+s.rise*((1-s.sag)*v+s.sag*v*v)+s.L*np.clip(1-a/s.aR,0,None)**1.7*np.clip(1-v/s.bR,0,None)**1.4
    def at(s,k,u,t): a0,d,y,x=s.dims(k); u,t=np.broadcast_arrays(np.asarray(u,float),np.asarray(t,float)); return np.stack([u,-(y+t*d),s.z(k,u,t)],-1)
    def top(s,k,u): a0,d,y,x=s.dims(k); return max(0.,(abs(u)-x)/(a0-x))
    def covers(s,P):
        """which points lie below this roof"""
        h=np.full(len(P),1e9); ok=np.ones(len(P),bool)
        for k in range(4): W=s.W(k); q=(P-W[:3,3])@W[:3,:3]; a0,d,y,x=s.dims(k); t=(-q[:,1]-y)/d; ok&=t<1; h=np.minimum(h,s.z(k,np.clip(q[:,0],-a0,a0),np.clip(t,0,1)))
        return ok&(P[:,2]<h-.03)
def world(W,P): return np.asarray(P,float)@W[:3,:3].T+W[:3,3]
def tiles(S,r,hide=(),step=1.7):
    """rows of round and hollow tiles; hide: rectangles, or tests on points, for what covers this one"""
    g=S.g('roof'); rng=np.random.default_rng(5); ce=[]; ke=[]; under=lambda P:np.any([h(P) if callable(h) else (P[:,0]>h[0])&(P[:,0]<h[1])&(P[:,1]>h[2])&(P[:,1]<h[3]) for h in hide],0) if hide else np.zeros(len(P),bool)
    for k in range(4):
        W=r.W(k); a0,d,y,x=r.dims(k); n=int(a0/PITCH)
        for i in range(-n-1,n+2):
            for conv in(True,False):
                u=(i+(0 if conv else .5))*PITCH
                if abs(u)>a0-.26 or k in r.cut and not r.cut[k][0]<u<r.cut[k][1]: continue
                t0=r.top(k,u)
                if (1-t0)*d<.3: continue
                K=max(3,int((1-t0)*d/step)+2); t=np.linspace(1,t0+.05/d,K); P=world(W,r.at(k,u,t)); ds=.02/d; y_=world(W,r.at(k,u,t-ds))-world(W,r.at(k,u,t+ds)); y_/=np.linalg.norm(y_,axis=1)[:,None]; x_=world(W,r.at(k,u+.05,t))-world(W,r.at(k,u-.05,t)); z_=np.cross(x_,y_); z_/=np.linalg.norm(z_,axis=1)[:,None]; x_=np.cross(y_,z_); j=rng.normal()*.005; P=P+x_*j+z_*(.040 if conv else 0); no=under((P[:-1]+P[1:])/2); vis=np.flatnonzero(~no)
                if not len(vis): continue
                if not no[0]: (ce if conv else ke).append(frame(P[0],x_[0],y_[0],z_[0]))
                lo,hi=vis[0],vis[-1]+2; P,x_,z_=P[lo:hi],x_[lo:hi],z_[lo:hi]
                if conv: H.strip(g,P,x_,RT,I['tile'],.345,3)
                else: c=np.array([-1,0,1.]); Q=P[:,None]+x_[:,None]*(c*.155)[None,:,None]+z_[:,None]*(.055*c*c)[None,:,None]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]/.125; grid(g,Q,I['tilec'],uv=np.stack([np.broadcast_to(l[:,None],Q.shape[:2]),np.broadcast_to(c*.5+.5,Q.shape[:2])],2))
    ce and S.put('cend',ce); ke and S.put('kend',ke)
def shell(g,r):
    """the same slopes as plain sheets, for the light model"""
    for k in range(4):
        if r.cut.get(k)==(0,0): continue
        W=r.W(k); a0,d,y,x=r.dims(k); U=np.array(sorted({*np.linspace(-a0,a0,11),-x,x})) if x>.2 else np.linspace(-a0,a0,11); U=np.clip(U,*r.cut.get(k,(-a0,a0))); K=4; Q=np.zeros((len(U),K,3)); V=np.zeros((len(U),K,2))
        for i,u in enumerate(U): t=np.linspace(1,min(1,r.top(k,u)),K); Q[i]=world(W,r.at(k,u,t))+[0,0,.07]; V[i]=np.c_[(1-t)*d*1.1/.345,np.full(K,u/PITCH)]
        grid(g,Q,I['roofpat'],uv=V)
def under(g,r,lite,top,inside=()):
    """concrete eaves: a deep edge below the tiles and a plain soffit that falls to the wall head; top: height of the wall head; inside: ends that run into another roof"""
    for k in range(4):
        if k in inside: continue
        W=r.W(k); a0,d,y,x=r.dims(k); wa=a0-r.over; n=9 if lite else 25; s=np.linspace(-1,1,n); U=np.clip(np.sign(s)*a0*np.abs(s)**.75,*r.cut.get(k,(-a0,a0))); e=r.at(k,U,1.); q=lambda i,dz,m=1.:world(W,np.c_[U*(a0-i)/a0,e[:,1]+i,(e[:,2]-r.eave)*m+r.eave+dz])
        w=np.clip(U,-wa,wa); o=[q(.06,.02),q(.05,-.06),q(.10,-.30),q(.26,-.36),q(r.over*.55,-.30+.0,.55),world(W,np.c_[w,np.full(n,-(y+d-r.over)),np.full(n,top)])]
        for a,b,m in zip(o[:-1],o[1:],('ridgetile',SOFFIT,SOFFIT,SOFFIT,SOFFIT)): L=U; grid(g,np.stack([b,a],1),I[m],uv=np.stack([np.stack([L,L*0],1),np.stack([L,L*0+.5],1)],1),smooth=m==SOFFIT)
def ridges(S,r,lite,main=.62,hip=.42,bare=()):
    """tile ridges with an upturned end tile. bare: hips without a ridge"""
    g=S.g('ridge'); X=max(r.X,.5); W=r.W(0); x=np.linspace(-X,X,3 if lite else 13); z0=float(r.z(0,0.,0.)); P=world(W,np.c_[x,x*0,z0-.10+(.10+.012*X)*(np.abs(x)/X)**2.3]); cap=lambda P,w,h:sweep(g,[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)],P,I['ridgetile']) if lite else H.ridge_cap(g,P,w,h,'ridgetile')
    cap(P,.42,main); lite or [S.put('mangwa',[frame(P[e]+[0,0,main*.62],W[:3,1]*s,-W[:3,0]*s,(0,0,1))@T(s=1.15)]) for e,s in((0,-1),(-1,1))]
    for k in range(4):
        if k in bare: continue
        W=r.W(k); a0,d,y,x=r.dims(k); t=np.linspace(.06,.985,3 if lite else 9); Q=world(W,r.at(k,x+(a0-x)*t,t))+[0,0,.02]; cap(Q,.34,hip)
        if lite: continue
        h=Q[-1]-Q[-2]; h[2]=0; h/=np.linalg.norm(h); S.put('mangwa',[frame(Q[-1]+[0,0,hip*.55],np.cross(-h,(0,0,1)),-h,(0,0,1))@T(s=1.0)])
def roof(S,r,lite,top,hide=(),inside=(),**k):
    shell(S.g('roof'),r) if lite else tiles(S,r,hide); under(S.g('eave'),r,lite,top,inside); ridges(S,r,lite,**k)
# ---------------------------------------------------------------- walls
def dressed(g,W,x0,x1,z0,z1,holes=(),lite=False,size=(1.32,.66),mat=WALL,deep=.16):
    """sawn slabs with thin joints; holes: masonry.hole"""
    if x1-x0<.02: return
    wall(g,W,x0,x1,z0,z1,holes,mat,deep)
    if lite: return
    ny=max(1,int(round((z1-z0)/size[1]))); line=lambda a,b,c,d:quad(g,W,(a,-.004,c),(b,-.004,c),(b,-.004,d),(a,-.004,d),'seamgrey',.2); O=[(o['x']-o['w']/2,o['x']+o['w']/2,o['s'],o['t']) for o in holes]
    for j in range(ny):
        za,zb=z0+(z1-z0)*j/ny,z0+(z1-z0)*(j+1)/ny; n=max(1,int(round((x1-x0)/size[0]))); w=(x1-x0)/n; X=[x0+w*(i+(.5 if j%2 else 0)) for i in range(n+1)]
        for x in X:
            if x0+.1<x<x1-.1 and not any(a-.02<x<b+.02 and c<zb and d>za for a,b,c,d in O): line(x-.006,x+.006,za,zb)
        if j:
            c=[x0]+[v for a,b,s,t in sorted(O) if s<za<t for v in(a,b)]+[x1]; [line(a,b,za-.006,za+.006) for a,b in zip(c[::2],c[1::2]) if b-a>.05]
def lattice(S,w,h):
    """window behind a black grille of crossed slanting bars, its foot at z=0"""
    n=f'grille{w:.2f}x{h:.2f}'
    if n in S.lib: return n
    m=M(); E=np.eye(4); poly(m,E,[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)],.12,'seamgrey'); f=.06
    for a,b,c,d in((-w/2,w/2,0,f),(-w/2,w/2,h-f,h),(-w/2,-w/2+f,f,h-f),(w/2-f,w/2,f,h-f)): bump(m,E,a,b,c,d,.05,'blackmetal',.05)
    p=.30
    for s in(1,-1):
        for i,c in enumerate(np.arange(-(w+h),w+h,p/2)):
            if i%3==2: continue
            q=[]    # the bar x = c + s*(z)*.8 inside the frame
            z=np.array([f,h-f]); x=c+s*z*.8; t0,t1=0.,1.
            for lim,sg in((-w/2+f,1),(w/2-f,-1)):
                a,b=(x[0]-lim)*sg,(x[1]-lim)*sg
                if a<0 and b<0: t1=-1; break
                if a<0: t0=max(t0,a/(a-b))
                if b<0: t1=min(t1,a/(a-b))
            if t1-t0<.05: continue
            A=np.array([x[0]+(x[1]-x[0])*t0,z[0]+(z[1]-z[0])*t0]); B=np.array([x[0]+(x[1]-x[0])*t1,z[0]+(z[1]-z[0])*t1]); d=(B-A)/np.linalg.norm(B-A); nrm=np.array([-d[1],d[0]])*.017; y=.045+.012*(s>0); quad(m,E,(*(A-nrm)[:1],y,(A-nrm)[1]),(*(B-nrm)[:1],y,(B-nrm)[1]),(*(B+nrm)[:1],y,(B+nrm)[1]),(*(A+nrm)[:1],y,(A+nrm)[1]),'blackmetal') if s>0 else quad(m,E,(A[0]+nrm[0],y,A[1]+nrm[1]),(B[0]+nrm[0],y,B[1]+nrm[1]),(B[0]-nrm[0],y,B[1]-nrm[1]),(A[0]-nrm[0],y,A[1]-nrm[1]),'blackmetal')
    S.lib[n]=('win',m); return n
def brickface(g,W,x0,x1,z0,z1,lite,seed=1,holes=(),deep=0.,top=None):
    """dark grey bricks laid with broad white joints. holes: (x0, x1, z0, z1) left free; top: height of the wall over x for a gable"""
    if lite:
        P=[(x0,z0),(x1,z0)]+([(x1,z1),(x0,z1)] if top is None else [(x,top(x)) for x in np.linspace(x1,x0,5)]); return poly(g,W,P,deep,'greybrick')
    P=[(x0,z0),(x1,z0)]+([(x1,z1),(x0,z1)] if top is None else [(x,top(x)) for x in np.linspace(x1,x0,9)]); poly(g,W,P,deep,'limewash'); n=max(1,int(round((z1-z0)/.114))); h=(z1-z0)/n; k=max(1,int(round((x1-x0)/.33))); w=(x1-x0)/k; r=np.random.default_rng(seed); j=.030
    for i in range(n):
        za,zb=z0+h*i+j/2,z0+h*(i+1)-j/2
        for q in range(k+1):
            a=x0+w*(q-.5*(i%2)); b=a+w-j; a,b=max(a,x0+.008),min(b,x1-.008)
            if b-a<.05 or any(a<d and b>c and za<f-.01 and zb>e+.01 for c,d,e,f in holes) or (top is not None and zb>min(top(a),top(b))-.03): continue
            u,v=(int(r.integers(1,90))+.5)*.235,(2*int(r.integers(1,90))+.5)*.072; g.add([W[:3,:3]@np.array([x,deep-.010,z])+W[:3,3] for x,z in((a,za),(b,za),(b,zb),(a,zb))],[[0,1,2,3]],[[(u-.05,v-.01),(u+.05,v-.01),(u+.05,v+.01),(u-.05,v+.01)]],I['charbrick'],r.random())
FRET={0:[(-1,1,1,1),(-1,-1,1,-1),(-1,-1,-1,-.3),(-1,.3,-1,1),(1,-1,1,-.3),(1,.3,1,1),(-.62,-.62,-.62,.62),(.62,-.62,.62,.62),(-.62,.62,-.25,.62),(.62,.62,.25,.62),(-.62,-.62,-.25,-.62),(.62,-.62,.25,-.62),(-1,0,-.3,0),(.3,0,1,0),(0,-.62,0,.62),(-.3,.3,.3,.3),(-.3,-.3,.3,-.3)],
      1:[(-.55,-1,.55,-1),(-.55,1,.55,1),(-.55,-1,-.55,1),(.55,-1,.55,1),(-.3,.72,.3,.72),(-.3,.36,.3,.36),(0,.95,0,.1),(-.34,.1,.34,.1),(-.3,-.16,.3,-.16),(-.3,-.52,.3,-.52),(0,.1,0,-.95),(-.34,-.78,.34,-.78),(-.3,.36,-.3,.56),(.3,.36,.3,.56),(-.3,-.52,-.3,-.34),(.3,-.52,.3,-.34)],
      2:[(-.95,-.95,.95,-.95),(-.95,.95,.95,.95),(-.95,-.95,-.95,.95),(.95,-.95,.95,.95),(-.62,-.62,.62,.62),(-.62,.0,.0,.62),(0,-.62,.62,0),(-.62,.62,-.2,.2),(.62,-.62,.2,-.2),(-.62,.36,-.36,.62),(.62,-.36,.36,-.62)]}
def plain(m,mat):
    """give the faces of a mesh one even tone of a brick material"""
    n=I[mat]; R=np.random.default_rng(3); m.uv=[(np.asarray(u)-np.mean(u,0))*.02+[(int(R.integers(1,60))+.5)*.235,(2*int(R.integers(1,60))+.5)*.072] if k==n else u for u,k in zip(m.uv,m.mat)]; return m
def relief(S,k,e=.50):
    """square of orange fired clay with raised lines, centred on the origin"""
    n=f'relief{k}'
    if n not in S.lib:
        m=M(); E=np.eye(4); w=e*(1.12 if k!=1 else .72); bump(m,E,-w,w,-e*1.02,e*1.02,.03,'brickred')
        for a,b,c,d in FRET[k]:
            p,q=np.array([a,b])*e*.96,np.array([c,d])*e*.96; L=np.linalg.norm(q-p); u=(q-p)/L; box(m,(0,0,0),(L+.07,.06,.07),0,I['rosebrick'],.5,T=frame(((p+q)[0]/2,-.035,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
        S.lib[n]=('win',plain(plain(m,'brickred'),'rosebrick'))
    return n
def capital(g,W,x,w,z,p):
    """head of a pilaster: a spreading block and two short beam ends under the eaves"""
    bump(g,W,x-w/2-.10,x+w/2+.10,z,z+.20,p+.10,TRIM); bump(g,W,x-w/2-.03,x+w/2+.03,z-.10,z,p+.04,TRIM); [bump(g,W,x+s-.10,x+s+.10,z+.20,z+.42,p+.22,TRIM) for s in(-w*.30,w*.30)]
def basement(S,g,W,L,lo,M0,M1,bays,lite,win=(),h=(.15,1.85),doors=()):
    """storey of smooth ashlar under the moulding that runs round the whole house. win: numbers of the bays with a window; h: sill and head; doors: (x, width, height)"""
    O=[hole(L*(i+.5)/bays,h[0],min(1.9,L/bays*.62),h[1]) for i in win]+[hole(x,lo,w,lo+t) for x,w,t in doors]; dressed(g,W,0,L,lo,M0,O,lite)
    for i in win: c,w=L*(i+.5)/bays,min(1.9,L/bays*.62); quad(g,W,(c-w/2,.12,h[0]),(c+w/2,.12,h[0]),(c+w/2,.12,h[1]),(c-w/2,.12,h[1]),'blackmetal') if lite else S.put(lattice(S,round(w,2),round(h[1]-h[0],2)),[W@T((c,.03,h[0]))])
    for x,w,t in doors: quad(g,W,(x-w/2,.14,lo),(x+w/2,.14,lo),(x+w/2,.14,lo+t),(x-w/2,.14,lo+t),'glass')
    bump(g,W,-.12,L+.12,M0,M1-.10,.12,MOULD); bump(g,W,-.18,L+.18,M1-.10,M1,.18,MOULD)
def tall(S,g,W,L,n,z,lite,seed=1,blank=()):
    """upper wall of a pavilion: a field of small square stones, a brick band with clay reliefs, a row of latticed windows between pilasters. z: top of the moulding"""
    f0,f1,b1,s0,s1,cap,top=z+.42,z+3.02,z+4.24,z+4.62,z+6.30,z+6.86,z+7.42; e=.82; b=(L-2*e)/n; X=[e+b*(i+.5) for i in range(n)]; w=min(1.92,b*.66); R=np.random.default_rng(seed)
    dressed(g,W,0,L,b1,top,[hole(x,s0,w,s1) for x in X],lite,(1.3,.62)); dressed(g,W,0,L,z,f0,(),lite,(1.3,.42)); [dressed(g,W,a,c,f0,b1,(),lite,(1.,.62)) for a,c in((0,e),(L-e,L))]
    if lite: quad(g,W,(e,.03,f0),(L-e,.03,f0),(L-e,.03,f1),(e,.03,f1),WALL); [quad(g,W,(x-w/2,.12,s0),(x+w/2,.12,s0),(x+w/2,.12,s1),(x-w/2,.12,s1),'blackmetal') for x in X]
    else:
        at=lambda s,h_,d:W[:3,:3]@np.array([s,.03-d,h_])+W[:3,3]; lay(g,at,beds(f0,f1,.236,R,.02),lambda h_:[(e+.02,L-e-.02)],lambda R,s,h_:(WALL,R.uniform(.25,.95)),ln=(.34,.44),gap=.013,seed=seed,rough=.030,back='plazastone')
        for x in X: S.put(lattice(S,round(w,2),round(s1-s0,2)),[W@T((x,.03,s0))])
    k_=lambda i:(0,1,2,1)[(i+seed-1)%4]; brickface(g,W,e,L-e,f1,b1,lite,seed,[(x-.56*(1 if k_(i)!=1 else .66),x+.56*(1 if k_(i)!=1 else .66),(f1+b1)/2-.52,(f1+b1)/2+.52) for i,x in enumerate(X) if i not in blank],.02)
    for i,x in enumerate(X):
        if i in blank: continue
        k=k_(i)
        if lite: quad(g,W,(x-.5,0.,(f1+b1)/2-.5),(x+.5,0.,(f1+b1)/2-.5),(x+.5,0.,(f1+b1)/2+.5),(x-.5,0.,(f1+b1)/2+.5),'brickred')
        else: S.put(relief(S,k),[W@T((x,.02,(f1+b1)/2))])
    for x0,x1,z0,z1 in((e-.10,L-e+.10,b1,b1+.12),(e-.10,e,f0-.1,b1),(L-e,L-e+.10,f0-.1,b1)): bump(g,W,x0,x1,z0,z1,.06,TRIM)
    for x in(e*.42,L-e*.42): bump(g,W,x-e*.42,x+e*.42,z,cap,.12,WALL); capital(g,W,x,e*.84,cap,.12)
    for i in range(1,n): x=e+b*i; bump(g,W,x-.22,x+.22,b1+.12,cap,.10,WALL); capital(g,W,x,.44,cap,.10); lite or bump(g,W,x-.22,x+.22,z,f0+.34,.07,WALL)
def low(S,g,W,L,n,z,lite,top,blank=(),ends=(True,True),sill=1.25):
    """upper wall of a lower wing: a latticed window in every bay between pilasters"""
    b=L/n; w=min(1.9,b*.62); X=[b*(i+.5) for i in range(n) if i not in blank]; s0,s1=z+sill,z+sill+1.68; dressed(g,W,0,L,z,top,[hole(x,s0,w,s1) for x in X],lite,(1.3,.64)); cap=top-.62
    for x in X: quad(g,W,(x-w/2,.12,s0),(x+w/2,.12,s0),(x+w/2,.12,s1),(x-w/2,.12,s1),'blackmetal') if lite else S.put(lattice(S,round(w,2),1.68),[W@T((x,.03,s0))])
    for i in range(0 if ends[0] else 1,n+1 if ends[1] else n): x=np.clip(b*i,.25,L-.25); bump(g,W,x-.25,x+.25,z,cap,.10,WALL); capital(g,W,x,.50,cap,.10); lite or bump(g,W,x-.32,x+.32,z,z+.62,.16,WALL)
_o=lambda x0,x1,z0,z1,a=0,b=360,n=9:[((x0+x1)/2+(x1-x0)/2*np.cos(np.radians(t)),(z0+z1)/2+(z1-z0)/2*np.sin(np.radians(t))) for t in np.linspace(a,b,n)]
GLYPH={'N':(.78,[[(0,0),(0,1),(.62,0),(.62,1)]]),'A':(.80,[[(0,0),(.34,1),(.68,0)],[(.12,.32),(.56,.32)]]),'T':(.72,[[(0,1),(.62,1)],[(.31,1),(.31,0)]]),'I':(.24,[[(.05,0),(.05,1)]]),'O':(.90,[_o(0,.78,0,1,0,360,13)]),'L':(.60,[[(0,1),(0,0),(.48,0)]]),'P':(.70,[[(0,0),(0,1),(.32,1),(.56,.88),(.56,.62),(.32,.50),(0,.50)]]),'C':(.82,[_o(0,.78,0,1,45,315,10)]),'E':(.66,[[(.52,1),(0,1),(0,0),(.52,0)],[(0,.52),(.46,.52)]]),'M':(.96,[[(0,0),(.06,1),(.40,.15),(.74,1),(.80,0)]]),'U':(.80,[[(0,1),(0,.30),*_o(0,.64,0,.60,180,360,7),(.64,1)]]),'S':(.66,[[(.50,.86),(.30,1),(.08,.90),(.06,.68),(.50,.34),(.48,.10),(.26,0),(.02,.14)]]),'F':(.62,[[(.50,1),(0,1),(0,0)],[(0,.52),(.44,.52)]]),'K':(.72,[[(0,0),(0,1)],[(.56,1),(0,.42)],[(.18,.60),(.60,0)]]),'R':(.72,[[(0,0),(0,1),(.32,1),(.56,.88),(.56,.64),(.32,.52),(0,.52)],[(.30,.52),(.60,0)]]),
 'a':(.58,[_o(0,.46,0,.68),[(.46,.68),(.46,0)]]),'c':(.52,[_o(0,.46,0,.68,45,315,7)]),'e':(.56,[[(0,.36),*_o(0,.46,0,.68,0,315,8)]]),'f':(.36,[[(.30,1),(.14,.92),(.14,0)],[(0,.64),(.28,.64)]]),'i':(.18,[[(.04,0),(.04,.66)],[(.04,.86),(.04,.95)]]),'l':(.18,[[(.04,0),(.04,1)]]),'m':(.84,[[(0,0),(0,.68)],[(0,.5),(.16,.68),(.32,.56),(.32,0)],[(.32,.5),(.48,.68),(.66,.56),(.66,0)]]),'n':(.56,[[(0,0),(0,.68)],[(0,.48),(.20,.68),(.42,.54),(.42,0)]]),'o':(.60,[_o(0,.50,0,.68)]),'r':(.36,[[(0,0),(0,.68)],[(0,.44),(.14,.62),(.28,.66)]]),'s':(.48,[[(.36,.58),(.20,.68),(.04,.56),(.34,.20),(.20,0),(0,.10)]]),'t':(.38,[[(.14,.92),(.14,.08),(.28,0)],[(0,.66),(.28,.66)]]),'u':(.56,[[(0,.68),(0,.14),(.20,0),(.42,.18)],[(.42,.68),(.42,0)]]),' ':(.32,[])}
def latin(g,W,text,x0,x1,z,h,mat,y=0.,t=.13):
    """a line of latin letters of height h from x0 to x1 on the plane y of W"""
    L=sum(GLYPH[c][0] for c in text); k=(x1-x0)/L; x=x0; w=t*h/2
    for c in text:
        for P in GLYPH[c][1]:
            Q=np.array(P)*[k,h]+[x,z]
            for a,b in zip(Q[:-1],Q[1:]): d=(b-a)/max(1e-6,np.linalg.norm(b-a))*w; n=np.array([-d[1],d[0]]); quad(g,W,*[(q[0],y,q[1]) for q in(a-d-n,b+d-n,b+d+n,a-d+n)],mat,.5)
        x+=GLYPH[c][0]*k
RING=lambda x0,x1,y0,y1:(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0)))
def board(S,g,W,x,z,w,h,lite,emblem=True):
    """dark name board with the round government mark, the Korean name and a line of small letters under it"""
    bump(g,W,x-w/2,x+w/2,z-h/2,z+h/2,.22,'blackmetal'); y=-.225; r=h*.33; cx=x-w*.335
    if emblem:
        a=np.linspace(0,np.pi,9); disc=lambda q,m,y:poly(g,W,[(cx+u,z+v) for u,v in q],y,m); c=np.linspace(0,2*np.pi,25)[:-1]; disc(np.c_[np.cos(c),np.sin(c)]*r,'white',y-.01); t=np.radians(-28); R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]); half=r*.90*np.r_[np.c_[-np.cos(a),-np.sin(a)],np.c_[.5+.5*np.cos(a),.5*np.sin(a)][1:],np.c_[-.5+.5*np.cos(a),-.5*np.sin(a)][1:-1]]; disc(half@R,'navy',y-.02); ring_=np.r_[np.c_[np.cos(a*.72+.18),np.sin(a*.72+.18)]*r*.90,(np.c_[np.cos(a*.72+.18),np.sin(a*.72+.18)]*[r*.62,r*.66]+[r*.06,-r*.02])[::-1]]; disc(ring_@R,'orangered',y-.02)
    s='국립고궁박물관'; e=h*.40; x0=cx+r+e*.72
    if lite: quad(g,W,(x0-e*.4,y-.01,z-e*.05),(x0+e*6.0,y-.01,z-e*.05),(x0+e*6.0,y-.01,z+e*.75),(x0-e*.4,y-.01,z+e*.75),'seamgrey'); return
    letters(g,W,s,lambda i:(x0+i*e*.95,z+h*.13,0.),e*.88,y-.01,'white',.15); latin(g,W,'National Palace Museum of Korea',x0-e*.42,x0+e*6.05,z-h*.36,h*.155,'white',y-.01)
M0,M1=2.78,3.20      # moulding between the storeys, level with the entrance floor
def _pavilion(lite,w,d,n,lo,rise,over,base,name,awning,seed):
    S=H.Scene(); g=S.g('b'); a,b=w/2,d/2; top=M1+7.42; r=Roof(-a,a,-b,b,top+.36,over,rise,lift=1.0,reach=10.); roof(S,r,lite,top)
    for i,(p,q) in enumerate(RING(-a,a,-b,b)):
        W,L=side(p,q); k=n[i%2]; c=base.get('frbl'[i])
        if c is not None: basement(S,g,W,L,lo[i],M0,M1,k,lite,**c)
        else: poly(g,W,[(0,lo[i]),(L,lo[i]),(L,M1),(0,M1)],0.,WALL)
        tall(S,g,W,L,k,M1,lite,seed+i,name.get('frbl'[i],((),0,0))[0])
        if 'frbl'[i] in name: _,x,wide=name['frbl'[i]]; board(S,g,W,x,M1+5.28,wide,1.72,lite)
    for i,x0,x1 in awning: W,L=side(*RING(-a,a,-b,b)[i]); quad(g,W,(x0,-.95,M1+6.0),(x1,-.95,M1+6.0),(x1,-.02,M1+6.62),(x0,-.02,M1+6.62),'seamgrey'); quad(g,W,(x0,-.02,M1+6.60),(x1,-.02,M1+6.60),(x1,-.95,M1+5.98),(x0,-.95,M1+5.98),'blackmetal'); bump(g,W,x0,x1,M1+5.90,M1+6.02,.05,'blackmetal',-.93)
    return S if lite else H.libs(S)
def pavilion(w=33.5,d=18.3,n=(11,6),lo=(-1.8,-1.8,-1.8,-1.8),rise=3.9,over=2.4,base=None,name=None,awning=(),seed=1):
    """two-storey pavilion with a hipped roof. n: bays along the front and the sides; lo: foot of the walls, front right back left; base: per side f r b l the windows and doors of the lower storey; name: per side (bays without a relief, middle, width) of a name board"""
    k=dict(w=w,d=d,n=n,lo=lo,rise=rise,over=over,base=base or {},name=name or {},awning=awning,seed=seed); return _pavilion(True,**k),_pavilion(False,**k),[pt('sagoe',-w*.18,-d/2,M1+1.6),pt('claypanel',w*.23,-d/2,M1+3.6),pt('latticewindow',-w*.32,-d/2,M1+5.4),pt('eavestone',w*.36,-d/2-over,M1+7.6)]
def moved(S,x,y):
    """the scene with its origin at (x, y)"""
    for m in S.m.values(): m.v=[np.asarray(v,float)-[x,y,0] for v in m.v]
    S.inst={n:[np.concatenate([[T((-x,-y,0))@w for w in np.asarray(q)]]) for q in Q] for n,Q in S.inst.items()}; return S
def sheet(g,x0,x1,y0,y1,z,mat,up=True):
    V=np.array([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],float); g.add(V if up else V[::-1],[[0,1,2,3]],[V[:,:2] if up else V[::-1,:2]],I[mat],.5)
def column(g,x,y,z0,z1,r,lite,mat=WALL):
    lathe(g,[(r,z0),(r,z1)],10 if lite else 24,I[mat],c=(x,y,0),cap=False)
    if not lite: [lathe(g,[(r+.002,z-.007),(r+.002,z+.007)],24,I['seamgrey'],c=(x,y,0),cap=False) for z in np.arange(z0+1.05,z1-.3,1.05)]
def post_(g,x,y,z,h=1.12,w=.66,lite=False):
    """broad post of the balustrade with a head in two steps"""
    b=lambda e,a,c,m=WALL:box(g,(x,y,z+(a+c)/2),(w+e,w+e,c-a),0,I[m],.5); b(0,-.25,h); lite or b(.09,h,h+.07,TRIM); b(.22,h+.07 if not lite else h,h+.27)
def rail_(S,g,p,q,lite,n=1):
    """round stone rail between two posts on stubs shaped like lotus cups"""
    p,q=np.asarray(p,float),np.asarray(q,float); u=q-p; L=np.linalg.norm(u); u/=L; rod(g,p+[0,0,.88],q+[0,0,.88],.15,WALL,5 if lite else 8); from_=lambda f:p+(q-p)*f; a=np.arctan2(u[1],u[0])
    for i in range(n):
        c=from_((i+.5)/n)
        if lite: box(g,(*c[:2],c[2]+.40),(.34,.26,.80),0,I[WALL],.5,T=None)
        else:
            if 'lotusstub' not in S.lib: m=M(); lathe(m,[(.21,0),(.25,.05),(.25,.17),(.19,.27),(.13,.33),(.13,.38),(.20,.45),(.25,.56),(.25,.68),(.20,.76)],12,I[WALL],smooth=False); S.lib['lotusstub']=('m',m)
            S.put('lotusstub',[T((*c[:2],c[2]),rz=a,s=(.9,.72,1.))])
def stairs(g,x,y0,y1,z,n,rise,run,lite,rng):
    """n steps that go down towards +x from the edge x at height z"""
    for i in range(n):
        zt=z-rise*(i+1); a=x+run*i; b=a+run; k=1 if lite else int(round((y1-y0)/1.08)); o=0 if i%2 or lite else .5; Y=np.r_[y0,[y0+(y1-y0)*(j+o)/k for j in range(0 if o else 1,k)],y1]
        for c,d in zip(Y[:-1],Y[1:]):
            m='plazastone'; r=rng.uniform(.3,.7); e=0 if lite else .004; V=np.array([(a,c+e,zt),(a,d-e,zt),(a,d-e,zt+rise),(a,c+e,zt+rise)]); g.add(V,[[0,1,2,3]],[[(c,0),(d,0),(d,rise),(c,rise)]],I[m],r)
            lite or g.add(np.array([(a+.004,c,zt+rise-.040),(a+.004,d,zt+rise-.040),(a+.004,d,zt+rise-.022),(a+.004,c,zt+rise-.022)]),[[0,1,2,3]],None,I['seamgrey'],.5)
            if zt>.01: V=np.array([(a,c+e,zt),(b,c+e,zt),(b,d-e,zt),(a,d-e,zt)]); g.add(V,[[0,1,2,3]],[[(c,0),(c,run),(d,run),(d,0)]],I[m],r)
def cheek(g,y0,y1,P,lo=-.4,mat=WALL):
    """solid wall under a balustrade; P: (x, height) of its top line"""
    P=np.asarray(P,float); n=len(P); V=lambda y:np.r_[np.c_[P[:,0],np.full(n,y),P[:,1]],np.c_[P[:,0],np.full(n,y),np.full(n,lo)]]; F=[[i,n+i,n+i+1,i+1] for i in range(n-1)]; uv=lambda F:[[(v[0],v[2]) for v in V(0)[f]] for f in F]; g.add(V(y0),F,uv(F),I[mat],.5); F2=[f[::-1] for f in F]; g.add(V(y1),F2,uv(F2),I[mat],.5)
    for (a,za),(b,zb) in zip(P[:-1],P[1:]): Q=np.array([(a,y0,za),(b,y0,zb),(b,y1,zb),(a,y1,za)]); g.add(Q,[[0,1,2,3]],[Q[:,:2]],I[mat],.5)
    for x,z,o in((P[0,0],P[0,1],1),(P[-1,0],P[-1,1],-1)): Q=np.array([(x,y1,lo),(x,y0,lo),(x,y0,z),(x,y1,z)])[::o]; g.add(Q,[[0,1,2,3]],None,I[mat],.5)
def canopy(S,g,x0,x1,y0,y1,z,lite,sign):
    """folded timber canopy: thin fins along the edge, planks between them, crossed beams that rise and dip below; its front looks along +x"""
    W,L=side((x1,y0),(x1,y1)); n=int(round(L/.9)); b=L/n; quad(g,W,(0,.05,z+.72),(L,.05,z+.72),(L,.05,z+1.0),(0,.05,z+1.0),'timber'); quad(g,W,(0,.10,z+1.04),(L,.10,z+1.04),(L,.10,z+1.24),(0,.10,z+1.24),'sheetgrey'); quad(g,W,(0,.10,z+.40),(L,.10,z+.40),(L,.10,z+.70),(0,.10,z+.70),'seamgrey'); sheet(g,x0,x1,y0,y1,z+1.26,'seamgrey'); sheet(g,x0,x1,y0,y1,z+.52,'timber',False)
    for V,l in((side((x0,y0),(x1,y0)),0),(side((x1,y1),(x0,y1)),1)): quad(g,V[0],(0,.02,z+.40),(V[1],.02,z+.40),(V[1],.02,z+1.24),(0,.02,z+1.24),'timber')
    if lite: quad(g,W,(0,.03,z+.10),(L,.03,z+.10),(L,.03,z+.42),(0,.03,z+.42),'roofbrown'); return
    bar_=lambda p,q,w,h,m:(lambda p,q:(lambda d,l:box(g,(0,0,0),(l,w,h),0,I[m],.15,T=frame((p+q)/2,d/l,np.cross((0,0,1.),d/l)/np.linalg.norm(np.cross((0,0,1.),d/l)),np.cross(d/l,np.cross((0,0,1.),d/l)/np.linalg.norm(np.cross((0,0,1.),d/l))))))(q-p,np.linalg.norm(q-p)))(np.asarray(p,float),np.asarray(q,float))
    for zz in(z+.70,z+1.02,z+1.26): bump(g,W,0,L,zz-.02,zz+.02,.03,'roofbrown')
    for i in range(n+1): bump(g,W,b*i-.022,b*i+.022,z+.10,z+1.28,.30,'roofbrown')
    nx=max(2,int(round((x1-x0)/.98))); X=np.linspace(x1-.02,x0,nx+1); hz=lambda i,j:z+(.36 if (i+j)%2 else .06)
    for i in range(n):   # chevrons behind the fins, then rows of crossed beams that fold up and down
        ya,yb=y0+b*i,y0+b*(i+1)
        for j in range(nx+1): bar_((X[j],ya,hz(i,j)+.09),(X[j],yb,hz(i+1,j)+.09),.09,.20,'pine')
        for j in range(nx): (i+j)%2 and bar_((X[j],ya,hz(i,j)+.14),(X[j+1],ya,hz(i,j+1)+.14),.07,.16,'pine'); bar_((X[j],ya if (i+j)%2 else yb,z+.40),(X[j+1],yb if (i+j)%2 else ya,z+.40),.07,.14,'pine')
    for i in range(1,n):
        for j in range(1,nx+1):
            if (i+j)%2==0: box(g,(X[j],y0+b*i,z+.02),(.10,.10,.34),0,I['roofbrown'],.5)
def gabled(S,g,x0,x1,y0,y1,eave,over,rise,verge,top,lite):
    """small gabled tile roof, its ridge along y, with a white verge and a brick panel in each gable"""
    r=Roof(x0,x1,y0-verge+over,y1+verge-over,eave,over,rise,sag=.18,lift=.12,reach=1.2); r.X=r.A-.27; shell(S.g('roof'),r) if lite else tiles(S,r); c=(x0+x1)/2; B=r.B; zs=lambda o:float(r.z(0,0.,abs(o)/B)); O=np.linspace(-B+.02,B-.02,9)
    ym=(y0+y1)/2; z0=zs(0); P=np.array([(c,y0-verge+.15,z0-.06),(c,ym,z0-.12),(c,y1+verge-.15,z0-.06)]); sweep(g,[(-.17,0),(.17,0),(.17,.42),(-.17,.42)],P,I['ridgetile']) if lite else H.ridge_cap(S.g('ridge'),P,.34,.42,'ridgetile'); lite or S.put('mangwa',[frame(P[e]+[0,0,.30],(-s,0,0),(0,-s,0),(0,0,1))@T(s=1.0) for e,s in((0,-1),(2,1))])
    for s,y,yw in((-1,y0-verge,y0),(1,y1+verge,y1)):
        for q in(-1,1):
            o=np.linspace(.25,B-.05,5)*q; Q=np.c_[c+o,np.full(5,y-s*.35),[zs(v)+.02 for v in o]]; sweep(g,[(-.14,0),(.14,0),(.14,.28),(-.14,.28)],Q,I['ridgetile']) if lite else (H.ridge_cap(S.g('ridge'),Q,.28,.28,'ridgetile'),S.put('mangwa',[frame(Q[-1]+[0,0,.18],(0,q,0) if q>0 else (0,q,0),(-q,0,0),(0,0,1))@T(s=.8)]))
        W,L=side((x0,y0),(x1,y0)) if s<0 else side((x1,y1),(x0,y1)); u=np.linspace(0,L,7); H_=np.array([zs(v-L/2)-.16 for v in u]); poly(g,W,[(0,top),(L,top),*zip(u[::-1],H_[::-1])],0.,'white'); k=.62; brickface(g,W,L/2-L*k/2,L/2+L*k/2,top+.10,zs(0)-.62,lite,3,(),-.02,lambda x:top+.10+(zs(0)-.72-top)*(1-abs(x-L/2)/(L*k/2)))
        G=np.array([[(c+v,yy,zs(v)-dz) for v in O] for yy,dz in((y+s*0,.05),(y,.36),(yw,.30))]); [grid(g,G[i:i+2],I['white'],smooth=False,flip=(s<0)) for i in(0,1)]
    for q in(-1,1): x=c+q*B; V=np.array([(x-q*.05,y0-verge,eave-.06),(x-q*.05,y1+verge,eave-.06),(x-q*.05,y1+verge,eave-.34),(x-q*.05,y0-verge,eave-.34)]); g.add(V[::-q],[[0,1,2,3]],None,I['white'],.5); xw=x0 if q<0 else x1; V=np.array([(x-q*.05,y0-verge,eave-.34),(x-q*.05,y1+verge,eave-.34),(xw,y1+verge,top-.02),(xw,y0-verge,top-.02)]); g.add(V[::-q],[[0,1,2,3]],None,I['white'],.5)
def poster(g,W,x0,x1,z0,z1,y,lite):
    """tall exhibition banner: ranges of hills in grey washes over a dark foot with a few lines of text"""
    P=lambda q,m,d:poly(g,W,[(x0+(x1-x0)*u,z0+(z1-z0)*v) for u,v in q],y-d,m); P([(0,0),(1,0),(1,1),(0,1)],'paletile',0.); r=np.random.default_rng(6); u=np.linspace(0,1,13)
    for n,(base,amp,m) in enumerate(((.66,.22,'sheetgrey'),(.49,.16,'seamgrey'),(.34,.08,'slateblue'))): P([(0,0),(1,0),*zip(u[::-1],np.clip(base+amp*(np.sin(u*7+n*2)*.5+r.uniform(-.35,.35,13)),.1,.97))],m,.006*(n+1))
    P([(0,0),(1,0),(1,.27),(0,.27)],'navy',.024)
    if not lite: [bump(g,W,x0+(x1-x0)*a,x0+(x1-x0)*b,z0+(z1-z0)*c,z0+(z1-z0)*(c+d),.01,'white',y-.024) for a,b,c,d in((.14,.86,.20,.026),(.22,.78,.155,.026),(.26,.74,.10,.010),(.30,.70,.075,.010),(.36,.64,.045,.010))]
def lift_tower(S,g,x0,x1,y0,y1,lite,lo=-.4,top=10.5):
    """lift under a small gabled roof: white slabs, a dark brick band, a tall poster over the door in its +x side"""
    for i,(p,q) in enumerate(RING(x0,x1,y0,y1)):
        W,L=side(p,q); dressed(g,W,0,L,lo,5.1,[hole(L/2,lo,1.4,3.0)] if i==1 else (),lite,(1.2,.60),'limewash'); dressed(g,W,0,L,7.4,top,(),lite,(1.2,.60),'limewash'); brickface(g,W,0,L,5.1,7.4,lite,i+3,[(L*.45-.38,L*.45+.38,5.78,6.82)] if i==0 else ())
        if i==1: quad(g,W,(L/2-.7,.14,lo),(L/2+.7,.14,lo),(L/2+.7,.14,3.),(L/2-.7,.14,3.),'steel'); bump(g,W,.2,L+.9,3.55,3.80,1.15,'limewash'); a,b=.55,L-.45; bump(g,W,a,b,4.25,9.9,.16,'blackmetal'); poster(g,W,a+.12,b-.12,4.37,9.78,-.165,lite)
        if i==0 and not lite: S.put(relief(S,1),[W@T((L*.45,0,6.3))])
    gabled(S,g,x0,x1,y0,y1,top+.30,.55,1.75,.60,top,lite)
def sprawl(S,at,lite,seed=3,name='sprawlpine'):
    """old pines that lean and spread low: crooked trunk, long level limbs, flat clouds of needles with gaps between them. [x, y, z, turn, width, height]"""
    from drive import redpine
    R=np.random.default_rng(seed); n=I['pinetuft']
    for k in range(2):
        m=redpine(lite,seed+k,6.); V=np.concatenate(m.v); c=(V.min(0)+V.max(0))/2; e=V.max(0)-V.min(0); on=[a==n for a in m.mat]; m.mat=[I['frond'] if o and R.random()<.45 else a for a,o in zip(m.mat,on)]; m.rnd=[r*.66 if o else r for r,o in zip(m.rnd,on)]
        d=np.array([c[0],c[1],0])*.55; m.v=[v-d*np.clip(v[:,2:]/2.,0,1) for v in m.v]; S.lib[f'{name}{k}']=('m',m)
        q=[p for i,p in enumerate(at) if i%2==k]; q and S.put(f'{name}{k}',[T((x,y,z),rz=np.radians(t),s=(w/max(e[:2]),w/max(e[:2]),h/e[2])) for x,y,z,t,w,h in q])
        if not q: del S.lib[f'{name}{k}']
def spread(S,at,lite,seed=3,dark=.5,name='domepine'):
    """old garden pines trained into one broad dome: [x, y, z, turn, width, height]"""
    from drive import domepine
    m=domepine(lite,seed); R=np.random.default_rng(seed); n=I['pinetuft']; on=[k==n for k in m.mat]; m.mat=[I['frond'] if o and R.random()<dark else k for k,o in zip(m.mat,on)]; m.rnd=[r*.62 if o else r for r,o in zip(m.rnd,on)]; S.lib[name]=('m',m); S.put(name,[T((x,y,z),rz=np.radians(t),s=(w/5.8,w/5.8,h/3.7)) for x,y,z,t,w,h in at])
def _entry(lite):
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(7); Z=M1; Y0,Y1=-6.8,12.8
    # the entrance hall: four round columns, a glass wall set back, the canopy and its name board
    r=Roof(30.2,45.9,-6.1,12.1,7.86,2.0,3.7,ridge=8.0,lift=.55,reach=7.); roof(S,r,lite,7.5); X=43.6; W,L=side((X,-6.1),(X,12.1)); poly(g,W,[(0,Z),(L,Z),(L,Z+2.7),(0,Z+2.7)],0.,'glass'); quad(g,W,(0,-.02,Z+2.7),(L,-.02,Z+2.7),(L,-.02,7.5),(0,-.02,7.5),'blackmetal')
    for x in np.linspace(0,L,15): bump(g,W,x-.035,x+.035,Z,Z+2.7,.07,'blackmetal')
    if not lite: [bump(g,W,x-.02,x+.02,Z+.95,Z+1.35,.12,'steel') for x in(L/2-.12,L/2+.12,L*.22,L*.78)]; [bump(g,W,x,x+1.15,Z,Z+2.3,.06,'sheetgrey') for x in(L*.52,L*.60)]; bump(g,W,1.0,2.5,Z,Z+2.35,.10,'seamgrey')
    lite or [quad(g,W,(x,-.03,Z+a),(x+w,-.03,Z+a),(x+w,-.03,Z+b),(x,-.03,Z+b),m) for x,w,a,b,m in((.5,1.5,.25,2.2,'sheetgrey'),(6.6,.8,.4,2.0,'white'),(11.9,1.5,.3,2.25,'slateblue'),(15.6,1.1,.5,2.0,'seamgrey'))]
    for y in(-6.3,-.1,6.1,12.3): column(g,45.5,y,Z,6.7,.40,lite)
    sheet(g,X,45.9,-6.1,12.1,7.49,SOFFIT,False); [quad(g,side(p,q)[0],(0,0,Z),(side(p,q)[1],0,Z),(side(p,q)[1],0,7.5),(0,0,7.5),WALL) for p,q in(((42.,-6.1),(X,-6.1)),((X,12.1),(42.,12.1)))]
    canopy(S,g,X+.05,47.6,-6.9,12.9,6.15,lite,True); W,L=side((47.6,-6.9),(47.6,12.9)); board(S,g,W@T((0,-.28,0)),L/2,6.92,6.1,1.30,lite)
    # the two links, one roof that runs through under the hall
    link=Roof(35.5,42.,-29.7,27.,7.52,2.0,2.6,lift=.5,reach=6.); roof(S,link,lite,7.16,hide=((28.4,47.6,-7.9,13.9),(24.5,50.,21.9,41.)))
    for (p,q),n,ends in((((42.,12.1),(42.,21.8)),3,(False,False)),(((42.,-16.2),(42.,-6.1)),3,(True,False))): W,L=side(p,q); dressed(g,W,0,L,1.2,Z,(),lite); low(S,g,W,L,n,Z,lite,7.16,ends=ends)
    W,L=side((40.2,-28.8),(40.2,-16.2)); dressed(g,W,0,L,1.2,7.2,[hole(L*(i+.5)/4,Z+.4,1.9,Z+1.9) for i in range(4)],lite); [quad(g,W,(L*(i+.5)/4-.95,.12,Z+.4),(L*(i+.5)/4+.95,.12,Z+.4),(L*(i+.5)/4+.95,.12,Z+1.9),(L*(i+.5)/4-.95,.12,Z+1.9),'dark') if lite else S.put(lattice(S,1.9,1.5),[W@T((L*(i+.5)/4,.03,Z+.4))]) for i in range(4)]
    for y in np.linspace(-28.9,-17.0,4): column(g,41.6,y,1.2,7.1,.44,lite)
    sheet(g,40.2,42.6,-29.7,-16.2,Z-.02,'stone'); sheet(g,40.2,42.,-29.7,-16.2,7.14,SOFFIT,False); quad(g,side((42.6,-29.7),(42.6,-16.2))[0],(0,0,1.),(13.5,0,1.),(13.5,0,Z),(0,0,Z),WALL); quad(g,side((42.,-16.2),(40.2,-16.2))[0],(0,0,Z),(1.8,0,Z),(1.8,0,7.2),(0,0,7.2),WALL)
    W,L=side((33.8,-29.7),(42.6,-29.7)); basement(S,g,W,L,-1.8,M0,M1,3,lite); W,L=side((33.8,-29.7),(42.,-29.7)); low(S,g,W,L,3,Z,lite,7.16)
    for x,o in((35.5,1),): W,L=side((35.5,21.8),(35.5,-29.7)); poly(g,W,[(0,6.),(L,6.),(L,7.16),(0,7.16)],0.,WALL)
    # terrace, three flights of steps, balustrades with broad posts
    e=50.5; T_=[(e,Z,6),(e+.36*6+1.2,Z-.96,7),(e+.36*13+2.8,Z-2.08,7)]; sheet(g,42.,e,-13.4,21.8,Z,'whitesett')
    for x,z,n in T_: stairs(g,x,Y0,Y1,z,n,.16,.36,lite,R)
    quad(g,side((e+.36*19+2.8+.36,Y0),(e+.36*19+2.8+.36,Y1))[0],(0,0,-.5),(Y1-Y0,0,-.5),(Y1-Y0,0,.0),(0,0,.0),TRIM)
    for (x,z,n),(u,_,_) in zip(T_[:-1],T_[1:]): sheet(g,x+.36*(n-1),u,Y0,Y1,z-.16*n,'whitesett')
    P=[(x+q,z+w) for x,z,n in T_ for q,w in((.0,0),(.36*(n-1)+.36,-.16*n))]
    for y0,y1,k in((Y1,Y1+.72,0),(Y0-.72,Y0,2)):
        Q=P[k:]; cheek(g,y0,y1,[(Q[0][0]-(.7 if not k else 0),Q[0][1]+.12),*[(x,z+.12) for x,z in Q[1:]],(P[-1][0]+.5,.12)]); y=(y0+y1)/2; A=[(x+(.35 if i%2 else -.05),y,z+.12) for i,(x,z) in enumerate(P)][k:]
        for i,(x,_,z) in enumerate(A): post_(g,x,y,z,lite=lite)
        for i,(p,q) in enumerate(zip(A[:-1],A[1:])): rail_(S,g,p,q,lite,2 if (i%2)==0 else 1)
    A=[(e-.36,y,Z) for y in(13.2,17.3,21.4)]; [post_(g,*p,lite=lite) for p in A[1:]]; [rail_(S,g,p,q,lite,3) for p,q in zip(A[:-1],A[1:])]; W,L=side((e,Y1),(e,21.8)); dressed(g,W,0,L,-.4,Z,(),lite)
    if not lite:
        for y in(Y1-.32,Y0+.32):
            Q=[np.array([x,y,z+.02]) for x,z in P]; [rod(g,p+[0,0,h],q+[0,0,h],.024,'steel',5) for p,q in zip(Q[:-1],Q[1:]) for h in(.45,.88)]; [rod(g,p+(q-p)*s,p+(q-p)*s+[0,0,.88],.022,'steel',5) for i,(p,q) in enumerate(zip(Q[:-1],Q[1:])) for s in((0,.5) if i%2==0 else (0,))]
    # sign wall and planter beside the upper flight, a ramp that turns once below the link
    s=51.; b0,b1=-13.4,-7.1; W,L=side((s,b0),(s,b1)); dressed(g,W,0,L,-.4,4.75,(),lite,(1.5,.62)); W2,L2=side((s,b1),(44.2,b1)); V=[(0,-.4),(L2,-.4),(L2,4.2),(3.4,4.2),(0,4.75)]; poly(g,W2,V,0.,WALL); [poly(g,side(p,q)[0],[(0,Z-.6),(side(p,q)[1],Z-.6),(side(p,q)[1],4.6),(0,4.6)],0.,WALL) for p,q in(((44.2,b1),(44.2,b0)),((44.2,b0),(s,b0)))]; sheet(g,44.2,s-.3,b0,b1,4.45,'duff'); sheet(g,s-.32,s,b0,b1,4.75,TRIM)
    if lite: quad(g,W,(1.6,-.01,3.75),(4.6,-.01,3.75),(4.6,-.01,4.3),(1.6,-.01,4.3),'bronze')
    else:
        lathe_=M(); lathe(lathe_,[(.30,0),(.30,.05)],20,I['goldleaf'],cap=True); g.merge(lathe_,W@frame((1.25,0,4.05),(1,0,0),(0,0,1),(0,-1,0))); letters(g,W,'국립고궁박물관',lambda i:(1.95+i*.40,4.16,0.),.36,-.04,'goldleaf',.13); latin(g,W,'NATIONAL PALACE MUSEUM OF KOREA',1.76,4.56,3.79,.115,'goldleaf',-.04)
    lane=lambda xa,xb,y0,y1,za,zb:(lambda V:g.add(V,[[0,1,2,3]],[V[:,:2]],I['whitesett'],.5))(np.array([(xa,y0,za),(xb,y0,zb),(xb,y1,zb),(xa,y1,za)])); E=61.4; lane(53.4,E,-9.95,-7.5,.66,.06); lane(51.,53.4,-12.75,-7.5,.66,.66); lane(53.4,59.2,-12.75,-10.25,.66,1.14); lane(59.2,E,-15.7,-10.25,1.14,1.14); lane(44.,59.2,-15.7,-13.05,2.95,1.14); lane(42.,44.2,-15.7,b0,2.95,2.95); lane(42.,44.2,b0,-13.3,Z,Z)
    top=lambda y,P,lo=-.5,w=.30:(cheek(g,y-w/2,y+w/2,P,lo),[g.add(np.array([(a,y-w/2-.05,za),(b,y-w/2-.05,zb),(b,y+w/2+.05,zb),(a,y+w/2+.05,za)])+[0,0,.012],[[0,1,2,3]],None,I[TRIM],.5) for (a,za),(b,zb) in zip(P[:-1],P[1:])]); top(-10.1,[(53.4,1.62),(59.2,2.06),(E,2.06)]); top(-12.9,[(51.,3.02),(59.2,2.04)]); top(-15.85,[(42.,3.85),(44.,3.85),(59.2,2.06),(E,2.06)])
    for y0,y1 in((-10.25,-9.95),(-15.99,-10.0)): W,L=side((E+.01,y0),(E+.01,y1)); poly(g,W,[(0,-.5),(L,-.5),(L,2.06),(0,2.06)],0.,WALL)
    W,L=side((E-.28,-10.25),(E-.28,-15.7)); poly(g,W,[(0,1.1),(L,1.1),(L,2.06),(0,2.06)],0.,WALL); sheet(g,E-.28,E,-15.7,-10.25,2.06,TRIM); W,L=side((s,b1),(s,b0)); poly(g,side((s+.01,-13.4),(s+.01,-7.1))[0],[(0,-.5),(L,-.5),(L,.7),(0,.7)],0.,WALL)
    lite or [rod(g,(E-.3,y,.90),(53.6,y,1.5),.026,'steel',5) for y in(-9.86,)]
    sprawl(S,[[47.5,-10.4,4.35,40,10.8,4.3]],lite,4,'gatepine'); lift_tower(S,g,48.,52.6,15.2,20.,lite); sheet(g,46.,48.,16.4,18.8,Z+.01,'whitesett'); return moved(S if lite else H.libs(S),46.,0.)
def entry():
    """the way in: steps in three flights, sign wall, ramp, lift, and the hall behind the timber canopy with the links on both sides"""
    return _entry(True),_entry(False),[pt('timbercanopy',1.6,-3.6,6.4,(1,0,0)),pt('nameboard',2.,3.,7.6,(1,0,0)),pt('widesteps',8.,3.,2.0,(1,0,0)),pt('lotusrail',7.,13.2,2.6,(1,0,0)),pt('lifttower',6.6,17.6,8.,(1,0,0))]
def _wings(lite):
    S=H.Scene(); g=S.g('b'); Z=M1; lo=-2.8; top=7.16; over=2.0
    rf=lambda *b,**k:Roof(*b,top+.36,over,3.0,lift=.6,reach=6.,**k); W_,N_,S_=rf(-48.,-35.,-34.,34.4,ridge=29.25),rf(-46.7,24.,24.5,34.4,west=-41.1),rf(-46.5,.5,-34.,-24.,west=-41.1)   # the ridges of the two side wings meet that of the back wing, whose ends fall as steeply as the wings
    W_.cut={0:(-30.,30.),1:(-.42,W_.B),3:(-W_.B,.42)}; outer=lambda P:(P[:,0]>-41.15)&((P[:,1]>29.4)|(P[:,1]<-29.)); roof(S,W_,lite,top,(lambda P:(P[:,0]>-41.15)&(N_.covers(P)|S_.covers(P)),),bare=(0,3)); [roof(S,r,lite,top,(lambda P:W_.covers(P)&~outer(P),),(3,),bare=(2,3)) for r in(N_,S_)]
    if not lite:    # gutter tiles in the two valleys over the court
        for y0,y1,r in((29.45,22.5,N_),(-29.,-22.,S_)): t=np.linspace(0,1,8); x,y=-41.5+8.5*t,y0+(y1-y0)*t; n=np.array([y0-y1,8.5])/np.hypot(8.5,y0-y1); z=np.array([float(W_.z(0,0.,v)) for v in t]); c=np.linspace(-1,1,5); grid(S.g('roof'),np.stack([x[:,None]+c*n[0]*.34,y[:,None]+c*n[1]*.34,z[:,None]+.05+.12*c*c],2),I['tilec'],uv=np.stack([np.broadcast_to((t*11/.125)[:,None],(8,5)),np.broadcast_to(c*.5+.5,(8,5))],2),flip=y0<0)
    for p,q,n,win in(((-43.,-34.),(.5,-34.),14,range(1,13)),((-35.,24.5),(-35.,-24.),0,()),((24.,34.4),(-48.,34.4),23,range(1,22,2)),((-48.,34.4),(-48.,-34.),22,range(1,21,2)),((24.,24.5),(24.,34.4),3,()),((-48.,-34.),(-43.,-34.),2,()),((-35.,24.5),(24.,24.5),0,()),((.5,-24.),(-35.,-24.),0,())):
        W,L=side(p,q)
        if n: basement(S,g,W,L,lo,M0,M1,n,lite,win); low(S,g,W,L,n,Z,lite,top)
        else: poly(g,W,[(0,2.),(L,2.),(L,top),(0,top)],0.,WALL)
    # the tall hall in the middle on its flat roofs
    f=6.9; [sheet(g,*q,f,SOFFIT) for q in((-35.,-27.5,-24.,24.5),(9.5,35.5,-24.,24.5),(-27.5,9.5,-24.,-21.),(-27.5,9.5,18.5,24.5))]; x0,x1,y0,y1=-27.5,9.5,-21.,18.5; roof(S,Roof(x0,x1,y0,y1,10.5,2.5,7.0,lift=1.1,reach=11.),lite,10.1)
    for p,q in RING(x0,x1,y0,y1):
        W,L=side(p,q); n=12; b=L/n; dressed(g,W,0,L,f,10.1,(),lite,(1.5,.66)); [bump(g,W,np.clip(b*i,.25,L-.25)-.25,np.clip(b*i,.25,L-.25)+.25,f,9.5,.10,WALL) for i in range(n+1)]; bump(g,W,0,L,9.5,9.75,.14,TRIM)
    for x,y,w,d in((24.,-13.,5.,5.),(24.,8.,7.,4.)): box(g,(x,y,f+.45),(w,d,.9),0,I[SOFFIT],.5); box(g,(x,y,f+.95),(w-.5,d-.5,.12),0,I['glass'],.5)
    return S if lite else H.libs(S)
def wings():
    """lower wings round the back of the museum and the tall hall that rises from their flat roofs"""
    return _wings(True),_wings(False),[]
def chimney(S,g,x,y,z,w=1.7,h=3.6,lite=False):
    """square chimney of dark bricks in white joints, two tiled caps and a small red opening"""
    box(g,(x,y,z+.1),(w+.06,w+.06,.9),0,I[WALL],.5); a=w/2; z0,z1,z2=z+.55,z+h*.64,z+h*.92; cap=lambda zz,e:([box(g,(x,y,zz-.06*i),(w+e-.14*i,w+e-.14*i,.07),0,I['ridgetile'],.5) for i in range(2)],lite or [box(g,(x+u*(1 if k<2 else 0)+(0 if k<2 else (1 if k==2 else -1)*(a+.12)),y+u*(0 if k<2 else 1)+((1 if k==0 else -1)*(a+.12) if k<2 else 0),zz-.09),(.10,.10,.12),0,I['tile'],.5) for k in range(4) for u in np.linspace(-a,a,9)],lathe(g,[((a+e/2+.02)*2**.5,zz+.035),((a*.5)*2**.5,zz+.16),(0,zz+.18)],4,I['ridgetile'],c=(x,y,0),smooth=False,rot=np.pi/4))
    for i,(p,q) in enumerate(RING(x-a,x+a,y-a,y+a)):
        W,L=side(p,q); t=[(L/2-.17,L/2+.17,z1+.50,z1+.84)]; brickface(g,W,0,L,z0,z1,lite,i+2); brickface(g,W,0,L,z1+.12,z2,lite,i+7,t); [bump(g,W,0,L,c,c+.035,.015,'claytile') for c in(z0,z1-.16,z1+.18)]; bump(g,W,L/2-.17,L/2+.17,z1+.50,z1+.84,.02,'claytile'); quad(g,W,(L/2-.09,-.03,z1+.57),(L/2+.09,-.03,z1+.57),(L/2+.09,-.03,z1+.77),(L/2-.09,-.03,z1+.77),'dark')
    cap(z1+.06,.34); cap(z2+.06,.40)
def slats(g,x0,x1,y0,y1,z0,z1,lite):
    """shed clad in red-brown boards"""
    for p,q in RING(x0,x1,y0,y1):
        W,L=side(p,q); quad(g,W,(0,.03,z0),(L,.03,z0),(L,.03,z1),(0,.03,z1),'roofbrown'); n=int((z1-z0)/.13); lite or [bump(g,W,0,L,z0+(z1-z0)*i/n+.012,z0+(z1-z0)*(i+1)/n-.012,.03,'maroon') for i in range(n)]
    sheet(g,x0-.1,x1+.1,y0-.1,y1+.1,z1+.02,'roofbrown')
def cornel(lite,seed=2,h=3.2):
    """small garden tree with many stems from the foot and thin twigs of young leaves"""
    from drive import fan
    m=M(); R=np.random.default_rng(seed); n=7
    for i in range(n):
        a=i*2.399+R.normal()*.2; o=np.array([np.cos(a),np.sin(a),0]); l=h*R.uniform(.75,1.); P=np.array([o*(.05+.40*h*t**1.4*R.uniform(.8,1.))+[0,0,l*t**.85] for t in np.linspace(0,1,3 if lite else 5)]); [rod(m,p,q,.045*(1-.17*j*(5/len(P))),'bogwood',3 if lite else 5) for j,(p,q) in enumerate(zip(P[:-1],P[1:]))]
        for k in range(5 if lite else 16):
            t=R.uniform(.35,1.); b=np.array([np.interp(t,np.linspace(0,1,len(P)),P[:,j]) for j in range(3)]); u=o*R.uniform(-.2,1.)+R.normal(size=3)*[.6,.6,.35]+[0,0,.55]; u/=np.linalg.norm(u); e=b+u*h*R.uniform(.10,.24); lite or rod(m,b,e,.010,'bogwood',3)
            for v in np.linspace(.25,1.,2 if lite else 7): fan(m,b+(e-b)*v,u,.30 if lite else .085,R,'sprig',.6)
    return m
def _garden(lite,pines,low):
    """lawn on a low bank before the south front with a brick chimney, board sheds, a stair beside it and a terrace with a balustrade"""
    S=H.Scene(); g=S.g('b'); H_=lambda x,y:low-.5+(np.clip((x-5.)/.6,0,1)*.0+1.)*(1.62*np.clip((y+59.6)/7.5,0,1)**.8+.16*np.sin(x*.21+1.)*np.clip((y+58)/5,0,1))*np.clip((64-x)/17,0,1)**.7+.05*np.sin(x*.9+y*.7)
    X,Y=np.linspace(5.,64.,40),np.linspace(-59.6,-43.,13); P=np.array([[(x,y,float(H_(x,y))) for y in Y] for x in X]); grid(g,P,I['lawn'],uv=P[...,:2])
    for (p,q,t0) in(((5.,-59.),(5.,-43.),0),): W,L=side(q,p); u=np.linspace(0,L,12); poly(g,W,[(0,-2.2),(L,-2.2),*[(v,float(H_(5.,-43.-v))+.28) for v in u[::-1]]],0.,WALL); W,L=side((5.3,-59.),(5.3,-43.)); poly(g,W,[(0,-2.2),(L,-2.2),*[(v,float(H_(5.,-59.+v))+.28) for v in u[::-1]]],0.,WALL); [g.add([(5.,a,za),(5.3,a,za),(5.3,b,zb),(5.,b,zb)],[[0,1,2,3]],None,I[TRIM],.5) for a,b,za,zb in [(-43.-u[i+1],-43.-u[i],float(H_(5.,-43.-u[i+1]))+.28,float(H_(5.,-43.-u[i]))+.28) for i in range(11)]]
    chimney(S,g,20.,-54.6,float(H_(20.,-54.6))-.1,lite=lite); slats(g,8.6,15.2,-46.6,-44.2,-.6,2.15,lite); slats(g,30.,32.6,-45.8,-43.9,-.6,2.35,lite); slats(g,32.9,34.4,-45.6,-43.9,-.6,2.2,lite)
    # bank with clipped pines between the ramp and the plaza, held by a low wall along the path
    B=lambda x,y:np.interp(x,[42.,46.,58.,65.,67.],[2.45,2.3,1.1,.28,-.35])+.10*np.sin(x*.8+y*.6)+.08*np.sin(y*1.1); X,Y=np.r_[np.linspace(33.9,64.,14),65.5,67.],np.linspace(-43.6,-15.9,13); Q=np.array([[(x,y,min(float(B(x,y)),2.3 if x<42.7 else 9)) for y in Y] for x in X]); grid(g,Q,I['lawn'],uv=Q[...,:2])
    W,L=side((34.,-43.75),(66.6,-43.75)); u=np.linspace(0,L,9); q=[(v,max(.05,float(B(34+v,-43.7))*.62+.25)) for v in u]; poly(g,W,[(0,-1.8),(L,-1.8),*q[::-1]],0.,WALL); [g.add([(34+a,-43.75,za),(34+b,-43.75,zb),(34+b,-43.45,zb),(34+a,-43.45,za)],[[0,1,2,3]],None,I[TRIM],.5) for (a,za),(b,zb) in zip(q[:-1],q[1:])]
    sprawl(S,[list(p) for p in pines]+[[x,y,float(B(x,y))-.15,t,w,h] for x,y,t,w,h in((47.5,-19.5,10,4.4,2.1),(52.3,-19.,80,4.8,2.3),(57.2,-19.4,150,4.2,2.0),(61.6,-20.6,30,3.8,1.9),(49.5,-25.,60,5.,2.5),(55.6,-26.,120,4.6,2.2),(61.,-29.,200,4.4,2.3),(53.,-34.,20,5.,2.6),(60.,-38.,90,4.6,2.2))],lite,8)
    spread(S,[[x,y,float(B(x,y))-.10,i*47,1.7+.5*(i*7%5)/5,1.0+.3*(i*3%4)/4] for i,(x,y) in enumerate([(43.6+1.6*k,-16.9-.35*(k%2)) for k in range(12)]+[(65.2-.35*(k%3),-27.-1.7*k) for k in range(9)]+[(36.+1.9*k,-42.4+.3*(k%2)) for k in range(6)])],True,5,name='hedgepine')
    S.lib['cornel']=('m',cornel(lite)); S.put('cornel',[T((x,y,z),rz=i*1.7,s=(k,k,k)) for i,(x,y,z,k) in enumerate([(14.8,-50.5,float(H_(14.8,-50.5)),1.25),(18.6,-48.4,float(H_(18.6,-48.4)),1.3),(24.6,-49.2,float(H_(24.6,-49.2)),1.1),(27.6,-50.4,float(H_(27.6,-50.4)),1.05),(36.5,-47.,float(H_(36.5,-47.)),1.2),(46.,-40.5,float(B(46.,-40.5)),1.3),(39.,-36.,float(B(39.,-36.)),1.2)])])
    # timber stair in two flights from the lawn to the court, red-brown rails on its open sides
    zc=low-.85; zl=zc+.95; zd=.02; M_='maroon'; flight=lambda xa,xb,za,zb,y0,y1,n=5:[box(g,(xa+(xb-xa)*(i+.5)/n,(y0+y1)/2,za+(zb-za)*(i+1)/n-.04),(abs(xb-xa)/n+.04,y1-y0,.07),0,I['bark'],.5) for i in range(n)]
    def rails(P,ends=(1,1)):
        P=np.asarray(P,float)
        for p,q in zip(P[:-1],P[1:]):
            n=max(1,int(round(np.linalg.norm(q-p)/1.25))); [box(g,(*(p+(q-p)*i/n)[:2],(p+(q-p)*i/n)[2]+.40),(.14,.14,1.5),0,I['roofbrown'],.5) for i in range(n+1)]; [rod(g,p+[0,0,h],q+[0,0,h],.045 if h<1 else .065,M_,4) for h in((.5,1.08) if lite else (.28,.55,.82,1.10))]
    deck=lambda x0,x1,y0,y1,z:box(g,((x0+x1)/2,(y0+y1)/2,z-.05),(x1-x0,y1-y0,.10),0,I['bark'],.5)
    deck(5.3,8.4,-46.9,-44.7,zd); flight(5.3,3.1,zd,zl,-46.9,-44.7); deck(1.3,3.1,-49.3,-44.7,zl); flight(3.1,5.,zl,zc,-49.3,-47.1)
    rails([(8.4,-46.95,zd),(5.3,-46.95,zd),(3.1,-46.95,zl)]); rails([(5.3,-44.65,zd),(3.1,-44.65,zl),(1.3,-44.65,zl),(1.3,-49.35,zl),(3.1,-49.35,zl),(5.,-49.35,zc)]); poly(g,side((1.2,-47.),(5.,-47.))[0],[(0,-2.6),(3.8,-2.6),(3.8,zl-.1),(0,zl-.1)],0.,WALL)
    # terrace before the lower storey, kept by a stone balustrade
    zt=low+.05; sheet(g,-26.,.6,-42.6,-34.,zt,'whitesett'); W,L=side((-26.,-42.6),(.6,-42.6)); dressed(g,W,0,L,-2.6,zt,(),lite); W,L=side((-26.,-34.),(-26.,-42.6)); dressed(g,W,0,L,-2.6,zt,(),lite); A=[np.array([x,-42.3,zt]) for x in np.linspace(-25.7,.1,7)]; [post_(g,*p,h=.92,w=.42,lite=lite) for p in A]; [rail_(S,g,p-[0,0,.05],q-[0,0,.05],lite,5) for p,q in zip(A[:-1],A[1:])]; B_=[np.array([-25.7,y,zt]) for y in(-42.3,-38.4,-34.4)]; [post_(g,*p,h=.92,w=.42,lite=lite) for p in B_[1:]]; [rail_(S,g,p-[0,0,.05],q-[0,0,.05],lite,5) for p,q in zip(B_[:-1],B_[1:])]
    return S if lite else H.libs(S)
def garden(pines=(),low=-1.0):
    """the south garden. pines: [x, y, z, turn, width, height]; low: height of the path below it"""
    return _garden(True,pines,low),_garden(False,pines,low),[pt('chimney',20.,-55.5,2.4)]
MAKE=dict(stonepavilion=pavilion,museumentry=entry,museumwings=wings,museumgarden=garden)
