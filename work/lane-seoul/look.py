"""look: quick ray-traced look at a maker's mesh. shot(scene or M list, eye, target, fov, size) -> image"""
import re,numpy as np,trimesh,os
from PIL import Image
from trimesh.ray.ray_pyembree import RayMeshIntersector
from parts import MATS
GR={'granite':(168,165,158),'foam':(225,235,240)}
def pal():
    t=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); return {k:tuple(map(int,v.split(','))) for k,v in re.findall(r"(\w+): \[(\d+, ?\d+, ?\d+)\]",t)}
PAL=pal(); PAL.update(GR)
class Look:
    def __init__(s,S,ground=0.,extra=None):
        V=[];F=[];C=[];SM=[];n=0
        for m in (S.m.values() if hasattr(S,'m') else [S]):
            if not m.v: continue
            v=np.concatenate(m.v)
            for f,a,sm,r in zip(m.f,m.mat,m.sm,m.rnd):
                c=PAL.get(MATS[a],(170,170,170))
                for i in range(1,len(f)-1): F.append((f[0]+n,f[i]+n,f[i+1]+n)); C.append(np.array(c)*(.9+.2*r)); SM.append(sm)
            V.append(v); n+=len(v)
        V=np.concatenate(V); F=np.array(F)
        if ground is not None:
            e=400; V=np.r_[V,[(-e,-e,ground),(e,-e,ground),(e,e,ground),(-e,e,ground)]]; F=np.r_[F,[(n,n+1,n+2),(n,n+2,n+3)]]; C+=[(165,163,158)]*2; SM+=[False]*2
        s.V,s.F,s.C,s.SM=V,F,(np.array(C,float)/255)**2.2,np.array(SM); s.mesh=trimesh.Trimesh(V,F,process=False); s.r=RayMeshIntersector(s.mesh)
        fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); s.fn=fn/(np.linalg.norm(fn,axis=1)[:,None]+1e-12); vn=np.zeros_like(V); [np.add.at(vn,F[:,k],np.where(s.SM[:,None],fn,0)) for k in range(3)]; s.vn=vn/(np.linalg.norm(vn,axis=1)[:,None]+1e-12)
    def shot(s,eye,at,fov=30,size=(900,900),sun=(-.45,-.75,.75),spec=.25,ao=20,up=(0,0,1)):
        W,H=size; eye,at=np.array(eye,float),np.array(at,float); f=at-eye; f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); k=np.tan(np.radians(fov)/2)
        X,Y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2); D=f+(X[...,None]*W/H*r+Y[...,None]*u)*k; D=D.reshape(-1,3); D/=np.linalg.norm(D,axis=1)[:,None]
        t=s.r.intersects_first(np.repeat(eye[None],len(D),0),D); hit=t>=0; img=np.tile(np.array([.55,.70,.92]),(len(D),1)); i=t[hit]; d=D[hit]
        a,b,c=(s.V[s.F[i,j]] for j in range(3)); n=s.fn[i]; dist=((a-eye)*n).sum(1)/((d*n).sum(1)+1e-12); p=eye+d*dist[:,None]
        v0,v1,v2=b-a,c-a,p-a; d00,d01,d11,d20,d21=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1),(v2*v0).sum(1),(v2*v1).sum(1); q=d00*d11-d01*d01+1e-15; w1=(d11*d20-d01*d21)/q; w2=(d00*d21-d01*d20)/q; w0=1-w1-w2
        ns=s.vn[s.F[i,0]]*w0[:,None]+s.vn[s.F[i,1]]*w1[:,None]+s.vn[s.F[i,2]]*w2[:,None]; ns/=np.linalg.norm(ns,axis=1)[:,None]+1e-12; ns=np.where(s.SM[i][:,None],ns,n); back=(n*d).sum(1)>0; n=np.where(back[:,None],-n,n); ns=np.where((ns*d).sum(1)[:,None]>0.2,-ns,ns); o=p+n*.004
        L=np.array(sun,float); L/=np.linalg.norm(L); sh=s.r.intersects_any(o,np.repeat(L[None],len(o),0)); lam=np.clip((ns*L).sum(1),0,1)*~sh; rng=np.random.default_rng(1); A=np.zeros(len(o))
        for _ in range(ao): e=rng.normal(size=(len(o),3)); e/=np.linalg.norm(e,axis=1)[:,None]; e=n+e*.98; e/=np.linalg.norm(e,axis=1)[:,None]; A+=~s.r.intersects_any(o,e)
        A/=ao; h=L-d; h/=np.linalg.norm(h,axis=1)[:,None]; sp=np.clip((ns*h).sum(1),0,1)**30*lam
        img[hit]=s.C[i]*(lam[:,None]*np.array([1.5,1.42,1.28])+(A*(.62+.38*ns[:,2]))[:,None]*np.array([.62,.72,.86]))+(sp*spec)[:,None]
        return Image.fromarray((np.clip(img,0,1)**(1/2.2)*255).astype(np.uint8).reshape(H,W,3))
def strip(ims,out): 
    h=max(i.size[1] for i in ims); o=Image.new('RGB',(sum(i.size[0] for i in ims),h)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.size[0]
    o.save(out,quality=92)
