"""Mesh kit: numpy meshes with per-face material, per-face random value and per-corner UV (metres)."""
import numpy as np, mapbox_earcut as ec
rng=np.random.default_rng(7)
def q(hi,web): return web   # sample counts of the real-time build
class M:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.mat=[];s.rnd=[];s.sm=[];s.n=0
    def add(s,V,F,UV=None,mat=0,rnd=None,smooth=False):
        V=np.asarray(V,float); r=rng.random() if rnd is None else rnd
        for i,f in enumerate(F):
            s.f.append([a+s.n for a in f]); s.mat.append(mat if np.isscalar(mat) else mat[i]); s.rnd.append(r); s.sm.append(smooth)
            if UV is None:
                P=V[list(f)]; n=np.cross(P[1]-P[0],P[2]-P[0]); k=int(np.argmax(np.abs(n))); ax=[(1,2),(0,2),(0,1)][k]; s.uv.append(P[:,ax])
            else: s.uv.append(np.asarray(UV[i],float))
        s.v.append(V); s.n+=len(V); return s
    def merge(s,o,T=None,rnd=None):
        V=np.concatenate(o.v); 
        if T is not None: V=V@T[:3,:3].T+T[:3,3]
        flip=T is not None and np.linalg.det(T[:3,:3])<0
        for i,f in enumerate(o.f):
            g=[a+s.n for a in f]; u=o.uv[i]
            if flip: g=g[::-1]; u=u[::-1]
            s.f.append(g); s.uv.append(u)
        s.mat+=o.mat; s.rnd+=(o.rnd if rnd is None else [rnd]*len(o.f)); s.sm+=o.sm; s.v.append(V); s.n+=len(V); return s
def T(loc=(0,0,0),rz=0,rx=0,ry=0,s=1):
    cz,sz=np.cos(rz),np.sin(rz); cx,sx=np.cos(rx),np.sin(rx); cy,sy=np.cos(ry),np.sin(ry)
    R=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    m=np.eye(4); m[:3,:3]=R*np.asarray(s,float); m[:3,3]=loc; return m
def frame(o,x,y,z):
    m=np.eye(4); m[:3,0]=x;m[:3,1]=y;m[:3,2]=z;m[:3,3]=o; return m
def plain_box(m,c,size,mat,rnd,jit,T):
    s=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); V=s*np.array(size,float)/2
    if jit: V=V+(rng.random((8,3))-.5)*jit
    V=V+np.array(c,float)
    if T is not None: V=V@T[:3,:3].T+T[:3,3]
    F=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
    if T is not None and np.linalg.det(T[:3,:3])<0: F=[f[::-1] for f in F]
    return m.add(V,F,None,mat,rnd)
def box(m,c,size,b=.01,mat=0,rnd=None,jit=0,T=None):
    """chamfered box; c = centre."""
    return plain_box(m,c,size,mat,rnd,jit,T)
    h=np.array(size,float)/2; b=min(b,*(h*.9)); V=[];ix={}
    for a in range(3):
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    s=np.array([sx,sy,sz]); p=s*(h-b); p[a]=s[a]*h[a]; ix[(a,sx,sy,sz)]=len(V); V.append(p)
    F=[]
    for a in range(3):
        o=[(1,2),(2,0),(0,1)][a]
        for sg in(-1,1):
            q=[]
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):
                s=[0,0,0]; s[a]=sg; s[o[0]]=u; s[o[1]]=v; q.append(ix[(a,*s)])
            F.append(q if sg>0 else q[::-1])
    for a in range(3):   # edges running along axis a
        o=[(1,2),(2,0),(0,1)][a]
        for u in(-1,1):
            for v in(-1,1):
                def k(face,e): s=[0,0,0]; s[a]=e; s[o[0]]=u; s[o[1]]=v; return ix[(face,*s)]
                q=[k(o[0],-1),k(o[0],1),k(o[1],1),k(o[1],-1)]; F.append(q if u*v<0 else q[::-1])
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):
                q=[ix[(0,sx,sy,sz)],ix[(1,sx,sy,sz)],ix[(2,sx,sy,sz)]]; F.append(q if sx*sy*sz>0 else q[::-1])
    V=np.array(V)
    if jit: V=V*(1+0)+0; V+= (rng.random((8,3))-.5)[[ (int(p[0]>0)*4+int(p[1]>0)*2+int(p[2]>0)) for p in V]]*jit
    V=V+np.array(c,float)
    if T is not None: V=V@T[:3,:3].T+T[:3,3]
    return m.add(V,F,None,mat,rnd)
def tri(P,holes=()):
    rings=np.cumsum([len(P)]+[len(h) for h in holes]).astype(np.uint32); A=np.concatenate([P,*holes]) if len(holes) else np.asarray(P)
    return ec.triangulate_float64(np.asarray(A,float),rings).reshape(-1,3),A
def area(P): x,y=np.asarray(P).T; return .5*np.sum(x*np.roll(y,-1)-y*np.roll(x,-1))
def extrude(m,P,t,mat=0,edge=None,edgef=None,T=None,rnd=None,bev=0,smooth=False):
    bev=0
    """P: 2D profile (x,z) in local XZ, thickness t along Y centred; front faces -Y. edgef(mid,normal)->mat."""
    P=np.asarray(P,float); 
    if area(P)<0: P=P[::-1]
    tr,_=tri(P); n=len(P); edge=mat if edge is None else edge
    def lay(Q,y): return np.c_[Q[:,0],np.full(len(Q),y),Q[:,1]]
    if bev:
        d=np.roll(P,-1,0)-P; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; nr=np.c_[d[:,1],-d[:,0]]; nv=nr+np.roll(nr,1,0); nv/=np.maximum(np.linalg.norm(nv,axis=1)[:,None],.5); I=P-nv*bev
        V=np.concatenate([lay(I,-t/2),lay(P,-t/2+bev),lay(P,t/2-bev),lay(I,t/2)]); L=4
    else: V=np.concatenate([lay(P,-t/2),lay(P,t/2)]); L=2
    if T is not None: V=V@T[:3,:3].T+T[:3,3]
    r=rng.random() if rnd is None else rnd
    F=[list(a) for a in tr]+[[int(b)+n*(L-1) for b in a[::-1]] for a in tr]
    cr=np.cross(np.r_[P[tr[0][1]]-P[tr[0][0]],0],np.r_[P[tr[0][2]]-P[tr[0][0]],0])[2]
    if cr<0: F=[f[::-1] for f in F]
    UV=[P[[a%n for a in f]] for f in F]; m.add(V,F,UV,mat,r)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))]; F=[];UV=[];MT=[]
    for l in range(L-1):
        for i in range(n):
            j=(i+1)%n; F.append([l*n+i,(l+1)*n+i,(l+1)*n+j,l*n+j]); y0,y1=((0,bev,t-bev,t)[l],(0,bev,t-bev,t)[l+1]) if bev else (l*t,(l+1)*t); UV.append([(s[i],y0),(s[i],y1),(s[i+1],y1),(s[i+1],y0)])
            d=P[j]-P[i]; MT.append(edgef((P[i]+P[j])/2,np.array([d[1],-d[0]])/(np.linalg.norm(d)+1e-9)) if edgef else edge)
    # same vertices, side faces wound outward
    k=m.n-len(V)
    for i,f in enumerate(F): m.f.append([a+k for a in f[::-1]]); m.uv.append(np.array(UV[i][::-1])); m.mat.append(MT[i]); m.rnd.append(r); m.sm.append(smooth)
    return m
def lathe(m,prof,seg=24,mat=0,sx=1,sy=1,c=(0,0,0),smooth=True,cap=True,rnd=None,super_=2,rot=0,matf=None):
    seg=seg if seg<=12 else 14 if seg>=30 else 12
    """prof: list of (r,z) from bottom to top."""
    a=np.arange(seg)/seg*2*np.pi+rot; ca,sa=np.cos(a),np.sin(a); e=2/super_; ux=np.sign(ca)*np.abs(ca)**e; uy=np.sign(sa)*np.abs(sa)**e
    V=np.concatenate([np.c_[c[0]+r*ux*sx,c[1]+r*uy*sy,np.full(seg,c[2]+z)] for r,z in prof]); F=[];UV=[];MT=[]; s=0
    for i in range(len(prof)-1):
        R=max(prof[i][0],prof[i+1][0]); ds=np.hypot(prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1])
        for j in range(seg):
            k=(j+1)%seg; F.append([i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j]); w=2*np.pi*R/seg; UV.append([(j*w,s),((j+1)*w,s),((j+1)*w,s+ds),(j*w,s+ds)]); MT.append(matf(i) if matf else mat)
        s+=ds
    r=rng.random() if rnd is None else rnd; m.add(V,F,UV,MT,r,smooth)
    if cap:
        L=len(prof)-1; k=m.n-len(V)
        for f,st in((list(range(seg))[::-1],0),([L*seg+j for j in range(seg)],L)):
            if prof[st][0]>1e-4: m.f.append([a+k for a in f]); m.uv.append(V[f][:,:2]-np.array(c[:2])); m.mat.append(matf(min(st,L-1)) if matf else mat); m.rnd.append(r); m.sm.append(False)
    return m
def sweep(m,sec,path,mat=0,up=(0,0,1),smooth=False,cap=True,rnd=None,scale=None,closed_sec=True,uvs=1):
    """sec (N,2): x=right, y=up; path (K,3)."""
    path=np.asarray(path,float); sec=np.asarray(sec,float); K=len(path); N=len(sec); tg=np.gradient(path,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; up=np.broadcast_to(np.asarray(up,float),(K,3))
    rt=np.cross(tg,up); rt/=np.linalg.norm(rt,axis=1)[:,None]; u=np.cross(rt,tg); sc=np.ones(K) if scale is None else np.asarray(scale)
    V=(path[:,None]+rt[:,None]*(sec[None,:,0,None]*sc[:,None,None])+u[:,None]*(sec[None,:,1,None]*sc[:,None,None])).reshape(-1,3)
    ss=np.r_[0,np.cumsum(np.linalg.norm(np.roll(sec,-1,0)-sec,axis=1))]; ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]; F=[];UV=[]
    a=area(sec)
    for i in range(K-1):
        for j in range(N if closed_sec else N-1):
            k=(j+1)%N; q=[i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j]; w=[(ls[i],ss[j]),(ls[i],ss[j+1]),(ls[i+1],ss[j+1]),(ls[i+1],ss[j])]
            if a>0: q=q[::-1]; w=w[::-1]
            F.append(q); UV.append(w)
    r=rng.random() if rnd is None else rnd; m.add(V,F,UV,mat,r,smooth)
    if cap and closed_sec:
        tr,_=tri(sec); k=m.n-len(V)
        for t in tr:
            t=[int(x) for x in t]; cr=np.cross(np.r_[sec[t[1]]-sec[t[0]],0],np.r_[sec[t[2]]-sec[t[0]],0])[2]
            if cr<0: t=t[::-1]
            m.f.append([x+k for x in t]); m.uv.append(sec[t]); m.f.append([x+k+(K-1)*N for x in t[::-1]]); m.uv.append(sec[t[::-1]]); m.mat+=[mat,mat]; m.rnd+=[r,r]; m.sm+=[False,False]
    return m
def grid(m,P,mat=0,uv=None,smooth=True,rnd=None,flip=False):
    """P (A,B,3) surface."""
    A,B,_=P.shape; V=P.reshape(-1,3); F=[];UV=[]
    if uv is None:
        us=np.concatenate([np.zeros((1,B)),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)]); vs=np.concatenate([np.zeros((A,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1); uv=np.stack([us,vs],2)
    U=uv.reshape(-1,2)
    for i in range(A-1):
        for j in range(B-1):
            q=[i*B+j,(i+1)*B+j,(i+1)*B+j+1,i*B+j+1]; q=q[::-1] if flip else q; F.append(q); UV.append(U[q])
    return m.add(V,F,UV,mat,rnd,smooth)
def bez(*P,n=5):
    P=np.asarray(P,float); t=np.linspace(0,1,n)[:,None]; k=len(P)-1; from math import comb
    return sum(comb(k,i)*(1-t)**(k-i)*t**i*P[i] for i in range(k+1))
def cat(*S): 
    out=[]
    for s in S:
        for p in np.atleast_2d(np.asarray(s,float)):
            if not out or np.hypot(*(p-out[-1]))>1e-4: out.append(p)
    if np.hypot(*(out[0]-out[-1]))<1e-4: out.pop()
    return np.array(out)
