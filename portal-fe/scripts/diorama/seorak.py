"""Seoraksan: granite walls that stand over the wooded hills, the great seated Buddha and what the park below them holds.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from scipy.ndimage import gaussian_filter,map_coordinates
A_=lambda v:np.array(v,float)
S01=lambda a,lo,hi:(lambda t:t*t*(3-2*t))(np.clip((a-lo)/(hi-lo),0,1))
# ------------------------------------------------------------------ rock in space
def nets(F,lo,c):
    """surface where the field F changes sign (below 0 is solid), as four-cornered faces: one corner for every cell the surface passes through"""
    n=np.array(F.shape); s=F<0; q=np.zeros(n-1,np.int8)
    for a in(0,1):
        for b in(0,1):
            for d in(0,1): q+=s[a:n[0]-1+a,b:n[1]-1+b,d:n[2]-1+d]
    on=(q>0)&(q<8); ix=np.argwhere(on); at=np.full(n-1,-1); at[on]=np.arange(len(ix)); P=np.zeros((len(ix),3)); m=np.zeros(len(ix))
    for ax in range(3):
        o=[k for k in range(3) if k!=ax]
        for a in(0,1):
            for b in(0,1):
                u=ix.copy(); u[:,o[0]]+=a; u[:,o[1]]+=b; v=u.copy(); v[:,ax]+=1; f,g=F[tuple(u.T)],F[tuple(v.T)]; k=(f<0)!=(g<0); t=np.zeros(len(ix)); t[k]=f[k]/(f[k]-g[k]); e=u.astype(float); e[:,ax]+=t; P[k]+=e[k]; m[k]+=1
    P=P/m[:,None]*c+lo; Q=[]
    for ax in range(3):
        b,d=(ax+1)%3,(ax+2)%3; w=[slice(None)]*3; w[ax]=slice(0,-1); x=[slice(None)]*3; x[ax]=slice(1,None); cut=np.argwhere(s[tuple(w)]!=s[tuple(x)]); cut=cut[(cut[:,b]>0)&(cut[:,d]>0)&(cut[:,b]<n[b]-1)&(cut[:,d]<n[d]-1)]; c_=[]
        for i,j in((0,0),(1,0),(1,1),(0,1)): k=cut.copy(); k[:,b]-=i; k[:,d]-=j; c_.append(at[tuple(k.T)])
        f=np.stack(c_,1); inner=s[tuple(cut.T)]; f[~inner]=f[~inner][:,::-1]; Q.append(f)
    return P,np.concatenate(Q)
class Grain:
    """smooth random numbers in space, one field for every name; w: size of a swell along each axis in metres"""
    def __init__(s,seed): s.r=seed; s.m={}
    def __call__(s,n,p,w):
        if n not in s.m: v=gaussian_filter(np.random.default_rng([s.r,n]).normal(size=(48,48,48)),1.5,mode='wrap'); s.m[n]=(v/v.std()).astype(np.float32)
        return map_coordinates(s.m[n],[(p[:,i]/w[i]*2.+11*n)%48 for i in range(3)],order=1,mode='grid-wrap')
def _shell(S,name,mat,F,lo,c,keep,shade):
    """turns a field into faces of a group. keep(points): which corners count; shade(points, normals): two numbers for the drawing of the rock"""
    P,Q=nets(F,lo,c); Q=Q[keep(P)[Q].any(1)]; U,R=np.unique(Q,return_inverse=True); R=R.reshape(-1,4); V=P[U]; nn=np.cross(V[R[:,2]]-V[R[:,0]],V[R[:,3]]-V[R[:,1]]); N=np.zeros_like(V); [np.add.at(N,R[:,k],nn) for k in range(4)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    uv=shade(V,N); S.g(name).add(V,R.tolist(),uv[R],I[mat],.5,True); return len(R)
def wall(S,rel,crest,front=(16.,.17),back=(18.,.42),cell=6.,seed=3,name='peakn',mat='scarp',tone=0.,foot=24.,fade=()):
    """long granite wall on a ridge. crest: [x, y, height of the skyline], walked with the steep face on the left; front, back: half width at the top and how much it widens for every metre further down"""
    C=A_(crest); L=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; s_=np.arange(0,L[-1],5.); q=np.c_[np.interp(s_,L,C[:,0]),np.interp(s_,L,C[:,1])]; q=gaussian_filter(q,(4,0),mode='nearest'); top=np.interp(s_,L,C[:,2]); G=Grain(seed)
    d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n_=np.c_[-d[:,1],d[:,0]]; r=150.; lo=np.r_[q.min(0)-r,rel.raw(q[:,0],q[:,1]).min()-rel.z0-170]; hi=np.r_[q.max(0)+r,top.max()+26]; n=np.ceil((hi-lo)/cell).astype(int)+1; ax=[lo[i]+np.arange(n[i])*cell for i in range(3)]
    X,Y=np.meshgrid(ax[0],ax[1],indexing='ij'); from scipy.spatial import cKDTree; ro,k=cKDTree(q).query(np.c_[X.ravel(),Y.ravel()]); v=((np.c_[X.ravel(),Y.ravel()]-q[k])*n_[k]).sum(1); near=ro<r; land=(rel.raw(X,Y)-rel.z0).ravel(); F=np.full((X.size,n[2]),9.,np.float32); w=np.nonzero(near)[0]; z=ax[2]
    for a in range(0,len(w),4000):
        i=w[a:a+4000]; K=np.repeat(k[i],n[2]); z_=np.tile(z,len(i)); u=s_[K]; o=np.repeat(v[i],n[2]); p=np.c_[u,o*.6,z_]; rows=z_>np.repeat(land[i],n[2])-30; p,K,o,z_,u=p[rows],K[rows],o[rows],z_[rows],u[rows]
        lean=p+np.c_[.22*z_,0*z_,0*z_]; T=top[K]+7.*G(1,np.c_[u,0*u,0*u],(34,1,1))*.5+4.*G(2,p,(15,15,60)); dn=np.clip(T-z_,0,None)
        rib=G(3,lean,(52,60,420)); pil=G(4,lean,(26,40,260)); gap=np.exp(-(G(5,lean,(64,70,520))/.085)**2); gp2=np.exp(-(G(6,lean,(30,50,300))/.075)**2); disp=9.*np.abs(rib)**.8+5.*np.abs(pil)-7.5-15.*gap*S01(G(7,p,(90,90,200)),-.6,.3)-6.5*gp2+2.2*G(8,p,(12,14,22))+1.6*G(9,p,(40,40,9))
        half=np.where(o>0,front[0]+front[1]*dn,back[0]+back[1]*dn)+disp; e=np.abs(o)-half; f=np.maximum(e,(z_-T)*.9); m=np.minimum(np.abs(e),np.abs((z_-T)*.9)); f=np.where((e<0)&(z_<T),-np.minimum(-e,(T-z_)*.9),f); g=np.full(len(i)*n[2],9.,np.float32); g[rows]=f; F[i]=g.reshape(len(i),n[2])
    F=F.reshape(n); hz=lambda P:rel.raw(P[:,0],P[:,1])-rel.z0
    def shade(V,N): return np.c_[np.clip(S01(N[:,2],.52,.86)*(.55+.5*G(12,V,(40,40,40)))+.5*S01(foot-(V[:,2]-hz(V)),0,foot),0,1),np.full(len(V),tone)]
    return _shell(S,name,mat,F,lo,cell,lambda P:P[:,2]>hz(P)-9,shade)
def crags(S,rel,box,patches,towers=(),cell=8.,seed=5,name='peaks',mat='scarp',tone=1.):
    """bare rock that breaks out of wooded slopes: the measured land, torn open inside the patches and sunk out of sight elsewhere. box: x0, x1, y0, y1; patches: [x, y, half width, half depth, turn, strength]; towers: [x, y, radius, height added]"""
    G=Grain(seed); ax=[np.arange(box[0],box[1]+cell,cell),np.arange(box[2],box[3]+cell,cell)]; X,Y=np.meshgrid(*ax,indexing='ij'); Z=rel.raw(X,Y)-rel.z0; P2=np.c_[X.ravel(),Y.ravel(),0*X.ravel()]; M=np.zeros(X.shape)
    for x,y,a,b,t,k in patches: t=np.radians(t); u,v=(X-x)*np.cos(t)+(Y-y)*np.sin(t),-(X-x)*np.sin(t)+(Y-y)*np.cos(t); M=np.maximum(M,k*np.clip(1.5-1.0*np.hypot(u/a,v/b),0,1))
    M=np.clip(M+.34*(G(1,P2,(90,90,1)).reshape(X.shape)*.6+G(2,P2,(38,38,1)).reshape(X.shape)*.4)*(M>.02),0,1)
    for x,y,r,h in towers: Z=Z+h*np.clip(1.25*np.exp(-(np.hypot(X-x,Y-y)/r)**4),0,1)
    gx,gy=np.gradient(gaussian_filter(Z,1.2),cell); st=1/np.sqrt(1+gx**2+gy**2); z=np.arange(Z[M>.05].min()-30,Z.max()+45,cell); F=np.full((*X.shape,len(z)),9.,np.float32); ix=np.argwhere(M>.02)
    for a in range(0,len(ix),4000):
        i,j=ix[a:a+4000].T; n=len(i); z_=np.tile(z,n); p=np.c_[np.repeat(X[i,j],len(z)),np.repeat(Y[i,j],len(z)),z_]; rep=lambda q:np.repeat(q,len(z)); m=rep(M[i,j]); f=(z_-rep(Z[i,j]))*rep(st[i,j]); k=np.abs(f)<46; q=p[k]; m=m[k]; g=f.copy()
        rib=G(3,q,(46,46,230)); pil=G(4,q,(24,24,130)); gap=np.exp(-(G(5,q,(56,56,300))/.09)**2); gp2=np.exp(-(G(6,q,(27,27,170))/.09)**2); led=G(7,q+np.c_[0*m,0*m,.3*q[:,0]],(70,70,26)); g[k]=f[k]+13.-S01(m,.12,.62)*(19.+9.*(np.abs(rib)-.5)+5.5*(np.abs(pil)-.6)-10.*gap-5.5*gp2+2.6*led+2.*G(8,q,(13,13,18)))
        F[i,j]=g.reshape(n,len(z))
    hz=lambda P:rel.raw(P[:,0],P[:,1])-rel.z0; zz=lambda P:map_coordinates(Z,[(P[:,0]-box[0])/cell,(P[:,1]-box[2])/cell],order=1,mode='nearest')
    def shade(V,N): return np.c_[np.clip(S01(N[:,2],.44,.80)*(.72+.45*G(12,V,(30,30,30))),0,1),np.full(len(V),tone)]
    return _shell(S,name,mat,F,A_([box[0],box[2],z[0]]),cell,lambda P:P[:,2]>hz(P)-8,shade)
def peaks(S,rel,spec):
    """the rock of the mountains round about, for the key `peaks` of a place"""
    return sum({'wall':wall,'crags':crags}[a['kind']](S,rel,**{k:v for k,v in a.items() if k!='kind'}) for a in spec)
MAKE={}
