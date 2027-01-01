"""What lies at the foot of a sea cliff: heaps of fallen rock under turf, and low shelves the waves have cut.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
def block(r,size,long=(1.,.72,.55)):
    """a broken stone: the hull of a dented box turned at random"""
    from scipy.spatial import ConvexHull
    V=r.normal(size=(13,3)); V=np.sign(V)*np.abs(V/np.linalg.norm(V,axis=1)[:,None])**.60*long*r.uniform(.80,1.12,(13,1))*size*.62; t,u=r.uniform(0,6.28),r.normal()*.35; A=np.array([[np.cos(t),np.sin(t),0],[-np.sin(t),np.cos(t),0],[0,0,1]])@np.array([[1,0,0],[0,np.cos(u),np.sin(u)],[0,-np.sin(u),np.cos(u)]]); V=V@A; h=ConvexHull(V); c=V.mean(0)
    return V,[[int(i) for i in (f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])@(V[f].mean(0)-c)>0 else f[::-1])] for f in h.simplices]
def froth(g,line,out,w,z,r,step=1.5):
    """an unbroken belt of white water along a shore. out: the way to the open water at each point; z: height of the water there"""
    from scipy.ndimage import gaussian_filter1d
    C=np.asarray(line,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; s=np.arange(0,L[-1],step); n=len(s)
    if n<4: return
    at=lambda v:np.stack([np.interp(s,L,np.asarray(v,float)[:,j]) for j in(0,1)],1); c=gaussian_filter1d(at(C),1.,axis=0,mode='nearest'); N=gaussian_filter1d(at(out),1.5,axis=0,mode='nearest'); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; h=np.interp(s,L,np.broadcast_to(z,len(C))); a,b=(gaussian_filter1d(r.normal(size=n),k_,mode='nearest') for k_ in(2.,9.)); v=w*np.clip(1+.55*a/(a.std()+1e-9)*.6+.55*b/(b.std()+1e-9),.35,2.4); p0=c-N*.45*v[:,None]; p1=c+N*v[:,None]; u=0*s-1
    grid(g,np.stack([np.c_[p0,h],np.c_[p1,h]],1),I['surffroth'],uv=np.stack([np.c_[u,0*u-1],np.c_[u,0*u+1]],1),smooth=False,rnd=.8,flip=bool(np.cross(p1[1]-p0[1],c[2]-c[1])<0))
def talus(ring,tops,cell=2.2,turf=None,rough=.5,blocks=(),mat='tuffbed',edge='turftuff',green='lawn',gloom=(),foam=None,seed=5):
    """ground at the foot of a cliff inside an outline. tops: x, y, z the surface passes through; outside them it runs on level. turf: height above which grass covers it, left out for a bare shelf; blocks: outline, number, smallest and largest size, how far up the slope they thin out; gloom: x, y, reach of ground under a roof; foam: line, width and height of the froth along the water"""
    from scipy.interpolate import RBFInterpolator; from scipy.spatial import Delaunay; from scipy.ndimage import gaussian_filter, map_coordinates; from shapely.geometry import Polygon,Point; from shapely import contains_xy
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); P=Polygon(np.asarray(ring,float)).buffer(0); x0,y0,x1,y1=P.bounds; tp=np.asarray(tops,float); f=RBFInterpolator(tp[:,:2],tp[:,2],kernel='linear',smoothing=.5); w=gaussian_filter(r.normal(size=(96,96)),1.3,mode='wrap'); w/=w.std(); n2=lambda x,y,k:map_coordinates(w,[(np.asarray(x)/k)%96,(np.asarray(y)/k)%96],order=1,mode='grid-wrap')
    z=lambda x,y:f(np.c_[np.ravel(x),np.ravel(y)])+rough*(1.5*n2(np.ravel(x),np.ravel(y),6.)+.6*n2(np.ravel(x)+31,np.ravel(y),2.2))
    X,Y=(v.ravel() for v in np.meshgrid(np.arange(x0,x1,cell),np.arange(y0,y1,cell))); X=X+r.uniform(-.34,.34,len(X))*cell; Y=Y+r.uniform(-.34,.34,len(Y))*cell; k=contains_xy(P.buffer(-.45*cell),X,Y); B=np.array([P.exterior.interpolate(t).coords[0] for t in np.arange(0,P.length,cell)]); Q=np.r_[np.c_[X[k],Y[k]],B]; Z=z(*Q.T); V=np.c_[Q,Z]
    T_=Delaunay(Q).simplices; c=Q[T_].mean(1); T_=T_[contains_xy(P,c[:,0],c[:,1])]; n=np.cross(V[T_[:,1]]-V[T_[:,0]],V[T_[:,2]]-V[T_[:,0]]); T_=np.where((n[:,2]<0)[:,None],T_[:,::-1],T_)
    e=np.full(len(V),-9.) if turf is None else np.clip((Z-turf)*.16+.30*n2(Q[:,0],Q[:,1],5.)+.16*n2(Q[:,0],Q[:,1]+17,2.)+(.30 if turf is not None else 0),-.5,.5); et=e[T_]; on=(et.min(1)<.5)&(et.max(1)>-.5); up=et.min(1)>=.5; gl=np.zeros(len(V))
    for x_,y_,r_ in gloom: gl=np.maximum(gl,np.clip(1.6*(1-np.hypot(Q[:,0]-x_,Q[:,1]-y_)/r_),0,1))
    uv=np.stack([np.where(on[:,None],et,0),np.where(up[:,None],0,gl[T_])],2); g.add(V,T_.tolist(),uv,np.where(up,I[green],np.where(on,I[edge],I[mat])),.5,True); g.sm=(up|on).tolist()
    for q,m,a,b,hi in blocks:
        A=Polygon(q).buffer(0); i=0
        for _ in range(m*30):
            p=r.uniform(A.bounds[:2],A.bounds[2:]); h=float(z(*p)[0])
            if i>=m: break
            if not A.contains(Point(p)) or h>hi*r.random()**.6: continue
            i+=1; s=a*(b/a)**(r.random()**2.1); v,t=block(r,s); d=float(np.clip(1.6*(1-min([np.hypot(p[0]-x_,p[1]-y_)/r_ for x_,y_,r_ in gloom] or [9])),0,1)); g.add(v+[*p,h+.16*s],t,[np.array([[0.,d]]*3)]*len(t),I[mat],float(r.uniform(.1,.95)))
    if foam:
        for q in (foam[0] if np.ndim(foam[0][0][0]) else [foam[0]]):
            q=np.asarray(q,float); t=np.gradient(q,axis=0); N=np.c_[t[:,1],-t[:,0]]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N=N if sum(P.contains(Point(a+b*2)) for a,b in zip(q,N))<len(q)/2 else -N; froth(g,q,N,foam[1],foam[2],r)
    return S,None,[]
MAKE=dict(talus=talus)
