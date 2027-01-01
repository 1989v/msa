import sys,os; sys.path.insert(0,os.getcwd())
import numpy as np,bamboogrove as B, kit
from parts import MATS; print(len(MATS))
def tris(S): 
    t=sum(sum(len(f)-2 for f in m.f) for m in S.m.values()); L={k:sum(len(f)-2 for f in v[1].f) for k,v in S.lib.items()}; i=sum(L[k]*len(np.concatenate(v)) for k,v in S.inst.items()); return t,i,sum(len(np.concatenate(v)) for v in S.inst.values()),L
q=[(x,6*np.sin(x/18),0) for x in np.arange(-50,51,2.)]
for lite in(1,0): print(tris(B.lane(q,18,88,lite=bool(lite))))
print(tris(B.signarch()[0]),tris(B.intaketower()[0]),tris(B.mums([['y',0,0,0,20,0,0]])),tris(B.poppies([(0,0,0)]*10)),tris(B.steps(q[:8])[0]))
S=B.grove([(0,0),(60,0),(60,40),(0,40)],[(0,0,0),(60,0,0),(60,40,0),(0,40,0)]); print(tris(S))
