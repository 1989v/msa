# job lines of the solved photographs; z0 = height of the lower forecourt in the diorama
from wm_cam2 import *
import sys
z0=-3.2+3.34; O_=np.array([-113.5,-85.]); glob=lambda q:O_+X_*q[0]+Y_*q[1]
u,C2=un2(np.load('~/.cache/msa-diorama/lane-seoul/wm_cam2.npy')); CC=dict(C0,**C2); WW=dict(W,**W2)
def job(n,tail='1:12.5',W0=1500):
    c=CC[n]; w,h=WW[n]; f=np.exp(c[6]); e=glob(c[:2]); a=c[3]; d=np.array([np.sin(a)*np.cos(c[4]),np.cos(a)*np.cos(c[4])]); g=X_*d[0]+Y_*d[1]; t=e+g*20
    return f"{n}={e[0]:.2f},{e[1]:.2f},{c[2]+z0:.2f},{t[0]:.2f},{t[1]:.2f},{c[2]+z0+20*np.sin(c[4]):.2f}:{tail}:{np.degrees(2*np.arctan(h/2/f)):.2f}",round(W0*h/w)
if __name__=='__main__':
    for n in sys.argv[1:]: j,h=job(n); print(h,j)
