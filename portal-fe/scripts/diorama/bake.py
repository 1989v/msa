"""mesh -> per-corner arrays, sculpture decimation and per-vertex light: open sky and light bounced off the ground"""
import numpy as np, trimesh, os
import fast_simplification as fs
from trimesh.ray.ray_pyembree import RayMeshIntersector
from parts import I, MATS
SM={'chwidu':'ornament','yongdu':'ornament','tosu':'clay'}|{f'jap{i}':'clay' for i in range(4)}
TRI=dict(baluster=460,seat0=1100,seat1=1100,seat2=1100,yongdu=700,jap0=300,jap1=300,jap2=300,jap3=300,tosu=700,chwidu=1600,guardian=2400,cbeast=1600,lying=1400)
def soup(m):
    V=np.concatenate(m.v); ls=np.array([len(f) for f in m.f]); mat=np.asarray(m.mat); rnd=np.asarray(m.rnd,float); sm=np.asarray(m.sm,bool); smooth=np.zeros((len(V),3)); out=[]
    for k in np.unique(ls):
        w=np.nonzero(ls==k)[0]; F=np.array([m.f[i] for i in w]); U=np.array([np.asarray(m.uv[i],float) for i in w]); p=V[F]; q=np.roll(p,-1,1); n=np.stack([((p[...,1]-q[...,1])*(p[...,2]+q[...,2])).sum(1),((p[...,2]-q[...,2])*(p[...,0]+q[...,0])).sum(1),((p[...,0]-q[...,0])*(p[...,1]+q[...,1])).sum(1)],1); s=sm[w]
        if s.any(): np.add.at(smooth,F[s].ravel(),np.repeat(n[s],k,0))
        out.append((w,F,U,n))
    smooth/=np.maximum(np.linalg.norm(smooth,axis=1),1e-12)[:,None]; P_=[];UV=[];N=[];Mt=[];Rd=[]
    for w,F,U,n in out:
        k=F.shape[1]; L=np.linalg.norm(n,axis=1); fn=np.where(L[:,None]>1e-12,n/np.maximum(L,1e-12)[:,None],(0,0,1.)); nn=np.where(sm[w][:,None,None],smooth[F],fn[:,None])
        for j in range(1,k-1): ix=[0,j,j+1]; P_.append(V[F[:,ix]].reshape(-1,3)); UV.append(U[:,ix].reshape(-1,2)); N.append(nn[:,ix].reshape(-1,3)); Mt.append(np.repeat(mat[w],3)); Rd.append(np.repeat(rnd[w],3))
    p=np.concatenate(P_); t=p.reshape(-1,3,3); ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); ok=np.repeat(ar>1e-9,3)
    return dict(p=p[ok],u=np.concatenate(UV)[ok],n=np.concatenate(N)[ok],m=np.concatenate(Mt)[ok],r=np.concatenate(Rd)[ok])
SCULPT={}
def sculpt(n):
    if n in SCULPT: return SCULPT[n]
    d=np.load(f'sc/{n}.npz'); v,f=d['v'].astype(np.float32),d['f'].astype(np.int32); v2,f2=fs.simplify(v,f,1-TRI[n]/len(f)); m=trimesh.Trimesh(v2,f2,process=True); N=m.vertex_normals; R=RayMeshIntersector(trimesh.Trimesh(v,f,process=False)); ao=cavity(R,m.vertices+N*.012,N,48,.30); F=m.faces.ravel()
    SCULPT[n]=dict(p=m.vertices[F],u=m.vertices[F][:,[0,2]]*0,n=N[F],m=np.full(len(F),I[SM.get(n,'stone')]),r=np.full(len(F),.5),cav=ao[F]); return SCULPT[n]
def sphere(n): i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; return np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
def cavity(R,p,n,k,dist):
    o=np.zeros(len(p)); w=np.zeros(len(p))
    for d in sphere(k*2):
        c=n@d; s=c>.05
        if not s.any(): continue
        loc,ir,_=R.intersects_location(p[s],np.broadcast_to(d,(s.sum(),3)),multiple_hits=False); t=np.full(s.sum(),9e9); t[ir]=np.linalg.norm(loc-p[s][ir],axis=1); o[s]+=c[s]*np.clip(t/dist,0,1); w[s]+=c[s]
    return o/np.maximum(w,1e-6)
class World:
    """occluders of one bake"""
    def __init__(s,tri): s.T=trimesh.Trimesh(tri.reshape(-1,3),np.arange(len(tri.reshape(-1,3))).reshape(-1,3),process=False); s.R=RayMeshIntersector(s.T); s.N=s.T.face_normals
    def light(s,p,n,k=40,off=.014):
        sky=np.zeros(len(p)); gnd=np.zeros(len(p)); w=np.zeros(len(p)); o=p+n*off
        for d in sphere(k*2):
            c=n@d; a=np.nonzero(c>.04)[0]
            if not len(a): continue
            _,ir,it=s.R.intersects_location(o[a],np.broadcast_to(d,(len(a),3)),multiple_hits=False); hit=np.zeros(len(a),bool); hit[ir]=True; ca=c[a]; w[a]+=ca
            if d[2]>0: sky[a]+=ca*~hit
            else: gnd[a]+=ca*~hit*.8
            nz=np.abs(s.N[it][:,2]); gnd[a[ir]]+=ca[ir]*(.10+(d[2]<0)*nz*.55)
        w=np.maximum(w,1e-6); return sky/w,gnd/w
def uniq(L,dec=3): q,iv=np.unique(np.round(np.c_[L['p'],L['n']],dec),axis=0,return_inverse=True); return q[:,:3],q[:,3:],iv.ravel()
def place(p,M_): return p@M_[:3,:3].T+M_[:3,3]
THIN=[]   # materials that throw no shade, set from the site (see place.py)
def realise(meshes,libs,insts,skip=()):
    V=[m['p'][~np.isin(m['m'],THIN)] if len(THIN) else m['p'] for m in meshes]
    for n,T_ in insts.items():
        if n in skip or n.startswith('tree'): continue
        p=libs[n]['p']; V.append((np.einsum('nij,kj->nki',T_[:,:3,:3],p)+T_[:,None,:3,3]).reshape(-1,3))
    return np.concatenate(V).astype(np.float32)
def openground(q,e):
    """flat ground round a model that is lit by itself. Where the model has floors of its own below the ground (a canal, a sunken court) the sheet lies under the lowest of them, or it would roof them over"""
    z=-.02; deep=0
    for m in q.mesh.values():
        t,n=m['p'].reshape(-1,3,3),m['n'].reshape(-1,3,3)[:,0]; s=(n[:,2]>.9)&(t[:,:,2].max(1)<-.8)
        if s.any(): deep+=np.linalg.norm(np.cross(t[s,1]-t[s,0],t[s,2]-t[s,0]),axis=1).sum()/2
    if deep>12: z=min(m['p'][:,2].min() for m in q.mesh.values())-.05
    return np.array([(-e,-e,z),(e,-e,z),(e,e,z),(-e,-e,z),(e,e,z),(-e,e,z)],np.float32)
def light_all(meshes,libs,insts,extra=None,k=36):
    """meshes: dict name->soup, libs: name->soup, insts: name->(n,4,4); adds vs / vg to every soup"""
    tri=realise([m for k,m in meshes.items() if k!='clearglass'],libs,insts,skip=('cend','kend')); W=World(tri if extra is None else np.concatenate([tri,extra.reshape(-1,3)])); 
    for L in meshes.values(): p,n,iv=uniq(L); a,b=W.light(p,n,k); L['vs'],L['vg']=a[iv],b[iv]
    for nm,T_ in insts.items():
        L=libs[nm]; p,n,iv=uniq(L,4); q=np.unique(np.linspace(0,len(T_)-1,7).astype(int)[1:-1]) if len(T_)>4 else [0]; A=[];B=[]
        for i in q: M_=T_[i]; nn=n@np.linalg.inv(M_[:3,:3]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]; a,b=W.light(place(p,M_),nn,24); A.append(a); B.append(b)
        c=L.get('cav',1.); L['vs'],L['vg']=np.median(A,0)[iv]*c,np.median(B,0)[iv]*c
