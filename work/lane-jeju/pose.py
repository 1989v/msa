"""camera of a photo from places whose map position is known; used only to look at the model from the same spot"""
import numpy as np; from scipy.optimize import least_squares
def proj(p,X,W,H):
    x,y,z,yaw,pit,rol,f=p; d=np.asarray(X,float)-[x,y,z]; cy,sy=np.cos(yaw),np.sin(yaw); fw=d[:,0]*sy+d[:,1]*cy; rt=d[:,0]*cy-d[:,1]*sy; up=d[:,2]; cp,sp=np.cos(pit),np.sin(pit); fw,up=fw*cp+up*sp,up*cp-fw*sp; u,v=f*rt/fw,-f*up/fw; c,s=np.cos(rol),np.sin(rol); return np.c_[W/2+c*u-s*v,H/2+s*u+c*v]
def fit(pts,W,H,p0,hor=None):
    X=np.array([q[0] for q in pts],float); U=np.array([q[1] for q in pts],float); w=np.array([q[2] if len(q)>2 else (1,1) for q in pts],float)
    def r(p):
        e=((proj(p,X,W,H)-U)*w).ravel()
        if hor: yaw=p[3]; F=np.array([[p[0]+np.sin(yaw+a)*1e6,p[1]+np.cos(yaw+a)*1e6,p[2]] for a in(-.35,.35)]); q=proj(p,F,W,H); e=np.r_[e,[(np.interp(q[i,0],[0,W],hor)-q[i,1]) for i in(0,1)]]
        return np.r_[e,(p[5])*200]
    s=least_squares(r,p0,x_scale=[10,10,5,.05,.05,.02,100],loss='soft_l1',f_scale=6); return s.x,proj(s.x,X,W,H)-U
if __name__=='__main__':
    A=[((-226,141,168.5),(437,208)),((-206,398,97.8),(672,322)),((-56,124,.0),(583,612)),((-44,270,0),(838,537)),((-200,75,3),(253,531)),((-60,440,0),(760,403),(0,0)),((-292,45,0),(95,470),(0,0))]
    p,e=fit(A,960,643,[167,-76,90,-.95,0,0,950],(350,333)); print('w',p.round(3),'\n',e.round(1))
    B=[((152,89,98.6),(290,223)),((167,-76,95),(549,215)),((-56,124,0),(145,540)),((-65,-108,2),(842,476)),((-28,-36,2),(624,462)),((68,151,0),(152,438)),((2,-137,0),(795,440)),((167,-181,54),(686,294))]
    p,e=fit(B,960,643,[-226,141,140,2.0,-.1,0,900],(250,243)); print('e1',p.round(3),'\n',e.round(1))
