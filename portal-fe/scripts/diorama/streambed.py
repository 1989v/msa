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
        _,P=_line(r['line'],4.); t=cKDTree(P[:,:2]); d,i=t.query(np.c_[E.ravel(),N.ravel()],distance_upper_bound=P[:,2].max()/2+reach); ok=np.isfinite(d); j=i[ok]; o=np.maximum(d[ok]-P[j,2]/2-1.,0); z=P[j,3]-.35+o*bank; Z=rel.Z.ravel(); q=np.nonzero(ok)[0]; k=np.clip(o/reach,0,1); low=np.minimum(Z[q],z); Z[q]=np.where(o<reach,low*(1-k**3)+Z[q]*k**3,Z[q]); rel.Z=Z.reshape(rel.Z.shape)
def _rock(b, r, n=(4,7)):
    """boulder worn by the water: rounded, flat on two or three sides"""
    m,k=n[1],n[0]; t=np.linspace(0,2*np.pi,m+1); f=np.linspace(-.5,np.pi/2,k)[:,None]; U=np.stack([np.cos(f)*np.cos(t),np.cos(f)*np.sin(t),np.broadcast_to(np.sin(f),(k,m+1))],2)
    q=r.normal(size=(9,3)); q/=np.linalg.norm(q,axis=1)[:,None]; e=np.r_[r.uniform(.72,1.05,9)]; R=(np.maximum(np.einsum('ijk,lk->ijl',U,q)/e,0)**7).sum(2)**(-1/7); R=np.clip(R,.62,1.15); R[:,-1]=R[:,0]; grid(b,U*R[...,None]*[.5,.5,.5],I['streamstone'],uv=(U*R[...,None])[...,:2],smooth=True,rnd=float(r.random()))
def lay(S, rel, rivers, seed=11):
    """the bed, the water and the boulders"""
    r=np.random.default_rng(seed); g=S.g('beds'); w_=gaussian_filter(r.normal(size=(512,512)),2.,mode='wrap'); w_/=w_.std(); big=gaussian_filter(r.normal(size=(512,512)),7.,mode='wrap'); big/=big.std()
    lump=lambda x,y:np.take(np.take(w_,0,0)*0,0)+w_[(np.round(x/1.5).astype(int))%512,(np.round(y/1.5).astype(int))%512]*.16+big[(np.round(x/1.5).astype(int))%512,(np.round(y/1.5).astype(int))%512]*.24
    for k in range(7):
        m=M(); _rock(m,np.random.default_rng(seed*31+k)); S.lib[f'wornstone{k}']=('m',m)
    n_=0; put={k:[] for k in range(7)}
    for v in rivers:
        s,P=_line(v['line'],2.6); n=_side(P); wid=P[:,2]; u=np.r_[np.linspace(-1,1,max(7,int(np.median(wid)/2.9)))]
        # where the water runs: given points or a slow meander
        if v.get('thread') is not None:
            from scipy.spatial import cKDTree
            th=np.asarray(v['thread'],float); q=np.r_[0,np.cumsum(np.hypot(*np.diff(th.T)))]; t=np.linspace(0,q[-1],int(q[-1]/2)); th=np.c_[np.interp(t,q,th[:,0]),np.interp(t,q,th[:,1])]; i=cKDTree(th).query(P[:,:2])[1]; c=((th[i]-P[:,:2])*n).sum(1)
        else: c=wid*.20*np.sin(s/31.+seed)
        from scipy.ndimage import gaussian_filter1d
        ww=v.get('water',6.)*(1+.45*np.sin(s/23.+1)+.25*np.sin(s/9.)); c=np.clip(gaussian_filter1d(c,3.),-wid/2+ww/2+1.5,wid/2-ww/2-1.5)
        X=P[:,None,:2]+n[:,None]*(u[None,:,None]*wid[:,None,None]/2); a=u[None]*wid[:,None]/2-c[:,None]; dip=np.exp(-(a/(ww[:,None]*.62))**2)*.95; side=S01(np.abs(u)[None]*1.,.70,1.)*v.get('heap',.75)
        Z=P[:,3:4]+lump(X[...,0],X[...,1])*(1-np.exp(-(a/ww[:,None])**2)*.7)-dip+side; e=np.abs(u)>.999; Z[:,e]=np.minimum(rel.at(X[:,e,0],X[:,e,1])+.05,P[:,3:4]+2.6)-.25
        grid(g,np.dstack([X,Z]),I['streamstone'],uv=X,smooth=True,rnd=.5)
        # the run of water, a little under the stones on either side
        uw=np.linspace(-1,1,4); Xw=P[:,None,:2]+n[:,None]*(c[:,None]+uw[None]*ww[:,None]*.72)[...,None]; lev=gaussian_filter1d(P[:,3],2.)-.42; grid(g,np.dstack([Xw,np.broadcast_to(lev[:,None],Xw.shape[:2])]),I[v.get('tone','olivewater')],uv=Xw,smooth=True,rnd=.5)
        # boulders: many small, few large, heaped along the banks and at the steps of the stream
        L=s[-1]; N=int(v.get('stones',.055)*(wid.mean()*L)); x=r.uniform(0,L,N); i=np.clip((x/2.6).astype(int),0,len(P)-1); q=np.clip(r.beta(.85,.85,N)*2-1,-.97,.97); step=.5+.5*np.sin(s[i]/13.+2*np.sin(s[i]/41.)); keep=r.random(N)<.35+.65*step; size=np.minimum(.75*r.pareto(2.3,N)+.7,v.get('largest',4.2))
        for a_,o,z in zip(i[keep],q[keep],size[keep]):
            xy=P[a_,:2]+n[a_]*o*wid[a_]/2; d=o*wid[a_]/2-c[a_]; h=P[a_,3]+float(lump(*xy))-.95*np.exp(-(d/(ww[a_]*.62))**2)+float(S01(np.array(abs(o)),.70,1.))*v.get('heap',.75); k=int(r.integers(7)); put[k].append(T((*xy,h+z*.13),rz=r.uniform(0,6.3),rx=r.normal(0,.14),ry=r.normal(0,.14),s=(z*r.uniform(.85,1.35),z*r.uniform(.7,1.),z*r.uniform(.55,.85)))); n_+=1
    [S.put(f'wornstone{k}',t) for k,t in put.items() if t]; print('stream stones',n_)
