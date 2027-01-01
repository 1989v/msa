"""silpose.py: camera from silhouettes of mapped rings (x only) and points of known height (x and y)"""
import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
import numpy as np, json
from pose import proj,least_squares
d=json.load(open('~/IdeaProjects/msa-diorama-seoul/portal-fe/public/dioramas/tours/tour-2492348.json')); xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]
RING={b['osm'].split('/')[-1]:xy(b['ring']) for b in d['buildings']}; NAME={b['osm'].split('/')[-1]:b.get('name') for b in d['buildings']}
def solve(SIL,PTS,size,starts,fs=(.5,.7,.9,1.3),PX=(),tilt=None):
    """SIL: (ring id, 'L'|'R', x[, z]); PTS: ((e,n,h),(px,py)); PX: ((e,n,h),px) x only"""
    W,H=size; P=np.array([a for a,b in PTS],float).reshape(-1,3); Q=np.array([b for a,b in PTS],float).reshape(-1,2); X=np.array([a for a,b in PX],float).reshape(-1,3); Xq=np.array([b for a,b in PX],float)
    def res(p):
        o=[]
        for s in SIL: R=RING[s[0]]; q=proj(p,np.c_[R,np.full(len(R),s[3] if len(s)>3 else 30.)],W,H)[:,0]; o.append((q.min() if s[1]=='L' else q.max())-s[2])
        if len(P): o+=list((proj(p,P,W,H)-Q).ravel())
        if len(X): o+=list(proj(p,X,W,H)[:,0]-Xq)
        if tilt is not None: o.append((p[4]-np.radians(tilt))*3000)
        return np.array(o)
    best=None
    for s in starts:
        for k in fs:
            v=np.array([30,20,0])-np.array(s,float); r=least_squares(res,[*s,np.arctan2(v[1],v[0]),np.radians(tilt or 0),k*W],loss='soft_l1',f_scale=5,max_nfev=500,x_scale=[50,50,20,.1,.05,300])
            if best is None or r.cost<best.cost: best=r
    p=best.x; e=res(p); print('eye',np.round(p[:3],1),'yaw',round(np.degrees(p[3]),1),'tilt',round(np.degrees(p[4]),2),'f',round(p[5])); print('sil',np.round(e[:len(SIL)]).tolist()); n=len(SIL); print('pts',np.round(e[n:n+2*len(P)]).reshape(-1,2).tolist(),'px',np.round(e[n+2*len(P):]).tolist()); return p
def height(p,x,y,py,size):
    zs=np.linspace(-20,600,6201); q=proj(p,np.c_[np.full(6201,x),np.full(6201,y),zs],*size); i=np.argmin(abs(q[:,1]-py)); return round(float(zs[i]),1),round(float(q[i,0]))
