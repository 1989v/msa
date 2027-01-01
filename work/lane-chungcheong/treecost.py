"""treecost.py <site> : 첫 화면에서 나무가 덮는 면적(화면 몇 장 분)을 종류와 거리로 나눠 적는다"""
import sys,pickle,os,json,numpy as np
D=pickle.load(open(f"{os.environ['DIORAMA_WORK']}/{sys.argv[1]}/site.pkl",'rb')); v=D['view']; print({k:(np.round(x,1).tolist() if not isinstance(x,(str,dict)) else x) for k,x in v.items()} if isinstance(v,dict) else v)
t=json.load(open('../../src/pages/place/tour3d/diorama/trees.json')); SP=dict(tree0=('zelkova',9.5),tree1=('pagoda',11),tree2=('plum',6.8),tree3=('pine',12),tree5=('zelkova',9.5))
e,g=np.array((v['eye'],v['target']) if isinstance(v,dict) else (v[:3],v[3:6]),float); f=(g-e)/np.linalg.norm(g-e); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); F=float(sys.argv[2]) if len(sys.argv)>2 else 45.; k=1/np.tan(np.radians(F/2)); asp=1500/900; tot=0
B=[0,40,80,120,160,220,300,420,600,900,1500,5000]; S_=np.zeros((len(SP),len(B)-1)); N=S_.copy().astype(int)
for a,(nm,(sp,h)) in enumerate(SP.items()):
    M=D['o']['inst'].get(nm)
    if M is None: continue
    s=np.linalg.norm(M[:,:3,2],axis=1); p=M[:,:3,3]+np.c_[0*s,0*s,h*s/2]-e; z=p@f; x=(p@r)/np.maximum(z,.1)*k/asp; y=(p@u)/np.maximum(z,.1)*k; R=t[sp]['r']*h*s/np.maximum(z,.1)*k; q=(z>1)&(np.abs(x)<1+R/asp)&(np.abs(y)<1+R); A=(np.minimum(x+R/asp,1)-np.maximum(x-R/asp,-1)).clip(0)*(np.minimum(y+R,1)-np.maximum(y-R,-1)).clip(0)/4; d=np.linalg.norm(p,axis=1)
    for i in range(len(B)-1): m=q&(d>=B[i])&(d<B[i+1]); S_[a,i]=A[m].sum(); N[a,i]=m.sum()
print('거리   ',*[f'{b:>6}' for b in B[1:]]); [print(nm,*[f'{x:6.2f}' for x in S_[a]],' | ',*[f'{n:5d}' for n in N[a]]) for a,nm in enumerate(SP)]; print('합',S_.sum().round(1),'화면 ·',*S_.sum(0).round(1))
