import sys,os; sys.path.insert(0,os.environ['S']+'/gw'); from m3 import *; import fitlib,ray as R_
from scipy.optimize import least_squares
W=np.array([-11.5,-14.3]); e=np.array([.888,.460]); s_=np.array([.46,-.888]); B=lambda u,v,z:np.r_[W+e*u+s_*v,z]
def solve(ph,A,wh,k,p0,zc=None):
    X=np.array([a[0] for a in A]); I=np.array([a[1] for a in A],float)*k; global C
    def f(p): R_.C[ph]=list(p); q,_=fitlib.back(ph,X,k=1.,wh=wh); return np.r_[(q-I).ravel(),p[6]*8,0 if zc is None else (p[2]-zc)*20]
    r=least_squares(f,p0,loss='soft_l1',f_scale=6,max_nfev=3000); f(r.x); q,_=fitlib.back(ph,X,k=1.,wh=wh); print(ph,np.round(r.x,1).tolist(),np.round(np.linalg.norm(q-I,axis=1),1)); return r.x
if __name__=='__main__':
    wh=(1500,999); A=[(B(4.4,13.2,-5.1),(718,592)),(B(.2,13.2,-10.4),(643,716)),(B(13.7,13.2,-13.3),(912,750)),(B(16.1,11.2,-8.8),(975,662)),(np.r_[6.6,-51.7,-11.7],(592,830)),(np.r_[15.4,-50.1,-11.7],(1172,838)),(B(3.6,12.3,-13.2),(713,771))]
    p=solve('002',A,wh,1.,[12,-66,-10.2,-12,0,1400,0],-10.1)
    json.dump(R_.C,open(R_.S_+'cam2.json','w'))
    for q in((575,760),(545,700),(520,650),(525,615),(560,595),(620,580),(700,545),(780,505),(850,475),(900,450),(930,440)): print(q,cross('002',q,L['8560'],1.,wh))
