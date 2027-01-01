"""cast.py x,y ...: what a pixel of the opening view meets, nearest first, from the baked buffers"""
import json,sys,numpy as np; sys.path.insert(0,__import__('os').environ['S']+'/gw'); from lie import H,mesh
e,t=np.array(H['view'][:3],float),np.array(H['view'][3:6],float); f=(t-e)/np.linalg.norm(t-e); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); k=np.tan(np.radians(22.5))
N=sorted({m['name'] for m in H['meshes'] if m.get('node') is None})
for a in sys.argv[1:]:
    x,y=map(float,a.split(',')); d=f+r*((x+.5)/750-1)*k*1500/900-u*((y+.5)/450-1)*k; d/=np.linalg.norm(d); o=[]
    for n in N:
        try: L=mesh(n)
        except Exception as q: continue
        for X,I,M in L:
            A,B,C=X[I[:,0]],X[I[:,1]],X[I[:,2]]; p=np.cross(d,C-A); D=(p*(B-A)).sum(1); ok=np.abs(D)>1e-12; D=np.where(ok,D,1); s=e-A; U=(s*p).sum(1)/D; q=np.cross(s,B-A); V=(q@d)/D; T=(q*(C-A)).sum(1)/D; h=np.nonzero(ok&(U>=0)&(V>=0)&(U+V<=1)&(T>0))[0]
            o+=[(round(float(T[i]),1),n,'front' if D[i]>0 else 'back',int(M[I[i,0]]),tuple((e+d*T[i]).round(2).tolist()),X[I[i]].round(1).tolist()) for i in h]
    print(a); [print('  ',*q) for q in sorted(o,key=lambda q:q[0])[:6]]
