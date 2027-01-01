import sys,os; sys.path.insert(0,'.')
import numpy as np, cv2, land
L=(34.8567865965515,128.578124399041); r=land.Relief(*L,450); 
def line(x0,y0,eye=2.):
    z0=float(r.raw(np.array([x0]),np.array([y0]))[0]); az=np.radians(np.arange(0,360,.25)); d=np.r_[np.arange(250,1500,25),np.arange(1500,9000,60)]; X=x0+d[None]*np.cos(az[:,None]); Y=y0+d[None]*np.sin(az[:,None]); Z=r.raw(X,Y); return np.degrees(az),np.degrees(np.arctan2(Z-z0-eye-d*d/(2*7.3e6),d[None]).max(1)),z0
az,e,z0=line(float(sys.argv[1]) if len(sys.argv)>1 else 80,float(sys.argv[2]) if len(sys.argv)>2 else 30); print('ground',z0)
im=np.full((420,2160,3),255,np.uint8)
for a,v in zip(az,e): cv2.line(im,(int((360-a)*6),380),(int((360-a)*6),int(380-v*16)),(150,180,150),2)
for k in range(0,360,10): cv2.putText(im,str(k),(int((360-k)*6)-8,410),0,.45,(0,0,0),1); cv2.line(im,(int((360-k)*6),380),(int((360-k)*6),388),(0,0,0),1)
for h in(5,10,15): cv2.line(im,(0,380-16*h),(2160,380-16*h),(200,200,255),1)
cv2.imwrite(os.environ['S']+'/gj/sky.png',np.vstack([im[:,:1080],im[:,1080:]])); np.save(os.environ['S']+'/gj/sky.npy',np.c_[az,e])
