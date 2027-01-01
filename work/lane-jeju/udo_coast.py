import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); import dem,numpy as np,land
from shapely.geometry import LineString
from scipy.ndimage import gaussian_filter1d
s,d,x=dem.place('tour-127336'); rel=land.Relief(d['origin']['lat'],d['origin']['lon'],500,hill=True)
C={len(l['line']):np.asarray(l['line']) for l in x['lines'] if l['kind']=='coastline'}; q=np.r_[C[1609],C[335][1:]]
i0=np.hypot(q[:,0]+400,q[:,1]+183).argmin(); i1=np.hypot(q[:,0]-372,q[:,1]-298).argmin(); q=q[i0:i1+1]; g=LineString(q)
def smooth(w,step=5.):
    f=np.array([g.interpolate(a).coords[0] for a in np.arange(0,g.length,step)]); f=gaussian_filter1d(f,w/step,axis=0,mode='nearest'); t=np.gradient(f,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; return f,np.c_[-t[:,1],t[:,0]]
