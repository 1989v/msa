import numpy as np,os
from scipy.interpolate import splprep,splev,CubicSpline
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju'); X=np.load(S+'/mg/sw_course.npy')[:-1]; X=X-[0,0,.7]
# the ends around the seam join smoothly
Y=np.r_[X,X[:1]]; tck,u=splprep(Y.T,s=len(X)*.30**2,per=1); D=np.array(splev(np.linspace(0,1,4001),tck)).T
l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]; k=84; P=np.stack([np.interp(np.arange(k)/k*l[-1],l,D[:,i]) for i in range(3)],1).round(1)
A=np.r_[P,P[:1]]; c=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))],A,bc_type='periodic'); t=np.linspace(0,c.x[-1],2000); d1,d2=c(t,1),c(t,2); R=np.linalg.norm(d1,axis=1)**3/np.linalg.norm(np.cross(d1,d2),axis=1); Q=c(t)
print('len',l[-1].round(1),'min radius',R.min().round(2),[(int(t[i]/c.x[-1]*k),R[i].round(1),Q[i].round(1).tolist()) for i in np.argsort(R)[:200:25]],'size',np.ptp(Q,axis=0).round(1)); print('steep',[(i,round(float(np.degrees(np.arcsin(d1[j,2]/np.linalg.norm(d1[j]))))) ) for i in range(0,k,3) for j in [int(i/k*2000)]])
print(','.join('(%g,%g,%g)'%tuple(p) for p in P)); np.save(S+'/mg/sw_P.npy',P); np.save(S+'/mg/sw_course.npy',np.r_[Q,Q[:1]]) if 0 else None
print([(n,int(np.linalg.norm(P[:,:2]-c_,axis=1).argmin())) for n,c_ in dict(top=(3,.5),jun=(19.6,14.3)).items()])
