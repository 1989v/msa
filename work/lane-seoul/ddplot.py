import sys; sys.path.insert(0,'.')
import ddp,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=ddp.sheets(False); fig,ax=plt.subplots(1,2,figsize=(30,24))
for a,k in zip(ax,('up','lo')):
    P=np.concatenate(s[k].P); F=np.concatenate(s[k].F); a.triplot(P[:,0],P[:,1],F,lw=.35,color='k'); a.set_aspect('equal'); z=(ddp.up if k=='up' else ddp.low)(P); c=a.tricontour(P[:,0],P[:,1],F,z,levels=np.arange(-8,28,1.),cmap='turbo',linewidths=1.1); a.clabel(c,fontsize=8)
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=68)
