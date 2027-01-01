import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
import numpy as np
from silpose import *
from lw_d2 import SIL,PX,x,y,D2
W,H=D2; C=lambda a,b:(600+a*1.36842,1300+b*1.36842)
def pj(p,P,mode):
    c=p[:3]; yw,t,f=p[3:6]; F=np.array([np.cos(yw)*np.cos(t),np.sin(yw)*np.cos(t),np.sin(t)]); R=np.array([np.sin(yw),-np.cos(yw),0]); U=np.cross(R,F); d=np.asarray(P,float)-c; z=d@F; z=np.where(np.abs(z)<.05,.05,z); X,Y=d@R,d@U
    if mode=='cyl':
        d0=np.hypot(d[:,0],d[:,1]); a=np.arctan2(d@R,d@np.array([np.cos(yw),np.sin(yw),0])); return np.stack([W/2+f*a,H/2+p[7]-f*d[:,2]/d0],-1)
    return np.stack([W/2+p[6]+f*X/z,H/2+p[7]-f*Y/z],-1)
G=[((5.3,-311.,0),C(1035,375)),((27.,-325.,0),C(1170,388)),((-45.2,-50.2,0),(x(615),y(398))),((-6.7,-25.6,0),(x(748),y(392))),((139.3,58.6,0),(x(1120),y(345))),((212.5,88,0),(x(1298),y(335)))]
WT=[((26.5,-323.1),C(1118,425)),((-103.9,-387.8),C(635,562)),((319.5,9.9),C(1350,236))]
def res(p,mode,full=False):
    o=[]; S_=SIL[:4]
    for s in S_: R=RING[s[0]]; q=pj(p,np.c_[R,np.full(len(R),s[3] if len(s)>3 else 30.)],mode)[:,0]; o.append((q.min() if s[1]=='L' else q.max())-s[2])
    o+=list((pj(p,[(29.7,1.9,555)],mode)-[(1622,187)]).ravel())
    o+=list((pj(p,[a for a,b in G],mode)-np.array([b for a,b in G])).ravel()); o+=list((pj(p,[(*a,p[8]) for a,b in WT],mode)-np.array([b for a,b in WT])).ravel())
    o+=[p[6]/60,p[7]/60,(p[8]+5)*2] if mode!='cyl' else [p[6],p[7]/200,(p[8]+5)*2]; return np.array(o)
if __name__=='__main__':
    for mode in('pin','cyl'):
        out=[]
        for s in((-140,-735,90),(-187,-994,68),(-60,-800,90),(-300,-700,80),(-100,-550,60)):
            for k in(.4,.55,.75):
                v=np.array([30,20,0])-np.array(s,float); r=least_squares(res,[*s,np.arctan2(v[1],v[0])-.08,.05 if mode=='pin' else 0,k*W,0,0,-5],args=(mode,),loss='soft_l1',f_scale=8,max_nfev=1500,x_scale=[50,50,20,.1,.05,300,100,100,2]); out.append((r.cost,r))
        out.sort(key=lambda a:a[0]); c,r=out[0]; print(mode,r.x.round(2).tolist(),round(c)); print('   ',r.fun.round().tolist()); np.save(f'~/.cache/msa-diorama/lane-seoul/lw_day_{mode}.npy',r.x)
