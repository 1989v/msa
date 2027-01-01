"""Dumulmeori, the head of land where two rivers meet: the old zelkovas on their mound, the sailing ferry, the floating landing stage in the lotus bay, the shore of piled field stones, the roped paths and the picture frame.
Places come from the map and from the positions the photographs carry; sizes were measured on the photographs.
x east, y north, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from kit import *
from parts import I
from works import pt
from sights import rod,nets
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
# ------------------------------------------------------------------ zelkova
def puffs(lobes,gap,each,r,flat=.55,shell=.50):
    """points for the twigs to reach: loose cushions spread over the skin of a crown made of rounded masses [x, y, z, rx, ry, rz], with sky between them"""
    L=np.array([l[:6] for l in lobes],float); vol=L[:,3]*L[:,4]*L[:,5]; C=[]
    for k in range(6000):
        l=L[r.choice(len(L),p=vol/vol.sum())]; d=unit(r.normal(size=3)); q=(shell**3+(1-shell**3)*r.random())**(1/3); p=l[:3]+l[3:]*d*q
        if (np.linalg.norm((p-L[:,:3])/L[:,3:],axis=1)<shell*.92).any() or (C and np.min(np.linalg.norm(np.array(C)-p,axis=1))<gap): continue
        C.append(p)
    C=np.array(C); q=r.normal(size=(len(C),each,3)); q/=np.linalg.norm(q,axis=2)[...,None]; q*=r.random((len(C),each,1))**.4; k=gap*r.uniform(.42,.66,(len(C),1,1)); return (C[:,None]+q*k*[1,1,flat]).reshape(-1,3)
def reach(N,P,A,step=.44,kill=.60,up=.05,keep=.45,turns=120):
    """a skeleton that grows from the points N (each with the number of its parent) towards the points A, a step at a time, and forks where they pull apart"""
    N=[np.asarray(n,float) for n in N]; P=list(P); A=np.asarray(A,float); D=[unit(N[i]-N[p]) if p>=0 else np.array([0,0,1.]) for i,p in enumerate(P)]
    for _ in range(turns):
        if not len(A): break
        V=np.array(N); t=cKDTree(V); d,i=t.query(A); u=(A-V[i])/np.maximum(d,1e-6)[:,None]; S=np.zeros_like(V); np.add.at(S,i,u); idx=np.unique(i); new=[]
        for j in idx:
            v=unit(unit(S[j])+D[j]*keep+[0,0,up]); q=V[j]+v*step
            if t.query(q)[0]<step*.42: q=V[j]+unit(u[i==j][np.argmin(d[i==j])])*step*.8; v=unit(q-V[j])
            if t.query(q)[0]<step*.30: continue
            new.append((q,j,v))
        if not new: break
        for q,j,v in new: N.append(q); P.append(int(j)); D.append(v)
        A=A[cKDTree(np.array([q for q,_,_ in new])).query(A)[0]>kill]
    return np.array(N),np.array(P)
def girths(N,P,own,tip=.011,e=2.3):
    """radius of every joint: cross sections add up towards the trunk, a limb given by hand keeps at least its own"""
    R=np.zeros(len(N)); kids=np.bincount(P[P>=0],minlength=len(N)); order=np.argsort(-np.arange(len(N)))
    for i in order:
        R[i]=max(R[i]**(1/e) if kids[i] else tip,own[i] if i<len(own) else 0.)
        if P[i]>=0: R[P[i]]+=R[i]**e if not (P[i]<len(own) and i<len(own)) else 0.
    return R
def chains(N,P,R):
    """joints strung together along the thickest child, so that a limb is one smooth tube"""
    kids=[[] for _ in N]; [kids[p].append(i) for i,p in enumerate(P) if p>=0]; out=[]; todo=[(-1,i) for i,p in enumerate(P) if p<0]
    while todo:
        a,i=todo.pop(); c=([a] if a>=0 else [])+[i]
        while kids[i]: k=sorted(kids[i],key=lambda j:-R[j]); todo+=[(i,j) for j in k[1:]]; i=k[0]; c.append(i)
        out.append(c)
    return out
def limbs(g,N,P,R,mat,thin,rich=True,skip=0.):
    """bark over a skeleton; joints thinner than `thin` are left to the leaves"""
    for c in chains(N,P,R):
        q=N[c].copy(); k=R[c].copy()
        if len(c)>1 and P[c[0]]!=-1 or c[0]!=0: k[0]=min(k[0],k[1]*1.35) if len(k)>1 else k[0]
        m=k>=thin; n=len(m) if m.all() else int(np.argmin(m)); n=max(n,2) if k[0]>=thin else 0
        if n<2 or k[:n].max()<skip: continue
        q,k=q[:n],k[:n]
        if n>3: s=gaussian_filter1d(q,.9,axis=0,mode='nearest'); s[0],s[-1]=q[0],q[-1]; q=s
        if not rich and n>3: w=np.unique(np.r_[np.arange(0,n,2),n-1]); q,k=q[w],k[w]
        sides=(11 if k[0]>.26 else 8 if k[0]>.12 else 5 if k[0]>.045 else 3) if rich else (7 if k[0]>.2 else 4 if k[0]>.07 else 3); tubes(g,q,k,sides,mat,.10 if k[0]>.1 else 0.)
def tubes(g,C,R_,n,mat,rough=0.):
    """a limb with the bark pattern running along it in metres"""
    d=np.gradient(C,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; x=np.cross(d[0],(0,1.,0) if abs(d[0][1])<.8 else (1.,0,0)); X=[]
    for t in d: x=x-t*(x@t); x/=np.linalg.norm(x)+1e-9; X.append(x)
    X=np.array(X); Y=np.cross(d,X); a=np.arange(n+1)/n*2*np.pi; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; w=1+rough*(np.sin(a*2+C[0,0]*9)+.6*np.sin(a*3+s[:,None]*1.1+C[0,1]*7))
    grid(g,C[:,None]+(X[:,None]*np.cos(a)[None,:,None]+Y[:,None]*np.sin(a)[None,:,None])*(R_[:,None]*w)[...,None],I[mat],uv=np.stack([np.repeat(s[:,None],n+1,1),np.repeat((a*max(R_[0],.03))[None],len(C),0)],2),smooth=True,flip=False)
def sprays(S,name,seeds,cards,mat,size=(.29,.18),spread=1.0,far=False):
    """a leafy bough end, lying nearly flat and hanging at its tip: fine twigs in two ranks with cards of leaves along them, or for the distance a few larger cards of tufts"""
    for v in range(seeds):
        r=np.random.default_rng(700+v+(40 if far else 0)); m=M(); L=1.05*spread; sag=lambda x:-.20*x*x; ax=lambda x:np.array([x*L,.07*np.sin(x*5+v),sag(x)*L])
        if not far: [rod(m,ax(a),ax(b),.010*(1-.6*a),'zelkbark',3) for a,b in((0,.34),(.34,.68),(.68,1.))]
        def leaf(c,u,w,k,uo=0.): m.add([c-w,c+u*k-w,c+u*k+w,c+w],[[0,1,2,3]],[[(uo,0),(uo+1,0),(uo+1,1),(uo,1)]],I[mat],float(r.uniform(.05,.95)))
        if far:
            for i in range(cards):
                x=r.uniform(.05,1.); s=r.choice((-1,1)); c=ax(x)+np.array([0,s*r.uniform(0,.42)*L*(1.15-x*.6),r.normal()*.16]); k=r.uniform(.62,.92)*spread; n=unit([r.normal()*.55+.35,r.normal()*.75,.75]); u=unit(np.cross(n,r.normal(size=3))); w=np.cross(n,u)*k*.5; leaf(c-u*k*.5,u,w,k,2.)
            S.lib[f'{name}{v}']=('m',m); continue
        T_=[]; n=10
        for j in range(n):
            x=.10+.86*j/(n-1); s=1 if j%2 else -1; a=s*r.uniform(.70,1.05)*(1-.35*x); l=r.uniform(.40,.60)*spread*(1.05-.55*abs(x-.45)); b=ax(x); d=unit([np.cos(a),np.sin(a),r.normal()*.16-.10]); T_.append((b,d,l)); rod(m,b,b+d*l*.9,.005,'zelkbark',3)
        T_.append((ax(.86),unit(ax(1)-ax(.9)),.42*spread)); per=max(1,round(cards/len(T_)))
        for b,d,l in T_:
            for i in range(per):
                t=(i+.15+.5*r.random())/per; p=b+d*l*t-[0,0,.10*t*t*l]; p=p+r.normal(size=3)*[.05,.05,.075]; u=unit(d+r.normal(size=3)*[.55,.55,.30]-[0,0,.18+.40*t]); n_=unit(np.array([0,0,.85])+r.normal(size=3)*.62+d*.25); w=unit(np.cross(n_,u))*size[1]/2*r.uniform(.85,1.15); leaf(p,u,w,size[0]*r.uniform(.85,1.15))
        S.lib[f'{name}{v}']=('m',m)
def leafage(S,N,P,R,name,kinds,twig,lobes,r,scale=(.85,1.2),every=2,thin=.030):
    """boughs of leaves at the ends of a skeleton and along the last of its twigs: each points outwards and hangs the more, the farther out it is"""
    kids=np.bincount(P[P>=0],minlength=len(N)); c0=np.average(np.array([l[:3] for l in lobes],float),0,np.prod(np.array([l[3:6] for l in lobes],float),1)); rad=np.linalg.norm(N[:,:2]-c0[:2],axis=1).max(); X=[[] for _ in range(kinds)]; n=0
    for i in range(len(N)):
        if P[i]<0 or R[i]>thin or (kids[i] and (i*7+P[i])%every): continue
        d=unit(N[i]-N[P[i]]); o=N[i]-c0; o[2]*=.6; u=unit(d*.9+unit(o)*.75+r.normal(size=3)*[.30,.30,.16]-[0,0,.10+.42*min(1,np.linalg.norm(o[:2])/rad)]); z=unit(np.array([0,0,1.])+r.normal(size=3)*.30+unit(o)*.32); y=unit(np.cross(z,u)); z=np.cross(u,y); k=r.uniform(*scale)*twig; X[int(r.integers(kinds))].append(frame(N[i]-d*.10,u*k,y*k*(1 if r.random()<.5 else 1.),z*k)); n+=1
    for v,x in enumerate(X): x and S.put(f'{name}{v}',x)
    return n
def bole(g,stems,roots,cell,mat='zelkbark',seed=3,join=.30,top=99.):
    """stems that have grown together at the foot, one skin over all: stems and roots are lines of [x, y, z, radius]"""
    from scipy.ndimage import gaussian_filter,label
    Q=np.concatenate([np.array(s,float) for s in stems+roots]); lo=(Q[:,:3]-Q[:,3:4]).min(0)-.5; hi=np.minimum((Q[:,:3]+Q[:,3:4]).max(0)+.5,[99,99,top+.3]); lo[2]=max(lo[2],-.7); n=np.ceil((hi-lo)/cell).astype(int)+1; X,Y,Z=np.meshgrid(*[lo[k]+cell*np.arange(n[k]) for k in range(3)],indexing='ij'); r=np.random.default_rng(seed); nz=lambda a,b:(lambda v:(v/v.std()).astype(np.float32))(gaussian_filter(r.normal(size=n).astype(np.float32),(a/cell,a/cell,b/cell)))
    F=np.full(X.shape,-9.,np.float32); own=np.zeros(X.shape,np.int16); pt_=np.stack([X,Y,Z],-1)
    for j,s in enumerate(stems+roots):
        s=np.array(s,float); best=np.full(X.shape,-9.,np.float32)
        for a,b in zip(s[:-1],s[1:]): d=b[:3]-a[:3]; u=np.clip(((pt_-a[:3])@d)/(d@d),0,1); best=np.maximum(best,a[3]+(b[3]-a[3])*u-np.linalg.norm(pt_-a[:3]-u[...,None]*d,axis=3))
        k=join if j<len(stems) else .22; F=np.maximum(F,best)+k*.25*np.maximum(1-np.abs(F-best)/k,0)**2
    F=F+nz(.10,1.1)*.030+nz(.28,.40)*.035; F=np.minimum(F,(top-Z)); L,m=label(F>0); big=np.argmax(np.bincount(L.ravel())[1:])+1; F=np.where((L==big)|(L==0),F,-.02); V,q=nets(F,lo,cell); u_,inv=np.unique(q,return_inverse=True); V=V[u_]; q=inv.reshape(-1,4); S0=[np.array(s,float) for s in stems]
    ax=np.stack([np.stack([np.interp(V[:,2],s[:,2],s[:,k]) for k in(0,1)],1) for s in S0]); w=np.argmin(np.linalg.norm(V[None,:,:2]-ax,axis=2)-np.array([[s[0,3]] for s in S0]),0); o=ax[w,np.arange(len(V))]; th=np.arctan2(V[:,1]-o[:,1],V[:,0]-o[:,0]); tq=th[q]; tq=tq+2*np.pi*np.round((tq[:,:1]-tq)/(2*np.pi)); uv=np.stack([V[q][:,:,2],tq*.62],2); g.add(V,q.tolist(),list(uv),I[mat],.5,True)
def zelkova(stems,lobes,roots=(),low=(),seed=5,gap=2.05,each=17,twig=1.0,cell=.10,skin=.30,label=None,step=.44,kill=.60,join=.16):
    """an old zelkova: stems [x, y, z, radius] from the foot up through the crown, lobes of its crown, low limbs that carry leaves but no part of the bole. The twigs grow from the stems towards the crown by themselves"""
    from scipy.interpolate import PchipInterpolator
    def fine(s,d=.44): s=np.array(s,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s[:,:3],axis=0),axis=1))]; t=np.linspace(0,L[-1],max(3,int(round(L[-1]/d))+1)); return np.c_[[PchipInterpolator(L,s[:,k])(t) for k in range(4)]].T
    st=[fine(s) for s in stems]; lo=[fine(s) for s in low]; r=np.random.default_rng(seed); wob=lambda s:np.c_[s[:,:3]+gaussian_filter1d(np.cumsum(r.normal(size=(len(s),3)),0),2.,axis=0,mode='nearest')*[.05,.05,.02]*np.linspace(0,1,len(s))[:,None],s[:,3]]; st=[wob(s) for s in st]; lo=[wob(s) for s in lo]
    N=[];P=[];own=[]
    for s in st+lo:
        k=len(N); par=-1
        if any(s is l for l in lo) and N: par=int(np.argmin(np.linalg.norm(np.array(N)-s[0,:3],axis=1)))
        for i,q in enumerate(s): N.append(q[:3]); P.append(par if i==0 else k+i-1); own.append(q[3])
    A=puffs(lobes,gap,each,r); N,P=reach(N,P,A,step,kill); R=girths(N,P,own); F_,Ne=H.Scene(),H.Scene(); out=[]
    for S,rich in((F_,False),(Ne,True)):
        g=S.g('b'); big=[s[:max(2,int(np.searchsorted(-s[:,3],-skin))+1)] for s in st]; bole(g,big,[list(q) for q in roots],cell if rich else .22,seed=seed,join=join); q=np.random.default_rng(seed+1); limbs(g,N,P,R,'zelkbark',.016 if rich else .05,rich)
        if rich: sprays(S,'zelk',5,46,'zelkleaf'); n=leafage(S,N,P,R,'zelk',5,twig,lobes,q)
        else: sprays(S,'zelkf',3,7,'zelkleaf',far=True); n=leafage(S,N,P,R,'zelkf',3,twig*1.12,lobes,q,every=3)
        out.append(n)
    print('zelkova joints',len(N),'boughs',out); return F_,Ne,label or []
GREAT=dict(stems=[[(-.45,1.00,-.4,.86),(-.42,.98,1.3,.52),(-.55,1.35,3,.47),(-.75,2.1,5.2,.41),(-.6,2.9,8.2,.32),(-.4,3.6,12,.22),(.1,4.3,15.5,.13),(.3,4.8,18,.06)],
    [(.20,.30,-.4,.90),(.28,.30,1.3,.56),(.40,.42,3,.52),(.55,.55,5.4,.47),(.7,.7,9,.37),(.7,.9,13,.25),(.4,.8,17,.15),(.4,1.0,20.4,.06)],
    [(.55,-.85,-.4,.84),(.62,-.85,1.3,.50),(.85,-1.0,3,.45),(1.25,-1.35,5.4,.39),(1.7,-1.9,9,.30),(2.1,-2.6,13,.19),(2.6,-3.2,16.6,.08)],
    [(-.75,-.60,-.4,.84),(-.82,-.62,1.3,.50),(-1.15,-.85,3,.45),(-1.75,-1.15,5.4,.38),(-2.5,-1.5,9,.28),(-3.3,-1.8,13,.17),(-3.9,-2.0,16.4,.07)],
    [(1.05,.35,-.4,.76),(1.15,.42,1.3,.45),(1.5,.65,3,.40),(2.2,1.0,5.2,.34),(3.2,1.6,8,.26),(4.3,2.3,12,.15),(5.0,2.7,14.8,.07)],
    [(-1.05,.35,-.4,.78),(-1.15,.42,1.3,.46),(-1.55,.75,3,.41),(-2.3,1.3,5.2,.35),(-3.3,2.0,8,.27),(-4.7,2.9,11.5,.16),(-6.0,3.6,14.6,.07)],
    [(.95,-1.95,-.4,.74),(1.0,-2.30,1.,.50),(1.05,-3.4,3.0,.47),(1.15,-5.0,6,.40),(1.0,-6.2,9,.27),(.8,-6.8,11.4,.15),(.7,-7.0,13.0,.06)],
    [(4.3,-3.5,-.4,.58),(4.3,-4.0,.8,.44),(4.35,-5.5,2.6,.39),(4.3,-7.1,4.4,.33),(4.2,-8.5,6.1,.22),(4.0,-9.8,7.8,.09)]],
  low=[[(-.6,1.6,3.9,.24),(-.5,2.9,5.2,.21),(-.5,4.5,6.0,.15),(-.5,6.2,7.0,.08)],[(1.15,-4.8,5.8,.28),(2.2,-6.6,7.9,.20),(3.1,-8.3,10.,.09)],[(4.3,-6.4,3.6,.20),(5.4,-7.9,5.0,.13),(6.3,-9.2,6.2,.06)],[(1.8,.8,4.2,.22),(3.4,.2,6.0,.16),(5.2,-.5,7.8,.07)],[(-1.8,.2,4.4,.22),(-3.5,-.4,6.2,.16),(-5.3,-.6,8.0,.07)]],
  roots=[[(-1.1,1.3,.35,.30),(-2.0,2.1,.0,.20),(-2.9,2.8,-.35,.12)],[(1.3,1.0,.35,.28),(2.2,1.6,.0,.18),(3.0,2.0,-.35,.10)],[(-1.4,-1.0,.35,.30),(-2.4,-1.4,.0,.20),(-3.3,-1.5,-.35,.12)],[(-.3,1.8,.32,.26),(-.2,2.7,.0,.17),(.1,3.4,-.35,.10)],[(1.7,-.4,.35,.28),(2.6,-.6,.0,.18),(3.4,-.9,-.35,.10)]],
  lobes=[(-.5,1.1,16.0,5.4,5.0,5.2),(-4.6,2.8,12.6,3.7,3.7,4.0),(3.7,1.4,11.6,4.3,4.3,4.2),(-.5,1.2,9.0,5.6,4.6,2.7),(1.2,-6.9,9.7,3.9,3.6,3.7),(4.3,-9.4,6.6,2.9,3.0,2.5)])
def greattree(seed=5): return zelkova(**GREAT,seed=seed,label=[pt('zelkovabark',-1.1,-1.3,2.0,(-.6,-.8,0)),pt('zelkovacrown',-2.,-2.,13.5)])
MAKE=dict(greatzelkova=greattree)
