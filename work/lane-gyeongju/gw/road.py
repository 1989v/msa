import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['S']+'/gw']
from hh import H
c=json.load(open(os.environ['S']+'/gw/cam2.json'))['088']; C=np.array(c[:3]); h,p,ro=np.radians([c[3],c[4],c[6]]); f=c[5]
F=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)]); R=np.array([np.cos(h),-np.sin(h),0]); U=np.cross(R,F)
def px(P,s=1):
    d=np.asarray(P,float)-C; a,b,z=d@R,d@U,d@F; x,y=f*a/z,-f*b/z; c_,s_=np.cos(ro*s),np.sin(ro*s); return 563+c_*x-s_*y,750+s_*x+c_*y
import re
for s in(1,-1): print('check roll',s,[np.round(np.array(px(q,s))/1.517) for q in((6.6,-51.7,-12.1),(15.4,-50.1,-12.1),(27.4,-152.8,-13.9),(36,-151.2,-13.9),(32,-62,-6))])
SS=json.load(open('../../public/dioramas/tours/tour-2723688.json')); W={q['osm']:np.array(q['line'],float).reshape(-1,2)*[1,-1] for q in SS['paths']}
E=W['way/185426014']; px_=np.array([(440,592),(500,598),(560,606),(620,615),(680,624),(742,637)])*1.517
if __name__=='__main__':
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(E,axis=0).T))]
    for t in np.arange(0,d[-1],6.):
        x,y=np.interp(t,d,E[:,0]),np.interp(t,d,E[:,1])
        if x>12 or x<-110: continue
        lo,hi=-60.,20.
        for _ in range(40):
            z=(lo+hi)/2; u,v=px((x,y,z)); w=np.interp(u,px_[:,0],px_[:,1]); lo,hi=(z,hi) if v>w else (lo,z)
        u,v=px((x,y,H(x,y))); q=np.array([x,y,z]); m=max(H(*(C+(q-C)*k)[:2])+1.2-(C+(q-C)*k)[2] for k in np.linspace(.4,.97,40)); print(round(x),round(y),'now',round(H(x,y),1),'photo',round(z,1),'img x',round(u/1.517),'in the way by',round(m,1))
