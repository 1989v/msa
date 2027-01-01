import numpy as np; from scipy.optimize import least_squares
O=np.array([336.1,-270.5]); U=np.array([.6215,.7834]); B=lambda x,z:np.array([*(O+U*x),z])
def cam(p,P,W,H):
    e=p[:3]; yaw,pit,f=p[3:6]; F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); V=np.cross(R,F); q=P-e; d=q@F; return np.c_[W/2+f*(q@R)/d,H/2-f*(q@V)/d]
def fit(name,W,H,pts,p0,zf=None,w=1200):
    P=np.array([a for a,_ in pts]); q=np.array([b for _,b in pts],float)
    fun=lambda p:np.nan_to_num((cam(p,P,W,H)-q),nan=0,posinf=1e4).ravel()*np.where(np.isnan(q),0,1).ravel() if zf is None else np.r_[((cam(p,P,W,H)-q)).ravel(),(p[2]-zf)*20]
    r=least_squares(fun,p0,x_scale=[100,100,5,.1,.1,300]); p=r.x; e=p[:3]; yaw,pit,f=p[3:6]; t=e+900*np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)])
    print(name,'eye',np.round(e,1),'target',np.round(t,1),'fov',round(float(np.degrees(2*np.arctan(H/2/f))),2),'err',np.round(cam(p,P,W,H)-q,0).tolist())
ya=lambda a,b:np.arctan2(b[1]-a[1],b[0]-a[0])
n=np.nan
fit('d00',1920,1440,[(B(250,116.5),(510,460)),(B(-250,116.5),(1330,468)),(B(-250,3),(1330,688)),(B(-450,50),(1600,575)),(B(450,50),(118,592))],[-490,700,10,ya((-490,700),(336,-270)),0,1700],9)
fit('d07',1440,1080,[(B(-250,116.5),(47,430)),(B(-250,3),(47,588)),(B(-450,3),(265,590)),(np.array([-1023,-1680,247.]),(975,455)),(np.array([-1148,-1546,247.]),(1080,455)),(np.array([-1231,-1547,247.]),(1133,452))],[-40,600,5,ya((-40,600),(-500,-900)),0,1200],5)
fit('d00b',1920,1440,[(B(250,116.5),(510,460)),(B(-250,116.5),(1330,466)),(B(-250,3),(1330,650)),(B(-450,50),(1600,572)),(B(450,50),(118,584))],[-490,700,10,ya((-490,700),(336,-270)),0,1700],9)
def fixed(name,W,H,pts,e):
    P=np.array([a for a,_ in pts]); q=np.array([b for _,b in pts],float); r=least_squares(lambda v:(cam(np.r_[e,v],P,W,H)-q).ravel(),[ya(e,P[0]),0,1200],x_scale=[.1,.1,300]); yaw,pit,f=r.x; t=np.array(e)+900*np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); er=cam(np.r_[e,r.x],P,W,H)-q; print(name,e,'target',np.round(t,1),'fov',round(float(np.degrees(2*np.arctan(H/2/f))),2),'rms',round(float(np.sqrt((er**2).mean())),1),np.round(er).tolist())
D7=[(B(-250,116.5),(47,430)),(B(-250,3),(47,588)),(B(-450,3),(265,590)),(np.array([-1023,-1680,247.]),(975,455)),(np.array([-1148,-1546,247.]),(1080,455)),(np.array([-1231,-1547,247.]),(1133,452))]
D0=[(B(250,116.5),(510,460)),(B(-250,116.5),(1330,466)),(B(-250,3),(1330,650)),(B(-450,50),(1600,572)),(B(450,50),(118,584))]
for e in((-35,572,4.5),(-90,610,4.5),(-120,625,4.5),(-20,555,4.5)): fixed('d07',1440,1080,D7,e)
for e in((-700,560,9),(-600,640,9),(-520,690,9),(-430,740,9),(-780,440,9)): fixed('d00',1920,1440,D0,e)
