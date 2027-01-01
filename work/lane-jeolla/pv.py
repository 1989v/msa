"""quick look at one maker: python pv.py out.jpg maker 'args dict' near|far cam..."""
import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.environ['S'])
import numpy as np,trimesh,cv2,landmarks,json
from prev import shot,col
from parts import MATS
from trimesh.ray.ray_pyembree import RayMeshIntersector
import re
p=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); PAL={m[0]:tuple(map(int,m[1].split(','))) for m in re.findall(r"(\w+)\s*:\s*\[\s*(\d+\s*,\s*\d+\s*,\s*\d+)",p)}
out,mk,args,which=sys.argv[1:5]; F,N,pts=landmarks.MAKE[mk](**eval(args)); S=F if which=='far' or N is None else N; V=[];Fa=[];C=[];n=0
def put(m,M=None):
    global n
    v=np.concatenate(m.v); v=v if M is None else v@M[:3,:3].T+M[:3,3]; fl=M is not None and np.linalg.det(M[:3,:3])<0
    for f,mt in zip(m.f,m.mat):
        c=PAL.get(MATS[mt],(140,130,120))
        for q in range(1,len(f)-1): Fa.append((f[0]+n,f[q]+n,f[q+1]+n)); C.append(c)
    V.append(v); n+=len(v)
for k,m in S.m.items():
    if m.v: put(m)
body=len(Fa)
for k,ms in S.inst.items():
    for q in ms:
        for X in (q if np.ndim(q)==3 else [q]): put(S.lib[k][1],np.asarray(X))
V=np.concatenate(V);Fa=np.array(Fa);C=np.array(C,float); print(mk,which,'body',body,'inst',{k:sum(len(q) if np.ndim(q)==3 else 1 for q in v) for k,v in S.inst.items()},'lib',{k:len(v[1].f) for k,v in S.lib.items()},'size',V.min(0).round(1),V.max(0).round(1)); print('no colour',{MATS[mt] for m in S.m.values() for mt in m.mat if MATS[mt] not in PAL})
m=trimesh.Trimesh(V,Fa,process=False); R=RayMeshIntersector(m); w=V[Fa]; Nn=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); Nn/=np.linalg.norm(Nn,axis=1)[:,None]+1e-9
import prev; I_=[]
for c in sys.argv[5:]: k,q=c.split('='); i=shot(R,Fa,Nn,C,[float(v) for v in q.split(',')],W=1100,H=760).copy(); cv2.putText(i,k,(8,28),0,.9,(0,0,255),2); I_.append(i)
if len(I_)%2 and len(I_)>1: I_.append(I_[0]*0)
cv2.imwrite(out,cv2.vconcat([cv2.hconcat(I_[a:a+2]) for a in range(0,len(I_),2)]) if len(I_)>1 else I_[0],[1,88])
