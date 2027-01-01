"""prints shooter jobs of the solved cameras; the group by the aquarium was moved, so the aerial camera is moved with it"""
import numpy as np,os
Z=np.load(os.environ['S']+'/sc/cams.npz',allow_pickle=True); out=[]
def job(n,c,fov,t=''): y,p=np.radians(c[3]),np.radians(c[4]); d=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),np.sin(p)]); q=np.r_[c[:3],np.array(c[:3])+d*100]; return f"{n}=!"+','.join(f'{v:.2f}' for v in q)+t
F=dict(c37=47.3,c38=48.5,c40=48.1,c41=67.5)
for k,f in F.items(): c=Z[k] if Z[k].ndim==1 else Z[k][0]; print(f,job(k,c,f))
print(41.9,job('air',[-195.4,-376.4,57.5,193.9,-11.35],41.9))
