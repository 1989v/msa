import numpy as np,os
from fitlib import rot,W2
S=os.environ['S']; co=np.load(S+'/fitlib.npy')[:7]; v=np.load(S+'/fitjoint.npy'); cn=v[:7]; O=np.array([480.,323.5])
def px(P,c): s,u,f=rot(*c[3:6]); d=np.asarray(P,float)-c[:3]; return O+[c[6]*(d@s)/(d@f),-c[6]*(d@u)/(d@f)]
def ray(p,c): s,u,f=rot(*c[3:6]); return f*c[6]+s*(p[0]-O[0])-u*(p[1]-O[1])
def onz(p,z,c=cn): d=ray(p,c); return c[:3]+d*(z-c[2])/d[2]
def ony(p,y,c=cn): d=ray(p,c); return c[:3]+d*(y-c[1])/d[1]
def move(x,y,z=0.): return onz(px((x,y,z+.45),co),z+.45)[:2]   # old forecourt point -> same pixel, new camera
if __name__=='__main__':
    q=[move(*p) for p in((-42.7,-25.7),(-42.7,-34.3),(-31.8,-34.3))]; print('glass box',np.round(q,1).tolist()); a=q[0]-q[1]; b=q[2]-q[1]; print('sides',np.hypot(*a).round(1),np.hypot(*b).round(1),'angle',np.degrees(np.arccos(a@b/np.hypot(*a)/np.hypot(*b))).round(1),'dir',np.degrees(np.arctan2(b[1],b[0])).round(1))
    for n,p in dict(stone_corner=(-39.1,-20.65),col1=(-39,-27.9),col2=(-33.4,-27.9),col3=(-27.8,-27.9)).items(): print(n,move(*p).round(1))
    from PIL import Image
