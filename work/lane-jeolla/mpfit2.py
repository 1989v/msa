import numpy as np
from scipy.optimize import least_squares
def proj(f,D,p,v0,X,Y,Z,hc):
    c,s=np.cos(p),np.sin(p); d=(D+Y)*c+(Z-hc)*s; return f*X/d, v0-f*((Z-hc)*c-(D+Y)*s)/d
def r(q,hc,P,slope,out=False):
    f,D,p,H,v0=q; a=proj(f,D,p,v0,12.05,0,0,hc); b=proj(f,D,p,v0,12.05,0,H,hc); c_=proj(f,D,p,v0,3.05,-P,-slope,hc)
    e=[a[0]-420,b[0]-375,a[1]-487,b[1]-163,c_[0]-158,c_[1]-545]; return e
for hc in(1.5,1.7):
  for P in(5.2,5.6):
    for sl in(0,.25,.5):
        s=least_squares(r,[500,15,.2,9.5,319],args=(hc,P,sl),x_scale=[100,5,.1,3,50]); f,D,p,H,v0=s.x; print(hc,P,sl,'f %.0f D %.1f pitch %.1f H %.2f v0 %.0f'%(f,D,np.degrees(p),H,v0),'max resid %.1f'%np.abs(s.fun).max())
