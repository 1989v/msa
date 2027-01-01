import json,numpy as np,mounds
from parts import I
D=json.load(open('regions/muryeong.json')); a=next(w for w in D['works'] if w['id']=='mr-tombs')['args']; S=mounds.grounds(**a)[0]; m=S.groups['b'] if hasattr(S,'groups') else S.g('b')
V=S.over['foot']; F=[f for f in m.f if max(f)<len(V)] if hasattr(m,'f') else None
if F is None: print([k for k in vars(m)]); raise SystemExit
F=np.array([f for f in F if len(f)==3]); mt=np.array(m.mat[:len(F)]) if len(np.ravel(m.mat[0]))==1 else None
n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); nz=n[:,2]/np.linalg.norm(n,axis=1); c=V[F].mean(1)[:,:2]+[60,90]; w=nz<.80
ar=np.linalg.norm(n,axis=1)/2; lab=np.array([m.mat[i] for i in range(len(F))]) if len(m.mat)>=len(F) else np.zeros(len(F))
turf=np.array([np.ravel(x)[0]==I['ground'] for x in lab]); print('turf faces',turf.sum())
b=turf&(nz<.86)&(ar>.03); print('big steep',b.sum())
o=np.argsort(nz); o=[i for i in o if b[i]]
import collections; g=collections.defaultdict(list)
for i in o: g[tuple((c[i]//10*10).astype(int))].append((round(float(np.degrees(np.arccos(nz[i])))),round(float(ar[i]),2)))
for k,v in sorted(g.items(),key=lambda x:-len(x[1])): print(k,len(v),v[:4])
