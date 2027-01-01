"""kjcam.py : cameras of the two drone pictures of Kkotji, solved from points of the satellite view (sat18s pixels), and the heights of the two rocks"""
import numpy as np
from scipy.optimize import least_squares
sat=lambda u,v:np.array([-360+u*460/1500,200-v*360/1182])
W,H=699,466
# sat pixel, height guess, pixel in 138, pixel in 137
P=[((812,682),1.5,(232,278),None),((700,812),1.,(188,206),None),((608,632),1.8,(326,203),(345,236)),((543,685),1.5,(302,181),(335,224)),((550,460),4.,(452,186),(497,230)),
   ((908,588),2.5,(287,328),(184,306)),((822,640),2.5,(268,312),None),((1030,688),1.,(142,436),None),((565,462),3.,(434,198),(472,236))]
far=[((-326,243),3.,(672,142),None)]
def cam(p):
    x,y,z,yaw,pit,roll,f=p; c,s=np.cos(yaw),np.sin(yaw); F=np.array([c*np.cos(pit),s*np.cos(pit),np.sin(pit)]); R=np.array([s,-c,0.]); U=np.cross(R,F); R2=R*np.cos(roll)+U*np.sin(roll); U2=-R*np.sin(roll)+U*np.cos(roll); return np.array([x,y,z]),F,R2,U2,f
def proj(p,X):
    C,F,R,U,f=cam(p); d=np.atleast_2d(X)-C; w=d@F; return np.c_[W/2+f*(d@R)/w,H/2-f*(d@U)/w]
def ray(p,u,v): C,F,R,U,f=cam(p); d=F+R*(u-W/2)/f-U*(v-H/2)/f; return C,d/np.linalg.norm(d)
def solve(k,x0,hor=None):
    Q=[(np.r_[sat(*a),z],q[k]) for a,z,*q in P if q[k]]+[(np.r_[a,z],q[k]) for a,z,*q in far if q[k]]
    def r(p):
        e=np.concatenate([proj(p,X)[0]-q for X,q in Q])
        ex=[20*p[5]*3,(p[6]-510)/60]
        if hor is not None: C,F,R,U,f=cam(p); ex.append((H/2+f*np.tan(p[4]+.00365*np.sqrt(max(p[2],1)/10)*.97)*1. -hor)/1.5)   # horizon dips a little below eye level
        return np.r_[e/3,ex]
    s=least_squares(r,x0,loss='soft_l1',x_scale=[30,30,10,.1,.1,.05,50]); return s.x,Q
if __name__=='__main__':
    for k,x0,h in((0,[60,20,80,np.pi-.05,-.45,0,510],None),(1,[40,70,45,np.pi+.15,-.2,0,510],133)):
        p,Q=solve(k,x0,h); print(('138','137')[k],np.round(p[:3],1),'yaw',round(np.degrees(p[3]),1),'pitch',round(np.degrees(p[4]),1),'roll',round(np.degrees(p[5]),2),'f',round(p[6]),'hfov',round(2*np.degrees(np.arctan(W/2/p[6])),1),'vfov',round(2*np.degrees(np.arctan(H/2/p[6])),2))
        for X,q in Q: print('  ',np.round(X,1),q,np.round(proj(p,X)[0]-q,1))
        np.save(f'~/.cache/msa-diorama/lane-chungcheong/kj{("138","137")[k]}.npy',p)
