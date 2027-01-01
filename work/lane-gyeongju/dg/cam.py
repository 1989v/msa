import sys,json,cv2,numpy as np; sys.path.insert(0,'.'); import land
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
D=sys.argv[1]
rel=land.Relief(35.438805,127.828698,450,[],hill=True); H=lambda p:np.array([float(rel.at(a,b)) for a,b in p])
R=json.load(open(D+'/osm.json')); road=np.array(next(p for i,t,p in R if i.endswith('1077418014')),float)
def dens(p,s=2.):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; q=np.arange(0,d[-1],s); return np.stack([np.interp(q,d,p[:,k]) for k in(0,1)],1)
Q=dens(road); m=(Q[:,1]<-20)&(Q[:,1]>-262)&(Q[:,0]>-330); Q=Q[m]; Q3=np.c_[Q,H(Q)]
px=np.array([(0,527),(50,525),(150,505),(250,468),(330,430),(420,385),(460,345),(490,300),(510,250),(525,210),(545,170),(580,130),(640,95),(720,60),(800,38),(880,30),(980,38),(1050,55),(1100,75),(1150,100),(1200,125),(1250,150),(1300,170),(1350,185),(1400,205),(1450,225),(1500,245),(1550,262),(1600,285),(1700,310),(1800,345)],float)
px=dens(px,8.)
A3=np.array([[-248.7,-222.9,0]]); A3[:,2]=H(A3[:,:2])+1; A2=np.array([[1795,490.]])
def proj(c,P):
    x,y,z,yaw,pit,f=c; f=f*1000; d=P-np.array([x,y,z]); cy,sy=np.cos(yaw),np.sin(yaw); cp,sp=np.cos(pit),np.sin(pit)
    fw=np.array([cy*cp,sy*cp,-sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw); w=d@fw; w=np.where(w>1,w,1)
    return np.stack([960+f*(d@rt)/w,CY-f*(d@up)/w],1)
def res(c):
    p=proj(c,Q3); T=cKDTree(p); a=T.query(px)[0]; b=(proj(c,A3)-A2).ravel()
    q=p[(p[:,0]>0)&(p[:,0]<1800)&(p[:,1]>-50)&(p[:,1]<640)]; e=cKDTree(px).query(q)[0].mean() if len(q)>5 else 500
    return np.r_[np.minimum(a,200),b*2,e*2]
best=None
for CY in (320,):
  for yaw in np.radians([-30,-15,0,15]):
    for x0 in (-300,-350):
        for f in (1.0,1.6):
            r=least_squares(res,[x0,-165,150,yaw,.5,f],loss='soft_l1',f_scale=10,x_scale=[30,30,30,.2,.2,.3])
            if best is None or r.cost<best[0]: best=(r.cost,r.x,CY); print(round(r.cost,1),r.x.round(3))
c=best[1]; json.dump(dict(cam=c.tolist(),cy=best[2]),open(D+'/cam.json','w'))
im=cv2.imread(D+'/off/vpr2.jpg'); 
for q in proj(c,Q3): cv2.circle(im,(int(q[0]),int(q[1])),2,(0,0,255),-1)
print('anchor',proj(c,A3))
for gx in range(-320,-100,10):
    for gy in range(-270,-60,2):
        h=60.; p=proj(c,np.array([[gx,gy,h]]))[0]
        if 0<p[0]<1920 and 0<p[1]<640: cv2.circle(im,(int(p[0]),int(p[1])),1,(255,255,0) if gx%50 else (0,255,255),-1)
for gy in range(-270,-60,10):
    for gx in np.arange(-320,-100,2):
        p=proj(c,np.array([[gx,gy,60.]]))[0]
        if 0<p[0]<1920 and 0<p[1]<640: cv2.circle(im,(int(p[0]),int(p[1])),1,(255,255,0) if gy%50 else (0,255,255),-1)
for gx in range(-300,-100,50):
    for gy in range(-250,-60,50):
        p=proj(c,np.array([[gx,gy,60.]]))[0]; 
        if 0<p[0]<1920 and 0<p[1]<640: cv2.putText(im,f'{gx},{gy}',(int(p[0]),int(p[1])),0,.5,(255,255,255),1)
cv2.imwrite(D+'/fit.jpg',im)
