"""Hwaseong, the fortress of Suwon: curtain walls of squared blocks under a parapet with gun holes, and the towers, platforms and gates that stand out of them.
Makers of towers follow landmarks.py (front = -Y, outside the wall; x right; metres; return far, near, parts) with z = 0 at the walk on top of the wall. `site` tells how the ground lies there:
w: distance between the two ends of the curtains, za, zb: their height, lo: lowest ground in front, li: ground inside, both from the walk."""
import numpy as np, hanok as H, masonry as Y
from kit import *
from parts import I
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
# ---------------------------------------------------------------- faces
def mitre(P,closed=False):
    """outward normals at the points of a path that runs with the outside on its right, stretched at the corners"""
    P=np.asarray(P,float); d=np.roll(P,-1,0)-P; d=d if closed else d[:-1]; d=d/np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; n=np.c_[d[:,1],-d[:,0]]; a,b=(np.roll(n,1,0),n) if closed else (np.r_[n[:1],n],np.r_[n,n[-1:]]); m=a+b; return m/np.maximum((m*m).sum(1)/2,.3)[:,None]
def skirt(g,P,z0,z1,lean,mat,closed=False,o=0.,s0=0.,rnd=.5):
    """battered face under a path, uv in metres; z0, z1: its foot and its top, one value or one for every point; o: how far the top stands out"""
    P=np.asarray(P,float); m=mitre(P,closed); z0,z1=[np.broadcast_to(np.asarray(z,float),len(P)) for z in(z0,z1)]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]] if closed else P,axis=0),axis=1))]+s0; k=len(P); A=np.c_[P+m*(o+(z1-z0)*lean)[:,None],z0]; B=np.c_[P+m*o,z1]
    g.add(np.r_[A,B],[[i,(i+1)%k,k+(i+1)%k,k+i] for i in range(k if closed else k-1)],[[(L[i],z0[i]),(L[i+1],z0[(i+1)%k]),(L[i+1],z1[(i+1)%k]),(L[i],z1[i])] for i in range(k if closed else k-1)],I[mat],rnd)
def deck(g,P,z,mat='soil'):
    """level floor inside an outline"""
    P=np.asarray(P,float); P=P if area(P)>0 else P[::-1]; t,_=tri(P); up=lambda t:t if np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])>0 else t[::-1]; g.add(np.c_[P,np.broadcast_to(z,len(P))],[[int(i) for i in up(x)] for x in t],[P[[int(i) for i in up(x)]] for x in t],I[mat],.5)
def ledge(g,P,z,p,h,mat,step=1.25,closed=False,seed=1,o=0.):
    """projecting course of slabs along the top of a face"""
    P=np.asarray(P,float); P=np.r_[P,P[:1]] if closed else P; m=mitre(P); m=m if not closed else np.r_[mitre(P[:-1],True),mitre(P[:-1],True)[:1]]; z=np.broadcast_to(np.asarray(z,float),len(P)); R=np.random.default_rng(seed)
    for i in range(len(P)-1):
        l=np.linalg.norm(P[i+1]-P[i]); n=max(1,int(round(l/step))) if step else 1; t=np.linspace(0,1,n+1); e=.004/max(l,.01) if step else 0.; f=lambda a,d,k:np.r_[P[i]+(P[i+1]-P[i])*a+(m[i]+(m[i+1]-m[i])*a)*(o+d),z[i]+(z[i+1]-z[i])*a+k]
        for a,b in zip(t[:-1],t[1:]):
            a,b=a+e,b-e; q=p+(R.uniform(-.012,.012) if step else 0.); V=np.array([f(a,q,0),f(b,q,0),f(b,q,h),f(a,q,h),f(a,-.3,h),f(b,-.3,h),f(a,-.02,0),f(b,-.02,0)]); g.add(V,[[0,1,2,3],[3,2,5,4],[6,7,1,0]],[[(0,0),(1,0),(1,h),(0,h)],[(0,0),(1,0),(1,.3),(0,.3)],[(0,0),(1,0),(1,.1),(0,.1)]],I[mat],R.random())
# ---------------------------------------------------------------- parapet
def merlon(g,A,B,za,zb,h=1.25,t=.78,mat='yeojang',holes=3,fine=True,sill=.42,size=(.25,.27)):
    """one length of parapet between two points of its middle line, outside on the right: gun holes through it, dark slabs along its edges and a hipped top of pale mortar"""
    A,B=np.asarray(A,float),np.asarray(B,float); L=float(np.linalg.norm(B-A)); u=(B-A)/L; n=np.array([u[1],-u[0]]); k=(zb-za)/L; hb=h-.25
    W=frame((*(A+n*t/2),za),(*u,k),(*-n,0),(0,0,1.)); V=frame((*(B-n*t/2),zb),(*-u,-k),(*n,0),(0,0,1.)); xs=[L*(.5+(i-(holes-1)/2)*.31*min(1.,3/max(holes,1))) for i in range(holes)]; dip=[-.14 if holes==3 and i==1 else 0. for i in range(holes)]
    if fine: [Y.wall(g,M_,0,L,0,hb,[Y.hole(x if j==0 else L-x,sill+d,size[0],sill+d+size[1]) for x,d in zip(xs,dip)],mat,t/2) for j,M_ in enumerate((W,V))]
    else:
        for M_,s in((W,0),(V,1)): Y.quad(g,M_,(0,0,0),(L,0,0),(L,0,hb),(0,0,hb),mat); [Y.quad(g,M_,(c-size[0]/2,-.012,sill+d),(c+size[0]/2,-.012,sill+d),(c+size[0]/2,-.012,sill+d+size[1]),(c-size[0]/2,-.012,sill+d+size[1]),'dark') for x,d in zip(xs,dip) for c in[L-x if s else x]]
    for M_,x in((W,0.),(W,L)): q=[(x,t,0),(x,0,0),(x,0,hb),(x,t,hb)]; Y.quad(g,M_,*(q if x==0 else [q[1],q[0],q[3],q[2]]),mat)
    e=.10; a,b,c=t/2+e,.075,.17; S=[(-a,hb),(a,hb),(a,hb+b),(-a,hb+b)]; P=np.array([(s,y+t/2,z) for s in(-e*.6,L+e*.6) for y,z in S]); P=P@W[:3,:3].T+W[:3,3]; g.add(P,[[0,4,7,3],[1,2,6,5],[0,3,2,1],[4,5,6,7],[0,1,5,4]],None,I['disc'],.35)
    r=min(.30,L/3); Q=np.array([(-e*.4,t/2-a+.03,hb+b),(L+e*.4,t/2-a+.03,hb+b),(L+e*.4,t/2+a-.03,hb+b),(-e*.4,t/2+a-.03,hb+b),(r,t/2-.13,hb+b+c),(L-r,t/2-.13,hb+b+c),(L-r,t/2+.13,hb+b+c),(r,t/2+.13,hb+b+c)]); g.add(Q@W[:3,:3].T+W[:3,3],[[0,1,5,4],[2,3,7,6],[1,2,6,5],[3,0,4,7],[4,5,6,7]],None,I['plaster'],.5)
def parapet(g,P,z,unit=4.6,gap=.36,h=1.25,t=.78,mat='yeojang',fine=True,ends=(0.,0.),holes=3,closed=False,sill=.42,size=(.25,.27)):
    """parapet along the middle line P, cut into lengths by narrow notches with a mortar slope at the foot; z: height of its foot at the points; ends: lengths left open"""
    P=np.asarray(P,float); z=np.broadcast_to(np.asarray(z,float),len(P)).astype(float)
    if closed: P,z=np.r_[P,P[:1]],np.r_[z,z[:1]]
    c=np.linalg.norm(np.diff(P,axis=0),axis=1); L=np.r_[0,np.cumsum(c)]; f=lambda s:(np.array([np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])]),float(np.interp(s,L,z)))
    d=np.diff(P,axis=0); a=np.arctan2(d[:,1],d[:,0]); k=np.nonzero(np.abs((np.diff(a)+np.pi)%(2*np.pi)-np.pi)>.5)[0]+1; stops=np.r_[ends[0],L[k],L[-1]-ends[1]]
    for i,(s0,s1) in enumerate(zip(stops[:-1],stops[1:])):   # corners always carry a full length on either side
        l=s1-s0
        if l<.5: continue
        n=max(1,int(round((l+gap)/unit))); u=(l+gap)/n; x0,x1=(t/2-.02 if i or closed else 0.),(t/2-.02 if i<len(stops)-2 or closed else 0.)
        for j in range(n):
            p,q=s0+j*u-(x0 if j==0 else 0),s0+(j+1)*u-gap+(x1 if j==n-1 else 0); (A,za),(B,zb)=f(max(p,s0)),f(min(q,s1)); e=(B-A)/np.linalg.norm(B-A); A,B=A-e*(max(p,s0)-p),B+e*(q-min(q,s1)); merlon(g,A,B,za,zb,h,t,mat,holes if np.linalg.norm(B-A)>2.2 else 1 if np.linalg.norm(B-A)>1. else 0,fine,sill,size)
            if j<n-1: (C,zc),(D,zd)=f(q),f(q+gap); e=(D-C)/np.linalg.norm(D-C); m=np.array([e[1],-e[0]])*t/2; g.add(np.array([(*(C+m),zc+.10),(*(D+m),zd+.10),(*(D-m),zd+.42),(*(C-m),zc+.42),(*(C+m),zc-.05),(*(D+m),zd-.05),(*(C-m),zc-.05),(*(D-m),zd-.05)]),[[0,1,2,3],[4,5,1,0],[7,6,3,2]],None,I['plaster'],.4)
# ---------------------------------------------------------------- curtain
def flag(g,p,a,colour='blackmetal',sign='red',h=4.2,fine=True,w=1.15,d=1.05,seed=1):
    """garrison flag: a red lacquered pole with a steel blade and a square cloth"""
    x,y,z=p; R=np.random.default_rng(seed); n=8 if fine else 3; ph=R.uniform(0,6.3); lathe(g,[(.055,-.1),(.042,h)],6 if fine else 4,I['red'],c=p,cap=False); lathe(g,[(.07,h),(.02,h+.06),(.055,h+.16),(.004,h+.48)],5 if fine else 3,I['steel'],c=p,cap=False); c,s=np.cos(a),np.sin(a)
    def cloth(u,v,o=0): k=.15*u*np.sin(u*4.6+ph+v*1.3)+o; X=.05+u*w*.93; return (x+X*c-k*s,y+X*s+k*c,z+h-.12-v*d-u*u*.42-u*(1-u)*.12)
    for o,fl in((.006,False),(-.006,True)):
        grid(g,np.array([[cloth(i/n,v,o) for v in(0,.5,1)] for i in range(n+1)]),I[colour],smooth=True,flip=fl); fine and sign and grid(g,np.array([[cloth(.36+.28*i/3,.24+.52*v,o*1.8) for v in(0,.5,1)] for i in range(4)]),I[sign],smooth=True,flip=fl)
def curtain(path,t=.78,walk=3.2,bank=7.,lean=.075,h=1.25,ends=(False,False),flags=(),floor='soil',seed=3,mat='seongdol',lawn='lawn',face=True):
    """a length of the wall between two towers. path rows are [x, y, ground outside, walk, ground inside, nx, ny]; n points outward, to the right of the path; flags: [distance along the path, colour of the cloth, colour of the letter]; an eighth value in a row narrows the bank there, a ninth widens the walk; face False leaves only the walk and the bank, behind a tower"""
    P=np.array(path,float); C,N_=P[:,:2],P[:,5:7]; top=P[:,3]; lo=np.minimum(P[:,2],top-.6)-.45; F,N=H.Scene(),H.Scene(); B=bank*(P[:,7] if P.shape[1]>7 else np.ones(len(P))); walk=walk+(P[:,8] if P.shape[1]>8 else np.zeros(len(P))); row=lambda d,z:np.stack([C[:,0]+N_[:,0]*d,C[:,1]+N_[:,1]*d,np.broadcast_to(z,len(C))],1); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; s0=(seed%37)*1.
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); uv=np.stack([np.stack([L+s0,lo],1),np.stack([L+s0,top],1)])
        if face: grid(g,np.stack([row(t/2+(top-lo)*lean,lo),row(t/2,top)]),I[mat],uv=uv,smooth=False,flip=True); ledge(g,C+N_*t/2,top-.05,.09,.13,'stone',1.2 if fine else 0,seed=seed); parapet(g,C,top+.06,fine=fine,h=h,t=t)
        grid(g,np.stack([row(-t/2+.05 if face else .3,top+(.06 if face else -.04)),row(-t/2-walk,top-.05)]),I[floor],smooth=True,flip=True); b=S.g('bank')
        low=np.minimum(P[:,4],top-.1)-.2; K=[(0,0),(.06,.02),(.30,.25),(.70,.74),(1.,1.)]; grid(b,np.stack([row(-t/2-walk-B*a,top-.05+(low-top+.05)*v) for a,v in K]),I[lawn],smooth=True,flip=True)
        for e,i in((0,0),(1,-1)):
            if not ends[e]: continue
            q=[(t/2+(top[i]-lo[i])*lean,lo[i]),(t/2,top[i]),(-t/2-walk[i],top[i]-.05)]+[(-t/2-walk[i]-B[i]*a,top[i]-.05+(low[i]-top[i]+.05)*v) for a,v in K[1:]]+[(-t/2-walk[i]-B[i],min(lo[i],low[i]-.05))]; V=np.array([(*(C[i]+N_[i]*d),z) for d,z in q]); u=np.array(q); T_,_=tri(u); d=(C[1]-C[0]) if e==0 else (C[-2]-C[-1]); fs=[[int(v) for v in x] for x in T_]; fs=[x if np.cross(V[x[1]]-V[x[0]],V[x[2]]-V[x[0]])[:2]@d<0 else x[::-1] for x in fs]; g.add(V,fs,[u[x] for x in fs],I[mat],.5)
        for j,(s,c,k) in enumerate(flags): x=np.array([np.interp(s,L,C[:,i]) for i in(0,1)]); n=np.array([np.interp(s,L,N_[:,i]) for i in(0,1)]); p=x-n*(t/2+walk.min()-.25); flag(S.g('flags'),(*p,float(np.interp(s,L,top))-.05),np.arctan2(n[1],n[0])*0+.6+.5*np.sin(seed+j),c,k,fine=fine,seed=seed*7+j)
    return F,N,[]
# ---------------------------------------------------------------- bodies of the towers
Q=Y.hole
def outline(X,d,rc,o=0.,back=0.,n=5):
    """three sides of a tower with rounded front corners, from the wall on the left round the front to the wall on the right"""
    a=np.linspace(0,np.pi/2,n+1); L=[(-(X-rc)-np.cos(t)*(rc+o),-d+rc-np.sin(t)*(rc+o)) for t in a]; return np.array([(-X-o,back)]+L+[(-x,y) for x,y in L[::-1]]+[(X+o,back)])
def pierced(g,W,L,z0,z1,holes,mat,fine,deep=.3):
    if fine: Y.wall(g,W,0,L,z0,z1,holes,mat,deep); return
    Y.quad(g,W,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),mat); [Y.quad(g,W,(h['x']-h['w']/2,-.015,h['s']),(h['x']+h['w']/2,-.015,h['s']),(h['x']+h['w']/2,-.015,h['t']-h['r']*.3),(h['x']-h['w']/2,-.015,h['t']-h['r']*.3),'dark') for h in holes]
def shell(g,X,d,tiers,rc=.45,back=0.,mat='jeondol',fine=True,void=True,left=True,right=True):
    """body of a tower: rows of wall one above the other. A row is (z0, z1, how far its foot stands out, how far its top does, openings of the front, openings of the sides); an opening of a side counts from its outer end"""
    n=5 if fine else 3; a=np.linspace(0,np.pi/2,n+1); D=back+d-rc
    for z0,z1,o0,o1,fr,sd in tiers:
        k=(o0-o1)/(z1-z0)
        for c,r,m,L,ho in(((-X+rc,-d,0),(1,0,0),(0,1,0),2*(X-rc),[{**h,'x':h['x']+X-rc} for h in fr]),((-X,back,0),(0,-1,0),(1,0,0),D,[{**h,'x':D-h['x']} for h in sd] if left else None),((X,-d+rc,0),(0,1,0),(-1,0,0),D,sd if right else None)):
            if ho is None: continue
            m=np.array(m,float); W=frame(np.array(c)-m*(o0+k*z0),r,m,m*k+[0,0,1]); pierced(g,W,L,z0,z1,ho,mat,fine)
        for s in(-1,1):
            c=np.array([s*(X-rc),-d+rc]); A=(np.pi+a) if s<0 else 1.5*np.pi+a; V=np.array([(*(c+np.array([np.cos(t),np.sin(t)])*(rc+o)),z) for z,o in((z0,o0),(z1,o1)) for t in A]); u=D if s<0 else 2*(X-rc); g.add(V,[[i,i+1,n+2+i,n+1+i] for i in range(n)],[[(u+rc*a[i],z0),(u+rc*a[i+1],z0),(u+rc*a[i+1],z1),(u+rc*a[i],z1)] for i in range(n)],I[mat],.5)
    if void:   # what the openings look into
        q=outline(X,d,rc,-.31,back,2); z=[t[0] for t in tiers]+[tiers[-1][1]]; o=[t[2] for t in tiers]+[tiers[-1][3]]
        for i in range(len(tiers)): p=[outline(X,d,rc,-.31+o_,back,2) for o_ in o[i:i+2]]; V=np.r_[np.c_[p[0],np.full(len(q),z[i])],np.c_[p[1],np.full(len(q),z[i+1])]]; k=len(q); g.add(V,[[j,j+1,k+j+1,k+j] for j in range(k-1)],None,I['dark'],.5)
def rim(g,X,d,rc,o,z,t,floor,back=0.,mat='jeondol',top='disc',inside=None):
    """top of the breastwork of a tower and its inner face"""
    a,b=outline(X,d,rc,o,back,4),outline(X,d,rc,o-t,back,4); k=len(a); g.add(np.r_[np.c_[a,np.full(k,z)],np.c_[b,np.full(k,z)]],[[j,j+1,k+j+1,k+j] for j in range(k-1)],None,I[top],.4); skirt(g,b[::-1],floor,z,0.,inside or mat)
def belt(g,X,d,rc,o,z,back=0.,p=.06,h=.10,mat='disc'): ledge(g,outline(X,d,rc,o,back,4),z,p,h,mat,0)
def around(rows,zb,zt,ob,lean):
    """cut a battered body into rows of openings"""
    c=[zb]+[(a[1]+b[0])/2 for a,b in zip(rows[:-1],rows[1:])]+[zt]; off=lambda z:ob+(zt-z)*lean; return [(a,b,off(a),off(b),r[2],r[3]) for a,b,r in zip(c[:-1],c[1:],rows)]
def slot(x,z,w=.27,h=.27): return Q(x,z,w,z+h)
def steps(g,x,y,w,n,rise,run=.32,way=1,mat='granite'):
    """flight of stone steps that goes down from y, towards +y for way 1, its head level with 0"""
    for i in range(n): H.ashlar(g,E4,x-w/2,x+w/2,*sorted((y+way*run*i,y+way*run*(i+1.02))),-rise*(i+1)-.9,-rise*(i+1),mat,'slab')
def crown(F,N,spec,W):
    """roofed pavilion put on a tower"""
    import landmarks as L, rampart as R; return R.merge(F,N,L.hall(spec),W)
ROOF=dict(steps=0,podium=False,ridge='plaster',base=0.,stair=0,crest='yongdu')
def cannon(g,p,a,fine=True):
    """bronze field gun on a two-wheeled carriage"""
    W=T(p,rz=a); m=M(); prof=[(.02,0),(.09,.02),(.10,.10),(.17,.16),(.18,.22),(.165,.24),(.16,.70),(.175,.72),(.175,.78),(.15,.80),(.135,1.45),(.15,1.47),(.15,1.53),(.13,1.55),(.115,2.05),(.145,2.12),(.145,2.18),(.07,2.18),(.06,2.0)]; lathe(m,prof if fine else prof[::4]+prof[-1:],10 if fine else 6,I['bronze']); g.merge(m,W@frame((0,.95,.74),(1,0,0),(0,-.10,.995),(0,-.995,-.10))@T((0,0,0)) if False else W@frame((0,.95,.66),(1,0,0),(0,.12,.993),(0,-.993,.12)))
    for s in(-1,1):
        box(g,(s*.21,.35,.52),(.09,1.7,.24),0,I['timber'],T=W); m=M(); lathe(m,[(.43,-.05),(.47,-.05),(.47,.05),(.43,.05),(.43,-.05)],14,I['timber'],cap=False); lathe(m,[(.09,-.09),(.09,.09)],7,I['blackmetal']); [box(m,(0,0,0),(.86,.055,.05),0,I['timber'],T=T(rz=k*np.pi/5)) for k in range(5 if fine else 2)]; g.merge(m,W@frame((s*.38,0,.47),(0,1,0),(0,0,1),(1,0,0)))
    box(g,(0,0,.47),(.8,.08,.08),0,I['blackmetal'],T=W); box(g,(0,1.35,.24),(.3,.9,.12),0,I['timber'],T=W@T(rx=-.0)); H.ashlar(g,W,-.4,.4,-.7,-.2,0,.30,'granite')
# ---------------------------------------------------------------- bastions
def bastion(S,fine,site,d,h=0.,lean=.075,mat='seongdol',t=.78,over='yeojang',ph=1.25,unit=3.4,floor='soil',holes=3,sill=.42,slits=0,rc=.30,size=(.25,.27)):
    """platform that stands d out of the wall, its floor h above the walk: battered faces on three sides, tall slits in the front, a parapet on top and a floor. Returns its half width"""
    X=site['w']/2; g=S.g('wall'); zb=site['lo']-.5; o=t/2; zt=h; H_=zt-zb; sl=[Q((i-(slits-1)/2)*min(1.55,2*X/(slits+.6)),max(zb+.9,zt-3.1),.34,zt-.75) for i in range(slits)]; shell(g,X,d,[(zb,zt,o+H_*lean,o,sl,[])],rc,mat=mat,fine=fine,void=bool(sl)); q=[(-X,0),(-X,-d),(X,-d),(X,0)]; belt(g,X,d,rc,o,h-.05,p=.09,h=.13,mat='stone'); parapet(g,q,h+.06,unit=unit,h=ph,t=t,mat=over,fine=fine,holes=holes,sill=sill,size=size); deck(g,[(-X,.4 if h<.1 else -.02),(-X,-d),(X,-d),(X,.4 if h<.1 else -.02)],h+.01,floor); return X
def chi(site,d=5.,flags=1,colour='blackmetal',sign='red'):
    """plain bastion: the wall steps out so that its foot can be watched from the side"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)):
        X=bastion(S,fine,site,d); [flag(S.g('flags'),((i-(flags-1)/2)*1.8+X*.5,-d+.9,.0),.5,colour,sign,fine=fine,seed=11+i) for i in range(flags)]
    return F,N,[pt('chi',0,-d-.7,min(-1.2,site['lo']*.5)),pt('yeojang',-X*.5,-d-.45,.75)]
def jeokdae(site,d=9.,h=.92,colour='blackmetal',sign='red'):
    """gun platform beside a gate: a stone bastion a little higher than the wall, slits in its face, breastworks of dark brick on all four sides and a cannon"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)):
        X=bastion(S,fine,site,d,h=h,over='jeondol',ph=1.62,unit=3.0,holes=2,sill=.45,slits=3,size=(.24,.34)); g=S.g('wall'); H.ashlar(g,E4,-X-.35,X+.35,-.45,.40,-.4,h,'seongdol','stone'); [parapet(g,[(x1,0.),(x0,0.)],h+.06,unit=4.,h=1.62,mat='jeondol',fine=fine,holes=0) for x0,x1 in((-X,-.72),(.72,X))]
        steps(g,0,.40,1.75,2,h/3,.42); [H.ashlar(g,E4,-.88,.88,.40+.42*i,.40+.42*(i+1),-.3,h-h/3*(i+1),'granite','slab') for i in range(2)]; box(g,(0,0,h+.03),(1.44,.8,.06),0,I['disc']); cannon(S.g('gun'),(0,-d+2.1,h),0.,fine); [flag(S.g('flags'),(x,y,h),.5,colour,sign,fine=fine,seed=21+i) for i,(x,y) in enumerate(((-X+.7,-d+1.),(X-.7,-d+1.),(X-.7,-1.)))]
    return F,N,[pt('jeokdae',0,-.1,h+1.95,(0,1,0)),pt('hyeonan',0,-d-.75,h-1.6),pt('hongipo',0,-d+2.1,h+.9,(0,0,1)),pt('jeondol',X*.6,-d-.46,h+.75)]
def poru(site,d=9.5,top=3.95,belt_=2.35,flags=0):
    """gun tower of dark brick: hollow floors with openings for small guns, more openings under the eaves and a hipped roof lying on the walls, its ridge running out from the wall"""
    F,N=H.Scene(),H.Scene(); X=site['w']/2-.12; zb=site['lo']-.5; rc=.75; f=[-X*.62,0,X*.62]; s=[1.0,2.6,4.2,5.8] if d>9 else [1.0,2.4,3.9,5.3]; s=[x for x in s if x<d-1.4]; r1=[slot(x,1.35) for x in f]; lo=max(zb+1.,-3.2); rows=[(1.35,1.62,r1,[slot(x+.5,1.35) for x in s])]
    if zb<-1.4: rows=[(-.15,.12,[slot(x*.7,-.15) for x in f[::2]],[slot(x,-.15) for x in s])]+rows
    if zb<-3.: rows=[(-2.0,-1.7,[slot(x,-2.0) for x in f],[slot(x+.3,-2.0) for x in s])]+rows
    up=[(belt_,top,.05,0.,[Q(x,belt_+.62,.24,belt_+1.24) for x in f],[Q(x+.2,belt_+.62,.24,belt_+1.24) for x in s])]; ob=.10+(belt_-zb-1.)*.0
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); z1=max(zb+1.0,-9); shell(g,X,d,around(rows,z1,belt_,.10,.085),rc,fine=fine); o=.10+(belt_-z1)*.085; shell(g,X,d,[(zb,z1,o+.17,o+.12,[],[])],rc,mat='seongdol',fine=fine,void=False); belt(g,X,d,rc,.06,belt_-.03); shell(g,X,d,up,rc,fine=fine); rim(g,X,d,rc,0.,top,.62,1.05); belt(g,X,d,rc,0.,top-.02,p=.05,h=.09)
        deck(g,[(-X+.5,0),(-X+.5,-d+.5),(X-.5,-d+.5),(X-.5,0)],1.05,'timber'); H.ashlar(g,E4,-X,X,-.06,.12,-.6,1.05,'jeondol'); [H.ashlar(g,E4,*sorted((k*X,k*(X-.62))),-.5,.14,-.6,top,'jeondol','disc') for k in(-1,1)]; [H.ashlar(g,E4,-1.,1.,.12+.36*i,.12+.36*(i+1),-.5,1.05-.21*(i+1),'granite','slab') for i in range(4)]
    W=T((0,-d/2+.10,1.05),rz=np.pi/2); P=crown(F,N,dict(ROOF,w=d-1.7,d=2*X-1.35,nx=3,ny=1,roof='woo',col=2.72,over=1.25,front='OOO',back='OOO',side='G|O',orn=0,crest=True),W)
    return F,N,[pt('poru',0,-d-.35,belt_-.4),pt('chongan',f[2],-d-.05,belt_+.9),pt('jeondol',-X*.35,-d-.3,.7),pt('ujingak',0,-d+1.,top+1.1,(0,-.6,.8))]
def taeguk(g,W,x,z,r,fine=True):
    """round red and black swirl with a white rim painted on a door"""
    y=-.02; n=20 if fine else 8; a=np.linspace(0,2*np.pi,n+1)[:-1]; c=lambda cx,cz,R,A:np.c_[cx+np.cos(A)*R,cz+np.sin(A)*R]; Y.poly(g,W,c(x,z,r,a),y,'white'); Y.poly(g,W,c(x,z,r*.88,a),y-.006,'blackmetal')
    if fine: h=np.linspace(np.pi/2,-np.pi/2,9); q=np.r_[c(x,z,r*.88,np.linspace(np.pi/2,1.5*np.pi,13)),c(x,z-r*.44,r*.44,-h)[1:-1],c(x,z+r*.44,r*.44,np.linspace(1.5*np.pi,np.pi/2,9))[1:-1]]; Y.poly(g,W,q,y-.012,'redpaver')
def gongsim_nw(site,d=6.9,h=(2.45,4.65,5.5)):
    """north-west watch tower: a tall bastion of stone with two long slits in each face, three floors of brick that draw in upwards and a painted lookout on top"""
    F,N=H.Scene(),H.Scene(); X=site['w']/2-.02; zb=site['lo']-.5; rc=.7; xs=(-1.45,1.45); a,b,c=h; o1=-.42
    row=lambda z,x,w=.27:[slot(v,z,w) for v in x]
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); sl=[Q(x,max(zb+.8,-3.9),.36,-.85) for x in xs]; shell(g,X,d,[(zb,0.,.32-zb*.07,.32,sl,[Q(d/2-rc+x,max(zb+.8,-3.9),.36,-.85) for x in xs])],rc,mat='seongdol',fine=fine,back=.2); belt(g,X,d,rc,.32,-.06,p=.07,h=.13,mat='stone')
        q=(-2.1,-.7,.7,2.1); sd=[d/2-rc+x for x in q]; t=[(1.35,1.62,row(1.35,q),row(1.35,sd))]; shell(g,X,d,around(t,0.05,a,.10,.02),rc,fine=fine); belt(g,X,d,rc,.09,a-.02); T2=[(3.05,3.32,row(3.05,(-1.4,0,1.4)),row(3.05,[d/2-rc+x for x in(-1.4,0,1.4)])),(3.95,4.22,row(3.95,(-2.0,-.7,.7,2.0)),row(3.95,[d/2-rc+x for x in(-2.0,-.7,.7,2.0)]))]; shell(g,X,d,[(p,r,.09+(p-a)/(b-a)*(o1-.09),.09+(r-a)/(b-a)*(o1-.09),u,v) for p,r,u,v in((a+.08,3.62,*T2[0][2:]),(3.62,b,*T2[1][2:]))],rc,fine=fine); belt(g,X,d,rc,o1,b-.02)
        shell(g,X,d,[(b+.08,c,o1-.03,o1-.05,row(b+.28,(-2.1,-1.3,-.4,.4,1.3,2.1),.2),row(b+.28,[d/2-rc+x for x in(-2.1,-1.3,-.4,.4,1.3,2.1)],.2))],rc,fine=fine); rim(g,X,d,rc,o1-.05,c+.02,.55,b); belt(g,X,d,rc,o1-.05,c-.03,p=.05,h=.08); deck(g,outline(X,d,rc,o1-.5),b+.1,'slab')
        W=frame((X,0,0),(-1,0,0),(0,-1,0),(0,0,1.)); L=2*X; m=[(z0,z1,y0,y1) for z0,z1,y0,y1 in((-.3,a,.10,.10),(a,b,.09,o1),(b,c,o1,o1-.05))]   # the side towards the walk, with an arched door
        for i,(z0,z1,y0,y1) in enumerate(m):
            k=(y0-y1)/(z1-z0); w0=frame((X,.1,0)-np.array([0,-1.,0])*(k*z0),(-1,0,0),(0,-1,0),np.array([0,-k,1.])); hs=[Q(X-.35,-.05,1.35,1.85,.67)] if i==0 else [slot(X+v,z0+(.5 if i<2 else .24)) for v in(-1.9,0,1.9)] if i==1 else []
            e0,e1=y0,y1; Y.wall(g,w0,0,L,z0,z1,hs,'jeondol',.3) if fine or i==0 else Y.quad(g,w0,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),'jeondol')
            for s,x0 in((-1,0.),(1,L)): V=[(x0,0,z0),(x0+s*e0,0,z0),(x0+s*e1,0,z1),(x0,0,z1)]; Y.quad(g,w0,*(V if s>0 else [V[1],V[0],V[3],V[2]]),'jeondol')
        box(g,(.35,-.32,.9),(1.4,.08,1.9),0,I['maroon']); Y.ring(g,frame((X,.1,0),(-1,0,0),(0,-1,0),(0,0,1.)),X-.35,1.18,.69,1.08,-90,90,13,['brownbrick','jeondol'],.03)
        v=S.g('lookout'); z=c-.15
    ph=2.62; w,dd=4.5,4.5; W=T((0,-d/2+.05,c-.55)); P=crown(F,N,dict(ROOF,w=w,d=dd,nx=2,ny=2,roof='pal',col=1.95,over=1.3,front='OO',back='OO',side='OO',orn=0),W)
    for S,fine in((F,False),(N,True)):
        for k in range(4):
            U=W@T(rz=k*np.pi/2)@T((0,-dd/2-.02,0))
            for x in(-w/4,w/4): box(S.g('lookout'),(x,.02,.85),(w/2-.22,.06,1.5),0,I['maroon'],T=U); [taeguk(S.g('lookout'),U@T((0,-.01,0)),x+e,1.02,.27,fine) for e in(-.52,.52)]
    return F,N,[pt('gongsimdon',0,-d-.2,3.6),pt('hyeonan',xs[0],-d-.7,-2.2),pt('chongan',.7,-d-.15,1.5),pt('posa',0,-d/2-dd/2-.1,c+.45),pt('jeondol',-1.9,-d-.1,2.95)]
# ---------------------------------------------------------------- pavilions
_H=None
def board(g,W,words,w,h,board_='blackmetal',ink='white',frame_='green',lean=.22,e=None):
    """name board: characters run from right to left, their outlines taken from an open font (hanja.json)"""
    global _H
    if _H is None: import json,os; _H=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hanja.json')))
    B=W@T(rx=lean); box(g,(0,0,0),(w,.07,h),0,I[board_],.5,T=B); f=.10; [box(g,(0,-.03,k*(h/2+f/2)),(w+2*f,.12,f),0,I[frame_],.5,T=B) for k in(-1,1)]; [box(g,(k*(w/2+f/2),-.03,0),(f,.12,h),0,I[frame_],.5,T=B) for k in(-1,1)]; n=len(words); e=e or min(w/n*.86,h*.80)
    for i,c in enumerate(words):
        cx=w/2-w/n*(i+.5)
        for part in _H[c]:
            t,A=tri(np.array(part[0]),[np.array(q) for q in part[1:]]); V=np.c_[A[:,0]*e+cx,np.full(len(A),-.045),A[:,1]*e]; up=lambda t:t if np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]])>0 else t[::-1]; g.add(V@B[:3,:3].T+B[:3,3],[[int(k) for k in up(x)] for x in t],None,I[ink],.5)
def grid_(v,n,even): return np.r_[0,np.cumsum(even)]-sum(even)/2 if even else np.linspace(-v/2,v/2,n+1)
def raised(F,N,spec,W,lift,wall=None,stone=0.,post=.17,floor=True,sides='1111',tall=0.,socle=0.):
    """pavilion whose floor stands on posts. lift: height of the floor, wall: masonry between the posts, stone: height of the tapering stones under them, sides: which sides get the masonry (front, right, back, left), tall: how far the posts reach down below the ground line"""
    X,Y_=grid_(spec['w'],spec['nx'],spec.get('along')),grid_(spec['d'],spec['ny'],spec.get('across')); P=crown(F,N,dict(ROOF,pads=False,**spec),W@T((0,0,lift)))
    for S,fine in((F,False),(N,True)):
        g=S.g('stand'); m=M()
        for i,x in enumerate(X):
            for j,y in enumerate(Y_):
                if 0<i<len(X)-1 and 0<j<len(Y_)-1 and not fine: continue
                if stone: lathe(m,[(post*1.75,-.3),(post*1.7,0.),(post*1.25,stone)],8 if stone>.5 else 4,I['granite'],c=(x,y,0),smooth=False,rot=np.pi/8 if stone>.5 else np.pi/4)
                lathe(m,[(post,stone-(tall if not stone else 0)),(post,lift)],8 if fine else 5,I['red'],c=(x,y,0),cap=False)
        a,b=spec['w']/2,spec['d']/2; e=post+.10
        if floor: box(m,(0,0,lift-.07),(2*a+2*e,2*b+2*e,.10),0,I['timber']); [box(m,(0,k*(b+e*.55),lift-.20),(2*a+2*e,.10,.24),0,I['red']) for k in(-1,1)]; [box(m,(k*(a+e*.55),0,lift-.20),(.10,2*b+2*e,.24),0,I['red']) for k in(-1,1)]
        if wall:
            for k,U,L in((0,frame((-a,-b,0),(1,0,0),(0,1,0),(0,0,1.)),2*a),(1,frame((a,-b,0),(0,1,0),(-1,0,0),(0,0,1.)),2*b),(2,frame((a,b,0),(-1,0,0),(0,-1,0),(0,0,1.)),2*a),(3,frame((-a,b,0),(0,-1,0),(1,0,0),(0,0,1.)),2*b)):
                if sides[k]=='1': Y.quad(m,U,(0,0,-max(tall,.3)),(L,0,-max(tall,.3)),(L,0,lift-.30),(0,0,lift-.30),wall)
        if socle: H.ashlar(m,E4,-a-.75,a+.75,-b-.75,b+.75,-1.2,.02,'granite','slab')
        g.merge(m,W)
    return P
def mask(g,W,x,z,s=1.,fine=True):
    """red devil's face with white horns painted on a shutter to frighten the enemy"""
    y=-.022; n=14 if fine else 7; a=np.linspace(0,2*np.pi,n+1)[:-1]; el=lambda cx,cz,rx,rz:np.c_[x+(cx+np.cos(a)*rx)*s,z+(cz+np.sin(a)*rz)*s]; Y.poly(g,W,el(0,0,.17,.30),y,'white'); Y.poly(g,W,el(0,0,.15,.28),y-.006,'orangered')
    if fine: [Y.poly(g,W,el(q*.065,.10,.045,.055),y-.012,'white') for q in(-1,1)]; [Y.poly(g,W,el(q*.065,.10,.022,.03),y-.018,'blackmetal') for q in(-1,1)]; Y.poly(g,W,el(0,-.13,.10,.045),y-.012,'white'); Y.poly(g,W,el(0,-.14,.075,.018),y-.018,'blackmetal'); [Y.poly(g,W,np.array([(x+q*.05*s,z+.26*s),(x+q*.10*s,z+.24*s),(x+q*.20*s,z+.50*s)]),y-.004,'white') for q in(-1,1)]
def po(site,d=6.6,spec=None,lift=1.25,ph=1.15,doors=None,mat='granitebed',flags=0,colour='blackmetal',sign='red'):
    """guard house on a bastion: a roofed floor for the soldiers behind a brick breastwork with gun holes. doors: 'mask' shuts it with painted shutters"""
    F,N=H.Scene(),H.Scene(); mt='seongdol'
    for S,fine in((F,False),(N,True)):
        X=bastion(S,fine,site,d,over='jeondol',ph=ph,unit=9.,mat=mt,holes=6 if d>8 else 4,sill=.35,rc=.28); g=S.g('wall'); steps(g,X*.45,-.45+.1,1.2,5,lift/5.5,.30) if False else [H.ashlar(g,E4,X*.18,X*.18+1.25,-.55+.30*i,-.55+.30*(i+1),-.1,lift-lift/5*(i+1)+.02,'granite','slab') for i in range(5)]
    spec=dict(dict(w=2*X-1.7,d=d-2.2,nx=2,ny=3,roof='pal',col=2.15,over=1.25,front='RR',back='RO',side='RRR',orn=0),**(spec or {})); W=T((0,-d/2-.12,0)) if not spec.pop('long',False) else T((0,-d/2-.12,0),rz=np.pi/2); P=raised(F,N,spec,W,lift,wall='jeondol')
    if doors:
        for S,fine in((F,False),(N,True)):
            g=S.g('doors'); a,b=spec['w']/2,spec['d']/2; X_,Y_=grid_(spec['w'],spec['nx'],spec.get('along')),grid_(spec['d'],spec['ny'],spec.get('across')); z0,z1=lift+.02,lift+spec['col']-.25
            for U,B in((W@frame((0,-b,0),(1,0,0),(0,1,0),(0,0,1.)),X_),(W@frame((0,b,0),(-1,0,0),(0,-1,0),(0,0,1.)),X_),(W@frame((a,0,0),(0,1,0),(-1,0,0),(0,0,1.)),Y_),(W@frame((-a,0,0),(0,-1,0),(1,0,0),(0,0,1.)),Y_)):
                for p,q in zip(B[:-1],B[1:]):
                    p,q=p+.17,q-.17; box(g,((p+q)/2,.05,(z0+z1)/2),(q-p,.06,z1-z0),0,I['green'],T=U); box(g,((p+q)/2,.0,z0+.45),(q-p,.05,.10),0,I['greendk'],T=U); k=max(2,int((q-p)/.44))
                    for i in range(k): c=p+(q-p)*(i+.5)/k; mask(g,U,c,z0+1.12,1.,fine); fine and box(g,(c+(q-p)/k/2,.01,(z0+z1)/2),(.03,.05,z1-z0),0,I['greendk'],T=U)
    return F,N,P+[pt('poru_po',0,-d-.45,ph*.55),pt('chongan',X*.5,-d-.42,.5)]
def gakru(spec,lift=1.35,wall='jeondol',stone=0.,socle=0.,stair=(0,1),board_=None,sides='1111',tall=.4):
    """corner pavilion where the wall turns: a look-out with a railed floor on tall posts"""
    F,N=H.Scene(),H.Scene(); P=raised(F,N,spec,E4,lift,wall,stone,sides=sides,socle=socle,tall=tall)
    for S,fine in((F,False),(N,True)):
        g=S.g('stand'); x,k=stair; b=spec['d']/2+.25; n=5; [box(g,(x,k*(b+.28*(i+.5)),lift-lift/n*(i+1)+.03),(1.15,.30,.05),0,I['maroon']) for i in range(n)]
        for s in(-1,1): V=np.array([(x+s*.58,k*b,lift),(x+s*.58,k*(b+.28*n),0.),(x+s*.58,k*(b+.28*n),-.12),(x+s*.58,k*b,lift-.26)]); V=np.r_[V,V+[s*.05,0,0]]; g.add(V,[[0,1,2,3],[7,6,5,4],[4,5,1,0],[3,2,6,7],[3,2,1,0],[4,5,6,7]],None,I['red'],.5)
        if board_: board(g,T((0,-spec['d']/2-.55,lift+spec['col']-.05)),board_,1.9,.62)
    return F,N,P+[pt('gakru',0,-spec['d']/2-.3,lift-.2)]
def jangdae(spec,name='華城將臺',tiers=((1.0,.42),(2.1,.36)),bw=2.0,bh=.72,board_z=5.6,board_y=1.75,steps_=3,pave='slab',finial=False):
    """command post of the general: tall posts on stone drums under broad eaves, on a stone terrace"""
    F,N=H.Scene(),H.Scene(); import landmarks as L; hs=sum(h for _,h in tiers); P=crown(F,N,dict(ROOF,**spec),T((0,0,hs))); a,b=spec['w']/2,spec['d']/2
    for S,fine in((F,False),(N,True)):
        g=S.g('terrace'); z=hs
        for i,(e,h) in enumerate(tiers): H.ashlar(g,E4,-a-e,a+e,-b-e,b+e,z-h-(1.6 if i==len(tiers)-1 else .1),z,'granite',pave); z-=h
        e=tiers[-1][0]; [[H.ashlar(g,E4,x-.9,x+.9,-b-e-.34*(i+1),-b-e-.34*i,-.6,hs-hs/steps_*(i+1)+.0,'granite','slab') for i in range(steps_)] for x in((0,) if spec['nx']<5 else(-a*.6,0,a*.6))]
        if name: board(S.g('board'),T((0,-board_y,hs+board_z)),name,bw,bh)
        if finial: lathe(S.g('finial'),[(r,finial+hs+z) for r,z in((.36,-.10),(.38,.22),(.22,.34),(.20,.46),(.34,.62),(.35,.84),(.19,1.0),(.14,1.10),(.24,1.26),(.22,1.42),(.10,1.55),(.14,1.68),(.03,2.1))],14 if fine else 7,I['clay'])
    return F,N,P+[pt('jangdae',0,-b-.4,hs+2.6)]
# ---------------------------------------------------------------- towers of brick that stand on their own plan
def prism(g,P,z0,z1,o0,o1,mat='jeondol'): P=np.asarray(P,float); m=mitre(P,True); k=(o0-o1)/(z1-z0); skirt(g,P,z0,z1,k,mat,True,o=o1)
def teeth(g,P,z,h,t,spans,mat='jeondol',top='disc',holes=(),closed=True,fine=True):
    """tall merlons that stand on the edge of a tower: P its outline, spans [(start, end)] along it"""
    P=np.asarray(P,float); Q_=np.r_[P,P[:1]] if closed else P; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q_,axis=0),axis=1))]
    def at(s): i=int(np.clip(np.searchsorted(L,s,side='right')-1,0,len(L)-2)); d=(Q_[i+1]-Q_[i])/(L[i+1]-L[i]); return Q_[i]+d*(s-L[i]),np.array([d[1],-d[0]])
    for a,b in spans:
        cut=[a]+[l for l in L if a+.05<l<b-.05]+[b]; out=[]; inn=[]
        for j,s in enumerate(cut):
            p,n=at(s-1e-4 if j==len(cut)-1 else s+1e-4); n2=at(s-1e-3)[1] if 0<j<len(cut)-1 else n; m=n+n2; m=m/max((m@m)/2,.3); out.append(p); inn.append(p-m*t)
        ring=np.array(out+inn[::-1]); skirt(g,ring,z,z+h,0.,mat,True); deck(g,ring,z+h,top); ledge(g,ring,z+h-.05,.05,.08,top,0,True)
def gongsim_ne(site=None,r=6.05,h=(3.35,5.15,6.45),lo=-1.2,open_=0.):
    """round watch tower: two rings of brick with a spiral way up between them, gun holes at three heights and a pavilion over the core. The door is in front"""
    F,N=H.Scene(),H.Scene(); a_,b_,c_=h
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); n=48 if fine else 24; A=-np.pi/2+np.arange(n)/n*2*np.pi+np.pi/n; P=np.c_[np.cos(A),np.sin(A)]*r; seg=2*np.pi*r/n
        for z0,z1,o0,o1,rows in((lo,a_,.22,.04,((1.45,n//8,2),(0,0,0))),(a_,b_,.0,.0,((a_+.65,n//8,0),))):
            for i in range(n):
                p,q=P[i-1],P[i]; u=(q-p)/np.linalg.norm(q-p); m=np.array([u[1],-u[0]]); k=(o0-o1)/(z1-z0); zz=np.array([*(-m*k),1.]); W=frame(np.array([*p,0])+np.array([*m,0])*(o0+k*z0),(*u,0),(*-m,0),zz); door=z0<0 and i==0 or z0<0 and False; ho=[Q(seg/2,rows[0][0],.26,rows[0][0]+.28)] if rows[0][1] and i%rows[0][1]==rows[0][2] and not (z0<0 and min(i,n-i)<n//10) else []; e=M(); pierced(e,W,seg,z0,z1,ho,'jeondol',fine); 
                for t in e.uv: t[:,0]+=i*seg
                g.merge(e)
        ledge(g,P,a_-.05,.07,.10,'disc',0,True); ledge(g,P,b_-.05,.06,.10,'disc',0,True); L=2*np.pi*r; teeth(g,P,b_,c_-b_,.62,[(L*x+.02,L*y-.02) for x,y in((.30-.25,.45),(.55,.70),(.70,.95))] if False else [(L*.09,L*.44),(L*.47,L*.53),(L*.56,L*.91)],fine=fine); teeth(g,P,b_,.62,.5,[(0,L*.09),(L*.91,L-.02),(L*.44,L*.47),(L*.53,L*.56)])
        q=P*(r-.6)/r; skirt(g,q[::-1],b_-.9,b_+.02,0.,'jeondol',True); deck(g,q,b_-.02,'slab'); inner=P*(3.1/r); skirt(g,inner,b_-1.,b_+.55,0.,'jeondol',True); deck(g,inner,b_+.55,'slab')
        W=frame((0,-r-.12,0),(1,0,0),(0,1,0),(0,0,1.)); d=S.g('door'); m=M(); Y.poly(m,E4,np.r_[[(-.52,0),(.52,0)],Y.head(1.04,1.32,.52,10)],0.,'maroon'); d.merge(m,W@T((0,-.10,0))); Y.ring(d,W,0,1.32,.52,.86,-90,90,11,['greybrick','jeondol'],.16); [box(d,(k*.69,0,.62),(.34,.34,1.30),0,I['jeondol'],T=W) for k in(-1,1)]; taeguk(d,W@T((0,-.10,0)),0,1.0,.40,fine)
        if fine: [box(d,(0,-.115,z),(.98,.02,.05),0,I['iron'],T=W) for z in(.35,1.62)]
    P_=crown(F,N,dict(ROOF,w=3.9,d=3.1,nx=2,ny=1,roof='pal',col=1.75,over=1.35,front='OO',back='OO',side='O',orn=0,crest=True),T((0,.0,b_+.50))); return F,N,P_+[pt('gongsimdon',0,-r-.2,a_+1.1),pt('chongan',r*.62,-r*.80,1.6),pt('jeondol',-r*.6,-r*.85,2.4)]
def bongdon(site,d=4.8,top=3.0,deep=4.6):
    """beacon: a block of brick on a stone foot across the wall, terraces rising inside it towards the front and five round chimneys for smoke signals along its edge"""
    F,N=H.Scene(),H.Scene(); X=site['w']/2; zb=site['lo']-.5; zs=zb+1.9; rc=1.5; b1=zs+(top-zs)*.34; b2=top-.82
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); g_=lambda z,xs:[slot(x,z,.30,.32) for x in xs]; shell(g,X,d,[(zb,zs,.55,.42,[],[])],rc,mat='seongdol',fine=fine,void=False,back=.3)
        shell(g,X,d,around([(b1-1.1,b1-.8,g_(b1-1.1,(-4.6,-1.2,2.2,5.2)),g_(b1-1.1,(1.4,)))],zs,b1,.24,.055),rc,fine=fine,back=.3); shell(g,X,d,around([(b1+.55,b1+.85,g_(b1+.55,(-5.4,-2.4,1.0,4.2)),g_(b1+.55,(.8,2.4))),(b1+1.5,b1+1.8,g_(b1+1.5,(-3.9,-.6,2.6,5.6)),g_(b1+1.5,(1.6,)))],b1,b2,.05,.05),rc,fine=fine,back=.3); shell(g,X,d,[(b2,top,.05,0.,g_(b2+.22,np.arange(-6,6.1,1.5)*(X-rc)/6.2),g_(b2+.22,(.7,1.9)))],rc,fine=fine,back=.3); belt(g,X,d,rc,.10,b1-.03,.3); belt(g,X,d,rc,.06,b2-.03,.3); belt(g,X,d,rc,0.,top-.02,.3,p=.05,h=.10)
        [Y.quad(g,E4,(x-.13,-d-o,z0),(x+.13,-d-o,z0),(x+.13,-d-p,z1),(x-.13,-d-p,z1),'dark') for x in(-X*.36,X*.12) for z0,z1,o,p in((zs+.3,b1-.05,.42,.13),(b1+.08,b2-.6,.24,.13))]
        for i,(y0,y1,z) in enumerate(((-d+.55,-d+2.0,top-.95),(-d+2.0,-d+3.4,top-1.75),(-d+3.4,deep,.02))): H.ashlar(g,E4,-X+.55,X-.55,y0,y1,-.8,z,'jeondol','slab'); [box(g,(0,y1-.05,z+.03),(2*X-1.1,.22,.09),0,I['disc']) if i<2 else None]
        for k in(-1,1):   # side walls come down in steps towards the city
            for y0,y1,z in((-d+.55,-1.2,top),(-1.2,1.4,top-.75),(1.4,deep,1.55)): H.ashlar(g,E4,*sorted((k*(X-.02),k*(X-.60))),y0,y1,-1.0 if y1<0 else max(site['li'],-2.)-.5,z,'jeondol'); box(g,(k*(X-.31),(y0+y1)/2,z+.05),(.72,y1-y0+.06,.10),0,I['disc'])
        Y.wall(g,frame((X,deep,0),(-1,0,0),(0,-1,0),(0,0,1.)),0,2*X,max(site['li'],-2.)-.5,1.55,[Q(X-1.2,-.02,1.05,1.36,.52)] if True else [],'jeondol',.5); box(g,(0,deep-.28,1.60),(2*X+.1,.70,.10),0,I['disc']); box(g,(1.2,deep-.45,.65),(1.0,.08,1.4),0,I['maroon']); Y.quad(g,E4,(X,deep-.56,1.55),(-X,deep-.56,1.55),(-X,deep-.56,0),(X,deep-.56,0),'jeondol')
        c=S.g('chimneys')
        for i in range(5):
            x=(i-2)*(X-1.15)/2; y=-d+1.02; z=top-.98; h=3.15; pr=[(.86,-.1),(.89,h*.18),(.86,h*.45),(.77,h*.72),(.62,h*.90),(.48,h*.97),(.34,h),(.33,h-.5)]; lathe(c,pr if fine else pr[::2]+pr[-2:-1],14,I['jeondol'],c=(x,y,z)); U=frame((x,y+.87,z),(-1,0,0),(0,-1,0),(0,0,1.)); box(c,(0,.10,1.05),(.36,.24,.72),0,I['dark'],T=U); [box(c,(k*.21,.09,1.05),(.07,.26,.80),0,I['timber'],T=U) for k in(-1,1)]
            c.add(np.array([(x+np.cos(t)*.33,y+np.sin(t)*.33,z+h-.12) for t in np.arange(10)*np.pi/5]),[list(range(10))],None,I['dark'],.5)
    return F,N,[pt('bongdon',0,-d-.3,b1+.3),pt('hwadu',(X-1.15)/2,-d+.2,top+1.2),pt('chongan',X*.4,-d-.2,b2+.4)]
def nodae_ne(site,d=5.4,h=3.75):
    """crossbow platform: brick on a stone foot, two blocks beside the steps at the back and a five-sided front with deep notches"""
    F,N=H.Scene(),H.Scene(); X=site['w']/2; zb=site['lo']-.5
    A=np.array([(-X,.1),(-X-.9,-d*.62),(-X*.55,-d),(X*.55,-d),(X+.9,-d*.62),(X,.1)])
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); skirt(g,A,zb,-.25,.05,'seongdol',o=.24); ledge(g,A,-.28,.24+.05,.10,'stone',0); skirt(g,A,-.2,1.75,.045,'jeondol',o=.10); ledge(g,A,1.70,.15,.10,'disc',0); skirt(g,A,1.78,2.45,.02,'jeondol',o=.04); deck(g,A,2.0,'slab')
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; l=L[-1]; e=1.55; sp=[(.05,l*.13),(l*.13+.35,l*.27)]; sp+=[(l*.27+.35,l*.42),(l*.42+.35,l*.58-.35),(l*.58,l*.73-.35),(l*.73,l*.87-.35),(l*.87,l-.05)]; teeth(g,A,2.42,h-2.42,.62,sp,closed=False,fine=fine)
        for k in(-1,1): x0,x1=sorted((k*.72,k*(X+.55))); H.ashlar(g,E4,x0-.08,x1+.08,-.6,2.35,-.8,.52,'seongdol','stone'); B=np.array([(x0,-.6),(x1,-.6),(x1,2.3),(x0,2.3)]); skirt(g,B,.5,1.75,.03,'jeondol',True,o=.05); ledge(g,B,1.70,.12,.10,'disc',0,True); skirt(g,B,1.78,h,.02,'jeondol',True); deck(g,B,h,'disc'); ledge(g,B,h-.05,.04,.08,'disc',0,True)
        for i in range(7): H.ashlar(g,E4,-.72,.72,2.3-.36*(i+1)+.72,2.3-.36*i+.72,-.6,.02+.28*(i+1),'granite','slab')
        [flag(S.g('flags'),(k*X*.6,-d+1.3,2.0),.5,'navy','red',h=4.6,fine=fine,seed=31+k) for k in(-1,1)]
    return F,N,[pt('nodae',0,-d-.2,1.2),pt('jeondol',X*.9,-d*.7-.3,2.2)]
def nodae_w(site=None,r=(3.25,2.62),h=(3.1,4.55)):
    """eight-sided crossbow platform: battered brick with ribs of granite at the corners, seven merlons and a flight of steps"""
    F,N=H.Scene(),H.Scene(); A=np.pi/8+np.arange(8)*np.pi/4; c=np.cos(np.pi/8); P=lambda q:np.c_[np.cos(A),np.sin(A)]*q/c; a,b=r; h0,h1=h
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); H_=P(a+.12); skirt(g,H_,-1.,.28,.0,'granite',True); deck(g,H_,.28,'slab'); V0,V1=P(a),P(b); s=0
        for i in range(8):
            j=(i+1)%8; p,q,u,v=V0[i],V0[j],V1[i],V1[j]; l0,l1=np.linalg.norm(q-p),np.linalg.norm(v-u); g.add(np.array([(*p,.28),(*q,.28),(*v,h0),(*u,h0)]),[[0,1,2,3]],[[(s-l0/2,.28),(s+l0/2,.28),(s+l1/2,h0),(s-l1/2,h0)]],I['jeondol'],.5); s+=l0+.4
            for (k0,k1),(t0,t1) in zip(((p,u),),((.17,.17),)): n0,n1=k0/np.linalg.norm(k0),k1/np.linalg.norm(k1); w=np.array([-n0[1],n0[0]]); g.add(np.array([(*(k0+n0*.03-w*t0-n0*t0*.41),.28),(*(k0+n0*.03),.28),(*(k0+n0*.03+w*t0-n0*t0*.41),.28),(*(k1+n1*.03-w*t1-n1*t1*.41),h0),(*(k1+n1*.03),h0),(*(k1+n1*.03+w*t1-n1*t1*.41),h0)]),[[0,1,4,3],[1,2,5,4]],None,I['granite'],.6)
        ledge(g,V1,h0-.05,.07,.10,'disc',0,True); L=np.linalg.norm(V1[1]-V1[0]); deck(g,V1,h0+.02,'slab'); teeth(g,V1*1.02,h0,.55,.5,[(L*.0+.01,8*L*1.02*.70),(8*L*1.02*.80,8*L*1.02-.02)]); q=L*1.02; teeth(g,V1*1.02,h0+.5,h1-h0-.5,.5,[(q*(i+.72),q*(i+1.36)) for i in(0,1,2,3,4,6)]+[(q*7.0+.72*q,q*8-.01),(0.01,q*.36)],fine=fine)
        for i in range(9): H.ashlar(g,E4,-.75,.75,-a-.2-.30*(9-i)+.55,-a-.2-.30*(8-i)+.55 if i<8 else -b+.4,-.8,h0/9*(i+1),'granite','slab')
        for k in(-1,1): V=np.array([(k*.75,-b+.1,h0+.5),(k*.75,-a-.2-2.4,.6),(k*.75,-a-.2-2.4,-.5),(k*.75,-b+.1,-.5)]); V=np.r_[V,V+[k*.38,0,0]]; g.add(V,[[0,1,2,3],[7,6,5,4],[3,2,1,0],[4,5,6,7],[4,5,1,0],[0,1,5,4],[1,2,6,5],[5,6,2,1]],None,I['jeondol'],.5)
    return F,N,[pt('nodae',a*.8,-a*.55,1.6),pt('jeondol',0,a-.3,2.0,(0,1,0))]
def ammun(site,d=.9,aw=1.75,ah=2.3,top=1.9,round_=False,deep=4.2,floor=None,roof=None):
    """postern: a small arched gate hidden in a fold of the wall, its outside faced with brick"""
    F,N=H.Scene(),H.Scene(); X=max(site['w']/2,1.9); f=site['lo'] if floor is None else floor
    for S,fine in((F,False),(N,True)):
        g=S.g('wall')
        for W,z0,z1 in((frame((-X,-d,f),(1,0,0),(0,1,0),(0,0,1.)),-.5,top-f),(frame((X,deep,f),(-1,0,0),(0,-1,0),(0,0,1.)),-.5,top-f-.5)):
            Y.wall(g,W,0,2*X,z0,z1,[Q(X,-.4,aw,ah,aw/2)],'jeondol',.5); Y.ring(g,W,X,ah-aw/2,aw/2,aw/2+.36,-90,90,13,['stone','granite'],.04); [H.ashlar(g,W,*sorted((X+k*(aw/2),X+k*(aw/2+.42))),-.045,.4,-.4,.95,'granite') for k in(-1,1)]; [Y.quad(g,W,(X-k*0+k*(aw/2+.02)-.0,.5,-.4),(X+k*(aw/2+.02),deep+d-.5,-.4),(X+k*(aw/2+.02),deep+d-.5,ah-aw/2),(X+k*(aw/2+.02),.5,ah-aw/2),'granite') for k in(-1,1)]
        a=np.linspace(np.pi,0,9); v=np.array([[(np.cos(t)*(aw/2+.02),y,f+ah-aw/2+np.sin(t)*(aw/2+.02)) for t in a] for y in(-d+.45,deep-.45)]); grid(g,v,I['granite'],flip=True); grid(g,v,I['granite']); box(g,(0,(deep-d)/2,f-.12),(aw+.2,deep+d,.2),0,I['slab'])
        [H.ashlar(g,E4,*sorted((k*X,k*(aw/2+.05))),-d+.45,deep-.45,f-.5,top-.7,'jeondol','soil') for k in(-1,1)]; H.ashlar(g,E4,-X,X,-d+.45,deep-.45,f+ah+.1,top-1.2 if top-1.2>f+ah+.2 else f+ah+.4,'jeondol','slab'); [box(g,(k*(aw/2-.06),.35,f+(ah-.35)/2),(.09,aw/2-.05,ah-.45),0,I['maroon']) for k in(-1,1)]
        if round_: t=np.linspace(np.pi,0,13); q=np.r_[np.c_[np.cos(t)*1.35,np.sin(t)*1.35+top],[(1.35,top-.1),(-1.35,top-.1)]]; m=M(); extrude(m,q,.62,I['jeondol'],T=T((0,-d+.31,0))); g.merge(m); m=M(); extrude(m,np.r_[np.c_[np.cos(t)*1.45,np.sin(t)*1.45+top],np.c_[np.cos(t[::-1])*1.33,np.sin(t[::-1])*1.33+top]],.74,I['plaster'],T=T((0,-d+.31,0))); g.merge(m)
        H.ashlar(g,E4,-X,X,-d,-d+.62,top-1.3,top,'jeondol','disc'); ledge(g,[(-X,-d),(X,-d)],top-.03,.05,.09,'disc',0)
        for k in(-1,1): H.ashlar(g,E4,*sorted((k*X,k*(X-.5))),-d,deep,-.4,top-.45,'jeondol','disc')
    P=crown(F,N,dict(ROOF,**roof),T((0,(deep-d)/2,top-1.2))) if roof else []
    return F,N,P+[pt('ammun',0,-d-.05,f+ah+.2),pt('jeondol',X*.75,-d-.05,f+ah+.5)]
# ---------------------------------------------------------------- outer wall of the gates
def resample(P,n):
    P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=np.linspace(0,L[-1],n+1); return np.c_[np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])],L[-1]
def smooth_(P,k=2):
    P=np.asarray(P,float)
    for _ in range(k): P=np.r_[P[:1],np.array([q for a,b in zip(P[:-1],P[1:]) for q in(a*.75+b*.25,a*.25+b*.75)])[1:-1],P[-1:]]
    return P
def ongseong(outer,inner,h=5.6,ph=1.5,slits=4,inside='jeondol',lean=.045,ends=(False,False),rail=1.0,floor='soil',unit=2.75,gap=.72,foot=-.7,flags=(),base=.55):
    """half round wall that shields a gate: brick outside with tall slits, a walk between two breastworks. outer, inner: its two outlines in the same direction, the outside on the right"""
    F,N=H.Scene(),H.Scene(); t=.62
    for S,fine in((F,False),(N,True)):
        g=S.g('wall'); O=smooth_(outer); J=smooth_(inner); lo=np.linalg.norm(np.diff(O,axis=0),axis=1).sum(); n=max(4,int(lo/(1.05 if fine else 1.8))); O,l=resample(O,n); J,_=resample(J,n); m=mitre(O); at_=set(np.round((np.arange(slits)+.6)/(slits+.2)*n).astype(int)); s=0.
        skirt(g,O,foot,base,.02,'seongdol',o=h*lean+.10); ledge(g,O,base-.04,h*lean+.12,.06,'stone',0)
        for i in range(n):
            p,q=O[i],O[i+1]; w=np.linalg.norm(q-p); V=[(*(p+m[i]*(h-base)*lean),base),(*(q+m[i+1]*(h-base)*lean),base),(*q,h),(*p,h)]; u=(q-p)/w; nn=np.array([u[1],-u[0]])
            if i in at_:
                z0,z1=h*.42,h*.80; f=lambda x,z:(*((p+m[i]*(h-z)*lean)*(1-x)+(q+m[i+1]*(h-z)*lean)*x),z); e=.15/w; Vs=[f(0,base),f(.5-e,base),f(.5+e,base),f(1,base),f(1,h),f(.5+e,h),f(.5-e,h),f(0,h),f(.5-e,z0),f(.5+e,z0),f(.5+e,z1),f(.5-e,z1)]; U=[(s+x*w,z) for x,z in((0,base),(.5-e,base),(.5+e,base),(1,base),(1,h),(.5+e,h),(.5-e,h),(0,h),(.5-e,z0),(.5+e,z0),(.5+e,z1),(.5-e,z1))]; fs=[[0,1,6,7],[2,3,4,5],[1,2,9,8],[11,10,5,6]]; g.add(np.array(Vs),fs,[[U[k] for k in x] for x in fs],I['jeondol'],.5); B=np.array([(np.array(Vs[k])-np.array([*nn,0])*.35) for k in(8,9,10,11)]); g.add(np.r_[np.array([Vs[k] for k in(8,9,10,11)]),B],[[4,5,6,7],[0,4,7,3],[5,1,2,6],[0,1,5,4]],None,[I['dark'],I['jeondol'],I['jeondol'],I['granite']],.5)
            else: g.add(np.array(V),[[0,1,2,3]],[[(s,base),(s+w,base),(s+w,h),(s,h)]],I['jeondol'],.5)
            s+=w
        ledge(g,O,h-.03,.07,.10,'disc',0); skirt(g,J[::-1],foot,h,.02,inside); ledge(g,J[::-1],h-.03,.05,.10,'stone' if inside!='jeondol' else 'disc',0)
        a=np.linspace(0,1,2); k=len(O); g.add(np.r_[np.c_[O,np.full(k,h)],np.c_[J,np.full(k,h)]],[[i,i+1,k+i+1,k+i] for i in range(k-1)],None,I[floor],.5)
        Po=O-m*t/2; Pi=J+mitre(J)*.27; skirt(g,O,h,h+ph*.52,0.,'jeondol',s0=0.); skirt(g,(O-m*t)[::-1],h,h+ph*.52,0.,'jeondol'); g.add(np.r_[np.c_[O,np.full(k,h+ph*.52)],np.c_[O-m*t,np.full(k,h+ph*.52)]],[[i,i+1,k+i+1,k+i] for i in range(k-1)],None,I['disc'],.5); parapet(g,Po[::2] if fine else Po[::2],h+ph*.50,unit=unit,gap=gap,h=ph*.62,t=t,mat='jeondol',fine=fine,holes=1,sill=.12,size=(.22,.24)); rail and parapet(g,Pi[::2],h,unit=99,gap=0.01,h=rail,t=.50,mat='jeondol',fine=False,holes=0)
        for e,i in((ends[0],0),(ends[1],-1)):
            if not e: continue
            p,q=(J[0],O[0]) if i==0 else (O[-1],J[-1]); skirt(g,[p,q],foot,h,.02,inside if inside!='jeondol' else 'jeondol',o=0.); parapet(g,[p+(q-p)*.0,q],h,unit=99,gap=.01,h=rail+.15,t=.5,mat='jeondol',fine=False,holes=0)
        for j,(x,c_,g_) in enumerate(flags): p=O[int(x*(len(O)-1))]; flag(S.g('flags'),(*(p*.86+J[int(x*(len(J)-1))]*.14),h),.5,c_,g_,h=4.4,fine=fine,seed=41+j)
    i=len(O)//2; return F,N,[pt('ongseong',*(O[i]+m[i]*.3),h*.35,(*m[i],0)),pt('hyeonan',*(O[min(at_,key=lambda x:abs(x-i*.6)) if at_ else i]+m[i]*.3),h*.62,(*m[i],0))]
def ongmun(w=9.9,d=6.0,top=7.6,aw=4.5,ah=5.15,h=5.6,spec=None):
    """gate in the middle of the outer wall: an arch through a taller block of brick, five water spouts over it against fire, a small roofed look-out on top"""
    F,N=H.Scene(),H.Scene(); X=w/2; Y0,Y1=-d/2,d/2
    for S,fine in((F,False),(N,True)):
        g=S.g('wall')
        for k,(W,z1) in enumerate(((frame((-X,Y0,0),(1,0,0),(0,1,0),(0,0,1.)),top),(frame((X,Y1,0),(-1,0,0),(0,-1,0),(0,0,1.)),top-.4))):
            Y.wall(g,W,0,w,.55,ah+1.0,[Q(X,.55,aw,ah,aw/2)],'jeondol',.5); Y.wall(g,W,0,w,-.7,.55,[Q(X,-.6,aw,.549)],'seongdol',.5); Y.ring(g,W,X,ah-aw/2,aw/2,aw/2+.58,-90,90,15,['granite','stone'],.05); [H.ashlar(g,W,*sorted((X+q*aw/2,X+q*(aw/2+.60))),-.055,.4,-.6,ah-aw/2,'granite') for q in(-1,1)]
            if k==0: Y.wall(g,W,0,w,ah+1.0,z1,[Q(X+(i-2)*1.02,top-1.02,.34,top-.68,.169) for i in range(5)] if fine else [],'jeondol',.4); box(g,(X,-.04,top-1.22),(6.2,.12,.09),0,I['disc'],T=W); box(g,(X,-.04,top-.48),(6.2,.12,.09),0,I['disc'],T=W)
            else: Y.quad(g,W,(0,0,ah+1.),(w,0,ah+1.),(w,0,z1),(0,0,z1),'jeondol')
        a=np.linspace(np.pi,0,15); v=np.array([[(np.cos(t)*(aw/2+.01),y,ah-aw/2+np.sin(t)*(aw/2+.01)) for t in a] for y in(Y0+.4,Y1-.4)]); grid(g,v,I['granite']); [Y.quad(g,E4,*[(k*(aw/2+.01),y,z) for y,z in(((Y0+.4),-.3),((Y1-.4),-.3),((Y1-.4),ah-aw/2),((Y0+.4),ah-aw/2))][::-k],'granite') for k in(-1,1)]; [box(g,(k*(aw/2-.10),Y0+1.1+aw/4,(ah-.5)/2),(.12,aw/2,ah-.5),0,I['maroon']) for k in(-1,1)]; box(g,(0,0,-.08),(aw+.4,d+1.,.16),0,I['slab'])
        [H.ashlar(g,E4,*sorted((k*X,k*(X-.55))),Y0,Y1,h-1.2,top-.25,'jeondol','disc') for k in(-1,1)]; H.ashlar(g,E4,-X+.55,X-.55,Y0+.5,Y1-.45,h,ah+.6 if ah+.6>h else h+.2,'jeondol','slab'); ledge(g,[(-X,Y0),(X,Y0)],top-.03,.06,.10,'disc',0); ledge(g,[(X,Y1),(-X,Y1)],top-.43,.06,.10,'disc',0); H.ashlar(g,E4,-X,X,Y0,Y0+.55,h,top,'jeondol','disc'); H.ashlar(g,E4,-X,X,Y1-.5,Y1,h,top-.4,'jeondol','disc')
        for k in(-1,1): H.ashlar(g,E4,*sorted((k*X,k*(X+.9))),Y0+.12,Y0+.75,h,top-.75,'jeondol','disc')   # the breastwork steps up to the gate
    P=crown(F,N,dict(ROOF,**dict(dict(w=6.6,d=3.0,nx=3,ny=1,roof='woo',col=2.35,over=1.55,front='OOO',back='OOO',side='O',orn=0,crest=True),**(spec or {}))),T((0,.15,top-1.55)))
    return F,N,P+[pt('ongseongmun',0,Y0-.1,ah+.3),pt('oseongji',1.02,Y0-.05,top-.85),pt('jeondol',-X*.8,Y0-.05,3.2)]
def sungmun(name,hall,sign,**k):
    """main gate of the fortress with its name board"""
    import rampart as R; F,N,P=R.citygate(hall,**k); y,z,w,h=sign; [board(S.g('board'),T((0,-y,z)),name,w,h) for S in(F,N)]; return F,N,P
# ---------------------------------------------------------------- roofs that run into each other
def joined(F,N,halls,W=E4):
    """pavilions standing in each other's way under one sheet of roofs: halls [(spec, x, y, quarter turns)] with their eaves at one height. Of whatever lies above the posts only what belongs to the highest roof over that spot is kept"""
    import landmarks as L, place as PL; K=[]
    for spec,x,y,q in halls:
        sp=dict(ROOF,**spec); t=H.tier(PL.spec_hall(sp),sp.get('base',0.)); w=T((x,y,0),rz=q*np.pi/2); K.append((L.hall(sp),w,np.linalg.inv(w),t))
    def height(k,p):
        t=K[k][3]; q=p[:,:2]@K[k][2][:2,:2].T+K[k][2][:2,3]; x,y=np.abs(q[:,0]),np.abs(q[:,1]); a,b=H.dims(t,0)[2:],H.dims(t,1)[2:]; z=H.surf(t,*a,x,y); e=H.surf(t,*b,y,x); z=np.where(x>t.XG,np.minimum(z,e),z); return np.where((x>a[0])|(y>a[1]),-9.,z)
    P=[]
    for k,(h,w,_,t) in enumerate(K):
        for S,Q_ in zip((F,N),h[:2]):
            fine=S is N; lim=t.zc1+.02 if fine else t.zb
            def lose(p): z=height(k,p); return (p[:,2]>lim)&(np.max([height(j,p)-(1e-3 if j<k else -1e-3) for j in range(len(K)) if j!=k],0)>z+(.12 if fine else .5))
            for nm,m in L.full(Q_):
                if not m.v: continue
                V=np.concatenate(m.v)@w[:3,:3].T+w[:3,3]; c=np.array([V[f].mean(0) for f in m.f]); i=np.nonzero(~lose(c))[0]; o=M(); o.v=[V@W[:3,:3].T+W[:3,3]]; o.n=len(V); [setattr(o,n,[getattr(m,n)[j] for j in i]) for n in('f','uv','mat','rnd','sm')]; len(i) and S.g(nm+'_p').merge(o)
            for nm,q in Q_.inst.items():
                A=w@np.concatenate(q); A=A[~lose(A[:,:3,3])]; len(A) and S.put(nm,W@A)
            S.lib.update(Q_.lib)
        P+=[(a,(W@w@np.r_[np.asarray(p,float),1])[:3],(W@w)[:3,:3]@np.asarray(n,float)) for a,p,n in h[2]] if k==0 else []
    return P,[(w,t) for _,w,_,t in K]
def posts(g,at,z0,z1,r=.16,fine=True,stone=0.):
    for x,y in at: stone and H.ashlar(g,E4,x-r*1.5,x+r*1.5,y-r*1.5,y+r*1.5,z0-.2,z0+stone,'granite'); lathe(g,[(r,z0+stone),(r,z1)],9 if fine else 5,I['red'],c=(x,y,0),cap=False)
def apron(g,a,b,z,mat='jeondol',z0=0.,holes=()):
    """wall of brick between two points, its face on the line, the outside on the right; its foot stands at z0"""
    a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a); u=(b-a)/l; Y.wall(g,frame((*a,0),(*u,0),(-u[1],u[0],0),(0,0,1.)),0,l,z0,z,list(holes),mat,.4)
def banghwa(ground=0.,terrace=1.23,lift=2.62):
    """pavilion over the pond at the head of the spur: three roofs that meet at right angles over a railed floor on brick walls, a finial where the ridges cross, a stone terrace with steps in the angle"""
    F,N=H.Scene(),H.Scene(); b=2.9; X0,X1,X2,X3=-4.25,-1.35,1.55,4.05; Y0,Y1,Y2,Y3=-4.85,-1.95,.95,3.85; Ys=-1.25; col=2.35
    base=dict(roof='pal',col=col,over=1.95,orn=0,cr=.15,lift=.8,pads=False)
    halls=[(dict(base,w=Y3-Y0,d=X1-X0,nx=3,ny=1,front='OOR',back='RRR',side='R|R'),(X0+X1)/2,(Y0+Y3)/2,1),   # west wing, its gable to the south
           (dict(base,w=X3-X1,d=Y3-Ys-.6,nx=2,ny=2,along=(X2-X1,X3-X2),front='OR',back='RR',side='RR|OO',crest=False),(X1+X3)/2,(Ys+Y3-.6)/2,0),
           (dict(base,w=Y3-Y1,d=X2-X1,nx=2,ny=1,front='OO',back='OO',side='O|O'),(X1+X2)/2,(Y1+Y3)/2,1)]
    P,K=joined(F,N,halls,T((0,0,lift))); w,t=K[1]; zr=float(H.surf(t,*H.dims(t,0)[2:],0,0))+lift
    for S,fine in((F,False),(N,True)):
        g=S.g('stand'); fl=[(X0,X1,Y0,Y3),(X1,X3,Ys,Y3-.6),(X1,X2,Y1,Y3)]
        for x0,x1,y0,y1 in fl: box(g,((x0+x1)/2,(y0+y1)/2,lift-.06),(x1-x0+.36,y1-y0+.36,.12),0,I['timber']); H.ashlar(g,E4,x0+.4,x1-.4,y0+.4,y1-.4,-2.6,lift-.2,'dark')
        run=[((X0,Y0),(X1,Y0),0.),((X1,Y0),(X1,Y1),terrace),((X1,Y1),(X2,Y1),terrace),((X2,Y1),(X2,Ys),terrace),((X2,Ys),(X3,Ys),terrace),((X3,Ys),(X3,Y3-.6),0.),((X3,Y3-.6),(X2,Y3-.6),0.),((X2,Y3),(X0,Y3),0.),((X0,Y3),(X0,Y0),0.)]
        for i,(p,q,z) in enumerate(run):
            p,q=np.array(p,float),np.array(q,float); l=np.linalg.norm(q-p); u=(q-p)/l; m=np.array([u[1],-u[0]]); apron(g,p+m*.02,q+m*.02,lift-.30,z0=z-.5 if i in(0,1,2,3,4) else -2.6,holes=[Q(l/2+.1,.05,1.08,1.72,.54)] if i==0 else []); box(g,(0,0,0),(l+.2,.20,.26),0,I['red'],T=frame((*((p+q)/2+m*.06),lift-.20),(*u,0),(-u[1],u[0],0),(0,0,1.)))
        posts(g,[(X0,Y0),(X1,Y0),(X0,Y1),(X0,Y2),(X0,Y3)],0.,lift,fine=fine,stone=.12); posts(g,[(X1,Y1),(X2,Y1),(X2,Ys),(X3,Ys)],terrace,lift,fine=fine,stone=.12); posts(g,[(X3,(Ys+Y3-.6)/2),(X3,Y3-.6),(X2,Y3),(X1,Y3)],0.,lift,fine=fine,stone=.12)
        D=frame((0,Y0-.02,0),(1,0,0),(0,1,0),(0,0,1.)); c=(X0+X1)/2+.1; Y.ring(g,D,c,1.18,.54,.98,-90,90,15,['greybrick','jeondol'],.05); [box(g,(c+k*.76,-.03,.60),(.42,.10,1.2),0,I['jeondol'],T=D) for k in(-1,1)]; box(g,(c,.30,.86),(1.04,.07,1.72),0,I['maroon'],T=D); taeguk(g,D@T((c,.265,0)),0,1.12,.33,fine)
        tx0,tx1,ty0,ty1=X1+.05,X3-.15,Y0-.12,Ys+.3; H.ashlar(g,E4,tx0,tx1,ty0,ty1,-2.8,terrace,'granite','slab')   # terrace: granite frame with panels of brick
        for a_,b_ in((tx0+.35,.55),(2.25,tx1-.35)): Y.quad(g,frame((0,ty0,0),(1,0,0),(0,1,0),(0,0,1.)),(a_,-.012,.30),(b_,-.012,.30),(b_,-.012,terrace-.30),(a_,-.012,terrace-.30),'jeondol')
        for z,h_,p in((terrace-.13,.15,.10),(.02,.16,.07)): box(g,((tx0+tx1)/2,ty0-p/2+.2,z+h_/2-.02),(tx1-tx0+2*p,.4+p,h_),0,I['stone'])
        [H.ashlar(g,E4,.70,2.10,ty0-.31*(i+1),ty0-.31*i+.02,-.7,terrace-terrace/5*(i+1)+.02,'granite','slab') for i in range(4)]; [H.ashlar(g,E4,tx1+.30*i-.02,tx1+.30*(i+1),-3.4,-2.3,-.7,terrace-terrace/4*(i+1)+.02,'granite','slab') for i in range(3)]
        n=6; sx=-.55; [box(g,(sx,Y1-.24*(i+.5)-.1,lift-(lift-terrace)/n*(i+1)+.04),(1.0,.26,.05),0,I['red']) for i in range(n)]
        for k in(-1,1): V=np.array([(sx+k*.52,Y1-.05,lift+.05),(sx+k*.52,Y1-.24*n-.15,terrace+.10),(sx+k*.52,Y1-.24*n-.15,terrace-.02),(sx+k*.52,Y1-.05,lift-.32)]); V=np.r_[V,V+[k*.06,0,0]]; g.add(V,[[0,1,2,3],[7,6,5,4],[4,5,1,0],[3,2,6,7],[3,2,1,0],[4,5,6,7]],None,I['red'],.5)
        if fine:   # crosses of mortar in the brick of the west wall
            c_=M(); [box(c_,(x,-.004,z),(w_,.012,h_),0,I['plaster'],.5) for x,z,w_,h_ in((0,0,.11,.34),(0,0,.30,.115))]; S.lib['sipja']=('m',c_); U=frame((X0-.02,Y3,0),(0,-1,0),(1,0,0),(0,0,1.)); S.put('sipja',[U@T(((j+.5+(i%2)*.5)*.50,0,.35+i*.235)) for i in range(8) for j in range(int((Y3-Y0)/.5)-1) if abs(((j+.5+(i%2)*.5)*.50)%b-0)>.28 and abs(((j+.5+(i%2)*.5)*.50)%b-b)>.28])
        lathe(S.g('finial'),[(.42,zr+.30),(.40,zr+.52),(.22,zr+.60),(.20,zr+.72),(.34,zr+.92),(.36,zr+1.12),(.22,zr+1.34),(.14,zr+1.42),(.22,zr+1.58),(.20,zr+1.74),(.07,zr+1.92),(.03,zr+2.15)],14 if fine else 7,I['clay'],c=((X1+X2)/2,(Ys+Y3-.6)/2,0)); board(S.g('board'),T((-.05,Y1-1.05,lift+col+.02)),'訪花隨柳亭',1.7,.46,frame_='cap')
    return F,N,P+[pt('banghwa',(X0+X1)/2,Y0-.3,lift+.5),pt('jeolbyeongtong',(X1+X2)/2,(Ys+Y3)/2-.6,zr+1.2),pt('gidan',2.9,Y0-.3,terrace*.6),pt('jeondol',X1+.2,Y0+1.2,1.7,(1.,0,0))]
# ---------------------------------------------------------------- water gates
def arches(S,fine,L,D,top,lo,xs,r,spring,lv,keen=True,face='seongdol'):
    """low bridge of round arches: xs middles of the arches, r half width, spring height of the springing, lv foot of the piers"""
    g=S.g('bridge')
    for k,W in((0,frame((-L/2,-D/2,0),(1,0,0),(0,1,0),(0,0,1.))),(1,frame((L/2,D/2,0),(-1,0,0),(0,-1,0),(0,0,1.)))):
        X=[(L/2+x if k==0 else L/2-x) for x in xs]; Y.wall(g,W,0,L,lo,top,[Q(x,lv-.6,2*q,spring+q,q) for x,q in zip(X,r)],face,.4); [Y.ring(g,W,x,spring,q,q+.50,-90,90,13,['granite','stone'],.05) for x,q in zip(X,r)]
        for x,q in zip(X,r): [H.ashlar(g,W,*sorted((x+s*q,x+s*(q+.46))),-.055,.35,lv-.5,spring,'granite') for s in(-1,1)]
        for h,p,d in((top-.02,.12,.17),(top-.42,.05,.20)): box(g,(L/2,-p/2+.1,h+d/2-.02),(L,.2+p,d),0,I['stone'],T=W)
    n=11 if fine else 7; a=np.linspace(np.pi,0,n)
    for x,q in zip(xs,r):
        v=np.array([[(x+np.cos(t)*(q+.01),y,spring+np.sin(t)*(q+.01)) for t in a] for y in(-D/2+.35,D/2-.35)]); grid(g,v,I['granite']); [Y.quad(g,E4,*[(x+k*(q+.01),y,z) for y,z in((-D/2+.35,lv-.6),(D/2-.35,lv-.6),(D/2-.35,spring),(-D/2+.35,spring))][::-k],'granite') for k in(-1,1)]
    e=np.r_[-L/2+.5,xs,L/2-.5]
    if keen:   # pointed noses of the piers upstream
        for x0,x1,q0,q1 in zip(xs[:-1],xs[1:],r[:-1],r[1:]): a_,b_=x0+q0+.05,x1-q1-.05; m=M(); extrude(m,np.array([(a_,D/2-.1),(b_,D/2-.1),(b_,D/2+.35),((a_+b_)/2,D/2+1.15),(a_,D/2+.35)]),spring+.55-(lv-.6),I['granite']); g.merge(m,T((0,0,lv-.6)))
def hwahong(L=31.,D=9.6,h=3.35,lift=1.28):
    """north water gate: seven arches over the stream, a pavilion on them behind a wall of patterned brick, breastworks beside it"""
    F,N=H.Scene(),H.Scene(); xs=(np.arange(7)-3)*3.74; r=np.where(np.arange(7)==3,1.38,1.25); yp=-D/2+.62+2.4
    spec=dict(w=10.5,d=4.8,nx=3,ny=2,along=(3.3,3.9,3.3),roof='pal',col=2.55,over=1.85,front='RRR',back='RRR',side='RR',orn=0,cr=.17,pads=False); P=crown(F,N,dict(ROOF,**spec),T((0,yp,lift)))
    for S,fine in((F,False),(N,True)):
        arches(S,fine,L,D,0.,-h-1.4,xs,r,-h+1.22,-h); g=S.g('stand'); H.ashlar(g,E4,-L/2,L/2,-D/2+.1,D/2-.1,-.5,0.,'granite','slab')
        a,b=5.25,2.4; X=np.array([-5.25,-1.95,1.95,5.25]); posts(g,[(x,yp+y) for x in X for y in(-b,b)]+[(x,yp) for x in(-a,a)],0.,lift,.18,fine,.62); box(g,(0,yp,lift-.06),(2*a+.36,2*b+.36,.12),0,I['timber']); H.ashlar(g,E4,-a+.4,a-.4,yp-b+.45,yp+b-.4,0.,lift-.2,'dark')
        for s in(-1,1): box(g,(0,yp+s*(b+.03),lift-.20),(2*a+.3,.2,.24),0,I['red']); box(g,(s*(a+.03),yp,lift-.20),(.2,2*b+.3,.24),0,I['red'])
        apron(g,(-a,yp-b),(a,yp-b),lift-.3,z0=0.) if not fine else [apron(g,(p,yp-b),(q,yp-b),lift-.3,z0=0.) for p,q in((-a,X[1]),(X[2],a))]; apron(g,(a,yp-b),(a,yp+b),lift-.3,z0=0.); apron(g,(-a,yp+b),(-a,yp-b),lift-.3,z0=0.); apron(g,(a,yp+b),(-a,yp+b),lift-.3,z0=0.)
        for x in(-3.6,3.6): Y.quad(g,frame((x,yp-b-.02,0),(1,0,0),(0,1,0),(0,0,1.)),(-1.35,0,.10),(1.35,0,.10),(1.35,0,lift-.36),(-1.35,0,lift-.36),'jeondol'); fine and S.put('keypat',[frame((x-1.17+.46*i,yp-b-.03,.14+.40*j),(.46,0,0),(0,1,0),(0,0,.38)) for i in range(6) for j in range(2)])
        if fine:
            S.lib['keypat']=('m',H.meander()); box(g,(0,yp-b+.30,.5),(3.6,.05,.96),0,I['dark']); [box(g,(x,yp-b,.50),(.06,.06,.92),0,I['red']) for x in np.arange(-1.7,1.71,.17)]; [box(g,(0,yp-b-.02,z),(3.6,.08,.09),0,I['red']) for z in(.08,.50,.92)]; [box(g,(x,yp-b-.02,.5),(.12,.10,.95),0,I['red']) for x in(-1.72,-.62,.62,1.72)]
        for q in range(4):   # board shutters folded back against the columns
            A_=T((0,yp,lift),rz=q*np.pi/2); U_=X if q%2==0 else np.array([-b,0.,b]); o=b if q%2==0 else a
            for p,e in zip(U_[:-1],U_[1:]):
                for x,s_ in((p,1),(e,-1)): c=x+s_*(.24+.30); box(g,(c,-o-.02,1.48),(.60,.05,1.16),0,I['jadepaint'],T=A_); fine and [box(g,(c+u,-o-.05,1.48+v),(w_,.02,h_),0,I['frame'],T=A_) for u,v,w_,h_ in((0,.54,.60,.07),(0,-.54,.60,.07),(0,0,.60,.06),(-.27,0,.06,1.16),(.27,0,.06,1.16))]
                box(g,((p+e)/2,-o,2.12),(e-p-.3,.12,.12),0,I['red'],T=A_)
        for s in(-1,1):   # steps at both ends between blocks of granite
            [H.ashlar(g,E4,*sorted((s*(a+.12+.32*i),s*(a+.12+.32*(i+1)))),yp-1.9,yp-.4,0.,lift-lift/5*(i+1)+.02,'granite','slab') for i in range(4)]; m=M(); extrude(m,np.array([(a+.10,0.),(a+1.65,0.),(a+1.65,.42),(a+.95,lift-.02),(a+.10,lift-.02)]),.42,I['granite']); g.merge(m,frame((0,yp-2.35,0),(s,0,0),(0,0,1.),(0,1,0)) if s>0 else frame((0,yp-1.93,0),(s,0,0),(0,0,1.),(0,-1,0)))
            x0,x1=sorted((s*(a+.55),s*(L/2+.1))); parapet(g,[(x1,D/2-.45),(x0,D/2-.45)],0.,unit=9.,gap=.01,h=1.9,t=.72,mat='jeondol',fine=fine,holes=6,sill=.55,size=(.24,.26)); parapet(g,[(s*(a+.62),yp+b-.35),(s*(a+.62),D/2-.4)][::s],0.,unit=9.,gap=.01,h=1.7,t=.5,mat='jeondol',fine=fine,holes=1,sill=.7)
        parapet(g,[(a+.4,D/2-.42),(-a-.4,D/2-.42)],0.,unit=30.,gap=.01,h=1.12,t=.6,mat='jeondol',fine=fine,holes=12,sill=.35,size=(.22,.24)); board(S.g('board'),T((0,yp-b-.95,lift+2.52)),'華虹門',1.95,.62,board_='white',ink='blackmetal',frame_='blackmetal')
    return F,N,P+[pt('hongye',0,-D/2-.1,-h+1.22+1.6),pt('sumun',3.74,-D/2-.1,-h+1.5),pt('meander',-3.6,yp-2.45,.7)]
def weirs(w=22.,drops=((0.,.25,1.55,4),(6.6,1.0,.85,1),(11.6,1.1,.95,1)),end=15.,seed=5,slabs=True):
    """steps of rough stone the stream falls over: drops [(distance from the gate, length of the face, fall, number of steps)], z = 0 at the water above"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)):
        g=S.g('weir'); R=np.random.default_rng(seed); z=0.; y=0.; Pf=[(1.2,-.02),(0.,-.02)]; cut_=[]
        for d,l,f,n in drops:
            Pf.append((-d,z)); 
            for i in range(n): Pf+=[(-d-l*(i+(.55 if n>1 else 1.))/n,z-f/n*(i+1)),(-d-l*(i+1)/n,z-f/n*(i+1)-.01)]
            cut_.append((d,l,f,n,z)); z-=f; Pf.append((-d-l-.02,z-.02))
        Pf.append((-end,z)); Pf=[p for i,p in enumerate(Pf) if i==0 or abs(p[0]-Pf[i-1][0])+abs(p[1]-Pf[i-1][1])>1e-6]; k=int(w/(1.2 if fine else 3.)); xs=np.linspace(-w/2,w/2,k+1)
        for (y0,z0),(y1,z1) in zip(Pf[:-1],Pf[1:]):
            flat=abs(z1-z0)<.05; q=np.array([[(x,y0,z0),(x,y1,z1)] for x in xs])
            if not flat: q[:,1:,1]-=0; q=q+np.stack([np.zeros((k+1,2)),R.normal(0,.03 if fine else 0,(k+1,2)),np.zeros((k+1,2))],-1)
            grid(g,q,I['slateflag' if flat and y0-y1>1. or z0>-1.5 else 'lavastone'],uv=np.stack([np.stack([xs,np.full(k+1,-y0+z0*0)],1),np.stack([xs,np.full(k+1,-y1-(z1-z0))],1)],1)*(1. if flat else 1.9),smooth=False)
        for d,l,f,n,z_ in cut_:   # sheets of falling water, uneven along the lip
            m=S.g('falls'); x=-w/2+.4
            while x<w/2-.6:
                mid=np.exp(-((x-w*.04)/(w*.17))**2) if n>1 else .22+.30*np.sin(x*.7+d); b=R.uniform(.18,.5)+mid*R.uniform(.1,1.3)
                if R.random()<.16+.80*mid:
                    c=min(x+b,w/2-.3); o=.05; st=[(-d+.25,z_+.03)]+[p for i in range(n) for p in((-d-l*(i+.55 if n>1 else i+1)/n-o,z_-f/n*(i+.12)),(-d-l*(i+(.55 if n>1 else 1))/n-o,z_-f/n*(i+1)+.05))]+[(-d-l-R.uniform(.35,.8),z_-f+.03)]; e=R.uniform(-.06,.06,len(st)); v=np.array([[(x+a_,y_,zz) for y_,zz in[st[j]]][0] for j,a_ in enumerate(e)]); u=np.array([(c+a_,*st[j]) for j,a_ in enumerate(e[::-1])]); grid(m,np.stack([v,u],0),I['falls'],smooth=True); grid(m,np.stack([v,u],0),I['falls'],smooth=True,flip=True)
                x+=b+R.uniform(.05,.35)+(1-mid)*R.uniform(.2,1.4)
        if slabs: [box(g,(x_,-4.1+R.uniform(-.1,.1),-drops[0][2]+.10),(.62,.52,.32),R.uniform(-.2,.2),I['granite'],R.random()) for x_ in np.arange(-w/2+.8,w/2-.6,1.05)]
    return F,N,[pt('mulmagi',w*.2,-drops[0][1]-.3,-drops[0][2]*.5)]
def namsu(L=29.4,D=5.9,h=4.35,top=4.5):
    """south water gate, rebuilt in white granite: nine arches under a long gallery of brick with rows of gun holes and a round-headed breastwork"""
    F,N=H.Scene(),H.Scene(); xs=(np.arange(9)-4)*3.1; r=np.full(9,1.18)
    for S,fine in((F,False),(N,True)):
        arches(S,fine,L,D,0.,-h-1.2,xs,r,-h+2.0,-h,keen=False,face='granite'); g=S.g('wall'); y0=-D/2+.12
        W=frame((-L/2,y0,0),(1,0,0),(0,1,0),(0,0,1.)); g_=lambda z,n,o:[Q(L*(i+.5+o)/n,z,.30,z+.26) for i in range(n) if 0<L*(i+.5+o)/n<L-.3]
        for z0,z1,ho in((.1,1.5,g_(.62,18,0.)),(1.5,2.4,g_(1.72,18,.4)),(2.4,top-.9,g_(2.72,14,0.))): Y.wall(g,W,0,L,z0,z1,ho if fine else [],'jeondol',.3)
        fine or [Y.quad(g,W,(q['x']-.15,-.012,q['s']),(q['x']+.15,-.012,q['s']),(q['x']+.15,-.012,q['t']),(q['x']-.15,-.012,q['t']),'dark') for q in g_(.62,18,0.)+g_(1.72,18,.4)]; box(g,(L/2,-.03,2.42),(L,.12,.09),0,I['disc'],T=W); box(g,(L/2,-.05,top-.95),(L,.16,.12),0,I['disc'],T=W)
        n=13; u=L/n; t=np.linspace(np.pi,0,9 if fine else 5)
        for i in range(n): c=-L/2+(i+.5)*u; q=np.r_[[(-u/2+.04,0)],np.c_[np.cos(t)*(u/2-.06),np.sin(t)*.30+.62],[(u/2-.04,0)]][::-1]; m=M(); extrude(m,q,.62,I['jeondol']); g.merge(m,frame((c,y0+.62,top-.88),(1,0,0),(0,0,1.),(0,-1,0))); o=np.r_[np.c_[np.cos(t)*(u/2-.02),np.sin(t)*.34+.62],np.c_[np.cos(t[::-1])*(u/2-.08),np.sin(t[::-1])*.27+.60]][::-1]; m=M(); extrude(m,o,.74,I['disc']); g.merge(m,frame((c,y0+.68,top-.88),(1,0,0),(0,0,1.),(0,-1,0))); Y.quad(g,frame((c,y0-.005,top-.88),(1,0,0),(0,1,0),(0,0,1.)),(-.13,0,.22),(.13,0,.22),(.13,0,.48),(-.13,0,.48),'dark')
        yb=y0+2.6; H.ashlar(g,E4,-L/2,L/2,y0+.3,yb,2.2,2.5,'jeondol','slab'); Y.wall(g,frame((L/2,yb,0),(-1,0,0),(0,-1,0),(0,0,1.)),0,L,.1,2.4,[Q(L*(i+.5)/3,.02,1.1,1.75,.55) for i in range(3)],'jeondol',.4); [box(g,(L/2-L*(i+.5)/3,yb-.35,.88),(1.05,.08,1.7),0,I['maroon']) for i in range(3)]; H.ashlar(g,E4,-L/2,L/2,-D/2+.1,D/2-.1,-.4,.02,'granite','slab')
        parapet(g,[(L/2,D/2-.3),(-L/2,D/2-.3)],0.,unit=40.,gap=.01,h=.95,t=.45,mat='granite',fine=False,holes=0)
        for s in(-1,1): H.ashlar(g,E4,*sorted((s*L/2,s*(L/2+2.4))),-D/2-.5,D/2+.5,-h-1.2,top-1.2,'seongdol','slab'); parapet(g,[(s*(L/2+1.2)-1.2,-D/2-.12),(s*(L/2+1.2)+1.2,-D/2-.12)],top-1.2,unit=9.,gap=.01,h=1.2,mat='jeondol',fine=fine,holes=1)
    return F,N,[pt('hongye',0,-D/2-.1,-h+3.3),pt('sumun',3.1,-D/2-.1,-h+1.8),pt('chongan',L*.25,-D/2-.05,.8),pt('jeondol',-L*.25,-D/2-.05,2.2)]
def stub(w=8.,h=5.2,t=2.4,lo=.6):
    """what is left of the wall beside a gate where the street broke through: faced on both sides, its ends closed"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)): g=S.g('wall'); H.ashlar(g,E4,-w/2,w/2,-t/2,t/2,-lo,h,'seongdol','slab'); box(g,(0,0,h+.05),(w+.16,t+.16,.12),0,I['stone']); parapet(g,[(-w/2,-t/2+.39),(w/2,-t/2+.39)],h+.1,fine=fine); parapet(g,[(w/2,t/2-.25),(-w/2,t/2-.25)],h+.1,fine=fine,h=.7,t=.4,holes=0)
    return F,N,[]
def treads(w=8.4,h=1.2,n=6,go=.34,cheeks=(-1.,-.34,.34,1.)):
    """broad flight up a terrace, parted by low curbs of stone"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,False),(N,True)):
        g=S.g('steps'); [H.ashlar(g,E4,-w/2,w/2,-go*(i+1),-go*i+.02,-.4,h-h/n*(i+1)+.02,'granite','slab') for i in range(n-1)]
        for c in cheeks: m=M(); extrude(m,np.array([(.05,-.3),(.05,h+.10),(-.35,h+.10),(-go*(n-1)-.15,.42),(-go*(n-1)-.42,.30),(-go*(n-1)-.42,-.3)]),.36,I['granite']); g.merge(m,frame((c*w/2-.18,0,0),(0,1,0),(0,0,1.),(1.,0,0)))
    return F,N,[]
def floor(pts,tri,mat='soil'):
    """sheet of ground given by its triangles"""
    F,N=H.Scene(),H.Scene(); V=np.array(pts); T_=[t if np.cross(V[t[1],:2]-V[t[0],:2],V[t[2],:2]-V[t[0],:2])>0 else t[::-1] for t in tri]
    for S in(F,N): S.g('b').add(V,T_,[V[t][:,:2] for t in T_],I[mat],.5)
    return F,N,[]
def fence(line,h=1.75,step=3.4,t=.5,mat='yeojang',foot=0.):
    """low wall of squared stone under a cap of tiles that comes down a slope in level lengths; line: x, y, ground"""
    F,N=H.Scene(),H.Scene(); P=np.asarray(line,float)
    for S,fine in((F,False),(N,True)):
        g=S.g('wall')
        for p,q in zip(P[:-1],P[1:]):
            l=np.linalg.norm(q[:2]-p[:2]); n=max(1,int(round(l/step))); u=(q[:2]-p[:2])/l
            for i in range(n):
                a,b=p+(q-p)*i/n,p+(q-p)*(i+1)/n; z=max(a[2],b[2])+h; W=frame((*a[:2],0),(*u,0),(-u[1],u[0],0),(0,0,1.)); w=l/n; lo=min(a[2],b[2])-.6; H.ashlar(g,W,0,w,-t/2,t/2,lo,z-.35,mat) if mat!='jeondol' else skirt(g,[W[:3,3][:2]+W[:3,0][:2]*x_+W[:3,1][:2]*y_ for x_,y_ in((0,-t/2),(w,-t/2),(w,t/2),(0,t/2))],lo,z-.35,0.,mat,True,s0=(i*w)%40); foot and box(g,(w/2,0,(lo+min(a[2],b[2])+foot)/2),(w+.02,t+.16,min(a[2],b[2])+foot-lo),0,I['granite'],T=W); box(g,(w/2,0,z-.32),(w,t+.10,.07),0,I['disc' if mat!='jeondol' else mat],T=W); box(g,(w/2,0,z-.25),(w+.14,t+.40,.05),0,I['tilec'],T=W); Q_=[(-t/2-.22,z-.27),(-t/2-.20,z-.20),(0,z+.10),(t/2+.20,z-.20),(t/2+.22,z-.27)]; grid(g,np.array([[(x,y,zz) for x in(-.08,w+.08)] for y,zz in Q_]),I['roofpat'],uv=np.array([[(y*1.1/.345,x/.3) for x in(-.08,w+.08)] for y,zz in Q_]),smooth=False); box(g,(w/2,0,z+.12),(w+.12,.20,.14),0,I['ridgetile'],T=W); [box(g,(x,0,z-.12),(.05,t+.2,.24),0,I['plaster' if mat!='jeondol' else 'disc'],T=W) for x in(-.03,w+.03)]
                if fine: S.lib.setdefault('mangwa',('m',H.mangwa())); m=max(2,int(w/.31)); [lathe(g,[(.062,0),(.062,.05)],7,I['tilec'],T=W@frame((w*(j+.5)/m,k*(t/2+.23),z-.235),(1,0,0),(0,0,1.),(0,k*1.,0))) if False else box(g,(w*(j+.5)/m,k*(t/2+.21),z-.235),(.11,.07,.10),0,I['tilec'],T=W) for j in range(m) for k in(-1,1)]
    return F,N,[]
MAKE={'chi':chi,'jeokdae':jeokdae,'poru':poru,'gongsim_nw':gongsim_nw,'po':po,'gakru':gakru,'jangdae':jangdae,'gongsim_ne':gongsim_ne,'bongdon':bongdon,'nodae_ne':nodae_ne,'nodae_w':nodae_w,'ammun':ammun,'ongseong':ongseong,'ongmun':ongmun,'sungmun':sungmun,'banghwa':banghwa,'hwahong':hwahong,'weirs':weirs,'namsu':namsu,'fence':fence,'floor':floor,'stub':stub,'treads':treads}
