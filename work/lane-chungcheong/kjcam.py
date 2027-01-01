# 해 질 녘 꽃다리 사진의 카메라를 아는 자리들로 푼다
import numpy as np, sys
from scipy.optimize import least_squares
W,H=1400,933
t=np.radians(42.); ex=np.array([np.cos(t),np.sin(t)]); C=np.array([294.3,273.])
ends=[C+ex*s*31 for s in(-1,1)]; print('rib ends',ends)
n=lambda a,b:(-450+.604*a,450-.6*b)
A=[((-98.2,6.6,3.),(630,463)),((-98.2,6.6,24.),(630,422)),((-223.,58.4,3.),(828,457)),((-223.,58.4,31.),(820,400)),((*n(208,330),7.5),(1188,444)),((*n(1258,323),3.8),(415,700)),((*n(1197,257),3.8),(1003,668)),((*n(1228,290),20.),(715,528))]
def proj(p,q):
    x,y,z,yaw,pitch,f=p; d=np.asarray(q,float)-[x,y,z]; cy,sy=np.cos(yaw),np.sin(yaw); fw=d[...,0]*cy+d[...,1]*sy; rt=d[...,0]*sy-d[...,1]*cy; up=d[...,2]; cp,sp=np.cos(pitch),np.sin(pitch); w=fw*cp+up*sp; v=up*cp-fw*sp; return np.stack([W/2+f*rt/w,H/2-f*v/w],-1)
P=np.array([a for a,_ in A]); U=np.array([b for _,b in A],float)
best=None
for x,y in((340,330),(360,300),(380,340),(400,360),(350,360),(420,330)):
    for z in(20,40): 
        r=least_squares(lambda p:(proj(p,P)-U).ravel(),[x,y,z,np.radians(215),np.radians(-5),1100],loss='soft_l1',f_scale=8.,x_scale=[10,10,5,.1,.05,100]); best=r if best is None or r.cost<best.cost else best
p=best.x; print('camera',p[:3].round(1),'yaw',np.degrees(p[3])%360,'pitch',np.degrees(p[4]),'f',p[5],'vfov',2*np.degrees(np.arctan(H/2/p[5]))); print((proj(p,P)-U).round(0)); np.save(sys.argv[1] if len(sys.argv)>1 else '/dev/null',p)
