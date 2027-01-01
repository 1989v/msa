import os
R=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/')
def sub(f,*prs):
    s=open(R+f).read()
    for a,b in prs: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('scripts/diorama/land.py',("m.sm=[False]*len(m.sm)\n","m.sm=[False]*len(m.sm); m.uv=[np.zeros((len(f_),2)) for f_ in m.f] if mat=='tuffbed' else m.uv\n"))
sub('scripts/diorama/sights.py',
 ("tilt=None,bare=None,rust=()):","tilt=None,bare=None,rust=(),rock=(),lace=0.):"),
 ("whose upper beds have weathered orange\"\"\"","whose upper beds have weathered orange. rock: outlines in which nothing grows, neither on the face nor on the land behind it. lace: width of an unbroken belt of froth along the foot\"\"\""),
 ("turf_=np.where(up_<4,np.minimum(turf_,np.clip(up_*.16,-1,1)),turf_)","turf_=np.where(up_<4,np.minimum(turf_,np.clip(up_*.16,-1,1)),turf_)\n        for q_ in rock:\n            import cv2\n            ed=np.array([cv2.pointPolygonTest(np.asarray(q_,np.float32).reshape(-1,1,2),(float(x_),float(y_)),True) for x_,y_ in V[:,:2]]); turf_=np.minimum(turf_,np.clip(-ed*.12+np.tile(.5*nz(1,0,6)[0]+.3*nz(1,0,2)[0],R_),-1,1))"),
 ("edge=(et.min(1)<.5)&(et.max(1)>-.5)&(rw_<k+2) if mat=='tuffbed'","edge=(et.min(1)<.5)&(et.max(1)>-.5)&((rw_<k+2)|(len(rock)>0)&(rw_<R_-2)) if mat=='tuffbed'"),
 ("gr_=np.where(edge,True,turf_[T_].mean(1)>0)|np.r_[up,up];","gr_=np.where(edge,True,turf_[T_].mean(1)>0)|np.r_[up,up]&(len(rock)==0);"),
 ("uv_[...,1]=gl.ravel()[T_];","gl=np.round(gl*12)/12; ru=np.round(ru*12)/12; uv_[...,1]=gl.ravel()[T_];"),
 ("    if surf:   # water broken white along the foot, wide in some places and gone in others\n        q_=gaussian_filter1d(np.arange(int(fi[-1]))*0","    if lace:\n        from coast import froth; ok=np.ones(n,bool) if arch is None else op<.3\n        for x_,y_,r_ in dry: ok&=np.hypot(f[:,0]-x_,f[:,1]-y_)>r_\n        for i_ in np.split(np.arange(n),np.nonzero(np.diff(ok.astype(int)))[0]+1):\n            if ok[i_[0]] and len(i_)>4: froth(g,f[i_,:2],-N[i_],lace,f[i_,2]+.93,r)\n    if surf:   # water broken white along the foot, wide in some places and gone in others\n        q_=gaussian_filter1d(np.arange(int(fi[-1]))*0"))
s=open(R+'scripts/diorama/coast.py').read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("def talus(","""def froth(g,line,out,w,z,r,step=1.5):
    \"\"\"an unbroken belt of white water along a shore. out: the way to the open water at each point; z: height of the water there\"\"\"
    from scipy.ndimage import gaussian_filter1d
    C=np.asarray(line,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; s=np.arange(0,L[-1],step); n=len(s)
    if n<4: return
    at=lambda v:np.stack([np.interp(s,L,np.asarray(v,float)[:,j]) for j in(0,1)],1); c=gaussian_filter1d(at(C),1.,axis=0,mode='nearest'); N=gaussian_filter1d(at(out),1.5,axis=0,mode='nearest'); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; h=np.interp(s,L,np.broadcast_to(z,len(C))); a,b=(gaussian_filter1d(r.normal(size=n),k_,mode='nearest') for k_ in(2.,9.)); v=w*np.clip(1+.55*a/(a.std()+1e-9)*.6+.55*b/(b.std()+1e-9),.35,2.4); p0=c-N*.45*v[:,None]; p1=c+N*v[:,None]; u=s%90
    grid(g,np.stack([np.c_[p0,h],np.c_[p1,h]],1),I['surffroth'],uv=np.stack([np.c_[u,0*u-1],np.c_[u,0*u+1]],1),smooth=False,rnd=.8,flip=bool(np.cross(p1[1]-p0[1],c[2]-c[1])<0))
def talus(""")
one("gloom=(),seed=5):","gloom=(),foam=None,seed=5):")
one("gloom: x, y, reach of ground under a roof\"\"\"","gloom: x, y, reach of ground under a roof; foam: line, width and height of the froth along the water\"\"\"")
one("max(h,-1.2)+.16*s","h+.16*s")
one("    return S,None,[]\nMAKE","    if foam:\n        q=np.asarray(foam[0],float); t=np.gradient(q,axis=0); N=np.c_[t[:,1],-t[:,0]]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; m=len(q)//2; N=N if not P.contains(Point(q[m]+N[m]*2)) else -N; froth(g,q,N,foam[1],foam[2],r)\n    return S,None,[]\nMAKE")
open(R+'scripts/diorama/coast.py','w').write(s)
sub('src/pages/place/tour3d/diorama/surface.glsl.ts',
 ("c=mix(c,L(vec3(168.,100.,54.))*tone,R01(rust+(s.z-.5)*.5+(hb-.5)*.7,.42,.80)*.72);","c=mix(c,L(vec3(150.,96.,58.))*tone*(1.-be),rust>.01?R01(rust*.8+(s.z-.5)*.7+(hb-.5)*.9+(m.z-.5)*.5,.45,.95)*.66:0.);"),
 ("  float tone=mix(1.,mix(.66,1.30,ha),f1)*mix(1.,mix(.70,1.24,hb),f2)*mix(1.,mix(.84,1.13,h1(vec2(e,5.))),f3)*","  float cut=mix(.28,1.,R01(length(cross(normalize(N),vec3(.0866,-.2742,.9619))),.22,.62)); f1*=cut; f2*=cut; f3*=cut; // where the surface lies along the beds only their broken edges show\n  float tone=mix(1.,mix(.66,1.30,ha),f1)*mix(1.,mix(.70,1.24,hb),f2)*mix(1.,mix(.84,1.13,h1(vec2(e,5.))),f3)*"),
 ("c*=mix(vec3(.94,.97,1.02),vec3(1.06,1.,.92),R01(m.x*.5+hb*.5,.35,.65))*tone*(1.-be)*(1.-.4*cr);","vec2 fl=slabs(vP.xy,px); fl.x*=1.-cut; c*=mix(vec3(.94,.97,1.02),vec3(1.06,1.,.92),R01(m.x*.5+hb*.5,.35,.65))*tone*(1.-be)*(1.-.4*cr)*mix(1.,mix(.80,1.14,fl.y),1.-cut)*(1.-.62*fl.x);"),
 ("mix(1.,.14,gloom)","mix(1.,.30,gloom)"))
sub('src/pages/place/tour3d/diorama/palette.ts',('tuffbed: [76, 70, 64]','tuffbed: [80, 75, 70]'),('turftuff: [76, 70, 64]','turftuff: [80, 75, 70]'))
sub('src/pages/place/tour3d/diorama/drawn.ts',("cap = (i: number) => h - 0.2 + 0.42 * noise(line[i], 1) ** 1.4;","cap = (i: number) => h - 0.12 + 0.27 * noise(line[i], 1);"),("(noise(line[i], 5) - 0.5) * 0.16","(noise(line[i], 5) - 0.5) * 0.22"))
