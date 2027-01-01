"""where a point of a solved photo falls on the drawn ground. hit(cam, x, y) with x, y in the pixels of a picture `w` wide"""
import sys,os,numpy as np; sys.path.insert(0,os.environ['S']); from solve import at_z
from scipy.interpolate import RegularGridInterpolator as RG
D=np.load(os.environ['S']+'/sc/drawn.npz'); G=RG((D['a'],D['a']),D['z'],bounds_error=False,fill_value=0.)
Z=np.load(os.environ['S']+'/sc/cams.npz',allow_pickle=True); WH={'c40':(900,675),'c41':(900,669),'c38':(900,675),'c37':(900,675)}
def hit(cam,x,y,w=960,z0=None):
    c=Z[cam] if Z[cam].ndim==1 else Z[cam][0]; k=WH[cam][0]/w; best=None
    for z in np.arange(70,-3,-.25):
        q=np.array(at_z(c,np.array([x*k,y*k]),z,WH[cam])[:2],float); g=float(G(q)[0]) if z0 is None else z0
        if z<=g: return [round(float(q[0]),1),round(float(q[1]),1),round(g,1)]
    return [round(float(q[0]),1),round(float(q[1]),1),-3]
