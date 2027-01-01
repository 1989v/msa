"""camera of a photograph from points whose place is known, and its picture points back on a level plane: viewing only"""
import numpy as np
from scipy.optimize import least_squares
def cam(p,W,H):
    x,y,z,yaw,pit,f=p; c,s=np.cos(yaw),np.sin(yaw); F=np.array([c*np.cos(pit),s*np.cos(pit),-np.sin(pit)]); R=np.array([s,-c,0.]); U=np.cross(R,F); return np.array([x,y,z]),F,R,U,f,W,H
def proj(C,P): o,F,R,U,f,W,H=C; d=np.asarray(P,float)-o; k=d@F; return np.stack([W/2+f*(d@R)/k,H/2-f*(d@U)/k],-1)
def back(C,q,z): o,F,R,U,f,W,H=C; q=np.atleast_2d(np.asarray(q,float)); d=F+((q[:,:1]-W/2)*R-(q[:,1:]-H/2)*U)/f; t=(z-o[2])/d[:,2]; return (o+d*t[:,None])[:,:2]
def fit(P,q,W,H,p0): r=least_squares(lambda p:(proj(cam(p,W,H),P)-q).ravel(),p0,loss='soft_l1',f_scale=4); return r.x,np.abs(r.fun).reshape(-1,2).max(1)
