"""python nacam.py name… : prints env and job for shoot-free.sh for the camera solved from each photo"""
import sys; from castna import *
import numpy as np
CE=np.load(S+'/vc_ce.npy')[:7]; 
try: CH=np.load(S+'/vc_h.npy')[:7]
except Exception: CH=None
ALL={'a':(C['a'],V['a']['wh']),'b':(C['b'],V['b']['wh']),'c':(C['c'],V['c']['wh']),'d':(C['d'],V['d']['wh']),'e':(CE,(960,540)),'h':(CH,(720,540))}
def job(n,t='10'):
    c,wh=ALL[n]; o,R,f=cam(c[:6]); d=R[2]/np.linalg.norm(R[2]); q=o+d*60; fov=2*np.degrees(np.arctan(wh[1]/2/f)); W=1500; return f'FOV={fov:.2f} W={W} H={int(W*wh[1]/wh[0])}',f'{n}=!'+','.join(f'{v:.2f}' for v in(*o,*q))+f':1:{t}'
if __name__=='__main__':
    for a in sys.argv[1:]: n,_,t=a.partition(':'); e,j=job(n,t or '10'); print(e+'|'+j)
