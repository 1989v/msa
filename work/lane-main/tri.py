"""python tri.py <id prefix>… : how many triangles each near model draws, repeated pieces counted"""
import sys,os,glob,pickle,numpy as np
W=os.environ['DIORAMA_WORK']; tri=lambda d: np.asarray(d['p']).reshape(-1,3).shape[0]//3 if 'i' not in d else np.asarray(d['i']).size//3
tot=0
for p in sys.argv[1:]:
    for f in sorted(glob.glob(f'{W}/near/{p}*.pkl')):
        D=pickle.load(open(f,'rb')); a=sum(tri(v) for v in D['mesh'].values() if isinstance(v,dict)); R=[]
        for n,v in D['lib'].items(): k=len(D['inst'].get(n,[])); R.append((tri(v)*k,n,tri(v),k))
        R.sort(reverse=True); s=a+sum(r[0] for r in R); tot+=s; print(f'{os.path.basename(f):20s} {s:8d}  own {a:7d} ',[(n,t,k) for _,n,t,k in R[:5]])
print('all',tot)
