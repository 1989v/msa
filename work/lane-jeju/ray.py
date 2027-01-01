# quick look at geometry by ray casting, without baking. usage: ray.py out.jpg prefix(es) ex,ey,ez,tx,ty,tz [sun az,el] ; z over the sea
import sys,os,json; sys.path.insert(0,os.getcwd()); import numpy as np,trimesh,cv2,time,importlib
from trimesh.ray.ray_pyembree import RayMeshIntersector
def mesh(items,mods,rock=None,far=False):
    V=[];F=[];M=[];n=0
    for l in items:
        for m in mods:
            if l['make'] in m.MAKE: f=m.MAKE[l['make']]; break
        a=dict(l['args']); S=f(**a); S=S[0] if far or S[1] is None else S[1]; g=S.g('b'); v=np.concatenate([np.asarray(x,float).reshape(-1,3) for x in g.v]); o=l['at']
        v=v+np.array([o[0],o[1],o[2]]); V.append(v)
        for q,mt in zip(g.f,g.mat):
            for i in range(1,len(q)-1): F.append([q[0]+n,q[i]+n,q[i+1]+n]); M.append(mt)
        n+=len(v)
    return np.concatenate(V),np.array(F),np.array(M)
def shot(out,V,F,M,eye,tgt,az=235,el=42,W=1000,H=600,fov=40,cols=None):
    T=trimesh.Trimesh(V,F,process=False); R=RayMeshIntersector(T); eye=np.array(eye,float); d=np.array(tgt,float)-eye; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,d); k=np.tan(np.radians(fov)/2); X,Y=np.meshgrid((np.arange(W)+.5-W/2)/(H/2)*k,-(np.arange(H)+.5-H/2)/(H/2)*k); D=(d+X[...,None]*r+Y[...,None]*u).reshape(-1,3); D/=np.linalg.norm(D,axis=1)[:,None]
    i=R.intersects_first(np.repeat(eye[None],len(D),0),D); hit=i>=0; N=T.face_normals; n=N[i]; n*=-np.sign((n*D).sum(1))[:,None]; a0=V[F[i,0]]; t=((a0-eye)*N[i]).sum(1)/((D*N[i]).sum(1)+1e-12); P=eye+D*t[:,None]; a,e=np.radians(90-az),np.radians(el); s=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); lit=np.zeros(len(D),bool); q=hit&((n@s)>0); lit[q]=~R.intersects_any(P[q]+n[q]*.02,np.repeat(s[None],q.sum(),0)); amb=.30+.25*n[:,2].clip(0); base=np.array([(cols or {}).get(int(m),(.55,.50,.43)) for m in range(M.max()+1)])[M[i]]; c=base*(amb+1.1*lit*(n@s).clip(0))[:,None]; sky=np.array([.55,.72,.92]); sea=np.array([.18,.34,.42]); below=(D[:,2]<0); bg=np.where(below[:,None],sea,sky); ts=-eye[2]/np.where(D[:,2]<0,D[:,2],-1e-9); under=hit&below&(t>ts); c=np.where(under[:,None],sea*.9+.1*c,c); c=np.where(hit[:,None],c,bg); cv2.imwrite(out,(np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8).reshape(H,W,3)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,90])
