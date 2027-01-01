import numpy as np; import solve; from solve import *
a=np.array([30.3,23.2]); u=a/np.linalg.norm(a); n=np.array([u[1],-u[0]]); c=np.array([24.6,-20.4]); L=38.2/2
pt=lambda b,d: c+u*b+n*d
hw=4.5; sw,se=pt(-L,hw),pt(L,hw); rw,re=pt(-L,0),pt(L,0)
o=lambda x,y,z:(('ox',1,x),('oy',1,y),z)
P=[(53.5,860,(*sw,0)),(75,651,(*sw,'eave')),(911,858.5,(*se,0)),(909,674,(*se,'eave')),(111,605,(*rw,'ridge')),(877.5,632,(*re,'ridge')),
     (1577.7,844.6,o(69,-.8,0)),(1800.7,842.4,o(84.5,12,0)),(1255,844,o(50.3,21.6,0)),(1451,845.6,o(63.1,6.1,0)),(1362.7,843,o(56.1,14.7,0)),(1150,844,(46.5,21.0,0)),(1150,687.5,(46.5,21.0,'ce'))]
st=[[x,y,2,np.arctan2(-5-y,40-x),.0,0,f] for x in(45,70,95) for y in(-60,-85,-110) for f in(.7,1.)]
s,(p,h,e)=best(P,1920,1080,['eave','ridge','ce','ox','oy'],[8,10,8,0,0],st); print(s,np.round(p[:7],3),h); print(e.tolist())
