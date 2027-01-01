"""solve.py: fit one camera and unknown heights to picture points. P=[(u,v,(x,y,z or name or (name,scale,add)),weight)]"""
import numpy as np
from scipy.optimize import least_squares
def look(c,yaw,pitch,roll):
    f=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)]); r=np.array([np.sin(yaw),-np.cos(yaw),0]); u=np.cross(r,f); return f,r*np.cos(roll)+u*np.sin(roll),u*np.cos(roll)-r*np.sin(roll)
def proj(q,X,W,H):
    c=q[:3]; f,r,u=look(c,q[3],q[4],q[5]); d=X-c; z=d@f; return np.c_[W/2+q[6]*W*(d@r)/z,H/2-q[6]*W*(d@u)/z]
def fit(P,W,H,q0,names,h0,fix=None,lo=.5,k=(1,1,1,1,1,1,1)):
    names=list(names); q0=np.r_[q0,h0]
    def pts(p): v=dict(zip(names,p[7:])); g=lambda z:v[z] if isinstance(z,str) else (v[z[0]]*z[1]+z[2] if isinstance(z,tuple) else z); return np.array([[g(a) for a in t[2]] for t in P],float)
    def res(p): e=(proj(p,pts(p),W,H)-np.array([t[:2] for t in P]))*np.array([t[3] if len(t)>3 else 1 for t in P])[:,None]; return np.r_[e.ravel(),(p[5])*200,(p[6]-1.)*2]
    s=least_squares(res,q0,loss='soft_l1',f_scale=6,x_scale=np.r_[5,5,1,.1,.05,.02,.1,np.ones(len(names))]); p=s.x; e=proj(p,pts(p),W,H)-np.array([t[:2] for t in P]); return p,dict(zip(names,np.round(p[7:],2))),np.round(e,1)
def best(P,W,H,names,h0,starts):
    o=None
    for q0 in starts:
        try: r=fit(P,W,H,q0,names,h0)
        except Exception as e: continue
        s=np.abs(r[2]).clip(0,60).mean()
        if o is None or s<o[0]: o=(s,r)
    return o
