import numpy as np, os
from scipy.optimize import least_squares
W,H=1920,1440; o=np.array([200,400])
def ax(h,p): f=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)]); r=np.array([np.cos(h),-np.sin(h),0]); return f,r,np.cross(r,f)
def px(q,P):
    x,y,z,h,p,f=q; F,R,U=ax(h,p); d=np.asarray(P,float)-[x,y,z]; w=d@F; return np.stack([W/2+f*(d@R)/w,H/2-f*(d@U)/w],-1)
T=(270,36.4)
def res(q):
    F,R,U=ax(q[3],q[4]); r=list(px(q,(*T,77.5))-np.array([1345,405]))
    for z,s,w,cx in((66,2.3,130,1322),(74.3,4.92,260,1338)): a=px(q,np.array([*T,z])-R*s)[0]; b=px(q,np.array([*T,z])+R*s)[0]; r+=[(b-a)-w,(a+b)/2-cx]
    v=px(q,q[:3]+np.array([1e6,0,0])); r+=[(v[0]-1300.7)*.3]; hz=px(q,np.array([q[0]+1e6*np.sin(q[3]),q[1]+1e6*np.cos(q[3]),0])); r+=[(hz[1]-292)]; r+=[(q[5]-1561)*.05]
    return r
q=least_squares(res,[215,38,81.5,1.357,-.267,1561]).x
def on(c,z):
    F,R,U=ax(q[3],q[4]); u=np.array(c)+o; d=F+R*(u[0]-W/2)/q[5]-U*(u[1]-H/2)/q[5]; t=(z-q[2])/d[2]; return (q[:3]+d*t).round(1)[:2].tolist()
if __name__=='__main__':
    print('cam',q.round(3),'res',np.round(res(q),1)); np.save(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/tj_c4.npy'),q)
    for z0 in(60,58):
        print(z0)
        for n,c,z in [('main SW',(865,785),0),('main NW',(505,750),0),('wing nearE',(520,715),0),('wing nearW',(100,665),0),('wing far W',(232,575),0),('notch',(606,608),0),('main NE',(712,440),0),('main E N',(780,435),0),('main SE',(945,435),0),('strip SW',(925,618),0),('strip far',(968,440),0),('kerb SW',(985,635),.4),('kerb SE',(1015,435),.4),('deck far left',(1003,682),-3),('deck far right',(1105,690),-3),('deck near',(985,870),-3),('box',(875,508),0)]: print(n,on(c,z0+z),end=' ')
