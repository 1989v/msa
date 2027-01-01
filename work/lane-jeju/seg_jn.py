import sys,os,io,contextlib; sys.path.insert(0,os.path.expandvars('$S'))
with contextlib.redirect_stdout(io.StringIO()): import gen_jn as G
import numpy as np
from shapely.geometry import LineString
out=[]
for n,q,half in G.PATHS:
    S_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; at=lambda u:np.array([np.interp(u,S_,q[:,k]) for k in(0,1)])
    for a in np.arange(0,S_[-1]-45,5):
        for s in(1,-1):
            A,B_=(at(a),at(a+45)) if s>0 else (at(a+45),at(a)); m=np.array([at(a+x) for x in np.linspace(0,45,16)]); t=(B_-A)/np.linalg.norm(B_-A); nl=np.array([-t[1],t[0]]); dev=(m-A)@nl; c=at(a+22); up=float(G.rel.at(*(c+nl*8))-G.rel.at(*(c-nl*8))); rise=float(G.rel.at(*B_)-G.rel.at(*A)); hd=np.degrees(np.arctan2(t[1],t[0]))
            if all(G.bamboo.buffer(1).contains(G.Point(p)) for p in m): out.append((round(np.ptp(dev),1),round(up,1),round(rise,1),n,round(float(a)),s,A.round().tolist(),B_.round().tolist(),round(hd)))
for o in sorted([o for o in out if o[1]>1.5])[:26]: print(o)
