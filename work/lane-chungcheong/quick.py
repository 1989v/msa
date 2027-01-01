"""python quick.py module:func out.jpg [lite] name=ex,ey,ez,tx,ty,tz[,fov] ... : a maker drawn flat-shaded without a bake. Painter's order, palette colours"""
import sys,re,json,importlib,numpy as np,cv2
sys.path.insert(0,'.'); from parts import MATS
P=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); P=P[P.index('COLOUR'):]; COL=np.array([(lambda m:[int(v) for v in m[1].split(',')] if m else [200,0,200])(re.search(r'\b'+n+r': \[([\d, ]+)\]',P)) for n in MATS],float)
def tris(S):
    V,C,R=[],[],[]
    def put(m,T=None):
        vv=m.v if isinstance(m.v,list) else [m.v]; v=np.concatenate([np.asarray(a,float).reshape(-1,3) for a in vv]); v=v if T is None else v@T[:3,:3].T+T[:3,3]
        for i,f in enumerate(m.f):
            for k in range(1,len(f)-1): V.append(v[[f[0],f[k],f[k+1]]]); C.append(mi(m,i)); R.append(rn(m,i))
    def mi(m,i): return int(m.mat[i])
    def rn(m,i):
        a=m.rnd
        try: return float(a[i])
        except Exception: return .5
    for q in S.m.values(): put(q)
    for k,T_ in S.inst.items(): k in S.lib and [put(S.lib[k][1],T) for A_ in T_ for T in np.asarray(A_).reshape(-1,4,4)]
    return np.array(V),np.array(C),np.array(R)
if __name__=='__main__':
    mod,fn=sys.argv[1].split(':'); out=sys.argv[2]; a=sys.argv[3:]; lite='lite' in a; a=[x for x in a if x!='lite']; r=eval(f'importlib.import_module("{mod}").{fn}'); r=r() if callable(r) else r; S=r[0 if lite else 1]; V,C,R=tris(S); print(len(V),'tris'); ims=[]
    for s in a:
        n,q=s.split('=',1); q=[float(x) for x in q.split(',')]; e,t=np.array(q[:3]),np.array(q[3:6]); fov=q[6] if len(q)>6 else 45; W,H_=[int(x) for x in __import__('os').environ.get('QWH','1200,900').split(',')]; f=H_/2/np.tan(np.radians(fov/2)); z=(t-e)/np.linalg.norm(t-e); x=np.cross(z,(0,0,1)); x/=np.linalg.norm(x); y=np.cross(x,z); c=(V-e)@np.stack([x,y,z],1); ok=(c[...,2]>.3).all(1); c,cc=c[ok],C[ok]; rr=R[ok]
        N=np.cross(V[ok][:,1]-V[ok][:,0],V[ok][:,2]-V[ok][:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N*=np.where(((V[ok].mean(1)-e)*N).sum(1)>0,-1,1)[:,None]; L=np.array([.5,-.45,.74]); sh=.45+.25*N[:,2].clip(0)+.5*(N@L).clip(0); col=np.clip(COL[cc]*(sh*(.85+.3*rr))[:,None],0,255)
        p=np.stack([W/2+c[...,0]/c[...,2]*f,H_/2-c[...,1]/c[...,2]*f],-1); im=np.full((H_,W,3),(214,190,160),np.uint8); im[H_*2//3:]=(90,120,96)
        for k in np.argsort(-c[...,2].mean(1)): cv2.fillConvexPoly(im,np.round(p[k]*8).clip(-1e6,1e6).astype(np.int32),col[k][::-1].tolist(),cv2.LINE_AA,3)
        cv2.putText(im,n,(10,30),0,.9,(0,0,0),2); ims.append(im)
    k=2 if len(ims)>1 else 1; ims+= [np.zeros_like(ims[0])]*((-len(ims))%k); cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+k]) for i in range(0,len(ims),k)]),[1,88])
