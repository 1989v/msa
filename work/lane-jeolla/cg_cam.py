import json,os,numpy as np
from scipy.optimize import least_squares
D=json.load(open(os.environ['S']+'/cg/osm.json')); B={w['id']:w['q'] for w in D['ways']}
print('gwanghwamun bldg',B[142096705])
def proj(p,X,W,H):
    e=p[:3]; yaw,pit,f=p[3],p[4],p[5]*1000; F=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); R=np.array([np.sin(yaw),-np.cos(yaw),0]); U=np.cross(R,F); d=np.asarray(X,float)-e; z=d@F; return np.c_[W/2+f*(d@R)/z,H/2-f*(d@U)/z]
def solve(P,W,H,x0):
    X=np.array([[*a[0]] for a in P],float); uv=np.array([[a[1],a[2] if a[2] is not None else np.nan] for a in P]); w=np.array([a[3] for a in P])
    def r(p): q=proj(p,X,W,H); d=(q-uv)*w[:,None]; d=d.ravel(); return np.r_[np.where(np.isnan(d),0,d)]
    s=least_squares(r,x0,loss='soft_l1',f_scale=6); q=proj(s.x,X,W,H); print(np.round(s.x[:3],2),'yaw',round(float(np.degrees(s.x[3])),2),'pitch',round(float(np.degrees(s.x[4])),2),'f',round(s.x[5]*1000)); [print('   ',a[4],np.round(b-np.array([a[1],a[2] if a[2] is not None else np.nan]),1)) for a,b in zip(P,q)]; return s.x
k=1.0105
c2=lambda x,y:(300+x/1.696,560+y/1.696); c4=lambda x,y:(x/1.357,840+y/1.357)
G=np.array(B[142096705])
if __name__=='__main__':
    print('002'); WL=-3.9
    P=[((-168.2,-11.9,0),718*k,None,1,'fins NW'),((-240.5,24,20.),1036*k,490*k,1,'spring top'),((-134.7,40.4,0),1493*k,None,1,'chg11 SE'),((-169.5,42.8,0),1405*k,None,1,'chg11 SW'),
       ((-95.3,4.9,0.9),*c2(868,200),1,'br S end'),((-94.2,24.9,.9),*c2(1640,205),1,'br N end'),((-28.2,7.7,WL-.1),*c2(1215,615),1,'stones mid')]
    a=solve(P,1920,1280,[40,2,1.8,np.pi,-.02,1.9])
    print('041')
    P=[((95.5,25.7,0),400*k,None,1,'gwanjeong SE'),((51.1,30.4,0),163*k,None,.5,'gwanjeong SW'),((48,14.9,.9),*c4(890,255),1,'gt N end'),((68.7,-40.2,0),1745*k,None,.5,'kto NW'),((-28.2,7.7,WL-.1),*c4(1045,620),1,'stones mid'),((118.1,-42.8,0),1562*k,None,.5,'kto NE')]
    b=solve(P,1920,1440,[-95,12,1.8,0.,-.02,1.9])
    np.save(os.environ['S']+'/cg/cam002.npy',a); np.save(os.environ['S']+'/cg/cam041.npy',b)
