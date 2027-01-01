import sys,os; sys.path.insert(0,os.environ['S'])
WL=-3.9
from cg_cam import *
from cg_cam2 import P2
CAN={'br S end','br N end','stones mid','gt N end','gt S end'}
def go(P,W,H,x0,cx=False,pr=6.):
    X0=np.array([a[0] for a in P],float); uv=np.array([[a[1],np.nan if a[2] is None else a[2]] for a in P]); w=np.array([a[3] for a in P]); can=np.array([a[4] in CAN for a in P])
    def pj(p): X=X0.copy(); X[can,1]+=p[6]; X[can,2]+=0; q=proj(p,X,W,H); q[:,0]+=p[7]; q[:,1]+=p[8]; return q
    def r(p): d=((pj(p)-uv)*w[:,None]).ravel(); return np.r_[np.where(np.isnan(d),0,d),p[6]/3,p[7]/(40 if cx else .01),p[8]/60]
    s=least_squares(r,x0,loss='soft_l1',f_scale=pr); q=pj(s.x); print(np.round(s.x[:3],2),'yaw',round(float(np.degrees(s.x[3])),2),'pitch',round(float(np.degrees(s.x[4])),2),'f',round(s.x[5]*1000),'dy',round(s.x[6],2),'c',np.round(s.x[7:],0)); [print('   ',a[4],np.round(b-np.array(a[1:3],float),1)) for a,b in zip(P,q)]; return s.x
if __name__=='__main__':
    a=go(P2[:-1],1920,1280,[40,2,1.8,np.pi,-.02,1.9,-3,0,0]); np.save(os.environ['S']+'/cg/cam002.npy',a)
    P=[((95.5,25.7,0),400*k,None,1,'gwanjeong SE'),((51.1,30.4,0),180*k,None,.5,'gwanjeong SW'),((48,14.9,.9),*c4(890,255),.6,'gt N end'),((46.5,-13.4,.9),*c4(1640,250),.6,'gt S end'),((68.7,-40.2,0),1745*k,None,.5,'kto NW'),((-28.2,7.7,WL-.1),*c4(1045,620),.6,'stones mid')]
    b=go(P,1920,1440,[-95,8,1.8,0.,-.02,2.4,-3,0,0]); np.save(os.environ['S']+'/cg/cam041.npy',b)
