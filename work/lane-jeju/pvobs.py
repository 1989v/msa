"""quick look at the observatory without baking, next to the photograph: python pvobs.py out.jpg [fine]"""
import sys,os,json,re; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.path.expandvars('$S'))
import numpy as np, trimesh, cv2, marshobs as M
from trimesh.ray.ray_pyembree import RayMeshIntersector
from parts import MATS
import pv
t=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); col={k:tuple(map(int,v)) for k,*v in re.findall(r"(\w+): \[(\d+), (\d+), (\d+)\]",t)}
o=json.load(open('landmarks.json')); o=next(l for l in o if l.get('id')=='suncheon-observatory'); b=o['args']['body']; b=b[0][0] if isinstance(b[0][1],(int,float)) and not isinstance(b[0][0],(int,float)) else b
S=M.observatory(b)[1 if len(sys.argv)>2 else 0]; m=S.m['b']; V=np.concatenate(m.v); F=[];C=[]
for f,mt in zip(m.f,m.mat):
    if MATS[mt]=='hothouse': continue
    for q in range(1,len(f)-1): F.append((f[0],f[q],f[q+1])); C.append(col.get(MATS[mt],(150,120,90)))
F=np.array(F); C=np.array(C,float); w=V[F]; N=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); k=np.linalg.norm(N,axis=1)>1e-7; F,C,N=F[k],C[k],N[k]; N/=np.linalg.norm(N,axis=1)[:,None]
R=RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); eye=np.array([-78.29,-.66,1.6]); y,p=-.1,np.arctan(124/1074.); d=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),np.sin(p)]); im=pv.shot(R,F,N,C,[*eye,*(eye+d*50),np.degrees(2*np.arctan(480/1074.))],960,640,sun=(-.55,-.55,.62)); ph=cv2.imread(os.path.expandvars('$S/ref/sc/b.jpg')); cv2.imwrite(sys.argv[1],cv2.resize(np.vstack([ph[60:500],im[60:500]]),None,fx=1.5,fy=1.5))
