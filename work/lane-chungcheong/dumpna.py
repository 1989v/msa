from castna import *
import shapely
from shapely.geometry import Polygon
for w in W:
    t,ur,vr=g[w]; a=frame(w,t); n=np.array([-a[1],a[0]]); p=T[w][0][:,:2]-O; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; K=np.linspace(0,L[-1],25); c=np.c_[np.interp(K,L,p[:,0]),np.interp(K,L,p[:,1])]
    A=T[w][2][:,:2]-O; r=np.hypot(*A.T); pol=Polygon(np.r_[T[w][0][:,:2],T[w][2][::-1,:2]]).buffer(0)
    U,V_=np.meshgrid(np.linspace(20,70,26),np.linspace(-32,32,33)); P=U.ravel()[:,None]*a+V_.ravel()[:,None]*n+O; z=H2(w,h[w],P); ok=shapely.contains_xy(pol,P)
    bas=lambda u,v:np.stack([1+0*u,u,u*u,u**3,v,u*v,v*v,u*v*v,u*u*v*v,v**3,v**4,u*u*v,u*v**4],1)
    q=np.r_[T[w][0][:,:2],T[w][2][:,:2]]-O; qu,qv=q@a,q@n; BB=np.r_[bas((U.ravel()-45)/25,V_.ravel()/28)[ok],bas((qu-45)/25,qv/28)*3]; zz=np.r_[z[ok],np.r_[T[w][0][:,2],T[w][2][:,2]]*3]; co=np.linalg.lstsq(BB,zz,rcond=None)[0]; d=HUB-O
    print(f"'{w}':dict(ax={np.degrees(np.arctan2(a[1],a[0])):.2f},h={co.round(3).tolist()},rows={(ur+d@a).round(2).tolist()},cols={np.sort(vr+d@n).round(2).tolist()},rim={c.round(2).tolist()},arc={A[::5].round(2).tolist()}),"); print('# err',np.abs(BB@co-zz).max().round(3),'r',r.min().round(1),r.max().round(1),'u',qu.min().round(1),qu.max().round(1),'zmax',z[ok].max().round(1))
