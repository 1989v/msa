import numpy as np
from scipy.optimize import least_squares as LS
def pr(k,X):
    x,y,z,f,yaw,pit,rol=k; X=np.atleast_2d(np.asarray(X,float))-[x,y,z]; c,s=np.cos(yaw),np.sin(yaw); fw=np.array([c*np.cos(pit),s*np.cos(pit),np.sin(pit)]); r=np.array([s,-c,0]); u=np.cross(r,fw); r2=r*np.cos(rol)+u*np.sin(rol); u2=-r*np.sin(rol)+u*np.cos(rol); d=X@fw; return np.c_[640+f*(X@r2)/d,480-f*(X@u2)/d]
p1=lambda x,y:(40+x/2.5,610+y/2.5); p2=lambda x,y:(500+x/2.8,610+y/2.8); p9=lambda x,y:(400+x/9,720+y/9)
O=[('spire',(76.7,4.2,91.75),p1(873,30)),('base',(67,1,-1.25),p1(858,578)),('memS0',(136.8,15.6,0),p9(163,565)),('memS1',(136.8,15.6,13.4),p9(163,350)),('ridgeN',(3.4,87.7,24.6),p1(95,553)),('ridgeS',(3.4,-73.7,24.6),p1(1225,648)),('dccNW',(135,-73,22),p2(285,355)),('dccSW',(135,-224,22),p2(1140,425)),('sailtip',(127,3.7,28.3),p9(272,140)),('wing',(119.5,52,26.4),p1(735,318))]
A=np.array([o[1] for o in O],float); B=np.array([o[2] for o in O]); R=lambda k:(pr(k,A)-B).ravel()
best=min((LS(R,[x,y,z,900,yaw,-.2,0],x_scale=[50,50,20,200,.1,.1,.02],loss='soft_l1') for x in(-380,-300) for y in(-150,-250) for z in(100,170) for yaw in(.2,.5)),key=lambda r:r.cost); k9=best.x
if __name__=='__main__': print(k9.round(3),best.cost); [print(o[0],(pr(k9,o[1])-o[2]).round(1)) for o in O]
