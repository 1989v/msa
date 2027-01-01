import numpy as np
from scipy.optimize import least_squares
P={'A':((-1297,-243),814),'C':((-1357,-337),760),'B':((-1401,-209),855),'Wl':((-540,-388),582),'Wr':((-540,-292),688),'744a':((600.5,87.9),1582),'744b':((625.6,87.0),1629),'744c':((635.9,155.7),1897),'743a':((518.5,91.2),1456),'743b':((544.1,90.7),1484),'ring':((661,93.7),1807)}
def pr(p,q): x,y,yaw,f,cx=p; d=np.asarray(q,float)-[x,y]; a=np.radians(yaw); F=np.array([np.cos(a),np.sin(a)]); R=np.array([np.sin(a),-np.cos(a)]); return cx+f*(d@R)/(d@F)
for drop in((),('ring',),('744c',),('Wl','Wr'),('744c','ring'),('A','B','C')):
    K=[k for k in P if k not in drop]; best=None
    for x0 in(680,740,820,900):
        for y0 in(-60,0,50):
            r=least_squares(lambda p:[*(pr(p,P[k][0])-P[k][1] for k in K),(p[4]-960)/40],[x0,y0,185,1300,960],x_scale=[30,30,3,200,50],loss='soft_l1',f_scale=6)
            if best is None or r.cost<best.cost: best=r
    print(drop,best.x.round(1),round(best.cost,1),{k:round(float(pr(best.x,P[k][0])-P[k][1]),1) for k in P})
