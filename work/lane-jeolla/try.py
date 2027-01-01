import time,sys,json,parts; parts.bracket_textures(); import landmarks
def go(*L):
    for n,k in L:
        t=time.time(); F,N,P=landmarks.MAKE[n](**k); c=lambda S:sum(len(m.f) for m in S.m.values()) if S else 0; l=lambda S:{a:len(v[1].f) for a,v in S.lib.items()} if S else {}; b=lambda S:[np.round(f(np.concatenate([np.concatenate(m.v) for m in S.m.values() if m.v]),axis=0),1).tolist() for f in(np.min,np.max)]; print(n,round(time.time()-t,1),c(F),l(F),c(N),l(N),b(N) if N else '')
import numpy as np
