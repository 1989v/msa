"""depth.py <site> <x,y> … : 한 점에서 base 의 재질별 면 높이를 삼각형 교차로 잰다 (높은 것부터)"""
import sys,pickle,os,numpy as np
D=pickle.load(open(f"{os.environ['DIORAMA_WORK']}/{sys.argv[1]}/site.pkl",'rb')); o=D['o']; M=D['mats']
if len(sys.argv)==2: print({k:{a:(b.shape,b.dtype) for a,b in v.items() if hasattr(b,'shape')} for k,v in o['mesh'].items()}); sys.exit()
def hits(x,y):
    out=[]
    for k,g in o['mesh'].items():
        v=np.asarray(g[PV],float).reshape(-1,3,3); a,b,c=v[:,0],v[:,1],v[:,2]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); d=np.where(np.abs(d)<1e-9,np.nan,d)
        u=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/d; w=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/d; m=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)
        mt=np.asarray(g['m']).reshape(-1)
        for i in np.flatnonzero(m): out.append((round(float((a+u[i]*(b-a)+w[i]*(c-a))[i,2]),3),k,M[int(mt[i*3] if len(mt)==len(v)*3 else mt[i])]))
    return sorted(out,reverse=True)
PV=next(a for a in('pos','v','p') if a in next(iter(o['mesh'].values())))
for a in sys.argv[2:]: x,y=map(float,a.split(',')); print(a,hits(x,y)[:6])
