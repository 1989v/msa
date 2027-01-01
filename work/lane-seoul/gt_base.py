"""plan of the gold towers over the photograph: pixel of a point of the site, and the point where a pixel meets a vertical wall"""
import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
from silpose import *
SZ=(3840,2560); p0=np.load('~/.cache/msa-diorama/lane-seoul/lw_day2.npy')
E_=np.array([-150.187,-610.443,97.205]); G_=np.array([-189.727,-212.403,97.205]); F_=(G_-E_)/np.linalg.norm(G_-E_); R_=np.array([F_[1],-F_[0],0]); U_=np.array([0,0,1.]); f_=683/np.tan(np.radians(83.690/2))*2
def px(P): P=np.atleast_2d(np.array(P,float)); d=P-E_; k=d@F_; return np.c_[(1423-926)*2+f_*(d@R_)/k,683*2-f_*(d@U_)/k]
def ray(x): v=F_+R_*(x-994)/f_; return v[:2]/np.hypot(*v[:2])
def at(x,q,ang):
    """point of the vertical wall through q, direction ang, that is seen at the column x"""
    v=ray(x); a=np.radians(ang); u=np.array([np.cos(a),np.sin(a)]); t=np.linalg.solve(np.c_[v,-u],np.array(q,float)-E_[:2]); return E_[:2]+v*t[0]
def hgt(x,y,q): d=np.array(q,float)-E_[:2]; return float(E_[2]+(1366-y)*(d@F_[:2])/f_)
POD=RING['1417968061'] if '1417968061' in RING else None
