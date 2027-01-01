import numpy as np,sys,os; sys.path[:0]=[os.environ['S']+'/gw']
from fit import *
c=np.array([-38.22,54.17,30.21,158.41,-19.93,.97,1760.17])
for u in(4.6,6,7,8,9,10,11,12,13,13.62,14.5):
    z=8.58-(8.1-.18)/(13.62-4.6)*(u-4.6); p=proj(c,[W(u,0,z)])[0]; x=p[0]; print('u',u,'z',round(z,2),'model',p.round(0),'photo line y at x',round(922+(472-x)*(1100-922)/(472-280)))
print('front short slope: eave',proj(c,[W(.3,0,2.55+.5)])[0].round(0),'photo (556,1021)')
