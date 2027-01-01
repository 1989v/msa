"""run every maker of the region file and print triangle counts of the far and near shapes"""
import sys,json,time,traceback; sys.path[:0]=['.']
import numpy as np, landmarks as L
reg=json.load(open('regions/seomun.json')); only=sys.argv[1:]
def tri(S):
    if S is None: return 0
    n=0
    for k,m in S.m.items(): n+=sum(len(f)-2 for F in m.f for f in F) if isinstance(m.f[0] if m.f else 0,list) and m.f and isinstance(m.f[0][0],(list,tuple)) else sum(max(len(f)-2,0) for f in m.f)
    return n
tot=0
for w in reg['works']:
    if only and not any(w['id'].startswith(o) for o in only): continue
    try:
        t=time.time(); F,N,P=L.MAKE[w['make']](**w['args'])
        def cnt(S):
            if S is None: return 0
            a=0
            for m in S.m.values():
                for f in getattr(m,'f',[]): 
                    f=np.asarray(f); a+=len(f) if f.ndim==2 else 1
            return a
        a,b=cnt(F),cnt(N); tot+=a; print(w['id'],a,b,round(time.time()-t,1),[p[0] if isinstance(p,(tuple,list)) else p for p in P])
    except Exception: print(w['id'],'FAILED',traceback.format_exc().strip().split('\n')[-3:])
print('far faces',tot)
