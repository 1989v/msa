# camera of D052 (683x1024, looking up) in the vertical plane through the tower axis
import numpy as np
from scipy.optimize import least_squares
H=1024
def prj(c,r,z,a=0.):  # ring point at angle a from the nearest meridian -> x offset, y
    d,ze,t,lf,y0=c; f=np.exp(lf); X=r*np.sin(a); D=d-r*np.cos(a); h=z-ze; w=D*np.cos(t)+h*np.sin(t); v=-D*np.sin(t)+h*np.cos(t); return f*X/w,H/2+y0-f*v/w
def wid(c,r,z): a=np.linspace(0,np.pi,181); return 2*np.max(prj(c,r,z,a)[0])
fit=[('n',11.96,102.9,702),('f',12.3,102.9,990),('w',12.3,102.9,432),('n',11.94,114.7,572),('w',10.35,124.2,321),('n',10.35,124.2,497),('w',4.1,92,154),('n',0.,220.1,17),('n',3.4,159.3,301),('f',3.4,159.3,352),('w',3.4,159.3,87),('n',2.75,178.2,197),('f',2.75,178.2,238),('w',2.75,178.2,68)]
def cost(p): return np.array([((prj(p,r,z,0)[1] if k=='n' else prj(p,r,z,np.pi)[1] if k=='f' else wid(p,r,z))-v)/3 for k,r,z,v in fit]+[p[4]/30])
b=min((least_squares(cost,[d,5.,t,np.log(f),0],loss='soft_l1') for d in(60,100,150) for t in(.6,.9) for f in(1000,1800)),key=lambda r:r.cost); c=b.x
if __name__=='__main__':
    print('cost',round(b.cost,2),'dist',c[0].round(1),'eye z',c[1].round(1),'pitch',np.degrees(c[2]).round(1),'f',np.exp(c[3]).round()); [print(k,r,z,v,round(float(v+3*e),1)) for (k,r,z,v),e in zip(fit,cost(c))]
