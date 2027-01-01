import numpy as np
from scipy.optimize import least_squares
# b1.jpg 960x638: image points of known half widths on the facade plane (12.05 m), centre x 485
v0=319.
def proj(f,D,p,X,Y,Z,hc=1.6):
    c,s=np.cos(p),np.sin(p); d=(D+Y)*c+(Z-hc)*s; return f*X/d, v0-f*((Z-hc)*c-(D+Y)*s)/d
for f in (347.,360.,470.,557.,700.):
    def r(q):
        D,p,H=q; u0,b=proj(f,D,p,12.05,0,0); u1,t=proj(f,D,p,12.05,0,H); return [u0-420,u1-375,b-487,t-163]
    s=least_squares(r,[f*12/420,.1,9]); D,p,H=s.x; print(f,'D %.2f pitch %.1f wall top %.2f'%(D,np.degrees(p),H),'resid',np.round(s.fun,1))
