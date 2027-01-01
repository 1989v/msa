import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nt_read import *
n=C[:2]-T; n/=np.hypot(*n); s=np.array([-n[1],n[0]])
def near(py,r):  # height of the edge of a ring nearest the camera
    P=proj(C,np.c_[np.tile(T+n*r,(5201,1)),Zs])[:,1]; return float(np.interp(-py,-P,Zs))
def half(z,r): a,b=proj(C,[(*(T+s*r),z),(*(T-s*r),z)]); return abs(a[0]-b[0])
for m,y,w in [('disc roof near',1776,132),('disc foot near',1803,128),('lower wall foot',1440.5,142),('lower wall head',1383,145),('upper wall foot',1363,113),('green roof rim',1329,128),('rail ring',1297,97),('white drum foot',1283,69),('white drum head',1263,69),('shaft head',1441,48)]:
    r=10.
    for _ in range(30): z=near(y,r); r=r*w/half(z,r)
    print(f'{m:18s} z {z:6.1f} r {r:5.2f}')
print('dist',np.hypot(*(C[:2]-T)))
