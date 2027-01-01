import sys,os,numpy as np; sys.path[:0]=[os.environ['S']+'/gw']
from hh import H
Wc=np.array([-11.5,-14.3]); eu=np.array([.888,.460]); ev=np.array([.460,-.888]); loc=lambda u,v:Wc+eu*u+ev*v
C=np.array([-42.1,62.7,25.7]); 
for u,z in((2.5,.9),(8,.5),(14,-1.),(18,-1.5)):
    b=np.r_[loc(u,1.),-13.2+z]; L=np.linalg.norm((C-b)[:2]); print('u',u,'dist',round(L),[(d,round((b+(C-b)*d/L)[2]-H(*(b+(C-b)*d/L)[:2]),1)) for d in(0,1,2,3,4,6,8,10,13,16,20,25,30,35,40)])
