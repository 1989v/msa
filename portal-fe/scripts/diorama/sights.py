"""Sights that no shared builder covers: an observatory, long bridges, spiral towers, cable cars, burial mounds, sea rocks.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from kit import *
from parts import I
UP=np.array([0,0,1.])
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
def rod(g,a,b,r,mat='steel',n=5):
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d)
    if L<1e-3: return
    z=d/L; x=np.cross(z,UP if abs(z[2])<.9 else (1.,0,0)); x/=np.linalg.norm(x); m=M(); lathe(m,[(r,0),(r,L)],n,I[mat],cap=False); g.merge(m,frame(a,x,np.cross(z,x),z))
def face(g,P_,mat,to=UP,uv=None,smooth=False,rnd=None):
    """grid turned to face the given direction, one for the whole sheet or one for each cell"""
    P_=np.asarray(P_,float); n=np.cross(P_[1:,:-1]-P_[:-1,:-1],P_[:-1,1:]-P_[:-1,:-1]); grid(g,P_,I[mat],uv=uv,smooth=smooth,rnd=rnd,flip=bool((n*np.asarray(to,float)).sum()>0))
def away(P_,c): return np.asarray(P_,float)[:-1,:-1]-np.asarray(c,float)
def run(p,step):
    """evenly spaced points on a path with the unit direction and the unit left normal at each"""
    p=np.asarray(p,float); p=np.c_[p,np.zeros(len(p))] if p.shape[1]==2 else p; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]; s=np.linspace(0,L[-1],max(2,int(round(L[-1]/step))+1)); C=np.stack([np.interp(s,L,p[:,i]) for i in range(3)],1); d=np.gradient(C,axis=0)*[1,1,0]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; return s,C,d,np.c_[-d[:,1],d[:,0],0*s]
def slab(g,C,N,w,t,top,side=None):
    """walkway or roadway of thickness t along the centre line C"""
    a,b=C+N*w/2,C-N*w/2; dn=np.array([0,0,t]); side=side or top; face(g,np.stack([a,b],1),top); face(g,np.stack([a-dn,b-dn],1),side,-UP); face(g,np.stack([a,a-dn],1),side,N[:-1,None]); face(g,np.stack([b,b-dn],1),side,-N[:-1,None])
def parapet(g,E,h=1.1,mat='steel',step=1,bars=(1.,),r=.05,n=4):
    """posts and bars along the edge line E"""
    [rod(g,p,p+UP*h,r*1.15,mat,n) for p in E[::step]]; [rod(g,a+UP*h*k,b+UP*h*k,r,mat,n) for k in bars for a,b in zip(E[:-1],E[1:])]
def mast(g,x,y,z0,z1,w,mat='steel',n=None,top=.55):
    """lattice pylon on four legs"""
    n=n or max(2,int((z1-z0)/(w*1.3))); Z=np.linspace(z0,z1,n+1); q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*w/2; K=[np.c_[q*(1-(1-top)*(z-z0)/(z1-z0))+[x,y],np.full(4,z)] for z in Z]
    for a,b in zip(K[:-1],K[1:]):
        for i in range(4): j=(i+1)%4; rod(g,a[i],b[i],w*.045,mat,4); rod(g,b[i],b[j],w*.028,mat,4); rod(g,a[i],b[j],w*.024,mat,3)

# Gyeongju
def cheomseongdae():
    """observatory of 27 rings of dressed granite, 9.17 m high in all: 4.93 m across at the foot, 2.85 m under the well-shaped frame, on a square base. The window faces -Y"""
    F,N=H.Scene(),H.Scene(); r=np.random.default_rng(31); n=27; z0,h=.475,8.08; Z=np.r_[0,np.cumsum(1+r.uniform(-.09,.09,n))]; Z=Z/Z[-1]*h+z0
    R=lambda z:np.interp((z-z0)/h,[0,.08,.17,.29,.41,.50,.60,.69,.81,.90,1],[2.465,2.45,2.40,2.22,2.00,1.84,1.65,1.51,1.43,1.41,1.425]); W0,W1=12,15; jamb=.74
    two=((F,False),(N,True)); one=lambda:(np.array([r.integers(-60,60)+.5,r.integers(-60,60)+.5])*[1.15,.48])
    def stone(S,fine,t0,t1,za,zb,q,uv,out=0.,k=None):
        """one block of a ring: a dressed face that swells a little and rolls off into the joints"""
        w=np.r_[0,.05,.30,.70,.95,1] if fine else np.array([0,.5,1]); v=np.r_[0,.13,.5,.87,1] if fine else np.array([0,1]); T_=t0+(t1-t0)*w; P_=np.empty((len(v),len(w),3)); e=lambda x:np.clip(np.minimum(x,1-x)/.05,0,1)**.5; e2=lambda x:np.clip(np.minimum(x,1-x)/.13,0,1)**.5
        for i,y in enumerate(v):
            zz=za+(zb-za)*y; b_=np.minimum(e(w),e2(np.full(len(w),y))) if fine else np.ones(len(w)); rr=R((za+zb)/2)+out-.052*(1-b_)+(k[i] if fine else 0); P_[i]=np.c_[np.cos(T_)*rr,np.sin(T_)*rr,np.full(len(w),zz)]
        g=S.g('b'); U_=np.broadcast_to(uv,(*P_.shape[:2],2)); face(g,P_,'ashlar',away(P_,(0,0,(za+zb)/2)),uv=U_,smooth=fine,rnd=q)
        c=np.array([1,1,0.]); 
        for i,s_ in((-1,1),(0,-1)): Q=np.stack([P_[i],P_[i]*[.80,.80,1]]); face(g,Q,'ashlar',UP*s_,uv=np.broadcast_to(uv,(2,len(w),2)),rnd=q)
        if fine:
            for j,s_ in((0,-1),(-1,1)): Q=np.stack([P_[:,j],P_[:,j]*[.84,.84,1]]); face(g,Q,'ashlar',np.array([-np.sin(T_[j]),np.cos(T_[j]),0])*s_,uv=np.broadcast_to(uv,(2,len(v),2)),rnd=q)
    for k in range(n):
        za,zb=Z[k]+.007,Z[k+1]-.007; rm=R((za+zb)/2); m=16 if k<8 else 15 if k<12 else 14 if k<18 else 12 if k<23 else 15; win=W0<=k<W1
        if win: a=np.arcsin(jamb/rm); lo,hi=-np.pi/2+a,1.5*np.pi-a; m-=2
        elif k==W1: a=np.arcsin(.72/rm); lo,hi=-np.pi/2-a,1.5*np.pi-a
        else: lo=r.uniform(0,2*np.pi); hi=lo+2*np.pi
        w=r.uniform(.72,1.30,m); w=w/w.sum(); 
        if k==W1: w=np.r_[2*a/(2*np.pi),w[1:]/w[1:].sum()*(1-2*a/(2*np.pi))]
        t=lo+(hi-lo)*np.r_[0,np.cumsum(w)]
        for i in range(m):
            q=r.uniform(.1,.9); uv=one(); out=r.normal(0,.013); kk=r.normal(0,.006,5); g_=.008/rm; dz=r.uniform(-.004,.004)
            for S,fine in two: stone(S,fine,t[i]+g_,t[i+1]-g_,za+dz,zb+dz,q,uv,out,kk)
    for S,fine in two:
        g=S.g('b'); lathe(g,[(2.36,z0),(2.34,1.8),(2.08,2.9),(1.72,4.2),(1.55,Z[W0])],20,I['dark'],cap=True); lathe(g,[(1.44,Z[W1]),(1.36,6.6),(1.28,z0+h-.1)],20,I['dark'],cap=False); a=np.linspace(-np.pi/2+.42,1.5*np.pi-.42,24); P_=np.array([np.c_[np.cos(a)*(R(z)-.12),np.sin(a)*(R(z)-.12),np.full(24,z)] for z in(Z[W0],Z[W1])]); face(g,P_,'dark',away(P_,(0,0,5))); box(g,(0,.25,(Z[W0]+Z[W1])/2),(2.2,1.9,Z[W1]-Z[W0]+.02),0,I['dark'])
    def cut(c,s,rz=0,bev=.035,ry=0.):
        q=r.uniform(.15,.85); u=one()
        for S,fine in two:
            m=M(); box(m,c if rz==0 else (0,0,0),s,bev if fine else 0,I['ashlar'],q,T=None if rz==0 else T(c,rz=rz)); m.uv=[np.broadcast_to(u,(len(f),2)) for f in m.f]; S.g('b').merge(m)
    # window frame: one tall stone each side, a wide sill and lintel belong to the rings
    y=-R((Z[W0]+Z[W1])/2); [cut((x*.605,y+.31,(Z[W0]+Z[W1])/2),(.25,.52,Z[W1]-Z[W0]-.012)) for x in(-1,1)]
    # ends of the two pairs of long stones that tie the inside
    for k,s in((18,1),(18,-1),(19,1),(19,-1)): z=(Z[k]+Z[k+1])/2; yy=(.72 if k==18 else -.72); [cut((s*(np.sqrt(R(z)**2-yy**2)+.06),yy,z),(.42,.30,.27))]
    # square base, two courses
    for s_,za,zb,k in((5.36,-.35,.085,5),(5.18,.085,z0,4)):
        for e in range(4):
            w=np.r_[0,np.cumsum(r.uniform(.6,1.5,k))]; w=w/w[-1]*(s_-.75); 
            for i in range(k): u=-s_/2+(w[i]+w[i+1])/2; c=T(rz=e*np.pi/2)@[u,-s_/2+.375,(za+zb)/2,1]; cut(tuple(c[:3]),(w[i+1]-w[i]-.014,.75,zb-za-.006),rz=e*np.pi/2 or 1e-6)
    for S,_ in two: box(S.g('b'),(0,0,.2),(3.9,3.9,.53),0,I['ashlar'])
    # frame in the shape of the letter for well, two layers whose ends cross
    for i,z in enumerate((z0+h+.155,z0+h+.465)):
        for s in(-1,1):
            c=(0,s*1.22,z) if i==0 else (s*1.22,0,z); d=(3.06,.33,.305) if i==0 else (.33,3.06,.305); cut(c,d); c2=(s*1.22,0,z) if i==0 else (0,s*1.22,z); d2=(.33,2.09,.30) if i==0 else (2.09,.33,.30); cut(c2,d2)
            for e in(-1,1): cut((s*1.22,e*1.455,z) if i==0 else (e*1.455,s*1.22,z),(.31,.13,.27) if i==0 else (.13,.31,.27))
    return F,N,[pt('gidan',2.0,-2.68,.3),pt('namchang',0,y-.1,(Z[W0]+Z[W1])/2),pt('jeongjaseok',.9,-1.5,z0+h+.3)]
def paling(ring,h=.95,step=.19,mat='bark',post=2.2):
    """low fence of pointed pales on a kerb, along a line"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); s,C,d,n=run(q,post); m=M(); box(m,(0,0,h*.46),(.075,.028,h*.92),0,I[mat]); extrude(m,np.array([(-.0375,h*.92),(.0375,h*.92),(0,h)]),.028,I[mat]); S.lib['pale']=('m',m)
    for a,b in zip(C[:-1],C[1:]):
        t=(b-a)[:2]; L=np.linalg.norm(t); rz=np.arctan2(t[1],t[0]); c=(a+b)/2; [box(g,(0,0,0),(L+.02,.05,.07),0,I[mat],T=T((c[0],c[1],z),rz=rz)) for z in(h*.26,h*.72)]; box(g,(0,0,0),(L+.05,.30,.36),0,I['stone'],T=T((c[0],c[1],-.08),rz=rz)); box(g,(0,0,0),(.11,.11,h+.1),0,I[mat],T=T((a[0],a[1],(h+.1)/2),rz=rz)); k=max(1,int(L/step)); S.put('pale',[T((a[0]+t[0]*(i+.5)/k,a[1]+t[1]*(i+.5)/k,.06),rz=rz) for i in range(k)])
    return S,None,[]
def upturn(g,at,way,h=1.3,mat='ridgetile'):
    """ridge-end tile of the Silla kind: a tall fin whose head curls back over the ridge. way points along the ridge, inwards"""
    k=h/1.32; p=np.array([(.44,-.12),(.36,.34),(.33,.72),(.42,.98),(.62,1.14),(.60,1.27),(.38,1.32),(.10,1.24),(-.08,1.02),(-.16,.66),(-.15,.30),(-.10,-.12)])*k; w=np.asarray(way,float); w=w/np.linalg.norm(w); extrude(g,p,.30*k,I[mat],T=frame(at,w,np.cross(UP,w),UP))
    c=np.array([(-.17,.0),(-.21,.36),(-.22,.70),(-.13,1.06),(.08,1.30),(.0,1.0),(-.10,.68),(-.09,.32),(-.06,.0)])*k; extrude(g,c,.42*k,I[mat],T=frame(at,w,np.cross(UP,w),UP))
def fret(g,W,x0,x1,o,z0,z1,mat='copper',unit=.92,t=.055):
    """railing panel of key-shaped bars, each unit turned round against the last"""
    n=max(1,int(round((x1-x0)/unit))); u=(x1-x0)/n; H_=z1-z0; b=lambda a,c,p,q:box(g,((a+c)/2,-o,(p+q)/2),(abs(c-a)+t,t,abs(q-p)+t),0,I[mat],T=W)
    for i in range(n):
        x=x0+u*i; f=(lambda z:z) if i%2 else (lambda z:H_-z); q=lambda k,z:(x+u*k,z0+f(H_*z)); 
        for (a,p),(c,r) in((q(0,0),q(.72,0)),(q(.72,0),q(.72,.62)),(q(.24,.40),q(.24,1.)),(q(.24,1.),q(1,1.)),(q(.24,.40),q(.50,.40)),(q(.72,.62),q(1.,.62))): b(a,c,p,r)
def strut(g,W,x,o,z,h=.62,w=.98,fine=True):
    """brace shaped like the letter for person that carries the purlin between two columns"""
    q=np.array([(-w/2,0),(-w/2+.20,0),(0,h-.24),(w/2-.20,0),(w/2,0),(.09,h),(-.09,h)]); extrude(g,q,.13,I['green'],T=W@frame((x,-o,z),(1,0,0),(0,1,0),(0,0,1)))
    if fine: q=np.array([(-w/2+.10,.05),(-w/2+.17,.05),(0,h-.15),(w/2-.17,.05),(w/2-.10,.05),(0,h-.07)]); extrude(g,q,.15,I['orange'],T=W@frame((x,-o,z),(1,0,0),(0,1,0),(0,0,1)))
def seated(h):
    """the guardian beast of works.py without its pedestal"""
    import works; q=works.haetae(h,1.45)[0].m['far']; V=q.v[-1]; o=q.n-len(V); m=M(); return m.add(V-[0,0,1.45],[[i-o for i in f] for f in q.f if f[0]>=o],None,I['granite'],.5,True)
SIGN=dict(jeong=((.02,.80,.40,.80),(.21,1,.21,0),(.05,.96,.11,.86),(.37,.96,.31,.86),(.19,.62,.02,.36),(.23,.62,.38,.44),(.48,.92,.98,.92),(.52,.80,.94,.80),(.46,.67,1,.67),(.73,1,.73,.67),(.54,.55,.54,.02),(.54,.55,.92,.55),(.92,.55,.92,.02),(.56,.38,.90,.38),(.56,.22,.90,.22)),
 wol=((.26,1,.26,.30),(.26,.30,.12,.0),(.26,1,.78,1),(.78,1,.78,.0),(.28,.70,.76,.70),(.28,.42,.76,.42)),
 gyo=((.02,.76,.36,.76),(.19,1,.19,0),(.18,.68,.02,.38),(.21,.66,.36,.48),(.48,.97,.92,1),(.42,.82,1,.82),(.70,.98,.44,.62),(.72,.82,.98,.62),(.58,.68,.84,.68),(.58,.68,.58,.52),(.84,.68,.84,.52),(.58,.52,.84,.52),(.46,.42,.46,0),(.46,.42,.96,.42),(.96,.42,.96,0),(.60,.30,.82,.30),(.60,.30,.60,.10),(.82,.30,.82,.10),(.60,.10,.82,.10)),
 dae=((.06,.66,.94,.66),(.50,1,.50,.62),(.50,.64,.34,.26),(.34,.26,.06,.0),(.50,.60,.66,.28),(.66,.28,.96,.0)),
 reung=((.04,1,.04,0),(.04,.98,.28,.98),(.28,.98,.16,.70),(.16,.70,.30,.48),(.30,.48,.08,.38),(.44,.90,.90,.90),(.67,1,.67,.72),(.36,.72,.98,.72),(.56,.70,.42,.54),(.74,.70,.94,.54),(.58,.50,.38,.26),(.54,.42,.86,.42),(.86,.42,.40,.0),(.54,.32,.96,.0)),
 won=((.04,.86,.96,.86),(.32,1,.32,.76),(.68,1,.68,.76),(.26,.72,.06,.38),(.22,.60,.46,.60),(.46,.60,.36,.24),(.36,.24,.06,.0),(.18,.40,.34,.26),(.58,.62,.90,.62),(.90,.62,.90,.36),(.90,.36,.70,.36),(.58,.62,.58,.06),(.58,.06,.98,.06),(.98,.06,.98,.20)))
def signboard(g,W,o,z,w=2.5,h=1.0,words=('gyo','jeong','wol')):
    """name board under the eaves, read from right to left, leaning forward"""
    M_=W@frame((0,-o,z),(1,0,0),(0,np.cos(.16),-np.sin(.16)),(0,np.sin(.16),np.cos(.16))); box(g,(0,0,0),(w,.10,h),0,I['blackmetal'],T=M_); [box(g,(0,-.02,s*h/2),(w+.16,.16,.12),0,I['reddk'],T=M_) for s in(-1,1)]; [box(g,(s*w/2,-.02,0),(.12,.16,h),0,I['reddk'],T=M_) for s in(-1,1)]
    e=h*.70; n=len(words)
    for i,k in enumerate(words):
        x=(i-(n-1)/2)*w/n*.92
        for a,b,c,d in SIGN[k]: p,q=np.array([x+(a-.5)*e,(b-.5)*e]),np.array([x+(c-.5)*e,(d-.5)*e]); L=np.linalg.norm(q-p); box(g,(0,0,0),(L+.05,.03,.055),0,I['edgewhite'],T=M_@frame((*((p+q)/2)[:1],-.06,((p+q)/2)[1]),((q-p)[0]/L,0,(q-p)[1]/L),(0,1,0),(-(q-p)[1]/L,0,(q-p)[0]/L)))
def woljeonggyo(l=76.1,bays=23,w=10.6,at=44.45,gate=(16.8,9.4),piers=(-19.86,-6.62,6.62,19.86),shore=31.5,water=8.6,plat=13.6,ground=1.35):
    """roofed bridge on four boat-shaped stone piers with a gatehouse of two storeys at each end. x runs along the bridge, z = 0 is the floor"""
    import landmarks as L, works; F,N=H.Scene(),H.Scene(); P_=[]; two=((F,False),(N,True)); lion=seated(1.15)
    def add(K,T_,keep):
        for Q,k in zip((F,N),K[:2]):
            for nm,m in L.full(k): Q.g(nm+'_p').merge(m,T_)
            for nm,q in k.inst.items(): Q.put(nm,T_@np.concatenate(q))
            Q.lib.update(k.lib)
        P_.extend((a,(T_@np.r_[np.asarray(p_,float),1])[:3],T_[:3,:3]@np.asarray(n_,float)) for a,p_,n_ in K[2] if a in keep)
    # roofed walk: outer columns with railings, two inner rows, a lean-to roof along each edge of the deck
    c=dict(w=l,d=w,nx=bays,ny=3,roof='mat',steps=0,col=2.9,base=0.,over=2.2,front='O',back='O',side='O',podium=False); add(L.hall(c),np.eye(4),('seokkarae','sumaksae','yongmaru')); X=np.r_[0,np.cumsum(H.spans(l,bays,1.16))]-l/2; e0,e1=w/2+.22,w/2+2.0; za,zb=-.12,-1.16; m=(X[:-1]+X[1:])/2
    for S,fine in two:
        g=S.g('walk'); S.lib.update(ik=('m',H.wing())) if fine else None; box(g,(0,0,-.10),(2*(at-gate[1]/2),w,.2),0,I['slab']); box(g,(0,0,-1.0),(2*shore+9,w-.5,1.7),0,I['dark']); [box(g,(0,s*(w/2-.02),-.16),(2*shore+13,.34,.34),0,I['red']) for s in(-1,1)]
        for s in(-1,1):
            W=T(rz=0 if s<0 else np.pi); [lathe(g,[(.25,0),(.235,3.9)],12 if fine else 6,I['red'],c=(x,s*2.6,0),cap=False) for x in X]; box(g,(0,s*2.6,3.55),(l,.24,.40),0,I['green']); [strut(g,W,x,w/2+.05,2.94,.52,.90,fine) for x in m]
            for x0,x1 in zip(X[:-1],X[1:]):
                a,b=x0+.2,x1-.2; [box(g,((a+b)/2,s*w/2,z),(b-a,d,h_),0,I['red']) for z,d,h_ in((.10,.16,.16),(.52,.09,.09),(.86,.11,.10))]; box(g,((a+b)/2,s*w/2,.68),(.09,.09,.34),0,I['red']); [fret(g,W,p+.05,q-.05,w/2,.21,.44,unit=.78,t=.045) for p,q in((a,(a+b)/2),((a+b)/2,b))] if fine else box(g,((a+b)/2,s*w/2,.32),(b-a,.04,.24),0,I['green'])
            x=l/2+1.1; sl=np.array([0,s*(e1-e0),zb-za]); sl/=np.linalg.norm(sl); nz=np.cross((s*1.,0,0),sl)*-1; nz*=np.sign(nz[2]); ln=np.hypot(e1-e0,zb-za)
            if fine:
                n=int(2*x/.36); S.put('cend',[frame((-x+.36*i+.18,s*e1,zb+.04),(1.,0,0) if s<0 else (-1.,0,0),-sl,nz) for i in range(n)]); S.put('kend',[frame((-x+.36*i,s*e1,zb),(1.,0,0) if s<0 else (-1.,0,0),-sl,nz) for i in range(n+1)])
                for i in range(n): H.strip(g,[(-x+.36*i+.18,s*e1,zb+.04),(-x+.36*i+.18,s*(e0+e1)/2,(za+zb)/2+.01),(-x+.36*i+.18,s*e0,za+.04)],None,H.RT,I['tile'],.345,4)
                S.put('rafter',[frame((-x+.36*i+.1,s*(e1-.10),zb-.16),(1.,0,0) if s<0 else (-1.,0,0),(-sl+[0,0,-.12])/np.linalg.norm(-sl+[0,0,-.12]),nz)@T(s=(.72,.55,.72)) for i in range(n)])
                S.put('ik',[W@frame((-s*u if s>0 else u,-(w/2+.10),-1.92),(1,0,0),(0,1,0),(0,0,1))@T(s=(.95,1.15,1.05)) for u in np.arange(-shore-2,shore+2.1,.8275)])
            q=np.array([(-x,s*e1,zb),(x,s*e1,zb),(x,s*e0,za),(-x,s*e0,za)]); ff=[[0,1,2,3]] if s<0 else [[3,2,1,0]]; uv=[(0,-x/.36),(0,x/.36),(ln*1.1/.345,x/.36),(ln*1.1/.345,-x/.36)]; g.add(q+[0,0,0 if fine else .07],ff,[uv if s<0 else uv[::-1]],I['tilec' if fine else 'roofpat'],.5); lo=np.array([(-x,s*e1,zb-.02),(x,s*e1,zb-.02),(x,s*e0,zb-.02),(-x,s*e0,zb-.02)])+[0,0,-.05]; g.add(lo,[f_[::-1] for f_ in ff],None,I['green'],.5)
            face(g,np.array([[(-x,s*e1,zb-.16),(-x,s*e1,zb+.06)],[(x,s*e1,zb-.16),(x,s*e1,zb+.06)]]),'green',(0,s,0)); box(g,(0,s*(e0-.03),za+.12),(2*x,.26,.20),0,I['ridgetile'])
            if not fine: face(g,np.array([[(-shore-4,s*(w/2+.3),-1.92),(-shore-4,s*(w/2+.7),-1.2)],[(shore+4,s*(w/2+.3),-1.92),(shore+4,s*(w/2+.7),-1.2)]]),'greendk',(0,s,-.4))
            box(g,(0,s*(w/2+.02),-2.18),(2*shore+9,.46,.52),0,I['reddk'])
        if fine:   # painted ceiling of the walk: cross beams on every column, beams along both inner rows, rafters between
            box(g,(0,0,3.19),(l-.3,w-.5,.06),0,I['green']); [box(g,(0,s*2.6,2.96),(l-.3,.26,.38),0,I['green']) for s in(-1,1)]
            for x in X: box(g,(x,0,3.0),(.24,w-.5,.32),0,I['green']); box(g,(x,0,2.82),(.18,w-.6,.05),0,I['red'])
            for y in(-3.95,-1.3,0,1.3,3.95): box(g,(0,y,3.11),(l-.4,.12,.14),0,I['green'])
        for x in np.arange(-shore-3,shore+3.1,1.655): box(g,(x,0,-2.18),(.34,w,.44),0,I['reddk'])
        # corbels: beams along the bridge, longer in each course, with the ends of cross beams between them
        for cx in(*piers,-shore-2.7,shore+2.7):
            for k,(hl,z) in enumerate(((2.75,-3.72),(3.55,-2.94))):
                h_=.50; r=np.array([(-hl,.16),(-hl+.10,.02),(-hl+.34,-.10),(-hl+.62,-.10),(-hl+.74,0),(hl-.74,0),(hl-.62,-.10),(hl-.34,-.10),(hl-.10,.02),(hl,.16),(hl,h_-.06),(hl-.08,h_),(-hl+.08,h_),(-hl,h_-.06)]) if fine else np.array([(-hl,.1),(-hl+.4,-.08),(hl-.4,-.08),(hl,.1),(hl,h_),(-hl,h_)])
                for y in np.linspace(-w/2+.1,w/2-.1,7 if fine else 3): extrude(g,r,.42,I['reddk'],T=frame((cx,y,z),(1,0,0),(0,1,0),(0,0,1)))
                for u in np.arange(-hl+.75,hl-.7,.80): box(g,(cx+u,0,z-.14),(.32,w+.62,.28),0,I['reddk'])
                box(g,(cx,0,z+.2),(2*hl-1.6,w-.5,.6),0,I['dark'])
            for u in np.arange(-3.,3.1,1.): box(g,(cx+u,0,-2.50),(.32,w+.62,.26),0,I['reddk'])
        g=S.g('piers')
        for x in piers:
            hull=lambda e,z0,z1,mat,top:L.prism(g,np.array([(-1.55-e,-w/2-.6),(0,-w/2-3.3-e*1.5),(1.55+e,-w/2-.6),(1.55+e,w/2+.6),(0,w/2+3.3+e*1.5),(-1.55-e,w/2+.6)])+[x,0],z0,z1,mat,top); hull(.10,-water-2.6,-water+.9,'ashlar','slab'); hull(0,-water+.8,-4.42,'ashlar','slab'); hull(.13,-4.44,-3.98,'stone','slab')
        for s in(-1,1):
            x0,x1,xe=s*shore,s*(at-gate[1]/2-3.9),s*(at+gate[1]/2+3.6); L.prism(g,[(x0,-w/2-.9),(x0+s*2.2,-w/2-3.2),(x1+s*1.,-w/2-3.2),(x1+s*1.,w/2+3.2),(x0+s*2.2,w/2+3.2),(x0,w/2+.9)],-water-2.6,-4.0,'ashlar','slab')
            H.ashlar(g,np.eye(4),*sorted((x1,xe)),-plat+.12,plat-.12,-water-2.6,-.30,'ashlar','slab'); H.ashlar(g,np.eye(4),*sorted((x1-s*.1,xe+s*.1)),-plat,plat,-.32,0.,'stone','slab')
            for y in (-1,1): r=[(xe-s*.15,y*6.6,0),(xe-s*.15,y*(plat-.2),0),(x1+s*.2,y*(plat-.2),0),(x1+s*.2,y*(w/2+2.2),0)]; works.rail(g,r,1.0,1.55,'stone',fine); box(g,(xe-s*.05,y*6.45,.62),(.36,.36,1.3),.04,I['stone'])
            W=frame((xe,0,0),(0,s*1.,0),(-s*1.,0,0),UP); run=8.2; q=lambda y0,y1:np.array([(y0,y1)]); g.add(np.array([(-2.6,0,.0),(-2.6,-run,-ground),(2.6,-run,-ground),(2.6,0,.0)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['slab'],.5)
            for y in(-1,1):
                extrude(g,np.array([(.05,-ground-.4),(-run-.1,-ground-.4),(-run-.1,-ground+.10),(.05,.16)]),.34,I['stone'],T=W@frame((y*2.72,0,0),(0,1,0),(-1,0,0),UP)); n=7
                for k in range(n): z=-ground*(k+1)/(n+1); box(g,(y*4.6,-(k+.5)*.36,z-.30),(3.5,.39,.60),0,I['stone'],T=W)
                extrude(g,np.array([(.05,-ground-.4),(-n*.36-.5,-ground-.4),(-n*.36-.5,-ground+.14),(.05,.20)]),.36,I['stone'],T=W@frame((y*6.5,0,0),(0,1,0),(-1,0,0),UP))
                # stone post with a lion on its capital
                p=W@np.array([y*4.7,-run-2.2,-ground,1.]); b=S.g('lions'); box(b,(*p[:2],p[2]+.06),(2.0,2.0,.44),.05,I['granite']); lathe(b,[(.40,.26),(.36,1.2),(.33,3.86)],8,I['granite'],c=p[:3],rot=np.pi/8,smooth=False); lathe(b,[(.34,3.84),(.54,3.96),(.54,4.20),(.44,4.26)],8,I['granite'],c=p[:3],rot=np.pi/8,smooth=False)
                b.merge(lion,W@T((y*4.7,-run-2.2,-ground+4.24)))
    # gatehouses: an open lower storey between plastered corner bays, a railed gallery on brackets, one roof over both
    gw,gd=gate; lo,fl,rim=4.4,5.86,1.5; up=dict(w=gw,d=gd,nx=5,ny=3,roof='pal',steps=2,between=False,col=2.75,base=0.,over=3.6,mid=1.35,front='O',back='O',side='O',podium=False); hh=H.Hall(**up); K=L.hall(up); t=H.tiers(hh)[0]; A,Bc=H.dims(t,0)[2:]; rz_=lambda s:T((s*at,0,0),rz=s*np.pi/2)
    for s in(-1,1): add(K,rz_(s)@T((0,0,fl)),('changbang','gongpo','oemokdori','buyeon','chunyeo') if s<0 else ())
    Hz=lambda x,o:float(H.surf(t,A,Bc,x,o)); 
    for S,fine in two:
        for s in(-1,1):
            B=rz_(s); g=S.g('gates'); G=B@T((0,0,fl)); R=t.XG-.35; [upturn(g,(G@[y*(R+.02),0,Hz(0,0)-.1+.16+.012*R+.46,1])[:3],G[:3,:3]@[-y,0,0],1.42) for y in(-1,1)]
            for y in(-1,1):
                for v in(-1,1): upturn(g,(G@[y*(A-.42),v*(Bc-.42),Hz(A-.42,Bc-.42)+.36,1])[:3],G[:3,:3]@(np.array([-y,-v,0.])/2**.5),.58); oe=Bc-(A-t.XG)-.25; upturn(g,(G@[y*(t.XG-.16),v*(oe-.05),Hz(t.XG-.16,oe)+.26,1])[:3],G[:3,:3]@[0,-v*1.,0],.50)
            box(g,(0,0,fl-.12),(gw+2*rim-.1,gd+2*rim-.1,.22),0,I['red'],T=B); box(g,(0,0,fl-.45),(gw+.4,gd+.4,.5),0,I['dark'],T=B); cu,cv=t.cu,t.cv
            for x in cu[1:-1]: [lathe(g,[(.27,0),(.25,lo+.4)],10 if fine else 6,I['red'],c=(B@[x,y,0,1])[:3],cap=False) for y in cv[1:-1]]; box(g,(x,0,lo-.1),(.26,gd,.42),0,I['green'],T=B)
            for k in range(4):
                W=B@T(rz=k*np.pi/2); U,o,ov=(cu,gd/2,gw/2) if k%2==0 else (cv,gw/2,gd/2); bx=lambda x0,x1,o_,z0,z1,d,mat_:box(g,((x0+x1)/2,-o_,(z0+z1)/2),(x1-x0,d,z1-z0),0,I[mat_],T=W); n=len(U)-1
                for x in U[:-1]: lathe(g,[(.44,-.02),(.42,.06),(.32,.12)],10,I['stone'],c=(W@[x,-o,0,1])[:3]) if fine else None; lathe(g,[(.285,.02),(.28,1.9),(.255,lo)],12 if fine else 6,I['red'],c=(W@[x,-o,0,1])[:3],cap=False)
                if fine: S.put('cl2c',[W@frame((x,-o,lo),(1,0,0),(0,1,0),(0,0,.86)) for x in U]); S.put('cl2c',[W@frame((U[-1],-o,lo),(2**-.5,2**-.5,0),(-1.36*2**-.5,1.36*2**-.5,0),(0,0,.86))])
                else: bx(U[0],U[-1],o+.42,lo+.28,fl-.62,.55,'greendk')
                e=ov+rim; bx(-e,e,o+rim,fl-.66,fl+.04,.22,'red'); bx(-e-.3,e+.3,o+rim+.02,fl+.54,fl+.63,.10,'red'); bx(-e-.3,e+.3,o+rim+.04,fl+.90,fl+1.0,.10,'red'); ps=[-e,*U,e]; [bx(x-.06,x+.06,o+rim+.02,fl,fl+.92,.12,'red') for x in ps[:-1]]
                for x0,x1 in zip(ps[:-1],ps[1:]): (fret(g,W,x0+.10,x1-.10,o+rim+.01,fl+.12,fl+.46) if fine else bx(x0+.06,x1-.06,o+rim,fl+.08,fl+.50,.04,'green'))
                for i in range(n):
                    a,b=U[i]+.24,U[i+1]-.24; c_=(a+b)/2; nm=next(q for m_,q in H.CHB if b-a<=m_+1. or q=='chang2'); q=M(); H.tbox(q,np.eye(4),a-.04,b+.04,o+.02,lo-.42,lo,.24,nm); g.merge(q,W); strut(g,W,c_,o+.05,lo+.06,.66,1.0,fine); strut(g,W,c_,o+.24,fl+2.80,.62,.96,fine)
                    # upper storey: red panels with a barred window
                    z0,z1=fl+.02,fl+2.33; bx(a,b,o-.06,z0,z1,.06,'red'); u,v=a+(b-a)*.10,b-(b-a)*.10; p_,q_=fl+1.02,fl+2.02; two_=k%2==0 and i==n//2
                    for x0,x1 in(((u,c_-.10),(c_+.10,v)) if two_ else ((u,v),)):
                        bx(x0,x1,o-.02,p_,q_,.03,'dark'); [bx(x0-.10,x1+.10,o+.02,z-.06,z+.06,.12,'red') for z in(p_-.06,q_+.06)]; [bx(z-.06,z+.06,o+.02,p_,q_,.12,'red') for z in(x0-.04,x1+.04)]; [bx(z-.028,z+.028,o+.02,p_,q_,.06,'red') for z in np.arange(x0+.12,x1-.04,.15 if fine else .30)]
                    if k%2==0 and 0<i<n-1: continue
                    # lower storey: plaster above and below a barred window
                    zs=(.10,.34,1.42,1.62,2.72,2.92,lo-.60,lo-.42); [bx(a,b,o,zs[j],zs[j+1],.20,'red') for j in(0,2,4,6)]; bx(a,b,o-.03,zs[1],zs[2],.10,'white'); bx(a,b,o-.03,zs[5],zs[6],.10,'white'); [bx(x0,x1,o,zs[3],zs[4],.18,'red') for x0,x1 in((a,a+.18),(b-.18,b))]; [bx(z-.03,z+.03,o,zs[3],zs[4],.07,'red') for z in np.arange(a+.30,b-.2,.17 if fine else .34)]
                if k==0: signboard(g,W,o+1.15,fl+3.35)
    y=-w/2; return F,N,P_+[pt('gyogak',piers[1],y-2.6,-water*.75),pt('chimi',*(rz_(-1)@[t.XG,-.2,fl+Hz(0,0)+1.2,1])[:3]),pt('seokju',*(rz_(-1)@[4.7,-gd/2-14.4,1.,1])[:3],(-1.,0,0))]
def mounds(at,mat='lawn'):
    """grassed burial mounds: [x, y, half length, half width, turn in degrees, height]"""
    S=H.Scene(); g=S.g('b'); a=np.linspace(0,2*np.pi,41)
    for x,y,rx,ry,tu,h in at:
        c,s=np.cos(np.radians(tu)),np.sin(np.radians(tu)); R=np.r_[1.3,np.linspace(1.04,0,12)]; Pz=[]
        for u in R: X,Y=np.cos(a)*rx*u,np.sin(a)*ry*u; Pz.append(np.c_[x+X*c-Y*s,y+X*s+Y*c,np.full(41,-.8+(h+.8)*max(0.,1-min(u,1)**2.05)**1.12-(3.4 if u>1.1 else 0))])
        P_=np.array(Pz); face(g,P_,mat,away(P_,(x,y,-h*2)),smooth=True)
    return S,None,[]
def knolls(at):
    """green hills with a path that winds up to the top: [x, y, radius, height, turns]"""
    S=H.Scene(); g=S.g('b'); a=np.linspace(0,2*np.pi,49)
    for x,y,R,h,k in at:
        z=lambda q:h*np.clip(1-q,0,1)**1.05; u=np.linspace(1.03,0,22); P_=np.array([np.c_[x+np.cos(a)*R*q,y+np.sin(a)*R*q,np.full(49,z(q)-(.8 if q>1 else 0))] for q in u]); face(g,P_,'lawn',away(P_,(x,y,-3*h)),smooth=True)
        t=np.linspace(0,1,int(60*k)); q=1-t*.93; an=t*k*2*np.pi; C=np.c_[x+np.cos(an)*R*q,y+np.sin(an)*R*q,z(q)+.28]; N_=np.c_[np.cos(an),np.sin(an),0*an]; slab(g,C,N_,1.9,.7,'sand','lawn'); lathe(g,[(R*.085,h*.9),(R*.075,h+.2)],16,I['sand'],c=(x,y,0))
    return S,None,[]

# bridges
def gwangan(path,towers,h=105.,low=27.,w=25.,side=200.):
    """suspension bridge with two roadways in a truss. `towers` are points near the path"""
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(path,12.5); C[:,2]=low; at=sorted(float(s[np.argmin(np.hypot(*(C[:,:2]-t).T))]) for t in np.asarray(towers,float)); a0,a1=at[0]-side,at[1]+side; up=np.array([0,0,9.5])
    for z,t in((0,1.3),(9.5,1.5)): slab(g,C+[0,0,z],N,w-1.6,t,'asphalt','white')
    for e in(-1,1):
        E=C+N*e*(w/2-.6); m=(s>=a0-1)&(s<=a1+1); E=E[m]
        for i in range(len(E)-1): rod(g,E[i]-[0,0,1],E[i]+up,.42,'white',4); rod(g,*((E[i]-[0,0,1],E[i+1]+up) if i%2 else (E[i]+up,E[i+1]-[0,0,1])),.38,'white',4)
        [rod(g,p+[0,0,z],q+[0,0,z],.5,'white',4) for z in(-1,9.6) for p,q in zip(E[:-1],E[1:])]
        top=low+14.; mid=(at[0]+at[1])/2; half=(at[1]-at[0])/2; z=lambda v:top+(h-4-top)*((v-mid)/half)**2 if at[0]<=v<=at[1] else h-4-(h-4-low-9)*(1-(1-min(1,(at[0]-v if v<at[0] else v-at[1])/side))**1.25)
        q=np.arange(a0,a1+.1,12.5); Q=np.stack([np.interp(q,s,C[:,i]+N[:,i]*e*(w/2+.4)) for i in range(2)]+[np.array([z(v) for v in q])],1); [rod(g,a,b,.55,'white',6) for a,b in zip(Q[:-1],Q[1:])]; [rod(g,p,(p[0],p[1],low+9.5),.13,'white',3) for p in Q if p[2]>low+11]
    for v in at:
        c=np.array([np.interp(v,s,C[:,0]),np.interp(v,s,C[:,1])]); i=int(np.argmin(np.abs(s-v))); W=frame((*c,0),(*d[i,:2],0),(*N[i,:2],0),(0,0,1)); box(g,(0,0,1.),(20,w+26,8),0,I['concrete'],T=W)
        for e in(-1,1): m=M(); lathe(m,[(5.4,4),(4.4,h)],4,I['white'],rot=np.pi/4,smooth=False,cap=True); g.merge(m,W@frame((0,e*(w/2+4.6),0),(1,0,0),(0,1,0),(0,-e*.022,1)))
        [box(g,(0,0,z_),(5,w+8,b),0,I['white'],T=W) for z_,b in((low-5,5),(low+34,5),(h-6,6))]
    for v in(a0,a1): c=[np.interp(v,s,C[:,i]) for i in range(2)]; i=int(np.argmin(np.abs(s-v))); W=frame((*c,0),(*d[i,:2],0),(*N[i,:2],0),(0,0,1)); box(g,(0,0,low/2-1),(46,w+12,low+4),1.,I['concrete'],T=W); box(g,(0,0,low+5),(24,w+6,10),0,I['concrete'],T=W)
    for v in np.r_[np.arange(a0-60,0,-60),np.arange(a1+60,s[-1],60)]: c=[np.interp(v,s,C[:,i]) for i in range(2)]; i=int(np.argmin(np.abs(s-v))); W=frame((*c,0),(*d[i,:2],0),(*N[i,:2],0),(0,0,1)); box(g,(0,0,low/2-2),(6,w-6,low+2),0,I['concrete'],T=W)
    return S,None,[]
def stayed(path,towers,h=90.,low=22.,w=13.,reach=100.):
    """road bridge held by straight cables from two pylons"""
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(path,10.); C[:,2]=low; slab(g,C,N,w,1.8,'asphalt','white'); [parapet(g,C+N*e*(w/2-.3),1.1,'white',1,(1.,)) for e in(-1,1)]
    for t in np.asarray(towers,float):
        i=int(np.argmin(np.hypot(*(C[:,:2]-t).T))); W=frame((*C[i,:2],0),(*d[i,:2],0),(*N[i,:2],0),(0,0,1)); box(g,(0,0,0),(14,w+14,7),0,I['concrete'],T=W)
        for e in(-1,1): beam(g,W,(0,e*(w/2+3.5),2),(0,e*(w/2+2.4),low+4),3.6); beam(g,W,(0,e*(w/2+2.4),low+4),(0,e*2.2,h*.82),3.); beam(g,W,(0,e*1.9,h*.80),(0,e*1.9,h),2.6)
        box(g,(0,0,low-3),(3.4,w+5,2.6),0,I['white'],T=W)
        for j in range(len(s)):
            q=abs(s[j]-s[i])
            if 14<q<reach: [rod(g,(W@np.r_[0,e*1.9,h*(.84+.15*q/reach),1])[:3],C[j]+N[j]*e*(w/2-.4),.13,'white',3) for e in(-1,1)]
    for v in np.arange(30,s[-1],50):
        if min(abs(v-s[int(np.argmin(np.hypot(*(C[:,:2]-t).T)))]) for t in np.asarray(towers,float))>reach: c=[np.interp(v,s,C[:,i]) for i in range(2)]; lathe(g,[(1.9,-6),(1.9,low-1.6)],12,I['concrete'],c=(*c,0))
    return S,None,[]
def beam(g,W,a,b,w,mat='white'):
    a,b=(W@np.r_[a,1])[:3],(W@np.r_[b,1])[:3]; d=b-a; L=np.linalg.norm(d); z=d/L; x=W[:3,0]; box(g,(0,0,L/2),(w,w,L+w*.2),0,I[mat],T=frame(a,x,np.cross(z,x),z))
def archway(path,rise=42.,low=20.,w=13.,span=(.08,.92),mat='orangered'):
    """road bridge under two steel arches"""
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(path,8.); C[:,2]=low; slab(g,C,N,w,1.8,'asphalt','white'); a,b=span[0]*s[-1],span[1]*s[-1]
    for e in(-1,1):
        q=np.linspace(a,b,25); z=4+(low+rise-4)*(1-((q-(a+b)/2)/((b-a)/2))**2); Q=np.stack([np.interp(q,s,C[:,i]+N[:,i]*e*(w/2+1.2)) for i in range(2)]+[z],1); [rod(g,p,r_,.95,mat,6) for p,r_ in zip(Q[:-1],Q[1:])]; [rod(g,p,(p[0],p[1],low),.12 if p[2]>low else .6,'white' if p[2]>low else mat,4) for p in Q[1:-1] if abs(p[2]-low)>2]; parapet(g,C+N*e*(w/2-.3),1.1,'white')
        if e<0: O=Q
        else: [rod(g,p,r_,.4,mat,4) for p,r_ in zip(O[3:-3:2],Q[3:-3:2]) if p[2]>low+7]
    for v in(a,b): c=[np.interp(v,s,C[:,i]) for i in range(2)]; i=int(np.argmin(np.abs(s-v))); box(g,(0,0,1),(8,w+9,10),0,I['concrete'],T=frame((*c,0),(*d[i,:2],0),(*N[i,:2],0),(0,0,1)))
    return S,None,[]
def footspan(a,b,w=2.,sag=6.,hold=((0,16),(1,16)),low=2.2,color='white',deck='pine',mast_='portal',wind=True,r=.09):
    """footbridge hung between two points in space. `hold` lists the pylons: [part of the span, height above the deck]"""
    S=H.Scene(); g=S.g('b'); a,b=np.asarray(a,float),np.asarray(b,float); L=np.hypot(*(b-a)[:2]); n=max(20,int(L/3.)); u=np.linspace(0,1,n+1); C=a+(b-a)*u[:,None]; C[:,2]-=sag*4*u*(1-u); d=(b-a)*[1,1,0]/L; N=np.array([-d[1],d[0],0]); NN=np.broadcast_to(N,C.shape); slab(g,C,NN,w,.28,deck,color)
    hs=sorted(hold); ends=[(0.,low)]*(hs[0][0]>.02)+hs+[(1.,low)]*(hs[-1][0]<.98); K=np.zeros(n+1); iz=lambda t:float(np.interp(t,u,C[:,2]))
    for (t0,h0),(t1,h1) in zip(ends[:-1],ends[1:]):
        m=(u>=t0-1e-9)&(u<=t1+1e-9); q=(u[m]-t0)/(t1-t0); z0,z1=iz(t0)+h0,iz(t1)+h1
        if h0>low and h1>low: zm=min(iz((t0+t1)/2)+low,min(z0,z1)-.5); A=np.sqrt(z0-zm); B=np.sqrt(z1-zm); c=A/(A+B); K[m]=np.where(q<c,zm+(z0-zm)*((c-q)/c)**2,zm+(z1-zm)*((q-c)/(1-c))**2)
        else: v=q if h0>h1 else 1-q; hi,lo=(z0,z1) if h0>h1 else (z1,z0); K[m]=np.maximum(lo+(hi-lo)*(1-v)**1.9,C[m,2]+low*.5)
    for e in(-1,1):
        E=C+N*e*w/2; Q=np.c_[(E+N*e*w*.18)[:,:2],K]; [rod(g,p,q,r,color,5) for p,q in zip(Q[:-1],Q[1:])]; [rod(g,p,q,r*.4,color,3) for p,q in zip(Q,E) if p[2]-q[2]>.4]; parapet(g,E,1.15,color,1,(1.,.5),.035)
        if wind: M_=C+N*e*(w/2+7*np.sin(np.pi*u)[:,None]); M_[:,2]-=6*np.sin(np.pi*u); [rod(g,p,q,r*.6,color,3) for p,q in zip(M_[:-1],M_[1:])]; [rod(g,p,q,r*.3,color,3) for p,q in zip(M_[2:-2:2],E[2:-2:2])]
    for t,h in hs:
        c=np.array([a[0]+(b-a)[0]*t,a[1]+(b-a)[1]*t,iz(t)]); W=frame(c,d,N,UP)
        if mast_=='needle':   # a tall white pylon that narrows to a point, astride the walkway
            for e in(-1,1): beam(g,W,(0,e*(w/2+2.6),-14),(0,e*(w/2+1.6),h*.28),2.2,color); beam(g,W,(0,e*(w/2+1.6),h*.28),(0,e*.9,h*.70),1.7,color)
            m=M(); lathe(m,[(2.0,h*.62),(1.7,h*.80),(.9,h*.95),(.2,h*1.03)],8,I[color],smooth=False); g.merge(m,W); [box(g,(0,0,z),(1.5,w+4-z*.05,1.3),0,I[color],T=W) for z in(-3.,h*.26,h*.45)]; box(g,(0,0,-13),(9,w+13,5),0,I['concrete'],T=W)
        elif mast_=='horns':  # two posts leaning outwards at the head of the bridge
            s=-1 if t<.5 else 1; [beam(g,W,(0,e*(w/2+.5),-2),(s*h*.35,e*(w/2+h*.42),h),1.0,color) for e in(-1,1)]
        else: [beam(g,W,(0,e*(w/2+.5),-2.5),(0,e*(w/2+.35),h),.7,color) for e in(-1,1)]; [box(g,(0,0,z),(.6,w+1.6,.7),0,I[color],T=W) for z in(h-.9,h*.62)]
    for c in(C[0],C[-1]): box(g,(0,0,-1.3),(5,w+3,2.4),0,I['concrete'],T=frame(c,d,N,UP))
    return S,None,[]
def walkway(path,w=2.4,h=None,color='purple',deck=None,post=3.,leg=6.,gate=False):
    """long walk on posts over water or along a cliff. The path may carry its own heights"""
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(path,post); C[:,2]=h if h is not None else C[:,2]; slab(g,C,N,w,.3,deck or color,color)
    for e in(-1,1): E=C+N*e*(w/2-.06); parapet(g,E,1.15,color,1,(1.,.62,.24),.055); [rod(g,p-UP*leg,p,.11,color if h is not None else 'steel',5) for p in E[::2]]
    if gate:
        for i in(0,len(C)-1): W=frame(C[i],d[i],N[i],UP); [box(g,(0,e*(w/2+.3),2.4),(.35,.35,5),0,I[color],T=W) for e in(-1,1)]; [box(g,(0,0,z),(.4,w+1.8,.3),0,I[color],T=W) for z in(4.4,5.1)]
    return S,None,[]

# towers and structures
def spiral(h=25.,shape=((0,6.4),(.45,8.9),(1,7.2)),turns=6.,w=1.9,deck='copper',ribs=16,cross=True,fingers=(),hub=0.):
    """viewing tower with a ramp that climbs round the outside. `fingers` are walks that reach out from the top: [direction in degrees, length]"""
    S=H.Scene(); g=S.g('b'); R=lambda u:np.interp(u,np.linspace(0,1,40),gaussian_filter1d(np.interp(np.linspace(0,1,40),*np.array(shape).T),4,mode='nearest')); t=np.linspace(0,1,int(30*turns)+1); a=t*turns*2*np.pi; r=R(t); D=np.c_[np.cos(a),np.sin(a),0*a]; C=D*(r-w/2)[:,None]+UP*(t*h)[:,None]; slab(g,C,D,w,.24,deck,deck); [parapet(g,D*(r-(0 if e else w))[:,None]+UP*(t*h)[:,None],1.15,'white',2,(1.,.55),.04,3) for e in(1,0)]
    u=np.linspace(-.02,1.03,19)
    for i in range(ribs):
        for k in((1,-1) if cross else (0,)): an=i/ribs*2*np.pi+k*u*1.1; Q=np.c_[np.cos(an)*(R(u)+.25),np.sin(an)*(R(u)+.25),u*h]; [rod(g,p,q,.11 if cross else .16,'white',4) for p,q in zip(Q[:-1],Q[1:])]
    if hub: lathe(g,[(hub,-1),(hub,h)],16,I['white'])
    lathe(g,[(R(1.),h),(R(1.)+.1,h+.25)],36,I['white'],smooth=False); q=np.arange(37)/36*2*np.pi; parapet(g,np.c_[np.cos(q)*R(1.),np.sin(q)*R(1.),0*q+h+.2],1.2,'white',1,(1.,),.04)
    for an,l in fingers:
        an=np.radians(an); e=np.array([np.cos(an),np.sin(an),0]); n=np.array([-e[1],e[0],0]); C=np.array([e*(R(1.)-1+(l+1)*k)+UP*(h+.25) for k in np.linspace(0,1,7)]); slab(g,C,np.broadcast_to(n,C.shape),2.4,.18,'glass','white'); [parapet(g,C+n*s*1.2,1.2,'white',1,(1.,.5),.05) for s in(-1,1)]; [rod(g,C[-1]+n*s-UP*.2,e*(R(.8)+.3)+n*s+UP*h*.8,.14,'white',5) for s in(-1,1)]
    return S,None,[]
def silos(h=67.,r=5.6):
    """two cement towers joined into one, with a glazed deck on top"""
    S=H.Scene(); g=S.g('b')
    for s in(-1,1): lathe(g,[(r,-2),(r,h-9)],36,I['white'],c=(s*(r+.6),0,0)); lathe(g,[(r+.8,h-9),(r+.8,h-8.2),(r+.3,h-8.2),(r+.3,h-4.4),(r+.9,h-4.4),(r+.9,h-3.6)],36,I['white'],c=(s*(r+.6),0,0),smooth=False); lathe(g,[(r+.45,h-8.1),(r+.45,h-4.5)],36,I['glass'],c=(s*(r+.6),0,0),cap=False)
    box(g,(0,0,h/2-5),(3.4,5,h-8),0,I['glass']); box(g,(0,0,h-1.8),(4*r+2,4,3.6),0,I['white']); [rod(g,(x,-r*.9,3),(x*1.02,-r*.9,h-12),.10,'steel',4) for x in np.linspace(-9,9,22)]
    return S,None,[]
def harbour(h=27.,sides=8,r=3.3,deck=2,mat='white',house=True):
    """white concrete lighthouse with slanting walls, a wide look-out and a lantern"""
    S=H.Scene(); g=S.g('b'); rt=np.pi/sides; z=h-7.4; L_=lambda p,m=mat,**k:lathe(g,p,sides,I[m],rot=rt,smooth=False,**k); L_([(r*1.35,-2),(r*1.32,.6),(r*1.1,3.4),(r*.86,z*.62),(r*.80,z-2.6)]); L_([(r*.80,z-2.6),(r*1.42,z)],cap=False); L_([(r*1.46,z),(r*1.46,z+.9),(r*1.34,z+.9)]); L_([(r*1.24,z+.9),(r*1.24,z+3.)],'glass',cap=False); L_([(r*1.46,z+3.),(r*1.46,z+3.7),(r*1.1,z+3.9)])
    lathe(g,[(r*.62,z+3.9),(r*.62,z+4.6)],20,I[mat]); lathe(g,[(r*.52,z+4.6),(r*.52,z+6.4)],16,I['glass'],cap=False); lathe(g,[(r*.66,z+6.4),(r*.60,z+6.8),(r*.18,z+7.4),(.05,h+.6)],20,I[mat]); [box(g,(np.cos(a)*r*1.27,np.sin(a)*r*1.27,z+1.95),(.18,.18,2.1),0,I[mat]) for a in np.arange(sides)*2*np.pi/sides+rt]
    q=np.arange(17)/16*2*np.pi; parapet(g,np.c_[np.cos(q)*r*1.3,np.sin(q)*r*1.3,0*q+z+3.8],1.1,'white',1,(1.,.5),.04)
    for k in np.arange(3.2,z-4,3.6): rr=np.interp(k,[.6,3.4,z*.62,z-2.6],[r*1.32,r*1.1,r*.86,r*.80])*np.cos(rt); [box(g,(0,s*(rr+.02),k),(.9,.16,1.4),0,I['brickred']) or box(g,(0,s*(rr+.06),k),(.6,.16,1.05),0,I['glass']) for s in(-1,1)]
    if house: box(g,(r*2.5,0,1.8),(r*3,r*1.7,4.4),0,I[mat]); box(g,(r*2.5,-r*.86,2.),(r*2.4,.1,1.6),0,I['glass'])
    return S,None,[]
def geodome(a=28.,b=22.,h=26.,skin='pane',rib='white',n=30,m=10,r=.14,low=0.,door=True):
    """dome of triangular panes"""
    S=H.Scene(); g=S.g('b'); t=np.linspace(0,np.pi/2*.985,m+1); P_=[np.c_[np.cos(np.arange(n+1)*2*np.pi/n+(k%2)*np.pi/n)*a*np.cos(q)**.92,np.sin(np.arange(n+1)*2*np.pi/n+(k%2)*np.pi/n)*b*np.cos(q)**.92,np.full(n+1,low+(h-low)*np.sin(q))] for k,q in enumerate(t)]
    for k in range(m):
        A,B=P_[k],P_[k+1]
        for i in range(n):
            j=(i+1)%n; T1=[A[i],A[i+1],B[i] if k%2==0 else B[i+1]]; T2=[A[i+1],B[i+1],B[i]] if k%2==0 else [A[i],B[i+1],B[i]]
            for q in(T1,T2): q=np.array(q); nn=np.cross(q[1]-q[0],q[2]-q[0]); q=q if nn@q.mean(0)>0 else q[::-1]; g.add(q,[[0,1,2]],[[(0,0),(1,0),(.5,1)]],I[skin],.35+.3*((i*7+k*5)%9)/9)
            if rib: rod(g,A[i],A[i+1],r,rib,3); rod(g,T1[0],T1[2],r,rib,3); rod(g,T1[1],T1[2],r,rib,3)
    lathe(g,[(1.01,-2),(1.01,low+.5)],60,I['concrete'],sx=a,sy=b,smooth=False)
    if door: box(g,(0,-b,2.2),(8,5,4.8),0,I['white']); box(g,(0,-b-2.45,1.8),(5.6,.2,3.4),0,I['glass'])
    return S,None,[]
def planetarium(r=17.,z=12.5):
    """metal ball sunk into a ring of glass"""
    S=H.Scene(); g=S.g('b'); t=np.linspace(-.72,np.pi/2,24); lathe(g,[(np.cos(q)*r,z+np.sin(q)*r) for q in t],64,I['panel'])
    for q in t[1:-2:2]: lathe(g,[(np.cos(q)*r+.03,z+np.sin(q)*r-.05),(np.cos(q)*r+.05,z+np.sin(q)*r),(np.cos(q)*r+.03,z+np.sin(q)*r+.05)],64,I['steel'],cap=False)
    lathe(g,[(r*1.02,-1),(r*1.02,4.2)],48,I['glass'],cap=False); lathe(g,[(r*1.12,4.2),(r*1.12,4.9),(r*.8,4.9)],48,I['white'],smooth=False); box(g,(0,-r*1.08,2.2),(9,6,5.6),0,I['white']); box(g,(0,-r*1.08-3.05,1.8),(6.8,.1,3.4),0,I['glass']); return S,None,[]
def rotunda(ring,h=11.,r=13.,high=23.,at=(0,0)):
    """granite museum with a round hall rising out of its middle"""
    import landmarks as L; S,_,_=L.gallery(ring,h,2,8.,'granite',.10,5.); g=S.g('drum'); x,y=at; lathe(g,[(r,h-1),(r,high)],44,I['granite'],c=(x,y,0),smooth=False); lathe(g,[(r*1.02,high),(r*1.02,high+.6),(r*.92,high+.6),(r*.5,high+3.6),(.2,high+5.)],44,I['glass'],c=(x,y,0),smooth=False); [box(g,(x+np.cos(a)*r,y+np.sin(a)*r,high-4),(1.2,1.2,1.6),0,I['dark']) for a in np.arange(8)*np.pi/4]
    return S,None,[]
def gyeore_hall(w=126.,d=68.,h=45.):
    """hall of the nation: one vast gabled tile roof on rows of white columns, open to the front"""
    S=H.Scene(); g=S.g('b'); n=9; za=14.5
    for k in range(6): box(g,(0,0,-.6+k*.55),(w+10-k*1.8,d+16-k*2.4,.62),0,I['granite'])
    z0=2.6; [lathe(g,[(1.55,z0),(1.35,za+4)],16,I['white'],c=(x,y,0)) for x in np.linspace(-w*.42,w*.42,11) for y in(-d*.44,-d*.30,d*.44)]; box(g,(0,d*.08,(z0+za+3)/2),(w*.80,d*.62,za-z0+3),0,I['white'])
    for x in np.linspace(-w*.34,w*.34,8): box(g,(x,-d*.235,z0+5),(5.4,.5,9),0,I['glass'])
    for y in(-d*.44,d*.44): box(g,(0,y,za+4.3),(w*.92,2.6,2.8),0,I['white'])
    v=np.linspace(0,1,13); X=np.linspace(-w/2,w/2,22); prof=np.c_[(1-v)*(d/2+3),za+3.2+(h-za-3.2)*(v**1.35*.72+v*.28)]; lift=lambda x:2.6*(abs(x)/(w/2))**3
    for s in(-1,1):
        P_=np.array([[(x*(1+.03*(1-q)),s*y,z+lift(x)*(1-.35*q)) for x in X] for q,(y,z) in zip(v,prof)]); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]; uv=np.stack([np.stack([np.full(len(X),l/.9),X/.9],1) for l in L_]); face(g,P_,'roofpat',(0,0,1),uv=uv,smooth=True); face(g,P_-[0,0,1.3],'white',(0,0,-1),smooth=True); face(g,np.stack([P_[0],P_[0]-[0,0,1.3]]),'white',(0,s,0))
        for e in(0,-1): Q=P_[:,e]; sx=np.sign(Q[0,0]); face(g,np.stack([Q+[sx*.4,0,.5],Q+[sx*.4,0,-2.6]],1),'white',(sx,0,0)); face(g,np.stack([Q+[sx*.4,0,.5],Q+[-sx*1.6,0,.5]],1),'white',UP)
    r_=np.array([(x,0,h+lift(x)*.65+1.) for x in X]); [box(g,((a+b)/2),(np.linalg.norm(b-a)+.3,2.2,2.8),0,I['white'],T=None) for a,b in zip(r_[:-1],r_[1:])]; [box(g,(s*w*.505,0,h+3.6),(2.4,2.6,6.),0,I['white']) for s in(-1,1)]
    for s in(-1,1): m=M(); extrude(m,np.array([(-d*.44,za+2),(d*.44,za+2),(d*.2,h*.70),(0,h-1.6),(-d*.2,h*.70)]),1.,I['white'],T=frame((s*w*.43,0,0),(0,s,0),(-s,0,0),(0,0,1))); g.merge(m)
    return S,None,[]
def gyeore_tower(h=51.3):
    """monument of two pairs of tall blades that close towards the top"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(17,-1),(17,.5),(15.5,.5),(15.5,1.)],40,I['granite'],smooth=False)
    for s in(-1,1):
        for y in(-1,1): z=np.linspace(0,1,9); o=lambda q:2.6+5.8*(1-q)**1.8; i=lambda q:1.0+1.6*(1-q)**2.; P_=np.r_[np.c_[[s*o(q) for q in z],z*h*(1 if y<0 else .97)],np.c_[[s*i(q) for q in z[::-1]],z[::-1]*h*(1 if y<0 else .97)]]; P_=P_ if area(P_)>0 else P_[::-1]; extrude(g,P_,2.1,I['granite'],T=T((0,y*2.6,.8)))
        box(g,(s*2.0,0,h*.5),(1.0,3.6,h*.94),0,I['granite'])
    return S,None,[]
def showring(r=21.,h=47.):
    """steel ring standing in the water for the evening show"""
    S=H.Scene(); g=S.g('b'); a=np.linspace(0,2*np.pi,57); zc=h-r-1.2
    for y in(-1.5,1.5): Q=np.c_[np.cos(a)*r,0*a+y,zc+np.sin(a)*r]; [rod(g,p,q,.75,'white',7) for p,q in zip(Q[:-1],Q[1:])]
    for i in range(0,56,2): [rod(g,(np.cos(a[i])*r,-1.5,zc+np.sin(a[i])*r),(np.cos(a[i+1])*r,1.5,zc+np.sin(a[i+1])*r),.22,'steel',4)]
    for s in(-1,1): rod(g,(s*r*.62,0,zc-r*.78),(s*r*.95,0,-3),1.0,'white',8)
    lathe(g,[(26,-3),(26,.9),(25,.9)],48,I['concrete'],smooth=False); box(g,(0,0,1.6),(20,7,2.6),0,I['steel']); return S,None,[]
def spacewalk(posts,steps=717,ease=35.):
    """steel stair that runs over one bent tube in a closed course: a wide bend, a coil, an upright loop that nobody can walk and two more bends, on round posts. Middle of the tube in metres over the lawn, read by eye from photographs from above and from the lawn, not surveyed.
    posts: [x, y, ground, stayed with cables]. `ease`: steepest slope (degrees) at which the treads still lie level"""
    from scipy.interpolate import CubicSpline
    S=H.Scene(); g=S.g('b'); K=np.array([(19.7,14.4,7.4),(17.6,17.6,8),(15.2,20.3,9.5),(12.2,21.7,11.6),(8.9,21.6,13.5),(5.6,20.2,15.2),(2.7,17.9,16.2),(0.1,15,16.3),(-2.6,12.4,15.2),(-5.5,11.1,12.9),(-8.3,10.9,10.2),(-11,11.7,7.6),(-13.6,13.7,5.5),(-15.8,16.8,4.7),(-17.6,20.2,5.5),(-19.2,23.1,7.6),(-21.6,25.4,9.6),(-25,26.4,11.1),(-28.5,25.3,12.4),(-31.1,22.6,13.4),(-32,18.9,14.1),(-31.3,15.1,14.4),(-29.6,11.6,14.3),(-27.3,8.5,13.9),(-24.4,5.9,13.2),(-21.1,4,12.4),(-17.6,2.6,11.4),(-13.9,1.8,10.5),(-10.1,1.8,9.6),(-6.4,3,8.9),(-3.1,5,8.3),(0.3,6.9,7.8),(3.7,7.2,8),(6.8,5.2,8.9),(8.6,2,10.6),(8.8,-1.6,13.2),(7.7,-4,16.8),(6.7,-2.8,20.7),(4.4,0.2,22.3),(2.1,3.2,20.7),(1.1,4.4,17),(0.7,3.4,13.4),(0.8,0.7,10.3),(1.5,-2.6,7.7),(3.3,-6.2,5.8),(6.4,-9.7,5.3),(9.8,-12.6,6),(12.6,-15.1,7.1),(14.9,-18.1,8.3),(15.9,-21.7,9.3),(15.4,-25.5,10),(13.5,-28.8,10.6),(10.3,-31,11.2),(6.6,-31.9,11.7),(2.8,-31.4,12.2),(-0.5,-29.3,12.7),(-2.9,-26.3,13.2),(-4.3,-22.7,13.9),(-4.5,-18.9,14.6),(-3.3,-15.4,15.6),(-0.7,-12.6,16.4),(2.8,-11,16.9),(6.7,-10.7,16.9),(10.6,-10.9,16.5),(14.5,-10.8,16.1),(18.2,-9.9,15.9),(21.7,-8,16),(24.3,-5.2,16.2),(25.7,-1.6,16.1),(25.6,2.3,15.6),(24.3,5.9,14.8),(22.1,8.9,13.8),(18.9,10.8,12.6),(15.2,10.6,11.6),(12.2,8.3,11),(10.6,4.8,10.7),(11.7,1.1,10.5),(14.7,-1.4,10.4),(18.5,-2,10.2),(21.6,0.1,9.9),(23.1,3.6,9.3),(22.9,7.4,8.5),(21.6,11,7.6)],float); A=np.r_[K,K[:1]]; f=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))],A,bc_type='periodic'); t=np.linspace(0,f.x[-1],6000); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f(t),axis=0),axis=1))]; n=steps; t=np.interp(np.arange(n)/n*l[-1],l,t); C=f(t); d=f(t,1); d/=np.linalg.norm(d,axis=1)[:,None]; e=l[-1]/n
    a,b=(int(np.argmin(np.linalg.norm(C-K[k],axis=1))) for k in(34,42)); m=K[35:42].mean(0)*[1,1,0]+[0,0,17.]; k=np.arange(n); w=np.clip((k-a+9)/14,0,1)*np.clip((b+9-k)/14,0,1); w=(w*w*(3-2*w))[:,None]; q=m-C; V=UP*(1-w)+q/np.linalg.norm(q,axis=1)[:,None]*w; V-=d*(V*d).sum(1)[:,None]; V=gaussian_filter1d(V,2.,axis=0,mode='wrap'); V-=d*(V*d).sum(1)[:,None]; V/=np.linalg.norm(V,axis=1)[:,None]; B=np.cross(d,V)
    def pipe(P_,U,W,r,seg,mat,close=True,skip=None):   # round bar along P_ with the cross axes U, W
        c=np.arange(seg)/seg*2*np.pi; N_=len(P_); Q=P_[:,None]+U[:,None]*(np.cos(c)*r)[None,:,None]+W[:,None]*(np.sin(c)*r)[None,:,None]; L=np.arange(N_)*e; F=[];uv=[]
        for i in range(N_ if close else N_-1):
            if skip is not None and skip[i]: continue
            o=(i+1)%N_
            for j in range(seg): h=(j+1)%seg; F.append([i*seg+j,o*seg+j,o*seg+h,i*seg+h]); uv.append([(L[i],j*.1),(L[i]+e,j*.1),(L[i]+e,j*.1+.1),(L[i],j*.1+.1)])
        g.add(Q.reshape(-1,3),F,uv,I[mat],.5,True)
    pipe(C,V,B,.2025,14,'zincsteel'); T_=C+V*.46; hw=.64   # the treads stand on brackets over the tube
    foot=np.array([(1.2,9.5,.75),(2.6,9.85,2.2),(4.2,10.3,3.6),(6.1,10.8,4.75),(8.4,11.4,5.75),(11.,12.1,6.55),(13.8,12.8,7.2),(16.6,13.6,7.6),(19.0,14.2,7.86)]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(foot,axis=0),axis=1))]; ga=CubicSpline(u,foot); land=np.linalg.norm(C[:,:2]-foot[-1,:2],axis=1)<1.25
    step=M()   # one tread: a grating in a frame, on a folded plate that closes round the tube
    step.add([(-.215,-hw,0),(.215,-hw,0),(.215,hw,0),(-.215,hw,0)],[[0,1,2,3]],[[(0,0),(.43,0),(.43,2*hw),(0,2*hw)]],I['stepgrate'],.5); step.add([(-.215,-hw,-.005),(.215,-hw,-.005),(.215,hw,-.005),(-.215,hw,-.005)],[[3,2,1,0]],[[(0,2*hw),(.43,2*hw),(.43,0),(0,0)]],I['stepgrate'],.5)
    for x in(-.215,.215): plain_box(step,(x,0,-.02),(.012,2*hw,.055),I['zincsteel'],.5,0,None)
    for y in(-hw,hw): plain_box(step,(0,y,-.02),(.43,.012,.055),I['zincsteel'],.5,0,None)
    for x,y in((-.15,.0),(.15,.0)): v=np.array([(x,-hw+.03,-.04),(x,hw-.03,-.04),(x*.9,.17,-.40),(x*.9,-.17,-.40)]); step.add(np.r_[v-[.004,0,0],v+[.004,0,0]],[[0,3,2,1],[4,5,6,7]],[[(0,0)]*4]*2,I['stepgrate'],.5)
    for y in(-1,1): v=np.array([(-.15,y*(hw-.03),-.04),(.15,y*(hw-.03),-.04),(.135,y*.17,-.40),(-.135,y*.17,-.40)]); step.add(np.r_[v,v],[[0,1,2,3],[7,6,5,4]],[[(0,0)]*4]*2,I['stepgrate'],.5)
    S.lib['skystep']=('m',step); c=np.arcsin(np.clip(d[:,2],-1,1)); c=np.clip(c,-np.radians(ease),np.radians(ease))[:,None]; X=d*np.cos(c)-V*np.sin(c); Z=V*np.cos(c)+d*np.sin(c); S.put('skystep',[frame(T_[i],X[i],np.cross(Z[i],X[i]),Z[i]) for i in range(n)])
    pick=M()   # three thin bars of the railing
    for i in(-1,0,1): lathe(pick,[(.0075,.07),(.0075,1.03)],3,I['zincsteel'],c=(i*e/3,0,0),cap=False)
    post=M(); plain_box(post,(0,0,.52),(.075,.014,1.36),I['zincsteel'],.5,0,None); S.lib['skypick']=('m',pick); S.lib['skypost']=('m',post)
    for y in(-1,1):   # y=1 is the left side of the walk
        E=T_-B*y*hw; gap=land if y==1 else np.zeros(n,bool); S.put('skypick',[frame(E[i],d[i],-B[i],V[i]) for i in range(n) if not gap[i]]); S.put('skypost',[frame((E[i]+E[(i+1)%n])/2,d[i],-B[i],V[i]) for i in range(0,n-1,3) if not gap[i]])
        for z,r,s_ in((1.20,.024,6),(1.03,.011,3),(.07,.011,3)): pipe(E+V*z,V,B,r,s_,'zincsteel',skip=gap)
    pipe(T_+B*(hw-.045)+V*.93,V,B,.024,4,'ledline')
    # access stair between two curved steel plates
    m=64; L_=np.linspace(0,u[-1],m); P_=ga(L_); h=ga(L_,1)*[1,1,0]; h/=np.linalg.norm(h,axis=1)[:,None]; N=np.c_[-h[:,1],h[:,0],np.zeros(m)]; w=np.interp(L_,[0,3,u[-1]],[1.30,1.12,.84])[:,None]
    for i in range(1,m): plain_box(g,(0,0,-.02),(.30,2*w[i,0],.035),I['zincsteel'],.5,0,frame(P_[i],h[i],N[i],UP))
    for y in(-1,1):
        E=P_+N*w*y; lo=E-UP*np.interp(L_,[0,1.2,u[-1]],[.10,.40,.40])[:,None]; hi=E+UP*.10
        for o in(-.012,.012): face(g,np.stack([lo+N*o,hi+N*o],1),'zincsteel',N[0]*np.sign(o),smooth=True)
        face(g,np.stack([hi-N*.012,hi+N*.012],1),'zincsteel'); face(g,np.stack([lo-N*.012,lo+N*.012],1),'zincsteel',-UP); D=np.gradient(E,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; O=np.cross(D,N); O*=np.sign(O[:,2])[:,None]
        for z,r,s_ in((1.15,.024,6),(1.0,.011,3),(.14,.011,3)): pipe((E+UP*z)[:-2],O[:-2],N[:-2],r,s_,'zincsteel',close=False)
        [rod(g,E[i]+UP*.1,E[i]+UP*1.15,.022,'zincsteel',4) for i in range(1,m-2,3)]; [rod(g,E[i]*(1-k)+E[i+1]*k+UP*.14,E[i]*(1-k)+E[i+1]*k+UP*1.,.0075,'zincsteel',3) for i in range(m-3) for k in(0,.33,.67)]
    ax=np.array([.6,-.8,0.])
    for x,y,z,stay in posts:   # round posts with a collar under the tube, on concrete feet
        i=np.where(V[:,2]>.5,np.hypot(C[:,0]-x,C[:,1]-y),99.); near=np.flatnonzero(i<i.min()+.35); i=near[np.argmin(C[near,2])]; x,y=C[i,:2]; h=C[i,2]-.16; lathe(g,[(.205,z-.4),(.205,h-.62)],14,I['zincsteel'],c=(x,y,0),cap=False); lathe(g,[(.205,h-.62),(.245,h-.62),(.245,h-.56),(.19,h-.56),(.19,h)],14,I['zincsteel'],c=(x,y,0),cap=False); b=M(); box(b,(x,y,z+.02),(1.3,1.3,.66),.03,I['greypaver'],.5); b.uv=[np.full((len(u),2),(.15,.04)) for u in b.uv]; g.merge(b)
        if stay:
            for q in(-1,1): p=np.array([x,y,h-.9]); r=np.array([x,y,z])+ax*q*(4.6 if q*stay>0 else 2.4); rod(g,p,r+UP*.25,.016,'blackmetal',4); rod(g,r-UP*.2,r+UP*.3,.05,'zincsteel',6)
    return S,None,[]
def skygarden(ground,paths=(),holes=(),seats=(),mound=None,shrubs=(),shelter=None,z0=-78.,cell=12.,seed=5):
    """lawn round a sculpture on a hilltop: walks of grey paving blocks laid on the ground that is drawn, curved granite seats that hold the lawn up in steps, a grass mound, clipped shrubs in rings of stone and a flat roofed shelter.
    ground: heights at the corners of the drawn triangles from (z0, z0) on, one list for each step to the east. seats: lines, the lower lawn to their right. mound, shelter: [x, y, length, width, turn in degrees, height]"""
    from shapely.geometry import Polygon,LineString; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); G=np.asarray(ground,float); n=len(G)
    def at(v):
        v=np.atleast_2d(np.asarray(v,float)); p=(v[:,:2]-z0)/cell; i=p.astype(int).clip(0,n-2); u,w=(p-i).T; a,b,c,d=G[i[:,0],i[:,1]],G[i[:,0]+1,i[:,1]],G[i[:,0]+1,i[:,1]+1],G[i[:,0],i[:,1]+1]; return np.where(u>=w,a+u*(b-a)+w*(c-b),a+u*(c-d)+w*(d-a))
    U=unary_union([Polygon(q).buffer(0) for q in paths]).buffer(.6).buffer(-.6).difference(unary_union([Polygon(q).buffer(0) for q in holes])).simplify(.04)
    for i in range(n-1):
        for j in range(n-1):
            q=[(z0+cell*(i+a),z0+cell*(j+b)) for a,b in((0,0),(1,0),(1,1),(0,1))]
            for k in((0,1,2),(0,2,3)):
                P=Polygon([q[t] for t in k]).intersection(U)
                for v in getattr(P,'geoms',[P]):
                    if v.geom_type!='Polygon' or v.area<.02: continue
                    E,F=np.array(v.exterior.coords)[:-1],[np.array(h.coords)[:-1] for h in v.interiors]; t,V=tri(E,F); V=np.asarray(V,float)[:,:2]; t=[[int(a) for a in (f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])>0 else f[::-1])] for f in t]; g.add(np.c_[V,at(V)+.06],t,[[(V[a][0]*.5+.01,V[a][1]*.25+.01) for a in f] for f in t],I['greypaver'],.5)
    for v in getattr(U,'geoms',[U]):
        for q in(v.exterior,*v.interiors): C=run(np.array(q.coords),1.5)[1]; z=at(C); g_=np.stack([np.c_[C[:,:2],z+.06],np.c_[C[:,:2],z-.2]],1); c=np.gradient(C,axis=0); face(g,g_,'greypaver',np.c_[c[:-1,1],-c[:-1,0],np.zeros(len(C)-1)][:,None]*(1 if q.is_ccw else -1))
    for q,h in seats:
        _,C,d,N=run(smooth_line(q),.8); e=np.minimum(np.arange(len(C)),np.arange(len(C))[::-1])*np.linalg.norm(C[1]-C[0])/2.4; e=np.clip(e,0,1); e=e*e*(3-2*e); z=gaussian_filter1d(at(C),4,mode='nearest')+(h+.04)*e-.04; W=.42; a=np.c_[C[:,:2],z]; b=a-N*W
        face(g,np.stack([a,b],1),'greypaver',uv=np.stack(np.meshgrid(np.arange(len(C))*.8,[0,W],indexing='ij'),-1)); face(g,np.stack([b,b-UP*1.1],1),'greypaver',-N[:-1,None],uv=np.stack(np.meshgrid(np.arange(len(C))*.8,[1,2.1],indexing='ij'),-1)); [face(g,np.array([[a[k],b[k]],[a[k]-UP*1.1,b[k]-UP*1.1]]),'greypaver',s*d[k]) for k,s in((0,-1),(-1,1))]
        w=np.array([0,1.,2.2,3.6]); f=lambda t:1-t*t*(3-2*t); B=np.stack([np.c_[C[:,:2]+N[:,:2]*k,at(C+N*k)*(1-f(k/3.6))+(z-.03)*f(k/3.6)-.05*(k/3.6)] for k in w],1); face(g,B,'ground',smooth=True)
    if mound:
        x,y,a,b,t,h=mound; t=np.radians(t); k=np.arange(28)/28*2*np.pi; R_=np.array([(1.,-.05),(.86,.42),(.6,.80),(.3,.97),(.0,1.)]); X=[np.c_[x+np.cos(k)*np.cos(t)*a/2*q-np.sin(k)*np.sin(t)*b/2*q,y+np.cos(k)*np.sin(t)*a/2*q+np.sin(k)*np.cos(t)*b/2*q] for q,_ in R_]; B=np.stack([np.c_[c,at(c)+h*u] for c,(_,u) in zip(X,R_)],0); B=np.concatenate([B,B[:,:1]],1); face(g,B,'ground',smooth=True)
    for x,y,s in shrubs:
        z=float(at((x,y))[0]); lathe(g,[(.62,z),(.62,z+.16),(.50,z+.16),(.50,z+.10)],14,I['granite'],c=(x,y,0),cap=False); lathe(g,[(.5,z+.1),(.01,z+.11)],14,I['bark'],c=(x,y,0),cap=False); [tuft(g,np.array([x,y,z+.55*s])+v/np.linalg.norm(v)*r.uniform(.2,.46)*s*[1,1,1.1],.15*s,'leaf2',r) for v in r.normal(size=(90,3))]
    if shelter:
        x,y,a,b,t,h=shelter; z=float(at((x,y))[0]); W=T((x,y,z),rz=np.radians(t)); box(g,(0,0,h),(a,b,.22),.01,I['blackmetal'],T=W); box(g,(0,0,h-.16),(a-.3,b-.3,.10),.0,I['timber'],T=W); [box(g,(u*(a/2-.35),v*(b/2-.3),h/2),(.14,.14,h),0,I['blackmetal'],T=W) for u in(-1,-.33,.33,1) for v in(-1,1)]; [box(g,(u*a*.25,v*b*.12,.44),(a*.34,.45,.07),.0,I['timber'],T=W) for u in(-1,1) for v in(-1,1)]; [box(g,(u*a*.25+k*a*.13,v*b*.12,.2),(.08,.36,.42),.0,I['blackmetal'],T=W) for u in(-1,1) for v in(-1,1) for k in(-1,1)]
    return S,None,[]
def smooth_line(q,k=6):
    """a line drawn with a few points made into a curve"""
    from scipy.interpolate import CubicSpline
    q=np.asarray(q,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; return CubicSpline(u,q)(np.linspace(0,u[-1],k*len(q)))
def coaster(path,h=56.,mat='pine'):
    """wooden roller coaster over its mapped course. The heights are drawn from the known top, not surveyed"""
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(path,4.5); u=s/s[-1]; z=np.where(u<.14,4+(h-4)*(u/.14),5+(h*.80-5)*(1-.62*u)*(.5+.5*np.cos((u-.14)/.86*2*np.pi*7.5))**1.15); z=np.where(u>.96,4.,z); C[:,2]=gaussian_filter1d(z,1.2)
    for e in(-.8,.8): E=C+N*e; [rod(g,p,q,.13,'white',4) for p,q in zip(E[:-1],E[1:])]
    slab(g,C-[0,0,.15],N,2.6,.35,mat)
    for i in range(0,len(C),1):
        L_,R_=C[i]+N[i]*(1.4+C[i,2]*.07),C[i]-N[i]*(1.4+C[i,2]*.07); t1,t2=C[i]+N[i]*1.2,C[i]-N[i]*1.2; L_[2]=R_[2]=-6.; rod(g,L_,t1,.16,mat,4); rod(g,R_,t2,.16,mat,4)
        for k in np.arange(4,C[i,2]-1,5.5): q=(k+6)/(C[i,2]+6); rod(g,L_+(t1-L_)*q,R_+(t2-R_)*q,.10,mat,3)
        if i+1<len(C) and i%2==0 and C[i,2]>6: rod(g,L_*[1,1,0],(C[i+1]+N[i+1]*1.4)*[1,1,.96],.10,mat,3)
    return S,None,[]
def cableway(rope,posts,gap=70.,color='orangered',off=3.2,chair=False,cab=1.):
    """cable car line. rope: points (x, y, z) at the pylon heads; posts: (x, y, ground, head)"""
    S=H.Scene(); g=S.g('b'); p=np.asarray(rope,float)
    for x,y,z0,z1 in posts: (mast(g,x,y,z0-2,z1,min(9.,max(1.6,(z1-z0)*.14)),'steel') if z1-z0>16 else lathe(g,[(.5,z0-2),(.35,z1)],10,I['steel'],c=(x,y,0))); d=(p[-1]-p[0])*[1,1,0]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0],0]); beam_=n*(off+1); rod(g,np.array([x,y,z1])-beam_,np.array([x,y,z1])+beam_,.35,'steel',5)
    for e in(-1,1):
        Q=[]
        for a,b in zip(p[:-1],p[1:]): L=np.hypot(*(b-a)[:2]); u=np.linspace(0,1,max(4,int(L/25))+1)[:-1]; d=(b-a)*[1,1,0]/L; n=np.array([-d[1],d[0],0]); Q+=[a+(b-a)*k+n*e*off-UP*L*.035*4*k*(1-k) for k in u]
        Q=np.array(Q+[p[-1]+n*e*off]); [rod(g,a,b,.07,'blackmetal',4) for a,b in zip(Q[:-1],Q[1:])]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
        for v in np.arange(gap*(.4 if e>0 else .8),L[-1]-8,gap):
            c=np.array([np.interp(v,L,Q[:,i]) for i in range(3)]); i=int(np.searchsorted(L,v))-1; t=(Q[i+1]-Q[i])*[1,1,0]; W=T(c,rz=np.arctan2(t[1],t[0]))
            if chair: rod(g,c,c-UP*2.4,.05,'steel',4); box(g,(0,0,-2.6),(.6,1.7,.12),0,I[color],T=W); box(g,(-.28,0,-2.2),(.08,1.7,.7),0,I[color],T=W)
            else: rod(g,c,c-UP*2.6*cab,.08,'steel',4); [box(g,(0,0,z*cab),(2.3*cab,2.1*cab,b*cab),0,I[m],T=W) for z,b,m in((-4.4,.9,color),(-3.45,1.1,'glass'),(-2.75,.35,color))]
    return S,None,[]
def station(w=40.,d=24.,h=13.,color='white'):
    """cable car station: open hall under a curved metal roof"""
    S=H.Scene(); g=S.g('b'); box(g,(0,0,h*.2),(w,d,h*.44),0,I[color]); box(g,(0,-d/2-.05,h*.2),(w*.86,.2,h*.26),0,I['glass']); t=np.linspace(0,1,13); X=(t-.5)*w*1.1; Z=h*.78+h*.26*np.sin(np.pi*t)**.7; P_=np.stack([np.c_[X,0*X+y,Z] for y in(-d*.6,d*.6)]); face(g,P_,'panel',smooth=True); face(g,P_-UP*.5,'white',-UP,smooth=True); [rod(g,(x,y,h*.4),(x,y,np.interp(x,X,Z)),.3,'steel',6) for x in np.linspace(-w*.45,w*.45,6) for y in(-d*.45,d*.45)]; return S,None,[]
def train(cars=4):
    """steam engine with its tender and passenger cars on a length of track, along x"""
    S=H.Scene(); g=S.g('b'); L=16+cars*19; [box(g,(L/2-12,s*.72,.24),(L+20,.09,.16),0,I['steel']) for s in(-1,1)]; [box(g,(x,0,.10),(.24,2.5,.16),0,I['pine']) for x in np.arange(-22,L-1,.9)]
    X=lambda x0,x1,r,z,mat='blackmetal':lathe_x(g,x0,x1,r,z,mat); X(-9.5,-1.2,.92,2.35); X(-10.2,-9.5,.98,2.35); box(g,(.4,0,2.5),(3.2,2.8,2.9),0,I['blackmetal']); box(g,(.4,0,4.05),(3.8,3.1,.18),0,I['blackmetal']); [box(g,(.4,s*1.41,3.1),(1.6,.04,.9),0,I['glass']) for s in(-1,1)]
    lathe(g,[(.32,3.1),(.26,4.3),(.40,4.4)],12,I['blackmetal'],c=(-8.8,0,0)); lathe(g,[(.42,3.1),(.40,3.7),(.1,3.95)],12,I['blackmetal'],c=(-6.2,0,0)); box(g,(-4.6,0,1.25),(11,2.2,.35),0,I['blackmetal']); [wheel_(g,x,s*.78,.72,'orangered') for x in(-7.2,-5.4,-3.6) for s in(-1,1)]; [wheel_(g,x,s*.78,.42,'orangered') for x in(-9.6,.6) for s in(-1,1)]; box(g,(6,0,2.1),(6.4,2.7,2.2),0,I['blackmetal']); [wheel_(g,x,s*.78,.42,'orangered') for x in(4,5.6,7.2,8.4) for s in(-1,1)]
    for i in range(cars):
        x=20+i*19; box(g,(x,0,2.3),(18,2.8,2.5),.05,I['navy']); box(g,(x,0,1.3),(18.05,2.84,.5),0,I['white']); P_=np.array([[(x+u*9.1,np.sin(a)*1.45,3.5+np.cos(a)*.6) for u in(-1,1)] for a in np.linspace(-np.pi/2,np.pi/2,9)]); face(g,P_,'steel',UP,smooth=True); [box(g,(x+u,s*1.42,2.75),(1.3,.04,.95),0,I['glass']) for u in np.arange(-7,7.1,2.) for s in(-1,1)]; [wheel_(g,x+u,s*.78,.45,'blackmetal') for u in(-7,-5,5,7) for s in(-1,1)]
    return S,None,[]
def lathe_x(g,x0,x1,r,z,mat): m=M(); lathe(m,[(r,0),(r,x1-x0)],20,I[mat]); g.merge(m,frame((x0,0,z),(0,0,-1),(0,1,0),(1,0,0)))
def wheel_(g,x,y,r,mat): m=M(); lathe(m,[(r,0),(r,.14)],16,I[mat]); g.merge(m,frame((x,y-.07,r+.3),(1,0,0),(0,0,-1),(0,1,0)))
def bowers(n=14,w=6.4,h=5.2,step=4.4):
    """walk under arches of climbing roses, along y"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(5); t=np.linspace(0,np.pi,15); box(g,(0,0,.05),(w+3,n*step+4,.12),0,I['slab'])
    for i in range(n):
        y=(i-(n-1)/2)*step
        for dy in(-.5,.5): Q=np.array([(-w/2,y+dy,0),*[(-np.cos(a)*w/2,y+dy,h-w/2+np.sin(a)*w/2) for a in t],(w/2,y+dy,0)]); [rod(g,a,b,.07,'white',4) for a,b in zip(Q[:-1],Q[1:])]
        for a in np.r_[np.linspace(0,np.pi,24)]:
            for _ in range(3): c=np.array([-np.cos(a)*(w/2+.1),y+r.uniform(-.7,.7),h-w/2+np.sin(a)*(w/2+.1)])+r.normal(size=3)*.18; tuft(g,c,.42,'leaf' if r.random()<.65 else 'bloomr',r)
        for s in(-1,1):
            for z in np.arange(.3,h-w/2,.55): tuft(g,(s*(w/2+r.uniform(-.1,.3)),y+r.uniform(-.7,.7),z),.45,'leaf' if r.random()<.7 else 'bloomr',r)
    return S,None,[]
def tuft(g,c,s,mat,r):
    n=r.normal(size=3); n/=np.linalg.norm(n); n=n*[1,1,np.sign(n[2]) or 1]+[0,0,.35]; n/=np.linalg.norm(n); u=np.cross(n,r.normal(size=3)); u/=np.linalg.norm(u); w=np.cross(n,u)*s; u=u*s; c=np.asarray(c,float); g.add([c-u-w,c+u-w,c+u+w,c-u+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],r.random())
def redarch(h=17.,mat='orangered'):
    """red steel sculpture of leaning tubes that meet at the top"""
    S=H.Scene(); g=S.g('b'); t=np.linspace(0,1,14)
    for x,y,b,r in((-7,-1.5,.9,1.),(-5.4,2,.6,.8),(7,1.5,.9,1.),(5.2,-2,.6,.8),(1.,0,1.6,.9)): P_=np.c_[x*(1-t**1.7)+(.4 if x<0 else -.4)*t,y*(1-t),h*(.86 if abs(x)<6 else 1.)*np.sin(t*np.pi/2)**.9]; [rod(g,a,c,r*(1-.25*k),mat,14) for a,c,k in zip(P_[:-1],P_[1:],t)]
    return S,None,[]

# rock
def scarp(path,foot,top,kind='joint',cell=1.3,seed=3,back=9.,jag=1.):
    """rock face along a path whose right-hand side is the low side. kind: joint (granite), strata (thin beds), column (cooled lava)"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); s,C,d,N=run(path,cell); n=len(s); fz=np.interp(s,np.linspace(0,s[-1],len(foot)),foot); tz=np.interp(s,np.linspace(0,s[-1],len(top)),top); k=int(np.clip((tz-fz).max()/ (.7 if kind=='strata' else 1.1),10,46)); v=np.linspace(0,1,k)[:,None]; f=lambda q:(lambda w:w/(w.std()+1e-9))(gaussian_filter(r.normal(size=(k,n)),q)); big=f((k*.3,9)); mid=f((k*.12,3.)); fine=f((1.,1.)); end=np.clip(np.minimum(s,s[-1]-s)/14,0,1)**.6
    if kind=='strata': bed=np.repeat(r.normal(size=k//2+1),2)[:k,None]; o=1.5*big+.55*bed+.22*mid+.10*fine+3.2*(1-v)**1.4
    elif kind=='column': c=np.repeat(r.normal(size=n//2+1),2)[:n]; tz=tz+c*jag*1.3; cut=np.floor(f((k*.10,1.2))*1.3)/1.6; o=1.0*big+c*.7+.35*cut[:, (np.arange(n)//2)*2]+1.6*(1-v)
    else: jt=np.round(f((k*.45,1.5))*1.3)/1.3; led=(np.floor(v*7+big*.5)/7-v)*8; o=2.4*big+1.1*mid-.8*np.abs(jt)+led+.25*fine+5.2*(1-v)**1.3; tz=tz+gaussian_filter1d(r.normal(size=n),2.2)*2.4*jag
    o=o*end; Z=fz-2.5+(np.maximum(tz-fz,1.)*end+2.5)*v+(0 if kind!='joint' else mid*.35*(v*(1-v)*4)*end); P_=np.stack([C[:,0]-N[:,0]*o,C[:,1]-N[:,1]*o,Z],2); face(g,P_,'cliff',-N[:-1]); a=P_[-1]; b_=gaussian_filter1d(a,6,axis=0,mode='nearest'); cap=np.stack([a,b_+N*2.4+UP*.4,b_+N*back*.6-UP*.6,b_+N*back-UP*3.6]); face(g,cap[:2],'cliff'); face(g,cap[1:],'lawn')
    for _ in range(int(s[-1]/3.2) if kind!='column' else int(s[-1]/2)): j=r.integers(1,n-1); b=r.uniform(.5,1.9); p=P_[0,j]*[1,1,0]-N[j]*r.uniform(0,7)+UP*(fz[j]-.3); m=M(); lathe(m,[(b,-.8),(b*1.05,b*.25),(b*.7,b*.62),(b*.12,b*.78)],7,I['cliff'],smooth=False); g.merge(m,T(p,rz=r.random()*6,s=(1,r.uniform(.6,1),1)))
    return S,None,[]
def pillars(path,h=12.,w=1.7,rows=3,seed=5,lean=.05):
    """standing columns of cooled lava with five or six sides, cracked across and broken off at different heights"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); s,C,d,N=run(path,w*1.02)
    for k in range(rows):
        for i in range(len(s)):
            e=np.sin(np.pi*np.clip(i/(len(s)-1),.04,.96))**.5; hh=h*e*(.66+.13*k)*r.uniform(.72,1.12)
            if r.random()<.10: continue
            n=int(r.integers(5,7)); c=C[i]+N[i]*(k*w*.95+r.uniform(-.2,.2)); a0=r.random()*6; z=-1.5; tx,ty=r.normal(size=2)*lean; j=r.random()
            while z<hh: l=min(hh-z,r.uniform(1.6,4.2)); q=w*.56*r.uniform(.92,1.04); W=T((c[0]+tx*z+r.normal()*.04,c[1]+ty*z+r.normal()*.04,c[2]+z),rz=a0+r.normal()*.05); m=M(); lathe(m,[(q*.97,0),(q,.10),(q,l-.10),(q*.96,l)],n,I['cliff'],smooth=False,rnd=float(np.clip(j+r.normal()*.08,0,1))); g.merge(m,W); z+=l
    return S,None,[]
def stacks(peaks,seed=1,green=True):
    """tall sea stacks and islets, each a rough cone with vertical joints: [x, y, radius, height, stretch, turn]"""
    import landmarks as L; return L.rocks(peaks,seed=seed,green=green)
def cairns(at,seed=2):
    """cone-shaped towers of loose stones: [x, y, z of the foot, height]"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for x,y,z,h in at:
        b=h*r.uniform(.24,.31)+.35; k=max(6,int(h/.32)); prof=[]
        for i in range(k): u=i/k; q=b*(1-u)**.82+.13; prof+=[(q*r.uniform(.95,1.06),h*u),(q*r.uniform(.93,1.02),h*(i+.86)/k)]
        n=13 if h>3 else 9; a=np.arange(n+1)/n*2*np.pi; R=np.array([[p[0]]*(n+1) for p in prof])*(1+.09*np.c_[(w:=r.normal(size=(len(prof),n))),w[:,:1]]); P_=np.stack([x+R*np.cos(a),y+R*np.sin(a),np.repeat([[p[1]+z-.3] for p in prof],n+1,1)],2); face(g,P_,'cliff',away(P_,(x,y,z-h))); [box(g,(x,y,z-.3+h+.18*j),(.34-.07*j,.30-.06*j,.17),.02,I['cliff'],None,0,None) for j in range(3)]
    return S,None,[]
def isle(ring,tops,cell=4.,steep=16.,seed=4,rough=1.,mat='cliff',low=2.,cap=None):
    """rock island or crag inside a mapped outline: sheer sides, ridges between the listed tops [x, y, height, spread], teeth along the rim"""
    import landmarks as L; r=np.random.default_rng(seed); nz={}
    def noise(X,Y,w):
        if w not in nz: nz[w]=gaussian_filter(r.normal(size=(96,96)),1.6,mode='wrap'); nz[w]/=nz[w].std()
        from scipy.ndimage import map_coordinates; return map_coordinates(nz[w],[(X/w)%95,(Y/w)%95],order=1,mode='wrap')
    def f(t,X,Y,D):
        h=np.full(X.shape,float(low)); 
        for x,y,z,s in tops: d=np.hypot(X-x,Y-y)/s; h=np.maximum(h,low+(z-low)*np.exp(-np.abs(d)**1.5*.9))
        e=np.clip(D/steep,0,1)**.62; k=np.clip(h/30,.15,1.)*rough; return h*e*(1+.10*noise(X,Y,9.)*k)+k*(2.6*noise(X,Y,5.)+1.5*np.abs(noise(X,Y,2.6)))*np.clip(D/cell/2,0,1)
    S=H.Scene(); S.m['b']=L.field(ring,cell,f,mat,-4.); return S,None,[]
def horn(ring,tops,base,cell=6.,seed=4,rough=1.,mat='cliff',power=2.6,rim=0.):
    """bare rock dome that grows out of sloping ground. tops: [x, y, height above the ground there, spread]; base: ground heights as [x0, y0, step, nx, ny, values by x then y]"""
    import landmarks as L; from scipy.ndimage import map_coordinates; r=np.random.default_rng(seed); nz={}; x0,y0,st,nx,ny,v=base; G=np.array(v,float).reshape(int(nx),int(ny)); at=lambda X,Y:map_coordinates(G,[(np.atleast_1d(X)-x0)/st,(np.atleast_1d(Y)-y0)/st],order=1,mode='nearest')
    def noise(X,Y,w):
        if w not in nz: nz[w]=gaussian_filter(r.normal(size=(96,96)),1.6,mode='wrap'); nz[w]/=nz[w].std()
        return map_coordinates(nz[w],[(X/w)%95,(Y/w)%95],order=1,mode='wrap')
    def f(t,X,Y,D):
        z=at(X,Y); h=np.zeros(X.shape)
        for x,y,q,s_ in tops: d=np.hypot(X-x,Y-y)/s_; h=np.maximum(h,(q+float(at(x,y)[0])-z)*np.clip(1-d**power,0,1)**.55)
        e=np.clip(D/(cell*2.2),0,1); return z-.8+rim*e+(h+rough*np.clip(h/12,.1,1)*(2.4*noise(X,Y,11.)+1.3*np.abs(noise(X,Y,5.))))*e
    S=H.Scene(); m=L.field(ring,cell,f,mat,-2.); lo=min(q[:,2].min() for q in m.v)
    for q in m.v: k=q[:,2]==-2.; q[k,2]=at(q[k,0],q[k,1])-2.5
    S.m['b']=m; return S,None,[]
def beds(at,seed=6,step=.62):
    """flower beds in bands of colour: [x, y, width, depth, turn in degrees, colours]. A round bed has depth 0"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for x,y,w,d,tu,cs in at:
        c,s=np.cos(np.radians(tu)),np.sin(np.radians(tu)); rd=d==0; d=d or w; n=len(cs); st=step*max(1.,(w*d/900)**.5)
        for u in np.arange(-w/2,w/2,st):
            for v in np.arange(-d/2,d/2,st):
                a,b=u+r.uniform(-.2,.2)*st,v+r.uniform(-.2,.2)*st; q=np.hypot(a,b)/(w/2)
                if rd and q>1: continue
                k=int(np.clip((q if rd else (b/d+.5+.10*np.sin(a/w*7)))*n,0,n-1)); m=cs[k]; h=r.uniform(.28,.5); tuft(g,(x+a*c-b*s,y+a*s+b*c,h),st*.62,m if r.random()<.74 else 'leaf',r)
    return S,None,[]
def oldtree(at,seed=3):
    """broad old zelkovas with a forked trunk and buttressed roots: [x, y, z of the foot, height, crown radius, trunk radius]"""
    S=H.Scene(); g=S.g('b')
    for k,(x,y,z,h,R,t) in enumerate(at):
        r=np.random.default_rng(seed+k); o=np.array([x,y,z],float); fork=h*r.uniform(.16,.22); tips=[]; lathe(g,[(t*1.55,-1.2),(t*1.25,.15),(t*1.0,.8),(t*.92,fork*.7),(t*.98,fork)],11,I['bark'],c=tuple(o),cap=False)
        for i in range(int(6+t*2)): a=i/(6+t*2)*6.283+r.normal()*.2; d=np.array([np.cos(a),np.sin(a),0]); rod(g,o+d*t*.8+[0,0,.55],o+d*t*r.uniform(1.8,2.6)+[0,0,-.25],t*.24,'bark',5)
        n=int(np.clip(4+t*1.6,4,7))
        for i in range(n):
            a=i/n*6.283+r.normal()*.22; d=np.array([np.cos(a),np.sin(a),0]); p=o+d*t*.42+[0,0,fork-.15]; e=o+d*R*r.uniform(.36,.52)+[0,0,h*r.uniform(.42,.56)]; rod(g,p,e,t*r.uniform(.36,.46),'bark',7)
            for j in range(4):
                b=a+(j-1.5)*.42+r.normal()*.1; d2=np.array([np.cos(b),np.sin(b),0]); f=e+d2*R*r.uniform(.24,.50)+[0,0,h*r.uniform(.02,.30)]; rod(g,e,f,t*.15,'bark',5); tips.append(f); tips.append((e+f)/2+[0,0,h*.07])
        tips+=[o+[r.normal()*R*.22,r.normal()*R*.22,h*r.uniform(.72,.86)] for _ in range(5)]; C=o+[0,0,h*.56]
        for f in tips:
            for _ in range(int(20+R*1.2)):
                q=r.normal(size=3); q/=np.linalg.norm(q); c=f+q*[1,1,.62]*R*.33*r.random()**.45; v=(c-C)/[R*1.02,R*1.02,h*.44]; L=np.linalg.norm(v); c=C+(c-C)/max(1,L); tuft(g,c,.16+R*r.uniform(.045,.075),'leaf',r)
    return S,None,[]
def grove(at,kind='birch',seed=9,h=(15,21)):
    """slender trunks standing close together: [x, y, z of the foot]. kind: birch, or willow for old trunks that stand in water"""
    S=H.Scene(); r=np.random.default_rng(seed)
    for v in range(3):
        m=M(); q=np.random.default_rng(20+v)
        if kind=='birch':
            lathe(m,[(.15,-1.),(.13,2),(.10,9),(.05,15.5),(.015,18)],7,I['birch'],cap=False)
            for i in range(26): z=q.uniform(9.5,17.6); a=q.random()*6.3; l=(18.6-z)*.24+.3; c=np.array([np.cos(a)*l*q.uniform(.2,1),np.sin(a)*l*q.uniform(.2,1),z]); rod(m,(0,0,z-.7),c,.018,'birch',3); [tuft(m,c+q.normal(size=3)*[.42,.42,.5],q.uniform(.45,.75),'leaf',q) for _ in range(8)]
        elif kind=='plum':
            for i in range(3): a=i*2.1+q.random(); rod(m,(0,0,-.5),(np.cos(a)*.5,np.sin(a)*.5,1.5),.11,'bark',5); [rod(m,(np.cos(a)*.5,np.sin(a)*.5,1.5),(np.cos(a+b)*1.5,np.sin(a+b)*1.5,2.7),.05,'bark',3) for b in(-.6,.1,.7)]
            for i in range(170): c=q.normal(size=3); c=c/np.linalg.norm(c)*q.uniform(.55,1.); tuft(m,(c[0]*2.1,c[1]*2.1,2.9+c[2]*1.15),q.uniform(.30,.48),'blossom',q)
        else:
            P_=[np.array([0,0,-1.5])]; 
            for i in range(6): P_.append(P_[-1]+[q.normal()*.32,q.normal()*.32,1.05])
            [rod(m,a,b,.40-.045*i,'bark',9) for i,(a,b) in enumerate(zip(P_[:-1],P_[1:]))]
            for i in range(13):
                a=i*2.4; b=P_[3+i%4]; e=b+[np.cos(a)*q.uniform(1.6,3.4),np.sin(a)*q.uniform(1.6,3.4),q.uniform(.8,2.6)]; rod(m,b,e,.10,'bark',5); [tuft(m,e+q.normal(size=3)*[.8,.8,.6],q.uniform(.5,.9),'leaf',q) for _ in range(20)]
        S.lib[f'{kind}{v}']=('m',m)
    for x,y,z in at: k=r.uniform(*h)/18 if kind=='birch' else r.uniform(.8,1.25)*(1.25 if kind=='plum' else 1); S.put(f'{kind}{r.integers(3)}',[T((x,y,z),rz=r.random()*6.3)@np.diag([k,k,k,1.])])
    return S,None,[]
def parasols(at,cols=('orangered','white','yellow','navy'),seed=4):
    """beach umbrellas with a mat below each: [x, y, z of the sand]"""
    S=H.Scene(); r=np.random.default_rng(seed)
    for c in cols: m=M(); rod(m,(0,0,-.3),(0,0,2.15),.03,'white',5); lathe(m,[(1.25,1.72),(.72,2.06),(.03,2.2)],12,I[c],smooth=False); lathe(m,[(1.25,1.71),(.03,2.12)],12,I['white'],smooth=False); box(m,(.5,.1,.04),(1.9,1.5,.05),0,I['white' if c!='white' else 'navy']); S.lib['parasol'+c]=('m',m)
    for x,y,z in at: S.put('parasol'+cols[r.integers(len(cols))],[T((x,y,z),rz=r.random()*6.3)])
    return S,None,[]
def hamlet(at,wall='white',roof='redroof',seed=8):
    """houses under steep gabled roofs: [x, y, z, long side, short side, turn in degrees, floors]"""
    import landmarks as L; S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for x,y,z,w,d,tu,n in at:
        W=T((x,y,z),rz=np.radians(tu)); h=2.9*n+.4; c=wall if r.random()<.72 else 'plaster'; box(g,(0,0,h/2-1),(w,d,h+2),0,I[c],T=W); L.pitched(g,w,d,h,d*.5*r.uniform(.78,1.),roof,.7,W,c); box(g,(r.uniform(-.3,.3)*w,d*.16,h+d*.36),(.8,.8,2.4),0,I['brickred'],T=W)
        for f in range(int(n)):
            for sd,l,o in((0,w,d),(np.pi,w,d),(np.pi/2,d,w),(-np.pi/2,d,w)):
                V=W@T(rz=sd); k=max(1,int(l/2.7))
                for i in range(k): X=(i+.5-k/2)*l/k; door=f==0 and sd==0 and i==k//2; box(g,(X,-o/2-.02,2.9*f+(1.15 if door else 1.75)),(1.1 if door else 1.25,.10,2.2 if door else 1.35),0,I['pine' if door else 'white'],T=V); box(g,(X,-o/2-.06,2.9*f+(1.15 if door else 1.75)),(.8 if door else 1.0,.10,1.9 if door else 1.1),0,I['wood' if door else 'glass'],T=V); (f or not door) and [box(g,(X+e*.95,-o/2-.06,2.9*f+1.75),(.5,.08,1.35),0,I['pine'],T=V) for e in(-1,1)]
        if n>1: V=W; box(g,(0,-d/2-.7,2.9),(w*.62,1.4,.16),0,I['pine'],T=V); [box(g,(0,-d/2-1.35,2.9+q),(w*.62,.06,.10),0,I['pine'],T=V) for q in(.35,.65,.95)]; [tuft(g,(V@np.array([u,-d/2-1.42,3.65,1]))[:3],.34,'bloomr' if r.random()<.6 else 'leaf2',r) for u in np.arange(-w*.3,w*.3,.32)]
    return S,None,[]
def jars(nx=22,ny=12,step=1.25,seed=3):
    """yard of earthenware jars in rows"""
    S=H.Scene(); r=np.random.default_rng(seed); m=M(); lathe(m,[(.24,0),(.34,.18),(.44,.48),(.42,.74),(.30,.92),(.32,.96)],14,I['clay']); lathe(m,[(.36,.96),(.34,1.02),(.12,1.10),(.05,1.18)],14,I['clay']); S.lib['jar']=('m',m); box(S.g('b'),(0,0,.0),(nx*step+1,ny*step+1,.24),0,I['stone']); S.put('jar',[T(((i-(nx-1)/2)*step+r.uniform(-.06,.06),(j-(ny-1)/2)*step+r.uniform(-.06,.06),.12),rz=r.random()*6)@np.diag([k:=r.uniform(.82,1.2),k,k*r.uniform(.9,1.1),1.]) for i in range(nx) for j in range(ny)]); return S,None,[]
def flock(at,seed=5):
    """sheep on a pasture: [x, y, z]"""
    S=H.Scene(); r=np.random.default_rng(seed); m=M(); t=np.linspace(-np.pi/2,np.pi/2,8); q=M(); lathe(q,[(np.cos(a)*.42,np.sin(a)*.62) for a in t],12,I['white']); m.merge(q,frame((0,0,.78),(0,0,1),(0,1,0),(-1,0,0))); [rod(m,(x,y,0),(x,y,.5),.05,'dark',5) for x in(-.35,.35) for y in(-.18,.18)]; box(m,(.72,0,.98),(.36,.22,.26),.03,I['dark']); box(m,(.60,0,1.06),(.26,.34,.26),.05,I['white']); S.lib['sheep']=('m',m); S.put('sheep',[T((x,y,z),rz=r.random()*6.3) for x,y,z in at]); return S,None,[]
def fences(paths,h=1.2,mat='pine'):
    """post-and-rail fence along paths (x, y, z)"""
    S=H.Scene(); g=S.g('b')
    for p in paths: s,C,d,N=run(p,2.6); parapet(g,C,h,mat,1,(.92,.5),.06,4)
    return S,None,[]
def sailboat(l=9.,sail=True,cloth='mud'):
    """flat-bottomed river boat with a cloth sail"""
    S=H.Scene(); g=S.g('b'); u=np.linspace(-1,1,13); w=lambda q:1.25*(1-np.abs(q)**3.2*.62); z=lambda q:.25+.55*np.abs(q)**2.4; A=np.array([[(q*l/2,s*w(q)*k,z(q)*(1 if k==1 else 0)+(-.25 if k<1 else .35)) for q in u] for s,k in((-1,1),(-1,.72),(1,.72),(1,1))]); [face(g,A[i:i+2],'pine',(0,a,b)) for i,a,b in((0,-1,-.2),(1,0,-1),(2,1,-.2))]; face(g,A[1:3]+[0,0,.16],'wood',UP); [box(g,(x,0,.42),(.3,2.1,.08),0,I['pine']) for x in(-2.6,0,2.6)]
    if sail: rod(g,(.4,0,0),(.4,0,7.2),.09,'pine',8); P_=np.array([[(.4+.10*np.sin(v*3.1)+(.55*np.sin(v*np.pi)),y,1.5+v*5.2) for y in np.linspace(-1.9,1.9,6)] for v in np.linspace(0,1,8)]); face(g,P_,cloth,(1,0,0)); face(g,P_-[.03,0,0],cloth,(-1,0,0)); [rod(g,(.42+.55*np.sin(v*np.pi),-2.,1.5+v*5.2),(.42+.55*np.sin(v*np.pi),2.,1.5+v*5.2),.05,'pine',5) for v in np.linspace(0,1,6)]
    return S,None,[]
def skypath(path,legs=9.,w=3.,color='white',ring=0.):
    """viewing walk on tall steel legs; path points carry their height. ring: radius of the round deck at its end"""
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(path,3.); slab(g,C,N,w,.5,'steel',color); [parapet(g,C+N*e*w/2,1.25,color,1,(1.,.6,.3),.05) for e in(-1,1)]
    for v in np.arange(legs*.6,s[-1]+.1,legs):
        c=np.array([np.interp(v,s,C[:,i]) for i in range(3)]); i=int(np.argmin(np.abs(s-v))); [rod(g,c+N[i]*e*w*.45-UP*.4,c*[1,1,0]+N[i]*e*(w*.5+c[2]*.09)-UP*14,.32,color,8) for e in(-1,1)]; [rod(g,c+N[i]*(w*.45+k*.09)-UP*k,c-N[i]*(w*.45+(k+5)*.09)-UP*(k+5),.12,color,4) for k in np.arange(2,max(3,c[2]),7.)]
    if ring:
        c=C[-1]+d[-1]*ring; a=np.arange(49)/48*2*np.pi; e=np.c_[np.cos(a),np.sin(a),0*a]; Q=c+e*ring; slab(g,Q,e,2.6,.5,'glass',color); [parapet(g,Q+e*k*1.3,1.25,color,1,(1.,.6,.3),.05) for k in(-1,1)]; [rod(g,q-UP*.4,q*[1,1,0]-UP*14,.3,color,8) for q in Q[::8]]
    return S,None,[]
def slab_tower(ring,h,mat='facade_glass',fins=0.,taper=.0,crown=8.,step=4.2):
    """high-rise with a mapped outline: floor bands, corner posts and an open crown"""
    import landmarks as L; S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; c=q.mean(0); Z=np.arange(0,h-crown,step)
    for z in Z: k=1-taper*z/h; L.prism(g,c+(q-c)*k*.985,z,z+step-.7,'glass'); L.prism(g,c+(q-c)*k,z+step-.7,z+step,'white')
    k=1-taper; L.prism(g,c+(q-c)*k*.97,h-crown,h-1,'glass','roof_grey'); m=max(1,len(q)//24)
    for a in q[::m]: a=c+(a-c)*1.004; rod(g,(*a,0),(*(c+(a-c)*k),h),.32,'white',4)
    return S,None,[]
def stepstones(path,step=1.12,size=(1.7,.66),h=.55,deep=1.6,seed=2):
    """row of dressed blocks to cross a shallow river on, their tops h above the water"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); s,C,d,n=run(path,step)
    for c,t in zip(C,d): k=r.uniform(.92,1.06,2); box(g,(0,0,(h-deep)/2+r.uniform(-.03,.03)),(size[1]*k[0],size[0]*k[1],h+deep),.05,I['granite'],r.uniform(.2,.8),T=T((c[0],c[1],0),rz=np.arctan2(t[1],t[0])+r.normal(0,.02)))
    return S,None,[]
def bankside(path,n=7,rise=.62,tread=1.35,long=(1.5,2.7),seed=3,back=1.6):
    """river bank laid in steps of large rough blocks. The path runs along the foot with the water on its right"""
    F,N=H.Scene(),H.Scene(); r=np.random.default_rng(seed)
    for S,fine in((F,False),(N,True)):
        g=S.g('b')
        for k in range(n):
            q=run(path,2.)[1]+run(path,2.)[3]*tread*(k+.5); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; x=0.
            while x<L[-1]-.4:
                l=min(r.uniform(*long)*(1 if fine else 2.6),L[-1]-x); p=np.array([np.interp(x+l/2,L,q[:,i]) for i in(0,1)]); e=np.array([np.interp(min(x+l/2+.4,L[-1]),L,q[:,i]) for i in(0,1)])-np.array([np.interp(x+l/2-.4,L,q[:,i]) for i in(0,1)]); h=rise*(k+1)+r.uniform(-.05,.05); d=tread+(back if k==n-1 else .35)
                box(g,(0,(d-tread)/2+r.uniform(-.06,.06),h-rise),(l-.05,d,rise*2),.09 if fine else 0,I['granite'],r.uniform(.1,.95),T=T((p[0],p[1],0),rz=np.arctan2(e[1],e[0])+r.normal(0,.012))); x+=l
    return F,N,[]
def bell(q): return (1-np.clip(q/1.08,0,1)**2.0)**1.28
def nameboard(words,z=3.6,w=2.6,h=.95):
    """name board hung by itself under the eaves of a gate, facing -Y"""
    S=H.Scene(); signboard(S.g('b'),np.eye(4),0,z,w,h,words); return S,None,[]
def tumuli(at,mat='lawn',ring=48,rows=11):
    """burial mounds of turf with a rounded crown and a foot that runs out into the lawn: [x, y, half length, half width, turn in degrees, height]"""
    S=H.Scene(); g=S.g('b'); a=np.linspace(0,2*np.pi,ring+1)
    for x,y,rx,ry,tu,h in at:
        c,s=np.cos(np.radians(tu)),np.sin(np.radians(tu)); n=ring if rx>20 else 28; a=np.linspace(0,2*np.pi,n+1); P_=[]
        for u in np.r_[1.24,1.12,np.linspace(1.04,0,rows if rx>14 else 8)]: X,Y=np.cos(a)*rx*u,np.sin(a)*ry*u; P_.append(np.c_[x+X*c-Y*s,y+X*s+Y*c,np.full(n+1,h*bell(u)+(.10 if u<1.1 else -.25 if u<1.2 else -2.6))])
        P_=np.array(P_); face(g,P_,mat,away(P_,(x,y,-h*2)),smooth=True)
    x,y,rx,ry,tu,h=max(at,key=lambda t:t[5]); return S,None,[pt('bongbun',x,y-ry*.55,h*.62,(0,-.7,.7))]
def twin_mound(l=120.,w=80.,h=(23.,22.),gap=34.):
    """two round mounds joined into the outline of a gourd: x runs along the pair, the first height is at +x"""
    S=H.Scene(); g=S.g('b'); r=np.array([(l-gap)/2,w/2]); f=lambda x,y,s,k:h[k]*bell(np.hypot((x-s*gap/2)/r[0],y/r[1])); F_=lambda x,y:(f(x,y,1,0)**4+f(x,y,-1,1)**4)**.25
    a=np.linspace(0,2*np.pi,73); lim=[]
    for t in a[:-1]:
        q=np.linspace(0,l*.7,400); z=F_(q*np.cos(t),q*np.sin(t)); lim.append(q[np.nonzero(z>.012)[0][-1]])
    lim=np.array(lim); lim=(np.roll(lim,1)+2*lim+np.roll(lim,-1))/4; lim=np.r_[lim,lim[:1]]; P_=[]
    for u in np.r_[1.16,1.07,np.linspace(1,0,20)]: X,Y=np.cos(a)*lim*u,np.sin(a)*lim*u; P_.append(np.c_[X,Y,F_(X,Y)+(.10 if u<1.02 else -.25 if u<1.1 else -2.6)])
    P_=np.array(P_); face(g,P_,'lawn',away(P_,(0,0,-60)),smooth=True); return S,None,[pt('pyohyeong',0,-w*.20,F_(0,-w*.20)+.2,(0,-.6,.8))]
def tomb_door(r=23.5,h=12.7,w=8.6,top=4.1):
    """round mound with a concrete doorway of two openings let into its foot, facing -Y"""
    S,_,P_=tumuli([[0,0,r,r,0,h]]); g=S.g('b'); y=-r*1.055; [box(g,(x,y+2.6,(top-.75)/2-.3),(d,6.4,top-.15),.02,I['concrete']) for x,d in((-w/2+.42,.84),(w/2-.42,.84),(0,.42))]; box(g,(0,y+2.6,top-.42),(w,6.4,.84),.02,I['concrete']); box(g,(0,y+3.4,top/2-.2),(w-.5,4.,top-.4),0,I['dark'])
    for s in(-1,1): c=s*(w/4-.1); box(g,(c,y+.75,(top-.85)/2),(w/2-1.15,.10,top-.85),0,I['glass']); [box(g,(c+q,y+.68,(top-.85)/2),(.07,.10,top-.85),0,I['steel']) for q in(-(w/4-.6),0,w/4-.6)]; box(g,(s*(w/2+.9),y+1.1,.35),(1.8,.4,1.1),.02,I['stone'])
    box(g,(0,y+.3,.12),(w-.3,2.6,.62),.02,I['stone']);
    [box(g,(x,y-.64,top-.42),(.86,.08,.70),.01,I['stone']) for x in(-2.1,0,2.1)]; box(g,(0,y-1.6,-.12),(w+.6,2.0,.34),.02,I['stone']); return S,None,P_
def lilypads(at,seed=4):
    """leaves of water lilies in patches on a pond: [x, y, radius, share covered]"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for x,y,R,k in at:
        for _ in range(int(R*R*np.pi*k/.42)):
            q,t=R*r.random()**.5,r.uniform(0,6.283); e=r.uniform(.26,.46); a=np.arange(7)/7*2*np.pi+t; c=np.array([x+q*np.cos(t)*r.uniform(.8,1.2),y+q*np.sin(t)*.72,.05+r.uniform(0,.03)]); g.add(np.c_[c[0]+np.cos(a)*e,c[1]+np.sin(a)*e,np.full(7,c[2])],[list(range(7))],None,I['leaf2' if r.random()<.04 else 'lawn'],r.random())
    return S,None,[]
def riverwall(path,on,wall,top,foot,rock,door=None,water=0.,share=.6,seed=5,every=4.3,cut=None,tiers=((.02,.27,5.2),(.30,.52,5.8),(.56,.80,6.4),(.80,1.,7.4)),dip=(.02,.12)):
    """fortress wall over a river bluff, running along +x with the water on the -y side. path and on: waterline, on being the stretch where the bank is too low to need the terrain cut back; wall: line of the outer wall face; top, foot, rock: [x, height] of the walk, the wall foot and the brow of the rocks; door: x of a postern with a stair down to the rocks; cut: line in front of which the terrain is lowered, longer than the rocks because the step fades out over 40 m at both ends"""
    toe=np.array([*path,*on],float); wl=np.array(wall,float); y_=lambda q,X:np.interp(X,np.array(q,float)[:,0],np.array(q,float)[:,1]); X=np.arange(wl[0,0],wl[-1,0]+.1,1.25); X[-1]=wl[-1,0]; r=np.random.default_rng(seed)
    a,b=y_(toe,X),y_(wl,X); m=a+(b-a)*share; zt,zf,zr=y_(top,X),y_(foot,X),y_(rock,X); S=H.Scene(); g=S.g('b')
    v=np.linspace(0,1,9)[:,None]; w_=gaussian_filter(r.normal(size=(9,len(X))),(.8,1.4)); face(g,np.stack([np.broadcast_to(X,(9,len(X))),a+.5+(m-a+.4)*v+w_*.8,water-1.2+(zr-water+1.1)*v**.72+w_*.5],2),'cliff',(0,-1.,.6))
    def block(c,w,d,h,rz,dip):   # one joint block: squared plan, worn edges, bedding planes that dip along the bank
        e=np.linspace(0,2*np.pi,21); f=lambda q:np.sign(q)*np.abs(q)**.5; j=gaussian_filter1d(r.normal(size=(7,21)),1.2,axis=1,mode='wrap')*.055; j[:,-1]=j[:,0]; W=T(c,rz=rz)@T((0,0,0),ry=dip)
        P_=np.stack([np.c_[f(np.cos(e))*w/2*(k+j[i]),f(np.sin(e))*d/2*(k+j[i]),np.full(21,z*h)+j[(i+3)%7]*h*(.5 if z>.5 else 0)] for i,(k,z) in enumerate(((1.02,-.5),(1.04,.2),(.97,.52),(1.0,.56),(.96,.88),(.80,1.),(0,1.03)))]); P_=P_@W[:3,:3].T+W[:3,3]; face(g,P_,'cliff',away(P_,(*c[:2],c[2]-h*.2)))
    for k,(t,q,w0) in enumerate(tiers):
        x=X[0]+r.uniform(0,2)
        while x<X[-1]:
            w=w0*r.uniform(.5,1.35); A,B_,z=np.interp(x,X,a),np.interp(x,X,m),np.interp(x,X,zr)-water; hh=z*(.42 if k<3 else .56)
            if z>1.6*k: block((x,A+(B_-A)*t+1.2+r.normal()*.45,water+z*q-hh+(-.25 if k==3 else r.normal()*.25)),w*1.10,min((B_-A)*.42+1.,5.2),hh,r.normal()*.10+np.arctan2(np.interp(x+1,X,a)-np.interp(x-1,X,a),2)*.7,r.uniform(*dip))
            x+=w
    for _ in range(int((X[-1]-X[0])/2.2)): x=r.uniform(X[0],X[-1]); w=r.uniform(.7,2.); block((x,np.interp(x,X,a)-r.uniform(-.4,1.0),water-.3),w,w*r.uniform(.6,1),w*r.uniform(.35,.7)+.3,r.random()*3,0)
    n=lambda k:(lambda w:w/w.std())(gaussian_filter(r.normal(size=(7,len(X))),k)); u=np.linspace(0,1,7)[:,None]; bump=n((1.2,2.5))*.28*np.sin(np.pi*u); P_=np.stack([np.broadcast_to(X,(7,len(X))),m-1.9+(b+.6-m+1.9)*u,zr-.35+(zf-zr+.35)*u**.85+bump],2); face(g,P_,'lawn',UP,smooth=True)
    L=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(b)))]
    def sheet(y,z0,z1,mat,to): V=np.stack([np.c_[X,y,z0],np.c_[X,y,z1]]); face(g,V,mat,to,uv=np.stack([np.c_[L,z0],np.c_[L,z1]]),rnd=.5)
    F=(0,-1.,0); lean=.05; sheet(b,zf-3.,zt,'ashlar',F); sheet(b+lean,zt,zt+.95,'fieldstone',F); sheet(b+.75,zt-1.6,zt+.95,'fieldstone',(0,1.,0)); face(g,np.stack([np.c_[X,b-.03,zt+.95],np.c_[X,b+.80,zt+.95]]),'slab',UP); face(g,np.stack([np.c_[X,b-.10,zt-.02],np.c_[X,b+.1,zt-.02]]),'slab',UP); face(g,np.stack([np.c_[X,b-.10,zt-.20],np.c_[X,b-.10,zt-.02]]),'stone',F)
    at=lambda s:(lambda x:(x,y_(wl,x),y_(top,x),np.arctan2(y_(wl,x+.6)-y_(wl,x-.6),1.2)))(np.interp(s,L,X))
    for s in np.arange(every/2,L[-1],every): x,y,z,t=at(s); box(g,(x,y+.34,z+.55),(.34,.92,1.75),t,I['stone'])
    for k,s in enumerate(np.arange(.9,L[-1],1.08)): x,y,z,t=at(s); box(g,(x,y+.05,z+(.42 if k%2 else .60)),(.24,.10,.22),t,I['dark'])
    if door is not None:
        import landmarks as K; y,z,t=float(y_(wl,door)),float(y_(foot,door)),0.; yy,zz=float(np.interp(door,X,m))-1.4,float(y_(rock,door)); W=T((door,y,z)); extrude(g,K.arch(2.3,2.85),.5,I['stone'],T=W@T((0,.12,0))); extrude(g,K.arch(1.6,2.45),.56,I['plank'],T=W@T((0,.12,0))); box(g,(0,-.7,-.4),(3.2,1.5,.9),0,I['stone'],T=W)
        k=max(4,int((z-zz)/.24)); q=np.linspace(0,1,k+1); run_=y-1.3-yy
        for i in range(k): box(g,(door,y-1.3-run_*(q[i]+q[i+1])/2,z-(z-zz)*q[i+1]-.35),(2.1,run_/k+.04,.95),0,I['stone'])
        for sx in(-1,1): extrude(g,np.array([(0,-.9),(run_,zz-z-.9),(run_,zz-z+.75),(0,.75)]),.32,I['stone'],T=frame((door+sx*1.22,y-1.3,z),(0,-1,0),(sx*1.,0,0),(0,0,1)))
    return S,None,[]
def flatrock(w=3.65,d=3.3,h=2.4,seed=4):
    """squared rock with a level top standing in shallow water"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,25); q=lambda k,j:np.c_[np.sign(np.cos(a))*np.abs(np.cos(a))**.55*w/2*k+j[:25],np.sign(np.sin(a))*np.abs(np.sin(a))**.55*d/2*k]; j=gaussian_filter1d(r.normal(size=25),1.5,mode='wrap')*.16; j[-1]=j[0]
    P_=np.array([np.c_[q(k,j*e),np.full(25,z)+(.05*np.cos(a*2+1) if z>h*.8 else 0)] for k,z,e in((1.25,-1.4,2.),(1.14,h*.35,1.6),(1.10,h*.62,1.),(1.03,h*.90,1.),(.94,h,1.),(.5,h+.05,.4),(0,h+.05,0))]); face(g,P_,'cliff',away(P_,(0,0,-1.))); return S,None,[]
def tiered_museum(ring,tiers,centre=(0.,0.),h=4.6,porch=(23.,7.),wall='fieldstone'):
    """low museum of rubble walls under hipped tile roofs that step up to a skylight, after a timber pagoda. tiers: [width, depth, eave height, rise, inset]"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; import place as PL; from landmarks import prism; m=M(); prism(m,q,-2.5,h,wall,'slab'); PL.metric(m); g.merge(m); prism(g,q.mean(0)+(q-q.mean(0))*1.006,h-.35,h+.12,'concrete','concrete')
    def hip(cx,cy,w,d,z,rise,inset,body=0.):
        for k,(ex,ey) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):
            l,o=(w,d) if k%2==0 else (d,w); E=np.array([ex,ey,0.]); O=np.array([ey,-ex,0.]); n=max(2,int(l/3)); t=np.linspace(-.5,.5,n+1); lo=np.array([cx,cy,z])+E*(t*l)[:,None]+O*o/2; up=np.array([cx,cy,z+rise])+E*(t*(l-2*inset))[:,None]+O*(o/2-inset); sl=np.hypot(inset,rise)*1.1/.345
            face(g,np.stack([lo,up]),'roofpat',O+UP,uv=np.stack([np.c_[t*0,t*l/.36],np.c_[t*0+sl,t*(l-2*inset)/.36]]),rnd=.5); face(g,np.stack([lo-UP*.42,lo]),'concrete',O); rod(g,lo[-1]+UP*.1,up[-1]+UP*.1,.17,'ridgetile',6)
            for j,(e,dz) in enumerate(((.9,.42),(1.9,.92),(2.9,1.42))):   # stepped concrete bands below the eaves
                c0,c1=np.array([cx,cy,z-dz])+E*(l/2-e)+O*(o/2-e),np.array([cx,cy,z-dz])-E*(l/2-e)+O*(o/2-e); face(g,np.array([[c0-UP*.5,c1-UP*.5],[c0,c1]]),'concrete',O); d0,d1=c0+(E+O)*1.,c1+(O-E)*1.; face(g,np.array([[c0,c1],[d0,d1]]),'concrete',-UP)
        i_=(w-2*inset,d-2*inset); box(g,(cx,cy,z+rise),(i_[0],i_[1],.24),0,I['concrete'])
        if body: box(g,(cx,cy,z-body/2-1.2),(w-6.,d-6.,body),0,I['concrete'])
    x0,y0=centre; [hip(x0,y0,*t_[:5],body=3.2) for t_ in tiers]; w,d,z,rise,ins=tiers[-1][:5]; z=z+rise; w,d=w-2*ins,d-2*ins
    P_=np.array([[(x0-w/2+.5,y0-d/2+.5,z),(x0+w/2-.5,y0-d/2+.5,z)],[(x0-w/5,y0,z+2.6),(x0+w/5,y0,z+2.6)],[(x0-w/2+.5,y0+d/2-.5,z),(x0+w/2-.5,y0+d/2-.5,z)]]); face(g,P_[:2],'glass',(0,-1,.6)); face(g,P_[1:],'glass',(0,1,.6)); [g.add([P_[0,i],P_[1,i],P_[2,i]],[[0,1,2] if i==0 else [2,1,0]],None,I['glass'],.5) for i in(0,1)]; [rod(g,P_[0,0]*(1-k)+P_[0,1]*k,P_[1,0]*(1-k)+P_[1,1]*k,.09,'concrete',4) for k in np.linspace(0,1,9)]
    pw,pd=porch; f=q[:,1].min(); near=q[np.abs(q[:,0]-x0)<pw/2+3]; f=float(near[:,1].min()) if len(near) else f; hip(x0,f-pd/2+2.2,pw,pd+3.,3.9,1.9,2.6); box(g,(x0,f-.1,1.7),(pw-5,.3,3.4),0,I['glass']); [box(g,(x,f-.3,1.75),(.14,.2,3.5),0,I['steel']) for x in np.linspace(x0-pw/2+2.6,x0+pw/2-2.6,8)]; [box(g,(x0+s*(pw/2-1.9),f-pd/2-.2,1.6),(1.1,1.1,4.6),0,I['granite']) for s in(-1,1)]
    [box(g,(x0,f-pd/2-1.8-.42*i,-.12-.17*i),(pw+4,.46,.40),0,I['stone']) for i in range(5)]
    for s in(-1,1): m=M(); box(m,(x0+s*(pw/2+7.),f-6.5,1.2),(8.,1.2,4.4),0,I[wall]); PL.metric(m); g.merge(m)
    return S,None,[]
def cavemouth(w=9.,h=7.):
    """tunnel entrance in a masonry wall"""
    import landmarks as L; S=H.Scene(); g=S.g('b'); W=np.array([(-w*1.4,-1),(w*1.4,-1),(w*1.4,h*1.25),(w*.7,h*1.55),(-w*.7,h*1.55),(-w*1.4,h*1.25)]); extrude(g,W,3.,I['ashlar'],T=T((0,1.5,0))); extrude(g,L.arch(w*.72,h*.94)*[1.12,1.06],3.1,I['granite'],T=T((0,1.4,0))); extrude(g,L.arch(w*.72,h*.94),3.3,I['dark'],T=T((0,1.35,0))); return S,None,[]
def cottage(w=14.,d=9.,h=3.5,rise=None,wall='stucco',trim='blue',roof='roof_grey',cloth_=('white','yellow'),turret='',gables=1,dormers=2,arched=False,seed=1):
    """storybook shop of one storey under a steep roof: gabled porch with trim boards, shop windows, dormers, an awning and perhaps a round turret (its roof colour)"""
    import landmarks as L; S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); rise=rise or d*.36; TR=lambda q,W=None:box(g,q[0],q[1],0,I[trim],T=W)
    box(g,(0,0,h/2-.6),(w,d,h+1.2),0,I[wall]); box(g,(0,0,-.35),(w+.24,d+.24,1.5),0,I['stone']); L.pitched(g,w,d,h,rise,roof,.55); k=rise/(d/2)
    ribs=lambda W,l,dd,z,ri: [rod(g,(W@np.r_[x,s_*(dd/2+.5),z-.5*ri/(dd/2)+.03,1])[:3],(W@np.r_[x,s_*.05,z+ri+.02,1])[:3],.05,roof,4) for x in np.arange(-l/2-.2,l/2+.3,.42) for s_ in(-1,1)]; ribs(np.eye(4),w,d,h,rise)
    for e in(-1,1):
        g.add([(e*w/2,-d/2,h),(e*w/2,d/2,h),(e*w/2,0,h+rise)],[[0,1,2] if e>0 else [0,2,1]],[[(0,0),(d,0),(d/2,rise)]],I[wall]); [beam(g,np.eye(4),(e*(w/2+.36),s_*(d/2+.52),h-.52*k),(e*(w/2+.36),0,h+rise),.20,trim) for s_ in(-1,1)]; rod(g,(e*(w/2+.03),0,h+.2),(e*(w/2+.03),0,h+rise-.1),.09,trim,4); rod(g,(e*(w/2+.03),-d*.22,h+rise*.5),(e*(w/2+.03),d*.22,h+rise*.5),.09,trim,4)
        box(g,(e*w*.32,d*.22,h+rise*.78),(.75,.75,1.7),0,I['brickred']); box(g,(e*w*.32,d*.22,h+rise*.78+.9),(.95,.95,.16),0,I['stone'])
    box(g,(0,0,h-.06),(w+.10,d+.10,.18),0,I[trim]); [box(g,(a*w/2,b*d/2,h/2),(.30,.30,h),0,I[trim]) for a in(-1,1) for b in(-1,1)]
    def glazed(W,x,y,z,a,b,n=3):
        box(g,(x,y,z),(a+.26,.16,b+.26),0,I[trim],T=W); box(g,(x,y-.05,z),(a,.16,b),0,I['glass'],T=W); [box(g,(x+a*(i/n-.5),y-.10,z),(.07,.12,b),0,I['white'],T=W) for i in range(1,n)]; box(g,(x,y-.10,z+b*.18),(a,.12,.07),0,I['white'],T=W); box(g,(x,y-.16,z-b/2-.16),(a+.4,.34,.10),0,I['stone'],T=W)
        if arched: m=M(); t=np.linspace(0,np.pi,9); extrude(m,np.c_[(a/2+.13)*np.cos(t),(a/2+.13)*np.sin(t)*.62],.16,I[trim]); extrude(m,np.c_[a/2*np.cos(t),a/2*np.sin(t)*.55],.24,I['glass']); g.merge(m,W@T((x,y,z+b/2+.08)))
    for sd,l,o in((0,w,d),(np.pi,w,d),(np.pi/2,d,w),(-np.pi/2,d,w)):
        W=T(rz=sd); n=max(2,int(l/3.3)); 
        for i in range(n):
            x=(i+.5-n/2)*l/n
            if sd==0 and any(abs(x-c)<2.5 for c in [(j+.5-gables/2)*w/gables for j in range(gables)]): continue
            glazed(W,x,-o/2-.02,1.62,min(2.3,l/n-.75),1.45); i and box(g,((i-n/2)*l/n,-o/2-.02,h/2),(.18,.12,h),0,I[trim],T=W)
    for j in range(gables):   # porch: a gable of its own that stands out of the front and cuts into the roof
        c=(j+.5-gables/2)*w/gables; gw=min(5.6,w/gables*.62); gr=gw*.62; dp=(gr+.35)/k+.9; y0=-d/2-.9; W=T((c,y0+dp/2,0),rz=np.pi/2); box(g,(c,y0+dp/2,h/2),(gw,dp,h+.6),0,I[wall]); L.pitched(g,dp,gw,h+.35,gr,roof,.5,W); ribs(W,dp-.6,gw,h+.35,gr); g.add([(c-gw/2,y0-.01,h+.3),(c+gw/2,y0-.01,h+.3),(c,y0-.01,h+.35+gr)],[[0,1,2]],[[(0,0),(gw,0),(gw/2,gr)]],I[wall])
        for e in(-1,1): beam(g,np.eye(4),(c+e*(gw/2+.45),y0-.34,h+.35-.5*gr/(gw/2)),(c,y0-.34,h+.35+gr),.26,trim); box(g,(c+e*gw/2,y0,h/2),(.28,.28,h+.3),0,I[trim])
        m=M(); lathe(m,[(.42,0),(.42,.12)],16,I[trim]); lathe(m,[(.30,.12),(.30,.16)],16,I['glass']); g.merge(m,frame((c,y0-.02,h+.35+gr*.42),(1,0,0),(0,0,1),(0,-1,0))); glazed(np.eye(4),c,y0-.02,1.30,min(3.2,gw-1.),2.35,4)
        n=9; aw=gw+.3; [face(g,[[(c-aw/2+aw*i/n,y0-.1,h-.35),(c-aw/2+aw*(i+1)/n,y0-.1,h-.35)],[(c-aw/2+aw*i/n,y0-1.5,h-.95),(c-aw/2+aw*(i+1)/n,y0-1.5,h-.95)],[(c-aw/2+aw*i/n,y0-1.52,h-1.2),(c-aw/2+aw*(i+1)/n,y0-1.52,h-1.2)]],cloth_[i%2],(0,-1,1)) for i in range(n)]
    for i in range(dormers):
        x=w*(-.36+.72*i/max(1,dormers-1)) if dormers>1 else -w*.3; yy=-d*.27; z=h+rise*.40; W=T((x,yy,0)); box(g,(x,yy,z+.3),(1.5,1.7,1.5),0,I[wall]); L.pitched(g,2.0,1.5,z+1.05,.85,roof,.28,W@T((0,.2,0),rz=np.pi/2)); glazed(W,0,-.86,z+.45,.85,.85,2)
    if turret:
        c=(w/2-.4,-d/2+.6,0); lathe(g,[(1.9,-1),(1.85,h+1.6),(2.15,h+1.8),(2.15,h+2.2),(1.75,h+2.3),(1.75,h+4.1),(2.3,h+4.2)],20,I[wall],c=c); lathe(g,[(2.35,h+4.15),(1.1,h+6.3),(.05,h+8.2)],20,I[turret],c=c); [box(g,(0,-1.80,h+3.2),(.7,.16,1.0),0,I['glass'],T=T(c,rz=a)) for a in np.arange(6)*np.pi/3]; [lathe(g,[(1.93,z),(1.98,z+.1),(1.93,z+.2)],20,I[trim],c=c) for z in(.4,h*.5,h)]
    return S,None,[]
def pavedsquare(court=(),planters=(),step=5.2,seed=3):
    """paving of a square laid over level ground: blocks with bands of red brick, a kerb and wooden boxes of flowers. court: outline, planters: [x, y]"""
    from shapely.geometry import Polygon,box as rect,Point; S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); Q=Polygon(court).buffer(0); z=.12
    def lay(p,z,m):
        for v in getattr(p,'geoms',[p]):
            if v.geom_type!='Polygon' or v.area<.05: continue
            E=np.array(v.exterior.coords)[:-1]; E=E if area(E)>0 else E[::-1]; f,_=tri(E); g.add(np.c_[E,np.full(len(E),z)],[[int(i) for i in t] for t in f],[[tuple(E[i]*.6) for i in t] for t in f],I[m],.5)
    lay(Q.buffer(-.18),z,'blockpaver'); E=np.array(Q.exterior.coords)[:-1]; E=E if area(E)>0 else E[::-1]
    [lay(rect(-60,u,60,u+.7).intersection(Q.buffer(-.18)),z+.012,'brickred') for u in np.arange(-60,60,step)]
    for a_,b_ in zip(E,np.roll(E,-1,0)): l_=np.linalg.norm(b_-a_); box(g,(0,0,-.2),(l_+.1,.22,.62),0,I['granite'],T=T((*(a_+b_)/2,0),rz=np.arctan2(*(b_-a_)[::-1])))
    for u,v in planters:
        if not Q.buffer(-1.6).contains(Point(u,v)): continue
        W=T((u,v,0),rz=float(r.uniform(-.2,.2))); box(g,(0,0,.42),(2.3,.95,.62),0,I['redroof'],T=W); [box(g,(0,0,h_),(2.42,1.07,.09),0,I['timber'],T=W) for h_ in(.14,.7)]; box(g,(0,0,.80),(2.1,.76,.22),0,I['lawn'],T=W)
        for _ in range(46): a_,b_=r.uniform(-1.02,1.02),r.uniform(-.36,.36); s_=float(r.uniform(.10,.2)); box(g,(a_,b_,.92+s_*.6),(s_,s_,s_*1.3),0,I['housepaint' if r.random()<.55 else 'lawn'],T=W@T(rz=float(r.uniform(0,3))),rnd=float((r.choice([2,5,11,15])+.5)/16))
    return S,None,[]
def roundel(bands=(),n=56,z=.08):
    """round paving on level ground, laid in rings with a granite kerb either side. bands: [inner radius, outer radius, material]"""
    S=H.Scene(); g=S.g('b')
    for a,b,m in bands:
        r=np.linspace(a,b,max(2,int((b-a)/1.6)+1)); t=np.arange(n+1)/n*2*np.pi; P=[(q*np.cos(k),q*np.sin(k),z) for q in r for k in t]; w=n+1
        F=[[i*w+j,(i+1)*w+j,(i+1)*w+j+1,i*w+j+1] for i in range(len(r)-1) for j in range(n)]; g.add(P,F,[[(P[k][0],P[k][1]) for k in f] for f in F],I[m],.5)
        for q in(a,b):
            if q>.1:
                E=[(c*np.cos(k),c*np.sin(k),h) for c,h in((q-.13,-.9),(q-.13,z+.05),(q+.13,z+.05),(q+.13,-.9)) for k in t]; g.add(E,[[c*w+j,(c+1)*w+j,(c+1)*w+j+1,c*w+j+1] for c in range(3) for j in range(n)],None,I['granite'],.5)
    return S,None,[]
def clockgate(w=8.5,d=8.3,eave=2.7,rise=6.1,tower=(2.6,-.7,3.3,14.2,4.3),arch_=(-10.2,1.4,7.2,8.0,4.9,5.3),brick='ocherbrick',seed=2):
    """brick arch and clock tower of a village square: a steep gabled shop with the tower rising through its roof, and an arched gate beside it joined by a wall. The square lies to the front (-y).
    tower: x, y, side, height, spire. arch_: x, y, width, height, width and height of its opening"""
    import landmarks as L; S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); clay=lambda i,s=.5:(i+.08+s*.84)/8; k=rise/(w/2)
    def tiled(P,uv,m='claytile',n=1,s=.5): P=np.asarray(P,float); g.add(P,[list(range(len(P)))],[[tuple(v) for v in uv]],I[m],clay(n,s))
    # shop: walls run up into the gable, a door under an arch and a mullioned window on either side
    G=np.array([(-w/2,-1.2),(w/2,-1.2),(w/2,eave),(0,eave+rise),(-w/2,eave)]); extrude(g,G,d,I['housepaint'],rnd=4.6/16); box(g,(0,0,-.3),(w+.12,d+.12,1.0),0,I['stone'])
    o,e,t=.55,.45,.2; sl=np.hypot(w/2+o,(w/2+o)*k)
    for s in(-1,1):
        q=lambda x,y,dz=0:(s*x,y,eave+rise+.12-x*k+dz); A=[q(w/2+o,-d/2-e),q(w/2+o,d/2+e),q(0,d/2+e),q(0,-d/2-e)]; U_=[(1,1),(1+d+2*e,1),(1+d+2*e,1+sl),(1,1+sl)]; A,U_=(A,U_) if s>0 else (A[::-1],U_[::-1]); tiled(A,U_)
        lo=[(x,y,z-t) for x,y,z in A][::-1]; g.add(lo,[[0,1,2,3]],None,I['white'],.5); E=[q(w/2+o,-d/2-e,-t),q(w/2+o,d/2+e,-t),q(w/2+o,d/2+e),q(w/2+o,-d/2-e)]; g.add(E if s>0 else E[::-1],[[0,1,2,3]],None,I['timber'],.5)
        for y in(-1,1):
            Y=y*(d/2+e); B=[q(w/2+o,Y,-.34),q(0,Y,-.34),q(0,Y,.02),q(w/2+o,Y,.02)]; B=B if (s>0)==(y>0) else B[::-1]; g.add(B,[[0,1,2,3]],None,I['timber'],.5); g.add([(a,b-y*.07,c) for a,b,c in B][::-1],[[0,1,2,3]],None,I['timber'],.5)
    box(g,(0,0,eave+rise+.12),(.26,d+2*e+.04,.16),0,I['claytile'])
    F_=T((0,-d/2,0)); B_=T((0,d/2,0),rz=np.pi)
    def pane(W,x,z,a,b,n=2,shut=True):
        box(g,(x,-.03,z+b/2),(a+.2,.10,b+.2),0,I['white'],T=W); box(g,(x,-.06,z+b/2),(a,.10,b),0,I['glass'],T=W); [box(g,(x+a*(i/n-.5),-.10,z+b/2),(.05,.07,b),0,I['white'],T=W) for i in range(1,n)]; [box(g,(x,-.10,z+b*i/3),(a,.06,.035),0,I['white'],T=W) for i in(1,2)]; box(g,(x,-.14,z-.12),(a+.34,.26,.09),0,I['stone'],T=W)
        for s in(-1,1):
            if shut: box(g,(x+s*(a*.75+.12),-.06,z+b/2),(a*.46,.09,b+.08),0,I['timber'],T=W); [box(g,(x+s*(a*.75+.12),-.12,z+b*(i+.5)/7),(a*.38,.03,.05),0,I['blackmetal'],T=W) for i in range(7)]
    pane(F_,0,eave+1.55,1.15,1.5); pane(F_,-2.3,.95,2.3,1.35,4,False); pane(B_,0,eave+1.55,1.15,1.5); pane(B_,.5,.9,3.0,1.4,5,False); [pane(T((s*w/2,0,0),rz=s*np.pi/2),y,.95,1.8,1.25,3,False) for s in(-1,) for y in(-2.,2.)]
    # door arch with alternating stones
    P=F_@T((1.35,0,0)); extrude(g,L.arch(1.6,2.7),.24,I['dark'],T=P); a=np.linspace(0,np.pi,12); n_=11
    for i in range(n_):
        u0,u1=np.pi*i/n_,np.pi*(i+1)/n_; R0,R1=.82,1.10; q=np.array([(R1*np.cos(u0),1.9+R1*np.sin(u0)),(R1*np.cos(u1),1.9+R1*np.sin(u1)),(R0*np.cos(u1),1.9+R0*np.sin(u1)),(R0*np.cos(u0),1.9+R0*np.sin(u0))]); extrude(g,q,.34,I[('dark','redroof','yellow')[i%3]],T=P)
    [box(g,(s*.96,0,.2+.36*i),(.28,.34,.34),0,I[('yellow','redroof','dark')[i%3]],T=P) for s in(-1,1) for i in range(5)]
    # clock tower
    x,y,a,h,sp=tower; W=T((x,y,0)); [g.add([W[:3,3]+T(rz=i*np.pi/2)[:3,:3]@np.array(v,float) for v in((-a/2,-a/2,-1.2),(a/2,-a/2,-1.2),(a/2,-a/2,h),(-a/2,-a/2,h))],[[0,1,2,3]],[[(i*a,-1.2),(i*a+a,-1.2),(i*a+a,h),(i*a,h)]],I[brick],.5) for i in range(4)]; [box(g,(0,0,z),(a+b,a+b,c),0,I[m],T=W) for z,b,c,m in((h-.1,.16,.2,brick),(h+.06,.34,.14,'copper'))]
    p=a/2+.28; sl=np.hypot(p,sp)
    for i in range(4):
        R=T((x,y,0),rz=i*np.pi/2); V=np.array([(-p,-p,h+.13),(p,-p,h+.13),(0,0,h+.13+sp)]); tiled(V@R[:3,:3].T+R[:3,3],[(1,1),(1+2*p,1),(1+p,1+sl)],n=6)
        f=R@T((0,-a/2,0)); z=h-2.1
        turn=lambda q,u:np.asarray(q,float)@np.array([[np.cos(u),-np.sin(u)],[np.sin(u),np.cos(u)]]); [extrude(g,turn([(-.05,.86-.06*(j%3==0)),(.05,.86-.06*(j%3==0)),(.05,1.2),(-.05,1.2)],j*np.pi/6)+[0,z],.08,I['white'],T=f@T((0,-.03,0))) for j in range(12)]
        for u,l,b in((.35,.62,.10),(1.25,.86,.07)): q=turn([(-b/2,-.12),(b/2,-.12),(b*.35,l),(-b*.35,l)],u); extrude(g,q+[0,z],.07,I['white'],T=f@T((0,-.05,0)))
        for s in(-1,1): extrude(g,L.arch(.52,1.25),.08,I['stone'],T=f@T((s*.42,-.02,z-2.9))); extrude(g,L.arch(.38,1.10),.08,I['white'],T=f@T((s*.42,-.05,z-2.84)))
    rod(g,(x,y,h+sp),(x,y,h+sp+1.),.03,'blackmetal',5)
    # gate
    x,y,W_,h,ow,oh=arch_; t=1.5; W=T((x,y,0)); q=L.arch(ow,oh,n=17)[2:]; V=np.r_[[(-W_/2,-1.2),(-ow/2,-1.2),(-ow/2,0)],q[::-1][1:-1],[(ow/2,0),(ow/2,-1.2),(W_/2,-1.2),(W_/2,h),(-W_/2,h)]]; extrude(g,V,t,I[brick],T=W)
    c=L.arch(ow,oh,n=17)[2:]; O=(c-[0,oh-ow/2])*[1+.62/ow*2,1+.62/ow*2]+[0,oh-ow/2]; O[[0,-1],1]=c[[0,-1],1]
    for s in(-1,1):
        f=W@T((0,s*(t/2+.03),0))
        for i in range(len(c)-1): extrude(g,np.array([c[i],O[i],O[i+1],c[i+1]]),.16,I['granite'],T=f,rnd=.3+.4*r.random())
        for u in(-1,1): [box(g,(u*(ow/2+.31),0,.25+.5*i),(.62,.16,.48),.02,I['granite'],T=f) for i in range(int((oh-ow/2)/.5)+1)]
        b=f@T((0,0,0)) if s<0 else f@T(rz=np.pi)
        for u,wd,z,hh in((0,.62,6.05,1.45),(-.86,.56,6.05,1.15),(.86,.56,6.05,1.15)): extrude(g,L.arch(wd+.14,hh+.1) if u==0 else np.array([(-wd/2-.07,0),(wd/2+.07,0),(wd/2+.07,hh+.07),(-wd/2-.07,hh+.07)]),.12,I['granite'],T=b@T((u,0,z))); extrude(g,L.arch(wd,hh) if u==0 else np.array([(-wd/2,0),(wd/2,0),(wd/2,hh),(-wd/2,hh)]),.12,I['white'],T=b@T((u,-.05,z+.03)))
        for u in(-1,1): box(g,(u*2.6,0,6.6),(.34,.14,1.3),0,I['granite'],T=b); box(g,(u*2.6,-.05,6.6),(.2,.12,1.12),0,I['white'],T=b)
    box(g,(0,0,5.72),(W_+.28,t+.28,.16),0,I['granite'],T=W); box(g,(0,0,5.58),(W_+.16,t+.16,.12),0,I[brick],T=W); box(g,(0,0,h+.06),(W_+.24,t+.24,.14),0,I['granite'],T=W)
    [box(g,(0,0,h+.2+.32*i),(1.9-.55*i,.5,.34),0,I['granite'],T=W) for i in range(3)]
    for u in(-1,1): box(g,(u*(W_/2-.75),0,h+.3),(.7,.7,.4),0,I['granite'],T=W); C=W@T((u*(W_/2-.75),0,h+.5)); V=np.array([(-.3,-.3,0),(.3,-.3,0),(.3,.3,0),(-.3,.3,0),(0,0,.95)]); g.add(V@C[:3,:3].T+C[:3,3],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],None,I['granite'],.6)
    a0,a1=x+W_/2-.1,-w/2+.1; box(g,((a0+a1)/2,y,2.0),(a1-a0,.6,6.2),0,I[brick]); box(g,((a0+a1)/2,y,5.15),(a1-a0,.76,.14),0,I['granite'])
    return S,None,[]
def cloth(g,a,b,drop,mat,r,sway=.18):
    """strip of cloth hung between two points of a pole or a line: a to b is its upper edge, drop its length"""
    a,b=np.asarray(a,float),np.asarray(b,float); u=(b-a)/np.linalg.norm(b-a); n=np.cross(u,UP); ph=r.random()*6; V,U_=np.linspace(0,1,8),np.linspace(0,1,5)
    P_=np.array([[a+(b-a)*k-UP*drop*v+n*sway*np.sin(ph+v*4.2+k*2.2)*v**.7*(1+drop*.12) for k in U_] for v in V]); face(g,P_,mat,n); face(g,P_-n*.015,mat,-n)
FLAGS=('orangered','yellow','blue','pink','green','white','purple')
def trestle(l=40.,w=3.6,deep=3.6,rise=.35,step=3.6,poles=8,seed=3):
    """timber bridge along y on crossed trestles, with a railing and tall poles that carry coloured cloths"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); Y=np.linspace(-l/2,l/2,max(3,int(l/1.2))); z=lambda y:.25+rise*(1-(2*y/l)**2); m='timber'
    for a,b in zip(Y[:-1],Y[1:]): box(g,(0,(a+b)/2,z((a+b)/2)-.06),(w,(b-a)*.985,.12),0,I[m],r.random())
    for x in(-w*.38,0,w*.38): [rod(g,(x,a,z(a)-.28),(x,b,z(b)-.28),.16,m,6) for a,b in zip(Y[:-1:2],Y[2::2])]
    for y in np.arange(-l/2+step*.6,l/2-step*.4,step):
        for s_ in(-1,1): rod(g,(s_*w*.40,y,z(y)-.2),(s_*w*.52,y,-deep),.13,m,7)
        rod(g,(0,y,z(y)-.2),(0,y,-deep),.12,m,7); rod(g,(-w*.55,y,z(y)-.42),(w*.55,y,z(y)-.42),.13,m,6); rod(g,(-w*.46,y+.1,z(y)-.6),(w*.50,y+.1,-deep*.62),.07,m,5); rod(g,(w*.46,y-.1,z(y)-.6),(-w*.50,y-.1,-deep*.62),.07,m,5)
    for s_ in(-1,1):
        q=np.arange(-l/2,l/2+.1,1.5); [box(g,(s_*(w/2-.08),y,z(y)+.5),(.12,.12,1.05),0,I[m]) for y in q]
        for h_,t_ in((1.0,.055),(.62,.035),(.28,.035)): [rod(g,(s_*(w/2-.08),a,z(a)+h_),(s_*(w/2-.08),b,z(b)+h_),t_,m,6) for a,b in zip(q[:-1],q[1:])]
        for i,y in enumerate(np.linspace(-l/2+1.2,l/2-1.2,poles)):
            x=s_*(w/2+.22); rod(g,(x,y,z(y)-1.),(x,y,7.4),.06,m,6); rod(g,(x,y-1.0,6.7),(x,y+1.0,6.7),.035,m,5)
            for e in(-1,1): c=FLAGS[(i*2+(e>0)+(s_>0)*3)%7]; k=FLAGS[(i*2+(e>0)+(s_>0)*3+2)%7]; cloth(g,(x,y+e*.95,6.66),(x,y+e*.35,6.66),.75,c,r,.08); cloth(g,(x,y+e*.95,5.93),(x,y+e*.35,5.93),.75,k,r,.08)
    return S,None,[]
def streamers(at,h=7.5,drop=5.4,w=1.1,seed=5):
    """long dyed cloths hung from tall poles: [x, y, z of the foot, turn in degrees]"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for i,(x,y,z,t) in enumerate(at):
        c,s_=np.cos(np.radians(t)),np.sin(np.radians(t)); k=r.uniform(.85,1.1); rod(g,(x,y,z-.4),(x,y,z+h*k),.07,'timber',6); rod(g,(x,y,z+h*k-.15),(x+c*(w+.25),y+s_*(w+.25),z+h*k-.15),.04,'timber',5); cloth(g,(x+c*.12,y+s_*.12,z+h*k-.2),(x+c*(w+.12),y+s_*(w+.12),z+h*k-.2),drop*k,FLAGS[i%7],r,.34)
    return S,None,[]
def tables(nx=8,ny=4,dx=3.4,dy=3.0,seed=4,off=()):
    """yard of heavy timber tables with benches; `off` lists the places that stay empty"""
    S=H.Scene(); r=np.random.default_rng(seed); m=M(); box(S.g('b'),(0,0,-.6),(nx*dx,ny*dy,.1),0,I['soil'])
    for x in(-.28,0,.28): box(m,(x,0,.74),(.26,2.0,.07),0,I['pine'])
    for y in(-.7,.7): box(m,(0,y,.36),(.62,.09,.72),0,I['timber'])
    for x in(-.78,.78): box(m,(x,0,.43),(.30,1.9,.07),0,I['pine']); [box(m,(x,y,.2),(.24,.08,.42),0,I['timber']) for y in(-.7,.7)]
    S.lib['table']=('m',m); S.put('table',[T(((i-(nx-1)/2)*dx+r.uniform(-.15,.15),(j-(ny-1)/2)*dy+r.uniform(-.15,.15),.03),rz=r.uniform(-.05,.05)) for i in range(nx) for j in range(ny) if [i,j] not in [list(o) for o in off]]); return S,None,[]
def ropeswing(h=6.2,w=3.0):
    """tall swing of two slanting timber posts with long ropes and a board"""
    S=H.Scene(); g=S.g('b')
    for s_ in(-1,1): [rod(g,(s_*(w/2+.5),e*1.3,-.3),(s_*w/2,0,h),.11,'timber',8) for e in(-1,1)]; rod(g,(s_*(w/2+.32),-.82,h*.36),(s_*(w/2+.32),.82,h*.36),.06,'timber',6); rod(g,(s_*.3,0,h),(s_*.26,-.35,.62),.025,'thatch',5)
    rod(g,(-w/2-.5,0,h),(w/2+.5,0,h),.12,'timber',8); box(g,(0,-.35,.6),(.62,.24,.05),0,I['pine']); return S,None,[]
def totems(at,h=6.4):
    """carved and painted poles of the northwest coast of America: [x, y, z]"""
    S=H.Scene(); g=S.g('b')
    for n,(x,y,z) in enumerate(at):
        for i,(c,rr,hh) in enumerate([('white',.42,1.0),('pine',.40,.9),('white',.44,1.1),('blackmetal',.40,.5),('pine',.42,1.0),('white',.40,1.2),('blackmetal',.44,.5)]): z0=z+sum([1.0,.9,1.1,.5,1.0,1.2,.5][:i]); lathe(g,[(rr*.94,0),(rr*1.04,hh*.25),(rr*1.04,hh*.7),(rr*.9,hh)],14,I[c],c=(x,y,z0)); [box(g,(x+e*rr*.42,y-rr*.94,z0+hh*.62),(.16,.10,.12),0,I['blackmetal' if c!='blackmetal' else 'white']) for e in(-1,1)]; hh>.6 and box(g,(x,y-rr*.98,z0+hh*.28),(.34,.12,.10),0,I['orangered'])
        box(g,(x,y,z+4.6),(2.0,.16,.42),0,I['white']); [box(g,(x+e*.95,y,z+4.6),(.3,.18,.44),0,I['blackmetal']) for e in(-1,1)]
    return S,None,[]
def horse(saddle='orangered',coat='white'):
    """horse of a carousel at the gallop, facing +x; the pole goes through its back"""
    m=M(); ax=lambda x0,z0,x1,z1:frame((x0,0,z0),(0,1,0),(np.array([-(z1-z0),0,x1-x0])/np.hypot(x1-x0,z1-z0)),np.array([x1-x0,0,z1-z0])/np.hypot(x1-x0,z1-z0))
    def limb(x0,z0,x1,z1,pr,mat=coat,y=0,sx=1.): q=M(); l=np.hypot(x1-x0,z1-z0); lathe(q,[(r_,u*l) for r_,u in pr],12,I[mat],sx=sx); W=ax(x0,z0,x1,z1); W[1,3]+=y; m.merge(q,W)
    limb(-.62,-.02,.60,.06,((.02,0),(.17,.06),(.23,.24),(.20,.5),(.23,.76),(.16,.95),(.02,1.))); limb(.44,.04,.78,.60,((.17,0),(.13,.45),(.09,.95),(.03,1.)),sx=.7); limb(.70,.62,1.10,.40,((.06,0),(.11,.18),(.09,.45),(.06,.85),(.02,1.)),sx=.8)
    for s_ in(-1,1):
        limb(.46,-.02,.74,-.34,((.09,0),(.05,.9),(.03,1.)),y=s_*.12); limb(.74,-.32,.60,-.66,((.05,0),(.035,.8),(.05,.95),(.03,1.)),y=s_*.12); limb(-.48,-.02,-.62,-.36,((.11,0),(.055,.9),(.03,1.)),y=s_*.12); limb(-.62,-.34,-.92,-.58,((.05,0),(.035,.8),(.05,.95),(.03,1.)),y=s_*.12); limb(.72,.60,.70,.76,((.035,0),(.01,1.)),y=s_*.06)
    limb(-.60,.08,-.90,-.30,((.05,0),(.09,.4),(.02,1.)),'yellow'); limb(.38,.24,.70,.74,((.05,0),(.07,.5),(.03,1.)),'yellow',sx=.4)
    box(m,(-.04,0,.23),(.46,.36,.07),0,I[saddle]); box(m,(-.26,0,.30),(.09,.32,.16),0,I[saddle]); [box(m,(-.04,s_*.215,.05),(.36,.03,.32),0,I['goldleaf']) for s_ in(-1,1)]; return m
def fairground(at,seed=6):
    """small rides: [kind, x, y, z, turn in degrees, radius or length]. Kinds: carousel, chairs, pendulum, ship, drop, cups"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); C2=('white','orangered'); col=('orangered','yellow','blue','white','pink','green')
    def tent(W,R,z,h,n=24,a='white',b='orangered',skirt=.7):
        t=np.linspace(0,2*np.pi,n+1); ring=lambda q,zz:np.c_[q*np.cos(t),q*np.sin(t),t*0+zz]; A=[ring(R,z),ring(R*.55,z+h*.48),ring(R*.12,z+h)]
        for i in range(n):
            c=(a,b)[i%2]; P_=np.array([q[i:i+2] for q in A]); m=(t[i]+t[i+1])/2; tp=lambda q:(np.c_[q.reshape(-1,3),np.ones(q.size//3)]@W.T)[:,:3].reshape(q.shape); face(g,tp(P_),c,(np.cos(m)*.4,np.sin(m)*.4,1)); face(g,tp(np.array([A[0][i:i+2]-[0,0,skirt],A[0][i:i+2]])),(b,a)[i%2],(np.cos(m),np.sin(m),0))
        face(g,(np.c_[np.array([ring(R,z-.05),ring(.1,z-.05)]).reshape(-1,3),np.ones(2*n+2)]@W.T)[:,:3].reshape(2,n+1,3),'white',(0,0,-1))
    for kind,x,y,z,tu,R in at:
        W=T((x,y,z),rz=np.radians(tu)); pt=lambda *q:(W@np.r_[q,1])[:3]
        if kind=='carousel':
            m=M(); lathe(m,[(R,0),(R,.45)],32,I['white']); lathe(m,[(1.1,.45),(1.1,4.2)],16,I['goldleaf']); g.merge(m,W); t=np.linspace(0,2*np.pi,33); rg=lambda q,z_:np.array([pt(q*np.cos(v),q*np.sin(v),z_) for v in t])
            for n,(q0,z0,q1,z1,c) in enumerate(((R+.5,4.7,R+.5,4.95,'goldleaf'),(R+.5,4.95,R+.5,6.15,'white'),(R+.62,6.15,R+.62,6.45,'blue'),(R+.62,6.45,1.,7.6,'white'),(1.1,4.7,R+.5,4.7,'yellow'),(R+1.3,-.4,R+1.3,.34,'yellow'))): cc=np.stack([np.cos(t[:-1]),np.sin(t[:-1]),0*t[:-1]],1); Q=np.array([rg(q0,z0),rg(q1,z1)]); [face(g,Q[:,m_:m_+2],c,((0,0,1) if n==3 else (0,0,-1) if n==4 else W[:3,:3]@cc[m_])) for m_ in range(32)]
            [face(g,np.array([rg(R+1.3,.34),rg(R*.98,.46)])[:,m_:m_+2],'yellow',UP) for m_ in range(32)]
            for m_ in range(12): a=2*np.pi*m_/12; lathe(g,[(.24,0),(.24,.3),(.16,.42),(.16,4.3),(.26,4.5),(.26,4.75)],10,I[('yellow','blue')[m_%2]],c=pt((R+.35)*np.cos(a),(R+.35)*np.sin(a),.2)); lathe(g,[(.16,0),(.20,.2),(.05,.5),(0,1.)],8,I['goldleaf'],c=pt((R+.6)*np.cos(a),(R+.6)*np.sin(a),6.45)); box(g,(R+.52,0,5.55),(.10,1.5,.85),0,I[('pink','orangered','green','purple')[m_%4]],T=W@T(rz=a+np.pi/12))
            for k,(q,n) in enumerate(((R*.82,16),(R*.55,11))):
                for i in range(n):
                    a=2*np.pi*(i+.5*k)/n; b=1.15+.32*np.sin(i*2.1); V=W@T((q*np.cos(a),q*np.sin(a),b),rz=a+np.pi/2); p2=lambda *e:(V@np.r_[e,1])[:3]; rod(g,p2(0,0,-b+.45),p2(0,0,4.7-b),.035,'goldleaf',6); g.merge(horse(col[(i*3+k)%6],'white' if i%3 else 'pine'),V)
        elif kind=='chairs':
            m=M(); lathe(m,[(R*.62,0),(R*.62,.35)],28,I['blue']); lathe(m,[(.8,.35),(.55,6.4)],14,I['white']); g.merge(m,W); tent(W,R*.7,6.6,1.5,20,'yellow','blue',.8)
            for i in range(20): a=2*np.pi*i/20; p,q=pt(R*.66*np.cos(a),R*.66*np.sin(a),6.5),pt(R*.86*np.cos(a),R*.86*np.sin(a),2.6); rod(g,p,q,.02,'steel',4); box(g,q-UP*.1,(.5,.5,.08),0,I[col[i%6]]); box(g,q+UP*.2,(.5,.08,.5),0,I[col[i%6]])
        elif kind=='pendulum':
            for s_ in(-1,1): [rod(g,pt(e_*R*.55,s_*2.6,0),pt(0,s_*2.2,R),.34,'orangered' if e_>0 else 'yellow',10) for e_ in(-1,1)]; lathe_=M(); lathe(lathe_,[(1.1,0),(1.1,.5)],18,I['yellow']); g.merge(lathe_,W@frame((0,s_*2.45,R),(1,0,0),(0,0,-1),(0,1,0)))
            a=.85; q=lambda l,y_=0:pt(np.sin(a)*l,y_,R-np.cos(a)*l); rod(g,pt(0,-2.4,R),pt(0,2.4,R),.42,'steel',12); rod(g,q(-R*.22),q(R*.68),.42,'orangered',12); m=M(); lathe(m,[(.4,-.5),(1.2,-.3),(1.2,.3),(.4,.5)],18,I['yellow']); u_=np.array([np.cos(a),0,np.sin(a)]); n_=np.array([np.sin(a),0,-np.cos(a)]); g.merge(m,W@frame((np.sin(a)*R*.70,0,R-np.cos(a)*R*.70),u_,np.cross(n_,u_),n_))
            for i in range(16): b=2*np.pi*i/16; o_=np.array([np.sin(a)*R*.70,0,R-np.cos(a)*R*.70]); v=u_*np.cos(b)+np.array([0,1,0])*np.sin(b); rod(g,pt(*(o_+v)),pt(*(o_+v*2.3)),.10,'steel',5); box(g,(0,0,0),(.62,.62,.95),0,I['blackmetal'],T=W@frame(o_+v*2.4-n_*.2,np.cross(n_,v),v,n_)); box(g,(0,.18,0),(.40,.40,.8),0,I[col[i%6]],T=W@frame(o_+v*2.4-n_*.2,np.cross(n_,v),v,n_))
            box(g,(0,0,.12),(R*1.5,8.4,.5),0,I['steel'],T=W); parapet(g,np.array([pt(*v,.36) for v in((-R*.8,-4.4),(R*.8,-4.4),(R*.8,4.4),(-R*.8,4.4),(-R*.8,-4.4))]),1.1,'yellow',1,(1.,.5))
        elif kind=='ship':
            u=np.linspace(-1,1,13); f=lambda v,s_,k:(v*R,s_*1.35*(1-abs(v)**3*.55)*k,1.5+R*.34*abs(v)**2.2+(1.15 if k==1 else 0)); tr=lambda q:(np.c_[q.reshape(-1,3),np.ones(q.size//3)]@W.T)[:,:3].reshape(q.shape)
            for s_ in(-1,1): face(g,tr(np.array([[f(v,s_,.5) for v in u],[f(v,s_,1) for v in u]])),'wood',tuple(W[:3,1]*s_-UP*.3)); face(g,tr(np.array([[f(v,s_,1) for v in u],[np.array(f(v,s_,1))+[0,0,.28] for v in u]])),'goldleaf',tuple(W[:3,1]*s_)); [rod(g,pt(e*R*.42,s_*2.3,0),pt(0,s_*2.0,R*1.75),.26,'white',10) for e in(-1,1)]; [rod(g,pt(e*R*.42,s_*1.1,2.6),pt(0,s_*.9,R*1.72),.09,'steel',6) for e in(-1,1)]
            face(g,tr(np.array([[f(v,-1,.5) for v in u],[f(v,1,.5) for v in u]])),'wood',(0,0,-1)); face(g,tr(np.array([[np.array(f(v,s_,.92))+[0,0,.75] for v in u] for s_ in(-1,1)])),'wood',UP); rod(g,pt(0,-2.3,R*1.73),pt(0,2.3,R*1.73),.24,'steel',10); [box(g,(e*R*.1*k,0,2.6+R*.34*(.1*k)**2.2),(.16,2.0,.7),0,I['yellow'],T=W) for e in(-1,1) for k in range(2,8,2)]
            [box(g,(e*(R+.2),0,2.4+R*.42),(.5,.34,1.6),0,I['goldleaf'],T=W) for e in(-1,1)]; [rod(g,pt(e*R*.9,0,2.2+R*.3),pt(e*R*.9,0,5.4+R*.3),.07,'wood',6) for e in(-1,1)]; box(g,(0,0,.3),(R*1.7,3.4,.7),0,I['pine'],T=W)
        elif kind=='drop':
            [rod(g,pt(a,b,0),pt(a,b,R),.22,'steel',8) for a in(-.55,.55) for b in(-.55,.55)]; [box(g,(0,0,q),(1.5,1.5,.14),0,I['white'],T=W) for q in np.arange(1.2,R,1.5)]; z_=R*.46; m=M(); lathe(m,[(1.0,z_-.5),(1.9,z_-.3),(1.9,z_+.2),(1.0,z_+.3)],18,I['purple']); lathe(m,[(.9,z_+1.9),(3.4,z_+2.5),(3.4,z_+2.6),(.9,z_+2.4)],22,I['white']); lathe(m,[(2.9,0),(2.9,.6),(1.1,.7)],22,I['blue']); g.merge(m,W); [rod(g,pt(.9*np.cos(a),.9*np.sin(a),z_+2.2),pt(3.4*np.cos(a),3.4*np.sin(a),z_+2.62),.05,'goldleaf',4) for a in np.arange(12)*np.pi/6]
            for i in range(16): V=W@T((0,0,z_),rz=2*np.pi*i/16); box(g,(2.35,0,.1),(.55,.62,1.15),0,I['purple'],T=V); box(g,(2.6,0,-.15),(.5,.5,.45),0,I['blackmetal'],T=V)
            for z0,q in((R,1.1),(R+.9,1.5),(R+1.8,1.75),(R+2.6,1.7)): P_=[pt(q*np.cos(a),q*np.sin(a),z0) for a in np.linspace(0,2*np.pi,17)]; [rod(g,a,b,.06,'orangered',5) for a,b in zip(P_[:-1],P_[1:])]
            [rod(g,pt(1.1*np.cos(a),1.1*np.sin(a),R),pt(1.7*np.cos(a),1.7*np.sin(a),R+2.6),.05,'orangered',4) for a in np.arange(8)*np.pi/4]
        elif kind=='cups':
            m=M(); lathe(m,[(R,0),(R,.35)],32,I['purple']); g.merge(m,W); lathe(g,[(.25,.3),(.7,.6),(.75,1.5),(.35,1.9),(.1,2.3)],16,I['white'],c=pt(0,0,0))
            for i in range(7): a=2*np.pi*i/7; lathe(g,[(.5,.38),(.95,.62),(1.12,1.25),(1.06,1.28),(.9,.75)],18,I[col[i%6]],c=pt(R*.68*np.cos(a),R*.68*np.sin(a),0))
    return S,None,[]
def windmill(h=9.):
    """timber mill on a pasture"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(2.4,-.6),(1.6,h*.72)],8,I['pine'],smooth=False); lathe(g,[(1.9,h*.72),(.1,h)],8,I['tile'],smooth=False); [box(g,(0,-2.0,h*.7),(.5,.5,.5),0,I['wood'])]
    for k in range(4): W=T((0,-2.35,h*.7))@frame((0,0,0),(np.cos(k*np.pi/2+.4),0,np.sin(k*np.pi/2+.4)),(0,1,0),(-np.sin(k*np.pi/2+.4),0,np.cos(k*np.pi/2+.4))); box(g,(0,0,2.4),(.14,.12,4.6),0,I['pine'],T=W); [box(g,(.5,0,z),(.9,.05,.07),0,I['white'],T=W) for z in np.arange(1.2,4.6,.4)]
    return S,None,[]
def crater(ring,seed=11,cell=2.3,rows=(46,16),relief=7.,crown=8.,bed=.7,mat='basalt',turf=.70,block=(19.,10.),wash=14.,ribs=.26,inside=1.,rills=0.,scree=0.,loose='scoria',lawn=0.):
    """volcanic rim drawn as one surface that takes the place of the ground under it: cliffs with gullies outside, a broken crown of rock, a slope into the bowl. ring: for each bearing the crest x, y, z, the outer foot x, y, z and steepness 0-1, the inner foot x, y, z and steepness, and the share of the crown. rills: depth of the runnels down the inner slope, scree: share of it worn down to loose rock of the material `loose`, lawn: how much steeper turf holds inside the bowl than outside"""
    from scipy.interpolate import CubicSpline, PchipInterpolator; from scipy.spatial import cKDTree
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=np.asarray(ring,float); Q=np.r_[q,q[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,:2],axis=0),axis=1))]; n=int(L[-1]/cell); s=np.arange(n)/n*L[-1]
    A=np.stack([CubicSpline(L,Q[:,i],bc_type='periodic')(s) if i in(0,1,3,4,7,8) else PchipInterpolator(np.r_[L[:-1]-L[-1],L,L[1:]+L[-1]],np.r_[q[:,i],Q[:,i],Q[1:,i]])(s) for i in range(12)],1)
    def nz(k,a,b): w=gaussian_filter(r.normal(size=(k,n)),(a,b),mode=('nearest','wrap')); return w/w.std()
    rim,foot,st,inn,si,cr=A[:,:3].copy(),A[:,3:6],A[:,6],A[:,7:10],A[:,10],A[:,11]; e=foot[:,:2]-rim[:,:2]; e/=np.linalg.norm(e,axis=1)[:,None]; rim[:,:2]+=e*(nz(1,0,4.)[0]*2.6)[:,None]
    u=np.array([0,.08,.55,.72,1.]); steep=np.array([(0,1.),(.05,.95),(.34,.30),(.50,.15),(1,0)]); easy=np.c_[u,1-u]
    def side(end,share,k,pw):   # rows from the crest to the foot, spaced along the slope
        d=np.linalg.norm(end[:,:2]-rim[:,:2],axis=1); out=np.zeros((k,n,2)); x=np.linspace(0,1,k)**pw
        for j in range(n): p=easy+(steep-easy)*share[j]; m=np.c_[p[:,0]*d[j],p[:,1]*(rim[j,2]-end[j,2])]; a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1))]; out[:,j]=np.c_[np.interp(x*a[-1],a,m[:,0]),end[j,2]+np.interp(x*a[-1],a,m[:,1])]
        return out,x[:,None]
    O,x=side(foot,st,rows[0],1.25); D,Z=O[...,0],O[...,1]; k=rows[0]; win=np.interp(x,[0,.12,.5,1],[.15,1,.9,.25])*(.25+.75*st); mx=np.clip(.5+.6*nz(1,0,14),0,1); gul=np.abs(nz(k,k*.35,3.6)*mx+nz(k,k*.3,8.)*(1-mx))**.65*(.65+.5*np.clip(nz(k,k*.4,10),-1,1.4)); rib=np.abs(nz(k,k*.16,1.4))**.7; bd=np.interp((Z+nz(1,0,30)[0]*6)%60,np.arange(61),np.r_[(w:=np.repeat(r.normal(size=20),3)),w[:1]])
    D=D+win*(relief*(gul-gul.mean())+relief*ribs*(rib-rib.mean())+bed*bd+.30*nz(k,.8,.8)); D[-1]=O[-1,:,0]
    J,y=side(inn,si,rows[1],1.3); E,Y=J[...,0],J[...,1]; b=inn[:,:2]-rim[:,:2]; b/=np.linalg.norm(b,axis=1)[:,None]; E=E+np.interp(y,[0,.3,1],[0,1,0])*inside*(1.6*nz(rows[1],3,3)+.4*nz(rows[1],1,1))
    worn=np.zeros_like(E)
    if rills: ru=nz(rows[1],rows[1]*.5,2.6)*.75+nz(rows[1],rows[1]*.35,6.)*.55; ru=np.abs(ru)**.6; ru-=ru.mean(); big=nz(rows[1],rows[1]*.3,16.); fall_=np.interp(y,[0,.06,.35,.8,1],[0,.5,1,.55,0]); E=E+rills*fall_*ru; worn=np.interp(y,[0,.1,.5,.85,1],[1.3,1.1,.75,.25,-1])-1.1*ru+.42*big
    # the crown: blocks of rock with their own height and tilt, broken along joints
    m=int(L[-1]*40/(block[0]*block[1])); c=np.c_[r.uniform(0,L[-1],m),r.uniform(-20,20,m)]; hc=np.clip(r.normal(.5,.38,m),0,1.25); tl=r.normal(size=(m,2))*.10; K=cKDTree(np.concatenate([c+[o*L[-1],0] for o in(-1,0,1)])/block)
    def top(d): w=np.interp(np.abs(d),[0,5.5,11],[1,1,0]); p=np.c_[np.broadcast_to(s,d.shape).ravel(),d.ravel()]; t,i=K.query(p/block,2); a=i[:,0]%m; o=p-c[a]-np.c_[(i[:,0]//m-1)*L[-1],np.zeros(len(p))]; h=hc[a]+(tl[a]*o).sum(1)*.4-.30*np.clip(1-(t[:,1]-t[:,0])/.16,0,1); return np.clip(h,0,1.3).reshape(d.shape)*w*cr
    to,ti=top(-O[...,0]),top(E); Z=Z+crown*to+.25*nz(k,1,1)*win; Y=Y+crown*ti+.22*nz(rows[1],1.2,1.2)*np.minimum(1,(1-y)*4); ti[0]=to[0]; Y[0]=Z[0]; Z[-1]=foot[:,2]; Y[-1]=inn[:,2]
    out=lambda D_,Z_,e_:np.concatenate([rim[None,:,:2]+D_[...,None]*e_,Z_[...,None]],2); a,i_=out(D,Z,e),out(E,Y,b); f=foot[:,:2]; sk=lambda p,e_:np.stack([np.c_[p[:,:2]+e_*1.5,p[:,2]-2.5],np.c_[p[:,:2]+e_*4,p[:,2]-9]]); P_=np.concatenate([sk(a[-1],e)[::-1],a[::-1],i_[1:],sk(i_[-1],b)]); R_=len(P_); V=P_.reshape(-1,3)
    F=np.array([[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(R_-1) for j in range(n)]); w=V[F]; N=np.cross(w[:,2]-w[:,0],w[:,3]-w[:,1]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    if np.median(N[:,2])<0: F=F[:,::-1]; N=-N
    bare=np.concatenate([np.zeros((2,n)),to[::-1],ti[1:],np.zeros((2,n))])[:-1].ravel(); no=nz(R_,1.5,1.5)[:-1].ravel(); wet=np.concatenate([np.zeros((2,n)),((a[...,2]-foot[:,2])<wash*np.clip(st*4-3.2,0,1)+2*nz(k,2,3))[::-1]*(st>.85),np.zeros((R_-2-k,n))])[:-1].ravel()>0; rock=(N[:,2]<turf+.05*no)|(bare>.22+.05*no)|wet; hem=(np.arange(len(F))//n<2)|(np.arange(len(F))//n>=R_-3)
    if scree:   # each square is cut along the line between its two most alike corners, so that rock, loose stone and turf meet in a ragged edge
        def corner(f): q=np.zeros(len(V)); m=np.zeros(len(V)); [(np.add.at(q,F[:,c],f),np.add.at(m,F[:,c],1)) for c in range(4)]; return q/m
        tf=turf-lawn*np.repeat(np.arange(R_-1)>=2+rows[0],n); a_=corner(np.where(hem,-.3,np.maximum(np.maximum(tf+.05*no-N[:,2],(bare-.22-.05*no)*.6),wet*.2))); b_c=corner(np.concatenate([np.full((2+rows[0],n),-9.),worn[1:]-np.quantile(worn,1-scree),np.full((2,n),-9.)])[:-1].ravel().clip(-1,1)); kind_=np.where(a_>0,2,np.where(b_c>0,1,0)); t1=kind_[F[:,0]]==kind_[F[:,2]]; T_=np.concatenate([np.where(t1[:,None],F[:,[0,1,2]],F[:,[0,1,3]]),np.where(t1[:,None],F[:,[0,2,3]],F[:,[1,2,3]])]); rk,lo_=a_[T_].mean(1)>0,b_c[T_].mean(1)>0
        g.add(V,T_.tolist(),[np.zeros((3,2))]*len(T_),np.where(rk,I[mat],np.where(lo_,I[loose],I['ground'])),.5,True); g.sm=(~np.r_[hem,hem]).tolist()
    else: g.add(V,F.tolist(),[np.zeros((4,2))]*len(F),np.where(rock,I[mat],I['ground']),.5,True); g.sm=(~hem).tolist()
    row=np.repeat(np.arange(R_),n); wt=np.clip(1-np.abs(row-2)/9,0,1); wt[row<2]=1; wi=np.clip(1-np.abs(row-(R_-3))/7,0,1); wi[row>R_-3]=1
    S.over=dict(rings=[a[-1][:,:2],i_[-1][:,:2]],foot=foot[:,:3],inner=inn[:,:3],w=(wt,wi),n=n,out=e,reach=np.full(n,45.)); return S,None,[]
def monolith(rocks,mat='basalt',seed=5,ivy=.5):
    """standing slabs of rock that lean, with a broken top and creepers up one side: [x, y, z of the foot, width, thickness, height, turn, lean]"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for x,y,z,w,t,h,tu,ln in rocks:
        n,k=30,22; a=np.arange(n)/n*2*np.pi; v=np.linspace(0,1,k)[:,None]; f=lambda p,q:(lambda m:m/m.std())(gaussian_filter(r.normal(size=(k,n)),(p,q),mode=('nearest','wrap'))); sq=1/np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)))**.72; prof=np.interp(v,[0,.12,.55,.8,.93,1],[1.12,1.,.95,.80,.55,.05]); bump=1+.16*f(4,2.6)+.07*f(1.6,1.)+.05*np.round(f(1.,3)*1.2)
        X=np.cos(a)*sq*w/2*prof*bump; Y=np.sin(a)*sq*t/2*prof*bump+(v**1.6)*np.sin(ln)*h; Z=np.clip(v*1.04,0,1)*h*np.cos(ln*.6)*(1+.06*np.sin(a*2+seed)*v)-1.8*(1-v); c,s_=np.cos(tu),np.sin(tu); P_=np.stack([x+X*c-Y*s_,y+X*s_+Y*c,z+Z],2); P_=np.concatenate([P_,P_[:,:1]],1); face(g,P_,mat,away(P_,(x,y,z+h*.4)))
        for i in range(int(ivy*w*h*2.2)): j=int(r.integers(n//2+1,n-1)); q=int(k*r.random()**1.5*.9); tuft(g,P_[q,j],r.uniform(.35,.75),'leaf2',r)
    return S,None,[]
def viewdeck(w=24.,tiers=4,d=2.4,rise=.55,legs=7.,mat='bark',planks=0.):
    """timber viewing stand: long steps to sit on, going down towards the view, with a railing round it"""
    S=H.Scene(); g=S.g('b'); D=tiers*d
    r=np.random.default_rng(3); m=int(round(d/planks)) if planks else 0
    for i in range(tiers):
        z=rise*i+.9; box(g,(0,-D/2+d*i,z-rise/2),(w,.08,rise),0,I[mat])
        if not m: box(g,(0,-D/2+d*(i+.5),z),(w,d,.14),0,I[mat])
        for j in range(m): [box(g,(x*w/5,-D/2+d*(i+(j+.5)/m),z+.045+r.normal()*.006),(w/5-.02,d/m-.022,.05),0,I[mat],r.random()) for x in range(-2,3)]
        if m: box(g,(0,-D/2+d*(i+.5),z-.03),(w-.1,d,.05),0,I['dark'])
    for x in np.linspace(-w/2+.2,w/2-.2,7): [rod(g,(x,y,.9+rise*max(0,(y+D/2)/d-1)-legs),(x,y,.9+rise*max(0,(y+D/2)/d-1)),.13,mat,5) for y in(-D/2+.2,D/2-.2)]
    x=np.linspace(-w/2,w/2,int(w/2)+1); parapet(g,np.c_[x,0*x-D/2,0*x+.95],1.15,mat,1,(1.,.68,.36),.05); parapet(g,np.c_[x,0*x+D/2,0*x+.95+rise*(tiers-1)],1.15,mat,1,(1.,.68,.36),.05)
    for e in(-1,1): y=np.linspace(-D/2,D/2,tiers+1); parapet(g,np.c_[0*y+e*w/2,y,.95+rise*np.clip(np.arange(tiers+1),0,tiers-1)],1.15,mat,1,(1.,.68,.36),.05)
    return S,None,[]
def outline(a,b,least=2000):
    """rings round the ground between two lines that run side by side, also where one of them loops over itself. least: open patches between them smaller than this count as covered"""
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    q=np.r_[a,b[::-1]]
    if Polygon(q).is_valid: return [q]
    U=unary_union([Polygon(np.r_[a[j:j+2],b[j:j+2][::-1]]).convex_hull.buffer(.02) for j in range(len(a)-1)]); U=max(U.geoms,key=lambda g:g.area) if U.geom_type!='Polygon' else U; return [np.array(r.coords)[:-1] for r in(U.exterior,*[h for h in U.interiors if Polygon(h).area>least])]
def bluff(path,cell=2.2,rows=13,back=24.,col=(1.0,1.8),rough=1.,seed=5,mat='basalt',top='ground',bed=0.,dip=0.,hold=False,shelf=None,mantle=None,surf=0.,skirt=.16,arch=None,leaf=None,caves=(),ashore=None,uneven=0.,seep=(),chunk=0.,dry=(),tilt=None,bare=None,rust=(),rock=(),lace=0.):
    """cliff along a path with the land on its left, drawn as one surface with the strip of land behind it. path: x, y, z of the crest, z of the foot, share of standing columns 0-1, how far the foot stands out, how deep the lower part is hollowed. bed: thickness of the layers in a face of ash, dip: their slope along the path. hold: keep the land behind it at the height of the surface model. shelf: material of the level steps in the face, the ground above it when left out. mantle: for each point of the path the share of the face, from the top down, that leans back under turf with the harder beds showing through. surf: width of the broken water along the foot. back: how far the strip of land reaches, one number or one for each point of the path. skirt: share of the outward reach that the rock below the turf takes, high for a face that spreads towards the water. arch: for each point of the path how high a sea cave opens there as a share of the face; the water then runs in under the roof as far as the hollow is deep leaf: thinnest and thickest bed of a face built of level beds, each one standing out or back by its own amount and broken into blocks. caves: x, y, width, height and depth of hollows the sea has cut into such a face. ashore: lengths at the start and the end of the path whose foot stands on dry ground. uneven: 0 for columns of much the same width, 1 for wide and narrow ones side by side with some of the joints closed. seep: x, y, reach and material of stretches where water keeps the rock wet. chunk: how far the blocks of a broken face stand in and out; the roof of the hollow is then uneven too. tilt: fall of the beds per metre east and north, for ash that leans away from a crater. bare: for each point of the path the height over the foot below which the sea keeps the turf away. rust: x, y, reach and height over the foot of places whose upper beds have weathered orange. rock: outlines in which nothing grows, neither on the face nor on the land behind it. lace: width of an unbroken belt of froth along the foot"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; fi=np.arange(0,L[-1]+.5,1.); sm=lambda i,w:gaussian_filter1d(np.interp(fi,L,q[:,i]),w,mode='nearest'); A=np.stack([sm(0,3),sm(1,3),sm(2,2),sm(3,2),sm(4,2),sm(5,4),sm(6,3)],1)
    s=[];of=[];br=[];ht=[]; x=0.
    while x<fi[-1]:   # three corners to a column, one sample for each length of broken rock
        c=np.interp(x,fi,A[:,4])
        if c>.3: w=r.uniform(*col); o=r.normal()*.38; b=r.random(); h=r.normal()*.8; w,o,j_=(w*np.exp(r.normal()*.55*uneven),o*(1+.7*uneven),.42*(r.random()**(1.5*uneven)*(1+.8*uneven))) if uneven else (w,o,.42); s+=[x,x+w*.2,x+w*.8]; of+=[o+.08-j_ if uneven else o-.34,o+.08,o+.08]; br+=[b]*3; ht+=[h]*3; x+=w
        else: s.append(x); of.append(0); br.append(r.random()); ht.append(r.normal()*.5); x+=cell
    if leaf:   # joints part a face of level beds into square buttresses; the sea has opened some of them into dark slots
        jn=[]; x=r.uniform(4,12)
        while x<fi[-1]: big=r.random()<.42; jn.append((x,r.uniform(1.2,2.6) if big else r.uniform(.35,.8),r.uniform(3.6,6.5) if big else r.uniform(.8,2.),r.uniform(.35,1.15),r.normal()*.10,r.normal()*1.1)); x+=r.uniform(6,20)
        s=np.sort(np.r_[s,[x+sw*q_ for x,sw,*_ in jn for q_ in(-1.12,-.86,.86,1.12)]]); s=s[(s>=0)&np.r_[True,np.diff(s)>.05]]; of=[0]*len(s); br=r.random(len(s)); ht=gaussian_filter1d(r.normal(size=len(s)),.7)*.6
    s=np.array([v for v in s if v<=fi[-1]]); n=len(s); of,br,ht=(np.array(v)[:n] for v in(of,br,ht)); a=np.stack([np.interp(s,fi,A[:,j]) for j in range(7)],1); d=np.gradient(np.stack([gaussian_filter1d(A[:,j],5,mode='nearest') for j in(0,1)],1),axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; N=np.stack([np.interp(s,fi,-d[:,1]),np.interp(s,fi,d[:,0])],1); N/=np.linalg.norm(N,axis=1)[:,None]
    def nz(k,p,w): # noise with an even grain in metres along the path
        m=int(fi[-1]/1.)+2; v=gaussian_filter(r.normal(size=(k,m)),(p,w),mode='nearest'); v/=v.std()+1e-9; return np.stack([np.interp(s,np.arange(m),t) for t in v])
    k=rows; v=np.linspace(0,1,k)[:,None]; cs=a[:,4]; zt=a[:,2]+ht*np.clip(cs,.25,1); hgt=np.maximum(zt-a[:,3],.4); Z=a[:,3]+hgt*v; full=np.clip(hgt/9,0,1)
    if leaf:   # two rows to a bed, so that its upper and lower edges are sharp
        lo_=a[:,3].min()-.1; th=[]
        while lo_+sum(th)<zt.max()+1+abs(dip)*fi[-1]: th.append(r.uniform(1,1.9)*leaf[0] if r.random()<.5 else r.uniform(.4,1)*leaf[1])
        k=2*len(th); zr=np.repeat(lo_-abs(dip)*fi[-1]*0+np.r_[0,np.cumsum(th)],2)[1:-1]; Z=np.clip(zr[:,None]+dip*(s-fi[-1]/2)+.30*nz(1,0,16)[0],a[:,3],zt); v=(Z-a[:,3])/hgt
    mt=np.zeros(n) if mantle is None else np.interp(s,fi,gaussian_filter1d(np.interp(fi,L,mantle),6,mode='nearest')); mt=mt if mantle is None else np.where(mt>.02,np.clip(mt+.10*nz(1,0,11)[0]+.05*nz(1,0,2.5)[0],0,.86),0); vb=1-mt; lean=np.clip(mt/.2,0,1)
    D=a[:,5]*((1-lean)*(1-v)**1.7+lean*np.where(v<vb,1-skirt*(v/np.maximum(vb,.05))**(1 if arch is None else .8),(1-skirt)*(1-v)/np.maximum(mt,.05)))+rough*full*(1.5*nz(k,k*.4,9)+.55*nz(k,k*.12,2.6)+.22*nz(k,.8,1.))*(1-.55*cs)+of*cs*full+cs*full*(.55*(v<br*.9)+.45*(v<(br*7.3)%1*.7))-a[:,6]*(np.interp(v if not chunk else v+.09*nz(1,0,7)[0]+.05*nz(1,0,2.2)[0],[0,.35,.62,.8],[.8,1,.35,0]) if arch is None else 0)
    if chunk:   # courses two or three rows high, each parted into blocks at its own places
        i_=0
        while i_<k: m_=int(r.integers(2,4)); cut_=np.cumsum(r.uniform(1.4,5.2,int(fi[-1]/1.4)+2)); D[i_:i_+m_]+=chunk*full*(r.normal(size=len(cut_))*.62)[np.searchsorted(cut_,s)]+chunk*r.normal()*.22; i_+=m_
    if bed: w=np.repeat(r.normal(size=80),2); t=(Z+(dip*s if tilt is None else tilt[0]*a[:,0]+tilt[1]*a[:,1]+1.5*nz(1,0,40)[0]))/bed; D=D+full*(.75*np.interp(t%158,np.arange(159),np.r_[w[:158],w[:1]])+.5*np.interp(v,[0,.15,.3],[-1.2,-.4,0]))
    if leaf:
        up_=Z-a[:,3]; cl=np.zeros((k,n)); bt=np.zeros(n)
        for i_,(x_,sw,dp,hh,sl,o_) in enumerate(jn):
            w_=(jn[i_+1][0] if i_+1<len(jn) else fi[-1])-x_; in_=(s>=x_)&(s<x_+w_); bt[in_]=o_-.5*np.abs(2*(s[in_]-x_)/w_-1)**6; cl=np.maximum(cl,dp*np.exp(-np.abs((s-x_+(up_-4)*sl)/sw)**9)*np.clip((hh*hgt-up_)/2+.5,0,1))
        bw=np.full(n,float(back)) if np.isscalar(back) else np.interp(s,fi,np.interp(fi,L,back)); cl=np.minimum(cl,.55*bw); hol_=cl.copy(); D=np.maximum(D+bt+np.clip(1-up_/2.8,0,1)**1.3*np.clip(1.7+1.1*nz(1,0,5)[0],0,4),-.9)-cl; D=np.maximum(D,-np.minimum(1.+7*np.clip(1-v,0,1)**.7,.6*bw)); D=np.repeat((D[0::2]+D[1::2])/2,2,0)
        for i_,t_ in enumerate(th):   # soft thin beds are worn back between the hard ones
            cut_=np.cumsum(r.uniform(1.3,7.,int(fi[-1]/1.3)+2)); D[2*i_:2*i_+2]+=np.clip(hgt/5,.3,1)*(r.normal()*.17-.34*(t_<leaf[0]*1.6)*(r.random()<.7)+(r.normal(size=len(cut_))*.21)[np.searchsorted(cut_,s)])
        for x_,y_,w_,h_,d_ in caves:
            u_=(s-s[np.hypot(a[:,0]-x_,a[:,1]-y_).argmin()])/(w_/2); cv_=np.minimum(d_,.55*bw)*np.clip(1.5*(1-np.abs(u_)**2.6),0,1)*np.clip((h_*np.clip(1-np.abs(u_)**3,0,1)**.5-(Z-a[:,3]))/.9+.35*nz(k,2,1.5),0,1); D-=cv_; hol_+=cv_
        last=np.maximum((zr[:,None]+dip*(s-fi[-1]/2)<zt-.02).sum(0)-1,0); D=np.take_along_axis(D,np.minimum(np.arange(k)[:,None],last),0)
    if mantle is not None: D=D*np.clip((1-v)*5,0,1)   # the edge itself stays where the strip behind it begins
    if arch is not None:   # the back wall of a cave stands far in, its roof comes forward again within a few metres
        op=np.interp(s,fi,gaussian_filter1d(np.interp(fi,L,arch),2.,mode='nearest')); w=np.interp(v/np.maximum(op,.02),[0,.6,.86,1.,1.1],[1,1,.86,.22,0])*np.clip(op*6,0,1); D=D*(1-w)+(a[:,5]-a[:,6]+(D-a[:,5])*.12)*w; a[:,5]-=a[:,6]*np.clip(op*6,0,1)
    D[0]=a[:,5]; P_=np.stack([np.c_[a[:,:2]-N*D[i][:,None],Z[i]] for i in range(k)]); f=np.c_[a[:,:2]-N*a[:,5:6],a[:,3]]; crest=P_[-1].copy()
    off=[1.2,3.5,7.5,13.,18.5,1.*back] if np.isscalar(back) else [k_*np.interp(s,fi,gaussian_filter1d(np.interp(fi,L,back),5,mode='nearest')) for k_ in(.06,.18,.38,.62,.85,1.)]; base=np.c_[a[:,:2],zt]; low=gaussian_filter1d(zt,2.5); land_=np.stack([np.c_[base[:,:2]+N*np.reshape(o,(-1,1)),low+.5*np.minimum(1,o/3)+.25*nz(1,0,4)[0]*(np.asarray(o)<15)] for o in off]); e=N
    sk0=np.stack([np.c_[f[:,:2]-e*4,f[:,2]-9],np.c_[f[:,:2]-e*1.5,f[:,2]-2.5]]); l=land_[-1]; sk1=np.stack([np.c_[l[:,:2]+e*1.5,l[:,2]-2.5],np.c_[l[:,:2]+e*4,l[:,2]-9]]); Q=np.concatenate([sk0,P_,land_,sk1]); R_=len(Q); V=Q.reshape(-1,3)
    F=np.array([[i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j] for i in range(R_-1) for j in range(n-1)]); w=V[F]; M_=np.cross(w[:,2]-w[:,0],w[:,3]-w[:,1])
    if np.median(M_[(np.arange(len(F))//(n-1))>k+2][:,2])<0: F=F[:,::-1]; M_=-M_
    big_=np.linalg.norm(M_,axis=1)>2e-3; M_/=np.linalg.norm(M_,axis=1)[:,None]+1e-9; row=np.arange(len(F))//(n-1); up=row>=k+1; easy=~up&(M_[:,2]>.78)&(row>1); wet_=np.full(len(F),I[mat]); mid_=V[F].mean(1)
    for x_,y_,r_,m_ in seep: wet_[np.hypot(mid_[:,0]-x_,mid_[:,1]-y_)*(1+.12*np.sin(np.arange(len(F))%(n-1)*1.7))<r_]=I[m_]
    if leaf: g.add(V,F[big_].tolist(),[np.zeros((4,2))]*int(big_.sum()),np.where(up,I[top],I[mat])[big_],.5,True); g.sm=(up&(row<R_-3))[big_].tolist(); hf=np.zeros(len(V)); hf[2*n:(2+k)*n]=hol_.ravel(); g.rnd=(.5-.44*np.clip((hf[F].mean(1)-.5)/3.2,0,1))[big_].tolist()   # daylight does not reach the back of a slot
    elif mantle is None: g.add(V,F.tolist(),[np.array([[a_,0],[b_,0],[c_,0],[d_,0]]) for a_,b_,c_,d_ in s[F%n]/4] if mat in('colonnade','mossrock') else [np.zeros((4,2))]*len(F),np.where(up,I[top],np.where(easy,I[shelf or top],wet_)),.5,True); g.sm=((up&(row<R_-3))|(easy)).tolist()
    else:   # each corner knows how far it is into the turf, and the edge between turf and rock is drawn from that number on the faces it crosses
        fv=np.r_[0,0,v[:,0],np.ones(R_-2-k)][:,None]*np.ones(n); hi_=np.maximum((np.maximum(vb,.02)+.05*nz(R_,1.2,1.6)-fv)*3,(.30+.06*nz(R_,1.,1.4))*np.ones((R_,n))); mz=np.zeros(len(V)); ct=np.zeros(len(V)); [(np.add.at(mz,F[:,c],M_[:,2]),np.add.at(ct,F[:,c],1)) for c in range(4)]; mz/=np.maximum(ct,1); turf_=np.where(hi_.ravel()>.62,mz-.72,mz-hi_.ravel()); turf_=np.where(fv.ravel()<.12,-1,turf_); turf_[(k+2)*n:]=1
        if bare is not None: bz=np.interp(s,fi,gaussian_filter1d(np.interp(fi,L,bare),4,mode='nearest')); bz=np.where(bz>1,bz+np.minimum(.22*bz,5.)*(nz(1,0,9)[0]+.6*nz(1,0,3)[0]),-99); up_=V[:,2]-np.tile(a[:,3],R_)-np.tile(bz,R_); turf_=np.where(up_<4,np.minimum(turf_,np.clip(up_*.16,-1,1)),turf_)
        for q_ in rock:
            import cv2
            ed=np.array([cv2.pointPolygonTest(np.asarray(q_,np.float32).reshape(-1,1,2),(float(x_),float(y_)),True) for x_,y_ in V[:,:2]]); turf_=np.minimum(turf_,np.clip(-ed*.12+np.tile(.5*nz(1,0,6)[0]+.3*nz(1,0,2)[0],R_),-1,1))
        t1=(turf_[F[:,0]]>0)==(turf_[F[:,2]]>0); T_=np.concatenate([np.where(t1[:,None],F[:,[0,1,2]],F[:,[0,1,3]]),np.where(t1[:,None],F[:,[0,2,3]],F[:,[1,2,3]])]); e_=np.clip(turf_*1.6,-.5,.5); et=e_[T_]; rw_=np.r_[row,row]; edge=(et.min(1)<.5)&(et.max(1)>-.5)&((rw_<k+2)|(len(rock)>0)&(rw_<R_-2)) if mat=='tuffbed' else np.zeros(len(T_),bool); gr_=np.where(edge,True,turf_[T_].mean(1)>0)|np.r_[up,up]&(len(rock)==0); roof=np.zeros((R_,n),bool)   # the ground picture shows the water of a cave where its roof stands
        if arch is not None: roof[k+2:k+8]=(np.array([np.broadcast_to(o,n) for o in off])<-a[:,5]+1)&(op>.05)
        uv_=np.stack([et*edge[:,None],0*et],2)
        if mat=='tuffbed':   # orange beds high on the face, and no daylight far in under a roof
            gl=np.zeros((R_,n)); gl[2:k+2]=np.clip((-D-3.)/10.,0,1); ru=np.zeros(len(V))
            for x_,y_,r_,h_ in rust: ru=np.maximum(ru,np.clip(1.4*(1-np.hypot(V[:,0]-x_,V[:,1]-y_)/r_),0,1)*np.clip((V[:,2]-np.tile(a[:,3],R_)-h_)/5.,0,1))
            gl=np.round(gl*12)/12; ru=np.round(ru*12)/12; uv_[...,1]=gl.ravel()[T_]; uv_[...,0]=np.where(edge[:,None],uv_[...,0],ru[T_]); uv_[gr_&~edge]=0
        g.add(V,T_.tolist(),uv_,np.where(edge,I['turftuff'],np.where(gr_,np.where((rw_>=k+3)&~roof.ravel()[T_].any(1),I[top],I['lawn']),I[mat])),.5,True); g.sm=(gr_&(rw_<R_-3)).tolist()
    if lace:
        from coast import froth; ok=np.ones(n,bool) if arch is None else op<.3
        for x_,y_,r_ in dry: ok&=np.hypot(f[:,0]-x_,f[:,1]-y_)>r_
        for i_ in np.split(np.arange(n),np.nonzero(np.diff(ok.astype(int)))[0]+1):
            if ok[i_[0]] and len(i_)>4: froth(g,f[i_,:2],-N[i_],lace,f[i_,2]+.93,r)
    if surf:   # water broken white along the foot, wide in some places and gone in others
        q_=gaussian_filter1d(np.arange(int(fi[-1]))*0+r.normal(size=int(fi[-1])),2.2); q_/=q_.std(); q2=gaussian_filter1d(r.normal(size=len(q_)),9.); q2/=q2.std(); m_=np.arange(len(q_)); wd=np.clip(surf*(.5+.45*q2+.45*q_),0,surf*1.5); fx=np.stack([np.interp(m_,s,f[:,j]) for j in range(3)],1); ne=np.stack([np.interp(m_,s,-N[:,j]) for j in(0,1)],1); ne/=np.linalg.norm(ne,axis=1)[:,None]; gap=.35*np.abs(q_)
        for x_,y_,r_ in dry: wd=wd*(np.hypot(fx[:,0]-x_,fx[:,1]-y_)>r_)   # where a beach lies before the cliff
        for lay,(b0_,b1_) in enumerate(((-1.5,.5),(.62,.8),(.95,1.02))):
            p0=np.c_[fx[:,:2]+ne*(b0_*wd if b0_>0 else 0*wd+b0_)[:,None],fx[:,2]+.93+.01*lay]; p1=np.c_[fx[:,:2]+ne*(b1_*wd+gap*(lay>0))[:,None],fx[:,2]+.93+.01*lay]; on=np.nonzero((wd[:-1]>.25)&(wd[1:]>.25)&((q_[:-1]>-.5+.5*lay)))[0]; W_=np.r_[p0,p1]; nn=len(p0); FF=np.c_[on,on+nn,on+nn+1,on+1]; z_=np.cross(W_[FF[:,1]]-W_[FF[:,0]],W_[FF[:,3]]-W_[FF[:,0]])[:,2]; FF=np.where((z_<0)[:,None],FF[:,::-1],FF); g.add(W_,FF.tolist(),[np.zeros((4,2))]*len(FF),I['foam'],.5,True)
    vr=np.repeat(np.arange(R_),n); wt=np.clip(1-(vr-2)/3,0,1); wt[vr<2]=1; b0=k+1; wi=np.clip((vr-b0-1)/(R_-3-b0-1),0,1); S.over=dict(rings=outline(f[:,:2],l[:,:2],*(() if arch is None else (4,))),foot=f,**(dict(wet=(s>=ashore[0])&(s<=fi[-1]-ashore[1])) if ashore else {}),**({} if arch is None else dict(deep=a[:,6]*np.clip(op*6,0,1),tops=outline(np.where(a[:,5:6]<0,crest[:,:2],f[:,:2]),l[:,:2],4))),inner=l,w=(wt,wi),n=n,out=-N,reach=np.full(n,3.)+np.maximum(a[:,5],0)+(0 if arch is None else 30.*np.clip(op*6,0,1)),hold=hold,lay=(k+2,(.06,.25,.6,.92,1.,1.)),seen=np.concatenate([np.ones((2,n),bool)&(a[:,5]>-.25),D>-.25,np.ones((len(Q)-2-k,n),bool)]).ravel()); return S,None,[]
def flowing(half,thin): return 4*(int(np.clip(round(2*np.log2(max(half,.25)/.25)),0,7))+8*int(np.clip(round(thin*3),0,3)))
def mistcloud(g,r,at,w,h,n=3):
    """cloud of fine drops: upright sheets through one point, each thinning out towards its edge"""
    for j in range(n):
        a=np.pi*(j+r.uniform(-.2,.2))/n; d=np.array([np.cos(a),np.sin(a)]); u=np.linspace(-1,1,5); v=np.linspace(0,1,4); s_=r.uniform(.8,1.15); o=r.normal(size=2)*w*.10; P_=np.stack([np.c_[at[0]+o[0]+d[0]*u*w*s_,at[1]+o[1]+d[1]*u*w*s_,0*u+at[2]+k*h*s_] for k in v]); grid(g,P_,I['spray'],uv=np.stack([np.broadcast_to(u,(4,5)),np.broadcast_to(v[:,None],(4,5))],2),rnd=r.random())
def falling(g,r,x,y,z1,z0,w,b,out,thin,hit=0.,back=1.):
    """one stream of a waterfall: sheets of water one behind the other that widen and part on the way down, with the cloud and the churned water where they land. thin: 0 a full stream to 1 a few drops, hit: share of the drop at which a ledge throws it outwards, back: how far the stream is seen running up to the edge"""
    b=np.radians(b); e=np.array([np.cos(b),np.sin(b)]); t=np.array([-e[1],e[0]]); h=z1-z0; k=max(10,int(h*.75)); v=np.linspace(0,1,k); u=np.linspace(-1,1,7); sm=lambda a:gaussian_filter1d(r.normal(size=k),2.2)*a
    for off,wd,lo in ((-.30,.92,thin),(.0,1.,thin),(.34,1.10,min(1,thin+.33)),(.62,1.25,min(1,thin+.67)),(-.12,.6,thin))[:5 if w>1.6 else 3]:
        H=w/2*wd; far=out+off*min(1.2,w/2.4); kick=np.where(v>hit,1-np.exp(-(v-hit)*9),0) if hit else 0*v; o=far*v**.5+kick*(.55+.4*off)*min(1,w/2); wide=H*(1+(.42+.25*lo+.3*(w<1.6))*v**1.25+.24*kick)*(1+sm(.10 if w>1.6 else .22)*v**.5); c=np.cumsum(sm(.05))*(w*.3 if w>1.6 else .75)*v**.5; ph=r.uniform(0,6,2)
        P_=np.stack([np.c_[x+t[0]*(c[i]+wide[i]*u)+e[0]*(o[i]+.22*H*(1-u*u)*v[i]**.3+.10*H*np.sin(u*3.1+ph[0]+v[i]*5)),y+t[1]*(c[i]+wide[i]*u)+e[1]*(o[i]+.22*H*(1-u*u)*v[i]**.3+.10*H*np.sin(u*3.1+ph[0]+v[i]*5)),0*u+z1-(h+.15)*v[i]] for i in range(k)])
        lip=np.stack([np.c_[P_[0,:,:2]-np.r_[e*q],0*u+z1+dz] for q,dz in((back,.10),(back*.45,.08))]); P_=np.concatenate([lip,P_]); vv=np.r_[0,0,v]*100
        grid(g,P_,I['falls'],uv=np.stack([np.broadcast_to(u+flowing(H,lo),(k+2,7)),np.broadcast_to(vv[:,None],(k+2,7))],2),rnd=r.random())
    foot=np.array([x,y])+e*(out+(.5 if hit else 0)*min(1,w/2)); full=1-.6*thin
    mistcloud(g,r,(*foot,z0-.1),(w*.75+1.)*full,(w*.75+1.3)*full,4 if w>1.6 else 3); w>1.6 and mistcloud(g,r,(*foot,z0-.1),w*1.3+1.5,w*.5+.9,4)
    R_=min(9.,(1.6+w*1.75)*full+.3); a=np.linspace(0,2*np.pi,17); q=np.linspace(0.02,1,4)[:,None]; L_=np.stack([q*np.cos(a)*R_,q*np.sin(a)*R_*.86],2); c=foot+e*w*.25; grid(g,np.concatenate([L_[...,:1]*e[0]+L_[...,1:]*t[0]+c[0],L_[...,:1]*e[1]+L_[...,1:]*t[1]+c[1],0*L_[...,:1]+z0+.13],2),I['spray'],uv=L_,rnd=(R_-1)/9)
def rill(g,r,line,w,wet=1.):
    """water that keeps to the rock: narrow strands along a line of points from the edge down, which part and join and break off where the rock steps back"""
    q=np.asarray(line,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; d=q[-1,:2]-q[0,:2]; e=d/(np.linalg.norm(d)+1e-6) if np.linalg.norm(d)>.2 else np.array([0,-1.]); t=np.array([-e[1],e[0]])
    n=max(2,int(w*4.5)); runs=[]
    for j in range(n):   # each strand comes down in two or three lengths, with rock showing between them
        cut=np.sort(r.uniform(.18,.86,r.integers(1,3))); runs+=[(j,a,b) for a,b in zip(np.r_[0 if j<1 else r.uniform(0,.2),cut+r.uniform(.03,.10,len(cut))],np.r_[cut,1. if j<2 else r.uniform(.9,1.)]) if b-a>.08]
    sway=np.cumsum(gaussian_filter1d(r.normal(size=(n,64)),2.5,axis=1),1)*.075
    for j,a,b in runs:
        k=max(6,int((b-a)*L[-1]*1.1)); v=np.linspace(a,b,k); p=np.stack([np.interp(v*L[-1],L,q[:,i]) for i in range(3)],1); c=((j+.5)/n-.5)*w*1.5*(.6+.4*v)+np.interp(v,np.linspace(0,1,64),sway[j]); s_=r.uniform(.17,.36)*(1+1.5*v)*np.interp(v-a,[0,.05],[.45,1]); u=np.array([-1,0,1.]); lo=(.67,1.,.67,1.)[j%4] if wet>.3 else (1.,.67)[j%2]
        P_=np.stack([np.c_[p[i,0]+t[0]*(c[i]+s_[i]*u)+e[0]*(.06+.03*j),p[i,1]+t[1]*(c[i]+s_[i]*u)+e[1]*(.06+.03*j),0*u+p[i,2]] for i in range(k)]); grid(g,P_,I['falls'],uv=np.stack([np.broadcast_to(u+flowing(.35,lo),(k,3)),np.broadcast_to(v[:,None]*96,(k,3))],2),rnd=r.random())
    f=q[-1]; mistcloud(g,r,(f[0],f[1],f[2]-.1),w*.5+.4,w*.4+.5,2); a=np.linspace(0,2*np.pi,13); R_=w*.8+1.2; s_=np.linspace(0.02,1,3)[:,None]; L_=np.stack([s_*np.cos(a)*R_,s_*np.sin(a)*R_],2); grid(g,np.concatenate([L_+f[:2],0*L_[...,:1]+f[2]+.12],2),I['spray'],uv=L_,rnd=(R_-1)/9)
def cascade(streams,pool=None,seed=4,rills=()):
    """falling water in front of a cliff. streams: x, y, z of the lip, z of the pool, width, bearing it falls towards, how far it springs out, how loose it is from 0 to 1, share of the drop at which it strikes a ledge. rills: line of points down the rock, width and how much water it carries. pool: outline and level"""
    from landmarks import prism
    S=H.Scene(); g=S.g('falls'); r=np.random.default_rng(seed)
    for x,y,z1,z0,w,b,out,*o in streams: falling(g,r,x,y,z1,z0,w,b,out,*(o or [0.]))
    for q in rills: rill(g,r,*q)
    if pool: prism(S.g('b'),np.asarray(pool[0],float),pool[1]-1.6,pool[1],'water','water')
    return S,None,[]
def pavement(ring,shore,sea,rise=2.2,drop=.7,leaf=(.14,.42),strike=0.,cell=(2.3,.9),wave=.5,pools=.18,seed=6,mat='shale'):
    """floor of rock that the sea has planed off across thin beds: long low steps running with the beds, highest along the shore and under water at the outer edge. ring: outline, shore: the line at the foot of the cliff, sea: height of the water, strike: bearing the beds run in, pools: share of the floor that holds water"""
    from shapely.geometry import Polygon,LineString; from shapely import contains_xy,distance,points; from scipy.ndimage import binary_opening,label
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); q=np.asarray(ring,float); P_=Polygon(q).buffer(0); b=np.radians(strike); e=np.array([np.cos(b),np.sin(b)]); f=np.array([-e[1],e[0]]); uv=np.c_[q@e,q@f]; lo,hi=uv.min(0)-3,uv.max(0)+3; nu,nv=(np.ceil((hi-lo)/cell).astype(int)+1)
    G=np.stack(np.meshgrid(lo[0]+np.arange(nu)*cell[0],lo[1]+np.arange(nv)*cell[1],indexing='ij'),-1)+r.uniform(-.36,.36,(nu,nv,2))*cell; XY=G[...,:1]*e+G[...,1:]*f; pt=points(XY[...,0],XY[...,1]); ln=LineString(shore); rim=P_.exterior.difference(ln.buffer(6.)); di,do=distance(pt,ln),distance(pt,rim); t=di/np.maximum(di+do,.1); in_=binary_opening(contains_xy(P_,XY[...,0],XY[...,1]),np.ones((3,3)))
    def nz(a,c): v=gaussian_filter(r.normal(size=(nu,nv)),(a/cell[0],c/cell[1])); return v/v.std()
    h=sea+rise-(rise+drop)*t**1.25+wave*(.62*nz(17,3.2)+.36*nz(7,1.3)+.42*nz(22,16)+.22*r.normal(size=(nu,nv))); h=np.where(in_,h,sea-9); lb,m_=label(h>sea-.3); h=np.where((h>sea-.3)&(np.bincount(lb.ravel(),minlength=m_+1)[lb]<14),sea-9,h); lv=[sea-drop-.5]
    while lv[-1]<h.max(): lv.append(lv[-1]+(r.uniform(1,1.8)*leaf[0] if r.random()<.5 else r.uniform(.45,1)*leaf[1]))
    id_=np.arange(nu*nv).reshape(nu,nv); a_,b_,c_,d_=(x.ravel() for x in(id_[:-1,:-1],id_[1:,:-1],id_[1:,1:],id_[:-1,1:])); T_=np.r_[np.c_[a_,b_,c_],np.c_[a_,c_,d_]]; xy=XY.reshape(-1,2); h=h.ravel()
    def cutter(T_,w,z0,z1,m,wall=True):   # the part of each triangle where w is positive, laid flat at z1, with a riser down to z0
        p=w[T_]>0; c=p.sum(1); full=T_[c==3]; add=lambda V,k,m_:len(V) and g.add(V.reshape(-1,3),np.arange(len(V)*k).reshape(-1,k).tolist(),[np.zeros((k,2))]*len(V),I[m_],.5)
        add(np.dstack([xy[full],np.full((len(full),3,1),z1)]),3,m)
        for n_ in(1,2):
            q_=T_[c==n_]; o=np.argmax((p[c==n_]==(n_==1)),1); q_=np.stack([np.take_along_axis(q_,((o+i)%3)[:,None],1)[:,0] for i in range(3)],1); A,B,C=(xy[q_[:,i]] for i in range(3)); wa,wb,wc=(w[q_[:,i]] for i in range(3)); X=A+(B-A)*(wa/(wa-wb+1e-12))[:,None]; Y=A+(C-A)*(wa/(wa-wc+1e-12))[:,None]; Z=lambda v,z:np.c_[v,np.full(len(v),z)]
            if n_==1: add(np.stack([Z(A,z1),Z(X,z1),Z(Y,z1)],1),3,m); L_,R_=X,Y
            else: add(np.stack([Z(X,z1),Z(B,z1),Z(C,z1),Z(Y,z1)],1),4,m); L_,R_=Y,X
            if wall: add(np.stack([Z(L_,z0),Z(R_,z0),Z(R_,z1),Z(L_,z1)],1),4,m)
    lv=np.array(lv); at=np.searchsorted(lv,h,'right')-1
    for i in range(1,len(lv)):
        top_=h[T_].min(1)<(lv[i+1] if i+1<len(lv) else 1e9); cutter(T_[(h[T_].max(1)>lv[i])&top_],h-lv[i],lv[i-1]-.02,lv[i],mat)
    if pools:   # sea water left standing on the lower beds
        w=nz(6,1.8).ravel(); w=w-np.quantile(w,1-pools)
        for i in range(1,len(lv)):
            if sea+.25<lv[i]<sea+rise*.75: cutter(T_[(at[T_]==i).all(1)],w,0,lv[i]+.025,'water',False)
    return S,None,[]
# old trees
def branch(g,C,R_,n=9,mat='oldbark',groove=0.,seed=0,burl=0):
    """a crooked limb along the points C with radii R_. groove: how deep the furrows run between the ribs of an old trunk, burl: number of swellings on it"""
    C=np.asarray(C,float); R_=np.asarray(R_,float); r=np.random.default_rng(seed); d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; x=np.cross(d[0],(0,1.,0) if abs(d[0][1])<.8 else (1.,0,0)); X=[]
    for t in d: x=x-t*(x@t); x/=np.linalg.norm(x); X.append(x)
    X=np.array(X); Y=np.cross(d,X); a=np.arange(n+1)/n*2*np.pi; turn=np.linspace(0,1.3,len(C))[:,None]; w=1+groove*(np.sin(a*3+r.random()*6+turn*.8)*.6+np.sin(a*5+r.random()*6+turn)*.5)+groove*.55*np.c_[(lambda q:np.c_[q,q[:,:1]])(gaussian_filter(r.normal(size=(len(C),n)),(.8,.6),mode=('nearest','wrap'))*2)]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))][:,None]
    for _ in range(burl): u,b=r.uniform(.12,.8)*s[-1,0],r.random()*2*np.pi; k=R_[int(np.argmin(np.abs(s[:,0]-u)))]; w=w+r.uniform(.14,.34)*np.exp(-((s-u)/(k*r.uniform(.45,.8)))**2-((np.abs(a-b+np.pi)%(2*np.pi)-np.pi)/.55)**2)
    grid(g,C[:,None]+(X[:,None]*np.cos(a)[None,:,None]+Y[:,None]*np.sin(a)[None,:,None])*(R_[:,None]*w)[...,None],I[mat],smooth=True,flip=False)
def spray(g,c,out,s,r,mat='frond',flat=.42):
    """a flat twig with needles in two ranks, lying nearly level, pointing outwards and hanging a little at its tip"""
    u=np.asarray(out,float)*[1,1,.25]+r.normal(size=3)*[.45,.45,.16]-[0,0,.16]; u/=np.linalg.norm(u)+1e-9; n=UP+r.normal(size=3)*flat; w=np.cross(n,u); w/=np.linalg.norm(w)+1e-9; u=u*s; w=w*s*.62; g.add([c-u-w,c+u-w,c+u+w,c-u+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.25+.75*r.random())
def old_tree(wood,crown,h=14.,spread=15.,girth=6.,stems=3,limbs=4,seed=3,cards=26,size=.62,n=12,rings=9,burl=0):
    """an aged tree whose stems have grown together: a fluted trunk that forks low, crooked limbs that reach out level and flat sprays of needles at their ends"""
    from scipy.ndimage import gaussian_filter1d
    r=np.random.default_rng(seed); rb=girth/2/np.pi; ends=[]; c0=np.array([0,0,h*.52]); ex=np.array([spread/2,spread/2,h*.48])
    for i in range(stems):
        a=i/stems*2*np.pi+r.random()*.7; o=np.array([np.cos(a),np.sin(a),0]); fork=h*r.uniform(.17,.27); k=rb*(.70*r.uniform(.82,1.12) if stems>1 else 1.); t=np.linspace(0,1,rings)[:,None]; foot=o*rb*(.42 if stems>1 else 0.); top=o*(rb*1.05+h*.035)+[0,0,fork]
        C=foot+(top-foot)*t+gaussian_filter1d(np.cumsum(r.normal(size=(rings,3))*[.10,.10,0],0),rings/9,axis=0)*rb; C[0,2]=-.5; prof=k*np.interp(t[:,0],[0,.09,.25,.7,1],[1.85,1.34,1.,.88,.80])
        for j in range(limbs):
            lead=j==1; b=a+(j-(limbs-1)/2)*(2*np.pi/stems/limbs*1.15)+r.normal()*.16; el=(.06,.95,.36,1.25,.66)[j%5]+r.normal()*.08; e=c0+np.array([np.cos(b)*np.cos(el),np.sin(b)*np.cos(el),np.sin(el)-.18])*ex*r.uniform(.74,.90); s=C[-1] if lead else C[int(r.integers(rings//2,rings-1))]; t2=np.linspace(0,1,10)[:,None]
            bow=np.sin(np.pi*t2)*(np.array([0,0,h*.055*(1.4-el)])+r.normal(size=3)*h*.045); L=s+(e-s)*t2+bow+np.cumsum(r.normal(size=(10,3)),0)*h*.009*np.sin(np.pi*t2); rad=k*(.80 if lead else .50*r.uniform(.8,1.2))*(1-.88*t2[:,0]**(.55 if lead else .7))
            if lead: q=np.r_[C,L[1:]]; f=gaussian_filter1d(q,1.1,axis=0,mode='nearest'); f[0]=q[0]; branch(wood,f,np.r_[prof,rad[1:]],n+5,groove=.17,seed=seed+i,burl=burl); L=f[-10:]
            else: branch(wood,L,rad*np.r_[1.3,1.1,np.ones(8)],n-1,groove=.10,seed=seed+31*i+j,burl=burl//3)
            ends.append((L[-1],1.))
            for q in range(6):
                u=(.22,.34,.48,.62,.76,.90)[q]; m=L[int(u*9)]; v=(e-s)/np.linalg.norm(e-s); sd=np.cross(v,UP); sd/=np.linalg.norm(sd)+1e-9; f=m+(sd*(1 if q%2 else -1)*r.uniform(.6,1.)+v*.55+UP*r.uniform(-.05,.40))*spread*.135; branch(wood,[m,(m+f)/2+r.normal(size=3)*.16+[0,0,.12],f],k*np.array([.17,.10,.03]),5,seed=q); ends.append((f,.85))
    for p,s in ends:
        q=r.normal(size=(cards,3)); q/=np.linalg.norm(q,axis=1)[:,None]; q*=r.random(cards)[:,None]**.33; rad=spread*.118*s
        for d in q: spray(crown,p+d*[rad,rad,rad*.34],d+[p[0]/spread,p[1]/spread,0],size*r.uniform(.7,1.15),r)
def veteran(h=14.,spread=15.,girth=6.,stems=3,limbs=4,seed=3,cards=30,size=.55,burl=9):
    """one great old tree standing by itself, near enough to walk round"""
    S=H.Scene(); old_tree(S.g('wood'),S.g('crown'),h,spread,girth,stems,limbs,seed,cards,size,n=19,rings=17,burl=burl); return S,None,[]
def blades(at,seed=4,cell=.42,lean=6.,tide=4.,low='limestone',mid='karst',high=('karst','tuff'),wide=(1.0,5.2),cut=1.,bush=.5,crown=0.):
    """rock fins of steeply standing beds: a crest that breaks into leaning splinters, ribs and clefts down both faces, washed pale up to the flood line.
    at=[dict(c=(x,y), turn=degrees the crest runs, line=[(along, crest height, half thickness, power of the section)])]; a high power gives a flat top. crown: share of the crest that carries shrubs"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); rc=np.random.default_rng(seed+77)
    for f in at:
        L=np.array([(*q,2.2)[:4] for q in f['line']],float); a,b=L[0,0],L[-1,0]; n=max(12,int((b-a)/cell)); t=np.linspace(a,b,n+1); top=np.interp(t,L[:,0],L[:,1]); w=np.interp(t,L[:,0],L[:,2]); p=np.interp(t,L[:,0],L[:,3]); hm=L[:,1].max(); k=int(np.clip((hm+3)/cell*.8,10,64))
        def beds_():   # every bed has its own width, stands out or back by its own amount and ends in its own point
            e=[a]; 
            while e[-1]<b: e.append(e[-1]+(wide[0]+(wide[1]-wide[0])*r.random()**1.4)*min(1.,.45+hm/24))
            e=np.array(e); i=np.clip(np.searchsorted(e,t,side='right')-1,0,len(e)-2); ph=(t-e[i])/(e[i+1]-e[i])*2-1; return i,ph,r.normal(size=len(e)),r.random(len(e))**1.6
        i,ph,o,am=beds_(); sharp=np.clip((8-p)/5,0,1); nick=gaussian_filter1d(r.normal(size=n+1),.8); crest=top*(1-sharp*((.03+.17*am[i])*np.abs(ph-.55*np.sign(o[i]))**1.5+.045*np.clip(-o[i],0,2)))+sharp*.45*nick*(top>1); crest=np.maximum(crest,.0)
        v=np.linspace(0,1,k)[:,None]; z=-3+(crest+3)*v**.92; u=np.clip(z/np.maximum(crest,.3),0,1); body=(1-u**p)**.72; foot=1+.16*np.clip(1-z/2.5,0,2.2); sk=np.tan(np.radians(lean+f.get('lean',0.))); tl=np.radians(f.get('turn',0.)); A=np.array([np.cos(tl),np.sin(tl)]); B=np.array([-A[1],A[0]]); ends=np.clip(np.minimum(t-a,b-t)/2.2,0,1)**.5
        for s in(1.,-1.):
            i,ph,o,am=beds_(); j,qh,o2,_=beds_(); fine=gaussian_filter(r.normal(size=(k,n+1)),(1.6,.55)); fine/=fine.std(); tone=gaussian_filter(r.normal(size=(k,n+1)),(4,3)); tone/=tone.std(); wob=gaussian_filter(r.normal(size=(k,n+1)),(3.5,1.3)); wob/=wob.std(); ledge=gaussian_filter(r.normal(size=(k,n+1)),(1.0,3.2)); ledge/=ledge.std(); step=np.round(gaussian_filter(r.normal(size=(k,n+1)),(5,1.0))*14)/14*2.2
            rib=(.40*o[i]-.95*np.abs(ph)**5+.16*o2[j]-.42*np.abs(qh)**6)*min(1.,hm/13)*cut; y=np.maximum(w*body*foot+(rib+.24*wob+.13*ledge+.34*step+.05*fine)*np.minimum(1,.12+body*3.2)*ends*(.45+.55*np.clip(sharp+.35,0,1)),.0); x=t+np.clip(z,0,None)*sk+.10*wob*ends
            P_=np.stack([f['c'][0]+A[0]*x+s*B[0]*y,f['c'][1]+A[1]*x+s*B[1]*y,z+.05*ledge*(v>.05)*(v<.97)],2); P_[-1,:,:2]=np.stack([f['c'][0]+A[0]*x[-1],f['c'][1]+A[1]*x[-1]],1)
            V=P_.reshape(-1,3); q=np.arange((k-1)*(n+1)).reshape(k-1,n+1)[:,:-1].ravel(); T_=np.r_[np.c_[q,q+1,q+n+2],np.c_[q,q+n+2,q+n+1]]; T_=T_[:,::-1] if s>0 else T_; e1,e2=V[T_[:,1]]-V[T_[:,0]],V[T_[:,2]]-V[T_[:,0]]; T_=T_[np.linalg.norm(np.cross(e1,e2),axis=1)>1e-3]
            q_=T_.min(1); zc=(z+1.0*tone+.7*o[i]+1.0*fine).ravel()[q_]; dark=(am[i]+.45*tone+.2*fine>.62).ravel()[q_]; hs=(high,)*2 if isinstance(high,str) else high
            kind=np.select([zc<tide,zc<tide*1.5,dark],[I[low],I[mid],I[hs[1]]],I[hs[0]]); g.add(V,T_.tolist(),[np.zeros((3,2))]*len(T_),kind,.5,False)
            if bush:   # scrub that has taken hold in the clefts above the flood line
                G=S.g('leaf'); c_=np.argwhere((np.abs(ph)>.6)&(z>tide*1.35)&(v<.985)); c_=c_[r.random(len(c_))<bush*.05]
                for u_,t_ in c_:
                    e0=P_[u_,t_]; m_=('leaf2','leaf')[int(r.random()<.35)]; s_=r.uniform(.3,.7)
                    for _ in range(int(14+34*s_)): tuft(G,e0+np.r_[s*B,0]*.10+r.normal(size=3)*[.55,.55,.34]*s_,r.uniform(.10,.19),m_,r)
            if crown:   # shrubs along the crest and on the shoulders just below it, thicker where the crest is low between two points
                G=S.g('leaf'); c_=np.argwhere((v>.60)&(z>tide*1.6)&(v>.60+.3*rc.random((k,n+1)))); c_=c_[rc.random(len(c_))<crown*.05*(cell/.42)**2*np.where(v[c_[:,0],0]>.93,2.6,1.)]
                for u_,t_ in c_:
                    e0=P_[u_,t_]; m_=('leaf2','leaf')[int(rc.random()<.4)]; s_=rc.uniform(.35,.95)
                    for _ in range(int(12+44*s_)): tuft(G,e0+np.r_[s*B*.12,.18*s_]+rc.normal(size=3)*[.46,.46,.32]*s_,rc.uniform(.10,.20),m_,rc)
    return S,None,[]
def hulk(m,R,top,snags,knots,hollows,seed=0,cell=.085,mat='bogwood',dead='oldbark',tip=.62):
    """trunk of a very old tree cut out of a volume: stems grown together, burls, roots at the foot, broken leaders and hollows are one skin.
    snags: [height it leaves the trunk, direction, lean, length, radius, bleached] of dead leaders, knots: [height, direction, radius, length] of rotten stubs with an open end, hollows: [height, direction, half width, half height]. Returns the axis of the trunk"""
    unit_=lambda v:v/np.linalg.norm(v); r=np.random.default_rng(seed); up=max([top+.7]+[z+l*np.cos(q)+.6 for z,a,q,l,k,b in snags]); w=R*1.75+.5; w=max([w]+[abs(l*np.sin(q))+R+.4 for z,a,q,l,k,b in snags]); lo=np.array([-w,-w,-.9]); n=np.ceil((np.array([w,w,up])-lo)/cell).astype(int)+1; X,Y,Z=np.meshgrid(*[lo[k]+cell*np.arange(n[k]) for k in range(3)],indexing='ij')
    nz=lambda a,b:(lambda v:(v/v.std()).astype(np.float32))(gaussian_filter(r.normal(size=n).astype(np.float32),(a/cell,a/cell,b/cell))); t=np.linspace(-1.,top+.6,12); ax=np.c_[gaussian_filter1d(r.normal(size=(12,2)),2.2,axis=0)*R*.55,t]; ax[:,:2]-=[np.interp(0,t,ax[:,k]) for k in(0,1)]; cx,cy=(np.interp(Z,t,ax[:,k]) for k in(0,1)); join=lambda a,b,k:np.maximum(a,b)+k*.25*np.maximum(1-np.abs(a-b)/k,0)**2
    pr=R*np.interp(Z,[-.9,0,.45,1.2,top*.6,top*.85,top+.1],[1.20,1.14,1.02,.94,.92,1.02,.92]); F=pr*.80-np.hypot(X-cx,Y-cy); c=lambda a:np.array([np.cos(a),np.sin(a)]); near=lambda z:np.array([np.interp(z,t,ax[:,k]) for k in(0,1)])
    for i in range(7):   # the stems it has grown together from
        a=i/7*6.283+r.normal()*.22; k=r.uniform(.30,.46); tw=r.uniform(-.16,.22); F=join(F,pr*k*(1+.10*np.sin(Z*r.uniform(1.6,3.)+r.random()*6))-np.hypot(X-cx-pr*(1.03-k)*np.cos(a+tw*Z),Y-cy-pr*(1.03-k)*np.sin(a+tw*Z)),.16*R)
    torn=nz(.075,.75); F=np.minimum(F,(top+(.26*nz(.22,.5)+.30*torn)*R-Z)*.8)
    def bone(F,P_,rad,k):   # a limb of the same wood along the points P_
        P_=np.asarray(P_,float); rad=np.asarray(rad,float); best=np.full(F.shape,-9.,np.float32)
        for a,b,ra,rb in zip(P_[:-1],P_[1:],rad[:-1],rad[1:]): d=b-a; u=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1); best=np.maximum(best,ra+(rb-ra)*u-np.sqrt((X-a[0]-d[0]*u)**2+(Y-a[1]-d[1]*u)**2+(Z-a[2]-d[2]*u)**2))
        return join(F,best,k) if k>0 else np.minimum(F,-best-k)
    for i in range(6 if top>1 else 0):   # roots that run down into the water
        a=i/6*6.283+r.normal()*.3; e=near(0); q=r.uniform(1.12,1.42)*R; F=bone(F,[[*(e+c(a)*R*.78),.95],[*(e+c(a+.12)*q*.86),.30],[*(e+c(a+r.normal()*.3)*q),-.25],[*(e+c(a+r.normal()*.4)*q*1.1),-.9]],np.array([.22,.27,.23,.2])*R,.20)
    for i in range(9 if top>1 else 0): z=.4+(top*.95-.4)*r.random(); a=r.random()*6.283; k=r.uniform(.16,.34)*R; F=bone(F,[[*(near(z)+c(a)*R*.88),z],[*(near(z)+c(a)*R*.95),z+k]],[k,k*.8],.12)
    holes=[]
    for z,a,k,l in knots: a=np.radians(a); p=near(z); A=np.r_[p+c(a)*R*.50,z]; B=np.r_[p+c(a)*(R*.85+l*.75),z+l*.55]; F=bone(F,[A,A+(B-A)*.7,B],[k*1.10,k*.92,k*1.12],.20); u=(B-A)/np.linalg.norm(B-A); F=np.minimum(F,np.linalg.norm(B-A)-.05+.10*torn-((X-A[0])*u[0]+(Y-A[1])*u[1]+(Z-A[2])*u[2])); holes.append(([A+(B-A)*.45,B+u*.3],[k*.30,k*.78]))
    tips=[]
    for z,a,q,l,k,b in snags:
        a=np.radians(a); p=np.r_[near(z)+c(a)*R*.35,z-.4]; d=np.r_[c(a)*np.sin(q),np.cos(q)]; P_=[p]; m_=6
        for i in range(m_): d=d+np.r_[r.normal(size=2)*.16,0]; d/=np.linalg.norm(d); P_.append(P_[-1]+d*(l+.4)/m_)
        P_=np.array(P_); u=unit_(P_[-1]-P_[-2]); o=P_[-1]-u*.45; keep=bone(np.full(F.shape,-9.,np.float32),np.r_[P_,[P_[-1]+u*.5]],k*np.interp(np.arange(m_+2),[0,1,m_-1,m_+1],[1.5,1.08,.86,tip]),.01); F=join(F,np.minimum(keep,.34*torn-((X-o[0])*u[0]+(Y-o[1])*u[1]+(Z-o[2])*u[2])),.22); s=np.r_[c(a+1.2),0]; holes.append((P_[3:]+s*k*.55+[0,0,.1],k*np.array([.03,.22,.34,.44]))); tips.append((P_,k,b))
    for z,a,u,v in hollows: a=np.radians(a); p=near(z)+c(a)*R*.98; x=(X-p[0])*np.sin(a)-(Y-p[1])*np.cos(a); y=(X-p[0])*np.cos(a)+(Y-p[1])*np.sin(a); F=np.minimum(F,(np.sqrt((x/u)**2+(y/(R*.62))**2+((Z-z)/v)**2)-1)*u)
    F=F+(.06-np.abs(nz(.10,.80))*.085)+nz(.26,.34)*.070+torn*.022
    for P_,k in holes: F=bone(F,P_,k,0.)
    from scipy.ndimage import label,binary_dilation
    L,k_=label(F>.035); big=np.argmax(np.bincount(L.ravel())[1:])+1; F=np.where(binary_dilation(L==big,iterations=2),F,np.minimum(F,-.02)); L,k_=label(F>0); big=np.argmax(np.bincount(L.ravel())[1:])+1; F=np.where((L==big)|(L==0),F,-.02); V,Q=nets(F,lo,cell)   # chips that hang by a thread fall away
    u_,inv=np.unique(Q,return_inverse=True); V=V[u_]; Q=inv.reshape(-1,4); C=V[Q].mean(1); e=np.array([near(z) for z in C[:,2]]); th=np.arctan2(C[:,1]-e[:,1],C[:,0]-e[:,0]); va=np.array([near(z) for z in V[:,2]]); tv=np.arctan2(V[:,1]-va[:,1],V[:,0]-va[:,0])[Q]; tv=tv+2*np.pi*np.round((th[:,None]-tv)/(2*np.pi)); uv=np.stack([V[Q][:,:,2],tv*R],2); kind=np.full(len(Q),I[mat])
    G=np.full(len(V),-1.)   # how far a point lies inside the bleached wood of a dead leader; squares on its edge are cut along the edge
    for P_,k,b in tips:
        if b: d=np.min([np.linalg.norm(V-(p+(q-p)*u),axis=1) for p,q in zip(P_[:-1],P_[1:]) for u in(0,.25,.5,.75,1)],0); sl=nz(.13,.95)[tuple(np.clip(np.round((V-lo)/cell).astype(int),0,n-1).T)]; G=np.maximum(G,np.minimum(k*1.55-d,V[:,2]-top*1.10+.30*sl))
    side=(G[Q]>0).sum(1); kind[side==4]=I[dead]; whole=(side==0)|(side==4); FQ=Q[whole].tolist(); FU=list(uv[whole]); FK=kind[whole].tolist(); new={}; more=[]
    for q,t_ in zip(Q[~whole],uv[~whole]):
        half={True:([],[]),False:([],[])}
        for i in range(4):
            a,b=int(q[i]),int(q[(i+1)%4]); ga,gb=G[a]>0,G[b]>0; half[bool(ga)][0].append(a); half[bool(ga)][1].append(t_[i])
            if ga!=gb:
                w_=G[a]/(G[a]-G[b]); key=(min(a,b),max(a,b))
                if key not in new: new[key]=len(V)+len(more); more.append(V[a]+(V[b]-V[a])*w_)
                for g in(True,False): half[g][0].append(new[key]); half[g][1].append(t_[i]+(t_[(i+1)%4]-t_[i])*w_)
        for g,(f_,x_) in half.items():
            if len(f_)>2: FQ.append(f_); FU.append(np.array(x_)); FK.append(I[dead] if g else I[mat])
    m.add(np.r_[V,np.array(more).reshape(-1,3)],FQ,FU,FK,.5,True); return ax
def drowned(trees,stumps=(),reeds=(),seed=5,h=10.5,near=27.):
    """old broadleaf trees that stand in a pond: a gnarled trunk, hollow and broken, whose slender living limbs fork again and again into a high fan of twigs.
    trees: [x, y, size, turn], stumps: [x, y, size, turn] of dead spikes, reeds: [x, y, number, spread]. The foot lies at the level of the water. Trees farther than `near` from the middle are lighter"""
    S=H.Scene(); rr=np.random.default_rng(seed)
    FORM=[dict(R=.80,top=3.5,snags=[(3.2,150,.34,3.3,.30,1),(3.3,-20,.30,3.4,.34,0)],knots=[(2.75,150,.50,1.35),(2.7,-28,.44,1.05)],hollows=[(1.6,-100,.26,.62)],limbs=[(100,.95),(200,.70),(-60,.80),(20,.78),(-130,1.05)],far=None),
          dict(R=.66,top=4.1,snags=[(3.9,60,.12,2.1,.30,0)],knots=[(3.2,190,.42,1.1)],hollows=[(2.2,-60,.20,.70)],limbs=[(80,1.15),(-20,.80),(-110,.85),(170,.95)],far=(150,.34,6.6)),
          dict(R=.72,top=3.0,snags=[(2.7,-150,.42,2.6,.32,1)],knots=[(2.3,20,.45,1.15),(2.4,110,.38,.9)],hollows=[(1.3,70,.30,.50)],limbs=[(-70,.85),(60,.80),(170,.75),(-10,1.05),(120,1.1)],far=None),
          dict(R=.62,top=4.4,snags=[(4.1,-90,.20,2.6,.26,1),(3.8,100,.55,1.5,.24,0)],knots=[(3.4,-30,.40,1.0)],hollows=[(2.5,160,.18,.80)],limbs=[(30,.90),(140,.85),(-60,1.0),(-160,.80)],far=(-20,.28,6.0))]
    unit=lambda v:v/np.linalg.norm(v)
    def grow(m,c,r,p,d,l,rad,lv,last,dome,leaf):   # a limb that forks again and again; past the skin of the dome (middle, half width, half height) it turns along it
        n=(5,4,3,2,1,1,1)[lv]; P_=[np.asarray(p,float)]; ds=np.array([dome[3],dome[3],dome[4]])
        for i in range(n): q=(P_[-1]-dome[:3])/ds; e=np.linalg.norm(q); d=unit(d+r.normal(size=3)*(.20,.22,.24,.24,.20,.2,.2)[lv]+[0,0,(.16,.10,.06,.03,0,0,0)[lv]]-(q/ds/np.linalg.norm(q/ds))*max(e-.86,0)*3.2); P_.append(P_[-1]+d*l/n)
        two=lv<last; r1=max(rad*(.74 if two else .5),.0055); branch(m,P_,np.linspace(rad,r1,n+1),(7,6,4,3,3,3,3)[lv],'bogwood',groove=.06 if lv<2 else 0.,seed=int(r.integers(1e6)),burl=1 if lv<1 else 0)
        if two:
            x=unit(np.cross(d,r.normal(size=3))); a=r.uniform(.28,.46); b=r.uniform(.42,.76); grow(m,c,r,P_[-1],d*np.cos(a)+x*np.sin(a),l*r.uniform(.74,.88),r1*.88,lv+1,last,dome,leaf); grow(m,c,r,P_[-1],d*np.cos(b)-x*np.sin(b),l*r.uniform(.66,.84),r1*r.uniform(.66,.80),lv+1,last,dome,leaf)
            for q in([P_[n//2]] if 0<lv<4 else [])+([P_[2]] if lv==1 else []): x=unit(np.cross(d,r.normal(size=3))); grow(m,c,r,q,d*.6+x*.8+[0,0,.15],l*.66,rad*.40,min(lv+2,last),last,dome,leaf)
        if lv>=last-1:
            for _ in range(leaf if lv==last else (leaf+1)//2): u=r.uniform(.1,1.)*n; j=min(int(u),n-1); q=P_[j]+(P_[j+1]-P_[j])*(u-j); e=unit(unit(P_[j+1]-P_[j])+r.normal(size=3)*.95); k=r.uniform(.11,.17)*(1 if last>4 else 2.0); spray(c,q+e*k*[1,1,.8],e,k,r,'sprig',.8)
    for v,f in enumerate(FORM):
        for hi in(1,0)[:2 if v<2 else 1]:
            m,c=M(),M(); r=np.random.default_rng(seed*10+v); ax=hulk(m,f['R'],f['top'],f['snags'],f['knots'],f['hollows'],seed=seed*7+v,cell=.092 if hi else .19); at=lambda z:np.r_[[np.interp(z,ax[:,2],ax[:,k]) for k in(0,1)],z]; dome=np.r_[at(f['top'])[:2],f['top']+2.3,4.7,4.6]
            for i,(a,el) in enumerate(f['limbs']): a=np.radians(a); o=np.array([np.cos(a),np.sin(a),0]); z=f['top']*r.uniform(.74,.97); grow(m,c,r,at(z)+o*f['R']*.62,o*np.cos(el)+[0,0,np.sin(el)],r.uniform(1.55,1.95),r.uniform(.14,.19),0,6 if hi else 4,dome,5 if hi else 6)
            if f['far']:   # one bough reaches far out over the water and lifts its shoots from there
                a,el,l=f['far']; a=np.radians(a); o=np.array([np.cos(a),np.sin(a),0]); d=o*np.cos(el)+[0,0,np.sin(el)+.35]; P_=[at(f['top']*.80)+o*f['R']*.4]
                for i in range(9): d=unit(d+r.normal(size=3)*[.30,.30,.24]-[0,0,.07]+o*.12); P_.append(P_[-1]+d*l/9)
                branch(m,P_,.25*np.linspace(1.1,.28,10),9,'bogwood',groove=.12,seed=v,burl=3)
                for j in(3,4,5,6,7,8,9): e=unit(r.normal(size=3)*[.8,.8,.2]+[0,0,.85]+o*.3); grow(m,c,r,P_[j],e,r.uniform(.8,1.1),.070-.004*j,2,6 if hi else 4,np.r_[P_[j]+[0,0,.6],2.,2.2],5 if hi else 6)
            S.lib[f'drowned{v}{"n" if hi else "f"}']=('m',m); S.lib[f'willowleaf{v}{"n" if hi else "f"}']=('m',c)
    for v in range(3):   # what is left of trees that have gone: a leaning slab that ends in splinters
        m=M(); hulk(m,(.34,.40,.30)[v],-.25,[(.05,0,(.48,.20,.75)[v],(2.3,2.7,1.8)[v],(.40,.46,.34)[v],0)],[],[],seed=seed+60+v,cell=.10,tip=.24); S.lib[f'spike{v}']=('m',m)
    for i,(x,y,k,a) in enumerate(trees): [S.put(f'{q}{i%4}n' if np.hypot(x,y)<near else f'{q}{i%2}f',[T((x,y,0),rz=np.radians(a),s=k*h/10.5)]) for q in('drowned','willowleaf')]
    for i,(x,y,k,a) in enumerate(stumps): S.put(f'spike{i%3}',[T((x,y,0),rz=np.radians(a),s=k)])
    if len(reeds):
        m=M(); r=np.random.default_rng(seed+7)
        for i in range(17): a=r.random()*6.283; b=np.array([np.cos(a),np.sin(a),0])*r.random()**.5*.55; l=b*r.uniform(.2,.9)+r.normal(size=3)*[.10,.10,0]; k=r.uniform(.45,1.15); w=np.array([-np.sin(a),np.cos(a),0])*.020; m.add([b-w-[0,0,.5],b+w-[0,0,.5],b+l*.4+w+[0,0,k*.7],b+l*.4-w+[0,0,k*.7]],[[0,1,2,3]],None,I['culm'],r.random()); m.add([b+l*.4-w+[0,0,k*.7],b+l*.4+w+[0,0,k*.7],b+l+[0,0,k*(1 if i%3 else .86)]],[[0,1,2]],None,I['culm'],r.random())
        S.lib['sedge']=('m',m); q=np.concatenate([np.c_[rr.normal(size=(int(n),2))*w+[x,y],rr.uniform(.6,1.15,int(n)),rr.random(int(n))*6.28] for x,y,n,w in reeds]); S.put('sedge',[T((x,y,0),rz=a,s=(k,k,k)) for x,y,k,a in q])
    return S,None,[]
def shoredeck(ring,open_=(),z=.55,deep=2.2):
    """timber viewing deck beside water on posts, boarded across, with a post-and-rail parapet. ring: outline, open_: numbers of the sides one walks in by"""
    def beam(g,a,b,w,h,mat): d=b-a; L=np.linalg.norm(d); f=d/L; x=np.array([1.,0,0]) if abs(f[2])>.9 else np.cross(f,UP); x/=np.linalg.norm(x); y=np.cross(f,x); box(g,(0,0,L/2),(w,h,L+.02),0,I[mat],T=frame(a,x,y,f))
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); c=q.mean(0); u=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); v=np.array([-u[1],u[0]]); from shapely.geometry import Polygon, box as rect
    p=Polygon(np.c_[(q-c)@u,(q-c)@v]); a0,b0,a1,b1=p.bounds; w=.145
    for i,x in enumerate(np.arange(a0,a1,w)):   # boards
        k=p.intersection(rect(x+.004,b0-1,min(x+w-.004,a1),b1+1))
        for k in getattr(k,'geoms',[k]):
            if k.geom_type!='Polygon' or k.area<1e-3: continue
            e=np.array(k.exterior.coords)[:-1]; e=e if k.exterior.is_ccw else e[::-1]; P_=np.c_[c+e[:,:1]*u+e[:,1:]*v,np.full(len(e),z)]; g.add(P_,[list(range(len(e)))],None,I['timber'],(i*.618)%1)
    n=len(q)
    for i in range(n):
        a,b=np.r_[q[i],z],np.r_[q[(i+1)%n],z]; L=np.linalg.norm(b-a); k=max(1,int(round(L/1.6))); beam(g,a-[0,0,.14],b-[0,0,.14],.09,.24,'timber'); pts=[a+(b-a)*t for t in np.linspace(0,1,k+1)]; [rod(g,x-[0,0,deep],x-[0,0,.02],.09,'timber',6) for x in pts[:-1]]
        if i in open_: continue
        [beam(g,x-[0,0,.1],x+[0,0,1.12],.10,.10,'timber') for x in pts]; beam(g,a+[0,0,1.12],b+[0,0,1.12],.13,.055,'timber'); [beam(g,a+[0,0,k],b+[0,0,k],.045,.085,'timber') for k in(.30,.58,.86)]
    return S,None,[]
# islands of rock cut out of a volume, so that a sea cave, an arch and a leaning wall are one skin
def nets(F,o,c):
    """skin of the zero level of a volume F[x, y, z] that is positive inside; o corner, c size of a cell -> points, squares seen from outside"""
    s=F>0; n=np.array(F.shape)-1; cnt=np.zeros(n,np.int8); acc=np.zeros((*n,3),np.float32); ed=[]
    for a in range(3):
        lo=[slice(None)]*3; hi=[slice(None)]*3; lo[a]=slice(0,-1); hi[a]=slice(1,None); x=s[tuple(lo)]!=s[tuple(hi)]; ix=np.argwhere(x); fa=F[tuple(lo)][x]; fb=F[tuple(hi)][x]; t=fa/(fa-fb); ed.append((ix,fa>0)); b,d=[q for q in range(3) if q!=a]
        for i in(0,1):
            for j in(0,1):
                k=ix.copy(); k[:,b]-=i; k[:,d]-=j; ok=(k>=0).all(1)&(k<n).all(1); k=k[ok]; p=np.zeros((len(k),3),np.float32); p[:,a]=t[ok]; p[:,b]=i; p[:,d]=j; np.add.at(cnt,tuple(k.T),1); np.add.at(acc,tuple(k.T),p)
    on=cnt>0; id_=np.full(n,-1,np.int64); id_[on]=np.arange(on.sum()); V=(np.argwhere(on)+acc[on]/cnt[on][:,None])*c+o; Q=[]
    for a in range(3):
        ix,up=ed[a]; b,d=(a+1)%3,(a+2)%3; ok=(ix[:,b]>0)&(ix[:,d]>0)&(ix[:,b]<n[b])&(ix[:,d]<n[d]); ix=ix[ok]; up=up[ok]; q=[]
        for i,j in((1,1),(0,1),(0,0),(1,0)): k=ix.copy(); k[:,b]-=i; k[:,d]-=j; q.append(id_[tuple(k.T)])
        q=np.stack(q,1); Q.append(np.where(up[:,None],q,q[:,::-1]))
    return V,np.concatenate(Q)
def skerry(ring,spots=(),h=10.,cell=1.5,size=3.,edge=(3.,9.),lean=.12,horns=(),pillars=(),holes=(),shafts=(),bed=1.2,thick=(2.4,6.5),dip=(.03,-.02),ribs=1.,turf=(.30,14.),mat='crag',green='turfcrag',seed=3,surf=.8,deep=2.5,tufts=0,joints=None,sea=None,decks=(),cap=None,zones=(),courses=None):
    """island of rock inside a mapped shoreline, heights above the sea. spots: x, y, z that the ground passes through; horns: x, y, height, radius of broken teeth on a ridge; pillars: x, y, z, radius below, radius above of upright stacks;
    holes: x0, y0, x1, y1, floor, width, height of passages; shafts: x, y, radius below, z below, radius above, z above of pits open to the sky; turf: the gentlest slope that stays bare and the height below which nothing grows;
    joints: width, height, lean east, lean north, push, groove of the upright blocks into which granite is split; sea: how far the sea lies below the site's zero, for materials that darken at the waterline;
    decks: outline, height, fall per metre east and north of flat shelves with an abrupt edge; cap: material and thickness of the beds that make up those shelves; zones: top height and material of the rock below, from the sea up; courses: width, push, groove of the upright-sided blocks into which each bed is split, for rock laid down in layers"""
    import fast_simplification as fs; from shapely.geometry import Polygon; from shapely import contains_xy,distance,points; from scipy.ndimage import map_coordinates,maximum_filter,binary_opening,binary_dilation; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
    r=np.random.default_rng(seed); P=Polygon(np.asarray(ring,float)).buffer(0); P=P if P.geom_type=='Polygon' else max(P.geoms,key=lambda g:g.area); q=np.array(P.exterior.coords)[:-1]; lat=gaussian_filter(r.normal(size=(64,64,64)),2.,mode='wrap'); lat/=lat.std()
    n3=lambda x,y,z,w,o=0.:map_coordinates(lat,[(np.asarray(x)*8/w+o*7.3)%64,(np.asarray(y)*8/w+o*3.1)%64,(np.asarray(z)*8/w+o*5.7)%64],order=1,mode='grid-wrap')
    L=P.length; k=max(12,int(L/(3.5*cell+4))); sh=np.array([P.exterior.interpolate(t).coords[0] for t in np.arange(k)*L/k]); e_=gaussian_filter1d(r.random(k),1.2,mode='wrap'); e_=(e_-e_.min())/np.ptp(e_); sp=np.array(spots if len(spots) else [[*P.representative_point().coords[0],h]],float); top=max(sp[:,2].max(),h if not len(spots) else 0)+6+max([t[2]*.6 for t in horns] or [0]); top=max([top]+[t[2]+5 for t in pillars])
    o=np.r_[q.min(0)-4*cell,-deep-2*cell]; m=np.ceil((np.r_[q.max(0)+4*cell,top]-o)/cell).astype(int)+1; X,Y=np.meshgrid(o[0]+np.arange(m[0])*cell,o[1]+np.arange(m[1])*cell,indexing='ij'); D=distance(points(X,Y),P.exterior)*np.where(contains_xy(P,X,Y),1,-1)
    pts=np.r_[np.c_[sh,edge[0]+(edge[1]-edge[0])*e_],sp]; H_=RBFInterpolator(pts[:,:2],pts[:,2],kernel='linear')(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape); H_=gaussian_filter(H_,.9)
    for x,y,a,w in horns: u=np.hypot(X-x,Y-y)/w*(1+.3*np.clip(n3(X,Y,0*X+seed,w*1.6),-1.8,1.8)); H_=np.maximum(H_,H_+a*np.clip(1-u,0,1)**.7)
    dk=[(Polygon(np.asarray(q_,float)).buffer(0),z_,de,dn) for q_,z_,de,dn in decks]
    if courses:   # a slope cut through level beds climbs in steps: treads on top of each bed, upright risers between them, set back or forward from joint to joint
        r2=np.random.default_rng(seed+100); w0,push,gv=courses; tk=[]
        while sum(tk)<top+90: tk.append(r2.uniform(*thick)*(1.7 if r2.random()<.2 else 1))
        tk=np.array(tk); zb=np.cumsum(tk)-45; gx,gy=np.gradient(gaussian_filter(H_,3/cell),cell); sl=np.clip((np.hypot(gx,gy)-.25)/.45,0,1); G2=np.stack(np.meshgrid(*[np.arange(int(np.floor(v.min()/w0))-1,int(np.ceil(v.max()/w0))+2) for v in(X,Y)],indexing='ij'),-1).reshape(-1,2)+r2.uniform(.1,.9,(int(np.prod([int(np.ceil(v.max()/w0))+3-int(np.floor(v.min()/w0)) for v in(X,Y)])),2)); ii=cKDTree(G2).query(np.c_[X.ravel(),Y.ravel()]/w0,workers=4)[1].reshape(X.shape)
        dp=dip[0]*X+dip[1]*Y+2.2*n3(X,Y,0*X,70.,1); q_=H_+dp+1.3*push*r2.uniform(-1,1,len(G2))[ii]*sl; l_=np.minimum(np.searchsorted(zb,q_),len(tk)-1); f_=(q_-zb[l_])/tk[l_]+1; H_=H_*(1-sl)+sl*(zb[l_]-tk[l_]+tk[l_]*np.clip((f_-.5)/.32+.5,0,1)-dp)
    flat_=np.zeros(X.shape); zd=np.full(X.shape,-99.)
    for q_,z_,de,dn in dk: c_=q_.centroid; d_=distance(points(X,Y),q_.exterior)*np.where(contains_xy(q_,X,Y),1,-1)+1.1*n3(X,Y,0*X,8.,15); t=np.clip(d_/1.5+.5,0,1); lv_=np.round(1.1*n3(X,Y,0*X,24.,13)+.5*n3(X,Y,0*X,9.,14)); z=z_+de*(X-c_.x)+dn*(Y-c_.y); H_=H_*(1-t)+(z+.42*lv_)*t; flat_=np.maximum(flat_,t); zd=np.where(t>.5,z,zd)
    gx,gy=np.gradient(gaussian_filter(H_,4/cell),cell); S_=np.clip(np.hypot(gx,gy),0,3.5); z=o[2]+np.arange(m[2])*cell; F=np.minimum((H_[...,None]-z)/np.sqrt(1+S_**2)[...,None],D[...,None]-lean*np.maximum(z,0)*np.clip(1.4-H_/np.maximum(top,1),.3,1)[...,None]).astype(np.float32)
    for x,y,zt,r0,r1 in pillars: u=np.hypot(X-x,Y-y); F=np.maximum(F,np.minimum((zt-.7*u[...,None]-z)*.8,r0+(r1-r0)*np.clip(z/zt,0,1)-u[...,None])).astype(np.float32); H_=np.where(u<max(r0,r1)+1,np.maximum(H_,zt),H_)
    w_=np.abs(F)<3.5*cell+4; near=lambda x0,y0,x1,y1,w,z1:np.hypot(X-x0-(u_:=np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2+1e-9),0,1))*(x1-x0),Y-y0-u_*(y1-y0))[...,None]<w
    for x0,y0,x1,y1,zf,w,hh in holes: w_|=near(x0,y0,x1,y1,w*.7+4,0)&(z<zf+hh*1.2+4)&(F>-9)
    for x0,y0,r0,z0,r1,z1 in shafts: w_|=near(x0,y0,x0,y0,max(r0,r1)+5,0)&(F>-9)
    i,j,l=np.nonzero(w_); x,y,zz=X[i,j],Y[i,j],z[l]; tk=[] if not courses else tk.tolist()
    while sum(tk)<top+80: tk.append(r.uniform(*thick)*(1.7 if r.random()<.2 else 1))
    zb=np.cumsum(tk)-(45 if courses else 40); hb=r.uniform(-1,1,len(tk)); tab=np.arange(-40,top+40,.25); bd=gaussian_filter1d(hb[np.minimum(np.searchsorted(zb,tab),len(hb)-1)],1.3); zq=zz+dip[0]*x+dip[1]*y+2.2*n3(x,y,0*x,70.,1); low=np.clip(1.25-zz/max(.45*top,1)*.7,.35,1); st=np.clip(S_[i,j]/1.2,.2,1)
    rg=lambda w,o_:1-2*np.abs(n3(x,y,zz*.22,w,o_)); s_=min(1.,(top/60)**.5); a=bed*low*np.interp(zq,tab,bd)*st+ribs*s_*st*(3.0*rg(62.,2)+1.9*rg(27.,3)+1.0*rg(12.,4))+s_*(.35 if joints else 1.)*(.8*n3(x,y,zz,15.,5)+.45*n3(x,y,zz,6.5,6))
    if joints:   # leaning blocks, each standing a little further out or in than its neighbours and facing its own way, with an open joint between them; small blocks inside the big ones
        w0,h0,tx,ty,push,gv=joints; ax_=np.array([tx,ty,1.])/np.sqrt(tx*tx+ty*ty+1); e1=np.cross([0,1.,0],ax_); e1/=np.linalg.norm(e1); e2=np.cross(ax_,e1); P3=np.c_[x+.14*w0*n3(x,y,zz,w0*2.2,21),y+.14*w0*n3(x,y,zz,w0*2.2,22),zz]
        for f_,p_ in((1.,1.),(.45,.42)):
            q_=np.c_[P3@e1/(w0*f_),P3@e2/(w0*.62*f_),P3@ax_/(h0*f_)]; lo_=np.floor(q_.min(0)).astype(int)-1; n_=np.ceil(q_.max(0)).astype(int)+2-lo_; sd=np.stack(np.meshgrid(*[np.arange(v) for v in n_],indexing='ij'),-1).reshape(-1,3)+lo_+r.uniform(.08,.92,(int(np.prod(n_)),3)); dd,ii=cKDTree(sd).query(q_,k=2,workers=4); a=a+push*p_*(r.uniform(-1,1,len(sd))[ii[:,0]]+np.clip(((q_-sd[ii[:,0]])*(r.normal(size=(len(sd),3))*[1.5,1.,1.1])[ii[:,0]]).sum(1),-1.3,1.3)-1.1*gv*np.clip(1-(dd[:,1]-dd[:,0])/(.34 if f_==1 else .30),0,1)**1.6)
    if courses:   # every bed stands out or lies back as a whole, and its blocks a little more or less than their neighbours; the upright joints run through three beds at a time
        w0,push,gv=courses; zc=zq+.5*n3(x,y,0*x,11.,17); ly=np.minimum(np.searchsorted(zb,zc),len(tk)-1); gp=ly//3; G_=np.arange(gp.min(),gp.max()+1); n_=[np.arange(int(np.floor(v.min()/w0))-1,int(np.ceil(v.max()/w0))+2) for v in(x,y)]; sd=np.stack(np.meshgrid(*n_,G_,indexing='ij'),-1).reshape(-1,3).astype(float); sd[:,:2]+=r.uniform(.12,.88,(len(sd),2)); sd[:,2]*=9; dd,ii=cKDTree(sd).query(np.c_[x/w0,y/w0,gp*9.],k=2,workers=4); hl=r.uniform(-1,1,len(tk)); up_=np.minimum(zb[ly]-zc,zc-(zb[ly]-np.array(tk)[ly]))
        a=a+np.clip(S_[i,j]/.9,.25,1)*(push*(.8*hl[ly]+.75*r.uniform(-1,1,(len(sd),))[ii[:,0]]+.3*r.uniform(-1,1,(len(tk),64))[ly,ii[:,0]%64])-gv*np.clip(1-(dd[:,1]-dd[:,0])/.2,0,1)**1.5-.5*gv*np.clip(1-up_/.35,0,1))
    if dk: a=a*(1-.75*flat_[i,j]*(zz>zd[i,j]-1.2)); a=np.maximum(a,-.35-9*(1-flat_[i,j])) if courses else a   # no hollow under a terrace
    for x_,y_,zt,r0,r1 in pillars: a=a*np.interp(np.hypot(x-x_,y-y_),[max(r0,r1)*.8,max(r0,r1)*1.5],[.45,1])   # a slim stack would be eaten through by the gullies of the big faces
    fv=np.minimum(F[i,j,l]+a,maximum_filter(H_,footprint=np.hypot(*np.mgrid[-4:5,-4:5])*cell<=5.5)[i,j]+.8+(.7*joints[4] if joints else .8*courses[1] if courses else 0)+.9*n3(x,y,0*x,9.,11)-zz)   # nothing grows higher than the ground beside it
    rag=.7*n3(x,y,zz,7.,8)
    for x0,y0,x1,y1,zf,w,hh in holes: d_=np.array([x1-x0,y1-y0],float); L_=np.linalg.norm(d_); d_/=L_; t=(x-x0)*d_[0]+(y-y0)*d_[1]; u=(y-y0)*d_[0]-(x-x0)*d_[1]; v=np.maximum(zz-zf,0); fv=np.minimum(fv,np.where((t>-3)&(t<L_+3),np.maximum((np.hypot(u/(w/2),v/hh)-1)*min(w/2,hh),np.maximum(-t,t-L_)*.8)+rag*min(1,w/9),99))
    for x_,y_,r0,z0,r1,z1 in shafts: fv=np.minimum(fv,np.maximum(np.hypot(x-x_,y-y_)-np.interp(zz,[z0,z1],[r0,r1]),z0-zz)+rag*1.6)
    F[i,j,l]=fv
    if joints or courses:   # blades and needles left standing between two blocks: whatever reaches further than a cell past the thick part of the rock
        m=F>0; k3=np.ones((3,3,1),bool); F=gaussian_filter(np.where(m&~binary_dilation(binary_opening(m,k3),np.ones((3,3,3),bool)),-.3*cell,F),.4 if joints else .3)
    V,Q=nets(F,o,cell); f=np.r_[Q[:,[0,1,2]],Q[:,[0,2,3]]]; f=f[~(V[f][...,2]<-deep).all(1)]; w=V[f]; ar=np.linalg.norm(np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]),axis=1).sum()/2; goal=ar/(.43*size*size); v2,f2=fs.simplify(V.astype(np.float32),f.astype(np.int32),float(np.clip(1-goal/len(f),0,.98))) if goal<len(f)*.97 else (V,f)
    import trimesh; t_=trimesh.Trimesh(v2,f2,process=True); cc=trimesh.graph.connected_components(t_.face_adjacency,nodes=np.arange(len(t_.faces)),min_len=1); keep=np.concatenate([c for c in cc if len(c)>max(12,.004*len(t_.faces))]); v2,f2=np.asarray(t_.vertices),np.asarray(t_.faces)[keep]
    w=v2[f2]; fn=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); an=np.linalg.norm(fn,axis=1); f2=f2[an>1e-4]; fn=fn[an>1e-4]/an[an>1e-4][:,None]; c=v2[f2].mean(1); vn=np.zeros_like(v2); [np.add.at(vn,f2[:,a_],fn) for a_ in range(3)]; vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-9
    big=n3(c[:,0],c[:,1],c[:,2],26.,9); fine=n3(c[:,0],c[:,1],c[:,2],7.,10); mz=vn[f2][...,2].mean(1)*.5+fn[:,2]*.5; gr=(mz>turf[0]+.12*big+.12*fine)&(c[:,2]>turf[1]*(1+.35*big)); kind=np.full(len(c),I[mat])
    for z_,m_ in list(zones)[::-1]: kind[c[:,2]+(dip[0]*c[:,0]+dip[1]*c[:,1])+1.3*big+.5*fine<z_]=I[m_]
    for q_,z_,de,dn in dk: on=contains_xy(q_.buffer(2.5),c[:,0],c[:,1]); u=c[:,2]-z_-de*(c[:,0]-q_.centroid.x)-dn*(c[:,1]-q_.centroid.y); on&=u<1.6; gr&=~on; kind[on&(u>-cap[1]*(1+.3*big))]=I[cap[0]]
    kind=np.where(gr,I[green],kind)
    crease=(fn[:,None]*vn[f2]).sum(2)<.80; ax=np.abs(fn).argmax(1)*2+(np.take_along_axis(fn,np.abs(fn).argmax(1)[:,None],1)[:,0]>0); key=np.where(crease,1+ax[:,None],0); u_,inv=np.unique(np.c_[f2.ravel(),key.ravel()],axis=0,return_inverse=True); f3=inv.reshape(-1,3); S=H.Scene(); g=S.g('b')
    g.add(v2[u_[:,0]],f3.tolist(),[np.zeros((3,2))]*len(f3),kind,.5 if sea is None else sea/20,True)
    if surf:   # water broken white along the foot, wide in some places and gone in others
        s=np.arange(0,L,1.6 if L<300 else 2.4); C=np.array([P.exterior.interpolate(t).coords[0] for t in s]); C=gaussian_filter1d(C,1.,axis=0,mode='wrap'); T_=np.roll(C,-1,0)-np.roll(C,1,0); T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9; N_=np.c_[T_[:,1],-T_[:,0]]*(1 if P.exterior.is_ccw else -1); q_=gaussian_filter1d(r.normal(size=len(s)),1.6,mode='wrap'); q_/=q_.std(); q2=gaussian_filter1d(r.normal(size=len(s)),7.,mode='wrap'); q2/=q2.std()+1e-9; wd=np.clip(surf*(.9+.8*q2+.6*q_),0,surf*3)
        for lay,(b0,b1) in enumerate(((-2.5,.55),(.72,.9))):
            p0=np.c_[C+N_*(np.full(len(s),b0) if b0<0 else b0*wd)[:,None],np.full(len(s),.10+.01*lay)]; p1=np.c_[C+N_*(b1*wd+.25*np.abs(q_)*lay)[:,None],np.full(len(s),.10+.01*lay)]; k=len(s); jn=(np.arange(k)+1)%k; on=np.nonzero((wd>.3)&(wd[jn]>.3)&(q_>-.6+.5*lay))[0]; W_=np.r_[p0,p1]; FF=np.c_[on,on+k,jn[on]+k,jn[on]]; zc=np.cross(W_[FF[:,1]]-W_[FF[:,0]],W_[FF[:,3]]-W_[FF[:,0]])[:,2]; FF=np.where((zc<0)[:,None],FF[:,::-1],FF); g.add(W_,FF.tolist(),[np.zeros((4,2))]*len(FF),I['foam'],.5,True)
    if tufts:   # coarse grass in clumps on the gentler ground
        for v in range(3): b=M(); [tuft(b,np.clip(r.normal(size=3)*[.5,.5,.2],-.9,.9)+[0,0,.22],.34,'leaf2',r) for _ in range(9)]; S.lib[f'sod{seed}{v}']=('m',b)
        at=np.nonzero(gr&(fn[:,2]>.6))[0]; at=r.choice(at,min(tufts,len(at)),replace=False) if len(at) else at; [S.put(f'sod{seed}{v}',[T(tuple(c[a_]),rz=r.random()*6.3,s=(b_,b_,b_*.8)) for a_ in at[v::3] for b_ in[r.uniform(.8,2.1)]]) for v in range(3) if len(at[v::3])]
    return S,None,[]
def shingle(ring,top=1.5,reach=9.,cell=1.6,mat='gravel',deep=1.2,seed=4):
    """bank of pebbles heaped by the waves inside an outline, heights above the sea: a low ridge that thins out under the water on every side"""
    from landmarks import field
    r=np.random.default_rng(seed); w=gaussian_filter(r.normal(size=(64,64)),1.3,mode='wrap'); w/=w.std(); from scipy.ndimage import map_coordinates
    S=H.Scene(); m=field(np.asarray(ring,float)+[1e-3,0],cell,lambda t,X,Y,D:-deep+(top+deep)*np.clip(D/reach,0,1)**.6+.22*np.clip(D/4,0,1)*map_coordinates(w,[(X/5)%63,(Y/5)%63],order=1,mode='wrap'),mat,-9999.)
    for p in m.v: p[p[:,2]==-9999.,2]=-deep-.6
    S.g('b').merge(m,np.eye(4)); return S,None,[]
def quay(ring,top=2.6,t=1.2,piles=6.5,deep=2.5,kerb=.3,roads=(),gate=()):
    """concrete landing stage on piles, heights above the sea. roads: dict(path=[[x, y, z]..], w, rail) of solid causeways that lead ashore; gate: x, y, width of gaps in the kerb"""
    from landmarks import prism
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; prism(g,q,top-t,top,'concrete','concrete'); prism(g,q,top-t-.02,top-t,'concrete','concrete')
    for a,b in zip(q,np.roll(q,-1,0)):
        d=b-a; L=np.linalg.norm(d)
        if L<2: continue
        d/=L; n=np.array([-d[1],d[0]]); rz=np.arctan2(d[1],d[0]); m=max(1,int(round(L/piles)))
        for i in range(m+1):
            for off in(.9,.9+piles*.8): p=a+d*np.clip(i*L/m,.8,L-.8)+n*off; rod(g,(*p,-deep),(*p,top-t),.42,'concrete',8)
        for i in range(m):
            c=a+d*(i+.5)*L/m
            if any(np.hypot(c[0]-x,c[1]-y)<w/2 for x,y,w in gate): continue
            box(g,(0,0,0),(L/m-1.1,.42,kerb),.03,I['white' if i%2 else 'concrete'],T=T((*(c+n*.3),top+kerb/2),rz=rz)); box(g,(0,0,0),(.5,.3,t+.35),.05,I['blackmetal'],T=T((*(c-n*.13),top-t/2),rz=rz)); p=c+n*1.1; lathe(g,[(.22,top),(.18,top+.42),(.28,top+.5),(.26,top+.62),(.05,top+.66)],10,I['blackmetal'],c=(*p,0)) if i%2==0 else None
    for w_ in roads: s_,C,d,N=run(w_['path'],2.); w=w_.get('w',3.2); slab(g,C,N,w,float(C[:,2].max())+deep,'concrete'); [parapet(g,C+N*e*(w/2-.15),1.05,'white',1,(1.,.55),.035,4) for e in(-1,1)] if w_.get('rail',1) else None
    return S,None,[]
def archspan(a,b,w=2.5,drop=4.6,camber=.8,foot=6.,color='white',rib='steel',deck='pine'):
    """footbridge on two pipe arches that carry the deck from below through raking struts. a, b: ends of the deck in space; drop: depth of the springings under the deck; foot: depth of the abutments"""
    S=H.Scene(); g=S.g('b'); a,b=np.asarray(a,float),np.asarray(b,float); L=np.hypot(*(b-a)[:2]); n=max(12,int(L/1.6)); u=np.linspace(0,1,n+1); C=a+(b-a)*u[:,None]; C[:,2]+=camber*4*u*(1-u); d=(b-a)*[1,1,0]/L; N=np.array([-d[1],d[0],0]); NN=np.broadcast_to(N,C.shape)
    slab(g,C,NN,w,.16,deck,color); A=C.copy(); A[:,2]-=.75+(drop-.75)*(2*u-1)**2
    for e in(-1,1):
        E=C+N*e*(w/2+.06); [box(g,(0,0,0),(np.linalg.norm(q-p)+.02,.10,.52),0,I[color],T=frame((p+q)/2-[0,0,.24],(q-p)/np.linalg.norm(q-p),N,UP)) for p,q in zip(E[:-1],E[1:])]; R_=A+N*e*w*.33; [rod(g,p,q,.21,rib,8) for p,q in zip(R_[:-1],R_[1:])]
        T_=C+N*e*w*.33-[0,0,.42]; [rod(g,p,q,.09,rib,5) for p,q in zip(T_[:-1],T_[1:])]
        for i in range(2,n-1,2):
            if A[i,2]<C[i,2]-1.15: rod(g,R_[i],T_[i],.075,rib,5); j=i+2 if u[i]<.5 else i-2; rod(g,R_[i],T_[j],.06,rib,4)
        P_=C+N*e*(w/2-.08); parapet(g,P_,1.2,rib,1,(1.,.84,.68,.52,.36,.2),.022)
    [rod(g,A[i]-N*w*.33,A[i]+N*w*.33,.09,rib,5) for i in range(2,n-1,2)]
    for c,s_ in((C[0],1),(C[-1],-1)): W=frame(c,d*s_,np.cross(UP,d*s_),UP); box(g,(-.7,0,-foot/2-.2),(2.4,w+.9,foot),.06,I['concrete'],T=W); box(g,(.75,0,-drop-.9),(1.5,w+.7,1.9),.06,I['concrete'],T=W)
    return S,None,[]
def octagon(r,rot=np.pi/8): a=np.arange(8)*np.pi/4+rot; return np.c_[np.cos(a),np.sin(a)]*r
def candle_tower(h=24.,door=0.):
    """white octagonal lighthouse of the eighties: straight shaft on spreading buttresses, broad gallery like the dish of a candlestick, glazed lantern under a ribbed dome"""
    from landmarks import window
    S=H.Scene(); g=S.g('tower'); k=h/24.; e=lambda *P:lathe(g,[(r*k/np.cos(np.pi/8),z*k) for r,z in P],8,I['white'],smooth=False,rot=np.pi/8)
    e((7.6,-1.),(7.6,.35)); e((5.45,.35),(5.2,4.),(4.75,18.2)); e((4.75,18.2),(5.5,18.7),(6.6,19.2),(6.6,19.6),(0.,19.6)); e((3.2,19.6),(3.2,20.2)); lathe(g,[(2.95*k,20.2*k),(2.95*k,22.1*k)],16,I['glass'],smooth=False); lathe(g,[(3.3*k,22.1*k),(3.3*k,22.3*k),(2.9*k,22.75*k),(1.9*k,23.3*k),(.7*k,23.65*k),(.35*k,23.75*k),(.3*k,24.2*k),(.05*k,24.4*k)],24,I['white'])
    for a in np.arange(16)*np.pi/8: c=np.array([np.cos(a),np.sin(a)])*2.98*k; rod(g,(*c,20.2*k),(*c,22.1*k),.05,'white',4)
    q=octagon(6.4*k/np.cos(np.pi/8)); [rod(g,(*(q[i]+(q[(i+1)%8]-q[i])*t),19.6*k),(*(q[i]+(q[(i+1)%8]-q[i])*t),20.65*k),.03,'steel',4) for i in range(8) for t in np.arange(4)/4]; [rod(g,(*q[i],z*k),(*q[(i+1)%8],z*k),.03,'steel',4) for i in range(8) for z in(20.,20.32,20.65)]; rod(g,(-2.6*k,2.6*k,19.6*k),(-2.6*k,2.6*k,25.4*k),.05,'steel',5)
    for i in range(8):   # fins run out from the corners at the foot
        a=np.pi/8+i*np.pi/4; W=frame((0,0,0),(np.cos(a),np.sin(a),0),(-np.sin(a),np.cos(a),0),UP); extrude(g,np.array([(4.9,0),(8.3,0),(8.1,.5),(6.4,1.9),(5.6,4.2),(5.2,6.6),(4.9,6.6)])*k,.62*k,I['white'],T=W)
    for i in range(0,8,2):
        a=i*np.pi/4; W=frame((0,0,0),(-np.sin(a),np.cos(a),0),(-np.cos(a),-np.sin(a),0),UP)
        for z in(5.6,8.2,10.8,13.4,16.): y=-(5.2-(z-4)*.45/14.2)*k; window(g,W,0,y-.02,z*k,1.05*k,.62*k,'glass','white','rect',.10,1); box(g,(0,y-.22,(z+.85)*k),(1.5*k,.45,.12),0,I['white'],T=W)
        window(g,W,0,-5.35*k,.35*k,1.9*k,2.5*k,'dark' if i==0 else 'glass','white','arch',.2)
    return H_turn(S,door),None,[]
def H_turn(S,a):
    if a:
        for g in S.m.values(): g.v=[v@np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]) for v in g.v]
    return S
def octagon_beacon(h=9.2,door=0.):
    """small white octagonal lighthouse of the 1900s: two storeys that step in, each with a railed gallery, an arched porch in front and a round lantern"""
    from landmarks import window
    S=H.Scene(); g=S.g('tower'); k=h/9.2; f=1/np.cos(np.pi/8); e=lambda *P:lathe(g,[(r*k*f,z*k) for r,z in P],8,I['white'],smooth=False,rot=np.pi/8)
    e((2.15,-.8),(2.15,.25)); e((1.95,.25),(1.72,3.55),(1.86,3.7),(2.0,4.05),(2.35,4.25),(2.35,4.4),(0.,4.4)); e((1.38,4.4),(1.30,5.95),(1.42,6.1),(1.78,6.3),(1.78,6.42),(0.,6.42)); e((1.02,6.42),(1.02,6.8)); lathe(g,[(.92*k,6.8*k),(.92*k,7.75*k)],10,I['glass'],smooth=False); lathe(g,[(1.12*k,7.75*k),(1.12*k,7.85*k),(1.0*k,8.1*k),(.68*k,8.45*k),(.3*k,8.65*k),(.2*k,8.72*k),(.24*k,8.9*k),(.12*k,9.05*k),(.02*k,9.3*k)],16,I['white'])
    for i in range(10): a=i*np.pi/5; rod(g,(np.cos(a)*.93*k,np.sin(a)*.93*k,6.8*k),(np.cos(a)*.93*k,np.sin(a)*.93*k,7.75*k),.035,'white',4)
    for r_,z in((2.25,4.4),(1.70,6.42)):
        q=octagon(r_*k*f)
        for i in range(8): p,q_=q[i],q[(i+1)%8]; [rod(g,(*(p+(q_-p)*t),z*k),(*(p+(q_-p)*t),(z+.85)*k),.016,'blackmetal',4) for t in np.arange(7)/7]; [rod(g,(*p,(z+v)*k),(*q_,(z+v)*k),.022,'blackmetal',4) for v in(.12,.85)]
    W=np.eye(4); q=np.r_[[(-.95,0)],[(np.cos(a)*.95,1.75+np.sin(a)*.95) for a in np.linspace(np.pi,0,11)],[(.95,0)]]*k; m=M(); extrude(m,q,1.15*k,I['white']); lo=np.concatenate(m.v)[:,1].min(); g.merge(m,T((0,-2.45*k,.25*k))); window(g,W,0,-3.04*k,.25*k,1.05*k,2.15*k,'white','white','arch',.12); window(g,W,0,-1.40*k,4.45*k,.62*k,1.25*k,'dark','white','rect',.06)
    for i in range(1,8): a=i*np.pi/4-np.pi/2; W=frame((0,0,0),(-np.sin(a),np.cos(a),0),(-np.cos(a),-np.sin(a),0),UP); window(g,W,0,-1.90*k,1.35*k,.55*k,.95*k,'glass','white','rect',.10,1) if i%2==0 else None
    return H_turn(S,door),None,[]
def flag(g,x,y,z,w):
    """Korean flag flying to the right of the point, w wide, drawn on both sides"""
    h=w*2/3; t=np.arctan2(2,3); R_=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); d=h/2; a=np.linspace(0,np.pi,13)
    def put(q,m,o):   # counter-clockwise outline in the plane of the cloth, o: which sheet it lies on
        q=np.asarray(q,float)+[w/2,h/2]
        for s_ in(-1,1): p=np.c_[x+q[:,0],np.full(len(q),y+s_*(.012+.006*o)),z+q[:,1]]; f=[[0,i,i+1] if s_<0 else [0,i+1,i] for i in range(1,len(q)-1)]; g.add(p,f,None,I[m],.5)
    disc=lambda c,r,a_:np.c_[c+r*np.cos(a_),r*np.sin(a_)]; put([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],'white',0); put(disc(0,d/2,a)@R_,'red',1); put(disc(0,d/2,a+np.pi)@R_,'blue',1); full=np.linspace(0,2*np.pi,17)[:-1]; put(disc(-d/4,d/4,full)@R_,'red',2); put(disc(d/4,d/4,full)@R_,'blue',2)
    for sx,sy,br in((-1,1,(0,0,0)),(1,1,(1,0,1)),(-1,-1,(0,1,0)),(1,-1,(1,1,1))):   # trigrams: three bars across the diagonal, broken ones in two halves
        e=np.array([np.cos(t)*sx,np.sin(t)*sy]); n=np.array([-e[1],e[0]])
        for i,b_ in enumerate(br): c=e*(d*.5+d*.25+d*(i+.5)/8*1.3); [put([c+e*u+n*v for u,v in((-d/24,v0),(d/24,v0),(d/24,v1),(-d/24,v1))],'dark',1) for v0,v1 in(((-d/4,-d/48),(d/48,d/4)) if b_ else ((-d/4,d/4),))]
def station(blocks,towers=(),masts=(),walls=(),poles=()):
    """flat-roofed buildings on a hilltop, heights from the origin. blocks: x, y, bearing, width, depth, z, height, floors, wall; towers: x, y, radius, z, height of round light towers with a gallery, lantern and dome;
    masts: x, y, z, top, width of lattice masts with ring platforms; walls: dict(path=[[x, y, z]..], h, w) of retaining walls, z at their top; poles: x, y, z, height of flagpoles"""
    from landmarks import window
    S=H.Scene(); g=S.g('b')
    for x,y,rz,w,d,z,h,fl,mt in blocks:
        W=T((x,y,z),rz=np.radians(rz)); box(g,(0,0,(h-4)/2),(w,d,h+4),0,I[mt],T=W); box(g,(0,0,h+.12),(w+.5,d+.5,.24),0,I['white' if mt=='white' else 'concrete'],T=W); fh=h/fl; box(g,(0,0,h+.27),(w-.7,d-.7,.08),0,I['roof_grey'],T=W)
        for k,(L,D) in enumerate(((w,d),(d,w),(w,d),(d,w))):
            Wk=W@T((0,0,0),rz=k*np.pi/2); n=max(1,int(L/2.9))
            for f_ in range(fl):
                for i in range(n):
                    u=L*((i+.5)/n-.5)
                    if f_==0 and k==0 and i==n//2: window(g,Wk,u,-D/2-.03,.05,1.5,2.2,'dark','stone','rect',.12); box(g,(u,-D/2-.6,2.55),(2.4,1.3,.16),0,I['concrete'],T=Wk); continue
                    window(g,Wk,u,-D/2-.03,f_*fh+fh*.36,1.25,min(1.35,fh*.42),'glass','white' if mt!='white' else 'concrete','rect',.1,1)
        E=np.array([(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)])*[w/2-.1,d/2-.1]; E=run(np.c_[E,np.full(5,h+.24)],1.6)[1]; E=np.c_[E[:,:2]@W[:2,:2].T+[x,y],E[:,2]+z]; parapet(g,E,1.0,'white',1,(1.,.55),.03,3)
    for x,y,r,z,h in towers:
        c=(x,y,z); L_=lambda p,m,n=24,**k:lathe(g,p,n,I[m],c=c,**k); L_([(r*1.04,-3),(r*1.02,.4),(r*.96,h)],'white'); L_([(r*.96,h-.7),(r*1.34,h),(r*1.34,h+.3),(r*.7,h+.3)],'white'); q=np.arange(17)/16*2*np.pi; parapet(g,np.c_[x+np.cos(q)*r*1.28,y+np.sin(q)*r*1.28,0*q+z+h+.3],1.05,'white',1,(1.,.5),.035)
        L_([(r*.72,h+.3),(r*.72,h+1.1)],'white'); L_([(r*.66,h+1.1),(r*.66,h+2.7)],'glass',16,cap=False,smooth=False); [rod(g,(x+np.cos(a)*r*.69,y+np.sin(a)*r*.69,z+h+1.1),(x+np.cos(a)*r*.69,y+np.sin(a)*r*.69,z+h+2.7),.05,'white',4) for a in q[:-1:2]]; L_([(.3,h+1.1),(.42,h+1.9),(.3,h+2.6)],'yellow',10)
        L_([(r*.8,h+2.7),(r*.8,h+2.9),*[(r*.76*np.cos(a),h+2.9+r*.62*np.sin(a)) for a in np.linspace(0,1.45,8)],(.05,h+2.9+r*.62)],'white'); rod(g,(x,y,z+h+2.9+r*.6),(x,y,z+h+4.6+r*.6),.05,'steel',4); [box(g,(0,0,0),(.6,.24,1.),0,I['glass'],T=T((x+np.cos(a)*r*.98,y+np.sin(a)*r*.98,z+zz),rz=a+np.pi/2)) for zz in np.arange(2.2,h-1.2,3.2) for a in(-np.pi/2,np.pi*.75)]
    for x,y,z,top,w in masts:
        mast(g,x,y,z-1.5,top,w,'steel',None,.72)
        for zz in np.arange(z+6,top+.1,max(4.,(top-z)/4)): q=np.arange(13)/12*2*np.pi; E=np.c_[x+np.cos(q)*w*.95,y+np.sin(q)*w*.95,0*q+min(zz,top)]; lathe(g,[(w*.55,-.06),(w*1.,-.06),(w*1.,.06),(w*.55,.06)],12,I['steel'],c=(x,y,min(zz,top)),smooth=False,cap=False); parapet(g,E,1.,'steel',1,(1.,),.03,3)
        rod(g,(x,y,top),(x,y,top+3.2),.05,'steel',4)
    for w_ in walls: s_,C,d,N=run(w_['path'],2.); slab(g,C,N,w_.get('w',.4),w_.get('h',3.),'concrete'); parapet(g,C,1.05,'white',1,(1.,.55),.03,3)
    for x,y,z,h in poles: rod(g,(x,y,z-1),(x,y,z+h),.07,'white',6); flag(g,x+.08,y,z+h-1.75,2.4)
    return S,None,[]
def climb(paths,w=1.5,rise=.18,skirt=1.2,rail='steel',mat='concrete',legs=0.,shut=False,tread=None):
    """steps and walks laid over broken ground: each path is a list of x, y, z. legs: how far posts go down under a light deck; shut: a rail across the far end; tread: paving on top when it differs from the sides"""
    S=H.Scene(); g=S.g('b')
    for P in paths:
        s,C,d,N=run(P,.5); z=C[:,2]; k=np.unique(np.r_[0,np.nonzero(np.diff(np.round(z/rise)))[0]+1,np.arange(0,len(z),8),len(z)-1])
        for a,b in zip(k[:-1],k[1:]): h=round(max(z[a:b+1])/rise)*rise; A,B=C[a],C[b]; q=np.array([A+N[a]*w/2,B+N[b]*w/2,B-N[b]*w/2,A-N[a]*w/2]); q[:,2]=h; lo=q-[0,0,skirt]; V=np.r_[q,lo]; g.add(V,[[3,2,1,0],[0,1,5,4],[2,3,7,6],[1,2,6,5],[3,0,4,7]],[np.zeros((4,2))]*5,I[mat],.5); g.add(q+[0,0,.012],[[3,2,1,0]],None,I[tread],.5) if tread else None
        if rail: E=run(P,2.4); [parapet(g,E[1]+E[3]*e*(w/2-.08),1.05,rail,1,(1.,.5),.032,3) for e in(-1,1)]
        if shut: parapet(g,np.array([C[-1]+N[-1]*(w/2-.08),C[-1],C[-1]-N[-1]*(w/2-.08)]),1.05,rail,1,(1.,.5),.032,3)
        if legs: E=run(P,2.4); [rod(g,p-[0,0,legs],p-[0,0,skirt*.5],.07,rail,4) for e in(-1,1) for p in E[1]+E[3]*e*w*.38]
    return S,None,[]
def skin(g,P_,mat,to,uv=None,smooth=False,rnd=None):
    """grid whose normals point the way of to, one direction for the whole sheet or one for each cell"""
    P_=np.asarray(P_,float); n=np.cross(P_[1:,:-1]-P_[:-1,:-1],P_[:-1,1:]-P_[:-1,:-1]); grid(g,P_,I[mat],uv=uv,smooth=smooth,rnd=rnd,flip=bool((n*np.asarray(to,float)).sum()<0))
def saucer_tower(h=35.,ports=()):
    """white round lighthouse with a glazed watch room on a saucer near the top, h to the top of the dome. ports: heights of round windows on the front"""
    S=H.Scene(); g=S.g('tower'); L_=lambda m,*P,**k:lathe(g,[(r,h+z if z<=0 else z-3.) for r,z in P],30,I[m],**k)
    L_('white',(2.32,.01),(2.3,-9.3),(2.5,-9.0),(3.25,-8.6),(4.0,-8.05),(4.42,-7.6),(4.5,-7.35),(4.5,-7.1),(0.,-7.1)); L_('glass',(4.32,-7.1),(4.62,-4.75),smooth=False,cap=False); L_('white',(4.3,-4.8),(4.8,-4.75),(4.94,-4.55),(4.86,-4.3),(2.1,-4.2),(2.1,-3.1),(0.,-3.1)); L_('glass',(1.85,-3.1),(1.85,-1.75),smooth=False,cap=False)
    L_('metal',(1.8,-1.8),(2.06,-1.75),(2.04,-1.5),(1.86,-1.0),(1.45,-.5),(.8,-.14),(.24,-.001)); lathe(g,[(.05,h-.02),(.3,h+.15),(.36,h+.38),(.2,h+.6),(.04,h+.7)],10,I['white']); rod(g,(0,0,h+.6),(0,0,h+3.9),.045,'steel',4)
    for i in range(28): a=i*np.pi/14; c=np.array([np.cos(a),np.sin(a)]); rod(g,(*(c*4.34),h-7.1),(*(c*4.64),h-4.75),.045,'white',4)
    for i in range(14): a=i*np.pi/7; c=np.array([np.cos(a),np.sin(a)]); rod(g,(*(c*1.87),h-3.1),(*(c*1.87),h-1.75),.04,'white',4)
    q=np.arange(25)*np.pi/12; parapet(g,np.c_[np.cos(q)*3.4,np.sin(q)*3.4,0*q+h-4.24],1.05,'steel',1,(1.,.5),.028,4)
    for z in ports:
        for r_,m_,d_ in((.52,'steel',0.),(.40,'dark',.05)): m=M(); lathe(m,[(r_,0),(r_,.14)],14,I[m_]); g.merge(m,frame((0,-2.22-d_,z),(1,0,0),(0,0,1),(0,-1,0)))
    return S,None,[]
def cliffhouse(parts=(),decks=(),rails=(),walls=(),posts=(),rail='timber'):
    """white flat-roofed buildings that step down a cliff, with their terraces and rubble walls; heights from the origin. parts: dict(profile=[[x, z]..] of the south face, y=[front, back], open=[[side, u0, z0, u1, z1, material]..], clad=spacing of the cladding, roof, wall), side 0 south, 1 east, 2 north, 3 west and u the map axis along it;
    decks: dict(ring, z, t, mat); rails: lines of x, y, z; walls: lines of x, y, top, foot with a lean of one in six; posts: x, y, z0, z1, radius of columns"""
    from landmarks import prism; import place as PL
    S=H.Scene(); g=S.g('b')
    for p in parts:
        q=np.asarray(p['profile'],float); q=q if area(q)>0 else q[::-1]; y0,y1=p['y']; n=len(q); wall=p.get('wall','white'); t_,_=tri(q); ccw=lambda f:f if np.cross(q[f[1]]-q[f[0]],q[f[2]]-q[f[0]])>0 else f[::-1]; T_=[ccw([int(i) for i in f]) for f in t_]
        g.add(np.c_[q[:,0],np.full(n,y0),q[:,1]],T_,None,I[wall],.5); g.add(np.c_[q[:,0],np.full(n,y1),q[:,1]],[f[::-1] for f in T_],None,I[wall],.5)
        for a,b in zip(q,np.roll(q,-1,0)):
            d=(b-a)/np.linalg.norm(b-a); up=d[0]<-.3; g.add([(a[0],y0,a[1]),(a[0],y1,a[1]),(b[0],y1,b[1]),(b[0],y0,b[1])],[[0,1,2,3]],None,I[p.get('roof','concrete') if up else wall],.5)
            if up and p.get('kerb'): [box(g,(0,0,0),(np.linalg.norm(b-a),.22,p['kerb']),0,I[wall],T=T(((a[0]+b[0])/2,y_,(a[1]+b[1])/2+p['kerb']/2))@frame((0,0,0),(-d[0],0,-d[1]),(0,1,0),(d[1],0,-d[0]))) for y_ in(y0+.11,y1-.11)]; [box(g,(x_,(y0+y1)/2,z_+p['kerb']/2),(.22,y1-y0-.44,p['kerb']),0,I[wall]) for x_,z_ in((a[0]-.11,a[1]),(b[0]+.11,b[1]))]
        if p.get('clad'):   # shadow gaps between the boards
            for z in np.arange(q[:,1].min()+p['clad'],q[:,1].max(),p['clad']):
                x=sorted(a[0]+(z-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a,b in zip(q,np.roll(q,-1,0)) if (a[1]-z)*(b[1]-z)<0); [g.add([(u,y0-.012,z-.028),(v,y0-.012,z-.028),(v,y0-.012,z+.028),(u,y0-.012,z+.028)],[[0,1,2,3]],None,I['steel'],.5) for u,v in zip(x[::2],x[1::2])]
        for sd,u0,z0,u1,z1,m_ in p.get('open',()):
            lo,hi=q.min(0),q.max(0); W=(frame((0,y0,0),(1,0,0),(0,1,0),UP),frame((hi[0],0,0),(0,1,0),(-1,0,0),UP),frame((0,y1,0),(-1,0,0),(0,-1,0),UP),frame((lo[0],0,0),(0,-1,0),(1,0,0),UP))[sd]; a,b=(u0,u1) if sd<2 else (-u1,-u0); w,h_=b-a,z1-z0
            if m_=='louvre': box(g,(a+w/2,-.35,z0+h_/2),(w,.7,h_),0,I['dark'],T=W); [box(g,(a+w/2,-.78,z),(w+.1,.12,.10),0,I['steel'],T=W) for z in np.arange(z0+.2,z1,.42)]; continue
            box(g,(a+w/2,-.02,z0+h_/2),(w+.16,.10,h_+.16),0,I['steel'],T=W); box(g,(a+w/2,-.05,z0+h_/2),(w,.10,h_),0,I[m_],T=W); k=int(w/1.4); [box(g,(a+w*(i+1)/(k+1),-.11,z0+h_/2),(.07,.05,h_),0,I['steel'],T=W) for i in range(k if m_=='glass' else 0)]
    for d in decks: prism(g,np.asarray(d['ring'],float),d['z']-d.get('t',.5),d['z'],d.get('side','concrete'),d.get('mat','pine'))
    for l in rails: E=run(l,1.8)[1]; parapet(g,E,1.1,rail,1,(1.,.68,.36),.045,4)
    for l in walls:   # rubble walls leaning back into the hill, their outer side on the right of the line
        q=np.asarray(l,float); s,C,_,N=run(q[:,:3],1.6); ft=np.interp(s/s[-1],np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]/max(1e-6,np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1).sum()),q[:,3]); K=np.linspace(0,1,6)[:,None,None]; top_=C; b=C-N*((C[:,2]-ft)/6)[:,None]; b=np.c_[b[:,:2],ft]; m=M(); skin(m,(top_*(1-K)+b*K),'fieldstone',-N[None,:-1]*np.ones((5,1,1))); PL.metric(m); g.merge(m); slab(g,C+UP*.12,N,.5,.3,'concrete')
    for x,y,z0,z1,r_ in posts: rod(g,(x,y,z0),(x,y,z1),r_,'white',8)
    return S,None,[]
def prowhouse(ring,base=2.6,h=10.3,rim=1.05,lean=.0,drum=None,radar=None,mat='glass'):
    """glazed building on a plan like a ship: a white foot, curtain wall with close mullions, a railed roof. drum: x, y, radius, height of a round plant room; radar: x, y, height, length of a scanner bar"""
    from landmarks import prism
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; c=q.mean(0); up=c+(q-c)*(1+lean); prism(g,q,-3.,base,'white','white'); K=8; n=len(q)
    for i in range(n):
        a,b,a1,b1=q[i],q[(i+1)%n],up[i],up[(i+1)%n]; L=np.linalg.norm(b-a); m=max(1,int(round(L/1.25))); o=np.array([(b-a)[1],-(b-a)[0]])/L
        g.add([(*a,base),(*b,base),(*b1,h-.5),(*a1,h-.5)],[[0,1,2,3]],None,I[mat],.5); g.add([(*(a1+o*.12),h-.5),(*(b1+o*.12),h-.5),(*(b1+o*.12),h+.1),(*(a1+o*.12),h+.1)],[[0,1,2,3]],None,I['white'],.5)
        for j in range(m): t=j/m; rod(g,(*(a+(b-a)*t+o*.03),base),(*(a1+(b1-a1)*t+o*.03),h-.5),.045,'steel',4)
        for z in np.arange(base+1.25,h-.6,1.25): t=(z-base)/(h-.5-base); rod(g,(*(a+(a1-a)*t+o*.03),z),(*(b+(b1-b)*t+o*.03),z),.035,'steel',4)
    prism(g,c+(up-c)*1.01,h-.2,h,'white','roof_grey'); E=run(np.c_[np.r_[up,up[:1]]*.96+c*.04,np.full(n+1,h)],1.5)[1]; parapet(g,E,rim,'blackmetal',1,(1.,.5),.03,4)
    if drum: x,y,r_,t=drum; lathe(g,[(r_,h),(r_,h+t),(r_+.12,h+t),(r_+.12,h+t+.18),(0,h+t+.18)],20,I['white'],c=(x,y,0))
    if radar: x,y,t,l=radar; rod(g,(x,y,h),(x,y,h+t),.12,'steel',6); box(g,(x,y,h+t+.15),(l,.35,.3),0,I['white'],T=T((x,y,0),rz=.5)@T((-x,-y,0)))
    return S,None,[]
def split_ring(r=3.75,w=.95,t=.9,open_=(-118,-18),needle=(151,5.2,1.3),tip=.30,crescent=.62):
    """sculpture of a square-edged ring that is cut open near the ground, run through by a steel needle. It stands in the x-z plane round the origin; open_: the gap in degrees from +x, needle: where it pierces the ring, its length outward and inward, tip: how far it slants toward the front, crescent: width at its foot of the blue rim that swells from the crown down the leg on the +x side"""
    S=H.Scene(); g=S.g('b'); a=np.radians(np.linspace(open_[1],open_[0]+360,49)); C=np.c_[np.cos(a),np.sin(a)]; e_=crescent*np.clip((np.radians(105)-a)/(np.radians(105)-a[0]),0,1)**.8; k=int((e_>0).sum())
    at_=lambda q,y:np.c_[C[:,0]*q,np.full(len(a),y),C[:,1]*q]; O=np.c_[C[:,0],0*a,C[:,1]][:-1,None]
    for y,s_ in((-t/2,1),(t/2,-1)): skin(g,np.stack([at_(r-w,y),at_(r,y)],1),'red',(0,-s_,0),rnd=.5); skin(g,np.stack([at_(r,y*.98),at_(r+e_,y*.98)],1)[:k+1],'blue',(0,-s_,0),rnd=.5)
    skin(g,np.stack([at_(r-w,-t/2),at_(r-w,t/2)],1),'red',-O,rnd=.5); skin(g,np.stack([at_(r+e_,-t/2*.98),at_(r+e_,t/2*.98)],1)[:k+1],'blue',O[:k],rnd=.5); skin(g,np.stack([at_(r,-t/2),at_(r,t/2)],1)[k:],'red',O[k:],rnd=.5)
    for i,s_ in((0,1),(-1,-1)): n=np.array([C[i,1],0,-C[i,0]])*s_; skin(g,[[(C[i,0]*q,y,C[i,1]*q) for y in(-t/2,t/2)] for q in(r-w,r+e_[i])],'red',n,rnd=.5)
    b=np.radians(needle[0]); o=np.array([np.cos(b),-tip,np.sin(b)*.62]); o/=np.linalg.norm(o); c=np.array([np.cos(b)*(r-w/2),0,np.sin(b)*(r-w/2)]); p0,p1=c-o*needle[2],c+o*needle[1]; z=o; x=np.cross(z,UP); x/=np.linalg.norm(x); m=M(); L=np.linalg.norm(p1-p0); lathe(m,[(.02,-.05),(.42,0),(.40,L*.12),(.27,L*.4),(.02,L)],12,I['steel']); g.merge(m,frame(p0,x,np.cross(z,x),z))
    return S,None,[]
def disc_lounge(a=19.,b=8.6,floor=4.3,roof=(23.,11.6,-1.5,1.),court=(),wing=(15.,2.,8.,8.5,6.4),tower=(13.5,6.5,6.,6.,13.)):
    """viewing hall on round columns: an oval storey with an outward leaning parapet and a band of glass under a wider oval roof. a, b: half axes; roof: half axes and shift of the roof; court: ring of the paved forecourt; wing: x, y, half length, half depth, height of the glazed block beside it; tower: x, y, width, depth, height of the dark tower"""
    from landmarks import prism
    S=H.Scene(); g=S.g('b'); t=np.arange(49)*np.pi/24; E=lambda p,q,z,x=0.,y=0.:np.c_[x+np.cos(t)*p,y+np.sin(t)*q,np.full(49,z)]; O=np.c_[np.cos(t),np.sin(t),0*t][:-1]
    def band(R,mat,smooth=True): skin(g,np.stack(R,1),mat,O[:,None]*np.ones((1,len(R)-1,1)),smooth=smooth,rnd=.5)
    band([E(a-.9,b-.9,floor-.5),E(a-.4,b-.4,floor),E(a+.7,b+.7,floor+1.9)],'plaster'); band([E(a+.7,b+.7,floor+1.9),E(a+.3,b+.3,floor+1.9)],'plaster'); band([E(a-.1,b-.1,floor+1.2),E(a-.1,b-.1,floor+4.1)],'glass',False)
    skin(g,np.stack([E(.01,.01,floor-.5),E(a-.9,b-.9,floor-.5)],1),'plaster',(0,0,-1.),rnd=.5); [rod(g,E(a,b,floor+1.8)[i],E(a,b,floor+4.1)[i],.06,'steel',4) for i in range(0,48,2)]
    A,B,dx,dy=roof; z=floor+4.; skin(g,np.stack([E(.01,.01,z+.1,dx,dy),E(A*.7,B*.7,z,dx,dy),E(A-.3,B-.3,z+.35,dx,dy)],1),'plaster',(0,0,-1.),smooth=True,rnd=.5); skin(g,np.stack([E(A-.3,B-.3,z+.35,dx,dy),E(A,B,z+.6,dx,dy),E(A-.2,B-.2,z+1.,dx,dy)],1),'metal',O[:,None]*np.ones((1,2,1)),smooth=True,rnd=.5); skin(g,np.stack([E(A-.2,B-.2,z+1.,dx,dy),E(A*.6,B*.6,z+1.5,dx,dy),E(.01,.01,z+1.7,dx,dy)],1),'roof_grey',(0,0,1.),smooth=True,rnd=.5)
    for i in range(0,48,6): p=E(a-3.,b-2.6,0.)[i]; rod(g,(p[0],p[1],-1.5),(p[0],p[1],floor-.45),.5,'concrete',12)
    prism(g,E(a-7.5,b-4.2,0.)[:-1,:2],-1.5,floor-.45,'glass','glass')
    if wing: x,y,p,q,h=wing; r_=np.array([(x-p,y-q),(x+p*.6,y-q),(x+p*.9,y-q*.6),(x+p,y),(x+p*.9,y+q*.6),(x+p*.6,y+q),(x-p,y+q)]); prism(g,r_,-1.5,h-.5,'glass','roof_grey'); prism(g,(r_-[x,y])*1.02+[x,y],h-.5,h,'dark','roof_grey'); [rod(g,(*(u+(v-u)*k),0.),(*(u+(v-u)*k),h-.5),.05,'steel',4) for u,v in zip(r_,np.roll(r_,-1,0)) for k in np.arange(0,1,1.4/np.linalg.norm(v-u))]
    if tower: x,y,p,q,h=tower; box(g,(x,y,h/2),(p,q,h),0,I['dark']); box(g,(x+p*.3,y,h+.7),(1.6,1.6,1.8),0,I['white']); [rod(g,(x-p*.4+.7*k,y+(k%2)*.8,h),(x-p*.4+.7*k,y+(k%2)*.8,h+2.6),.09,'white',5) for k in range(5)]
    if len(court): q=np.asarray(court,float); q=q if area(q)>0 else q[::-1]; prism(g,q,-4.,.12,'concrete','blockpaver'); parapet(g,run(np.c_[np.r_[q,q[:1]]*.985,np.full(len(q)+1,.12)],2.)[1],1.05,'steel',1,(1.,.66,.33),.035,4)
    return S,None,[]
def stacked_stone(ring,h=6.4,top=.5,beds=(.45,1.2),shift=.10,ledge=(.45,.62,.55),mat='strata',seed=1):
    """rock left standing by itself on a terrace: angular beds one on another, each a little out of line with the one below. ring: outline at the foot, top: size of the crown against the foot, ledge: height as a part of h below which a second, lower stack leans on it, its size and its offset toward +x"""
    from landmarks import prism
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; r=np.random.default_rng(seed); w=np.ptp(q,0).max()
    def stack(c,k0,k1,z1):
        z=-1.2; o=np.zeros(2)
        while z<z1:
            t=r.uniform(*beds); e=min(z+t,z1); e=z1 if z1-e<.3 else e; u=max(z,0)/h; k=k0+(k1-k0)*u; o=o*.6+r.uniform(-1,1,2)*shift*w*.5; p=q*k*r.uniform(.93,1.07,(len(q),1))+c+o; a_=q*k*r.uniform(.90,1.0)+c+o; n=len(q); m=np.r_[np.c_[p,np.full(n,z-.08)],np.c_[a_*.4+p*.6,np.full(n,e)]]
            g.add(m,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I[mat],.5); T_,_=tri(q); g.add(np.c_[m[n:,:2],np.full(n,e)+r.uniform(-.05,.05,n)],[[int(i) for i in f] for f in T_],None,I[mat],.5); z=e
    stack(np.zeros(2),1.,top,h)
    if ledge: stack(np.array([ledge[2]*w*.5,-.1*w]),ledge[1]+.12,ledge[1],h*ledge[0])
    return S,None,[]
def ropewalk(paths,every=2.6,h=1.15,r=.08,rope=2,mat='white'):
    """posts with slack rope between them along a way over bare rock: each path is a list of x, y, z"""
    S=H.Scene(); g=S.g('b')
    for p in paths:
        C=run(p,every)[1]; [lathe(g,[(r*1.5,-.4),(r*1.5,.06),(r,.1),(r,h),(r*.5,h+r*.7),(0.01,h+r)],8,I[mat],c=tuple(q)) for q in C]
        for a,b in zip(C[:-1],C[1:]):
            for k in np.linspace(1.,.45,rope)*h*.93: t=np.linspace(0,1,4)[:,None]; P_=a+(b-a)*t+UP*(k-.16*4*t*(1-t)); [rod(g,u,v,.022,mat,3) for u,v in zip(P_[:-1],P_[1:])]
    return S,None,[]
MAKE={k:v for k,v in globals().items() if callable(v) and getattr(v,'__module__','')==__name__ and k not in('pt','rod','face','away','run','slab','parapet','mast','beam','tuft','branch','spray','old_tree','falling','outline','lathe_x','wheel_','cloth','horse','nets','flag','octagon','H_turn','skin')}
