"""depth2.py <site> <x,y> … : depth.py 와 같되 가까이 보는 모델(near)과 먼 모델(far)의 윗면까지 함께 잰다. 사이트 좌표"""
import sys,pickle,os,numpy as np
W=os.environ['DIORAMA_WORK']; D=pickle.load(open(f"{W}/{sys.argv[1]}/site.pkl",'rb')); M=D['mats']
P=[tuple(map(float,a.split(','))) for a in sys.argv[2:]]; R={p:[] for p in P}
def hit(mesh,x,y,tag,dz,p):
    for k,g in mesh.items():
        v=np.asarray(g['p'],float).reshape(-1,3,3); a,b,c=v[:,0],v[:,1],v[:,2]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); d=np.where(np.abs(d)<1e-9,np.nan,d)
        u=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/d; w=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/d
        for i in np.flatnonzero((u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)): R[p].append((round(float((a+u[i]*(b-a)+w[i]*(c-a))[i,2])+dz,3),tag,k,M[int(g['m'][i*3])]))
for p in P: hit(D['o']['mesh'],*p,'base',0.,p)
for n in D['nodes']:
    f=f"{W}/near/{n['id']}.pkl"; q=pickle.load(open(f,'rb')) if n['near'] and os.path.exists(f) else None; c=n['c']
    for p in P:
        dx,dy=p[0]-c[0],p[1]-c[1]; ca,sa=np.cos(-n['a']),np.sin(-n['a'])
        for tag,o in(('near',q),('far',n['far'])):
            if o: hit(o['mesh'],dx*ca-dy*sa,dx*sa+dy*ca,tag+' '+n['id'],c[2],p)
for p in P: print(p,*sorted(set(R[p]),reverse=True)[:14],sep='\n   ')
