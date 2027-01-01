import sys,os; sys.path.insert(0,os.environ['S'])
from cg_cam import *
from cg_cam4 import go,back
def fit(P,f,W,x0):
    """plan position and heading from vertical edges only"""
    X=np.array([a[0][:2] for a in P],float); u=np.array([a[1] for a in P]); w=np.array([a[2] for a in P])
    def pr(p): d=X-p[:2]; F=np.array([np.cos(p[2]),np.sin(p[2])]); R=np.array([F[1],-F[0]]); return W/2+f*(d@R)/(d@F)
    s=least_squares(lambda p:(pr(p)-u)*w,x0,loss='soft_l1',f_scale=5); print(np.round(s.x[:2],2),'yaw',round(float(np.degrees(s.x[2])),2)); [print('   ',a[3],round(float(v),1)) for a,v in zip(P,pr(s.x)-u)]; return s.x
A=[((-168.2,-11.9),661*k,1,'fins1 NW'),((-224.5,-8.3),718*k,1,'fins2 NW'),((-240.5,24),1036*k,.3,'spring'),((-134.7,40.4),1493*k,1,'chg11 SE'),((-169.5,42.8),1405*k,1,'chg11 SW'),((-366.2,37.2),1065*k,1,'gwbldg SE'),((-102.2,-19.6),470*k,1,'hyo NW')]
C=[((95.5,25.7),400*k,1,'gwanjeong SE'),((51.1,30.4),180*k,.6,'gwanjeong SW'),((68.7,-40.2),1745*k,.6,'kto NW'),((118,-42.8),1562*k,.6,'kto NE')]
if __name__=='__main__':
    for f in (2600,2693,2780): print('002',f); a=fit(A,f,1920,[40,0,np.pi])
    for f in (3300,3515,3700): print('041',f); b=fit(C,f,1920,[-90,10,0.])
