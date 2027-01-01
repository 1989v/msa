import numpy as np
def cam(e,t,W=1500,H=843,vf=45):
    e=np.array(e,float); d=np.array(t,float)-e; F=d/np.linalg.norm(d); R=np.array([F[1],-F[0],0]); R/=np.linalg.norm(R); U=np.cross(R,F); fl=H/2/np.tan(np.radians(vf)/2)
    return lambda x,y,z:(lambda v:(e+v*((z-e[2])/v[2])).round(1).tolist())(F+R*(x-W/2)/fl-U*(y-H/2)/fl)
k=cam((-175,-610,92),(-72,-440,12)); h=cam((-235,-585,111),(-235+268*np.sin(np.radians(27)),-585+268*np.cos(np.radians(27)),0))
if __name__=='__main__':
    for z in(0,20,35,50): print('hole',z,k(1300,410,z),'froth',k(1262,450,z))
    print('green',k(1010,625,0),k(1050,655,0),k(1330,755,0),k(1440,755,0)); print('home green',h(1400,690,0),h(1480,730,0),'spike',h(1480,500,20))
