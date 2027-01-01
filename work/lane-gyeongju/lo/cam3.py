"""solve the high south-west picture from the points the other three already fixed"""
from meas import *
from scipy.optimize import least_squares
WH["d3"]=(5200,3485); c=lambda u,v:(1866+u/2,1422+v/2)
Q=dict(top=c(957,88),east=c(1103,230),west=c(855,362),look=c(729,478),grif=c(1162,668),tall=c(1240,752),octa=c(1283,932),lant=c(1415,888),bwi=c(168,585),bei=c(462,560),bwo=c(17,308),beo=c(298,288),A=(2066,1147),B=(1703,1150),C=(1255,1144),D=(810,1140),E=(370,1134))
if __name__=='__main__':
    K_=[k for k in Q if k in PT]; X=np.array([PT[k] for k in K_]); Y=np.array([Q[k] for k in K_]); best=None
    for x in(60,200,320):
        for yaw in(70,85,100):
            for f in(4000,6000):
                r=least_squares(lambda p:np.r_[((proj(np.r_[p[:7],0,0],X,WH['d3'])-Y)/3).ravel()],[x,-650,130,yaw,-12,0,f],x_scale=[50,50,30,5,3,1,800],loss='soft_l1')
                if best is None or r.cost<best.cost: best=r
    p=best.x; e=proj(np.r_[p,0,0],X,WH['d3'])-Y; print(best.cost,p.round(2)); [print(k,a.round(1)) for k,a in zip(K_,e)]
    D['c']['d3']=[*p,0,0]; json.dump(D,open(J,'w'))
