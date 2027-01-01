"""camera of a photograph from points whose place is known. solve(points, wh, f=None, guess): points = [((x,y,z or (z,tol)),(u,v),weight)] ; angles in degrees: yaw counted from east to north"""
import numpy as np; from scipy.optimize import least_squares
def axes(y,t,r):
    y,t,r=np.radians([y,t,r]); F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,F); return F,R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r)
def proj(p,X,wh):
    X=np.atleast_2d(np.asarray(X,float)); F,R,U=axes(*p[3:6]); d=X-p[:3]; z=d@F; z=np.where(np.abs(z)<.1,.1,z); return np.c_[wh[0]/2+p[6]*(d@R)/z,wh[1]/2-p[6]*(d@U)/z]
def ray(p,uv,wh): F,R,U=axes(*p[3:6]); d=F+R*((uv[0]-wh[0]/2)/p[6])-U*((uv[1]-wh[1]/2)/p[6]); return np.array(p[:3]),d/np.linalg.norm(d)
def at_z(p,uv,z,wh): o,d=ray(p,uv,wh); return o+d*(z-o[2])/d[2]
def on_line(p,uv,a,dirn,wh):
    """place on the upright plane through a along dirn that is seen at uv: -> (distance along, height)"""
    o,d=ray(p,uv,wh); n=np.array([-dirn[1],dirn[0]]); t=((np.asarray(a)[:2]-o[:2])@n)/(d[:2]@n); q=o+d*t; return float((q[:2]-np.asarray(a)[:2])@dirn),float(q[2]),q.round(1).tolist()
def solve(P,wh,guess,f=None,roll=True,show=True,lines=()):
    X=np.array([[a[0],a[1],a[2][0] if isinstance(a[2],tuple) else a[2]] for a,*_ in P],float); tz=np.array([a[2][1] if isinstance(a[2],tuple) else 0 for a,*_ in P]); Y=np.array([b for _,b,*_ in P],float); w=np.array([c[0] if c else 1. for *_,c in [(a,b,c) for a,b,*c in P]]); free=np.nonzero(tz)[0]; n=len(guess)
    def split(v):
        p=np.r_[v[:5],v[5] if roll else 0,v[6] if f is None else f]; Z=X.copy(); Z[free,2]+=v[7:]*tz[free]; return p,Z
    def res(v):
        p,Z=split(v); return np.r_[((proj(p,Z,wh)-Y)*w[:,None]).ravel()/wh[0]*1000,v[7:]*2.,0 if roll else v[5],v[5]*.5]
    best=None
    for g in(guess if np.ndim(guess[0]) else [guess]):
        r=least_squares(res,np.r_[g[:5],0,g[5] if len(g)>5 else (f or wh[0]),np.zeros(len(free))],x_scale=np.r_[10,10,10,5,5,1,500,np.ones(len(free))],loss='soft_l1',f_scale=6,max_nfev=3000)
        if best is None or r.cost<best.cost: best=r
    p,Z=split(best.x); E=proj(p,Z,wh)-Y
    if show: print('cam',p[:3].round(1),'yaw/pitch/roll',p[3:6].round(2),'f',round(float(p[6])),'cost',round(float(best.cost),1)); [print('  ',X[i,:2],round(float(Z[i,2]),1),Y[i],'err',E[i].round(1)) for i in range(len(P))]
    return p,Z
def on_rope(P,wh,a,dirn,across,s0,f0=650.,fixf=None,show=True,pr=(0,)):
    """as solve, with the camera on a line: unknown are the way along it, the height, the angles and the focal length"""
    X=np.array([[q[0],q[1],q[2][0] if isinstance(q[2],tuple) else q[2]] for q,*_ in P],float); tz=np.array([q[2][1] if isinstance(q[2],tuple) else 0 for q,*_ in P]); Y=np.array([b for _,b,*_ in P],float); w=np.array([t[2] if len(t)>2 else 1. for t in P]); free=np.nonzero(tz)[0]; a=np.asarray(a,float); n=np.array([-dirn[1],dirn[0]])
    def split(v): c=a+dirn*v[0]+n*across; p=np.r_[c,v[1:5],fixf or v[5]]; Z=X.copy(); Z[free,2]+=v[6:]*tz[free]; return p,Z
    def res(v): p,Z=split(v); return np.r_[((proj(p,Z,wh)-Y)*w[:,None]).ravel()/wh[0]*1000,v[6:]*2.,v[4]*.5,(v[5]-f0)/100]
    b=min((least_squares(res,np.r_[s,65,np.degrees(np.arctan2(dirn[1],dirn[0])),-8,0,f0,np.zeros(len(free))],x_scale=np.r_[10,10,5,5,1,100,np.ones(len(free))],loss='soft_l1',f_scale=6,max_nfev=3000) for s in s0),key=lambda r:r.cost); p,Z=split(b.x); E=proj(p,Z,wh)-Y
    if show: print('along',round(b.x[0],1),'z',round(b.x[1],1),'yaw/pitch/roll',b.x[2:5].round(2),'f',round(float(p[6])),'cost',round(b.cost,1)); [print('  ',X[i,:2],round(float(Z[i,2]),1),Y[i],'err',E[i].round(1)) for i in range(len(P))]
    return p,Z
