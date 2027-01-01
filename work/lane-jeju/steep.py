import pickle,sys,os,numpy as np,place
D=pickle.load(open(f'{place.WORK}/tour-127336/site.pkl','rb')); 
for g in('ground','mount'):
    p=np.asarray(D['o']['mesh'][g]['p']); t=p.reshape(-1,3,3) if p.ndim==2 else p; print(g,p.shape)
    h=np.ptp(t[:,:,2],1); c=t.mean(1); w=np.nonzero((h>9)&(np.abs(c[:,:2]).max(1)<560))[0]; w=w[np.argsort(-h[w])]
    seen=[]
    for i in w:
        if all(np.hypot(*(c[i,:2]-q))>25 for q in seen): seen.append(c[i,:2]); print(np.round(c[i]),'dz',round(float(h[i]),1),'size',np.round(np.ptp(t[i][:,:2],0),1))
        if len(seen)>28: break
