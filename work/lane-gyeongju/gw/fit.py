import json,numpy as np,land
from scipy.optimize import least_squares
s=json.load(open('../../public/dioramas/tours/tour-2723688.json')); o=s['origin']; h=land.Relief(o['lat'],o['lon'],450,hill=True)
def proj(p,X,wh):
    x,y,z,yaw,pit,F,rol=p; d=X-[x,y,z]; a=np.radians(yaw); f=np.array([np.sin(a),np.cos(a)]); r=np.array([np.cos(a),-np.sin(a)]); u=d[:,:2]@r; v=d[:,:2]@f; w=d[:,2]; b=np.radians(pit); D=v*np.cos(b)+w*np.sin(b); U=-v*np.sin(b)+w*np.cos(b); c,q=np.cos(np.radians(rol)),np.sin(np.radians(rol)); a_,b_=u*F/D,-U*F/D; return np.c_[wh[0]/2+a_*c-b_*q,wh[1]/2+a_*q+b_*c]
def fit(P,wh,p0,k=1.,zs=None):
    X=np.array([[a[0],a[1],float(h.at(a[0],a[1]))+(a[4] if len(a)>4 else 0)] for a in P],float); I=np.array([[a[2],a[3]] for a in P],float)*k
    f=lambda p:np.r_[(proj(p,X,wh)-I).ravel(),p[6]*8]
    r=least_squares(f,p0,loss='soft_l1',f_scale=12); print(np.round(r.x,2),'ground',round(float(h.at(*r.x[:2])),1)); print(np.c_[np.round(I),np.round(proj(r.x,X,wh)),np.round(np.linalg.norm(proj(r.x,X,wh)-I,axis=1))].astype(int)); return r.x
A=[(15.4,-50.1,400,748),(6.6,-51.7,520,750),(36,-151.2,632,488),(27.4,-152.8,697,487),(2.6,-7,232,1112),(-11.5,-14.3,548,1020),(-8,-51.5,745,808),(-14.3,-71,914,742),(-10.3,-91.4,905,664),(-17.8,-102,1022,650),(-13,-125,1005,580),(16.5,-74,585,650),(39.5,-60,142,650),(49.5,-131,447,540)]
p=fit(A,(1200,1598),[-10,80,40,172,-15,1500,0],1598/1500)
