"""A mountain stream whose wide bed is full of pale boulders, with a narrow run of water winding through it. Site key `streambed`."""
import numpy as np, cv2
from scipy.ndimage import gaussian_filter
from kit import *
from parts import I
def S01(a,lo,hi): t=np.clip((a-lo)/(hi-lo),0,1); return t*t*(3-2*t)

def _line(L, step):
    """[x, y, width, height] stations, resampled evenly along the stream and rounded at the bends"""
    from scipy.interpolate import PchipInterpolator
    L=np.asarray(L,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))]; q=np.linspace(0,s[-1],int(s[-1]/step)+1)
    return q,np.stack([PchipInterpolator(s,L[:,k])(q) for k in range(4)],1)
def _side(P):
    d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; return np.c_[-d[:,1],d[:,0]]
def rings(rivers, out=0.):
    """outline of every bed"""
    R=[]
    for r in rivers: _,P=_line(r['line'],8.); n=_side(P); w=P[:,2:3]/2+out; R.append(np.r_[P[:,:2]+n*w,(P[:,:2]-n*w)[::-1]])
    return R
def carve(rel, rivers, bank=.42, reach=26.):
    """cut the beds into the relief: flat from bank to bank, then a slope up to the land as it lies"""
    from scipy.spatial import cKDTree
    E,N=np.meshgrid(rel.ax,rel.ax,indexing='ij')
    for r in rivers:
        _,P=_line(r['line'],4.); t=cKDTree(P[:,:2]); d,i=t.query(np.c_[E.ravel(),N.ravel()],distance_upper_bound=P[:,2].max()/2+reach); ok=np.isfinite(d); j=i[ok]; o=np.maximum(d[ok]-P[j,2]/2-4.,0); z=P[j,3]-1.9+o*bank*1.3; Z=rel.Z.ravel(); q=np.nonzero(ok)[0]; k=np.clip(o/reach,0,1); low=np.maximum(np.minimum(Z[q],z),np.where(o>.5,P[j,3]+.1-2.2*k,-1e9)); Z[q]=np.where(o<reach,low*(1-k**3)+Z[q]*k**3,Z[q]); rel.Z=Z.reshape(rel.Z.shape)
def _rock(b, r, fine, mat):
    """boulder rounded by the water, with a few worn flats"""
    g=(1+5**.5)/2; V=np.array([[-1,g,0],[1,g,0],[-1,-g,0],[1,-g,0],[0,-1,g],[0,1,g],[0,-1,-g],[0,1,-g],[g,0,-1],[g,0,1],[-g,0,-1],[-g,0,1]],float); F=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]]
    if fine:
        V=list(map(tuple,V)); mid={}
        def m_(a,c):
            k=(min(a,c),max(a,c))
            if k not in mid: V.append(tuple((np.array(V[a])+V[c])/2)); mid[k]=len(V)-1
            return mid[k]
        F=[t for a,c,e in F for x,y,z in[(m_(a,c),m_(c,e),m_(e,a))] for t in([a,x,z],[c,y,x],[e,z,y],[x,y,z])]; V=np.array(V)
    U=V/np.linalg.norm(V,axis=1)[:,None]; q=r.normal(size=(7,3)); q/=np.linalg.norm(q,axis=1)[:,None]; e=r.uniform(.70,1.,7); R=np.minimum(1.,(np.maximum(U@q.T/e,1e-3)**-1).min(1)); R=np.clip(R,.66,1.)*(1+.05*np.sin(U@r.normal(0,4,3))); P=U*R[:,None]*.56; b.add(P,F,None,I[mat],.5,True)
def lay(S, rel, rivers, seed=11):
    """the bed, the water and the boulders"""
    r=np.random.default_rng(seed); g=S.g('beds'); w_=gaussian_filter(r.normal(size=(512,512)),2.,mode='wrap'); w_/=w_.std(); big=gaussian_filter(r.normal(size=(512,512)),7.,mode='wrap'); big/=big.std()
    lump=lambda x,y:np.take(np.take(w_,0,0)*0,0)+w_[(np.round(x/1.5).astype(int))%512,(np.round(y/1.5).astype(int))%512]*.16+big[(np.round(x/1.5).astype(int))%512,(np.round(y/1.5).astype(int))%512]*.24
    for k in range(10):   # four blocks, then six simpler shapes for the cobbles
        m=M(); _rock(m,np.random.default_rng(seed*31+k),k<4,'streamrust' if k%4==1 else 'streamblock'); S.lib[f'wornstone{k}']=('m',m)
    n_=0; put={k:[] for k in range(10)}
    for v in rivers:
        s,P=_line(v['line'],2.6); n=_side(P); wid=P[:,2]; u=np.r_[-9,np.linspace(-1,1,max(7,int(np.median(wid)/2.6))),9]; wall=7.5
        # where the water runs: given points or a slow meander
        if v.get('thread') is not None:
            from scipy.spatial import cKDTree
            th=np.asarray(v['thread'],float); q=np.r_[0,np.cumsum(np.hypot(*np.diff(th.T)))]; t=np.linspace(0,q[-1],int(q[-1]/2)); th=np.c_[np.interp(t,q,th[:,0]),np.interp(t,q,th[:,1])]; i=cKDTree(th).query(P[:,:2])[1]; c=((th[i]-P[:,:2])*n).sum(1)
        else: c=wid*.20*np.sin(s/31.+seed)
        from scipy.ndimage import gaussian_filter1d
        ww=v.get('water',6.)*(1+.45*np.sin(s/23.+1)+.25*np.sin(s/9.)); c=np.clip(gaussian_filter1d(c,3.),-wid/2+ww/2+1.5,wid/2-ww/2-1.5)
        off=np.where(np.abs(u)[None]>1.5,np.sign(u)[None]*(wid[:,None]/2+wall),u[None]*wid[:,None]/2); X=P[:,None,:2]+n[:,None]*off[...,None]; a=off-c[:,None]; dip=np.exp(-(a/(ww[:,None]*.62))**2)*.95; side=S01(np.minimum(np.abs(u),1)[None]*1.,.70,1.)*v.get('heap',.75)
        Z=P[:,3:4]+lump(X[...,0],X[...,1])*(1-np.exp(-(a/ww[:,None])**2)*.7)-dip+side; e=np.abs(u)>1.5; Z[:,e]=rel.at(X[:,e,0],X[:,e,1])-.3; e=(np.abs(u)>.9)&~e; Z[:,e]=np.maximum(Z[:,e],rel.at(X[:,e,0],X[:,e,1])+.12)
        out=rel.at(X[:,[0,-1],0],X[:,[0,-1],1])+.25; f=S01(np.abs(u),.35,1.)[None]; cap=np.where(u[None]<0,out[:,:1],out[:,1:]); Z=np.where(np.abs(u)[None]<1.5,Z-np.maximum(Z-np.maximum(cap,P[:,3:4]-dip-.15),0)*f,Z)   # no bank of stones above the land beside it
        grid(g,np.dstack([X,Z]),I['streamstone'],uv=X,smooth=True,rnd=.5)
        # the run of water, a little under the stones on either side
        uw=np.linspace(-1,1,4); Xw=P[:,None,:2]+n[:,None]*(c[:,None]+uw[None]*ww[:,None]*.72)[...,None]; lev=gaussian_filter1d(P[:,3],2.)-.42; grid(g,np.dstack([Xw,np.broadcast_to(lev[:,None],Xw.shape[:2])]),I[v.get('tone','olivewater')],uv=Xw,smooth=True,rnd=.5)
        fall=np.sin(s/13.+2*np.sin(s/41.))>.25; X2=P[:,None,:2]+n[:,None]*(c[:,None]+np.linspace(-1,1,5)[None]*ww[:,None]*.40*(1+.35*np.sin(s*1.7)[:,None]))[...,None]; wz=np.broadcast_to(lev[:,None],X2.shape[:2])+.07+.05*np.sin(s*2.3)[:,None]*np.r_[0,1,-1,1,0]
        for a_ in np.split(np.arange(len(s)),np.nonzero(np.diff(fall.astype(int)))[0]+1):
            if fall[a_[0]] and len(a_)>2: grid(g,np.dstack([X2[a_],wz[a_]]),I['foam'],uv=X2[a_],smooth=True,rnd=.5)
        # boulders: many small, few large, heaped along the banks and at the steps of the stream
        L=s[-1]; N=int(v.get('stones',.055)*(wid.mean()*L)); x=r.uniform(0,L,N); i=np.clip((x/2.6).astype(int),0,len(P)-1); q=np.clip(r.beta(.85,.85,N)*2-1,-.97,.97); step=.5+.5*np.sin(s[i]/13.+2*np.sin(s[i]/41.)); keep=r.random(N)<.35+.65*step; size=np.minimum(.75*r.pareto(2.3,N)+.7,v.get('largest',4.2))
        from scipy.ndimage import map_coordinates
        mid=u[1:-1]; fr=(x/2.6).clip(0,len(P)-1.001); col=(q+1)/2*(len(mid)-1)+1; hz=map_coordinates(Z,[fr,col],order=1); cx=map_coordinates(X[...,0],[fr,col],order=1); cy=map_coordinates(X[...,1],[fr,col],order=1)
        # the banks are heaped with stones up to the foot of the trees
        nb=int(L*v.get('heaped',.9)); xb=r.uniform(0,len(P)-1.001,nb); sd=r.integers(0,2,nb); t_=r.beta(1.1,1.5,nb); cb=np.where(sd,len(u)-2+t_,1-t_); more=[map_coordinates(q_,[xb,cb],order=1) for q_ in(X[...,0],X[...,1],Z)]; zb=np.minimum(.8*r.pareto(2.6,nb)+.8,2.6)
        for xx,yy,h,z in [*zip(cx[keep],cy[keep],hz[keep],size[keep]),*zip(*more,zb)]:
            xy=(xx,yy); k=int(r.integers(4)) if z>1.5 else 4+int(r.integers(6)); put[k].append(T((*xy,h+z*.10),rz=r.uniform(0,6.3),rx=r.normal(0,.14),ry=r.normal(0,.14),s=(z*r.uniform(.85,1.35),z*r.uniform(.7,1.),z*r.uniform(.55,.85)))); n_+=1
    [S.put(f'wornstone{k}',t) for k,t in put.items() if t]; print('stream stones',n_)
