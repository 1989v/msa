import numpy as np
from scipy.optimize import least_squares
fx=[(617,205),(908,262),(1205,312),(1433,350),(1615,383),(1728,403)]; sx=[(450,285),(335,345),(243,397),(172,437)]
F=np.array(fx+sx,float)/2+[520,330]
from scipy.spatial.transform import Rotation as Ro
def model(p):
    a,b=p[0],p[1]; w=np.cumsum([0,.714,1,1,1,.714]); d=np.cumsum([a,b,b,a])
    P=np.array([(x,0,0) for x in w]+[(0,q,0) for q in d]); R=Ro.from_rotvec(p[2:5]).as_matrix(); X=P@R.T+p[5:8]; f=p[8]*1000; return np.stack([960+f*X[:,0]/X[:,2],320+p[9]*100+f*X[:,1]/X[:,2]],1)
for f0 in (1.,1.6,2.5):
  for ang in (.6,.9,1.2):
    Rb=np.array([[np.cos(ang),-np.sin(ang),0],[0,0,-1],[np.sin(ang),np.cos(ang),0]]) # x right, z up -> cam
    R0=Ro.from_matrix(Rb).as_rotvec()
    r=least_squares(lambda p:np.r_[(model(p)-F).ravel(),(p[9]-0)*.5],[.75,.95,*R0,-.8,-1,6,f0,0],x_scale=[.2,.2,.2,.2,.2,1,1,3,.5,1],max_nfev=4000)
    print(round(r.cost,2),r.x[:2].round(3),'depth/width',round(2*(r.x[0]+r.x[1])/4.428,3),'f',r.x[8].round(2),r.x[9].round(2))
