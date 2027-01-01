import sys,os; sys.path.insert(0,os.environ['S'])
from cg_cam import *
def go(P,W,H,x0,fr=(0,1,2,3,4,5,6),pr=8.):
    X=np.array([a[0] for a in P],float); uv=np.array([[a[1],np.nan if a[2] is None else a[2]] for a in P]); w=np.array([a[3] for a in P])
    def pj(p): q=proj(p,X,W,H); q[:,0]+=p[6]; q[:,1]+=p[7]; return q
    def r(p): d=((pj(p)-uv)*w[:,None]).ravel(); return np.r_[np.where(np.isnan(d),0,d),p[6]/60,p[7]/60]
    s=least_squares(r,x0,loss='soft_l1',f_scale=pr); q=pj(s.x); print(np.round(s.x[:3],2),'yaw',round(float(np.degrees(s.x[3])),2),'pitch',round(float(np.degrees(s.x[4])),2),'f',round(s.x[5]*1000),'c',np.round(s.x[6:],0)); [print('   ',a[4],np.round(b-np.array(a[1:3],float),1)) for a,b in zip(P,q)]; return s.x
WL=-3.9
P2=[((-168.2,-11.9,0),661*k,None,1,'fins1 NW'),((-224.5,-8.3,0),718*k,None,1,'fins2 NW'),((-240.5,24,20.),1036*k,490*k,1,'spring top'),((-134.7,40.4,0),1493*k,None,1,'chg11 SE'),((-169.5,42.8,0),1405*k,None,1,'chg11 SW'),((-366.2,37.2,0),1065*k,None,1,'gwbldg SE'),
   ((-95.3,4.9,0.9),*c2(868,200),.6,'br S end'),((-94.2,24.9,.9),*c2(1640,205),.6,'br N end'),((-28.2,7.7,WL-.1),*c2(1215,615),.6,'stones mid'),((-102.2,-19.6,0),470*k,None,1,'hyo NW'),((-72.2,-21.9,0),245*k,None,.4,'hyo NE?')]
if __name__=='__main__':
    a=go(P2,1920,1280,[40,2,1.8,np.pi,-.02,1.9,0,0]); np.save(os.environ['S']+'/cg/cam002.npy',a)
    P=[((95.5,25.7,0),400*k,None,1,'gwanjeong SE'),((51.1,30.4,0),163*k,None,.5,'gwanjeong SW'),((48,14.9,.9),*c4(890,255),.6,'gt N end'),((68.7,-40.2,0),1745*k,None,.5,'kto NW'),((-28.2,7.7,WL-.1),*c4(1045,620),.6,'stones mid'),((143.5,-52.3,0),1520*k,None,.3,'dgb NW'),((215,-54.9,0),1422*k,None,.3,'shinhan?')]
    b=go(P,1920,1440,[-95,12,1.8,0.,-.02,1.9,0,0]); np.save(os.environ['S']+'/cg/cam041.npy',b)
