# read heights on the tower axis and ground points from the aerial photograph
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nt_cam import proj,rot,W,H
p=np.load(os.path.dirname(os.path.abspath(__file__))+'/nt_cam.npy'); C=p[:7]; T=p[-2:]
Zs=np.linspace(-30,230,5201); Y=proj(C,np.c_[np.full(5201,T[0]),np.full(5201,T[1]),Zs])[:,1]
axz=lambda py:float(np.interp(-py,-Y,Zs))
F,R,U=rot(*C[3:6]); f=np.exp(C[6])
def depth(x,y,z): return float((np.array([x,y,z])-C[:3])@F)
def ground(px,py,z): d=F*f+R*(px-W/2)-U*(py-H/2); k=(z-C[2])/d[2]; return C[:2]+k*d[:2]
def width(px,z): return px/f*depth(*T,z)
if __name__=='__main__':
    for n,y,w in [('tip',692,0),('red1 top',695,8),('plat a',780,20),('white end',790,18),('red2 top',843,16),('plat b',895,25),('white3',900,14),('red3 top',940,14),('plat c',985,38),('white4 top',1000,26),('red4 top',1052,24),('plat d',1100,45),('white5 top',1113,36),('red5 top',1180,42),('base red',1250,50),('top white drum floor',1250,68),('white drum bottom',1280,68),('rail ring',1278,98),('green roof',1300,126),('upper wall bottom',1355,112),('lower deck roof',1345,144),('lower wall bottom',1425,142),('shaft top',1440,48),('shaft 1600',1600,46),('disc roof',1720,132)]:
        z=axz(y); print(f'{n:22s} y{y} z {z:6.1f}  above 3: {z-3:6.1f}  width {width(w,z):.1f}')
