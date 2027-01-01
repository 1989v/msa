"""where the ground photographs were taken, from the dome's outline and the gate"""
import numpy as np, os, sys, cv2
sys.path.insert(0,os.environ['S']+'/gj'); import cam4 as C, fitdome as F
from scipy.optimize import least_squares
q=np.load(os.environ['S']+'/gj/dome.npy'); cam=q[:6]; A=np.array([0,q[6]]); S0=F.surf(F.G[0],F.G[1],A,30.,*q[7:10]).reshape(-1,3)
low=lambda p:[((230+x/4.6)*2.6,(195+y/4.6)*2.6) for x,y in p]; lowl=lambda p:[((x/5)*2.6,(160+y/5)*2.6) for x,y in p]
U=lambda p,z=0.:np.array([C.un(cam,u,v,z) for u,v in p])
gate=U(low([(228,142)]))[0]
def pr(p,P,W,H):
    x,y,z,yaw,pit,f=p; v=np.asarray(P,float)-[x,y,z]; Fw=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.array([np.sin(yaw),-np.cos(yaw),0]); u=np.cross(r,Fw); w=v@Fw; return np.c_[W/2+f*(v@r)/w,H/2-f*(v@u)/w],w
def solve(sil,g,W,H,h=1.6,angs=range(-40,70,10)):
    sil=np.array(sil,float); best=None
    def res(p):
        P=np.r_[p[:2],h,p[2:]]; s,w=pr(P,S0,W,H); 
        if w.min()<1: return np.full(len(sil)+2,500.)
        Hu=cv2.convexHull(s.astype(np.float32)); o=[cv2.pointPolygonTest(Hu,(float(a),float(b)),True) for a,b in sil]; b,_=pr(P,[[*gate,.3]],W,H); return np.r_[o,(b[0]-g)*.6]
    for a in np.radians(angs):
        for d in(60,90,130,170):
            for f in(.75,1.1,1.6):
                s=least_squares(res,[d*np.cos(a),d*np.sin(a),a+np.pi,.08,f*W],x_scale=[10,10,.1,.05,100],loss='soft_l1',f_scale=4)
                if best is None or s.cost<best.cost: best=s
    return best,res(best.x)
if __name__=='__main__':
    print('gate',gate.round(1)); c=lambda P,ox,oy,s:[(ox+x/s,oy+y/s) for x,y in P]
    J={'p30':(c([(40,520),(130,430),(240,350),(340,280),(480,205),(600,160),(720,110),(880,75),(1000,55),(1170,50),(1300,60),(1400,90),(1500,120),(1580,165),(1680,235),(1760,290),(1830,360),(1890,440),(1940,560),(1965,680)],160,170,2.3),c([(520,815)],160,170,2.3)[0],1200,801),
       'p01':(c([(80,500),(160,420),(250,345),(380,260),(500,185),(650,120),(800,70),(950,35),(1100,25),(1230,35),(1340,70),(1450,120),(1560,180),(1660,250),(1740,330),(1800,410),(1850,510),(1885,620),(1900,700)],220,110,3),c([(490,800)],220,110,3)[0],927,697),
       'p03':(c([(135,175),(180,150),(250,125),(330,102),(400,90),(470,88),(520,95),(580,115),(630,145),(670,185)],0,0,.573),(320/.573,335/.573),1920,1080)}
    for n,(sil,g,W,H) in J.items():
        b,r=solve(sil,g,W,H); print(n,round(b.cost,1),b.x.round(3).tolist(),'az',np.degrees(np.arctan2(b.x[1],b.x[0])).round(1),r.round(1).tolist())
