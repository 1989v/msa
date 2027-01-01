import numpy as np,os,sys,cv2
from scipy.interpolate import CubicSpline
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju'); P=np.load(S+'/mg/sw_P.npy')
L=np.array([(0.3,6.9,7.8),(3.7,7.2,8.0),(6.8,5.2,8.9),(8.6,2.0,10.6),(8.8,-1.6,13.2),(7.7,-4.0,16.8),(6.7,-2.8,20.7),(4.4,.2,22.3),(2.1,3.2,20.7),(1.1,4.4,17.0),(0.7,3.4,13.4),(0.8,.7,10.3),(1.5,-2.6,7.7),(3.3,-6.2,5.8),(6.4,-9.7,5.3)])
i=int(np.linalg.norm(P-[.3,6.9,7.8],axis=1).argmin()); j=int(np.linalg.norm(P-[6.8,-10.2,5.4],axis=1).argmin()); P=np.r_[P[:i],L,P[j+1:]].round(1); print(i,j,len(P)); np.save(S+'/mg/sw_K.npy',P)
A=np.r_[P,P[:1]]; c=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))],A,bc_type='periodic'); t=np.linspace(0,c.x[-1],3000); Q=c(t); d1,d2=c(t,1),c(t,2); R=np.linalg.norm(d1,axis=1)**3/np.linalg.norm(np.cross(d1,d2),axis=1); print('len',np.linalg.norm(np.diff(Q,axis=0),axis=1).sum().round(1),'size',np.ptp(Q,axis=0).round(1),'min R',R.min().round(1),Q[R.argmin()].round(1))
sys.argv=['x','15.5']; src=open(S+'/mg/sw_fit.py').read().split('K=np.array')[0]; exec(src)
XY=N+Q[:,:2]*[q,-q]; U,V,d=proj(p,XY,Q[:,2]+.7); a=cv2.imread(S+'/ref/swx/m4.jpg'); a=cv2.resize(a[110:720],None,fx=1.9,fy=1.9)
for k in range(len(Q)-1): cv2.line(a,(int(U[k]*1.9),int((V[k]-110)*1.9)),(int(U[k+1]*1.9),int((V[k+1]-110)*1.9)),(0,0,255),2)
b=cv2.imread(S+'/ref/swx/v3.jpg'); H3=133.*17/15.5; k3=1/(1-(Q[:,2]+.7)/H3); G=N+Q[:,:2]*[q,-q]*k3[:,None]
for k in range(len(Q)-1): cv2.line(b,tuple(int(v) for v in G[k]),tuple(int(v) for v in G[k+1]),(0,0,255),2)
b=cv2.resize(b[130:1210,300:1450],None,fx=a.shape[0]/1080,fy=a.shape[0]/1080); cv2.imwrite(S+'/sw/check.jpg',np.hstack([a,b]))
