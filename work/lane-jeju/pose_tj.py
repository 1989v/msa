import numpy as np
from scipy.optimize import least_squares
# B4: plan position -> pixel column; (x,y,height,row) for tall things
W,H=1920,1440
P=[((237,34),1030),((250,27),1103),((280,25),1300),((270,35),1228),((292,26),1380),((306,44),1482),((225,-4),988)]
def col(p,q): cx,cy,h,f=q; a=np.arctan2(p[0]-cx,p[1]-cy)-h; return W/2+f*np.tan(a)
best=None
for cx in range(100,420,40):
    for cy in(-300,-220,-150,-100):
        for f in(1387,):
            r=least_squares(lambda q:[col(p,(*q,f))-c for p,c in P],[cx,cy,0.],loss='soft_l1',f_scale=8)
            if best is None or r.cost<best[0]: best=(r.cost,r.x,f)
print(best); q=(*best[1],best[2])
for p,c in P: print(p,c,round(col(p,q)),'dist',round(np.hypot(p[0]-q[0],p[1]-q[1])))
for f in(1200,1300,1387,1500,1700):
    r=least_squares(lambda v:[col(p,(*v,f))-c for p,c in P],best[1],loss='soft_l1',f_scale=8); d=np.hypot(270-r.x[0],35-r.x[1])*np.cos(np.arctan2(270-r.x[0],35-r.x[1])-r.x[2]); print(f,r.cost.round(1),r.x.round(2),'tower top above eye',round((1163-712)/f*d,1))
