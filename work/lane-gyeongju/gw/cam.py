"""job strings: camera z and target z are measured from the ground at the target"""
import sys,os,json,numpy as np; sys.path[:0]=['.',os.environ['S']+'/gw']
from hh import H
def job(name,cam,heading,pitch,d=100,tail=''):
    h,p=np.radians([heading,pitch]); t=np.array([cam[0]+d*np.sin(h),cam[1]+d*np.cos(h),cam[2]+d*np.tan(p)]); g=H(*t[:2]); return f'{name}={cam[0]:.1f},{cam[1]:.1f},{cam[2]-g:.1f},{t[0]:.1f},{t[1]:.1f},{t[2]-g:.1f}{tail}'
def eye(name,a,up,b,upb,tail=''):   # standing at a, up metres over the ground there, looking at b
    g=H(*b); return f'{name}={a[0]},{a[1]},{H(*a)+up-g:.1f},{b[0]},{b[1]},{upb}{tail}'
if __name__=='__main__':
    print(job('p088',[-38.2,54.2,30.2],158.4,-19.9,100,':2')); print(job('p086',[-34.2,106.6,39.9],170.2,-15.7,100,':2')); print(job('p002',[17.,-79.,-10.8],-17.8,13.4,60,':1'))
    print(eye('rest',(1.5,-40),1.7,(-3,-22),2.6,':1')); print(eye('cairn',(18,-72),1.9,(32,-62),2.6,':1')); print(eye('low',(-9,-52),1.7,(-22,-95),1.2,':2')); print(eye('deck',(15,-88),1.8,(4,-30),2.,':1')); print(eye('path',(-24,24),1.8,(-22,44),2.,':2'))
