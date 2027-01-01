# cameras and heights of the main building from corners read by eye. plan units (1 = one pixel of the published plan); up is z
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
P=dict(B1=(108,440,'F'),B2=(108,394,'F'),b1=(108,440,'b'),b2=(108,394,'b'),T=(531,440,'T'),J=(489,394,'J'),A=(531,394,'A'),E1=(251,251,'E'),E2=(251,283,'E'),e1=(251,251,'e'),e2=(251,283,'e'),N=(509,415,'T'))
V=dict(a070=dict(size=(1024,576),p=dict(B2=(597,205),B1=(739,202),b1=(724,455),b2=(585,470),J=(360,187),E1=(88,276),E2=(181,272)),c=(-250,330,60),t=(300,350,0)),
 a346=dict(size=(1400,834),p=dict(T=(250,553),J=(475,535),B2=(875,276),B1=(797,271),E2=(1037,419),E1=(1115,428)),c=(750,250,120),t=(300,350,0)),
 a095=dict(size=(640,987),p=dict(B2=(459,708),B1=(539,695),b2=(449,840),b1=(525,824),J=(259,505),T=(295,487),E2=(184,677),E1=(131,685),e2=(185,733),e1=(133,750)),c=(-150,250,200),t=(350,370,0)),
 top=dict(size=(1920,1028),p=dict(B1=(1675,384),B2=(1675,459),T=(967,384),A=(969,459),J=(1026,458),N=(1002,424),E2=(1421,644),E1=(1421,696)),c=(430,370,600),t=(430,369,0)))
Zn=['F','b','T','J','A','E','e']; z0=np.array([50,-30,35,40,35,25,-10.])
W=lambda u,v,z:np.array([u,-v,z],float)   # plan up = +y
def look(c,t,up=(0,0,1)):
    c,t=W(*c),W(*t); f=t-c; f/=np.linalg.norm(f); r=np.cross(f,up); 
    if np.linalg.norm(r)<.02: r=np.array([-1.,0,0])
    r/=np.linalg.norm(r); d=np.cross(f,r); return np.stack([r,d,f]),c
x=list(z0)
for k,v in V.items(): M,c=look(v['c'],v['t']); x+=[np.log(v['size'][0]*.75 if k!='a095' else 900),*c,*R.from_matrix(M).as_rotvec()]
def res(x,full=False):
    z=dict(zip(Zn,x[:7])); out=[]; i=7; pr={}
    for k,v in V.items():
        f=np.exp(x[i]); c=x[i+1:i+4]; M=R.from_rotvec(x[i+4:i+7]).as_matrix(); i+=7; w=1000/max(v['size'])
        for n,q in v['p'].items():
            a=P[n]; X=M@(W(a[0],a[1],z[a[2]])-c); d=max(X[2],1); p=(f*X[0]/d+v['size'][0]/2,f*X[1]/d+v['size'][1]/2); out+=[(p[0]-q[0])*w,(p[1]-q[1])*w]; pr[k,n]=np.round([p[0]-q[0],p[1]-q[1]],1)
    out+=[(z['T']-z['A'])*.3]
    return pr if full else np.array(out)
best=None
for it in range(40):
    r=np.random.default_rng(it); y=np.array(x); y[7:]+=r.normal(0,1,len(y)-7)*np.tile([.2,40,40,40,.1,.1,.1],4)*(it>0)
    s=least_squares(res,y,loss='soft_l1',max_nfev=600)
    if best is None or s.cost<best.cost: best=s; print(it,round(s.cost,1))
x=best.x; print(dict(zip(Zn,x[:7].round(1)))); i=7
for k in V: print(k,'f',round(np.exp(x[i])),'cam',(x[i+1:i+4]*[1,-1,1]).round(0)); i+=7
for k,v in res(x,True).items(): print(k,v)
np.save('solve.npy',x)
