"""Where to stand: a camera position from which the subject is not hidden by trees, roofs or slopes"""
import numpy as np
from land import CROWN, HEIGHT
FOV=np.radians(45); ASPECT=1.6
class Sight:
    def __init__(s,W,trees,rel):
        """W: ray world with ground and buildings. trees: x, y, z, scale, kind"""
        s.W,s.rel=W,rel; k=trees[:,4].astype(int) if len(trees) else np.zeros(0,int); h=np.array(HEIGHT)[k]*trees[:,3] if len(trees) else np.zeros(0); c=np.array(CROWN)[k] if len(trees) else np.zeros((0,3))
        s.c=np.c_[trees[:,:2],trees[:,2]+h*c[:,0]] if len(trees) else np.zeros((0,3)); s.e=np.c_[h*c[:,1],h*c[:,1],h*c[:,2]]*.92 if len(trees) else np.ones((0,3))
    def blocked(s,o,P,slack=1.5):
        """share of the way from o to each point at which something stands, 1 = free"""
        d=P-o; L=np.linalg.norm(d,axis=1); u=d/L[:,None]; t=np.full(len(P),np.inf); q,ir,_=s.W.R.intersects_location(np.broadcast_to(o,P.shape),u,multiple_hits=False)
        if len(ir): np.minimum.at(t,ir,np.linalg.norm(q-o,axis=1))
        if len(s.c):
            m=d.mean(0); m/=np.linalg.norm(m); v=s.c-o; a=v@m; near=(a>-8)&(a<L.max()+8)&(np.linalg.norm(v-a[:,None]*m,axis=1)<.62*np.abs(a)+14)
            for c,e in zip(s.c[near],s.e[near]):
                w=(o-c)/e; g=u/e; A=(g*g).sum(1); B=g@w; C=w@w-1; D=B*B-A*C; x=np.where(D>0,(-B-np.sqrt(np.maximum(D,0)))/A,np.inf); x=np.where(C<0,0,np.where(x>0,x,np.inf)); t=np.minimum(t,x)
        return np.where(t>L-slack,1.,t/L)
    def inway(s,o,P):
        """trees whose crown touches a line from o to one of the points, or hangs over o"""
        out=np.zeros(len(s.c),bool)
        if not len(s.c): return out
        d=P-o; L=np.linalg.norm(d,axis=1); m=d.mean(0)/np.linalg.norm(d.mean(0)); v=s.c-o; a=v@m; near=np.nonzero((a>-9)&(a<L.max()+8)&(np.linalg.norm(v-a[:,None]*m,axis=1)<.62*np.abs(a)+14))[0]
        for i in near:
            e=s.e[i]*1.12; w=(o-s.c[i])/e; g=d/e; A=(g*g).sum(1); B=g@w; C=w@w-1; D=B*B-A*C; x=(-B-np.sqrt(np.maximum(D,0)))/A; out[i]=C<.6 or bool(((D>0)&(x>0)&(x<1)).any())
        return out
    def points(s,o,at,r,h):
        n=o[:2]-np.asarray(at[:2]); D=np.linalg.norm(n); n=n/D; q=np.array([-n[1],n[0]]); w=min(r*.55,D*.3); return np.array([[*(np.array(at[:2])+n*w+q*x),at[2]+z] for z in np.array([.16,.42,.68,.95])*h for x in np.linspace(-.72,.72,7)*r])
    def frame(s,o,at):
        """share of the picture that something close to the camera covers"""
        f=at-o; d=np.linalg.norm(f); f/=d; r=np.cross(f,(0,0,1.)); r/=np.linalg.norm(r)+1e-9; u=np.cross(r,f); h=np.tan(FOV/2); g=[(x,y) for y in np.linspace(-.8,.9,5) for x in np.linspace(-.85,.85,7)]; P=np.array([o+(f+r*x*h*ASPECT+u*y*h)*d*.42 for x,y in g]); return float((s.blocked(o,P,.0)<1).mean())
    def stand(s,at,r,h,front,dist,sides,rises,far=(1.,1.3),bias=.42,lift=.42,want=26.):
        """best (score, eye, target, side, rise) for a subject of radius r and height h whose front faces the direction `front`"""
        best=None; t=np.array([at[0],at[1],at[2]+h*lift]); wd=np.linspace(-.72,.72,7)*r; hs=np.array([.16,.42,.68,.95])*h
        for k in far:
            for ri in rises:
                for sd in sides:
                    a=front+np.radians(sd); D=dist*k; e=t+D*np.array([np.cos(a)*np.cos(ri),np.sin(a)*np.cos(ri),np.sin(ri)]); fl=float(s.rel.at(e[0],e[1]))
                    if e[2]<fl+2.: continue
                    n=np.array([np.cos(a),np.sin(a)]); q=np.array([-n[1],n[0]]); w=min(r*.55,D*.3); P=np.array([[*(np.array(at[:2])+n*w+q*x),at[2]+z] for z in hs for x in wd]); see=(s.blocked(e,P)>=1).mean()
                    v=see-.55*s.frame(e,t)-.10*abs(abs(sd)-want)/75-bias*max(0,ri-.34)-.10*(k-1)
                    if best is None or v>best[0]: best=(float(v),e,t,float(a),float(ri),float(see))
                    if best[5]>.97 and best[0]>.93: return best
        return best
