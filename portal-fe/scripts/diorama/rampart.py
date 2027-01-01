"""City gates and city walls built stone by stone: battered faces of squared blocks, arched passages, stairs behind the parapet, brick and granite battlements, grass banks.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts).
A face is given as at(s,z,d): the point d in front of the wall, s running to the right as seen from outside."""
import numpy as np, hanok as H
from kit import *
from parts import I
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
# ---------------------------------------------------------------- stones
_r=np.linspace(0,.999,400); WARM=_r[(_r*7.31)%1>.80]; GREY=_r[((_r*7.31)%1<.70)&(_r<.6)]; PALE=_r[((_r*7.31)%1<.70)&(_r>.75)]; DUSK=_r[((_r*7.31)%1<.20)&(_r<.60)]; DARK=_r[((_r*7.31)%1<.05)&(_r<.30)]
def old(new=.10,dark=.12,warm=.16):
    """weathered blocks of several centuries: mostly grey, some tan, some dark, a few replaced in fresh granite"""
    def pick(R,s,z):
        u=R.random()
        if u<new: return 'granite',R.random()
        if u<new+dark: return 'stone',R.choice(DARK)
        return 'stone',R.choice(WARM if u<new+dark+warm else DUSK if u<.62 else GREY if u<.90 else PALE)
    return pick
def sound(R,s,z):
    """pale beige granite of one quarry"""
    return 'gatestone',R.random()
def sooty(R,s,z):
    """grey blocks, some of them black with rain stains"""
    u=R.random(); return ('oldgranite',R.random()) if u<.46 else ('stone',R.choice(DARK if u<.64 else DUSK if u<.80 else GREY))
def worn(R,s,z):
    """small rough blocks of the first building, dull brown and dark grey"""
    k=R.random(); return ('stone',R.choice(DARK if k<.26 else DUSK if k<.46 else GREY)) if k<.62 else ('fieldstone',R.random())
def fresh(near=0.,far=0.,share=.75,low=9.):
    """new granite, mixed with blocks saved from the old wall where it meets the gate: share of them at `near`, none past `far`"""
    o=old(0,.45,.22)
    def pick(R,s,z):
        k=np.clip(1-(s-near)/(far-near),0,1) if far!=near else 0.
        return o(R,s,z) if R.random()<share*k**.8*np.clip((low-z)/2.5,0,1) else (('granite','granite','concrete','concrete','ashlar')[R.integers(5)],R.random())
    return pick
def cell(r): return np.full((4,2),(int(r*13)*1.5+.75,int(r*61)%17*.62+.31))
def beds(z0,z1,h,R,spread=.16):
    """heights of the bed joints between z0 and z1, about h apart; h=(bottom, top) for courses that grow thinner upwards"""
    lo,hi=h if np.ndim(h) else (h,h); n=max(1,int(round((z1-z0)/((lo+hi)/2)))); w=R.uniform(1-spread,1+spread,n)*np.linspace(lo,hi,n); return z0+(z1-z0)*np.r_[0,np.cumsum(w)/w.sum()]
def lay(g,at,Z,ends,tone,ln=(.75,1.55),gap=.011,seed=1,rough=.022,back='bark',seg=0.,shut=True,split=0.):
    """courses of blocks in front of a dark backing. Z: bed joints, ends(z): stretches of wall [(s0,s1), ...] at height z, seg: longest flat piece of the backing on a curved wall, split: share of blocks replaced by two thin ones"""
    R=np.random.default_rng(seed); e=1e-4
    for za,zb in zip(Z[:-1],Z[1:]):
        zm=(za+zb)/2; A,B,C=ends(za+e),ends(zm),ends(zb-e); A,C=[k if len(k)==len(B) else B for k in(A,C)]
        for a,b,c in zip(A,B,C):
            w=b[1]-b[0]
            if w<.12: continue
            if shut:
                n=max(1,int(np.ceil(w/seg))) if seg else 1; t=np.linspace(0,1,n+1)
                for (p,q),(z0,z1) in(((a,b),(za+e,zm)),((b,c),(zm,zb-e))): V=np.array([at(k[0]+(k[1]-k[0])*u,z,-.09 if seg else -.03) for k,z in((p,z0),(q,z1)) for u in t]); g.add(V,[[i,i+1,n+2+i,n+1+i] for i in range(n)],[np.zeros((4,2))]*n,I[back],.5)
            n=max(1,int(round(w/np.mean(ln)))); L=R.uniform(*ln,n); X=b[0]+w*np.r_[0,np.cumsum(L)/L.sum()]
            for i in range(n):
                l=(a[0],b[0],c[0]) if i==0 else (X[i],)*3; r=(a[1],b[1],c[1]) if i==n-1 else (X[i+1],)*3; m,u=tone(R,X[i],zm); d=R.uniform(0,rough); G=lambda x0,x1:(x0+gap,x1-gap); bent=max(abs(l[0]-2*l[1]+l[2]),abs(r[0]-2*r[1]+r[2]))>.004 or (len(set(l))>1 or len(set(r))>1) and abs((l[0]+l[2])/2-l[1])+abs((r[0]+r[2])/2-r[1])>.004
                rows=[(G(l[0],r[0]),za+gap),(G(l[1],r[1]),zm),(G(l[2],r[2]),zb-gap)] if bent else [(G(l[0],r[0]),za+gap),(G(l[2],r[2]),zb-gap)]
                if min(x[0][1]-x[0][0] for x in rows)<-.02: continue
                if len(rows)==2 and R.random()<split:
                    zs=za+(zb-za)*R.uniform(.38,.62)
                    for z0,z1 in((za+gap,zs-gap*.6),(zs+gap*.6,zb-gap)): m,u=tone(R,X[i],zm); g.add(np.array([at(x,z,d) for x,z in((rows[0][0][0],z0),(rows[0][0][1],z0),(rows[1][0][1],z1),(rows[1][0][0],z1))]),[[0,1,2,3]],[cell(u)],I[m],u)
                    continue
                V=np.array([at(x,z,d) for x01,z in rows for x in x01]); k=len(rows)-1; g.add(V,[[2*j,2*j+1,2*j+3,2*j+2] for j in range(k)],[cell(u)]*k,I[m],u)
def block(g,c,size,W=np.eye(4),mat='granite',r=None):
    """one block, joints left to its neighbours"""
    u=rng.random() if r is None else r; m=M(); box(m,c,size,0,I[mat],u,T=W); m.uv=[cell(u)]*len(m.f); g.merge(m)
def cut(g,W,x0,x1,y0,y1,z0,z1,top='granite'): H.ashlar(g,W,x0,x1,y0,y1,z0,z1,'granite',top)
# ---------------------------------------------------------------- arches
def soffit(r,zs,n=14):
    """half width and height along a round arch on upright jambs, from the right foot over the crown to the left foot"""
    a=np.linspace(0,np.pi,n+1); return np.r_[[(r,0.)],np.c_[np.cos(a)*r,zs+np.sin(a)*r],[(-r,0.)]]
def archway(g,at,r,zs,w,tone,n=13,p=.045,seed=3):
    """jamb stones and wedge stones around an opening, standing p out of the wall"""
    R=np.random.default_rng(seed); G=.008
    def piece(q,mat,u): V=np.array([at(x,z,p) for x,z in q]); g.add(V,[list(range(len(q)))] if len(q)==4 else [[2*j,2*j+1,2*j+3,2*j+2] for j in range(len(q)//2-1)],[cell(u)]*(1 if len(q)==4 else len(q)//2-1),I[mat],u)
    Z=beds(0,zs,1.05,R,.1)
    for s in(-1,1):
        for z0,z1 in zip(Z[:-1],Z[1:]): a,b=sorted((s*r,s*(r+w))); m,u=tone(R,a,z0); piece([(a,z0+G),(b,z0+G),(b,z1-G),(a,z1-G)],m,u)
        V=np.array([at(s*(r+w),z,d) for z,d in((0,p),(0,-.03),(zs,-.03),(zs,p))]); g.add(V if s>0 else V[::-1],[[0,1,2,3]],[np.zeros((4,2))],I['stone'],.3)
    A=np.linspace(np.pi,0,n+1)
    for a,b in zip(A[:-1],A[1:]):
        t=np.linspace(a-G/r,b+G/r,4); m,u=tone(R,0,0); piece([q for v in t[::-1] for q in((np.cos(v)*r,zs+np.sin(v)*r),(np.cos(v)*(r+w),zs+np.sin(v)*(r+w)))],m,u)
        for v0,v1 in zip(t[:-1],t[1:]): V=np.array([at(np.cos(v)*(r+w),zs+np.sin(v)*(r+w),d) for v,d in((v0,-.03),(v0,p),(v1,p),(v1,-.03))]); g.add(V,[[0,1,2,3]],[np.zeros((4,2))],I['stone'],.3)
    t=np.linspace(np.pi,0,15); q=np.array([at(np.cos(v)*(r+w-.01),zs+np.sin(v)*(r+w-.01),-.03) for v in t]+[at(np.cos(v)*r,zs+np.sin(v)*r,-.03) for v in t]); g.add(q,[[i,15+i,16+i,i+1] for i in range(14)],[np.zeros((4,2))]*14,I['bark'],.5)
    for s in(-1,1): a,b=sorted((s*r,s*(r+w))); g.add(np.array([at(a,0,-.03),at(b,0,-.03),at(b,zs,-.03),at(a,zs,-.03)]),[[0,1,2,3]],[np.zeros((4,2))],I['bark'],.5)
def barrel(g,r,zs,y0,y1,tone,seed=5):
    """inside of an arched passage between y0 and y1"""
    L=2*zs+np.pi*r
    def at(s,t,d):
        q=r-d
        if t<zs: return (q,-s,t)
        if t>L-zs: return (-q,-s,L-t)
        a=(t-zs)/r; return (np.cos(a)*q,-s,zs+np.sin(a)*q)
    R=np.random.default_rng(seed); Z=np.r_[beds(0,zs,.58,R)[:-1],beds(zs,L-zs,.52,R,.05)[:-1],beds(L-zs,L,.58,R)]; lay(g,at,Z,lambda z:[(-y1,-y0)],tone,(.9,1.9),seed=seed,rough=.01)
def collar(g,y,r,zs,X,Hh,way,mat='stone'):
    """wall between the end of a round vault and the square room behind it; way: +1 looks to +y"""
    q=soffit(r,zs); o=[]
    for x,z in q:
        k=min(X/abs(x) if abs(x)>1e-6 else 9e9,(Hh-zs)/(z-zs) if z>zs+1e-6 else 9e9); o.append((np.sign(x)*X,z) if z<=zs else (x*k,zs+(z-zs)*k))
    V=np.array([(x,y,z) for x,z in q]+[(x,y,z) for x,z in o]); n=len(q); F=[[i,i+1,n+i+1,n+i] for i in range(n-1)]; g.add(V,F if way>0 else [f[::-1] for f in F],[np.zeros((4,2))]*len(F),I[mat],.34)
# ---------------------------------------------------------------- brick parapet
def bricks(l=.66,h=1.17,rows=11,k=1.):
    """two bricks' length of a dark brick wall in thick white mortar, front at y=0; k: thickness of the joints"""
    m=M(); p=h/rows; R=np.random.default_rng(9)
    for i in range(rows):
        z0=i*p+.025*k+.005; z1=(i+1)*p-.025*k+.005
        for a,b in((.018*k,.33-.018*k),(.33+.018*k,.66-.018*k)) if i%2 else ((0,.165-.018*k),(.165+.018*k,.495-.018*k),(.495+.018*k,.66)): V=np.array([(a-l/2,-.006,z0),(b-l/2,-.006,z0),(b-l/2,-.006,z1),(a-l/2,-.006,z1)]); m.add(V,[[0,1,2,3]],None,I['disc'],R.random())
    return m
def parapet(S,g,a,b,z,h=1.35,t=.52,fine=False):
    """brick breastwork between two points of the platform edge, its outer face on the line, the platform to the left of a->b"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); u=(b-a)/L; W=frame((*a,z),(*u,0),(-u[1],u[0],0),(0,0,1)); w=h-.18
    m=M(); box(m,(L/2,t/2,w/2),(L,t,w),0,I['edgewhite' if fine else 'sagoe'],.5); g.merge(m,W); n=max(1,int(L/.29)); [box(g,((i+.5)*L/n,t/2,w+.045+.09*k),(L/n-.012,t+.05+.06*k,.082),0,I['disc'],T=W) for k in(0,1) for i in range(n if fine else 1) if fine]
    if not fine: box(g,(L/2,t/2,w+.09),(L,t+.10,.18),0,I['disc'],.5,T=W)
    else:
        S.lib['bricks']=('m',bricks()); n=max(1,int(round(L/.66))); k=L/n/.66; S.put('bricks',[W@T(((i+.5)*L/n,0,0),s=(k,1,w/1.17)) for i in range(n)]+[W@T(((i+.5)*L/n,t,0),rz=np.pi,s=(k,1,w/1.17)) for i in range(n)])
def pier(S,g,x,y,z,h=1.95,a=.72,fine=False):
    box(g,(x,y,z+h/2),(a,a,h),0,I['edgewhite' if fine else 'sagoe'],.5); [box(g,(x,y,z+h+.06+.11*k),(a+.10+.08*k,a+.10+.08*k,.10),0,I['disc']) for k in(0,1)]
    if fine: S.lib['bricks']=('m',bricks()); S.put('bricks',[T((x+np.sin(r)*a/2,y-np.cos(r)*a/2,z),rz=r,s=(a/.66,1,h/1.17)) for r in np.arange(4)*np.pi/2])
# ---------------------------------------------------------------- painted ceiling
def ribbon(g,P,w0,w1,z,mat,rnd=.5):
    """flat band seen from below along points (x,y); w0, w1: how far it reaches to the left and to the right"""
    P=np.asarray(P,float); d=np.gradient(P,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; n=np.c_[-d[:,1],d[:,0]]; w0,w1=[np.broadcast_to(np.asarray(k,float),len(P))[:,None] for k in(w0,w1)]; A,B=P+n*w0,P-n*w1; V=np.r_[np.c_[A,np.full(len(P),z)],np.c_[B,np.full(len(P),z)]]; k=len(P)
    g.add(V,[[i,i+1,k+i+1,k+i] for i in range(k-1)],None,I[mat],rnd)
def disc_(g,c,r,z,mat,n=10):
    a=-np.arange(n)*2*np.pi/n; g.add(np.c_[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,np.full(n,z)],[list(range(n))],None,I[mat],.5)
def spline(P,n):
    P=np.asarray(P,float); Q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; out=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=Q[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[P[-1]])
def dragon(g,z,W,body,belly,fin):
    """dragon of a painted gate ceiling, about 4 m long, drawn in layers a few millimetres apart; W places it in the plane of the ceiling"""
    to=lambda P:(np.c_[np.asarray(P,float),np.ones(len(P))]@W[:2].T); s=np.linalg.norm(W[:2,0]); B=spline([(-1.05,.62),(-.62,.52),(-.52,.10),(-1.05,-.12),(-1.42,-.52),(-1.02,-.92),(-.30,-.80),(.35,-.42),(.98,-.62),(1.32,-.30),(1.30,.35),(1.62,.92)],7); k=np.linspace(0,1,len(B)); w=s*np.interp(k,[0,.08,.3,.6,.85,1],[.13,.15,.22,.25,.15,.05])
    P=to(B); ribbon(g,P,w*1.30,-w*.80,z-.006,fin); ribbon(g,P,w,w,z-.010,body); ribbon(g,P,-w*.45,w,z-.014,belly)
    for i in range(3,len(P)-2,2): q=P[i-1:i+2]; ribbon(g,q,w[i]*.8,-w[i]*.62,z-.013,'dark')
    for a,b,c,d in(((-1.30,-.55),(-1.85,-.32),(-1.95,.10),(-2.15,.22)),((-.35,-.85),(-.20,-1.25),(.10,-1.32),(.30,-1.28)),((.85,-.62),(.98,-1.05),(1.28,-1.15),(1.45,-1.32)),((.1,-.55),(.45,-1.02),(.85,-.98),(1.0,-.9))):
        L=to(spline([a,b,c],6)); ribbon(g,L,s*np.linspace(.11,.055,len(L)),s*np.linspace(.11,.055,len(L)),z-.008,body)
        for j in(-1,0,1): e=np.array(d)-c; r=j*.55; e=np.array([e[0]*np.cos(r)-e[1]*np.sin(r),e[0]*np.sin(r)+e[1]*np.cos(r)]); ribbon(g,to([c,np.array(c)+e*.55,np.array(c)+e]),s*np.array([.03,.025,.005]),s*np.array([.03,.025,.005]),z-.012,'edgewhite')
    for a in np.linspace(-.7,.6,7): ribbon(g,to(spline([(1.58,.86),(1.75+.15*a,1.15),(1.95+.45*a,1.30-.10*abs(a))],5)),s*.025,s*.02,z-.009,'edgewhite')
    m=to([(-1.0,.95),(-.6,.98),(-.32,.78),(-.42,.50),(-.75,.38),(-1.05,.42)]); g.add(np.c_[m,np.full(6,z-.016)],[list(range(6)) if area(m)<0 else list(range(6))[::-1]],None,I['cap'],.5)
    for q,mat,d in((((-1.45,.62),(-1.15,.78),(-.80,.74),(-.72,.52),(-1.0,.42),(-1.40,.44)),body,.019),(((-1.72,.56),(-1.60,.70),(-1.38,.66),(-1.36,.50),(-1.60,.44)),'orange',.021),(((-1.42,.40),(-1.0,.44),(-.98,.30),(-1.30,.22)),'orangered',.018)): q=to(q); g.add(np.c_[q,np.full(len(q),z-d)],[list(range(len(q))) if area(q)<0 else list(range(len(q)))[::-1]],None,I[mat],.5)
    disc_(g,to([(-1.06,.64)])[0],s*.075,z-.023,'edgewhite'); disc_(g,to([(-1.07,.64)])[0],s*.035,z-.025,'dark')
    for q in([(-.95,.74),(-.62,1.12),(-.45,1.42)],[(-.85,.72),(-.42,1.02),(-.18,1.28)],[(-1.60,.60),(-1.95,.92),(-2.30,.84)],[(-1.55,.48),(-1.9,.30),(-2.2,.42)]): ribbon(g,to(spline(q,5)),s*.03,s*.02,z-.022,'edgewhite')
def cloud(g,x,y,z,s,a,mat):
    """curled cloud of a painted ceiling"""
    c,k=np.cos(a),np.sin(a); to=lambda P:np.asarray(P,float)@np.array([[c,k],[-k,c]])*s+(x,y); [disc_(g,to([q])[0],s*r,z-.004,mat) for q,r in(((-.35,0),.30),((.05,.16),.34),((.42,-.02),.26))]; ribbon(g,to(spline([(.4,-.12),(.8,-.20),(1.25,-.05)],5)),s*np.linspace(.14,.01,11),s*np.linspace(.10,.01,11),z-.004,mat)
    t=np.linspace(0,4.4,12); [ribbon(g,to(np.c_[q[0]+np.cos(t)*r*(1-t/6),q[1]+np.sin(t)*r*(1-t/6)]),s*.030,s*.030,z-.007,'edgewhite') for q,r in(((.05,.14),.22),((-.35,0),.18))]
def ceiling(g,x,y0,y1,z):
    """boards painted with two dragons among clouds"""
    box(g,(0,(y0+y1)/2,z+.05),(2*x,y1-y0,.1),0,I['dark'],.5); R=np.random.default_rng(4); L=y1-y0; c=(y0+y1)/2; k=min(1.,L/6.4); D=[]
    for d,k_,col in(((0,c-L*.20),1.02*k,('yellow','blue','orangered')),((.1,c+L*.25),-.82*k,('cap','edgewhite','pink'))): dragon(g,z,np.array([[k_,0,d[0]],[0,k_,d[1]],[0,0,1.]]),*col); D.append((d,2.15*abs(k_)))
    disc_(g,(0,c+L*.045),.26*k,z-.012,'pink',14); cols=('orangered','navy','cap','pink'); C=[]
    for _ in range(400):
        p=(R.uniform(-x+.4,x-.4),R.uniform(y0+.3,y1-.3))
        if all(np.hypot((p[0]-d[0])/r,(p[1]-d[1])/(r*.60))>1. for d,r in D) and all(np.hypot(p[0]-q[0],p[1]-q[1])>.80 for q in C): C.append(p); cloud(g,*p,z,R.uniform(.34,.44),R.choice([0,np.pi])+R.uniform(-.3,.3),cols[len(C)%4])
# ---------------------------------------------------------------- name board
GLYPH=dict(sung=((.5,1,.5,.74),(.28,.93,.28,.74),(.72,.93,.72,.74),(.28,.74,.72,.74),(.5,.69,.5,.60),(.12,.59,.88,.59),(.12,.59,.08,.47),(.88,.59,.91,.49),(.32,.45,.68,.45),(.16,.31,.84,.31),(.5,.31,.5,.0),(.32,.21,.16,.04),(.68,.21,.86,.04)),
 rye=((.18,1,.24,.92),(.05,.82,.36,.82),(.36,.82,.06,.45),(.22,.60,.22,.0),(.26,.52,.38,.42),(.50,.96,.50,.66),(.50,.96,.96,.96),(.96,.96,.96,.66),(.50,.66,.96,.66),(.50,.81,.96,.81),(.65,1.04,.65,.66),(.81,1.04,.81,.66),(.46,.56,1,.56),(.56,.46,.90,.46),(.56,.46,.56,.27),(.90,.46,.90,.27),(.56,.27,.90,.27),(.62,.19,.66,.06),(.84,.19,.80,.06),(.44,.02,1,.02)),
 mun=((.08,1,.08,0),(.08,1,.42,1),(.42,1,.42,.62),(.08,.81,.42,.81),(.08,.62,.42,.62),(.58,1,.92,1),(.58,1,.58,.62),(.92,1,.92,0),(.58,.81,.92,.81),(.58,.62,.92,.62),(.92,0,.80,.07)),
 heung=((.14,.96,.14,.34),(.14,.96,.30,1.),(.14,.76,.28,.76),(.14,.56,.28,.56),(.86,.96,.86,.34),(.70,.96,.86,.96),(.72,.76,.86,.76),(.72,.56,.86,.56),(.36,.98,.36,.38),(.36,.98,.64,.98),(.64,.98,.64,.38),(.43,.84,.57,.84),(.43,.70,.57,.70),(.43,.70,.43,.52),(.57,.70,.57,.52),(.43,.52,.57,.52),(.02,.32,.98,.32),(.34,.24,.12,.0),(.66,.24,.90,.0)),
 yin=((.34,1,.06,.52),(.22,.72,.22,.0),(.46,.76,.92,.76),(.38,.12,1,.12)),
 ji=((.46,1,.54,.86),(.12,.72,.82,.72),(.82,.72,.18,.16),(.18,.22,.06,.06),(.14,.16,.98,.02)))
def signboard(g,W,words,y,z,w=1.2,h=2.5,lean=.34,cols=1,e=.62,board='blackmetal',ink='edgewhite',frame_='cap',edge='yellow'):
    """name board hung under the eaves, its top leaning forward; words run down each column, the columns from right to left"""
    B=W@frame((0,-y,z),(1,0,0),(0,np.cos(lean),np.sin(lean)),(0,-np.sin(lean),np.cos(lean))); box(g,(0,0,0),(w,.08,h),0,I[board],.5,T=B); f=.15
    for s in(-1,1): box(g,(0,-.05,s*(h/2+f/2)),(w+2*f,.16,f),0,I[frame_],.5,T=B); box(g,(s*(w/2+f/2),-.05,0),(f,.16,h),0,I[frame_],.5,T=B); box(g,(0,-.06,s*(h/2+f)),(w+2.6*f,.20,.05),0,I[edge],.5,T=B); box(g,(s*(w/2+f),-.06,0),(.05,.20,h+2*f),0,I[edge],.5,T=B)
    n=int(np.ceil(len(words)/cols)); P=h/n; e*=min(P,w/cols)/.62 if P<.62 or w/cols<.62 else 1.
    for i,k in enumerate(words):
        cx=(-(i//n)+(cols-1)/2)*w/cols; cz=h/2-P*(i%n+.5)
        for a,b,c,d in GLYPH[k]: p,q=np.array([cx+(a-.5)*e,cz+(b-.5)*e]),np.array([cx+(c-.5)*e,cz+(d-.5)*e]); L=np.linalg.norm(q-p); u=(q-p)/L; box(g,(0,0,0),(L+.06,.03,.075*e/.62),0,I[ink],.5,T=B@frame(((p+q)[0]/2,-.055,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
# ---------------------------------------------------------------- gate
def merge(F,N,K,W):
    """put a finished hall (far, near, parts) into both scenes of a larger building"""
    import landmarks as L
    for Q,k in zip((F,N),K[:2]):
        for nm,m in L.full(k): Q.g(nm+'_p').merge(m,W)
        for nm,q in k.inst.items(): Q.put(nm,W@np.concatenate(q))
        Q.lib.update(k.lib)
    return [(a,(W@np.r_[np.asarray(p,float),1])[:3],W[:3,:3]@np.asarray(n,float)) for a,p,n in K[2]]
def citygate(hall,w=27.8,d=12.2,h=7.3,front=(2.465,2.255),rear=(2.765,2.31),ring=.82,run=9.6,stair=(-.75,5.4),door=1.1,deep=(3.1,2.75),room=2.95,ceil=5.75,tier=5.,sides=(1,-1),stone=(.66,.47),new=(.12,.10),dark=.12,warm=.16,land=0.,long=(.95,2.05),sign=None,plain=False):
    """two-storey pavilion on a stone base with one arched passage, stairs up both sides behind the rear face.
    hall: spec of the pavilion; w, d, h: top of the base; front, rear: half width and jamb height of the arches; run: how far the stairs reach out; stair: their extent in y; door: y of the side gates; deep: lengths of the two vaults, with doors and a painted ceiling between them; tier: length of the granite steps that hold the bank beside the stairs (0 where they are built apart); dark, warm: shares of dark and of tan blocks; long: shortest and longest block; land: level ground between the parapet and the head of the stairs; plain: the rear face is all sound pale granite"""
    import landmarks as L; F,N=H.Scene(),H.Scene(); X,Y=w/2,d/2; E_=X+land; P=merge(F,N,L.hall(hall),T((0,0,h))); y0,y1=stair
    for S,fine in((F,False),(N,True)):
        g=S.g('base'); R=np.random.default_rng(2); cut(g,np.eye(4),-E_+.2,E_-.2,-Y+.2,-Y+deep[0]-.3,ceil+.4,h,'brick'); cut(g,np.eye(4),-E_+.2,E_-.2,-Y+deep[0]-.3,Y-.2,ceil+.4,h,'brick'); [cut(g,np.eye(4),*sorted((s*(room+.25),s*(E_-.1))),-Y+.2,Y-.2,-1.,h-.1) for s in(-1,1)]
        for sg,(r,zs),out in((-1,front,0.),(1,rear,run)):
            at=(lambda s,z,d_:(s,-Y-d_,z)) if sg<0 else (lambda s,z,d_:(-s,Y+d_,z)); top=zs+r+ring; hw=lambda z,out=out:E_+out*np.clip((h-z)/h,0,1)
            def ends(z,zs=zs,r=r,top=top,hw=hw):
                e=hw(z)
                if z>=top: return[(-e,e)]
                x=r+ring-.02 if z<=zs else np.sqrt(max(0.,(r+ring-.02)**2-(z-zs)**2)); return[(-e,-x),(x,e)]
            even=plain and sg>0; tone=sound if even else old(new[0 if sg<0 else 1],dark,warm); mid=stone[0]+(stone[1]-stone[0])*top/h; Z=np.r_[-.6,beds(0,top,(stone[0],mid),R)[:-1],beds(top,h-.02,(mid,stone[1]),R)]; lay(g,at,Z,ends,tone,long,seed=11+sg,split=.09); archway(g,at,r,zs,ring,sound if even else lambda R,s,z:('granite',R.random()) if R.random()<new[0 if sg<0 else 1]*1.4 else ('stone',R.choice(GREY if R.random()>warm*2 else WARM)))
            if sg<0:   # foot course, standing out from the wall
                for a_,b_ in((-E_-.05,-r-ring-.05),(r+ring+.05,E_+.05)):
                    n=max(1,int((b_-a_)/1.5)); L_=R.uniform(.8,1.3,n); c=a_+(b_-a_)*np.r_[0,np.cumsum(L_)/L_.sum()]
                    for x0,x1 in zip(c[:-1],c[1:]): m,u=old(0,.10,.10)(R,0,0); block(g,((x0+x1)/2,-Y-.02,.13),(x1-x0-.02,.5+R.uniform(0,.10),.78+R.uniform(-.05,.05)),mat=m,r=u)
            lay(g,lambda s,z,d_:at(s,z,d_+.07),[h-.36,h],lambda z:[(-E_,E_)],sound if even else old(.12,.06,.25),(1.4,2.6),seed=7,rough=.01); [box(g,(sg*x,sg*(Y+.30),h-.30),(.34,.80,.26),0,I['disc']) for x in(-X*.82,-X*.27,X*.27,X*.82)]
        ya,yb=-Y+deep[0],Y-deep[1]; tone=old(new[1],.03,warm*.5); barrel(g,*front,-Y-.045,ya,tone); barrel(g,*rear,yb,Y+.045,tone,6); collar(g,ya,*front,room,ceil,1); collar(g,yb,*rear,room,ceil,-1); Z=beds(0,ceil,.62,R)
        for s in(-1,1): lay(g,(lambda q,z,d_:(room-d_,-q,z)) if s>0 else (lambda q,z,d_:(-room+d_,q,z)),Z,(lambda z:[(-yb,-ya)]) if s>0 else (lambda z:[(ya,yb)]),tone,(.8,1.7),seed=20+s)
        ceiling(g,room,ya,yb,ceil) if fine else box(g,(0,(ya+yb)/2,ceil+.05),(2*room,yb-ya,.1),0,I['dark']); box(g,(0,0,-.10),(2*room,d+.4,.30),0,I['slab']); box(g,(0,ya+.12,.09),(2*front[0]+.6,.34,.12),0,I['stone'])
        lh=min(ceil-.35,front[0]+front[1]+.35); lw=front[0]+.22
        for s in(-1,1):   # iron-clad leaves folded back against the walls
            x=s*(room-.16); box(g,(x,ya+.22+lw/2,.12+lh/2),(.12,lw,lh),0,I['maroon'],.5); box(g,(x,ya+.15,.12+lh/2),(.24,.24,lh+.2),0,I['reddk'])
            if fine: S.lib['stud']=('m',lathe(M(),[(.045,0),(.030,.022),(.004,.034)],6,I['ornament'])); S.put('stud',[frame((x-s*.06,ya+.22+(i+.5)*lw/9,.12+(j+.5)*lh/19),(0,1,0),(0,0,s*1.),(-s,0,0)) for i in range(9) for j in range(19)])
        # stairs, their coping and the side gates
        for s in sides:
            W=np.eye(4) if s>0 else np.diag([-1.,1,1,1]); q=M(); n=int(round(h/.36)); a,b=run/n,h/n; Rs=np.random.default_rng(31+s)
            for i in range(n):
                x=E_+a*i; z=h-b*(i+1)+.0; L_=Rs.uniform(.8,1.5,4); c=y0+(y1-y0)*np.r_[0,np.cumsum(L_)/L_.sum()]
                for j in range(4): m,u=tone(Rs,0,0); block(q,(x+a/2+.03,(c[j]+c[j+1])/2,z-.42+b),(a+.10,c[j+1]-c[j]-.014,.84),mat=m,r=u)
            m=max(4,int(run/1.7)); e=np.array([run,0,-h]); l=np.linalg.norm(e); e=e/l; up=np.array([-e[2],0,e[0]]); C=frame((E_,(y1+Y)/2,h+.02),e,(0,1,0),up)
            for i in range(m): t,u=(sound if plain else old(.05,.04,.4))(Rs,0,0); block(q,((i+.5)*l/m,.02,.08),(l/m-.02,Y-y1+.10,.42),C,t,u)
            if tier: [cut(q,np.eye(4),E_+a_,E_+b_+.02,y0-tier,y0+.02,-1.,c_) for a_,b_,c_ in [(run*i/8,run*(i+1)/8,h-.12-(h-.4)/8*i) for i in range(8)]]
            g.merge(q,W); pr=np.array([(E_-.3,-1),(E_+run,-1),(E_+run,-.1),(E_,h-.75),(E_-.3,h-.75)]); m_=M(); extrude(m_,pr,y1-y0-.04,I['ashlar'],T=T((0,(y0+y1)/2,0))); import place as PL; PL.metric(m_); g.merge(m_,W)
            gw=.86; [parapet(S,g,*((a_,b_) if s>0 else (b_,a_)),h,fine=fine) for a_,b_ in(((s*X,-Y+.3),(s*X,door-gw)),((s*X,door+gw),(s*X,Y-.3)))]
            K=L.hall(dict(w=1.5,d=.5,nx=1,ny=1,roof='mat',col=2.0,cr=.09,base=0.,over=.55,lift=.12,podium=False,bare=True,front='G',back='O',side='O',ridge='plaster')); merge(F,N,(K[0],H.Scene(),[]) if not fine else (H.Scene(),K[1],[]),T((s*(X-.30),door,h),rz=s*np.pi/2)); box(g,(s*(X-.1),door,h+.06),(.9,2*gw,.16),0,I['stone'])
        parapet(S,g,(-X+.3,-Y),(X-.3,-Y),h,fine=fine); parapet(S,g,(X-.3,Y),(-X+.3,Y),h,fine=fine); [pier(S,g,sx*(X-a/2+.03),sy*(Y-a/2+.03),h,1.72,a,fine=fine) for sx in(-1,1) for sy,a in((-1,.75),(1,1.15))]
        e=hall['w']/2+1.05,hall['d']/2+1.05; cut(g,np.eye(4),-e[0],e[0],-e[1],e[1],h-.05,h+hall.get('base',.4),'slab')
        if sign: signboard(g,T((0,0,h)),**sign)
    return F,N,[(a,p,n) for a,p,n in P if a not in('gidan','gyedan')]+[pt('yukchuk',X*.62,-Y-.05,h*.45),pt('yeojang',-X*.55,-Y-.05,h+.7),pt('hongye',0,-Y-.05,front[0]+front[1]+ring*.5)]
# ---------------------------------------------------------------- wall
class Way:
    """smooth wall line; s runs along it with the outside on the right-hand side"""
    def __init__(s,line,step=.8,smooth=True):
        P=spline(line,12) if smooth and len(line)>2 else np.asarray(line,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s.L=float(l[-1]); n=max(1,int(s.L/step)); s.s=np.linspace(0,s.L,n+1); s.P=np.c_[np.interp(s.s,l,P[:,0]),np.interp(s.s,l,P[:,1])]; d=np.gradient(s.P,axis=0) if len(s.P)>1 else 0; d/=np.linalg.norm(d,axis=1)[:,None]; s.N=np.c_[d[:,1],-d[:,0]]
    def at(s,x,d): i=[np.interp(x,s.s,v) for v in(*s.P.T,*s.N.T)]; k=np.hypot(i[2],i[3]); return np.array([i[0]+i[2]/k*d,i[1]+i[3]/k*d])
def battlement(g,w,h,H_,t=.72,unit=4.3,gap=.46,tone=None,seed=1,skip=(0.,0.),fine=True):
    """granite breastwork: lengths of wall with three loopholes each, open slits between them, a ridged coping"""
    R=np.random.default_rng(seed); tone=tone or fresh(); a,b=skip[0],w.L-skip[1]; n=max(1,int(round((b-a+gap)/unit))); u=(b-a+gap)/n
    for i in range(n):
        x0,x1=a+i*u,a+(i+1)*u-gap; Z=h+np.array([0,.36,.70,H_-.20])
        for f,k in((lambda s,z,d:(*w.at(s,d),z),1),(lambda s,z,d:(*w.at(-s,-t-d),z),-1)): lay(g,f,Z,lambda z:[(x0,x1) if k>0 else (-x1,-x0)],tone,(.42,.85),seed=seed*97+i*2+k,rough=.012,seg=1.6)
        for s,e in((x0,-1),(x1,1)): p,q=w.at(s,0),w.at(s,-t); V=np.array([(*p,h),(*q,h),(*q,h+H_-.2),(*p,h+H_-.2)]); g.add(V if e>0 else V[::-1],[[0,1,2,3]],[cell(.3)],I['granite'],.4)
        m=max(1,int(round((x1-x0)/1.05))); X=np.linspace(x0-.03,x1+.03,m+1)
        for c0,c1 in zip(X[:-1],X[1:]):
            r=R.random(); c0+=.006; c1-=.006; q=np.array([[(*w.at(c,d),h+z) for d,z in((.07,H_-.2),(.07,H_-.09),(-t/2,H_+.07),(-t-.07,H_-.09),(-t-.07,H_-.2))] for c in(c0,c1)]); F=[[j,5+j,6+j,j+1] for j in range(4)]; V=q.reshape(-1,3); g.add(V,F+[[0,1,2,3,4],[9,8,7,6,5]],[cell(r)]*4+[np.zeros((5,2))+cell(r)[0]]*2,I['granite'],r)
        p,q=w.at(x1-.02,-.04),w.at(x1+gap+.02,-.04); p2,q2=w.at(x1-.02,-t+.04),w.at(x1+gap+.02,-t+.04)
        if i<n-1: g.add(np.array([(*p,h+.18),(*q,h+.18),(*q2,h+.40),(*p2,h+.40),(*p,h-.02),(*q,h-.02),(*p2,h-.02),(*q2,h-.02)]),[[0,1,2,3],[4,5,1,0],[7,6,3,2]],[cell(.5)]*3,I['granite'],.4)
        for k in(-1,0,1):
            c=(x0+x1)/2+k*(x1-x0)*.31; z=h+.50-(.08 if k==0 else 0.)
            for d in(.018,-t-.018): e=.13; V=np.array([(*w.at(c+a_,d),z+z_) for a_,z_ in((-e,0),(e,0),(e,.27),(-e,.27))]); g.add(V if d>0 else V[::-1],[[0,1,2,3]],[np.zeros((4,2))],I['dark'],.5)
def crenel(S,g,w,top,H_=1.35,t=.55,unit=4.7,gap=.42,seed=1,skip=(0.,0.),rubble=(0.,0.)):
    """breastwork of dark brick in white mortar on a curved wall: top(s) is the height of the wall, rubble: stretch built of small round stones in mortar instead, lengths of wall with three loopholes, slanted white sills between them, a coping of rough slabs"""
    R=np.random.default_rng(seed); a,b=skip[0],w.L-skip[1]; n=max(1,int(round((b-a+gap)/unit))); u=(b-a+gap)/n; hb=H_-.20; S.lib['oldbricks']=('m',bricks(rows=12,k=.42)); S.lib['pebbles']=('m',pebbles())
    def piece(s0,s1,d,z,e): p,q=w.at(s0,d),w.at(s1,d); l=np.linalg.norm(q-p); c=(q-p)/l; o=np.array([c[1],-c[0]]); return frame((*((p+q)/2),z),(*(c*e),0),(*(-o*e),0),(0,0,1)),l
    for i in range(n):
        x0,x1=a+i*u,a+(i+1)*u-gap; m=max(1,int(round((x1-x0)/.66))); X=np.linspace(x0,x1,m+1)
        for c0,c1 in zip(X[:-1],X[1:]):
            z=top((c0+c1)/2)-.02
            for d,e in((0.,1),(-t,-1)): W,l=piece(c0,c1,d,z,e); S.put('pebbles' if rubble[0]<=(x0+x1)/2<rubble[1] else 'oldbricks',[W@T(s=(l/.66,1,(hb+.02)/1.17))])
        for c0,c1 in zip(X[:-1:2],np.r_[X[2::2],X[-1:]] if m%2 else X[2::2]): W,l=piece(c0,c1,-t/2,top((c0+c1)/2)-.1,1); box(g,(0,0,(hb+.1)/2),(l,t-.01,hb+.1),0,I['plaster'],.5,T=W)
        m=max(1,int(round((x1-x0)/1.05))); X=np.linspace(x0-.05,x1+.05,m+1)
        for c0,c1 in zip(X[:-1],X[1:]):
            r=R.choice(GREY); z=top((c0+c1)/2)+hb+R.uniform(-.015,.015); W,l=piece(c0+.008,c1-.008,-t/2,z,1); V=np.array([(x*l/2,y,z_) for x in(-1,1) for y,z_ in((-t/2-.10,0),(-t/2-.10,.12),(0,.23),(t/2+.10,.12),(t/2+.10,0))]); g.add(V@W[:3,:3].T+W[:3,3],[[j,5+j,6+j,j+1] for j in range(4)]+[[0,1,2,3,4],[9,8,7,6,5]],None,I['stone'],r)
        for k in(-1,0,1):
            c=(x0+x1)/2+k*(x1-x0)*.31; z=top(c)+.52-(.10 if k==0 else 0.)
            for d,e in((.012,1),(-t-.012,-1)): W,l=piece(c-.14,c+.14,d,z,e); g.add(np.array([(-.14,0,0),(.14,0,0),(.14,0,.30),(-.14,0,.30)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['dark'],.5)
        if i<n-1:
            z=top(x1); p,q,p2,q2=w.at(x1-.02,.03),w.at(x1+gap+.02,.03),w.at(x1-.02,-t+.04),w.at(x1+gap+.02,-t+.04); g.add(np.array([(*p,z),(*q,z),(*q2,z+.62),(*p2,z+.62),(*p2,z-.02),(*q2,z-.02)]),[[0,1,2,3],[5,4,3,2]],None,I['plaster'],.5)
def pebbles():
    """panel .66 wide and 1.17 high of round field stones of all sizes bedded in pale mortar, front at y=0"""
    m=M(); R=np.random.default_rng(8); m.add([(-.33,.012,0),(.33,.012,0),(.33,.012,1.17),(-.33,.012,1.17)],[[0,1,2,3]],None,I['plaster'],.4); C=[]
    for t in range(900):
        r=.150 if t<60 else .115 if t<220 else .085 if t<480 else .055; x,z=R.uniform(-.33+r*.75,.33-r*.75),R.uniform(r*.8,1.17-r*.8)
        if all(np.hypot(x-a,z-b)>(r+c)*.94 for a,b,c in C): C.append((x,z,r))
    for x,z,r in C: a=np.linspace(0,2*np.pi,8)[:-1]+R.uniform(0,1); d=r*(1+R.uniform(-.16,.10,7)); m.add([(x+np.cos(t)*q,.006,z+np.sin(t)*q*.88) for t,q in zip(a,d)]+[(x,-.014,z)],[[k,(k+1)%7,7] for k in range(7)],None,I[('fieldstone','stone')[R.integers(2)]],R.choice(DARK if R.random()<.5 else DUSK))
    return m
def stepwall(line,depth,tops,bed=.62,stones=(.9,1.9),new=.25,dark=.06,warm=.2,foot=-.6,front='brick',ends=(None,None),back=None,fill='slab',plain=False):
    """straight block of wall whose top goes in steps: line: foot of its front, the outside on the right; depth: thickness; tops: [length, height] of each step from the start;
    front, ends, back: breastwork along those edges, 'brick', 'granite' or nothing"""
    F,N=H.Scene(),H.Scene(); a,b=map(np.asarray,np.array(line,float)); l=np.linalg.norm(b-a); u=(b-a)/l; o=np.array([u[1],-u[0]]); X=np.r_[0,np.cumsum([t[0] for t in tops])]; X=X*l/X[-1]; hs=[t[1] for t in tops]; top=lambda s:hs[int(np.clip(np.searchsorted(X,s)-1,0,len(hs)-1))]
    lv=sorted(set(hs)); R=np.random.default_rng(int(abs(a[0])*10)+7); Z=np.r_[foot,beds(0,lv[0],bed,R,.10)]
    for p,q in zip(lv[:-1],lv[1:]): Z=np.r_[Z,beds(p,q,bed,R,.05)[1:]]
    def spans(z):
        k=[i for i,h in enumerate(hs) if h>z]; return[(X[k[0]],X[k[-1]+1])] if k else[]
    tone=sound if plain else old(new,dark,warm); P=lambda s,d:a+u*s+o*d; hi=max(hs); g=F.g('wall')
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); lay(g,lambda s,z,d:(*P(s,d),z),Z,spans,tone,stones,seed=61); lay(g,lambda s,z,d:(*P(l-s,-depth-d),z),Z,lambda z:[(l-q,l-p) for p,q in spans(z)],tone,stones,seed=62)
        for s,e in((0.,-1),(l,1)): z1=top(s+1e-3 if e<0 else s-1e-3); lay(g,(lambda t,z,d,s=s:(*P(s+d,-t),z)) if e>0 else (lambda t,z,d,s=s:(*P(s-d,-depth+t),z)),Z[Z<=z1+1e-6],lambda z:[(0.,depth)],tone,stones,seed=63+e)
        for i in range(len(hs)):
            x0,x1,z=X[i],X[i+1],hs[i]; g.add(np.array([(*P(x0,0),z),(*P(x1,0),z),(*P(x1,-depth),z),(*P(x0,-depth),z)]),[[0,1,2,3]],[[(x0,0),(x1,0),(x1,depth),(x0,depth)]],I[fill],.5)
            if i and hs[i-1]!=z: lo,e=min(hs[i-1],z),(1 if hs[i-1]>z else -1); lay(g,(lambda t,z_,d,x0=x0:(*P(x0+d,-t),z_)) if e>0 else (lambda t,z_,d,x0=x0:(*P(x0-d,-depth+t),z_)),Z[(Z>=lo-1e-6)&(Z<=max(hs[i-1],z)+1e-6)],lambda z_:[(0.,depth)],tone,stones,seed=70+i)
        for kind,p,q,f in((front,P(0,0),P(l,0),top),(ends[0],P(0,-depth),P(0,0),lambda s:hs[0]),(ends[1],P(l,0),P(l,-depth),lambda s:hs[-1]),(back,P(l,-depth),P(0,-depth),lambda s:top(l-s))):
            if not kind: continue
            for i,(x0,x1) in enumerate(zip(X[:-1],X[1:])) if kind==front and p is not None and np.allclose(p,P(0,0)) and np.allclose(q,P(l,0)) else [(0,(0.,np.linalg.norm(q-p)))]:
                e=(q-p)/np.linalg.norm(q-p); w=Way([tuple(p+e*(x0+.02)),tuple(p+e*(x1-.02))],smooth=False); z=f((x0+x1)/2)
                if not fine: d=np.r_[e,0]; c=p+e*(x0+x1)/2-np.array([e[1],-e[0]])*.3; W=frame((*c,z),d,(-e[1],e[0],0),(0,0,1)); box(g,(0,0,.55),(x1-x0-.04,.58,1.16),0,I['granite' if kind=='granite' else 'sagoe'],.5,T=W); box(g,(0,0,1.22),(x1-x0,.76,.2),0,I['stone'],.4,T=W)
                elif kind=='granite': battlement(g,w,z,1.32,t=.6,tone=sound if plain else old(.30,.04,.25),unit=max(2.6,w.L),seed=80+i)
                else: crenel(S,g,w,lambda s,z=z:z,unit=4.2,seed=90+i)
    return F,N,[]
def barbican(outer,inner,h=(6.4,3.8),bed=(.44,.52),stones=((.32,.78),(.55,1.1)),dark=.30,cap=(False,True),skip=((0.,0.),(0.,0.)),foot=-.6,flare=.35,fill='slab',parapets=(True,True),aged=0.,stained=False):
    """thick wall with two faces, a walk on top and a brick breastwork on either edge. outer, inner: its two outlines in the same direction, the outside on the right;
    h: height at the start and at the end; cap: which ends are closed by a wall; skip: lengths without breastwork at the start and the end of either edge; aged: length of the outer face from the start that is still built of small dark blocks, large pale ones filling the rest; stained: the large blocks are grey with black rain stains"""
    F,N=H.Scene(),H.Scene(); A,B=Way(outer),Way(inner[::-1]); hm=sum(h)/2
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); R=np.random.default_rng(int(abs(outer[0][0])*10)+5)
        for w,back,k in((A,False,0),(B,True,1)):
            up=(lambda s,w=w:h[1]+(h[0]-h[1])*np.clip(s/w.L,0,1)) if back else (lambda s,w=w:h[0]+(h[1]-h[0])*np.clip(s/w.L,0,1))
            at=lambda s,z,d,w=w,up=up:(*w.at(s,d+flare*np.clip(1-z/hm,0,1)),z*up(s)/hm if z>0 else z); Z=np.r_[foot,beds(0,hm-.36,bed[k],R,.12)]; ag=0. if back else aged; Z2=Z[::2] if len(Z)%2 else np.r_[Z[:1],Z[1::2]]; tooth=lambda z,ag=ag,Z2=Z2:ag+.8*np.sin(np.searchsorted(Z2,z)*2.4)
            wav=lambda s,z,d,at=at,ag=ag:at(s+.05*np.sin(z*6.1+s*.9),z+.055*np.sin(s*1.15+z*.8)*np.sin(np.pi*np.clip(z/hm,0,1))*np.clip((ag-1.-s)/2,0,1),d)
            if ag: lay(g,wav,Z,lambda z:[(0.,tooth(z))],worn,stones[k],gap=.015,seed=51,rough=.07,seg=1.6,back='dark')
            lay(g,at,Z2 if ag else Z,lambda z:[(tooth(z) if ag else 0.,w.L)],sooty if stained else old(.30 if ag else .16,.06 if ag else dark if not back else dark*.6,.06),stones[1] if ag else stones[k],gap=.017,seed=11+k,rough=.05,seg=1.6)
            lay(g,lambda s,z,d,at=at:at(s,z,d+.05),[hm-.36,hm],lambda z:[(0.,w.L)],old(.05,dark*.5,.14),(1.1,2.1),gap=.012,seed=21+k,rough=.02,seg=1.6)
            if not parapets[k]: continue
            if fine: crenel(S,g,w,up,seed=31+k,skip=skip[k],rubble=(0.,0. if back else aged*.92))
            else: 
                X=np.linspace(skip[k][0],w.L-skip[k][1],max(2,int(w.L/2.2))+1)
                for c0,c1 in zip(X[:-1],X[1:]): p,q=w.at(c0,-.27),w.at(c1,-.27); l=np.linalg.norm(q-p); e=(q-p)/l; W=frame((*((p+q)/2),up((c0+c1)/2)),(*e,0),(-e[1],e[0],0),(0,0,1)); box(g,(0,0,.55),(l,.55,1.16),0,I['sagoe'],.5,T=W); box(g,(0,0,1.22),(l,.75,.2),0,I['stone'],.4,T=W)
        u=np.linspace(0,1,max(8,int(A.L/2.))+1); P=np.array([[(*A.at(x*A.L,-.4),h[0]+(h[1]-h[0])*x-.02),(*B.at((1-x)*B.L,-.4),h[0]+(h[1]-h[0])*x-.02)] for x in u]); grid(S.g('bank'),P[:,::-1],I[fill],smooth=True,flip=False)
        for end in(0,1):
            if not cap[end]: continue
            p,q=(A.at(A.L if end else 0.,0),B.at(0. if end else B.L,0)); p,q=(p,q) if end else (q,p); line=[tuple(p),tuple(q)]; w=Way(line,smooth=False); z=h[end]; lay(g,lambda s,z_,d,w=w,z=z:(*w.at(s,d+flare*np.clip(1-z_/z,0,1)),z_),np.r_[foot,beds(0,z-.36,bed[1],R,.12)],lambda z_:[(0.,w.L)],old(.05,dark*.6,.14),stones[1],gap=.017,seed=41+end,rough=.04); lay(g,lambda s,z_,d,w=w:(*w.at(s,d+.05),z_),[z-.36,z],lambda z_:[(0.,w.L)],old(.05,dark*.5,.14),(1.1,2.),seed=43+end)
            if fine: crenel(S,g,w,lambda s,z=z:z,seed=45+end)
            else: d=np.subtract(q,p); l=np.linalg.norm(d); d=d/l; W=frame((*((np.add(p,q))/2-np.array([d[1],-d[0]])*.27),z),(*d,0),(-d[1],d[0],0),(0,0,1)); box(g,(0,0,.55),(l,.55,1.16),0,I['sagoe'],.5,T=W); box(g,(0,0,1.22),(l,.75,.2),0,I['stone'],.4,T=W)
    x=A.L*.45; n=A.at(x,1.)-A.at(x,0.); return F,N,[pt('ongseong',*A.at(x,.3),(h[0]+h[1])/2*.55,(*n,0)),pt('chongan',*A.at(x+3,.1),h[0]+(h[1]-h[0])*(x+3)/A.L+.6,(*n,0))]
def palisade(line,h=1.9,mat='steel',step=.17,posts=2.4):
    """steel fence of flat pickets with pointed heads on two rails"""
    S=H.Scene(); g=S.g('works'); m=M(); box(m,(0,0,.48),(.055,.035,.96),0,I[mat],.5); m.add([(-.03,0,.96),(.03,0,.96),(0,0,1.04)],[[0,1,2]],None,I[mat],.5); S.lib['picket']=('m',m); P=np.asarray(line,float)
    for a,b in zip(P[:-1],P[1:]):
        l=np.linalg.norm(b-a); u=(b-a)/l; W=frame((*a,0),(*u,0),(-u[1],u[0],0),(0,0,1)); n=int(l/step); S.put('picket',[W@T(((i+.5)*l/n,0,.10),s=(1,1,h)) for i in range(n)]); [box(g,(l/2,.02,z),(l,.05,.07),0,I[mat],.5,T=W) for z in(h*.28,h*.80)]; k=max(1,int(round(l/posts))); [box(g,(l*i/k,.02,h*.52),(.10,.10,h*1.04),0,I[mat],.4,T=W) for i in range(k+1)]
    return S,None,[]
def rampart(line,h=7.3,top=1.18,flare=1.2,bed=(.50,.42),near=0,saved=10.,share=.7,ramp=(5.,0.),bank=None,steps=(0,0),run=.52,skip=(0.,0.),foot=-.9,smooth=True):
    """city wall: battered face of long low courses, each set back from the one below, a battlement, and behind it a grass bank.
    near: which end meets the gate (0 start, 1 end), saved: how far from there old stones are mixed in; ramp: length over which the batter grows from nothing at either end; bank: {edge: plan outline where the bank stops, slope, floor, cut: (x,y,dx,dy,z,fall,run,wide,side) lowers the bank beside a stair that comes down from x,y along dx,dy, so that the steps holding it stay clear over a width; side: how steeply the grass rises again past them}; steps: courses stepping down beyond the start and the end"""
    S=H.Scene(); g=S.g('wall'); w=Way(line,smooth=smooth); R=np.random.default_rng(int(abs(line[0][0])*10)+1); Z=np.r_[foot,beds(max(0.,foot),h,bed,R,.08)] if foot<0 else beds(foot,h,bed,R,.08); mid=(Z[:-1]+Z[1:])/2
    lean=lambda s,z:flare*np.clip(1-z/h,0,1)**1.6*(min(1.,s/ramp[0]) if ramp[0] else 1.)*(min(1.,(w.L-s)/ramp[1]) if ramp[1] else 1.); level=lambda z:mid[int(np.clip(np.searchsorted(Z,z)-1,0,len(mid)-1))]
    at=lambda s,z,d:(*w.at(s,d+lean(s,level(z))),z); tone=fresh(w.L if near else 0.,w.L-saved if near else saved,share,h*.95) if saved else fresh(); lay(g,at,Z,lambda z:[(0.,w.L)],tone,(.62,1.25),seed=R.integers(1e6),rough=.02,seg=1.5)
    X=np.linspace(0,w.L,max(2,int(w.L/1.6))+1)
    for j in range(1,len(Z)-1):
        V=np.array([(*w.at(s,lean(s,mid[j-1])+.012),Z[j]-.008) for s in X]+[(*w.at(s,lean(s,mid[j])-.03),Z[j]-.008) for s in X]); n=len(X); g.add(V,[[i,i+1,n+i+1,n+i] for i in range(n-1)],[cell((j*.37)%1)]*(n-1),I['granite'],.4)
    battlement(g,w,h,top,seed=int(R.integers(1e4)),skip=skip)
    if bank:
        E=np.asarray(bank['edge'],float); k=bank.get('slope',.75); zf=bank.get('floor',0.); dip=bank.get('cut'); b=S.g('bank'); s=np.linspace(0,w.L,max(3,int(w.L/1.3))+1); rows=[]
        for x in s:
            o=w.at(x,-.66); u=o-w.at(x,0); u/=np.linalg.norm(u); best=bank.get('reach',14.)
            for p,q in zip(E[:-1],E[1:]):
                d=q-p; c=u[0]*d[1]-u[1]*d[0]
                if abs(c)<1e-9: continue
                e=((p-o)[0]*d[1]-(p-o)[1]*d[0])/c; v=((p-o)[0]*u[1]-(p-o)[1]*u[0])/c
                if e>0 and -1e-6<=v<=1+1e-6: best=min(best,e)
            t=np.r_[0,min(1.3,best*.3),np.linspace(min(1.35,best*.32),best,9)]; q=o+u*t[:,None]; z=np.maximum(zf,h-.32-k*np.maximum(0,t-1.3))
            if dip: x0,y0,dx,dy,rz_,fall,rn,wide,side=dip; a=(q-[x0,y0])@np.array([dx,dy]); c=np.abs((q-[x0,y0])@np.array([-dy,dx])); z=np.maximum(zf,np.minimum(z,rz_-fall*np.clip(a,0,rn)+side*(np.maximum(0,c-wide)+np.maximum(0,a-rn))+20*(t<1.32)))
            rows.append(np.c_[q,z])
        Q=np.array(rows); grid(b,Q[:,:3],I['slab'],smooth=True,flip=False); grid(b,Q[:,2:],I['lawn'],smooth=True,flip=False)
        e=Q[:,-1]; hi=np.nonzero((e[:-1,2]>zf+.12)|(e[1:,2]>zf+.12))[0]
        for i in hi: a,c=e[i],e[i+1]; l=np.linalg.norm(c[:2]-a[:2]); l>1e-3 and b.add(np.array([(*a[:2],-1.),(*c[:2],-1.),(*c[:2],c[2]+.12),(*a[:2],a[2]+.12)]),[[3,2,1,0]],[[(0,a[2]),(l,c[2]),(l,-1),(0,-1)]],I['granite'],.5)
        for i,f in((0,1),(-1,-1)):   # the open ends of the bank
            p=Q[i]; F=np.array([[(*p[j,:2],-1.),(*p[j+1,:2],-1.),(*p[j+1,:2],p[j+1,2]),(*p[j,:2],p[j,2])] for j in range(p.shape[0]-1)]); [b.add(v,[[0,1,2,3] if f>0 else [3,2,1,0]],[cell(.4)],I['granite'],.4) for v in F]
    for end,n in enumerate(steps):
        if not n: continue
        x=w.L if end else 0.; o=w.at(x,0); nn=w.at(x,1)-o; u=np.array([-nn[1],nn[0]])*(1 if end else -1); k=(bank or {}).get('slope',.75); c_=(h-.35+.9)/n
        for j in range(n):
            z1=h-.35-c_*j; wd=1.7+(h-.35-z1)/k; q=max(2,int(round(wd/1.05))); L_=R.uniform(.8,1.25,q); B=np.r_[0,np.cumsum(L_)/L_.sum()]*wd; W=frame((*(o+u*run*(j+.5)-nn*0),0),(*-nn,0),(*u,0),(0,0,1 if np.cross(np.r_[-nn,0],np.r_[u,0])[2]>0 else -1.)); up=W[2,2]
            y1=run*(j+1)-run*(j+.5); y0=-.6-run*(j+.5)
            for i,(a,b_) in enumerate(zip(B[:-1],B[1:])):
                e=np.array([y0,y1]) if i else np.linspace(y0,y1,max(1,int(round((y1-y0)/1.2)))+1)
                for p,r_ in zip(e[:-1],e[1:]): block(g,((a+b_)/2-lean(x,z1),(p+r_)/2,up*(z1-c_/2)),(b_-a-.012,r_-p-(0 if i else .012),c_-.004),W,r=R.random())
            box(g,(wd/2-lean(x,z1),(y0+y1)/2,up*(z1-c_/2)),(wd-.05,y1-y0-.05,c_-.05),0,I['bark'],.5,T=W)
    u=(w.L-skip[0]-skip[1]+.46)/max(1,int(round((w.L-skip[0]-skip[1]+.46)/4.3))); x=skip[0]+(int((w.L-skip[0]-skip[1])/u/2)+.5)*u-.23; n=w.at(x,1.)-w.at(x,0.); P=[('chongan',np.array([*w.at(x,.05),h+.6]),np.r_[n,0])]
    return S,None,P
def kerbwall(line,z=.9,t=.42,foot=-.8,unit=1.5,course=.60,lawn=None,smooth=False):
    """low retaining wall of large pale granite blocks with a flat coping, z high; lawn: closed outline of the grass it carries, at the same height"""
    S=H.Scene(); g=S.g('wall'); w=Way(line,smooth=smooth,step=.5); R=np.random.default_rng(int(abs(line[0][0])*10)+3); n=max(1,int(np.ceil((z-.14)/course))); Z=np.r_[foot,z-.14-course*np.arange(n-1,-1,-1)] if n>1 else np.array([foot,z-.14]); P=np.asarray(line,float); tone=lambda R,s,z:('granite',R.random())
    for a,b in zip(P[:-1],P[1:]):
        l=np.linalg.norm(b-a); u=(b-a)/l; o=np.array([u[1],-u[0]])
        for f,k in((lambda s,z,d:(*(a+u*s+o*d),z),1),(lambda s,z,d:(*(b-u*s-o*(t+d)),z),-1)): lay(g,f,Z,lambda z:[(0.,l)],tone,(unit*.85,unit*1.15),seed=R.integers(1e6),rough=.004,gap=.006)
        m=max(1,int(round(l/unit))); W=frame((*((a+b)/2),0),(*u,0),(*-o,0),(0,0,1)); [block(g,((i+.5)*l/m-l/2,t/2,z-.07),(l/m-.01,t+.10,.14),W,r=R.random()) for i in range(m)]
        for e,q_ in((a,-1),(b,1)): v=np.array([(*e,foot),(*(e-o*t),foot),(*(e-o*t),z-.14),(*e,z-.14)]); g.add(v if q_>0 else v[::-1],[[0,1,2,3]],[cell(.4)],I['granite'],.4)
    if lawn: q=np.asarray(lawn,float); k,_=tri(q); S.g('bank').add(np.c_[q,np.full(len(q),z-.03)],[[int(x) for x in (f if np.cross(q[f[1]]-q[f[0]],q[f[2]]-q[f[0]])>0 else f[::-1])] for f in k],None,I['lawn'],.5)
    return S,None,[]
MAKE={'citygate':citygate,'rampart':rampart,'barbican':barbican,'stepwall':stepwall,'palisade':palisade,'kerbwall':kerbwall}
