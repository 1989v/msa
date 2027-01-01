"""peek.py out.jpg 'make args-json' azimuth elevation dist tx ty tz ... : ray-cast preview of works, front and back faces told apart (back = magenta)"""
import sys,json,re,os,numpy as np,time; sys.path.insert(0,'.')
import landmarks,trimesh
from parts import MATS
from PIL import Image
from trimesh.ray.ray_pyembree import RayMeshIntersector
pal=open(os.path.expanduser('~/IdeaProjects/msa-diorama-chungcheong/portal-fe/src/pages/place/tour3d/diorama/palette.ts')).read()
C=[]
for m in MATS: q=re.findall(r"\b"+m+r": \[(\d+), (\d+), (\d+)\]",pal); C.append(tuple(map(int,q[-1])) if q else (150,150,150))
C=np.array(C,float)
out,spec,fine,*views=sys.argv[1:]; name,_,a=spec.partition(' '); R=landmarks.MAKE[name](**json.loads(a or '{}')); sc=R[1] if fine=='1' and R[1] is not None else R[0]
V=[];F=[];K=[];n=0
for g in sc.m.values():
    if not g.v: continue
    v=np.concatenate(g.v); 
    for f,m in zip(g.f,g.mat):
        for i in range(1,len(f)-1): F.append([f[0]+n,f[i]+n,f[i+1]+n]); K.append(m)
    V.append(v); n+=len(v)
V=np.concatenate(V); F=np.array(F); K=np.array(K); tm=trimesh.Trimesh(V,F,process=False); print(name,'tris',len(F),'bounds',V.min(0).round(1),V.max(0).round(1)); ri=RayMeshIntersector(tm); ims=[]
sun=np.array([-.45,-.6,.66]); sun/=np.linalg.norm(sun); w,h=760,560
fn=tm.face_normals
for q in views:
    az,el,d,tx,ty,tz=map(float,q.split(',')); az,el=np.radians(az),np.radians(el); t=np.array([tx,ty,tz]); e=t+d*np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); f=(t-e)/np.linalg.norm(t-e); r=np.cross(f,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,f)
    X,Y=np.meshgrid((np.arange(w)-w/2)/h*.9,(h/2-np.arange(h))/h*.9); D=f+X[...,None]*r+Y[...,None]*u; D=D.reshape(-1,3); D/=np.linalg.norm(D,axis=1)[:,None]; O=np.broadcast_to(e,D.shape); i=ri.intersects_first(O,D); im=np.full((w*h,3),(196,212,226),float); k=i>=0; nn=fn[i[k]]; fr=(nn*D[k]).sum(1)<0; loc=ri.intersects_location(O[k],D[k],multiple_hits=False); P=np.zeros((k.sum(),3)); P[loc[1]]=loc[0]; l=np.clip(nn@sun,0,1); sh=ri.intersects_any(P+nn*np.where(fr,1,-1)[:,None]*.02,np.broadcast_to(sun,P.shape)); c=C[K[i[k]]]*((.42+.10*nn[:,2:])+.75*(l*~sh)[:,None]); c[~fr]=(230,0,230); im[k]=c; ims.append(np.clip(im,0,255).reshape(h,w,3).astype(np.uint8))
Image.fromarray(np.hstack(ims)).save(out,quality=88)
