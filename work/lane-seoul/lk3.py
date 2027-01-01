import sys,os; sys.path[:0]=[os.getcwd(),os.environ['S']]
import numpy as np, tilemuseum as Q, hanok as H, look; look.PAL=look.pal(); look.PAL.update(look.GR)
O='/private/tmp/claude-501/s/530539955265/scratchpad/'
def one(f,lite,*a):
    S=H.Scene(); S.g('b'); f(S,*a,lite) if f is not Q.stairs else None; return S if lite else H.libs(S)
from parts import M
def flat(S):
    o=M(); [o.merge(m) for m in S.m.values() if m.v]
    for n,A in S.inst.items():
        m=S.lib[n][1]; V=np.concatenate(m.v)
        for X in np.concatenate(A): k=sum(len(v) for v in o.v); o.v.append(V@X[:3,:3].T+X[:3,3]); o.f+=[[i+k for i in f] for f in m.f]; o.mat+=m.mat; o.sm+=m.sm; o.rnd+=m.rnd
    r=H.Scene(); r.m['b']=o; return r
tr=lambda S:sum(len(f)-2 for m in S.m.values() for f in m.f)
at=[[0,0,0,20,8.6,3.9]]; a=flat(one(Q.sprawl,False,at)); b=flat(one(Q.sprawl,True,at)); c=flat(one(Q.spread,False,at)); print(a.m.keys(),[tr(x) for x in(a,b,c)])
for s,n in((a,'near'),(b,'far')):
    V=np.concatenate(s.m['b'].v); print(n,V.min(0).round(2),V.max(0).round(2))
look.strip([look.Look(s).shot((0,-16,1.4),(0,0,1.8),36,(900,500)) for s in(a,c)],O+'pine.jpg')
