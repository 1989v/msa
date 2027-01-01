"""pose.py: solve the camera of a photograph from points read off it. pose(points, size) -> job string for pshot.mjs
points: [((east,north,height),(px,py)), ...]; heights share one datum"""
import numpy as np
from scipy.optimize import least_squares
def proj(p,P,W,H,cx=0,cy=0):
    c=p[:3]; y,t,f=p[3:6]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,F); d=np.asarray(P,float)-c; z=d@F; z=np.where(np.abs(z)<.05,.05,z); return np.stack([W/2+f*(d@R)/z,H/2-f*(d@U)/z],-1)
def pose(pts,size,starts,fs=(.6,.9,1.3,2.),f0=None):
    W,H=size; P=np.array([a for a,b in pts],float); Q=np.array([b for a,b in pts],float); best=None; c=P.mean(0)
    for s in starts:
        for k in fs:
            d=c-np.array(s,float); x0=[*s,np.arctan2(d[1],d[0]),np.arctan2(d[2],np.hypot(d[0],d[1])),k*W]
            r=least_squares(lambda p:(proj(p,P,W,H)-Q).ravel(),x0,loss='soft_l1',f_scale=6,max_nfev=600)
            if best is None or r.cost<best.cost: best=r
    p=best.x; e=np.linalg.norm(proj(p,P,W,H)-Q,axis=1); print('eye',np.round(p[:3],2),'yaw',round(np.degrees(p[3]),1),'tilt',round(np.degrees(p[4]),1),'f',round(p[5]),'err px',np.round(e,0)); return p
def job(name,p,size,tail='1:10',dz=0.):
    W,H=size; d=20.; F=np.array([np.cos(p[3])*np.cos(p[4]),np.sin(p[3])*np.cos(p[4]),np.sin(p[4])]); e=p[:3]+[0,0,dz]; t=e+F*d; fov=np.degrees(2*np.arctan(H/2/p[5])); return f"{name}="+','.join(f'{v:.3f}' for v in (*e,*t))+f":{tail}:{fov:.2f}"
def level(pts,size,starts,fs=(.6,.9,1.3,2.),hz=None):
    """same for a photograph whose uprights were set straight: no tilt, the horizon may sit anywhere"""
    W,H=size; P=np.array([a for a,b in pts],float); Q=np.array([b for a,b in pts],float); best=None; c=P.mean(0); fun=lambda p:np.r_[(proj([*p[:4],0.,p[4]],P,W,2*p[5])-Q).ravel(),*([] if hz is None else [(p[5]-hz)*3]*2)]
    for s in starts:
        for k in fs:
            d=c-np.array(s,float); r=least_squares(fun,[*s,np.arctan2(d[1],d[0]),k*W,H*.6],loss='soft_l1',f_scale=6,max_nfev=800)
            if best is None or r.cost<best.cost: best=r
    p=best.x; e=np.linalg.norm(fun(p).reshape(-1,2)[:len(P)],axis=1); print('eye',np.round(p[:3],2),'yaw',round(np.degrees(p[3]),1),'f',round(p[4]),'horizon',round(p[5]),'of',H,'err px',np.round(e,0)); return p
def ljob(name,p,size,tail='1:10',dz=0.):
    """job of a level() camera: a taller frame whose middle is the horizon; returns the job and the rows to keep as parts of the height"""
    W,H=size; h=max(p[5],H-p[5]); F=np.array([np.cos(p[3]),np.sin(p[3]),0]); e=p[:3]+[0,0,dz]; t=e+F*20; return f"{name}="+','.join(f'{v:.3f}' for v in (*e,*t))+f":{tail}:{np.degrees(2*np.arctan(h/p[4])):.2f}",(W/(2*h),(h-p[5])/(2*h),(h-p[5]+H)/(2*h))
