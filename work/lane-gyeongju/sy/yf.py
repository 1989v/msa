import numpy as np; from px import *; from scipy.optimize import least_squares
Q=[((4.73,0,6.7),(1047,510)),((7.1,4.2,4.9),(1030,692)),((7.1,-4.2,4.9),(905,598)),((6.35,3.35,.6),(1052,795)),((6.35,-3.35,1.6),(958,680)),((5.6,2.7,.75),(1027,760)),((3.37,2.7,.75),(1188,775)),((-5.6,2.7,0.1),(1555,770)),((5.085,1.6,5.4),(1085,612)),((-1.1,2.7,.1),(1385,780)),((6.35,-3.35,.6),(960,712))]
A=np.array([a for a,_ in Q]); q=np.array([b for _,b in Q],float); Z=37.2
def W(h,A): a=np.radians(h[0]); c,s=np.cos(a),np.sin(a); x,y=A[:,0]*h[3],A[:,1]*h[4]; return np.c_[h[1]+c*x-s*y,h[2]+s*x+c*y,Z+A[:,2]*h[5]]
def res(p):
    C=cam(p[:6],1900,1267); h=p[6:]; r=(proj(C,np.r_[W(h,A),[(-94,-396,36.5)]])-np.r_[q,[(1300,305)]]).ravel()/6.; return np.r_[r,(p[5]-F0)/8.,(h-[16,158.7,416.3,1,1,1])/[4,1.5,1.5,.15,.15,.06]]
import sys
F0=float(sys.argv[1]) if len(sys.argv)>1 else 1267.
best=None
for f in(F0,):
    for y in(440,450):
        r=least_squares(res,[166,y,49,np.radians(268),.3,f,16,158.7,416.3,1,1,1],loss='soft_l1')
        if best is None or r.cost<best.cost: best=r
p=best.x
if __name__=='__main__': print('cam',np.round(p[:3],1),np.degrees(p[3:5]).round(1),round(p[5]),'house',np.round(p[6:],2)); print(np.round(proj(cam(p[:6],1900,1267),np.r_[W(p[6:],A),[(-94,-396,36.5)]])-np.r_[q,[(1300,305)]]).tolist())
