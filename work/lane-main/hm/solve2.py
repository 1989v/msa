import sys,numpy as np; sys.path.insert(0,sys.argv[1]); from pose import proj,ljob
from scipy.optimize import least_squares
B=[((56.9,74.2),1,(908,43)),((56.9,74.2),0,(908,408)),((62.,80.5),1,(1118,33)),((62.,80.5),0,(1118,405)),((75.6,81.2),0,(1592,360))]
M=[((-3.2,63.8+y,14.5),q) for y,q in((-12,(80,252)),(-6,(195,262)),(0,(305,272)),(6,(412,284)))]
G=[((79.1-6.1,53.35+6.5),(937,1)),((79.1+6.1,53.35+6.5),(1690,1))]
def f(q,full=False):
    p=q[:6]; h,lo=q[6:8]; P=[(*b,h if t else lo) for b,t,_ in B]+[a for a,_ in M]; Q=[c for *_,c in B]+[c for _,c in M]; r=proj([*p[:4],0.,p[4]],np.array(P,float),1800,2*p[5])-np.array(Q,float)
    g=proj([*p[:4],0.,p[4]],np.array([(*a,0.) for a,_ in G],float),1800,2*p[5])[:,0]-np.array([c[0] for _,c in G]); return (r,g) if full else np.r_[r.ravel(),g*.5,(q[2]+1.05)*60]
best=None
for s in((91,46),(83,54),(85,44),(95,40)):
    for k in(900,1300,1700):
        r=least_squares(f,[*s,1.,np.arctan2(75-s[1],55-s[0]),k,470,17,4.2],loss='soft_l1',f_scale=8,max_nfev=900)
        if best is None or r.cost<best.cost: best=r
q=best.x; r,g=f(q,True); print('eye',np.round(q[:3],2),'f',round(q[4]),'hor',round(q[5]),'h,lo',np.round(q[6:],2)); print(np.round(r).tolist(),np.round(g)); print(ljob('m21',q[:6],(1800,1180),'1:12.5'))
