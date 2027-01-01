import numpy as np; from solve import *
# 9옥사: centre line and direction from the map
a=np.array([(37.3-7.0)/1,( -5.8+29.0)/1]); u=a/np.linalg.norm(a); n=np.array([u[1],-u[0]]); c=np.array([24.6,-20.4]); L=38.2/2
def pt(b,d): return c+u*b+n*d
for hw in(3.9,4.5):
    sw,se=pt(-L,hw),pt(L,hw); rw,re=pt(-L,0),pt(L,0)
    P=[(53.5,860,(*sw,0)),(75,651,(*sw,'eave')),(911,858.5,(*se,0)),(909,674,(*se,'eave')),(111,605,(*rw,'ridge'),.5),(877.5,632,(*re,'ridge'),.5),
     (1577.7,844.6,(69,-.8,0)),(1800.7,842.4,(84.5,12,0)),(1255,844,(50.3,21.6,0)),(1451,845.6,(63.1,6.1,0)),(1362.7,843,(56.1,14.7,0)),(1150,844,(46.5,21.0,0)),(1150,687.5,(46.5,21.0,'ce'))]
    p,h,e=fit(P,1920,1080,[30,-95,2,np.pi/2,.03,0,.9],['eave','ridge','ce'],[8,10,8]); print(hw,np.round(p[:7],3),h); print(e.tolist())
