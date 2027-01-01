"""lodcount.py <site> : 작업물마다 먼 모형과 가까운 모형의 삼각형 수, 첫 화면 카메라까지의 거리. 먼 모형이 무거운 것을 찾는다"""
import sys,json,importlib,numpy as np
import place as PL
s=json.load(open(f'sites/{sys.argv[1]}.json')); reg=sys.argv[2]; r=json.load(open(f'regions/{reg}.json')); v=s['view'][:3]
def tris(S):
    if S is None: return 0
    k=sum(sum(len(f)-2 for f in m.f) for m in S.m.values())
    for n,L in S.inst.items():
        if n in S.lib and S.lib[n][0]=='m': k+=sum(len(f)-2 for f in S.lib[n][1].f)*sum(len(np.asarray(a).reshape(-1,4,4)) for a in L)
    return k
import glasshouse,works,garden,steelmuseum
from importlib import import_module
def find(n):
    for m in PL.MAKERS if hasattr(PL,'MAKERS') else ():
        if n in m: return m[n]
    for mod in(glasshouse,garden,steelmuseum,works):
        if n in getattr(mod,'MAKE',{}): return mod.MAKE[n]
        if hasattr(mod,n): return getattr(mod,n)
R=[]
for w in r['works']:
    f=find(w['make'])
    if not f: print('?',w['make']); continue
    a=f(**w['args']); R.append((tris(a[0]),tris(a[1]) if a[1] is not None else -1,round(float(np.hypot(w['at'][0]-v[0],w['at'][1]-v[1]))),w['id'],w['make'],w.get('r')))
for q in sorted(R,reverse=True)[:22]: print(*q)
print('sum far',sum(q[0] for q in R))
