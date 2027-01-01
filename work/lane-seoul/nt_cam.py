# camera of the aerial photograph (B005, 3840x2547) with the levels round the tower; y north, z site
import numpy as np
from scipy.optimize import least_squares
W,H=3840,2547
Zn=['terrace','deck','canopy','mast','palgak','beacon','roof','base']; Z0=[6,10,8,1,16,6,14,3]; Zs=[2,4,5,2.5,2.5,2.5,5,4]
PT=[((69.2,106.3),'terrace',(2131,2250),4),((68.1,101.5),'terrace',(2113,2217),5),((29.4,111.0),'terrace',(2345,2123),8),
 ((-6.1,15.4),'deck',(2107,1668),4),((10.6,22.6),'deck',(2090,1715),4),((2.8,50.1),'deck',(2195,1783),5),
 ((61.4,1.2),'canopy',(1818,1775),6),((-27.8,-.3),'mast',(2163,1640),5),((-48.3,22.6),'mast',(2298,1648),6),((-19.9,67.3),'palgak',(2371,1763),4),
 ((-22.4,112.4),'beacon',(2567,1950),6),((-37.9,114.6),'beacon',(2627,1905),7)]
def rot(y,t,r):
    F=np.array([np.sin(y)*np.cos(t),np.cos(y)*np.cos(t),np.sin(t)]); R=np.array([np.cos(y),-np.sin(y),0]); U=np.cross(R,F); return F,R*np.cos(r)+U*np.sin(r),-R*np.sin(r)+U*np.cos(r)
def proj(c,P):
    F,R,U=rot(*c[3:6]); d=np.atleast_2d(np.asarray(P,float))-c[:3]; z=d@F; f=np.exp(c[6]); return np.c_[W/2+f*(d@R)/z,H/2-f*(d@U)/z]
def cost(p):
    c=p[:7]; z=dict(zip(Zn,p[7:7+len(Zn)])); cx,cy=p[-2:]; e=[]
    for (x,y),k,q,s in PT: e+=list((proj(c,(x,y,z[k]))[0]-q)/s)
    e+=list((proj(c,(cx,cy,220.3))[0]-(2032,692))/4); e+=[(c[6]-np.log(1757))/.02]; e+=list((proj(c,(cx,cy,z['roof']))[0]-(1997,1720))/5)
    hz=H/2+np.exp(c[6])*np.tan(c[4]); e+=[(hz-60)/40,c[5]/.03]; e+=[(z[k]-a)/b for k,a,b in zip(Zn,Z0,Zs)]; e+=[(cx-31)/6,(cy-22)/6]; return np.array(e)
best=None
for yaw in np.radians([190,205,220,235,250]):
    for dist in(400,700,1100):
        for f in(1760,):
            x0=[20-np.sin(yaw)*dist,40-np.cos(yaw)*dist,dist*.5,yaw,-.45,0,np.log(f),*Z0,31,22]
            r=least_squares(cost,x0,loss='soft_l1',max_nfev=400)
            if best is None or r.cost<best.cost: best=r
p=best.x; C=p[:7]; Zv=dict(zip(Zn,p[7:7+len(Zn)])); T=p[-2:]
if __name__=='__main__':
    print('cost',best.cost,'eye',C[:3].round(1),'yaw',np.degrees(C[3]).round(1),'pitch',np.degrees(C[4]).round(1),'roll',np.degrees(C[5]).round(2),'f',np.exp(C[6]).round()); print({k:round(v,2) for k,v in Zv.items()},'tower',T.round(2))
    for (x,y),k,q,s in PT: print(k,(x,y),q,(proj(C,(x,y,Zv[k]))[0]-q).round(1))
    for n,q in dict(t1=(-13.7,79,6.5),t2=(-12.4,82.8,6.5),t3=(-13.6,85.4,6.5),t4=(-9.4,89.2,6.5),t5=(10.2,95.7,6.5),t6=(24.7,109.8,6.5),t7=(29.4,111,6.5),t8=(69.2,106.3,6.5),NE=(41.7,60.4,6.5),N=(6.6,51.1,Zv['deck']),sw=(3,-14.8,Zv['deck']),e=(65.7,6.9,0),e2=(107.6,18.8,-6),cab=(-38.9,147.2,0),cab2=(-30.7,130.6,0)).items(): print(n,q,proj(C,q)[0].round())
    np.save(__file__.replace('.py','.npy'),p)
