import sys,json,runpy,numpy as np,collections
sys.argv=['landmarks.py']
import landmarks,parts
try: parts.load()
except Exception as e: print('load',e)
from landmarks import hall
F,N,P=hall(dict(w=5.7,d=5.7,nx=1,ny=1,sides=8,roof='moim',steps=1,col=2.9,base=.02,over=2.95,front='O',podium=False,pads=False))
MN=parts.MATS
for k,m in N.m.items():
    V=np.concatenate(m.v); c=collections.defaultdict(list)
    for f,a in zip(m.f,m.mat): c[a].append(V[f][:,2].mean())
    print('M',k,len(m.f),{MN[a]:(len(z),round(min(z),2),round(max(z),2)) for a,z in c.items()})
for k,l in N.inst.items():
    b=N.lib[k]; Z=[t[2,3] for x in l for t in (x if isinstance(x,list) else [x])]; print('I',k,type(b[0]),b[0] if isinstance(b[0],str) else '',len(Z),round(min(Z),2),round(max(Z),2), {MN[a] for a in getattr(b[1],'mat',[])} if hasattr(b[1],'mat') else '')
