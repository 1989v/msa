import numpy as np
from scipy.optimize import least_squares
# ground points read on the aerial view (image frame, metres) and the same points in the oblique photo (1600 wide). look-only
G=[((50,116,0),(628,815)),((107,-50,0),(922,588)),((-36,22,0),(1284,775)),((5,158,0),(622,1012)),((-57,24,0),(1386,806)),((178,59,0),(482,645)),((-57,85,0),(1250,937)),
   ((207,-52,0),(664,535)),((130,76,-1),(537,690)),((90,37,16),(748,612)),((-12,-198,0),(1482,537))]
A=np.array([g for g,_ in G],float); B=np.array([p for _,p in G],float)
def proj(q,P):
    x,y,z,yaw,pit,rol,f=q; d=P-[x,y,z]; c,s=np.cos(yaw),np.sin(yaw); f0=np.array([s*np.cos(pit),c*np.cos(pit),np.sin(pit)]); r=np.array([c,-s,0]); u=np.cross(r,f0)
    r,u=r*np.cos(rol)+u*np.sin(rol),u*np.cos(rol)-r*np.sin(rol); w=d@f0; return np.c_[800+f*(d@r)/w,561-f*(d@u)/w]
best=None
for yaw in np.radians([170,180,190,200,160]):
    for h in (80,120,160):
        o=least_squares(lambda q:(proj(q,A)-B).ravel(),[30,330,h,yaw,-.35,0,1400],loss='soft_l1',f_scale=8,x_scale=[50,50,20,.2,.1,.05,300]); best=o if best is None or o.cost<best.cost else best
q=best.x; print('camera',q[:3].round(1),'yaw',np.degrees(q[3]).round(1),'pitch',np.degrees(q[4]).round(1),'roll',np.degrees(q[5]).round(2),'f',q[6].round(0)); e=np.hypot(*(proj(q,A)-B).T); print('px err',e.round(1))
np.save('~/.cache/msa-diorama/lane-jeolla/sc/cam.npy',q)
def back(px,z=0.):
    x,y,zz,yaw,pit,rol,f=q; c,s=np.cos(yaw),np.sin(yaw); f0=np.array([s*np.cos(pit),c*np.cos(pit),np.sin(pit)]); r=np.array([c,-s,0]); u=np.cross(r,f0); r,u=r*np.cos(rol)+u*np.sin(rol),u*np.cos(rol)-r*np.sin(rol)
    d=f0+r*(px[0]-800)/f-u*(px[1]-561)/f; return q[:3]+d*(z-zz)/d[2]
def high(px,xy):  # height above the ground of a point seen at px when it stands over xy
    zs=np.linspace(-3,40,4301); P=proj(q,np.c_[np.full(4301,xy[0]),np.full(4301,xy[1]),zs]); i=np.argmin(abs(P[:,1]-px[1])); return zs[i],P[i].round(0)
for n,p in dict(windmill=(1066,412),flowerfield=(1040,410),riverbridge=(1480,535),farbend=(760,300)).items(): print(n,back(p).round(0))
for n,p,xy in (('bonghwa top',(748,612),(90,37)),('inje top',(1247,640),(-15,-14)),('haeryong top',(1060,527),(86,-86)),('angmu top',(835,525),(145,-63)),('nanbong top',(1268,838),(-48,58)),('suncheonman rim',(905,480),(155,-137)),('pergola',(1383,752),(-60,23)),('lawn back',(600,610),(190,130)),('tree top promenade',(600,790),(40,128))): print(n,high(p,xy))
