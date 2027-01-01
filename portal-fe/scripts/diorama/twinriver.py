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
from lakegarden import both,lib,_stone,tube
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
# ------------------------------------------------------------------ zelkova
def puffs(lobes,gap,each,r,flat=.55,shell=.40):
    """points for the twigs to reach: loose cushions spread over the skin of a crown made of rounded masses [x, y, z, rx, ry, rz], with sky between them"""
    L=np.array([l[:6] for l in lobes],float); vol=L[:,3]*L[:,4]*L[:,5]; C=[]
    for k in range(6000):
        l=L[r.choice(len(L),p=vol/vol.sum())]; d=unit(r.normal(size=3)); q=(shell**3+(1-shell**3)*r.random())**(1/3); p=l[:3]+l[3:]*d*q
        if (np.linalg.norm((p-L[:,:3])/L[:,3:],axis=1)<shell*.92).any() or (C and np.min(np.linalg.norm(np.array(C)-p,axis=1))<gap): continue
        C.append(p)
    C=np.array(C); q=r.normal(size=(len(C),each,3)); q/=np.linalg.norm(q,axis=2)[...,None]; q*=r.random((len(C),each,1))**.4; k=gap*r.uniform(.46,.74,(len(C),1,1)); return (C[:,None]+q*k*[1,1,flat]).reshape(-1,3)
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
def zelkova(stems,lobes,roots=(),low=(),seed=5,gap=1.55,each=15,twig=1.0,cell=.10,skin=.30,label=None,step=.44,kill=.52,join=.16):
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
GREAT=dict(stems=[[(-.45,1.00,-.4,.86),(-.42,.98,1.3,.52),(-.55,1.35,3,.47),(-.75,2.1,5.2,.41),(-.6,2.9,8.2,.32),(-.4,3.6,12,.22),(.1,4.3,15.5,.09),(.3,4.8,17.4,.03)],
    [(.20,.30,-.4,.90),(.28,.30,1.3,.56),(.40,.42,3,.52),(.55,.55,5.4,.47),(.7,.7,9,.37),(.7,.9,13,.24),(.4,.8,16.6,.10),(.4,1.0,19.6,.03)],
    [(.55,-.85,-.4,.84),(.62,-.85,1.3,.50),(.85,-1.0,3,.45),(1.25,-1.35,5.4,.39),(1.7,-1.9,9,.30),(2.1,-2.6,12.6,.15),(2.5,-3.0,15.2,.04)],
    [(-.75,-.60,-.4,.84),(-.82,-.62,1.3,.50),(-1.15,-.85,3,.45),(-1.75,-1.15,5.4,.38),(-2.5,-1.5,9,.28),(-3.3,-1.8,12.6,.14),(-3.8,-1.9,15.2,.04)],
    [(1.05,.35,-.4,.76),(1.15,.42,1.3,.45),(1.5,.65,3,.40),(2.2,1.0,5.2,.34),(3.2,1.6,8,.26),(4.2,2.2,11.4,.13),(4.7,2.5,13.4,.04)],
    [(-1.05,.35,-.4,.78),(-1.15,.42,1.3,.46),(-1.55,.75,3,.41),(-2.3,1.3,5.2,.35),(-3.3,2.0,8,.27),(-4.5,2.8,11.,.14),(-5.4,3.3,13.2,.04)],
    [(.95,-1.95,-.4,.74),(1.0,-2.30,1.,.50),(1.05,-3.4,3.0,.47),(1.15,-5.0,6,.40),(1.0,-6.2,9,.27),(.8,-6.8,10.8,.13),(.7,-7.0,12.2,.04)],
    [(4.3,-3.5,-.4,.58),(4.3,-4.0,.8,.44),(4.35,-5.5,2.6,.39),(4.3,-7.1,4.4,.33),(4.2,-8.4,5.9,.20),(4.0,-9.4,7.2,.05)]],
  low=[[(-.6,1.6,3.9,.24),(-.5,2.9,5.2,.21),(-.5,4.5,6.0,.15),(-.5,6.2,7.0,.08)],[(1.15,-4.8,5.8,.28),(2.2,-6.6,7.9,.20),(3.1,-8.3,10.,.09)],[(4.3,-6.4,3.6,.20),(5.4,-7.9,5.0,.13),(6.3,-9.2,6.2,.06)],[(1.8,.8,4.2,.22),(3.4,.2,6.0,.16),(5.2,-.5,7.8,.07)],[(-1.8,.2,4.4,.22),(-3.5,-.4,6.2,.16),(-5.3,-.6,8.0,.07)]],
  roots=[[(-1.1,1.3,.35,.30),(-2.0,2.1,.0,.20),(-2.9,2.8,-.35,.12)],[(1.3,1.0,.35,.28),(2.2,1.6,.0,.18),(3.0,2.0,-.35,.10)],[(-1.4,-1.0,.35,.30),(-2.4,-1.4,.0,.20),(-3.3,-1.5,-.35,.12)],[(-.3,1.8,.32,.26),(-.2,2.7,.0,.17),(.1,3.4,-.35,.10)],[(1.7,-.4,.35,.28),(2.6,-.6,.0,.18),(3.4,-.9,-.35,.10)]],
  lobes=[(-.5,1.1,16.0,5.4,5.0,5.2),(-4.6,2.8,12.6,3.7,3.7,4.0),(3.7,1.4,11.6,4.3,4.3,4.2),(-.5,1.2,9.0,5.6,4.6,2.7),(1.2,-6.9,9.7,3.9,3.6,3.7),(4.3,-9.4,6.6,2.9,3.0,2.5)])
def greattree(seed=5): return zelkova(**GREAT,seed=seed,label=[pt('zelkovabark',-1.1,-1.3,2.0,(-.6,-.8,0)),pt('zelkovacrown',-2.,-2.,13.5)])
def fan(h,w,girth,fork,n=6,lean=(0.,0.),seed=3,low=.34,high=.95):
    """stems and crown masses of a zelkova whose trunk parts low down into a fan of limbs: h high, w wide"""
    r=np.random.default_rng(seed); st=[]; lobes=[]; l=np.array(lean,float); H_=h-fork; c=l*fork
    for i in range(n):
        a=2*np.pi*i/n+r.uniform(-.28,.28)+seed*.7; d=np.array([np.cos(a),np.sin(a)]); mid=i==n-1 and n>4; q=w/2*(r.uniform(.12,.22) if mid else r.uniform(.52,.74)); e=girth*(.10 if mid else .44); k=girth*(.62 if n>4 else .70); top=fork+H_*(high-.05 if mid else r.uniform(.60,.80)); p=lambda u,z,rad:(*(c*min(z/fork,1.)+l*max(z-fork,0)*.5+d*u),z,rad)
        st.append([p(e*1.25,-.4,k*1.10),p(e,fork*.35,k*.84),p(e+.04,fork*.92,k*.76),p(e+(q-e)*.24,fork+H_*.16,k*.58),p(e+(q-e)*.56,fork+H_*.36,k*.38),p(q*.86,fork+(top-fork)*.78,k*.17),p(q,top,.03)])
        if not mid: lobes.append((*(c+l*H_*.25+d*w*.27),fork+H_*r.uniform(low+.06,low+.24),w*.235,w*.235,H_*r.uniform(.24,.30)))
    m=c+l*H_*.3; lobes+=[(*m,fork+H_*.62,w*.33,w*.33,H_*.36),(*(m+r.normal(size=2)*w*.05),fork+H_*.80,w*.20,w*.20,H_*.19)]; return dict(stems=st,lobes=lobes)
def fantree(h=13.,w=13.,girth=.62,fork=1.6,n=6,lean=(0.,0.),seed=3,low=.34,label=None,**k): return zelkova(**fan(h,w,girth,fork,n,lean,seed,low),seed=seed,cell=max(.06,min(.10,girth*.16)),label=[pt('zelkovacrown',w*.2,-w*.2,h*.7)] if label else [],**k)
def treerow(at,seed=2):
    """younger zelkovas that stand about: [x, y, z, height, width, form]. Four forms, each one mesh: 1 turns red in autumn, 2 turns olive and gold; -1 picks one by chance"""
    def make(S,g,fine):
        for v in range(4):
            sort=(0,1,2,0)[v]; A=fan(9.,8.6,.17,1.5,5,(0,0),seed+v,low=.24); r=np.random.default_rng(seed+v); m=M(); N=[];P=[];own=[]
            for s in A['stems']:
                k=len(N); s=np.array(s,float); [(N.append(q[:3]),P.append(-1 if i==0 else k+i-1),own.append(q[3])) for i,q in enumerate(s)]
            N,P=reach(N,P,puffs(A['lobes'],1.45 if fine else 1.7,11 if fine else 7,r),.50 if fine else .66,.62 if fine else .85); R=girths(N,P,own); limbs(m,N,P,R,'zelkbark',.02 if fine else .035,False); kids=np.bincount(P[P>=0],minlength=len(N)); c0=np.array([0,0,5.2]); n=0
            for i in range(len(N)):
                if P[i]<0 or R[i]>.05 or (kids[i] and (i%2 if fine else i%3)): continue
                for _ in range(4 if fine else 3): k=r.uniform(.47,.72) if fine else r.uniform(.62,.92); o=unit(N[i]-c0); z=unit(o*.5+r.normal(size=3)*.55+[0,0,.55]); u=unit(np.cross(z,r.normal(size=3))); w=np.cross(z,u)*k*.5; c=N[i]+r.normal(size=3)*[.40,.40,.24]+o*.12; m.add([c-u*k*.5-w,c+u*k*.5-w,c+u*k*.5+w,c-u*k*.5+w],[[0,1,2,3]],[[(2+2*sort,0),(3+2*sort,0),(3+2*sort,1),(2+2*sort,1)]],I['zelkleaf'],float(r.uniform(.05,.95))); n+=1
            S.lib[f'zyoung{v}']=('m',m)
        r=np.random.default_rng(seed); [S.put(f'zyoung{int(k) if k>=0 else v}',[T((x,y,z),rz=r.uniform(0,6.28),s=(w/8.6,w/8.6,h/9.))]) for x,y,z,h,w,k in at for v in[int(r.integers(4))]]
    return (*both(make),[])
# ------------------------------------------------------------------ the ferry and its landing stage
def ferry(turn=0.,yard=40.,l=11.2,b=2.3,seed=4):
    """flat-bottomed river boat with one tall sail of hemp on many battens. z=0 is the water; the bow points along +x before `turn`, `yard`: degrees the sail is swung from the line of the keel"""
    def make(S,g,fine):
        r=np.random.default_rng(seed); W=T(rz=np.radians(turn)); m=M(); n=17 if fine else 9; u=np.linspace(0,1,n); X=(u-.5)*l; w=b/2*(.60+.40*np.sin(np.pi*np.clip(u*.90+.08,0,1))**.8)*np.where(u>.80,1-.42*np.clip((u-.80)/.20,0,1)**1.5,1.); k=-.30+.62*np.clip((u-.72)/.28,0,1)**1.7+.24*np.clip((.16-u)/.16,0,1)**1.4; s=.52+.52*np.clip((u-.45)/.55,0,1)**2+.20*np.clip((.35-u)/.35,0,1)**2; f=w*.66
        for e in(-1,1):
            for j in range(3):   # three broad strakes to a side, each lapped over the one below
                a,c=j/3,(j+1)/3; y=lambda q,o:e*(f+(w-f)*q+o); z=lambda q:k+(s-k)*q; P=np.stack([np.c_[X,y(a,.03),z(a)-.02],np.c_[X,y(c,.015),z(c)]]); grid(g,P,I['umber'],smooth=True,rnd=.3+.2*j,flip=e>0); Q=np.stack([np.c_[X,y(c,.015),z(c)],np.c_[X,y(c,-.05),z(c)]]); grid(g,Q,I['umber'],smooth=False,rnd=.6,flip=e>0); fine and grid(g,np.stack([np.c_[X,y(a,-.05),z(a)],np.c_[X,y(c,-.05),z(c)]]),I['umber'],smooth=True,rnd=.2+.2*j,flip=e<0)
            sweep(g,np.array([(-.05,-.06),(.05,-.06),(.05,.05),(-.05,.05)]),np.c_[X,e*(w-.01),s+.02],I['umber'],rnd=.55)
        grid(g,np.stack([np.c_[X,-f-.02,k],np.c_[X,f+.02,k]]),I['umber'],smooth=False,rnd=.2,flip=False); grid(g,np.stack([np.c_[X,-f,np.maximum(k+.10,-.08)],np.c_[X,f,np.maximum(k+.10,-.08)]]),I['agedwood'],smooth=False,rnd=.4,flip=True)
        for i in(0,-1): V=[(X[i],-f[i],k[i]),(X[i],f[i],k[i]),(X[i],w[i],s[i]),(X[i],-w[i],s[i])]; g.add(V,[[0,1,2,3],[3,2,1,0]],None,I['umber'],.35)
        for q,t in((.30,.16),(.47,.18),(.66,.16),(.86,.20)): i=np.interp(q,u,w); box(g,((q-.5)*l,0,np.interp(q,u,s)-.07),(t,2*i+.24,.11),0,I['umber'],.7)   # thwarts that stick out past the sides
        for j in range(7 if fine else 1): a=(.005+.135*(j+.5)/(7 if fine else 1)-.5)*l; box(g,(a,0,np.interp(a/l+.5,u,s)+.07),(.135*l/(7 if fine else 1)-.012,2*np.interp(a/l+.5,u,w)+.30,.05),0,I['agedwood'],float(r.uniform(.2,.9)))
        for j in range(4 if fine else 1): a=(.88+.10*(j+.5)/(4 if fine else 1)-.5)*l; box(g,(a,0,np.interp(a/l+.5,u,s)-.02),(.10*l/(4 if fine else 1)-.012,2*np.interp(a/l+.5,u,w)-.06,.05),0,I['agedwood'],float(r.uniform(.2,.9)))
        mx=(.53-.5)*l; top=7.0; C=np.array([(mx,0,-.1),(mx,0,3.),(mx-.03,0,5.4),(mx-.05,0,top)]); tubes(g,C,np.array([.105,.095,.078,.06]),9 if fine else 5,'umber'); rod(g,(mx-.05,0,top-.02),(mx-.05,0,top+.07),.085,'umber',7)
        K=T((mx,0,0),rz=np.radians(yard)); q=M(); nb=12; lo,hi=.95,6.15; wd=lambda t:2.55-.30*t; off=lambda t:-.10-.12*t; zz=lambda t:lo+(hi-lo)*t; cloth=M()
        for j in range(nb):   # cloth between two battens bellies a little and creases where it is laced
            t=np.linspace(j/nb,(j+1)/nb,5 if fine else 3); h_=np.linspace(-.5,.5,9 if fine else 3); G=np.stack([np.c_[h_*wd(v)+off(v),np.full(len(h_),.10+.10*np.sin(np.pi*(v*nb-j))*1.)+.05*np.cos(h_*9+j),zz(v)+h_*(.10+.10*v)+(-.035*np.abs(np.sin(h_*19+j))*(1-abs(2*(v*nb-j)-1)) if fine else 0)] for v in t]); uv=np.stack([np.c_[(h_+.5)*wd(v),np.full(len(h_),v*nb)] for v in t]); grid(cloth,G,I['ferrysail'],uv,smooth=True,rnd=float(r.uniform(.2,.8)))
        q.merge(cloth)
        for j in range(nb+1): v=j/nb; a=wd(v)/2+(.22 if j==nb else .11); e=.10+.10*v; rod(q,(-a+off(v),.07,zz(v)-e*a/wd(v)),(a+off(v),.07,zz(v)+e*a/wd(v)),.030 if j==nb else .019,'umber',5 if fine else 3)
        for e in(-1,1): rod(q,(e*wd(0)/2+off(0),.09,lo),(e*wd(1)/2+off(1),.09,hi),.012,'umber',3)
        g.merge(q,K)
        if fine:
            for a,bz in(((.97-.5)*l,np.interp(.97,u,s)),((.08-.5)*l,np.interp(.08,u,s)+.1)): tubes(g,np.array([(mx-.05,0,top-.25),((mx+a)/2,0,(top+bz)/2-.10),(a,0,bz)]),np.full(3,.010),3,'bark')
            for y,a0 in((.45,-3.9),(-.35,-3.6)): tubes(g,np.array([(a0,y,.62),(a0+2.5,y*.6,.66),(a0+4.4,y*.3,.72)]),np.array([.035,.03,.028]),5,'agedwood')   # sculls laid along the thwarts
            for i in range(3): a=np.linspace(0,2*np.pi,13); tubes(g,np.c_[3.6+np.cos(a)*(.24-.03*i),np.sin(a)*(.24-.03*i),np.full(13,.98+.035*i)],np.full(13,.022),4,'canvas')
        X_=[]
        for o in(g,): V=np.concatenate(o.v); o.v=[V@W[:3,:3].T]
    F,N=both(make); c,s_=np.cos(np.radians(turn)),np.sin(np.radians(turn)); return F,N,[pt('ferrysail',.34*c-.5*s_,.34*s_+.5*c,4.2)]
def landing(l=10.5,w=5.6,turn=0.,gang=((5.25,0,.45),(12.5,3.,1.2)),pole=(1.,-3.3),seed=6):
    """stage of planks on rows of floats with a black rail round it, a gangway to the bank and the pole it rides on. z=0 is the water, x along the stage, rail open on the side +y"""
    def make(S,g,fine):
        r=np.random.default_rng(seed); W=T(rz=np.radians(turn)); m=M(); k=.45
        def fl(b): box(b,(0,0,.02),(.96,.96,.50),0,I['postdark'],.4); [box(b,(x,y,.30),(.22,.22,.07),0,I['postdark'],.6) for x in(-.48,.48) for y in(-.48,.48)]
        lib(S,'float_',fl); X=[(x,s*(w/2-.1)) for x in np.arange(-l/2+.5,l/2,1.0) for s in(-1,1)]+[(s*(l/2-.1),y) for y in np.arange(-w/2+1.1,w/2-.9,1.0) for s in(-1,1)]; S.put('float_',[W@T((x,y,0)) for x,y in X])
        nn=int(w/.145) if fine else 6; [box(m,(0,-w/2+w*(i+.5)/nn,k-.03),(l,w/nn-.008,.06),0,I['deckwood'],float(r.uniform(.25,.8))) for i in range(nn)]
        h=1.02; runs_=[[(-l/2,w/2),(-l/2,-w/2),(l/2,-w/2),(l/2,-1.15)],[(l/2,1.15),(l/2,w/2),(1.6,w/2)],[(-1.2,w/2),(-l/2,w/2)]]
        for q in runs_:
            for a,b in zip(q[:-1],q[1:]):
                a,b=np.array(a,float),np.array(b,float); L=np.hypot(*(b-a)); n=max(1,round(L/1.75))
                for z in(h,.70,.38): rod(m,(*a,k+z),(*b,k+z),.026 if z==h else .015,'blackmetal',5 if fine else 3)
                for i in range(n+1): p=a+(b-a)*i/n; box(m,(*p,k+h/2),(.055,.055,h),0,I['blackmetal'],.4)
        a,b=np.array(gang[0],float),np.array(gang[1],float); d=b-a; L=np.linalg.norm(d); x=d/L; y=unit(np.cross((0,0,1.),x)); G=frame(a,x,y,np.cross(x,y)); nb=int(L/.15) if fine else 1; [box(m,(L*(i+.5)/nb,0,.0),(L/nb-.01,1.9,.05),0,I['deckwood'],float(r.uniform(.25,.8)),T=G) for i in range(nb)]
        for s in(-1,1):
            box(m,(L/2,s*.96,-.06),(L,.10,.20),0,I['umber'],.4,T=G); [rod(m,*[(G@[u,s*.96,z,1])[:3] for u in(L-1.9,L)],.022,'brownrail',5) for z in(h,.12)]; [box(m,(L-1.9+i*.19,s*.96,h/2),(.04 if i%5 else .07,.03 if i%5 else .07,h),0,I['brownrail'],.5,T=G) for i in range(11)]
        [box(m,(u,0,-.34),(.86,1.7,.50),0,I['tubeblue'],.4,T=G) for u in np.arange(.7,L*.62,1.1)]
        g.merge(m,W); px,py=pole or (0,0); q=M(); tubes(q,np.array([(px,py,-1.2),(px+.06,py-.05,2.6),(px+.20,py-.12,5.9)]),np.array([.10,.085,.06]),7,'umber'); tubes(q,np.array([(px+.17,py-.1,5.2),(px-.5,py+1.,2.8),(px-.9,py+1.4,1.2)]),np.full(3,.012),3,'canvas'); pole and g.merge(q,W)
        if fine:
            t=np.linspace(0,2*np.pi,15); [tubes(q2,np.c_[np.cos(t)*.27,np.full(15,0.),np.sin(t)*.27],np.full(15,.09),7,'blackmetal') or g.merge(q2,W@T((x,-w/2-.52,.28))) for x in(l/2-.5,l/2-1.6) for q2 in[M()]]
    return (*both(make),[])
# ------------------------------------------------------------------ stones, mound, fences
def _ball(n):
    """directions spread evenly over a ball, and the triangles between them"""
    from scipy.spatial import ConvexHull
    k=np.arange(n)+.5; z=1-2*k/n; a=np.pi*(1+5**.5)*k; V=np.c_[np.cos(a)*np.sqrt(1-z*z),np.sin(a)*np.sqrt(1-z*z),z]; F=ConvexHull(V).simplices; c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return V,np.where((c*V[F].mean(1)).sum(1)[:,None]>0,F,F[:,::-1])
def _block(m,r,mat,n=90):
    """a weathered field stone in the unit box: a few flat faces that run into one another over worn edges, with knocks out of them"""
    V,F=_ball(n); k=11; N=np.r_[np.eye(3),-np.eye(3),unit_(r.normal(size=(k,3)))]; h=np.r_[r.uniform(.40,.52,6),r.uniform(.44,.60,k)]; N=unit_(N+r.normal(size=N.shape)*.24); q=np.clip(V@N.T,1e-3,None)/h; R=(q**24).sum(1)**(-1/24); w=sum(np.cos(V@d*f+p)*a for d,f,p,a in zip(unit_(r.normal(size=(5,3))),(4,6,9,13,17),r.uniform(0,6,5),(.022,.020,.016,.011,.008))); P=V*(R*(1+w*1.4))[:,None]; m.add(P,F.tolist(),[P[f][:,[0,2]] for f in F],I[mat],float(r.uniform(.15,.9)),True)
def unit_(v): return v/np.linalg.norm(v,axis=1)[:,None]
def boulders(at,mats=('pierstone','ashrock','limestone'),seed=3,tip=.16):
    """blocks of field stone: [x, y, z of the foot, length, depth, height, turn in degrees]"""
    def make(S,g,fine):
        r=np.random.default_rng(seed)
        for i,m in enumerate(mats):
            for k in range(3): lib(S,f'bld{i}{k}',lambda b:_block(b,np.random.default_rng(seed*7+10*i+k),m,58 if fine else 26))
        for x,y,z,l,d,h,t in at: S.put(f'bld{r.choice(len(mats),p=[.45,.25,.30])}{r.integers(3)}',[T((x,y,z+h*.34),rz=np.radians(t),rx=r.normal(0,tip),ry=r.normal(0,tip),s=(l,d,h*1.36))])
    return (*both(make),[])
def mound(r0=8.,h=.45,soft=1.6,mat='gravel',n=40):
    """low swelling of gravel round the foot of the old trees"""
    def make(S,g,fine):
        a=np.linspace(0,2*np.pi,n+1); R_=np.array([0,.25,.5,.7,.82,.90,.96,1.02]); z=h*(1-np.clip((R_*r0-(r0-soft))/soft,0,1)**2)+.02; z[-1]=-.25; rr=np.random.default_rng(4); wob=1+gaussian_filter1d(rr.normal(size=n),2.,mode='wrap')*.10; wob=np.r_[wob,wob[0]]; P=np.stack([np.c_[np.cos(a)*q*r0*(1+(wob-1)*q),np.sin(a)*q*r0*(1+(wob-1)*q),np.full(n+1,v)] for q,v in zip(R_,z)]); grid(g,P,I[mat],uv=P[...,:2],smooth=True,rnd=.5,flip=True)
    return (*both(make),[])
def roped(rows,lamps=True,h=.95,every=2.3,plate=None):
    """square timber posts with two white ropes between them: rows of [x, y, z]. lamps: a lantern on each post, otherwise a green foot"""
    def make(S,g,fine):
        def post_(b):
            box(b,(0,0,h/2-.15),(.15,.15,h+.3),0,I['ironbrown'],.5)
            if lamps: box(b,(0,0,h+.03),(.185,.185,.06),0,I['blackmetal'],.4); box(b,(0,0,h+.19),(.145,.145,.26),0,I['edgewhite'],.7); [box(b,(x*.078,y*.078,h+.19),(.022,.022,.27),0,I['blackmetal'],.4) for x in(-1,1) for y in(-1,1)]; box(b,(0,0,h+.35),(.20,.20,.07),0,I['blackmetal'],.5)
            else: box(b,(0,0,.11),(.165,.165,.26),0,I['postgreen'],.6)
        nm='lamppost_' if lamps else 'ropepost_'; lib(S,nm,post_); X=[]; n=5 if fine else 3
        for l in rows:
            l=np.asarray(l,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; k=max(1,round(s[-1]/every)); q=np.linspace(0,s[-1],k+1); P=np.stack([np.interp(q,s,l[:,c]) for c in range(3)],1); d=np.gradient(P,axis=0); X+=[T(tuple(p),rz=float(np.arctan2(v[1],v[0]))) for p,v in zip(P,d)]
            for a,b in zip(P[:-1],P[1:]):
                t=np.linspace(0,1,n)[:,None]
                for z in(h-.10,h-.46): tubes(g,a+(b-a)*t+np.c_[np.zeros((n,2)),z-.20*np.sin(np.pi*t[:,0])],np.full(n,.020 if fine else .026),5 if fine else 3,'edgewhite')
        S.put(nm,X)
        if plate: q=M(); V,F=_ball(40); V=np.sign(V)*np.abs(V)**.8*[.27,.014,.19]; q.add(V,F.tolist(),None,I['yellow'],.5,True); fine and _lines(q,-.15,.15,-.08,.10,5,-.016,'blackmetal',t=.016); g.merge(q,T(tuple(plate[:3]),rz=np.radians(plate[3])))
    return (*both(make),[])
# ------------------------------------------------------------------ things that stand about
def pictureframe(w=3.95,h=2.42,turn=0.,text='두물머리'):
    """empty picture frame on a boulder that bears the name of the place; front -y before `turn`"""
    from bamboogrove import hangul
    def make(S,g,fine):
        m=M(); t=.20; z0=.95; prof=[(0,-.13),(.05,-.16),(.15,-.16),(t,-.07),(t,.10),(0,.13)]
        for a,b,x,y in(((-w/2,z0),(w/2,z0),(1,0),(0,1)),((w/2,z0),(w/2,z0+h),(0,1),(-1,0)),((w/2,z0+h),(-w/2,z0+h),(-1,0),(0,-1)),((-w/2,z0+h),(-w/2,z0),(0,-1),(1,0))):   # four mitred mouldings
            x,y,a,b=(np.array(v,float) for v in(x,y,a,b)); A=np.array([[*(a+x*i+y*i)[:1],o,(a+x*i+y*i)[1]] for i,o in prof]); B=np.array([[*(b-x*i+y*i)[:1],o,(b-x*i+y*i)[1]] for i,o in prof]); P=np.stack([np.r_[A,A[:1]],np.r_[B,B[:1]]]); v_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[0],axis=0),axis=1))]; grid(m,P,I['agedwood'],uv=np.stack([np.c_[np.full(len(v_),u),v_] for u in(0.,float(np.linalg.norm(b-a)))]),smooth=False,rnd=.45,flip=False)
        q=M(); _block(q,np.random.default_rng(8),'pierstone',200 if fine else 50); m.merge(q,T((.0,.02,.44),s=(1.9,.86,1.22))); box(m,(0,0,.0),(2.3,1.1,.10),0,I['oldgranite'],.5)
        if fine: [hangul(m,c,(i-1.5)*.25,.42,.22,-.44,'blackmetal',.035) for i,c in enumerate(text)]
        g.merge(m,T(rz=np.radians(turn)))
    F,N=both(make); a=np.radians(turn); return F,N,[pt('pictureframe',np.cos(a)*1.8,np.sin(a)*1.8,2.)]
def namepillar(text='두물머리나루터',h=1.85,turn=0.,sign=(-2.4,.3)):
    """tapered granite pillar cut with the name of the old ferry landing, and a glass notice beside it; front -y"""
    from bamboogrove import hangul
    def make(S,g,fine):
        m=M(); V=[(x*w,y*d,z) for z,w,d in((.14,.40,.27),(h,.235,.19)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; m.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['palestone'],.55); box(m,(0,0,.03),(1.10,.82,.26),0,I['palestone'],.4)
        if fine: n=len(text); [hangul(m,c,0,h-.22-i*(h-.42)/n,.175,-(.19+(.08*(h-.22-i*(h-.42)/n-h)/(.14-h)))-.012,'darkgranite',.028) for i,c in enumerate(text)]
        x,y=sign; box(m,(x,y,.16),(.74,.10,.34),0,I['blackmetal'],.4); [box(m,(x+s*.34,y,1.05),(.05,.07,1.75),0,I['blackmetal'],.4) for s in(-1,1)]; box(m,(x,y,1.92),(.74,.07,.06),0,I['blackmetal'],.4); box(m,(x,y,.38),(.66,.05,.12),0,I['umber'],.4)
        if fine: _lines(m,x-.26,x+.26,.95,1.62,11,y,'cleanwhite',t=.016); box(m,(x-.14,y-.018,1.76),(.24,.006,.16),0,I['umber'],.5)
        g.merge(m,T(rz=np.radians(turn)))
    F,N=both(make); return F,N,[pt('ferrystone',0,0,1.5)]
def ringseat(r0=2.35,r1=2.95,h=.46,gaps=((-64,14),(66,14),(180,12)),mat='rosestone',lean=.0):
    """low granite seat in arcs round a young tree"""
    def make(S,g,fine):
        c=sorted((a%360,w/2) for a,w in gaps); n=len(c)
        for i in range(n):
            a,b=c[i][0]+c[i][1],c[(i+1)%n][0]-c[(i+1)%n][1]; b+=360 if b<a else 0; k=max(2,round((b-a)/34))
            for j in range(k):
                t=np.radians(np.linspace(a+(b-a)*j/k+.25,a+(b-a)*(j+1)/k-.25,7 if fine else 4)); sec=[(r0,-.2),(r0,h-.02),(r0+.02,h),(r1-.02,h),(r1,h-.02),(r1,-.2)]; P=np.stack([np.c_[np.cos(t)*q,np.sin(t)*q,np.full(len(t),z)] for q,z in sec]); rn=float(.35+.3*((i*3+j*5)%7)/7); grid(g,P,I[mat],smooth=False,rnd=rn,flip=True)
                for e in(0,-1): V=P[:,e]; g.add(V,[[0,1,2,3,4,5][::1 if e else -1],[5,4,3,2,1,0][::1 if e else -1]],None,I[mat],rn)
    return (*both(make),[])
def redwoods(at,tall=19.,seed=12):
    """dawn redwoods with full crowns down to the height of a man: [x, y, z of the ground, height]"""
    def tree(v,fine):
        m=M(); r=np.random.default_rng(seed+v); z=np.array([-.3,.3,1.1,2.6,6.,10.,14.,tall]); rr=np.array([.44,.34,.27,.235,.18,.12,.07,.012]); C=np.c_[np.sin(z*.2+v)*.06,np.cos(z*.17+v)*.06,z]; tubes(m,C,rr,9 if fine else 5,'redwoodbark',.07); n=440 if fine else 190
        for i in range(n):
            t=.09+.91*((i+.5)/n)**.95; h=t*tall*.985; a=i*2.399+r.normal()*.3; l=(4.1*(1-t)**.86+.14)*min(1.,.66+(t-.09)*3.)*r.uniform(.72,1.12); o=np.array([np.cos(a),np.sin(a),0]); up=r.uniform(.18,.52); p=np.array([0,0,h]); e=p+o*l+[0,0,l*up]; fine and rod(m,p,e,.030*(1-t)+.008,'redwoodbark',3)
            for k in((.08,.22,.38,.53,.67,.80,.92,1.05) if fine else (.15,.42,.62,.82,1.02)): q=(.62 if fine else .92)*r.uniform(.75,1.2)*(1-.52*t); z=unit([r.normal()*.5,r.normal()*.5,.8]+o*.45); u=unit(np.cross(z,r.normal(size=3))); w=np.cross(z,u)*q*.5; u=u*q*.5; c=p+(e-p)*k+r.normal(size=3)*[.16,.16,.14]-[0,0,.10*k]; m.add([c-u-w,c+u-w,c+u+w,c-u+w],[[0,1,2,3]],[[(2,0),(3,0),(3,1),(2,1)]],I['zelkleaf'],float(r.uniform(.05,.95)))
        return m
    def make(S,g,fine):
        q=np.random.default_rng(seed)
        for v in range(2): S.lib[f'dawn{v}']=('works',tree(v,fine))
        for i,(x,y,z,h) in enumerate(at): k=h/tall; S.put(f'dawn{i%2}',[T((x,y,z),rz=q.uniform(0,6.28),s=(k,k,k))])
    return (*both(make),[])
def snag(h=6.8,r=.30,seed=5,arms=((.52,40,1.9,.35),(.66,200,1.5,.55),(.80,120,1.0,.9),(.43,290,.8,.3)),lean=(.05,.02)):
    """dead tree standing in the water: a split stem and the stumps of its limbs, arms: [share of the height, direction, length, rise]"""
    def make(S,g,fine):
        q=np.random.default_rng(seed); t=np.linspace(0,1,9 if fine else 5); w=gaussian_filter1d(q.normal(size=(9 if fine else 5,2)),1.2,axis=0)*.16; C=np.c_[lean[0]*h*t+w[:,0]*t,lean[1]*h*t+w[:,1]*t,-.8+(h+.8)*t]; tubes(g,C,r*(1-.72*t)+.02,9 if fine else 5,'bogwood',.16)
        for f,a,l,up in arms: p=np.array([np.interp(f,t,C[:,k]) for k in range(3)]); a=np.radians(a); d=np.array([np.cos(a),np.sin(a),up]); tubes(g,np.array([p,p+d*l*.45,p+d*l*.8+[0,0,l*.10],p+d*l+[0,0,l*.28]]),np.array([.42,.34,.24,.10])*r*(1-.5*f)+.01,6 if fine else 4,'bogwood',.12)
    return (*both(make),[])
def thin(S,keep=()):
    """take the flowers off the clumps, except off the ones named"""
    for k,(t,m) in list(S.lib.items()):
        if t!='m': continue
        m.mat=[I['agedpad'] if a==I['lotuspad'] else a for a in m.mat]
        if k in keep: continue
        j=[i for i,a in enumerate(m.mat) if a!=I['petal']]
        for n in('f','uv','mat','rnd','sm'): setattr(m,n,[getattr(m,n)[i] for i in j])
def lotusbay(beds,z=0.,near=70.,seed=12,kind='lotus',bloom=()):
    """lotus over stretches of water given by their outlines"""
    import land
    def make(S,g,fine): cuts=[(np.array(q,float),(),0.,z,False) for q in beds]; land.lotus(S,cuts,[(*np.mean(q,0),kind) for q in beds],near if fine else 0.,seed); thin(S,bloom)
    F,N=H.Scene(),H.Scene(); make(F,0,False); make(N,0,True); return F,N,[]
def blades(S,name,n,h,spread,wide,seed,fall=.30):
    """a tuft of bulrush or sedge: long straight leaves from one root, a few of them bent over"""
    r=np.random.default_rng(seed); m=M()
    for i in range(n):
        a=r.uniform(0,2*np.pi); d=np.array([np.cos(a),np.sin(a),0]); p=d*spread*r.random()**.5; k=h*r.uniform(.62,1.06); o=d*k*fall*r.uniform(.3,1.5); b=r.random()<.28; t=np.array([0,.55,1.]); C=p+t[:,None]*[0,0,k]*(1-.35*b*t[:,None]**2)+o*(t[:,None]**2)*(2.4 if b else 1.); w=unit(np.cross([0,0,1.],d)+r.normal(size=3)*[.9,.9,0]); q=wide*np.array([.8,1.,.12])[:,None]*w/2
        m.add(np.r_[C-q,C+q],[[0,1,4,3],[1,2,5,4]],[[(0,3.65),(.55,3.65),(.55,4.55),(0,4.55)],[(.55,3.65),(1,3.65),(1,4.55),(.55,4.55)]],I['reedleaf'],float(r.uniform(.05,.95)))
    S.lib[name]=('m',m)
def rushes(beds=(),tufts=(),seed=4,each=.34,h=(.80,1.12)):
    """bulrush in the shallows and sedge on the banks. beds: [outline, z, scale]; tufts: [x, y, z, scale]"""
    from shapely.geometry import Polygon
    from reedbay import scatter
    def make(S,g,fine):
        for v in range(3): blades(S,f'rush{v}',24 if fine else 13,1.95,.34 if fine else .52,.029 if fine else .062,50+v); blades(S,f'sedge{v}',18 if fine else 10,.62,.20,.024 if fine else .05,60+v,fall=.60)
        X=[[] for _ in range(3)]; Y=[[] for _ in range(3)]
        for j,(q,z,k) in enumerate(beds):
            P=Polygon(q).buffer(0); x,y,r=scatter(P,each if fine else each*2.3,seed+j); e=np.array([P.exterior.distance(pt_) for pt_ in map(_point,zip(x,y))]); s=k*r.uniform(*h,len(x))*(.72+.28*np.clip(e/1.2,0,1)); [X[int(r.integers(3))].append(T((a,b,z),rz=r.uniform(0,6.28),s=(1,1,c))) for a,b,c in zip(x,y,s)]
        r=np.random.default_rng(seed)
        for x,y,z,k in tufts[::1 if fine else 2]: Y[int(r.integers(3))].append(T((x,y,z),rz=r.uniform(0,6.28),s=(k,k,k*r.uniform(.8,1.2))))
        for j in range(3): X[j] and S.put(f'rush{j}',X[j]); Y[j] and S.put(f'sedge{j}',Y[j])
    return (*both(make),[])
def _point(p):
    from shapely.geometry import Point
    return Point(p)
def islet(r0=(27.,13.),seed=3,bare=9):
    """low wooded islet in the river: a dark mass of willows with dead trees standing out of it, seen from half a kilometre off"""
    def make(S,g,fine):
        r=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,25); w=1+gaussian_filter1d(r.normal(size=24),1.5,mode='wrap')*.22; w=np.r_[w,w[0]]; P=np.stack([np.c_[np.cos(a)*r0[0]*q*w,np.sin(a)*r0[1]*q*w,np.full(25,z)] for q,z in((0,.9),(.7,.7),(.95,.25),(1.04,-.6))]); grid(g,P,I['duff'],uv=P[...,:2],smooth=True,rnd=.3,flip=True)
        for i in range(70):
            t=r.uniform(0,6.28); q=r.random()**.5*.92; c=np.array([np.cos(t)*r0[0]*q,np.sin(t)*r0[1]*q,0]); k=r.uniform(3.,6.4)*(1.25 if c[0]>8 else .8)
            for _ in range(26 if fine else 14):
                d=unit(r.normal(size=3)*[1,1,.8]); p=c+[0,0,.5+k*.52]+d*[k*.44,k*.44,k*.50]; s=r.uniform(.9,1.5); z=unit(d+r.normal(size=3)*.4); u=unit(np.cross(z,r.normal(size=3))); v=np.cross(z,u)*s*.5; u=u*s*.5; g.add([p-u-v,p+u-v,p+u+v,p-u+v],[[0,1,2,3]],[[(2,0),(3,0),(3,1),(2,1)]],I['zelkleaf'],float(r.uniform(.05,.95)))
        for i in range(bare):
            x=r.uniform(-.75,.45)*r0[0]; y=r.uniform(-.5,.5)*r0[1]; h=r.uniform(11,16.5); C=np.array([(x,y,0),(x+r.normal()*.3,y,h*.5),(x+r.normal()*.8,y,h)]); tubes(g,C,np.array([.24,.17,.05]),4,'bogwood')
            for f in(.5,.62,.74,.86): t=r.uniform(0,6.28); p=C[1]+(C[2]-C[1])*(f-.5)*2; l=h*.20*(1.2-f); tubes(g,np.array([p,p+[np.cos(t)*l,np.sin(t)*l,l*1.1]]),np.array([.09,.03]),3,'bogwood')
    return (*both(make),[])
def shrubs(at,seed=3):
    """loose evergreen bushes: [x, y, z, radius]"""
    def make(S,g,fine):
        r=np.random.default_rng(seed)
        for v in range(3):
            m=M(); L=[(*(r.normal(size=2)*.34),r.uniform(.30,.55),r.uniform(.42,.66)) for _ in range(6)]
            for i in range(230 if fine else 60):
                x,y,z,q=L[i%6]; d=unit(r.normal(size=3)+[0,0,.35]); k=r.uniform(.20,.32) if fine else r.uniform(.40,.58); p=np.array([x,y,z])+d*q*r.uniform(.72,1.05); p[2]=max(p[2],.05); n=unit(d+r.normal(size=3)*.55); u=unit(np.cross(n,r.normal(size=3))); w=np.cross(n,u)*k*.5; u=u*k*.5; m.add([p-u-w,p+u-w,p+u+w,p-u+w],[[0,1,2,3]],[[(8,0),(9,0),(9,1),(8,1)]],I['zelkleaf'],float(r.uniform(.05,.95)))
            S.lib[f'lowbush{v}']=('m',m)
        for i,(x,y,z,k) in enumerate(at): S.put(f'lowbush{i%3}',[T((x,y,z),rz=r.uniform(0,6.28),s=(k*r.uniform(.9,1.2),k,k*r.uniform(.72,.95)))])
    return (*both(make),[])
def _lines(m,x0,x1,z0,z1,n,y,mat,T_=None,seed=1,t=.030):
    """rows of small writing, as bars of uneven length"""
    r=np.random.default_rng(seed)
    for i in range(n): l=(x1-x0)*(r.uniform(.72,1.) if i<n-1 else .45); box(m,(x0+l/2,y,z1+(z0-z1)*i/max(1,n-1)),(l,.006,t),0,I[mat],.5,**({} if T_ is None else dict(T=T_)))
def paintstone(turn=0.,w=3.0,h=1.45,d=.62):
    """pale granite slab with worn edges that carries a bronze relief of an old painting of this river; front -y before `turn`"""
    def make(S,g,fine):
        m=M(); q=M(); _block(q,np.random.default_rng(21),'palestone',260 if fine else 60); V=np.concatenate(q.v); V=np.sign(V)*np.abs(V*2)**.55*.5; q.v=[V]; m.merge(q,T((0,0,h*.36),s=(w,d,h*1.32))); f=-d/2-.005
        box(m,(.58,f,h*.50),(1.20,.05,.82),0,I['warmbronze'],.5)
        if fine:   # hills over a river in low relief
            X,Z=np.meshgrid(np.linspace(0,1,37),np.linspace(0,1,19)); ridge=lambda c,k,t: np.clip(1-np.abs(X-c)*k,0,None)**1.4*t; top=np.max([.42+ridge(c,k,t) for c,k,t in((.10,4.,.30),(.26,6.,.40),(.40,5.,.26),(.58,7.,.34),(.72,5.,.44),(.90,5.,.28))],0); d_=np.clip((top-Z)*5,0,1)*np.clip((Z-.34)*9,0,1)*(.6+.4*np.abs(np.sin(X*31+Z*9)))+.16*np.abs(np.sin(Z*38+np.sin(X*9)*1.5))*(Z<.34); d_[[0,-1]]=d_[:,[0,-1]]=0
            grid(m,np.stack([.58-.56+X*1.12,f-.026-d_*.045,h*.50-.37+Z*.74],2),I['warmbronze'],smooth=True,rnd=.5,flip=False)
        fine and _lines(m,-1.22,-.18,h*.30,h*.72,9,f+.004,'darkgranite',t=.018); g.merge(m,T(rz=np.radians(turn)))
    return (*both(make),[])
def plaques(at):
    """black granite notices that lean back on a pale foot: [x, y, z, turn]"""
    def make(S,g,fine):
        def one(b):
            box(b,(0,0,.05),(.86,.52,.10),0,I['palestone'],.5); K=T((0,-.02,.22),rx=np.radians(-58)); box(b,(0,0,0),(.76,.09,.46),0,I['blackstone'],.4,T=K); fine and (_lines(b,-.16,.20,.15,.15,1,-.049,'cleanwhite',K,t=.035),_lines(b,-.31,.31,-.16,.08,6,-.049,'cleanwhite',K,t=.014))
        lib(S,'plaque_',one); S.put('plaque_',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at])
    return (*both(make),[])
def lantern(h=1.34):
    """end pier of the tiled wall with a stone lantern on it, a round lamp on its roof"""
    def make(S,g,fine):
        n=10 if fine else 6; box(g,(0,0,h/2-.1),(.78,.78,h+.2),0,I['ashrock'],.5); box(g,(0,0,h+.05),(.90,.90,.10),0,I['palestone'],.4); ring=lambda z0,r0,z1,r1,k=n,mat='ashrock':grid(g,np.stack([np.c_[np.cos(a_)*q,np.sin(a_)*q,np.full(k+1,z)] for z,q in((z0,r0),(z1,r1)) for a_ in[np.arange(k+1)/k*2*np.pi+np.pi/k]]),I[mat],smooth=False,rnd=.5,flip=False)
        ring(h+.10,.20,h+.34,.17); ring(h+.34,.17,h+.44,.30); [box(g,(np.cos(t)*.20,np.sin(t)*.20,h+.62),(.10,.10,.36),float(t),I['ashrock'],.5) for t in np.arange(4)*np.pi/2+np.pi/4]; ring(h+.80,.28,h+.86,.46,6); ring(h+.86,.46,h+1.06,.16,6); ring(h+1.06,.10,h+1.16,.08); V,F=_ball(60 if fine else 20); g.add(V*.155+[0,0,h+1.30],F.tolist(),None,I['edgewhite'],.7,True)
    return (*both(make),[])
def tilewall(line,h=1.0,t=.38):
    """earthen wall with courses of old tiles in it, under a tiled coping"""
    from clinic import layered_wall
    S,_,_=layered_wall(line,h,t,'mud','darktile',5); return S,None,[]
def seats(at):
    """plain wooden benches: [x, y, z, turn in degrees]"""
    def make(S,g,fine):
        def b_(b): [box(b,(0,-.20+.10*i,.43),(1.7,.085,.045),0,I['brownrail'],.3+.1*i) for i in range(5)]; [box(b,(0,.29+.03*i,.60+.13*i),(1.7,.035,.10),0,I['brownrail'],.4+.1*i) for i in range(3)]; [box(b,(x,0,.20),(.07,.46,.42),0,I['brownrail'],.3) for x in(-.7,.7)]; [box(b,(x,.30,.62),(.07,.05,.55),0,I['brownrail'],.3) for x in(-.7,.7)]
        lib(S,'bench_',b_); S.put('bench_',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at])
    return (*both(make),[])
MAKE=dict(paintstone=paintstone,blackplaques=plaques,walllantern=lantern,willowislet=islet,lowshrubs=shrubs,dawnredwoods=redwoods,greatzelkova=greattree,fantree=fantree,treerow=treerow,sailferry=ferry,ferrylanding=landing,fieldblocks=boulders,gravelmound=mound,ropedpath=roped,pictureframe=pictureframe,namepillar=namepillar,ringseat=ringseat,deadsnag=snag,lotusbay=lotusbay,rushes=rushes,tilewall=tilewall,woodseats=seats)
