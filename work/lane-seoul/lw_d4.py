import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
import lw_d3 as L, numpy as np
from silpose import *
from lw_d2 import SIL,PX,x,y,D2
W,H=D2
P=[((29.7,1.9,555),(1622,187)),((5.3,-311.,0),L.Q(1076,236)),((27.,-325.,0),L.Q(1246,263)),((-45.2,-50.2,0),(x(615),y(398))),((139.3,58.6,0),(x(1120),y(345)))]
def res(p,S_):
    o=[]
    for s in S_: R=RING[s[0]]; q=proj(p,np.c_[R,np.full(len(R),s[3] if len(s)>3 else 30.)],W,H)[:,0]; o.append((q.min() if s[1]=='L' else q.max())-s[2])
    o+=list((proj(p,np.array([a for a,b in P],float),W,H)-np.array([b for a,b in P])).ravel()); o+=list(proj(p,np.array([a for a,b in PX],float),W,H)[:,0]-[b for a,b in PX]); return np.array(o)
S_=SIL[:4]; out=[]
for s in((-140,-735,90),(-187,-994,68),(-60,-800,90),(-300,-700,80),(-300,-900,80)):
    for k in(.4,.55,.75):
        v=np.array([30,20,0])-np.array(s,float); r=least_squares(res,[*s,np.arctan2(v[1],v[0])-.08,.05,k*W],args=(S_,),loss='soft_l1',f_scale=8,max_nfev=900,x_scale=[50,50,20,.1,.05,300]); out.append((r.cost,r))
out.sort(key=lambda a:a[0])
for c,r in out[:1]: print(r.x.round(2).tolist(),round(c)); print('   ',r.fun.round().tolist())
np.save('~/.cache/msa-diorama/lane-seoul/lw_day3.npy',out[0][1].x)
