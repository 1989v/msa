import sys,os; sys.path.insert(0,os.environ['S'])
from cg_cam import *
def go(P,W,H,x0,pr=6.,show=1):
    X=np.array([a[0] for a in P],float); uv=np.array([[a[1],np.nan if a[2] is None else a[2]] for a in P]); w=np.array([a[3] for a in P])
    def pj(p,X=X): q=proj(p,X,W,H); q[:,1]+=p[6]; return q
    def r(p): d=((pj(p)-uv)*w[:,None]).ravel(); return np.r_[np.where(np.isnan(d),0,d),p[6]/80]
    s=least_squares(r,x0,loss='soft_l1',f_scale=pr); q=pj(s.x)
    if show: print(np.round(s.x[:3],2),'yaw',round(float(np.degrees(s.x[3])),2),'pitch',round(float(np.degrees(s.x[4])),2),'f',round(s.x[5]*1000),'cy',np.round(s.x[6],0),'cost',round(s.cost,1)); [print('   ',a[4],np.round(b-np.array(a[1:3],float),1)) for a,b in zip(P,q)]
    return s.x
def back(p,uv,z,W,H):
    """pixel -> ground point at height z"""
    uv=np.asarray(uv,float); yaw,pit,f=p[3],p[4],p[5]*1000; F=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); R=np.array([np.sin(yaw),-np.cos(yaw),0]); U=np.cross(R,F); d=F+R*((uv[:,:1]-W/2)/f)-U*((uv[:,1:2]-H/2-p[6])/f); t=(z-p[2])/d[:,2]; return p[:3]+d*t[:,None]
P2=[((-168.2,-11.9,0),661*k,None,1,'fins1 NW'),((-224.5,-8.3,0),718*k,None,1,'fins2 NW'),((-240.5,24,20.),1036*k,None,.1,'spring top'),((-134.7,40.4,0),1493*k,None,1,'chg11 SE'),((-169.5,42.8,0),1405*k,None,1,'chg11 SW'),((-366.2,37.2,0),1065*k,None,1,'gwbldg SE'),
   ((-90.5,1.0,0.9),*c2(868,200),1,'br S end'),((-90.3,20.3,.9),*c2(1640,205),1,'br N end'),((-102.2,-19.6,0),470*k,None,1,'hyo NW')]
P4=[((95.5,25.7,0),400*k,None,1,'gwanjeong SE'),((51.1,30.4,0),180*k,None,.5,'gwanjeong SW'),((68.7,-40.2,0),1745*k,None,.5,'kto NW'),((118,-42.8,0),1562*k,None,.5,'kto NE'),((215,-54.9,0),1522*k,None,.5,'shinhan NW?')]
if __name__=='__main__':
    a=go(P2,1920,1280,[40,2,1.8,np.pi,-.02,1.9,0]); np.save(os.environ['S']+'/cg/cam002.npy',a)
    b=go(P4,1920,1440,[-90,10,1.8,0.,-.02,2.4,0]); np.save(os.environ['S']+'/cg/cam041.npy',b)
