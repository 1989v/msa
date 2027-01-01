import sys,os; sys.path.insert(0,'.')
import numpy as np, land
from scipy.optimize import least_squares
r=land.Relief(34.8567865965515,128.578124399041,450)
pts=np.array([(2,269),(8,270),(15,273),(25,277),(31,279),(38,277),(45,275),(52,274),(60,275),(103,280),(110,280.5),(118,283),(125,288),(133,293),(140,297),(145,298),(152,297),(160,294),(168,290.5),(176,288.5),(182,289),(190,291),(200,294),(410,277.5),(418,274),(510,243.5),(520,243),(528,243.5),(540,247),(550,250),(560,253),(570,255.5),(580,259),(590,262),(598,263.5)],float)
A=np.radians(np.arange(40,150,.1)); d=np.r_[np.arange(200,1500,15),np.arange(1500,9000,45)]
def sky(x,y):
    X=x+d[None]*np.cos(A[:,None]); Y=y+d[None]*np.sin(A[:,None]); Z=r.raw(X,Y); return (Z-4.5-d*d/1.46e7)/d[None]
def fit(x,y):
    t=sky(x,y).max(1); az=A
    def res(p):
        yaw,f,h,ro=p; u=(pts[:,0]-300); a=yaw-np.arctan(u/f); T=np.interp(a[::-1],az,t)[::-1]; v=h-f*np.hypot(1,u/f)*T+ro*u; return (v-pts[:,1])
    best=min((least_squares(res,[np.radians(94+dy),f0,329,0],x_scale=[.02,50,3,.01]) for dy in(-3,3) for f0 in(480,570,650)),key=lambda s:s.cost); return best
if __name__=='__main__':
    print('rms map (rows north to south)'); G=[]
    xs=list(range(-60,321,40)); print('      ',xs)
    for y in range(200,-241,-40):
        R=[]
        for x in xs: b=fit(x,y); R.append(np.sqrt(2*b.cost/len(pts))); G.append((R[-1],x,y,*b.x))
        print(y,np.round(R,2).tolist(),flush=True)
    for g in sorted(G)[:6]: print(np.round(g[:3],2),'yaw',round(np.degrees(g[3]),1),'f',round(g[4]),'h',round(g[5],1),'roll',round(g[6],4))
