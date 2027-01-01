import os,sys; sys.path.insert(0,os.getcwd())
import numpy as np, parts as P, landmarks
for k,a in (('turtlewarship',{}),('panokseon',{}),('namestone',dict(text='若無湖南是無國家')),('strawwraps',dict(at=[[0,0,1.2]]))):
    F,N,pt=landmarks.MAKE[k](**a); V=np.concatenate([np.concatenate(m.v) for m in F.m.values()]) if F.m else None; print(k,V.min(0).round(2) if V is not None else None,V.max(0).round(2) if V is not None else None,{p:(tuple(np.round(q,1)) if not isinstance(q,(list,dict)) else q) for p,*q in []})
