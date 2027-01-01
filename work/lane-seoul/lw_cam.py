"""camera of w_Lotte_World_day_view_2 and heights read through it"""
import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
import numpy as np, json
from pose import *
W,H=3840,2560; k=1/1.1875; r=lambda x,y:(900+x*k,1300+y*k)
PTS=[((-45.2,-50.2,0),r(615,398)),((-6.7,-25.6,0),r(748,392)),((73.4,-15.3,0),r(1002,403)),((29.7,1.9,555),(1622,187)),((-3.2,-12.1,106),r(751,75)),((43.6,-31,106),r(924,70)),((139.3,58.6,0),r(1120,345)),((212.5,88,0),r(1298,345)),((283.9,134,40),r(1432,210))]
if __name__=='__main__':
    p=pose(PTS,(W,H),[(-200,-600,80),(-350,-650,100),(0,-600,100),(-100,-500,60)],(.5,.7,.9,1.2)); np.save('~/.cache/msa-diorama/lane-seoul/lw_day2.npy',p)
    def z_at(x,y,py): 
        zs=np.linspace(0,600,6001); q=proj(p,np.c_[np.full(6001,x),np.full(6001,y),zs],W,H); i=np.argmin(abs(q[:,1]-py)); return round(zs[i],1),q[i].round(0)
    print('tower top',z_at(29.7,1.9,187))
    print('pier top',z_at(29.7+10*.93,1.9-10*.37,187))
