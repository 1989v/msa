import pickle,sys,os,numpy as np,place
D=pickle.load(open(f'{place.WORK}/tour-127336/site.pkl','rb')); N=[n for n in D['nodes'] if n['id']=='udo-cliff' or n['name']=='우도봉 절벽'][0]; print([k for k in N], N['c'])
far=N.get('far') or N; m=far['mesh'] if isinstance(far,dict) else far.mesh
p0=np.array([float(v) for v in sys.argv[1].split(',')]); dr=np.array([float(v) for v in sys.argv[2].split(',')]); dr/=np.linalg.norm(dr); q=np.array([-dr[1],dr[0]]); M=D['mats']
def show(nm,t,mt):
    s=((t[:,:,:2]-p0)@q); w=np.nonzero((s.min(1)<0)&(s.max(1)>0))[0]; out=[]
    for i in w:
        pts=[]
        for a,b in((0,1),(1,2),(2,0)):
            if s[i,a]*s[i,b]<0: f=s[i,a]/(s[i,a]-s[i,b]); P=t[i,a]+f*(t[i,b]-t[i,a]); pts.append(((P[:2]-p0)@dr,P[2]))
        if len(pts)==2 and max(abs(pts[0][0]),abs(pts[1][0]))<45: pts.sort(); out.append((pts,mt[i]))
    out.sort(key=lambda o:o[0][0][0]); print('==',nm); [print(f'{a[0]:6.1f} {a[1]:6.1f} -> {b[0]:6.1f} {b[1]:6.1f}',M[int(k)] if np.ndim(k)==0 else k) for (a,b),k in out]
def tri(g): p=np.asarray(g['p'],float); mt=np.asarray(g['m']); t=p.reshape(-1,3,3); return t,(mt.reshape(-1,3)[:,0] if len(mt)==len(p) else mt)
for k,g in m.items(): t,mt=tri(g); show('cliff',t+np.r_[N['c'][:2],0 if len(N['c'])<3 else 0],mt)
t,mt=tri(D['o']['mesh']['ground']); show('ground',t,mt)
