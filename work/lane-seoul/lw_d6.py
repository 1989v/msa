import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
import lw_d5 as A, numpy as np
from silpose import *
from lw_d2 import SIL,PTS2,PX,x,y,D2
V=PTS2
def res(p,free,use):
    q=np.r_[p[:4],0.,p[4],p[5] if free else 0,p[6],p[7]]; o=[]
    for s in SIL[:use]: R=RING[s[0]]; t=A.pj(q,np.c_[R,np.full(len(R),s[3] if len(s)>3 else 30.)],'pin')[:,0]; o.append((t.min() if s[1]=='L' else t.max())-s[2])
    o+=list((A.pj(q,[a for a,b in V],'pin')-np.array([b for a,b in V])).ravel()); o+=list((A.pj(q,[a for a,b in A.G],'pin')-np.array([b for a,b in A.G])).ravel()); o+=list((A.pj(q,[(*a,p[7]) for a,b in A.WT],'pin')-np.array([b for a,b in A.WT])).ravel()); o.append((p[7]+5)*3); return np.array(o)
def go(free,use):
    out=[]
    for s in((-140,-735,90),(-187,-994,68),(-150,-600,70),(-300,-900,80),(0,-800,90)):
        for k in(.45,.6,.75):
            v=np.array([30,20,0])-np.array(s,float); r=least_squares(res,[*s,np.arctan2(v[1],v[0])-.08,k*3840,0,200,-5],args=(free,use),loss='soft_l1',f_scale=8,max_nfev=1500,x_scale=[50,50,20,.1,300,300,300,2]); out.append((r.cost,r))
    out.sort(key=lambda a:a[0]); return out[0]
if __name__=='__main__':
    for free,use in((0,4),(1,4),(1,8)): c,r=go(free,use); print(free,use,r.x.round(2).tolist(),round(c)); print('  ',r.fun.round().tolist())
