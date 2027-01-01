import sys,time; sys.path.insert(0,'.')
import ddp,numpy as np
t=time.time(); s=ddp.sheets(False); print(round(time.time()-t,1),'s',s['miss'],'up',s['up'].n,sum(map(len,s['up'].F)),'lo',s['lo'].n,sum(map(len,s['lo'].F)),'ring',len(s['o']))
PU=np.concatenate(s['up'].P); PL=np.concatenate(s['lo'].P); zu,zl=ddp.up(PU),ddp.low(PL); print('up',zu.min(),zu.max(),'low',zl.min(),zl.max())
n=len(s['o']); print('edge match',np.abs(zu[:n]-zl[:n]).max())
