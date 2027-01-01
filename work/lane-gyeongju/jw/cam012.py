"""camera of photo 012 from the priests' house and the cliff behind it: cam012.py"""
import sys,os,numpy as np,json; sys.path[:0]=['.',os.environ['S']+'/jw']; import jgr,juwang
from scipy.optimize import least_squares
F,N,P=juwang.tuffwall(**jgr.args()); m=N.m['b']; V=np.concatenate(m.v); W=np.c_[jgr.AT+V[:,:1]*jgr.S_+V[:,1:2]*jgr.E_,V[:,2]]
YO=((-3.2,.2),-76.6); a=np.radians(YO[1]); w=lambda x,y,z:[YO[0][0]+x*np.cos(a+np.pi/2)+y*np.cos(a+np.pi),YO[0][1]+x*np.sin(a+np.pi/2)+y*np.sin(a+np.pi),z]
K=[(w(-13.15,-5.85,5.4),(180,436)),(w(13.15,-5.85,5.4),(1200,435)),(w(-10.9,0,7.7),(330,343)),(w(10.9,0,7.7),(1047,347)),(w(11.8,-4.8,.5),(1090,612)),(w(-11.8,-4.8,.5),(283,588)),(w(0,-5.9,4.25),(640,478))]
X=np.array([k[0] for k in K]); U=np.array([k[1] for k in K],float)
def proj(p,X):
    y,q=np.radians(p[3:5]); f=np.array([np.cos(y)*np.cos(q),np.sin(y)*np.cos(q),np.sin(q)]); rt=np.array([np.sin(y),-np.cos(y),0]); up=np.cross(rt,f); c,k=np.cos(np.radians(p[6])),np.sin(np.radians(p[6])); rt,up=c*rt+k*up,c*up-k*rt; d=X-p[:3]; z=np.maximum(d@f,.1); return np.c_[640+p[5]*(d@rt)/z,427-p[5]*(d@up)/z]
def res(p):
    q=proj(p,W); i=q[:,1].argmin(); j=q[abs(q[:,1]-190)<8]; return np.concatenate([(proj(p,X)-U).ravel()/3,(q[i]-[858,57])/3,[(j[:,0].max()-1060)/5 if len(j) else 9,(p[2]-1.6)*4,p[6]]])
for x0 in([11.5,-36,1.6,110,5,1200,0],[6,-30,1.6,106,5,1100,1],[14,-40,1.6,113,5,1400,-1]):
    s=least_squares(res,x0,x_scale=[1,1,.2,1,1,50,1],loss='soft_l1'); print(s.cost.round(2),s.x.round(2).tolist(),(proj(s.x,X)-U).round(0).tolist())
q=proj(s.x,W); j=q[abs(q[:,1]-190)<8]; print('cliff edge',j[:,0].max().round(0),'cliff top',q[q[:,1].argmin()].round(0))
