import numpy as np
from scipy.optimize import least_squares
# local metres of the plaza -> pixels in the 1300 px wide picture (centre 650, 433)
def proj(p,q): c=p[:3]; y,t,f=p[3:6]; F=np.array([np.sin(y)*np.cos(t),np.cos(y)*np.cos(t),np.sin(t)]); R=np.array([np.cos(y),-np.sin(y),0]); U=np.cross(R,F); d=np.asarray(q,float)-c; z=d@F; return np.stack([650+f*(d@R)/z,433-f*(d@U)/z],-1)
K=[((0,-.1,16.45),(1030,112),1),((0,1.72,18.9),(1043,45),1),((-4.35,-17.0,1.9),(705,604),1),((-4.35,-17.0,0),(705,690),1),((4.35,-17.0,1.9),(1077,598),1),((4.35,-17.0,0),(1077,692),1),((0,-6.6,4.05),(1000,530),.5)]
def res(v,free=True):
    p=v[:6]; lx,ly,by,oy,hb,hl=v[6:12]; L=[w*(proj(p,q)-u) for q,u,w in K]; z1=-.78
    L+=[proj(p,(lx,ly,hl))-(97,340),proj(p,(lx,ly,0))-(97,690),proj(p,(0,by,hb))-(452,515),proj(p,(0,by,0))-(452,708),proj(p,(0,oy,z1))-(342,790)]; return np.r_[np.concatenate(L),(lx+12.9)*3,(ly+29.5)*3,(by+37.9)*3,(oy+42.2)*3,(hb-2.42)*40,(hl-7.34)*10]
best=None
for x in(5,12,20,28):
    for y in(-48,-56,-66):
        r=least_squares(res,[x,y,.9,np.arctan2(-3-x,-15-y),.1,1100,-12.9,-29.5,-37.9,-42.2,2.42,7.3],loss='soft_l1',f_scale=8)
        if best is None or r.cost<best.cost: best=r
v=best.x; print('cam',v[:3].round(2),'yaw,pitch',np.degrees(v[3:5]).round(2),'f',round(v[5]),'vfov(867)',round(2*np.degrees(np.arctan(433/v[5])),1),'objects',v[6:].round(2),'rms',round(float(np.sqrt(np.mean(res(v)[:24]**2))),1))
c,s=np.cos(np.radians(-10)),np.sin(np.radians(-10)); w=lambda x,y:(-87+x*c-y*s,-10.5+x*s+y*c); e=w(*v[:2]); F=(np.sin(v[3]),np.cos(v[3])); t=w(v[0]+F[0]*40,v[1]+F[1]*40); print('job p00=!%.1f,%.1f,%.2f,%.1f,%.1f,%.2f:1:10:%.1f'%(*e,v[2]-13.4,*t,v[2]-13.4+40*np.tan(v[4]),2*np.degrees(np.arctan(433/v[5]))))
