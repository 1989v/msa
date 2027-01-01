import numpy as np, land, sys
from scipy.optimize import least_squares
rel=land.Relief(38.1745,128.488,450,hill=True)
SIL=np.array([(0,597),(100,578),(190,535),(270,540),(330,500),(370,472),(405,480),(540,490),(560,450),(600,400),(640,350),(660,285),(680,272),(712,270),(735,300),(752,322),(800,300),(850,280),(915,255),(940,275),(985,255),(1050,232),(1100,200),(1150,168),(1200,148),(1270,128),(1320,148),(1370,150),(1385,135),(1420,150),(1460,148),(1490,175),(1520,200),(1560,245),(1600,262),(1650,300),(1700,350),(1740,375),(1800,372)],float)
D=np.concatenate([np.arange(150,2600,12.),np.arange(2600,9000,60.)])
def sky(x,y,h,b):
    """highest elevation angle along each bearing (radians from north, clockwise) and the distance where it is reached"""
    X=x+np.sin(b)[:,None]*D; Y=y+np.cos(b)[:,None]*D; Z=rel.raw(X,Y)-rel.z0; e=np.arctan2(Z-h,D); i=e.argmax(1); return e[np.arange(len(b)),i],D[i]
def rays(p,yaw,pitch,f):
    u=(p[:,0]-900)/f; v=(675-p[:,1])/f; c,s=np.cos(pitch),np.sin(pitch); fw=c-v*s; up=s+v*c; return yaw+np.arctan2(u,fw), np.arctan2(up,np.hypot(u,fw))
if __name__=='__main__':
    best=None
    for x0,y0 in((-268,65),(-290,120),(-250,40),(-300,170)):
        h=float(rel.raw(np.array([x0]),np.array([y0]))[0]-rel.z0)+2
        for yw in(165,172,180,188):
            def F(q):
                b,e=rays(SIL,q[0],q[1],q[2]*1000); s,_=sky(x0,y0,h,b); w=np.where((SIL[:,0]>650)&(SIL[:,0]<745)|(SIL[:,0]<420),.25,1.); return w*(s-e)*q[2]*1000
            r=least_squares(F,[np.radians(yw),np.radians(12),1.35],loss='soft_l1',f_scale=12,bounds=([2,-.2,.9],[4,.6,2.2])); rm=np.sqrt(np.mean(F(r.x)**2))
            if best is None or rm<best[0]: best=(rm,x0,y0,h,r.x)
            print((x0,y0),yw,'rms px',round(rm,1),'yaw',round(np.degrees(r.x[0]),1),'pitch',round(np.degrees(r.x[1]),1),'f',round(r.x[2]*1000))
    rm,x,y,h,q=best; b,e=rays(SIL,q[0],q[1],q[2]*1000); s,d=sky(x,y,h,b)
    for p,bb,ee,ss,dd in zip(SIL,b,e,s,d): print(p.astype(int),'bearing',round(np.degrees(bb),1),'photo',round(np.degrees(ee),1),'dem',round(np.degrees(ss),1),'at',int(dd),(int(x+np.sin(bb)*dd),int(y+np.cos(bb)*dd)))
