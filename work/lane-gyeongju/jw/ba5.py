"""how well do other distances of the cliff fit? the corners are held near a given distance from the yard along their rays"""
import sys,os,numpy as np; import ba4; from ba4 import *
o=np.array([20.,-35.,1.6]); i0=2+3*FN.index('L1'); m=len(G)
def rep(v): r=R(v); sk=np.concatenate([skyres(v[n+7*i:][:7],k) for i,k in enumerate(K)]); return sk
for s in(.85,1.,1.15,1.3,1.5,1.7):
    w=ba4.v.copy(); g=w[i0:i0+3*m].reshape(-1,3); g=o+(g-o)*s; w[i0:i0+3*m]=g.ravel(); c0=g.mean(0)
    def RR(v): g=v[i0:i0+3*m].reshape(-1,3); return np.r_[R(v),((np.hypot(*(g.mean(0)-o)[:2])-350*s)/2)]
    q=least_squares(RR,w,x_scale=xs,loss='soft_l1',f_scale=2,max_nfev=200); v=q.x; P=pts(v); sk=rep(v); px=np.concatenate([(proj(v[n+7*i:][:7],np.array(P[a]),WH[k])-u)/WH[k][0]*900 for i,k in enumerate(K) for a,u in O[k].items() if a in G])
    print(s,'cost',round(q.cost,1),'sky rms',round(float(np.sqrt((sk**2).mean())),2),'rock px rms',round(float(np.sqrt((px**2).mean())),2),'Bl',np.round(P['Bl']).astype(int),'L1',np.round(P['L1']).astype(int),'Dt',np.round(P['Dt']).astype(int),'Af',np.round(P['Af']).astype(int))
