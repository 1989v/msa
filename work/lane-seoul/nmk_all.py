# every camera together with the glass drum, the saucer on top of it and the back edge of the ceiling
import nmk_cam as M
from nmk_cam import *
from nmk_drum import RG,TR,TM,SR,ST
PD='~/.cache/msa-diorama/lane-seoul/nmk_all.npy'
D0=dict(cx=72.8,cy=32.,rr=17.,zr=8.2,rm=17.,zm=20.2,rs=26.8,zs=30.5,e=1.05,yb=70.,hb=20.)
BK=dict(i=[(300,670),(700,690)],f=[(900,975),(1300,940)],n=[(700,437),(1100,447)],c=[(60,627)],b=[(760,570),(880,575)])
kd=list(D0); nv=nk+7*len(N)
aa=np.linspace(0,2*np.pi,241)
def circ(cx,cy,r,z,c,wh,e): return proj(c,np.stack([cx+r*np.cos(aa),cy+r*e*np.sin(aa),0*aa+z],1),wh)
def smax(v,s):
    j=np.argmax(s*v); j0,j1=(j-1)%240,(j+1)%240; a,b,c=s*v[j0],s*v[j],s*v[j1]; den=a-2*b+c; return s*(b-(c-a)**2/(8*den) if abs(den)>1e-9 else b)
def rd(v):
    u,C=un(v[:nv]); D=dict(zip(kd,v[nv:])); cx,cy,e=D['cx'],D['cy'],D['e']; out=[]
    for n,P in RG.items():
        q=circ(cx,cy,D['rr'],D['zr'],C[n],W[n],e)
        for p in P:
            # along the front half the ring is a curve y(x)
            o=np.hypot(q[:,0]-p[0],q[:,1]-p[1]); j=np.argmin(o); a=q[(j-1)%240]; b=q[(j+1)%240]; t_=b-a; t_=t_/max(np.linalg.norm(t_),1e-9); w=np.array(p)-q[j]; out.append(w[0]*-t_[1]+w[1]*t_[0])
    for T,r,z,s in((TR,'rr','zr',-1),(TM,'rm','zm',-1),(SR,'rs','zs',1)):
        for n,p in T.items(): q=circ(cx,cy,D[r],D[z],C[n],W[n],e); j=np.argmax(s*q[:,0]); out+=[smax(q[:,0],s)-p[0],(q[j,1]-p[1])*.4]
    for n,p in ST.items(): q=circ(cx,cy,D['rs'],D['zs'],C[n],W[n],e); out.append(smax(q[:,1],-1)-p[1])
    for n,P in BK.items():
        for p in P:
            c=C[n]; d=ray(c,p,W[n]); k=(D['yb']-c[1])/d[1]; z=c[2]+d[2]*k; out.append((z-D['hb'])*np.exp(c[6])/k)
    return np.array(out)
def resA(v): D=dict(zip(kd,v[nv:])); return np.r_[res(v[:nv]),rd(v)/4,(D['e']-1)/.1,(D['hb']-20.3)/.5]
if __name__=='__main__':
    V=np.load('~/.cache/msa-diorama/lane-seoul/nmk_cam.npy'); rng=np.random.default_rng(0); best=None
    for it in range(8):
        v=np.r_[V,list(D0.values())].copy()
        if it:
            i=nk; v[i]+=rng.normal()*8; v[i+1]+=rng.normal()*6; v[i+3]+=rng.normal()*.08; v[i+6]+=rng.normal()*.1; v[nv+1]+=rng.normal()*6; v[nv]+=rng.normal()*4
        s=least_squares(resA,v,loss='soft_l1',x_scale='jac',max_nfev=500)
        if best is None or s.cost<best.cost-.01: best=s; print(it,round(s.cost,2),flush=True)
    v=best.x; np.save(PD,v); u,C=un(v[:nv]); print({k:round(float(a),2) for k,a in u.items()}); print(dict(zip(kd,v[nv:].round(2).tolist()))); print('drum',rd(v).round(1)); q=pts(u)
    for n in N:
        k=list(OB[n]); d=proj(C[n],[q[a] for a in k],W[n])-np.array([OB[n][a] for a in k]); print(n,np.round(C[n][:6],3),'map',glob(C[n][:2]).round(1),'f',round(float(np.exp(C[n][6]))),{a:tuple(np.round(b).astype(int).tolist()) for a,b in zip(k,d)})
