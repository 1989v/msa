import json,numpy as np,os,land
S_=os.environ['S']+'/gw/'; C=json.load(open(S_+'cam.json')); _s=json.load(open('../../public/dioramas/tours/tour-2723688.json'))['origin']; h=land.Relief(_s['lat'],_s['lon'],450,hill=True); K=1598/1500
def ray(ph,q,k=K,wh=(1200,1598)):
    x,y,z,yaw,pit,F,rol=C[ph]; c,s=np.cos(np.radians(rol)),np.sin(np.radians(rol)); a,b=q[0]*k-wh[0]/2,q[1]*k-wh[1]/2; a,b=a*c+b*s,-a*s+b*c; u,U=a/F,-b/F; p=np.radians(pit); v=np.cos(p)-U*np.sin(p); w=np.sin(p)+U*np.cos(p); t=np.radians(yaw); f=np.array([np.sin(t),np.cos(t)]); r=np.array([np.cos(t),-np.sin(t)]); d=np.r_[u*r+v*f,w]; return np.array([x,y,z]),d/np.linalg.norm(d)
def level(ph,q,z): o,d=ray(ph,q); return o+d*(z-o[2])/d[2]
def wall(ph,q,p0,n): o,d=ray(ph,q); n=np.r_[n,0]; return o+d*((np.r_[p0,0]-o)@n)/(d@n)
from terr import T
def ground(ph,q,lo=5,dz=0.):
    o,d=ray(ph,q); t=np.arange(lo,900,.5); P=o+t[:,None]*d; g=T(np.clip(P[:,0],-449,449),np.clip(P[:,1],-449,449))+dz; i=np.argmax(P[:,2]<g); return P[i]
