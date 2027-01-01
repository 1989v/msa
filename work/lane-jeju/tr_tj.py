import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np
from ba_tj import cam,proj,C
D=np.load(os.path.dirname(os.path.abspath(__file__))+'/tj_cams.npy',allow_pickle=True).item(); Q=D['Q']
def ray(k,a,b): W,H=C[k][:2]; o,R,U,F,f=cam(Q[k]); d=F*f+R*(a-W/2)+U*(H/2-b); return o,d/np.linalg.norm(d)
def onz(k,a,b,z): o,d=ray(k,a,b); t=(z-o[2])/d[2]; return o+d*t if t>0 else None
def px(k,p): return proj(Q[k],p,*C[k][:2]).round().astype(int).tolist()
if __name__=='__main__':
    near=[(0,1290),(60,1270),(250,1205),(420,1165),(580,1150),(670,1165),(600,1210),(570,1290),(560,1390),(0,1430)]; far=[(430,975),(520,925),(610,905),(740,895),(770,940),(770,1010),(600,1010),(500,1010)]
    for nm,q,zs in(('near',near,(10,13,16,19,22)),('far',far,(16,19,22,25))):
        for z in zs: P=[onz('B7',a,b,z) for a,b in q]; print(nm,z,[p[:2].round().astype(int).tolist() for p in P],'B4',[px('B4',p) for p in P])
    # tops of the stack left of the ring and of the high rock
    for z in(28,32,36,40): print('stack',z,onz('B7',970,710,z).round(),px('B4',onz('B7',970,710,z)))
