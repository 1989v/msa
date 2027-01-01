"""pinhole with pitch and roll; photographs are whole, so the axis is in the middle"""
import numpy as np, json, os
S=os.path.dirname(os.path.abspath(__file__))
def axes(yaw,pitch,roll):
    a,b,c=np.radians([yaw,pitch,roll]); F=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]); R=np.array([np.sin(a),-np.cos(a),0.]); U=np.cross(R,F); return F,R*np.cos(c)+U*np.sin(c),U*np.cos(c)-R*np.sin(c)
def proj(p,q,W=1920,H=1440):
    x,y,z,yaw,pitch,roll,f=p; F,R,U=axes(yaw,pitch,roll); d=np.atleast_2d(q)-[x,y,z]; w=d@F; return np.c_[W/2+f*(d@R)/w,H/2-f*(d@U)/w,w]
def ray(p,u,v,W=1920,H=1440):
    F,R,U=axes(*p[3:6]); d=F+R*(u-W/2)/p[6]-U*(v-H/2)/p[6]; return d/np.hypot(d[0],d[1])
def ground(p,u,v,z): d=ray(p,u,v); t=(z-p[2])/d[2]; return np.array(p[:2])+d[:2]*t
def fit(K,p0,hz=(),soft=4.,pri=()):
    """K: (x,y,z or None,u,v or None); hz: horizon pixels (u,v)"""
    from scipy.optimize import least_squares
    def res(p):
        r=[]
        for x,y,z,u,v in K:
            if z is None: q=proj(p,[[x,y,p[2]-30],[x,y,p[2]-5]]); t=(v-q[0,1])/(q[1,1]-q[0,1]); r.append(q[0,0]+(q[1,0]-q[0,0])*t-u)
            else: q=proj(p,[x,y,z])[0]; r+= [q[0]-u]+([q[1]-v] if v is not None else [])
        for u,v in hz: d=ray(p,u,v); r.append((d[2]+np.sqrt(2*p[2]/6.371e6*.87))*p[6])
        return np.array(r+[(p[i]-a)/s for i,a,s in pri])
    b=min((least_squares(res,np.array(p0)+[a,c,0,e,0,0,0],x_scale=[10,10,5,3,3,1,100],loss='soft_l1',f_scale=soft) for a in(-15,0,15) for c in(-15,0,15) for e in(-6,0,6)),key=lambda r:r.cost); return b.x,res(b.x)
