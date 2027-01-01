"""Sejong Lake Park: the floating stage under its pebble of blue glass, the walk that swings across the lake to it, the gardens on the water, the shore and the buildings that look on.
Outlines come from the map and satellite pictures, heights from photographs scaled by them.
Makers follow landmarks.py: x east, y north, z up, metres, returning (far, near, parts). z=0 of the stage and of the walk is the deck of the stage; GC is the map point both are drawn round."""
import numpy as np, hanok as H
from functools import lru_cache
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from kit import *
from parts import I
from sights import face,rod,run,slab,pt
def prism(*a,**k): import landmarks as L; return L.prism(*a,**k)
UP=np.array([0,0,1.]); GC=np.array([200.,-188.]); WATER=-2.5; TERRACE=4.4
at=lambda q:np.asarray(q,float)-GC
# the pebble: a unit sphere stretched along a bent spine. The spine is read from the satellite picture, heights and widths are fitted to its outline in three photographs
_S=at([(188.6,-166.6),(187.6,-173),(188.4,-180),(192.6,-188),(200.2,-194),(208,-196.6),(215,-196.8)]); _L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_S,axis=0),axis=1))]
from scipy.interpolate import CubicSpline
_C=CubicSpline(_L,_S); _E=(-0.09,-1.55); LEN=_L[-1]+sum(_E); _K=np.linspace(0,1,6)
half=CubicSpline(_K,[7.77,7.09,9.64,10.38,8.31,8.20]); tall=CubicSpline(_K,[3.21,6.74,6.23,6.23,6.03,7.19]); aside=CubicSpline(np.linspace(0,1,5),[-1.35,0.09,-1.07,0.26,-0.25])
wide=lambda u:3.60+3.80*u   # height of the widest level
low=lambda u:5.50+5.56*u   # depth of the body below it, most of it cut off by the deck
def full(X): a=np.clip(np.abs(X),0,1-1e-9); e=2.367+0.554*(np.asarray(X)+1)/2; return (1-a**e)**(1/e)/np.sqrt(1-a*a)
def spine(u):
    s=u*LEN-_E[0]; c=np.clip(s,0,_L[-1]); d=_C(c,1); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; return _C(c)+d*(s-c)[:,None]+n*aside(u)[:,None],n
def pebble(Q):
    """point on the pebble for a point of the unit sphere: x along the spine from north-west to south-east, y towards the open front"""
    X,Y,Z=np.asarray(Q,float).reshape(-1,3).T; u=(X+1)/2; p,n=spine(u); k=full(X); return np.c_[p+n*(Y*k*half(u))[:,None],wide(u)+Z*k*np.where(Z>0,tall(u),low(u))]
def lift(X,z): u=(X+1)/2; return (z-wide(u))/(full(X)*np.where(z>wide(u),tall(u),low(u)))
def spot(u,z,front):
    """point of the unit sphere at the share u of the spine and the height z, on the front or the back"""
    X=2*np.asarray(u,float)-1; Z=lift(X,np.asarray(z,float)); Y=np.sqrt(np.clip(1-X*X-Z*Z,0,None)); return np.c_[X,Y if front else -Y,Z]
T_=TERRACE; T2=3.2
FRONT=[(.16,0),(.095,1.2),(.061,2.2),(.045,3.7),(.079,5.0),(.135,5.7),(.375,6.5),(.623,6.3),(.881,6.2),(.917,5.2),(.925,3.0),(.925,0)]   # the wide opening towards the deck, as share of the spine and height
BACK=[(.935,0),(.918,T2),(.910,4.4),(.875,6.1),(.848,5.5),(.832,T2),(.724,T2),(.712,T_),(.707,6.3),(.696,7.7),(.638,9.1),(.577,7.6),(.561,T_),(.27,T_),(.262,0),(.212,0),(.14,2.9),(.06,4.0),(.012,3.6),(.012,2.4),(.05,1.0),(.118,0)]   # the edge of the glass over the walk behind it: a small arch on the stairs, the large one on the terrace, and the doorway at the north-west end
def _floor(a,b,n):
    """along the deck round one end of the pebble, between two shares of the spine: from the front of a to the back of b"""
    end=1 if a>.5 else -1
    def ang(u,f): z=spot(u,0,f)[0]; return np.arctan2(z[1],z[0]*end)
    t=np.linspace(ang(a,True),ang(b,False),n); u=[]
    for v in t:
        lo,hi=0.,1.
        for _ in range(40):
            m=(lo+hi)/2; X=end*m*np.cos(v); zz=lift(np.array([X]),np.zeros(1))[0]; (lo,hi)=(m,hi) if m*m+zz*zz<1 else (lo,m)
        X=end*lo*np.cos(v); u.append((X,lo*np.sin(v),-np.sqrt(max(1-lo*lo,0))))
    return np.array(u)
def dense(q,f,step=.2):
    o=[]
    for (a,za),(b,zb) in zip(q[:-1],q[1:]): n=max(2,int(np.hypot((a-b)*LEN,za-zb)/step)); t=np.linspace(0,1,n,endpoint=False); o.append(spot(a+(b-a)*t,za+(zb-za)*t,f))
    return np.concatenate(o+[spot(*q[-1],f)])
def evenly(P,step,corners=()):
    """indices along a dense line: its corners and even steps between them"""
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; K=[0,*corners,len(P)-1]; o=[0]
    for a,b in zip(K[:-1],K[1:]): n=max(1,int(round((L[b]-L[a])/step))); o+=[int(np.searchsorted(L,L[a]+(L[b]-L[a])*i/n)) for i in range(1,n)]+[b]
    return sorted(set(o))
@lru_cache(None)
def net(step=2.05):
    """the panes: corners, triangles turned outwards, and the corners of the free edge in order"""
    from scipy.spatial import cKDTree
    import shapely
    # a fine ball
    t=(1+5**.5)/2; V=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float); F=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    for _ in range(6):
        e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); E,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.ravel(); n=len(V); m=len(F); V=np.r_[V,(V[E[:,0]]+V[E[:,1]])/2]; a,b,c=F.T; x,y,z=(n+inv[:m],n+inv[m:2*m],n+inv[2*m:]); F=np.r_[np.c_[a,x,z],np.c_[x,b,y],np.c_[z,y,c],np.c_[x,y,z]]
    V/=np.linalg.norm(V,axis=1)[:,None]; P=pebble(V); u=(V[:,0]+1)/2; fr=V[:,1]>0
    hole=lambda q:shapely.contains_xy(Polygon(np.array(q)*[LEN,1]).buffer(0),u*LEN,P[:,2])
    keep=(P[:,2]>=0)&~(fr&hole(FRONT))&~(~fr&hole(BACK+[BACK[0]]))
    lines=[dense(FRONT,True),_floor(FRONT[-1][0],BACK[0][0],60),dense(BACK,False),_floor(FRONT[0][0],BACK[-1][0],60)[::-1]]; edge=[]
    for k,l in enumerate(lines):
        p=pebble(l); c=[]
        if k in(0,2): q=pebble(np.concatenate([spot(a,z,k==0) for a,z in (FRONT if k==0 else BACK)[1:-1]])); c=sorted(int(np.linalg.norm(p-x,axis=1).argmin()) for x in q)
        edge.append(p[evenly(p,1.9,c)][:-1])
    rim=np.concatenate(edge); D=P[keep]; on=cKDTree(D); S_=[]
    # rows along the body from the crown outwards, every second one shifted by half a pane
    rows=[0]+[s*k for k in range(1,24) for s in(1,-1)]; gone=lambda x:len(S_)>0 and np.linalg.norm(np.array(S_)-x,axis=1).min()<.74*step
    R_=np.radians(360/round(2*np.pi*8.6/(.866*step)))
    for k in rows:
        X=np.linspace(-.998,.998,900); r_=np.sqrt(1-X*X); q=pebble(np.c_[X,r_*np.sin(k*R_),r_*np.cos(k*R_)]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for v in np.arange(s[-1]/2%step+(k%2)*step/2-step,s[-1],step):
            if v<0: continue
            x=q[np.searchsorted(s,v)]; d,_=on.query(x)
            if d<.3 and np.linalg.norm(rim-x,axis=1).min()>.55*step and not gone(x): S_.append(x)
    S_=np.array(S_); tree=on; nb=len(rim)
    for _ in range(4):
        lab=cKDTree(np.r_[rim,S_]).query(D)[1]; w=np.bincount(lab,minlength=nb+len(S_)); c=np.stack([np.bincount(lab,D[:,k],nb+len(S_)) for k in range(3)],1)/np.maximum(w,1)[:,None]; S_=D[tree.query(c[nb:])[1]]
    A=np.r_[rim,S_]; lab=np.full(len(P),-1); lab[keep]=cKDTree(A).query(D)[1]; t=lab[F]; t=t[(t>=0).all(1)]; t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; _,i=np.unique(np.sort(t,1),axis=0,return_index=True); t=t[i]
    near=cKDTree(P); nrm=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); vn=np.zeros_like(P); [np.add.at(vn,F[:,k],nrm) for k in range(3)]; vn/=np.linalg.norm(vn,axis=1)[:,None]; vn*=np.sign((vn*(P-P.mean(0))).sum(1).mean())
    N=vn[near.query(A)[1]]; q=np.cross(A[t[:,1]]-A[t[:,0]],A[t[:,2]]-A[t[:,0]]); s=(q*N[t].sum(1)).sum(1)<0; t[s]=t[s][:,::-1]
    return A,t,N,nb
def _area(P,F,keep): f=F[keep[F].all(1)]; return .5*np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1).sum()
def level(z,inset=0.):
    """outline of the pebble at one height"""
    u=np.linspace(.004,.996,90); q=np.r_[pebble(spot(u,np.full(90,z),True)),pebble(spot(u[::-1],np.full(90,z),False))]; X=2*u-1; ok=1-X*X-lift(X,np.full(90,float(z)))**2>1e-4; return Polygon(q[np.r_[ok,ok[::-1]],:2]).buffer(-inset)
AHEAD=at([(183.2,-147.2),(189,-152.6),(196,-158.6),(203,-164.4),(210,-169.8),(213.5,-174),(217,-180.5),(221.5,-189),(226.5,-198.5),(231.8,-208.2)])
BEHIND=at([(178,-151.8),(179.8,-155),(180.2,-160),(178.8,-169),(177,-177),(176.2,-184),(177.6,-190),(180.5,-196),(184,-200.5),(189,-203.4),(196,-205),(205,-205.6),(214,-205.6),(219.5,-206.8),(223.5,-209.3),(227.2,-213)])
def smooth(q,step=1.5):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; c=CubicSpline(L,q); return c(np.linspace(0,L[-1],max(2,int(L[-1]/step)+1)))
def left(E): d=np.gradient(E[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; return np.c_[-d[:,1],d[:,0],0*d[:,0]]
def bar(g,p,q,w,h,mat,up=UP):
    p,q=np.asarray(p,float),np.asarray(q,float); L=np.linalg.norm(q-p)
    if L<1e-3: return
    x=(q-p)/L; y=np.cross(up,x); y/=np.linalg.norm(y); box(g,(0,0,0),(L,w,h),0,I[mat],T=frame((p+q)/2,x,y,np.cross(x,y)))
def skirt(g,E,out,fine,h=1.45,top=.12):
    """pale glass panels hung along the rim of a deck, with a dark shadow gap between them. out: +1 when the open side is on the left of the line"""
    N=left(E)*out; A=E+N*.10+UP*top; B=E+N*.02+UP*(top-h); M_=A+(B-A)*.34
    for i in range(len(E)-1):
        e=.006 if fine else 0.; f=lambda P,t:P[i]+(P[i+1]-P[i])*t
        for P,Q,k in(((A,M_,0),(M_,B,1)) if fine else ((A,B,0),)): d=(Q-P)*.012*fine; q=np.array([f(P+d,e),f(P+d,1-e),f(Q-d,1-e),f(Q-d,e)]); g.add(q,[[3,2,1,0] if out<0 else [0,1,2,3]],None,I['frostpanel'],.35+.3*((i*7+k*3)%5)/5)
    face(g,np.stack([E+N*.10+UP*top,E-N*.16+UP*top],1),'satinsteel'); face(g,np.stack([E-N*.16+UP*top,E-N*.16],1),'satinsteel',-N[:-1,None]); face(g,np.stack([E-N*.05+UP*(top-.05),E-N*.05+UP*(top-h)],1),'blackmetal',N[:-1,None])
def railing(g,E,fine,mat='brownsteel',bars=(.22,.42,.62,.82),h=1.1,lean=0.):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; n=max(1,int(round(s[-1]/(1.6 if fine else 4.)))); Q=np.stack([np.interp(np.linspace(0,s[-1],n+1),s,E[:,k]) for k in range(3)],1)
    for p in Q: box(g,p+UP*h/2,(.07,.07,h),0,I[mat],.5)
    for a,b in zip(Q[:-1],Q[1:]):
        bar(g,a+UP*h,b+UP*h,.10,.06,mat); [bar(g,a+UP*k,b+UP*k,.03,.035,mat) for k in (bars if fine else bars[1::2])]
def glassrail(g,E,fine,h=1.12):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; n=max(1,int(round(s[-1]/(1.7 if fine else 4.)))); Q=np.stack([np.interp(np.linspace(0,s[-1],n+1),s,E[:,k]) for k in range(3)],1)
    for p in Q: rod(g,p,p+UP*h,.03,'satinsteel',4)
    for a,b in zip(Q[:-1],Q[1:]): rod(g,a+UP*h,b+UP*h,.038,'satinsteel',5); fine and g.add(np.array([a+UP*.10,b+UP*.10,b+UP*(h-.1),a+UP*(h-.1)]),[[0,1,2,3],[3,2,1,0]],None,I['clearpane'],.5)
def posts(g,Q,z0,z1,r=.45,n=10,mat='concrete'):
    for p in Q: m=M(); lathe(m,[(r,z0),(r,z1)],n,I[mat],cap=False); g.merge(m,T((p[0],p[1],0)))
def deckfill(g,q,z,mat='lakedeck',ang=0.,t=.5,under='concrete'):
    """boarded floor of any outline with a plain underside"""
    q=Polygon(q).buffer(0) if not hasattr(q,'geom_type') else q; c,s=np.cos(ang),np.sin(ang)
    for p in getattr(q,'geoms',[q]):
        if p.geom_type!='Polygon' or p.area<.02: continue
        r=p.exterior; V=np.array((r if r.is_ccw else r.reverse()).coords)[:-1]; hs=[np.array(h.coords)[:-1] for h in p.interiors]; F,A=tri(V,hs); U=np.c_[A@[c,s],A@[-s,c]]; F=[[int(k) for k in (f if np.cross(A[f[1]]-A[f[0]],A[f[2]]-A[f[0]])>0 else f[::-1])] for f in F]; g.add(np.c_[A,np.full(len(A),z)],F,[U[f] for f in F],I[mat],.5); under and g.add(np.c_[A,np.full(len(A),z-t)],[f[::-1] for f in F],None,I[under],.3)
CF=np.array([204.,-177.])-GC; ROW=.95; NROW=10; R1=26.6
def seats(g,fine):
    """curved rows of benches that climb from the deck to the terrace, with pale stairs between them"""
    back=Polygon(np.r_[at([(183,-166),(216,-205)]),at([(190,-225),(160,-200)])]); n=NROW if fine else 4; rise=TERRACE/n; dep=ROW*NROW/n; ring=lambda a,b:Point(*CF).buffer(b,64 if fine else 20).difference(Point(*CF).buffer(a,64 if fine else 20)); mid=np.degrees(np.arctan2(*(at((190.5,-190.))-CF)[::-1]))
    for i in range(n):
        r0=R1-ROW*NROW+i*dep; z=(i+1)*rise; lim=level(max(z-rise*.5,.4),.9).intersection(back); q=ring(r0,r0+dep+.02).intersection(lim); way=unary_union([LineString([CF,CF+40*np.array([np.cos(np.radians(mid+a)),np.sin(np.radians(mid+a))])]).buffer(.62) for a in(-23,0,23)])
        for p in getattr(q,'geoms',[q]):
            if p.geom_type!='Polygon' or p.area<.5: continue
            p=p.simplify(.02)
            for w,m,zz in((way,'frostpanel',z-.01),(None,'decking',z)):
                for s in getattr(o:=(p.intersection(way) if w is not None else p.difference(way)),'geoms',[o]):
                    if s.geom_type=='Polygon' and s.area>.05: R_=np.array(s.exterior.coords)[:-1]; prism(g,R_,0 if i==0 else zz-rise-.1,zz-(.13 if w is None else 0),'brownsteel' if w is None else m,m); w is None and prism(g,R_,zz-.13,zz,m,m)
                    if fine and w is not None and s.geom_type=='Polygon' and s.area>.05: h=s.intersection(ring(r0-.45,r0)); 
        if fine:
            for a in(-23,0,23): u=np.array([np.cos(np.radians(mid+a)),np.sin(np.radians(mid+a))]); c=CF+u*(r0-.22); Point(*c).within(lim.buffer(.5)) and box(g,(0,0,0),(.45,1.2,rise/2),0,I['frostpanel'],.5,T=frame((*c,z-rise*.75),(*u,0),(-u[1],u[0],0),UP))
def terrace_line():
    """outer edge of the raised walk behind the pebble with its height: stairs up at the north, level, stairs down at the south-east"""
    E=smooth(BEHIND,1.); E=E[(np.arange(len(E))>=8)]; E=E[:-7]; n=np.c_[left(E)[:,:2]]; E=E+n*.75; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; z=np.interp(s,[0,1.5,8,9.6,16,56.3,59.8,66.6,77.5],[0,0,2.2,2.2,T_,T_,T2,T2,0]); k=np.flatnonzero(z>1e-6); k=slice(k[0]-1,k[-1]+2); E,z=E[k],z[k]; return np.c_[E,z]
def rear_walk(g,fine):
    E=terrace_line(); N=-left(E)*-1; w=2.55; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; flat_=np.isclose(E[:,2],T_); i0,i1=np.flatnonzero(flat_)[[0,-1]]
    inner=E+N*w; zone=Polygon(np.r_[E[i0:i1+1,:2],(E+N*9.)[i0:i1+1,:2][::-1]]).buffer(0).difference(Point(*CF).buffer(R1-.05,64)); deckfill(g,zone,T_,'lakedeck',.8,.35,'umberboard')
    low_=np.flatnonzero(np.isclose(E[:,2],T2)&(np.arange(len(E))>i1)); j1=low_[-1]; z2=Polygon(np.r_[E[low_[0]:j1+1,:2],(E+N*7.)[low_[0]:j1+1,:2][::-1]]).buffer(0).difference(level(T2,.25).buffer(0)).difference(zone.buffer(.02)).difference(Polygon(np.r_[E[low_[0]:j1+1,:2],inner[low_[0]:j1+1,:2][::-1]]).buffer(.01)); deckfill(g,z2,T2,'lakedeck',.8,.35,'umberboard')
    for a,b in((0,i0),(i1,len(E)-1)):   # the two stairs
        for i in range(a,b):
            p,q=E[i],E[i+1]; rise=q[2]-p[2]; L_=np.linalg.norm((q-p)[:2]); n=max(1,int(round(abs(rise)/.165))) if fine else 1
            for k in range(n):
                t0,t1=k/n,(k+1)/n; z=p[2]+rise*(t1 if rise>0 else t0) if fine else None; V=np.array([p+(q-p)*t0,p+(q-p)*t1,inner[i]+(inner[i+1]-inner[i])*t1,inner[i]+(inner[i+1]-inner[i])*t0]); 
                if fine: V[:,2]=z
                g.add(V,[[0,1,2,3]] if np.cross((V[1]-V[0])[:2],(V[3]-V[0])[:2])>0 else [[3,2,1,0]],None,I['lakedeck'],.5)
                if fine and abs(rise)>.01: a_,b_=(V[0],V[3]) if rise>0 else (V[1],V[2]); h=abs(rise)/n; W=np.array([a_,b_,b_-UP*h,a_-UP*h]); g.add(np.r_[W,W],[[0,1,2,3],[7,6,5,4]],None,I['walkwood'],.5)
    hi=E[:,2]>.35
    for X,o in((E,-1),(inner,1)):   # dark boards along the edge, and the handrail over them
        face(g,np.stack([X+N*.02*-o+UP*.10,X+N*.02*-o-UP*.75],1)[hi],'umberboard',(N*o)[:-1,None][hi[:-1]][:hi.sum()-1]); face(g,np.stack([X+N*.09*o*1.+UP*.10,X+N*.09*o-UP*.75],1)[hi],'umberboard',(-N*o)[:-1,None][hi[:-1]][:hi.sum()-1])
    k=2 if fine else 4
    for X,sel in((E,slice(None)),(inner,None)):
        if sel is None: Y_=[inner[:i0+1],inner[i1:]]
        else: Y_=[E]
        for Y in Y_:
            R_=Y[::k]; [rod(g,p,p+UP*1.12,.028,'satinsteel',4) for p in R_]; [rod(g,a+UP*1.12,b+UP*1.12,.035,'satinsteel',5) for a,b in zip(R_[:-1],R_[1:])]
            if fine: [g.add(np.array([a+UP*.14,b+UP*.14,b+UP*1.0,a+UP*1.0]),[[0,1,2,3],[3,2,1,0]],None,I['clearpane'],.5) for a,b in zip(R_[:-1],R_[1:])]
    K_=np.arange(i0,j1+1)[::5]; [posts(g,[(E+N*.9)[k_,:2]],0,E[k_,2]-.3,.42,12 if fine else 6,'blackmetal') for k_ in K_]
    Wl=(E+N*4.6)[i0+1:j1]; face(g,np.stack([Wl*[1,1,0],Wl-UP*.3],1),'honeypanel',-N[i0+1:j1][:-1,None])
def share(p): u=np.linspace(0,1,200); q,_=spine(u); return u[np.linalg.norm(q-p[:2],axis=1).argmin()]
rng_=lambda p:np.sin(p[0]*3.1+p[1]*1.7)>.35
def pebble_stage():
    A,t,N,nb=net(); out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(6); W=np.eye(3)[:,:2]
        c=A[t].mean(1); fn=np.cross(A[t[:,1]]-A[t[:,0]],A[t[:,2]]-A[t[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]
        for f,m,n in zip(t,c,fn):
            u_=share(m); low=m[2]<(6.3 if u_>.925 else 4.6 if u_>.905 else 3.6 if u_<.22 and not (1.9<m[2] and rng_(m)) else 1.9); rn=float(np.clip(r.beta(2.2,2.2),.02,.98)); g.add(A[f],[[0,1,2]],[W],I['pebbledark' if low else 'pebbleglass'],rn); low or g.add(A[f][::-1]-n*.05,[[0,1,2]],[W[::-1]],I['innerglass'],.3+.4*rn)
        rim=A[:nb]; [rod(g,a,b,.12 if fine else .15,'floodwhite',6 if fine else 4) for a,b in zip(rim,np.roll(rim,-1,0)) if np.linalg.norm(a-b)<6.]
        if fine:
            q=c-fn*1.15; q[:,2]=np.maximum(q[:,2],.3); E={}
            for i,f in enumerate(t):
                for k in range(3): rod(g,q[i],A[f[k]]-N[f[k]]*.10,.05,'postgrey',3); E.setdefault(tuple(sorted((f[k],f[(k+1)%3]))),[]).append(i)
            for e,v in E.items(): rod(g,A[e[0]]-N[e[0]]*.11,A[e[1]]-N[e[1]]*.11,.055,'postgrey',3); len(v)==2 and rod(g,q[v[0]],q[v[1]],.065,'postgrey',4)
            b=M(); lathe(b,[(.001,-.09),(.14,-.05),(.16,.02),(.10,.10),(.001,.13)],6,I['blackmetal']); S.lib['knot']=('m',b); S.put('knot',[frame(p,x:=np.cross(n,(.3,.5,.8))/np.linalg.norm(np.cross(n,(.3,.5,.8))),np.cross(n,x),n) for p,n in zip(A,N)])
            line=spine(np.linspace(0,1,200))[0]; b=M(); box(b,(0,0,.27),(.22,.17,.13),0,I['blackmetal'],.5); box(b,(0,0,.12),(.05,.05,.22),0,I['blackmetal'],.5); S.lib['lamp']=('m',b); S.put('lamp',[T(p,rz=float(i)) for i,(p,n) in enumerate(zip(A,N)) if n[2]>.7 and np.linalg.norm(line-p[:2],axis=1).min()<.95])
        # deck
        F=smooth(AHEAD,1.6 if fine else 4.); B=smooth(BEHIND,1.6 if fine else 4.); deckfill(g,np.r_[F,B[::-1]],0.,'lakedeck',np.radians(40),.5)
        for X,o in((F,1),(B,-1)): X=np.c_[X,0*X[:,0]]; skirt(g,X,o,fine); railing(g,X-left(X)*o*.12,fine,'brownsteel') if o>0 else glassrail(g,X-left(X)*o*.12,fine)
        seats(g,fine); rear_walk(g,fine)
        I_=Polygon(np.r_[F,B[::-1]]).buffer(-1.6); G_=[(x,y) for x in np.arange(-26,34,9.) for y in np.arange(-30,42,9.) if I_.contains(Point(x,y))]+[tuple(I_.exterior.interpolate(k).coords[0]) for k in np.arange(0,I_.exterior.length,9.5)]; posts(g,G_,WATER-2.5,-.45,.42,10 if fine else 5)
        out.append(S)
    return out[0],out[1],[pt('mudae',*spine(np.array([.5]))[0][0],13.2)]
def lake_walk(path,w=5.4,bays=(),lamps=18.):
    """deck on round piers over the water. path: centre line with heights, bays: [metres along, side] of the half-round lookouts"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); C=smooth(np.asarray(path,float),1.6 if fine else 5.); N=left(C); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; off={1:np.full(len(C),w/2),-1:np.full(len(C),w/2)}
        for u,o in bays: k=np.abs(s-u)<5.; off[int(o)][k]+=3.*np.sqrt(1-((s[k]-u)/5.)**2)**.8
        A,B=C+N*off[1][:,None],C-N*off[-1][:,None]; uv=np.stack([np.stack([s,off[1]],1),np.stack([s,-off[-1]],1)],1); face(g,np.stack([A,B],1),'lakedeck',uv=uv,rnd=.5); face(g,np.stack([A,B],1)-UP*.5,'concrete',-UP)
        for E,o in((A,1),(B,-1)): skirt(g,E,o,fine); railing(g,E-left(E)*o*.12,fine)
        at_=lambda u:np.array([np.interp(u,s,C[:,k]) for k in range(3)]); nr=lambda u:(lambda v:v/np.linalg.norm(v))(np.array([np.interp(u,s,N[:,k]) for k in range(3)]))
        for u in np.arange(6.,s[-1]-3,12.):
            p,n=at_(u),nr(u); bar(g,p-UP*.72+n*w*.46,p-UP*.72-n*w*.46,.7,.5,'concrete')
            for o in(-1,1): q=p+n*o*w*.30; posts(g,[q],WATER-2.5,q[2]-.9,.36,10 if fine else 5)
        for i,u in enumerate(np.arange(8.,s[-1]-4,lamps)):
            p,n=at_(u),nr(u); o=1 if i%2 else -1; q=p+n*o*(w/2-.3); rod(g,q,q+UP*4.3,.055,'blackmetal',5); box(g,q+UP*4.36,(.34,.34,.14),0,I['blackmetal'],.5); box(g,q+UP*4.22,(.20,.20,.16),0,I['frostpanel'],.9)
        return S
    return make(False),make(True),[]
def water_garden(ring,kind='grass',rim=.5,seed=2):
    """planted raft moored on the lake: a low timber rim round grass and reeds, or round bare boards. z=0 is the water"""
    q=Polygon(ring).buffer(0); q=q.buffer(-.5).buffer(.5)
    def make(fine):
        S=H.Scene(); g=S.g('b'); V=np.array(q.exterior.coords)[:-1]; V=V if area(V)>0 else V[::-1]; U=np.array(q.buffer(-.55).exterior.coords)[:-1]; U=U if area(U)>0 else U[::-1]; prism(g,V,-.6,.42,'walkwood','brownsteel'); prism(g,U,.2,.46 if kind=='grass' else .50,'walkwood','lawn' if kind=='grass' else 'lakedeck')
        if kind=='grass':
            r=np.random.default_rng(seed); k=q.buffer(-1.); x0,y0,x1,y1=k.bounds; P=[p for p in r.uniform((x0,y0),(x1,y1),(int(k.area*(1.1 if fine else .45)),2)) if k.contains(Point(p))]
            for v in range(3):
                m=M(); e=np.random.default_rng(50+v)
                for _ in range(16): a=e.uniform(0,6.28); d=np.array([np.cos(a),np.sin(a),0]); b=d*e.uniform(0,.30); h=e.uniform(.35,.85); m.add(np.array([b-np.cross(d,UP)*.03,b+np.cross(d,UP)*.03,b+d*h*.28+UP*h]),[[0,1,2],[2,1,0]],None,I['frond' if v==1 else 'reed'],float(e.uniform(.2,.9)))
                S.lib[f'sedge{v}']=('m',m); S.put(f'sedge{v}',[T((*p,.44),rz=float(i),s=float((.7+.6*((i*7)%5)/5)*(1. if fine else 1.35))) for i,p in enumerate(P) if i%3==v])
        return S
    return make(False),make(True),[]
def little_pebble(turn_=50.,l=8.4,w=5.6,h=4.6):
    """small egg of the same glass at the end of a crooked jetty. z=0 is the deck, drawn round the middle of the egg"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); a=np.radians(turn_); R_=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); nz,na=(7,20) if fine else (4,10); K=[]
        for i in range(nz+1):
            f=i/nz*.985; z=h*np.sin(f*np.pi/2); r=np.cos(f*np.pi/2)**.8; t=(np.arange(na)+.5*(i%2))/na*2*np.pi; K.append(np.c_[(np.c_[np.cos(t)*l*r,np.sin(t)*w*r])@R_.T,np.full(na,z)])
        r=np.random.default_rng(3)
        for i in range(nz):
            for j in range(na):
                k=(j+1)%na; a_,b_,c_,d_=K[i][j],K[i][k],K[i+1][j],K[i+1][k]
                for f in(((a_,b_,c_),(b_,d_,c_)) if i%2==0 else ((a_,b_,d_),(a_,d_,c_))): g.add(np.array(f),[[0,1,2]],[np.eye(3)[:,:2]],I['pebbleglass'],float(r.uniform(.1,.9))); g.add(np.array(f)[::-1],[[0,1,2]],[np.eye(3)[::-1,:2]],I['pebbledark'],.5)
        t=np.linspace(0,2*np.pi,37)[:-1]; D_=np.c_[np.cos(t)*(l+1.3),np.sin(t)*(w+1.5)]@R_.T; deckfill(g,D_,.02); E=np.c_[np.r_[D_,D_[:1]],np.zeros(37)]; skirt(g,E,-1,fine,.7); railing(g,(E*[.985,.985,1])[4:33],fine)
        J=np.array([(-8.5,-5.6,0),(-15.,-14.,0),(-27.,-10.6,.1)]); N=left(J); A,B=J+N*1.1,J-N*1.1; face(g,np.stack([A,B],1),'lakedeck'); face(g,np.stack([A,B],1)-UP*.35,'concrete',-UP); [railing(g,X,fine) for X in(A,B)]; [skirt(g,X,o,fine,.55) for X,o in((A,1),(B,-1))]
        posts(g,[*(D_[::6]*.8),*J[:,:2]],-3.5,-.3,.22,8); return S
    return make(False),make(True),[]
def sunshades(spots,mat='azurecloth',r=2.3,h=2.5):
    """large square-cut parasols on a bent pole at the side"""
    def make(fine):
        S=H.Scene(); m=M(); n=8; a=np.arange(n)/n*2*np.pi+.39; E=np.c_[np.cos(a)*r,np.sin(a)*r,np.full(n,h)]; top=np.array([0,0,h+.95]); mid=E*[.5,.5,0]+UP*(h+.58)
        for i in range(n):
            j=(i+1)%n; m.add(np.array([E[i],E[j],mid[j],mid[i],top]),[[0,1,2,3],[3,2,4],[3,2,1,0],[4,2,3]],None,I[mat],.35+.3*(i%2)); m.add(np.array([E[i],E[j],E[j]-UP*.20,E[i]-UP*.20]),[[3,2,1,0],[0,1,2,3]],None,I[mat],.3)
        if fine:
            p=[np.array(v,float) for v in((2.1,0,0),(2.1,0,2.5),(1.75,0,3.5),(1.,0,3.95),(.1,0,3.85),(0,0,3.45))]; [rod(m,x,y,.055,'zincsteel',5) for x,y in zip(p[:-1],p[1:])]; box(m,(2.1,0,.08),(.9,.9,.16),0,I['concrete'],.5)
        else: box(m,(2.1,0,1.5),(.1,.1,3.),0,I['zincsteel'],.5)
        S.lib['shade']=('m',m); S.put('shade',[T((x,y,z),rz=np.radians(t)) for x,y,z,t in spots]); return S
    return make(False),make(True),[]
def marquees(spots,l=18.,d=6.,n=3):
    """rows of white canvas tents, each bay drawn up to a peak. at: [x, y, z, turn]"""
    def make(fine):
        S=H.Scene(); m=M(); b=l/n; k=6 if fine else 2
        for i in range(n):
            x0=-l/2+i*b; u=np.linspace(0,1,2*k+1); X,Y=np.meshgrid(x0+u*b,-d/2+u*d,indexing='ij'); q=np.maximum(np.abs(2*u[:,None]-1),np.abs(2*u[None,:]-1)); Z=2.5+1.9*(1-q)**1.55; P=np.stack([X,Y,Z],2); face(m,P,'canvas',smooth=True,rnd=.6); face(m,P-UP*.03,'canvas',-UP,smooth=True,rnd=.4)
            for y,s_ in((-d/2,-1.),(d/2,1.)): face(m,np.array([[(x0,y,2.5),(x0+b,y,2.5)],[(x0,y,2.18),(x0+b,y,2.18)]]),'canvas',(0,s_,0)); face(m,np.array([[(x0,y,2.5),(x0+b,y,2.5)],[(x0,y,2.18),(x0+b,y,2.18)]]),'canvas',(0,-s_,0))
        for x in np.linspace(-l/2,l/2,n+1):
            for y in(-d/2,d/2): box(m,(x,y,1.25),(.08,.08,2.5),0,I['zincwhite'],.5)
        for x,s_ in((-l/2,-1.),(l/2,1.)): V=np.array([(x,-d/2,2.5),(x,d/2,2.5),(x,d/2,2.18),(x,-d/2,2.18)]); m.add(V,[[0,1,2,3],[3,2,1,0]],None,I['canvas'],.5)
        S.lib['tent']=('m',m); S.put('tent',[T((x,y,z),rz=np.radians(t)) for x,y,z,t in spots]); return S
    return make(False),make(True),[]
BW=59.4; BT=(41.1,40.5,5.3); BB=(46.6,45.8,1.2)   # the library: depth, how far its roof and its foot reach to the south and to the north on the lake side, and how much further north on the other side
def reach(B_,Y): return B_[0],B_[1]+B_[2]*(np.asarray(Y,float)/BW+.5)
def _sag(X,E,zs,zn,x0,z0,ps,pn): X=np.asarray(X,float); d=np.abs(X-x0); return z0+np.where(X<x0,(zs-z0)*(d/(x0+E[0]))**ps,(zn-z0)*(d/(E[1]-x0))**pn)
def book_top(X,Y): v=(np.asarray(Y,float)/BW+.5); E=reach(BT,Y); return (1-v)*_sag(X,E,23.35,18.95,4.8,12.74,2.23,1.83)+v*_sag(X,E,25.2,30.,0.,13.2,1.94,1.94)
def book_foot(X,Y): v=(np.asarray(Y,float)/BW+.5); X=np.asarray(X,float); E=reach(BB,Y); return (1-v)*_sag(X,E,12.42,5.75,6.4,1.08,2.48,2.03)+v*_sag(X,E,12.45,13.5,0.,1.,2.19,2.19)-3.6*v*(1-v)*np.clip(-X/46.6,0,1)**2
def open_book():
    """library shaped like an opened book lying face up: two curved sheets of pale stone, folded together at both ends, where the foot stands out further than the roof. The roof corners have a height each, so the sheets are twisted. Long side along X, the lake side is -Y, z=0 the forecourt.
    Corner heights, the fold and everything in front of the building are read from two photographs with the camera solved from the building's outline."""
    def make(fine):
        S=H.Scene(); g=S.g('b'); h=BW/2; n=44 if fine else 14; u=np.unique(np.r_[np.linspace(-1,1,n+1),[-20/41.1,12/40.9]]); fx=lambda R,Y:(lambda e:np.where(u<0,u*e[0],u*e[1]))(reach(R,Y)); XT,XB=(lambda Y:fx(BT,Y)),(lambda Y:fx(BB,Y)); xt=XT(0.); ys=np.array([-h,-11.,11.,h]) if not fine else np.array([-h,-20,-11,0,11,20,h]); ins=3.6; band=1.15
        top=np.stack([np.c_[XT(y),np.full(len(u),y),book_top(XT(y),y)] for y in ys],1); foot=np.stack([np.c_[XB(y),np.full(len(u),y),book_foot(XB(y),y)] for y in ys],1)
        for j in range(len(ys)-1):   # the roof with an open court in the middle, and the underside
            hole=(ys[j]>=-11)&(ys[j+1]<=11); k0,k1=[int(np.abs(xt-v).argmin()) for v in(-20,12)]
            for a,b in (((0,k0),(k1,len(u)-1)) if hole else ((0,len(u)-1),)): face(g,top[a:b+1,j:j+2],'palegranite',UP,smooth=True)
            face(g,foot[:,j:j+2],'wallwhite',-UP,smooth=True)
        zc=12.6; prism(g,[(-20,-11),(12,-11),(12,11),(-20,11)],zc-.3,zc,'lawn','lawn'); prism(g,[(-20,-11),(-6,-11),(-6,11),(-20,11)],zc-.1,zc+.06,'greypaver','greypaver'); prism(g,[(-6,-11),(12,-11),(12,-3),(-6,-3)],zc-.1,zc+.05,'greydeck','greydeck')
        for p,q,to in(((-20,-11),(-20,11),(1,0,0)),((12,-11),(12,11),(-1,0,0)),((-20,-11),(12,-11),(0,1,0)),((-20,11),(12,11),(0,-1,0))): Q=np.linspace(p,q,9); face(g,np.stack([np.c_[Q,book_top(Q[:,0],Q[:,1])],np.c_[Q,0*Q[:,0]+zc]],1),'curtainglass',to,uv=np.stack([np.c_[np.linspace(0,np.hypot(*np.subtract(q,p)),9),book_top(Q[:,0],Q[:,1])],np.c_[np.linspace(0,np.hypot(*np.subtract(q,p)),9),0*Q[:,0]+zc]],1))
        for s in(-1,1):   # a long side: stone edge, deep reveal, glass
            y,yi=s*h,s*(h-ins); to=(0,s,0); E=lambda Y:(np.c_[XT(Y),0*u+Y,book_top(XT(Y),Y)],np.c_[XB(Y),0*u+Y,book_foot(XB(Y),Y)])
            def rim(Y): A,B=E(Y); d=B-A; d/=np.linalg.norm(d,axis=1)[:,None]; slope=np.abs(np.gradient(A[:,2])/np.gradient(A[:,0])); w=band*np.sqrt(1+np.minimum(slope,1.)**2)[:,None]; a=A+d*w; b=B-d*w; e=np.clip((1-np.abs(u))*9,0,1)[:,None]; return A,B,a,b
            A,B,a,b=rim(y); A2,B2,a2,b2=rim(yi); inx=lambda P,k:np.r_[P[:1]+np.array([[k,0,0]]),P[1:-1],P[-1:]-np.array([[k,0,0]])]; a,a2,b,b2=[inx(P,1.45) for P in(a,a2,b,b2)]
            face(g,np.stack([A,a],1),'palegranite',to); face(g,np.stack([b,B],1),'palegranite',to); face(g,np.stack([a,a2],1),'wallwhite',-UP,smooth=True); face(g,np.stack([b,b2],1),'palegranite',UP,smooth=True)
            for e,q in((0,1.),(-1,-1.)): face(g,np.stack([np.stack([A[e],B[e]]),np.stack([a[e],b[e]])],1),'palegranite',to); face(g,np.stack([np.stack([a[e],b[e]]),np.stack([a2[e],b2[e]])],1),'palegranite',(q,0,0))
            hh=np.linalg.norm(a2-b2,axis=1); k=np.r_[0,np.cumsum(np.linalg.norm(np.diff((a2+b2)/2,axis=0),axis=1))]; face(g,np.stack([a2,b2],1),'bookglass',to,uv=np.stack([np.stack([k,hh],1),np.stack([k,0*k],1)],1))
            def edge(x):   # top and foot of the glass over one place of the long axis; the slanting ends cut it short
                hi=np.interp(x,a2[:,0],a2[:,2]); lo=np.interp(x,b2[:,0],b2[:,2])
                for e in(0,-1):
                    x0,z0,x1,z1=a2[e,0],a2[e,2],b2[e,0],b2[e,2]
                    if (x<x0 if e==0 else x>x0): hi=z0+(z1-z0)*(x-x0)/(x1-x0)
                return lo,hi
            X=np.arange(-43.4,43.5,1.07)
            if fine:
                r=np.random.default_rng(5+s)
                for i,x in enumerate(X):
                    lo,hi=edge(x)
                    if hi-lo<.5: continue
                    box(g,(x,yi+s*.16,(lo+hi)/2),(.08,.24,hi-lo),0,I['satinsteel'],.6)
                    if i+1<len(X):
                        l2,h2=edge(X[i+1]); z=max(lo,l2)+r.uniform(.6,2.8)
                        while z<min(hi,h2)-.3: box(g,(x+.535,yi+s*.05,z),(1.0,.10,.05),0,I['postdark'],.5); z+=r.choice([2.3,2.9,3.4]); r.random()<.10 and z<min(hi,h2)-.3 and box(g,(x+.535,yi+s*.05,z-2.),(1.0,.10,.05),0,I['postdark'],.5)
            else:
                for x in X[::3]:
                    lo,hi=edge(x); hi-lo>.5 and box(g,(x,yi+s*.16,(lo+hi)/2),(.14,.34,hi-lo),0,I['satinsteel'],.6)
            if s<0:
                for x,z,w_,h_ in((-32.1,14.6,1.1,.7),(-27.4,14.8,1.,.5),(-36.7,11.6,.8,.6),(-33.5,11.1,1.,.6),(-34.5,10.1,.8,.8),(-28.9,10.7,1.,1.1),(-28.5,9.4,1.,.8),(-34.9,8.7,1.,1.7),(-32.1,9.4,1.,1.4),(-29.2,9.,1.,1.1),(-26.6,10.2,1.1,.7),(-22.6,12.1,1.,.6),(-23.7,9.3,1.1,1.8),(-21.2,9.8,1.1,1.8),(-19.7,8.5,.8,1.1),(-18.7,8.6,1.,.7),(-13.8,10.2,.8,.5),(-16.,12.8,.8,.5),(-7.8,9.5,1.,1.4),(-2.8,9.8,.8,.7)): box(g,(x,yi+s*.05,z),(w_,.10,h_),0,I['smokeglass'],.5)
        V=lambda s_,Y,f:(lambda a_,b_:a_+(b_-a_)*f)(*[np.array([s_*reach(R,Y)[int(s_>0)],Y,float(q(s_*reach(R,Y)[int(s_>0)],Y))]) for R,q in((BT,book_top),(BB,book_foot))])
        for s in(-1,1):   # the folded ends lean outwards to their foot
            Y=np.linspace(-h,h,7); P=np.stack([[V(s,y,f) for f in(0,1)] for y in Y]); face(g,P,'palegranite',(s,0,.3),smooth=True)
            for y,f,w_,h_,lv in(((-18.7,.66,3.1,1.3,1),(-9.2,.6,.5,1.3,0),(-4.4,.55,3.6,1.3,0),(4.8,.5,4.8,1.3,1),(-19.3,.9,3.6,1.3,0),(-13.4,.92,3.8,1.5,1),(-7.,.85,3.2,1.5,1),(.9,.85,4.6,1.5,1),(-25.3,.45,1.1,1.2,0)) if s<0 else ((-19.,.52,6.8,2.1,1),(-10.5,.5,1.4,1.1,0),(-5.5,.52,2.9,1.7,0))):
                c=V(s,y,f); d=V(s,y,1.)-V(s,y,0.); d/=np.linalg.norm(d); t_=V(s,y+1,f)-V(s,y-1,f); t_/=np.linalg.norm(t_); nn=np.cross(t_,d); nn*=np.sign(nn[0]*s); W=frame(c,t_,-d,np.cross(t_,-d)); o=np.sign(np.cross(t_,-d)@nn)
                box(g,(0,0,o*.02),(w_,h_,.08),0,I['smokeglass'],.5,T=W); fine and [box(g,(0,z_,o*.05),(w_,.07,.10),0,I['satinsteel'],.5,T=W) for z_ in (np.arange(-h_/2+.15,h_/2,.26) if lv else ())]; fine and [box(g,(0,z_*h_/2,o*.04),(w_+.16,.09,.14),0,I['wallwhite'],.5,T=W) for z_ in(-1,1)]
        def wall(p,q,mat,up=None,lo=0.,m=10):   # a wall from the ground to the underside of the building
            Q=np.linspace(p,q,m+1); z=np.array([float(book_foot(*c)) for c in Q])+.12; z=np.minimum(z,up) if up else z; d=np.subtract(q,p); L=np.linalg.norm(d); N=(d[1]/L,-d[0]/L,0); k=np.linspace(0,L,m+1); face(g,np.stack([np.c_[Q,z],np.c_[Q,0*z+lo]],1),mat,N,uv=np.stack([np.c_[k,z],np.c_[k,0*k]],1)); return N
        # stone rooms below the raised south end, with their windows
        wall((-39.1,17.),(-39.1,-20.6),'creamstone'); wall((-39.1,-20.6),(-12,-20.6),'creamstone'); wall((-12,20.),(-39.1,17.),'creamstone')
        for z in(np.arange(.95,9.5,.95) if fine else ()):   # joints of the stone courses
            Y=[y for y in np.linspace(-20.6,17,20) if float(book_foot(-39.1,y))>z]; X=[x for x in np.linspace(-39.1,-14,14) if float(book_foot(x,-20.6))>z]; Y and box(g,(-39.1,(Y[0]+Y[-1])/2,z),(.02,Y[-1]-Y[0],.022),0,I['pavecast'],.5); len(X)>1 and box(g,((X[0]+X[-1])/2,-20.6,z),(X[-1]-X[0],.02,.022),0,I['pavecast'],.5)
        for y,z,w_,h_ in((-.6,8.5,4.6,1.7),(-9.2,8.7,5.4,1.9),(5.6,8.2,.8,1.7),(-5.9,6.1,.9,1.7),(-15.,6.0,2.1,1.9),(-18.5,4.6,1.5,1.5),(-11.2,4.5,1.7,1.6),(-.9,4.3,5.,2.),(6.4,4.2,3.2,1.9),(-2.1,2.3,1.,1.7),(-6.,2.2,1.5,1.2),(9.6,2.2,1.2,1.7)): box(g,(-39.14,y,z),(.12,w_,h_),0,I['smokeglass'],.5); fine and [box(g,(-39.2,y+e*w_/2,z),(.10,.07,h_),0,I['blackmetal'],.5) for e in(-1,0,1)]
        face(g,np.array([[(x,y,float(book_foot(x,y))-.10) for y in np.linspace(-12,10.5,10)] for x in np.linspace(-43.3,-39.2,5)]),'blackmetal',-UP)
        for x,y,a_,b_ in((-44.3,-22.7,.7,2.),(-41.5,-25.,2.2,.6),(-40.3,-18.8,1.2,.9)): z=float(book_foot(x,y)); face(g,np.array([[(x+i*a_/2,y+j*b_/2,float(book_foot(x+i*a_/2,y+j*b_/2))-.05) for j in(-1,1)] for i in(-1,1)]),'satinsteel',-UP)
        for x in(-39.,-33.4,-27.8): posts(g,[(x,-27.8)],0,float(book_foot(x,-27.8))+.2,.46,16 if fine else 8,'satinsteel')
        # halls of glass: towards the lake, and the entrance at the north-west
        wall((-31,-20.5),(-12,-23.),'curtainglass',m=14); wall((-12,-23.),(33,-23.),'curtainglass',m=18); wall((33,-23),(33,21.),'curtainglass',m=10); wall((33,21.),(4,21.),'curtainglass',m=18); wall((4,21.),(-12,20.),'curtainglass',m=8)
        for x,m_ in((-23.,'orangered'),(-21.4,'yellow'),(-19.8,'turfcrag')): fine and box(g,(x,-21.75,1.25),(1.45,.10,2.4),.0,I[m_],.5)
        z_=float(book_foot(20,21)); box(g,(19.,21.6,1.45),(10.5,1.3,2.9),.03,I['wallwhite'],.5); box(g,(19.,22.28,1.3),(9.9,.06,2.5),0,I['curtainglass'],.5); fine and [box(g,(x,22.33,1.3),(.10,.08,2.5),0,I['wallwhite'],.5) for x in np.arange(14.05,24.1,1.65)]
        # on the roof: the long glazed storey on the lake side, two blocks under solar panels and their stair heads
        zt=21.4; gy,gx0,gx1=-21.,-25.7,30.8; f0=lambda x,y:float(book_top(x,y))-.3; X=np.linspace(gx0,gx1,26); k=X-gx0
        for y,to in((gy,(0,-1,0)),(-11.2,(0,1,0))): face(g,np.stack([np.c_[X,0*X+y,0*X+zt],np.c_[X,0*X+y,np.minimum([f0(x,y) for x in X],zt-.05)]],1),'aquaglass',to,uv=np.stack([np.c_[k,0*k+8],np.c_[k,0*k]],1))
        face(g,np.array([[(gx1,gy,zt),(gx1,-11.2,zt)],[(gx1,gy,f0(gx1,gy)),(gx1,-11.2,f0(gx1,-11.2))]]),'aquaglass',(1,0,0)); prism(g,[(gx0,gy-.1),(gx1+.1,gy-.1),(gx1+.1,-11.1),(gx0,-11.1)],zt,zt+.3,'satinsteel','greypaver')
        for x in np.arange(gx0+.8,gx1,1.35 if fine else 5.4): z=f0(x,gy); z<zt-.3 and box(g,(x,gy-.07,(z+zt)/2),(.09,.14,zt-z),0,I['satinsteel'],.5)
        for z in((zt-2.4,zt-4.6,zt-6.8) if fine else ()): J=[x for x in X if f0(x,gy)<z]; J and box(g,((J[0]+J[-1])/2,gy-.06,z),(J[-1]-J[0],.10,.08),0,I['satinsteel'],.5)
        for x,l_ in(((-4.5,4.),(10.5,19.)) if fine else ()): box(g,(x,gy-.05,zt-3.4),(l_,.10,1.7),0,I['smokeglass'],.5)
        for x0,x1,y0,y1,z in((13.8,30.,1.6,18.4,20.6),(-44.,-22.6,-8.,10.8,0.)):
            z=z or 22.; x0=max(x0,-39.5); zz=min(f0(a_,b_) for a_ in(x0,x1) for b_ in(y0,y1)); prism(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],zz,z,'wallwhite','greypaver')
            m_=5; L_=(x1-x0-1.6)/m_
            for i in range(m_): c=x0+.8+(i+.5)*L_; box(g,(c,(y0+y1)/2,z+.55),(L_*.72,y1-y0-1.6,.08),0,I['jetgrey'],.5,T=T((0,0,0))); fine and [box(g,(c,y0+1.2+j*(y1-y0-2.4)/4,z+.26),(.10,.10,.52),0,I['satinsteel'],.5) for j in range(5)]
        box(g,(22.,-3.5,20.),(7.4,9.,3.6),0,I['wallwhite'],.5); box(g,(-27.9,-15.,18.9),(4.4,11.6,4.2),0,I['creamstone'],.5)
        # forecourt at the south-east corner, seen in the photograph: frosted glass room, timber seat on a yard of pebbles, kerbs, stairs to the upper terrace
        x0,x1,y0,y1,zt=-42.7,-31.8,-34.3,-25.7,4.05; prism(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],0,zt,'frostpanel','greypaver'); prism(g,[(x0-.08,y0-.08),(x1+.08,y0-.08),(x1+.08,y1),(x0-.08,y1)],zt-.05,zt+.18,'satinsteel','greypaver')
        for x in np.linspace(x0,x1,12 if fine else 5): box(g,(x,y0-.02,zt/2),(.055,.08,zt),0,I['blackmetal'],.5)
        for y in np.linspace(y0,y1,10 if fine else 4): box(g,(x0-.02,y,zt/2),(.08,.055,zt),0,I['blackmetal'],.5)
        for z in(.25,1.95): box(g,((x0+x1)/2,y0-.05,z),(x1-x0,.11,.05),0,I['blackmetal'],.5); box(g,(x0-.05,(y0+y1)/2,z),(.11,y1-y0,.05),0,I['blackmetal'],.5)
        fine and [box(g,(x,y0-.06,.85),(.8,.10,1.1),0,I['smokeglass'],.5) for x in(-40.2,-37.3,-34.4)]; fine and box(g,(-40.,-30.,zt+.6),(1.5,1.,.9),.03,I['wallwhite'],.5)
        pave=[(-62,-30),(-49,-30),(-49,-24),(-24,-24),(-24,-37),(-30,-42),(-31,-53),(-62,-60)]; prism(g,pave,-.5,.05,'plazastone','plazastone')
        for i in range(7): y=-33.5-i*3.9; prism(g,[(-61.5,y+1.6),(-50.5,y-.2),(-50.5,y-.95),(-61.5,y+.85)],0,.062,'umberboard','maroon')
        prism(g,[(-49,-47.2),(-31,-44),(-31.2,-53),(-52,-57)],0,.064,'umberboard','maroon'); [prism(g,[(a_,b_),(a_+4.2,b_+.9),(a_+4.,b_+2.3),(a_-.2,b_+1.4)],0,.072,'pavewash','pavewash') for a_,b_ in((-42.,-50.5),(-36.6,-48.9),(-45.,-54.))]
        yard=np.array([(-48.1,-33.),(-49.6,-45.4),(-44.,-46.1),(-43.9,-44.6),(-40.6,-44.9),(-39.4,-41.6),(-37.8,-36.2),(-44.6,-35.)]); prism(g,yard,0,.16,'greygravel','greygravel')
        def kerb(P,w=.42,z=.36):
            for p,q in zip(P[:-1],P[1:]): p,q=np.array((*p,z/2)),np.array((*q,z/2)); d=(q-p)/np.linalg.norm(q-p); bar(g,p-d*w*.5,q+d*w*.5,w,z,'darkgranite'); fine and bar(g,p-d*w*.5+UP*(z/2+.02),q+d*w*.5+UP*(z/2+.02),w+.05,.05,'plazastone')
        kerb(np.r_[yard,yard[:1]]); kerb([(-43.9,-44.6),(-38.6,-46.6),(-36.6,-43.4),(-33.6,-44.6)],.5,.45); kerb([(-40.6,-44.9),(-36.8,-41.2),(-33.,-42.2)],.5,.42); fine and [box(g,(a_,b_,.45),(.22,.22,.75),.02,I['darkgranite'],.5) for a_,b_ in((-48.2,-33.2),(-48.9,-38.6),(-49.7,-45.5))]
        for x,y,l_,w_,z in((-39.4,-48.1,5.2,1.3,.55),(-36.2,-46.9,4.,1.2,.5),(-32.5,-47.6,5.,2.2,.6),(-31.5,-40.5,4.,2.4,.5)): W=T((x,y,0),rz=.18); box(g,(0,0,z/2),(l_,w_,z),0,I['darkgranite'],.5,T=W); box(g,(0,0,z+.02),(l_-.3,w_-.3,.08),0,I['bamboolitter' if 'bamboolitter' in I else 'duff'],.5,T=W)
        box(g,(-36.8,-35.9,.55),(4.6,.45,1.1),.02,I['concrete'],.5); W=T((-43.,-37.3,0),rz=-.42); w_,d_,z_=3.9,1.7,2.55; prism(g,[tuple((W@np.array([a_,b_,0,1]))[:2]) for a_,b_ in((-2.5,-1.3),(2.5,-1.3),(2.5,1.3),(-2.5,1.3))],0,.42,'darkgranite','plazastone')
        for e in((-1,1) if fine else (0,)):   # two bent timber frames tied by slats
            r_=.38; loop=[(-w_/2,.45),(-w_/2,z_-r_),(-w_/2+.11,z_-.11),(-w_/2+r_,z_),(w_/2-r_,z_),(w_/2-.11,z_-.11),(w_/2,z_-r_),(w_/2,.45)]; P=[np.array((a_,e*d_/2,b_)) for a_,b_ in loop]; w3=.30 if fine else d_
            for p,q in zip(P,P[1:]+P[:1]): p_,q_=[(W@np.r_[v,1])[:3] for v in(p,q)]; bar(g,p_,q_,w3,.20,'pine',up=W[:3,:3]@np.array([0,0,1.]) if abs(p[2]-q[2])<.05 else W[:3,:3]@np.array([1.,0,0]))
        if fine: [box(g,(0,y,z_-.02),(w_-.5,.06,.05),0,I['brownsteel'],.5,T=W) for y in np.linspace(-.65,.65,8)]; [box(g,(e*(w_/2-.05),y,1.3),(.06,.10,1.5),0,I['pine'],.5,T=W) for e in(-1,1) for y in np.linspace(-.6,.6,6)]; [box(g,(e*1.15,0,.86),(1.3,d_-.2,.07),0,I['pine'],.5,T=W) for e in(-1,1)]; box(g,(0,0,z_+.07),(w_-.9,d_-.2,.03),0,I['smokeglass'],.5,T=W)
        # stairs: the steps run slantwise to the rail
        d=np.array([-.857,.515])*9.6; n_,rise,go=12,.265,.5; F=np.array([-48.9,-33.])
        for i in range(n_ if fine else 4):
            m_=1 if fine else 3; o=F+np.array([0,i*go*m_]); z=(i+1)*rise*m_; prism(g,[tuple(o),tuple(o+[0,go*m_+.02]),tuple(o+d+[0,go*m_+.02]),tuple(o+d)],0,z,'umberboard','brownsteel'); fine and bar(g,np.r_[o+[0,.04],z+.01],np.r_[o+d+[0,.04],z+.01],.06,.03,'satinsteel')
        Zl=n_*rise; o=F+np.array([0,n_*go]); land_=[tuple(o),(o[0],-6.),(-58.5,-6.),tuple(o+d)]; prism(g,land_,0,Zl,'concrete','greypaver')
        E=np.array([(*F,0.),(*(F+[0,n_*go]),Zl),(o[0],-6.,Zl)]); railing(g,E+np.array([.1,0,0]),fine,'postdark',bars=(.25,.45,.65,.85)); railing(g,np.array([(o[0],-6.,Zl),(-58.5,-6.,Zl),(*(o+d),Zl)]),fine,'postdark')
        for a_,b_ in((-49.6,-26.),(-49.6,-17.)): rod(g,np.array([a_,b_,Zl]),np.array([a_,b_,Zl+3.4]),.04,'satinsteel',6); box(g,(a_+.4,b_,Zl+3.4),(.9,.12,.07),0,I['satinsteel'],.5)
        rod(g,np.array([-47.9,-32.2,0]),np.array([-47.9,-32.2,2.5]),.05,'satinsteel',6); lathe(g,[(0,2.5),(.13,2.56),(.15,2.72),(.09,2.86),(0,2.9)],8 if fine else 5,I['wallwhite'],c=(-47.9,-32.2,0))
        # the long louvred shelter that leads to it
        u_=np.array([-.088,-.996]); v_=np.array([-.996,.088]); O=np.array([-53.95,-36.6]); W=frame((*O,0),(*u_,0),(*v_,0),UP); L_,B_=48.,6.4; [box(g,(L_/2,y,4.45),(L_,.22,.42),0,I['postdark'],.5,T=W) for y in(0,B_)]; [box(g,(x,B_/2,4.45),(.18,B_,.30),0,I['postdark'],.5,T=W) for x in np.linspace(0,L_,13 if fine else 5)]; box(g,(L_/2,B_/2,4.62),(L_,B_,.05),0,I['postdark'],.5,T=W)
        for x in np.linspace(2,L_-2,8): [box(g,(x,y,2.2),(.20,.20,4.4),0,I['postdark'],.5,T=W) for y in(.9,B_-.9)]
        return S
    return make(False),make(True),[]
def play_yard():
    """things that stand on the rubber floor of the play ground: two spraying posts, a timber bridge with a mast of flags, arches and a dark pergola. z=0 the floor"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); k=10 if fine else 5
        for x,y,h_,c in((15.,-9.5,4.6,'skypaint'),(2.,-16.5,4.9,'yellow')):
            rod(g,np.array([x,y,0]),np.array([x,y,h_]),.16,'wallwhite',k); [rod(g,np.array([x,y,h_-.35-.5*i]),np.array([x+1.5*np.cos(a),y+1.5*np.sin(a),h_-.05-.5*i]),.07,c if i%2 else 'wallwhite',5) for i,a in enumerate((.3,2.4,4.5))]; lathe(g,[(.42,h_-.05),(.30,h_+.2),(0,h_+.28)],k,I[c],c=(x,y,0))
        a=np.radians(-38); W=T((-3.,1.,0),rz=a); box(g,(0,0,1.15),(9.,1.7,.16),0,I['skysteel'],.5,T=W)
        for s in(-1,1):
            box(g,(0,s*.85,2.05),(9.,.10,.12),0,I['skysteel'],.5,T=W); [box(g,(x,s*.85,1.0),(.14,.14,2.1),0,I['skysteel'],.5,T=W) for x in np.linspace(-4.4,4.4,5)]; fine and [box(g,(x,s*.85,1.6),(.07,.06,.8),0,I['ruststeel'],.5,T=W) for x in np.linspace(-4.,4.,19)]
        box(g,(-4.9,0,1.9),(1.9,1.9,.14),0,I['skysteel'],.5,T=W); [box(g,(-4.9+i*.85,j*.85,1.6),(.14,.14,3.2),0,I['ruststeel'],.5,T=W) for i in(-1,1) for j in(-1,1)]; [lathe(g,[(.28,0),(0,.75)],6,I[m],c=(W@np.array([-4.9+i*.85,j*.85,3.2,1]))[:3]) for i,j,m in((-1,-1,'orangered'),(1,-1,'yellow'),(1,1,'skypaint'),(-1,1,'orangered'))]
        for x,y,a_ in((9.5,-14.,.4),(-16.,-6.,1.3),(-21.,-9.,2.2)):   # hoops
            P=[np.array([x+1.5*np.cos(t)*np.cos(a_),y+1.5*np.cos(t)*np.sin(a_),2.5*np.sin(t)]) for t in np.linspace(0,np.pi,k+1)]; [rod(g,p,q,.09,'wallwhite',5) for p,q in zip(P,P[1:])]
        W=T((7.,27.,0),rz=-.3); [box(g,(x,y,1.35),(.18,.18,2.7),0,I['postdark'],.5,T=W) for x in(-2.6,2.6) for y in(-1.6,1.6)]; box(g,(0,0,2.75),(6.2,4.,.14),0,I['postdark'],.5,T=W); box(g,(0,0,.45),(4.4,.6,.12),0,I['ruststeel'],.5,T=W)
        return S
    return make(False),make(True),[]
def flag_mast():
    """tall pole with a hanging flag"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); k=8 if fine else 4; m=M(); lathe(m,[(.11,0),(.05,13.)],k,I['satinsteel']); g.merge(m,T((0,0,0))); lathe(g,[(0,13.25),(.10,13.1),(0,12.95)],k,I['warmbronze'])
        P=np.array([[(.06+.5*a+.05*np.sin(b*5),.10*np.sin(a*7+b*2),12.6-b*2.1-a*.9) for b in np.linspace(0,1,6)] for a in np.linspace(0,1,5)]); face(g,P,'wallwhite',(0,1,0)); face(g,P,'wallwhite',(0,-1,0)); return S
    return make(False),make(True),[]
def glass_casket(ring,base,turn_=-21.,side=37.,h=25.,up=6.2,seed=3):
    """record office: a glass box that widens upwards over a low curved building with turf on its roof. ring: outlines of the low parts, base: middle of the box"""
    def make(fine):
        S=H.Scene(); g=S.g('b')
        for q in ring:
            P=Polygon(q).buffer(0).simplify(.4); V=np.array(P.exterior.coords)[:-1]; V=V if area(V)>0 else V[::-1]; prism(g,V,-3.,up,'stonepanel','lawn'); o=np.array(P.buffer(.7,join_style=2).exterior.coords); o=o if area(o[:-1])>0 else o[::-1]; i_=np.array(P.buffer(-1.3,join_style=2).exterior.coords)
            R_=P.buffer(.7,join_style=2).difference(P.buffer(-1.3,join_style=2)); deckfill(g,R_,up+.55,'wallwhite',0.,.9,'wallwhite'); E=np.c_[o,np.full(len(o),up+.55)]; face(g,np.stack([E,E-UP*.9],1),'wallwhite',-left(E)[:-1,None]); E=np.c_[i_,np.full(len(i_),up+.55)]; face(g,np.stack([E,E-UP*.6],1),'wallwhite',left(E)[:-1,None]*(1 if area(i_[:-1])>0 else -1))
            if fine:   # upright glass and fins all along the wall
                E=np.array(P.buffer(.06).exterior.coords); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; n=int(s[-1]/2.2); X=np.c_[np.interp(np.linspace(0,s[-1],n+1),s,E[:,0]),np.interp(np.linspace(0,s[-1],n+1),s,E[:,1])]; X=X if area(X[:-1])>0 else X[::-1]; L_=np.linspace(0,s[-1],n+1); face(g,np.stack([np.c_[X,np.full(n+1,up-.35)],np.c_[X,np.full(n+1,1.)]],1),'curtainglass',-left(np.c_[X,X[:,0]])[:-1,None],uv=np.stack([np.stack([L_,0*L_+up],1),np.stack([L_,0*L_],1)],1)); [box(g,(0,0,0),(.45,.12,up),0,I['wallwhite'],.5,T=frame((x-nn[0]*.2,y-nn[1]*.2,up/2-.1),(nn[0],nn[1],0),(-nn[1],nn[0],0),UP)) for (x,y),nn in zip(X[:-1],left(np.c_[X,X[:,0]]))]
        a=np.radians(turn_); R_=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); K=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])@R_.T; c=np.asarray(base,float); z0,z1=up-.5,up+h; s0,s1=side/2*.86,side/2
        box(g,(*c,up+h*.42),(side*.62,side*.62,h*.84),0,I['stonepanel'],.5,T=T((*c,0),rz=a)@T((-c[0],-c[1],0)))
        for i in range(4):
            p,q=c+K[i]*s0,c+K[(i+1)%4]*s0; P,Q=c+K[i]*s1,c+K[(i+1)%4]*s1; to=np.array([*(K[i]+K[(i+1)%4]),0.]); face(g,np.array([[(*P,z1),(*Q,z1)],[(*p,z0),(*q,z0)]]),'greenglass',to,uv=np.array([[(0,h),(side,h)],[(0,0),(side,0)]])); f=lambda u,v:np.array([*((p+(q-p)*u)*(1-v)+(P+(Q-P)*u)*v),z0+(z1-z0)*v])+to/np.linalg.norm(to)*.14
            n=13 if fine else 5
            for k in range(-n//2,n+1):   # slanting bars that cross
                for s in(1,-1):
                    u0,u1=k/n,(k+n*.42)/n; v0,v1=0.,1.
                    if u0<0: v0=-u0/(u1-u0); u0=0.
                    if u1>1: v1=v0+(1-u0)/(u1-u0)*(1-v0) if u1>u0 else 1.; u1=1.
                    if v1-v0<.05: continue
                    a_,b_=f(u0,v0),f(u1,v1); (a_,b_)=(a_,b_) if s>0 else (f(1-u0,v0),f(1-u1,v1)); bar(g,a_,b_,.16,.30,'frostpanel',to/np.linalg.norm(to))
            bar(g,f(0,1),f(1,1),.5,.7,'frostpanel'); bar(g,f(0,0),f(0,1),.5,.5,'frostpanel',to/np.linalg.norm(to))
        V=np.array([(*(c+k*s1),z1) for k in K]); g.add(V,[[0,1,2,3]],[[(0,0),(side,0),(side,side),(0,side)]],I['greenglass'],.5)
        for k in(.42,.72): W=[(*(c+x*s1*k),z1+.1) for x in K]; [bar(g,a_,b_,.9,.24,'frostpanel') for a_,b_ in zip(W,W[1:]+W[:1])]
        return S
    return make(False),make(True),[]
def silver_hall(l=124.,w=44.):
    """conference centre: a long folded shell of grey metal that rises towards its east end, where it leans out over the entrance. A glass pyramid stands in front of the west end. Long side along X, the front is -Y, z=0 the ground"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); q=lambda x0,x1,y0,y1:np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float); L_=l/2; W_=w/2; prism(g,q(-L_-1,L_+2,-W_-1,W_+1),-4.,.35,'granite','plazastone'); prism(g,q(-L_+3,L_-9,-W_+3,W_-3),.35,6.5,'wallwhite'); prism(g,q(-L_+4,L_-10,-W_+4,W_-4),6.3,12.,'stonepanel')
        up=lambda x:16.2+5.6*(x+L_)/l; E=lambda z:L_-7.+max(0.,z-6.)*.95; B=lambda z:-L_+2.-.10*z   # roof line, leaning east end, west end
        S_=lambda s:[(s*(W_-1.5),6.4),(s*(W_+1.4),11.6),(s*(W_-4.5),None)]; X=np.linspace(0,1,(int(l/4) if fine else 8)+1)
        def line(y,z): zz=lambda u:up(-L_+u*l) if z is None else z; return np.array([(B(zz(u))+(E(zz(u))-B(zz(u)))*u,y,zz(u)) for u in X])
        for s in(-1,1):
            A,M_,T_=[line(*v) for v in S_(s)]; k=X*l; face(g,np.stack([M_,A],1),'curtainglass',(0,s,-.3),uv=np.stack([np.stack([k,0*k+5.6],1),np.stack([k,0*k],1)],1)); face(g,np.stack([T_,M_],1),'zincsteel',(0,s,.6),rnd=.5); bar(g,M_[0],M_[-1],.5,.8,'satinsteel')
            if fine: [bar(g,a+np.array([0,s*.06,.05]),b+np.array([0,s*.06,.05]),.07,.10,'satinsteel',np.array([0,s,.6])) for a,b in zip(T_[1:-1],M_[1:-1])]
            if fine: [bar(g,M_[0]+(M_[-1]-M_[0])*v+np.array([0,s*.05,0]),A[0]+(A[-1]-A[0])*v+np.array([0,s*.05,0]),.10,.22,'zincwhite') for v in np.linspace(.01,.99,int(l/3))]; [box(g,(v,s*(W_-2.95),3.4),(2.6,.16,4.6),0,I['smokeglass'],.5) for v in np.arange(-L_+10,L_-14,5.2)]
            f=lambda u,v:np.array([np.interp(u,X,M_[:,c])*(1-v)+np.interp(u,X,T_[:,c])*v for c in range(3)])+np.array([0,s*.12,.18])
            for a,b,c,d in((.60,.90,.18,.74),(.10,.20,.25,.6)): P=np.array([[f(a+.02,d),f(b+.05,d)],[f(a,c),f(b,c)]]); face(g,P,'curtainglass',(0,s,.6),uv=np.array([[(0,5),((b-a)*l,5)],[(0,0),((b-a)*l,0)]])); [bar(g,x,y,.35,.3,'satinsteel') for x,y in((P[0,0],P[0,1]),(P[1,0],P[1,1]),(P[0,0],P[1,0]),(P[0,1],P[1,1]))]; n_=max(3,int((b-a)*l/3.2)); fine and [bar(g,P[0,0]+(P[0,1]-P[0,0])*v,P[1,0]+(P[1,1]-P[1,0])*v,.10,.16,'zincwhite') for v in np.linspace(0,1,n_+1)[1:-1]]; fine and [bar(g,P[0,0]+(P[1,0]-P[0,0])*v,P[0,1]+(P[1,1]-P[0,1])*v,.08,.14,'zincwhite') for v in(.33,.66)]
            P=np.array([[f(.16,.99),f(.52,.99)],[f(.14,.80),f(.50,.80)]]); face(g,P+np.array([0,s*.03,0]),'ochrepanel',(0,s,.6))
        T0,T1=[line(*S_(s)[2]) for s in(-1,1)]; face(g,np.stack([T0,T1],1),'satinsteel',UP,rnd=.5)
        for e,to in((0,(-1,0,0)),(-1,(1,0,-.4))):
            V=[line(*v)[e] for v in S_(-1)]+[line(*v)[e] for v in S_(1)][::-1]; V=np.array(V); g.add(V if e==0 else V[::-1],[[0,1,2,3,4,5]],None,I['zincsteel'],.5); g.add(V[::-1] if e==0 else V,[[0,1,2,3,4,5]],None,I['zincsteel'],.5)
            if e==-1: c=V.mean(0); K=c+(V-c)*np.array([.72,.72,.66]); o=np.cross(K[1]-K[0],K[2]-K[0]); o/=np.linalg.norm(o); o=o if o[0]>0 else -o; K=K+o*.25; g.add(np.r_[K,K],[[0,1,2,3,4,5],[11,10,9,8,7,6]],None,I['smokeglass'],.5)
        A,Z=[line(*S_(s)[0]) for s in(-1,1)]; face(g,np.stack([A,Z],1),'ochrepanel',-UP); posts(g,[(L_-3.,y) for y in np.linspace(-W_+4,W_-4,5)],.3,8.5,.5,10 if fine else 5,'satinsteel')
        b=np.array([(-L_+4,-W_-10,.35),(-L_+38,-W_-9,.35),(-L_+38,-W_+2,.35),(-L_+4,-W_+2,.35)]); a=np.array((-L_+17,-W_-1.,12.6))   # glass pyramid
        for i in range(3):
            p,r_=b[i],b[(i+1)%4]; 
            if i==2: p,r_=b[3],b[0]
            n=8 if fine else 4; to=(p+r_)/2-b.mean(0); g.add(np.array([p,r_,a]),[[0,1,2]],[[(0,0),(np.linalg.norm(r_-p),0),(np.linalg.norm(r_-p)/2,12)]],I['greenglass'],.5); [bar(g,p+(r_-p)*t,a*(1-abs(0))+0*p if False else p+(r_-p)*t+(a-(p+(r_-p)*t))*.995,.10,.14,'zincwhite') for t in np.linspace(0,1,n+1)]
            for v in np.linspace(.2,.8,4 if fine else 2): bar(g,p+(a-p)*v,r_+(a-r_)*v,.09,.12,'zincwhite')
        for i in range(6): y=-w*.28+i*w*.11; bar(g,np.array([-L_*.72,y,up(-L_*.72)+.35]),np.array([L_*.45,y,up(L_*.45)+.35]),w*.05,.5,'smokeglass')
        return S
    return make(False),make(True),[]
def facet_hall(l=90.,w=50.,h=13.5,court=(.12,.30,.46,.30)):
    """press house: three floors of glass folded into tall triangles that lean outwards under a thin white roof. court: middle and size of the open court as shares of the plan"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); q=lambda a,b:np.array([(-a,-b),(a,-b),(a,b),(-a,b)],float); prism(g,q(l/2,w/2),-4.,.4,'granite','plazastone'); A,B=q(l/2-4.5,w/2-4.5),q(l/2-1.2,w/2-1.2); prism(g,q(l/2-7,w/2-7),.4,h-.5,'stonepanel')
        for i in range(4):
            p,r_,P,R_=*(np.array([*A[k],.4]) for k in(i,(i+1)%4)),*(np.array([*B[k],h]) for k in(i,(i+1)%4)); L_=np.linalg.norm(r_-p); n=max(2,int(round(L_/(6.5 if fine else 13)))); to=(A[i]+A[(i+1)%4]); o=np.array([*to,0.])/np.linalg.norm(to); lo=[p+(r_-p)*k/n for k in range(n+1)]; hi=[P+(R_-P)*(k+.5)/n for k in range(n)]; hi=[P]+hi+[R_]
            for k in range(n):   # folds: every other triangle stands out a little
                for V,d in((np.array([lo[k],lo[k+1],hi[k+1]]),.0),(np.array([hi[k+1],hi[k],lo[k]]),.0)): U=(V-p)@((r_-p)/L_); g.add(V,[[0,1,2]],[np.c_[U,V[:,2]]],I['curtainglass'],.25+.5*((k*7+int(d*3)+(V[0,2]>1)*3)%5)/5)
                if fine: bar(g,lo[k]+o*.08,hi[k+1]+o*.08,.16,.2,'zincwhite',o); bar(g,hi[k]+o*.08,lo[k]+o*.08,.16,.2,'zincwhite',o)
            if n and fine: g.add(np.array([hi[n],hi[n+1],lo[n]])[[0,2,1]],[[0,1,2]],[[(0,0),(1,0),(1,1)]],I['curtainglass'],.5); [bar(g,p+(P-p)*f+o*.05,r_+(R_-r_)*f+o*.05,.12,.16,'zincwhite') for f in(.34,.67)]
            else: g.add(np.array([hi[n],hi[n+1],lo[n]])[[0,2,1]],[[0,1,2]],[[(0,0),(1,0),(1,1)]],I['curtainglass'],.5)
        prism(g,q(l/2+.3,w/2+.3),h,h+.9,'wallwhite'); cx,cy,cw,ch=court; box(g,(cx*l,cy*w*.3,h+.75),(cw*l,ch*w,.5),0,I['smokeglass'],.5); box(g,(-l*.27,w*.05,h+1.7),(l*.20,w*.44,1.9),0,I['satinsteel'],.5); return S
    return make(False),make(True),[]
def turf_seats(rows=(29.,35.,42.,50.,58.),a0=108.,a1=221.,rise=.55,gap=12.):
    """open-air theatre: low stone benches in arcs on a grass slope with gaps for the ways. z=0 is the lawn in the middle; every row stands a step higher"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(8)
        for i,R in enumerate(rows):
            z=i*rise; C=[a0+(a1-a0)*k for k in(0,.30,.55,.80,1)]
            for p,q in zip(C[:-1],C[1:]):
                e=np.degrees(1.1/R); n=max(3,int(np.radians(q-p)*R/(2. if fine else 6.))); t=np.radians(np.linspace(p+e,q-e,n+1)); ci=lambda k,zz:np.c_[np.cos(t)*k,np.sin(t)*k,np.full(n+1,zz)]; o=-np.c_[np.cos(t),np.sin(t),0*t][:-1,None]; face(g,np.stack([ci(R,z+.45),ci(R,z-.5)],1),'palegranite',o); face(g,np.stack([ci(R,z+.45),ci(R+.62,z+.45)],1),'palegranite'); face(g,np.stack([ci(R+.62,z+.45),ci(R+.62,z-.4)],1),'palegranite',-o)
                for s in(0,-1): V=np.array([ci(R,z+.45)[s],ci(R+.62,z+.45)[s],ci(R+.62,z-.5)[s],ci(R,z-.5)[s]]); g.add(np.r_[V,V],[[0,1,2,3],[7,6,5,4]],None,I['palegranite'],.5)
        t=np.linspace(0,2*np.pi,41)[:-1]; prism(g,np.c_[np.cos(t),np.sin(t)]*5.7,-.4,.10,'darkgranite'); return S
    return make(False),make(True),[]
def water_steps(line,top=0.,n=6,rise=.27,tread=.55):
    """broad stone steps along the shore that go down into the water. line: upper edge with the water on the right of it"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); E=smooth(np.asarray(line,float),2. if fine else 6.); E=np.c_[E,0*E[:,0]]; N=-left(E); k=n if fine else 3; f=n/k; face(g,np.stack([E-N*1.4+UP*(top+.03),E+UP*(top+.03)],1),'palegranite')
        for i in range(k): z=top-i*rise*f+.03; a,b=E+N*i*tread*f,E+N*(i+1)*tread*f; face(g,np.stack([a+UP*z,b+UP*z],1),'palegranite',rnd=.35+.3*(i%2)) if i else None; c=a if i else E; i and face(g,np.stack([c+UP*(z+rise*f),c+UP*z],1),'concrete',N[:-1,None],rnd=.2)
        b=E+N*k*tread*f; z=top-(k-1)*rise*f+.03; face(g,np.stack([b+UP*z,b+UP*(z-2.)],1),'palegranite',N[:-1,None]); return S
    return make(False),make(True),[]
def meadowbank(path,top=1.15,kind='grass',seed=1,reedy=.0):
    """edge of a lake with the land on the left of the line. z=0 is the water. kind: a grass slope with boulders at its foot, a sand beach or a low stone quay. reedy: share of the slope under reeds"""
    def make(fine):
        S=H.Scene(); g=S.g('b'); q=np.asarray(path,float); C=np.c_[q,0*q[:,0]]; C=C if fine else C[sorted({*range(0,len(C),3),len(C)-1})]; N=left(C); n=len(C); r=np.random.default_rng(seed); w=np.interp(np.arange(n),np.linspace(0,n-1,max(2,n//4)),r.uniform(-1,1,max(2,n//4))) if kind!='quay' else np.zeros(n); w[[0,-1]]=0
        rows=dict(grass=[(1.6,top+.10),(.45,top+.02),(-.7,top*.45),(-1.25,.06),(-2.6,-.5)],sand=[(4.,top+.16),(.3,top+.05),(-2.6,.13),(-4.6,-.10),(-7.,-.6)],quay=[(.55,top-.1),(.55,top+.16),(-.05,top+.16),(-.05,-.8)])[kind]; mats=dict(grass=['lawn','lawn','lawn','mud'],sand=['sand']*4,quay=['palegranite','palegranite','concrete'])[kind]
        P=[C+N*(o+(.45*w if k>1 else 0*w))[:,None]+UP*z for k,(o,z) in enumerate(rows)]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; W_=0.
        for A,B,m in zip(P[:-1],P[1:],mats):
            d=float(np.linalg.norm(B[0]-A[0])); to=None if kind!='quay' or abs(A[0,2]-B[0,2])<.05 else (N if A[0,2]<B[0,2] else -N)[:-1,None]; face(g,np.stack([A,B],1),m,UP if to is None else to,uv=np.stack([np.stack([s,0*s+W_+d],1),np.stack([s,0*s+W_],1)],1),smooth=kind!='quay'); W_+=d
        if fine and kind=='grass':
            for v in range(3):
                from trimesh.creation import icosphere
                b=icosphere(subdivisions=1); e=np.random.default_rng(70+v); V=np.asarray(b.vertices)*(1+e.uniform(-.22,.22,(len(b.vertices),1)))*np.array([1.,.72,.55]); m=M(); m.add(V,[list(map(int,f)) for f in b.faces],None,I['searock' if v else 'mossrock'],.5); S.lib[f'boulder{v}']=('m',m)
            u=np.arange(.6,s[-1],1.25); u=u[r.random(len(u))<.8]; L_=[T((*(np.array([np.interp(x,s,C[:,k])+np.interp(x,s,N[:,k])*o for k in(0,1)])),.02+.10*a),rz=float(a*9),s=float(.28+.55*a**2)) for x,o,a in zip(u,r.uniform(-1.6,-.9,len(u)),r.random(len(u)))]; [S.put(f'boulder{v}',L_[v::3]) for v in range(3) if L_[v::3]]
        if kind=='grass' and reedy:
            for v in range(4):   # clumps of slender stalks that bend over at the top
                m=M(); e=np.random.default_rng(90+v); mat=I['culm' if v==3 else 'reed']
                for _ in range(30 if fine else 12):
                    a=e.uniform(0,6.28); d=np.array([np.cos(a),np.sin(a),0]); o=np.array([-d[1],d[0],0])*(.015 if fine else .034); b0=np.r_[e.normal(0,.30,2),0]; h_=e.uniform(.40,1.55); k=b0+d*h_*.14+UP*h_*.60; p=b0+d*h_*e.uniform(.30,.75)+UP*h_*e.uniform(.72,1.); m.add(np.array([b0-o,b0+o,k+o,k-o,p]),[[0,1,2,3],[3,2,4],[3,2,1,0],[4,2,3]],None,mat,float(e.uniform(.15,.9)))
                S.lib[f'stalk{v}']=('m',m)
            x=np.arange(.3,s[-1],.42 if fine else 1.1); thick=np.interp(x,np.linspace(0,s[-1],max(3,int(s[-1]/9))),r.random(max(3,int(s[-1]/9)))); x=x[thick<reedy*1.15]; L_=[T((*(np.array([np.interp(c,s,C[:,k])+np.interp(c,s,N[:,k])*o for k in(0,1)])),float(np.interp(o,[-1.2,.45],[.05,top]))),rz=float(a*11),s=float(.55+.75*a*a)) for c,o,a in zip(x,r.uniform(-1.15,.9,len(x)),r.random(len(x)))]; [S.put(f'stalk{v}',L_[v::4]) for v in range(4) if L_[v::4]]
        return S
    return make(False),make(True),[]
MAKE=dict(pebble_stage=pebble_stage,lake_walk=lake_walk,water_garden=water_garden,little_pebble=little_pebble,sunshades=sunshades,marquees=marquees,open_book=open_book,play_yard=play_yard,flag_mast=flag_mast,glass_casket=glass_casket,silver_hall=silver_hall,facet_hall=facet_hall,turf_seats=turf_seats,water_steps=water_steps,meadowbank=meadowbank)
