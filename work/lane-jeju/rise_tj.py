"""lowers the coarse relief to the heights read from the photos along the cliff-top walk"""
import sys,os; sys.path.insert(0,os.getcwd()); import numpy as np, land
from scipy.optimize import lsq_linear
GR=land.Relief(35.052008,129.089134,450,hill=True); at=lambda x,y:np.array([float(GR.at(a,b))+174.18 for a,b in zip(x,y)])
T=[(134,-3,80),(142,1,76),(152,5,72),(164,9,70),(175,10,68),(184,8,66),(193,8,63),(207,-3,59),(216,-5,56),(224,-3,52),(231,2,50),(236,10,49),(243,22,46),
 (138,18,88),(152,20,82),(168,24,80),(184,24,72),(200,24,68),(214,24,61),(224,26,56),(232,36,54),(210,38,79),(222,42,66),(233,46,59),(241,60,53),(248,56,47),(262,56,38),(284,52,29),(262,30,36),(280,30,33),(292,30,25),(300,38,23),
 (140,-14,72),(140,-30,68),(140,-50,62),(141,-70,55),(146,-90,47),(150,-108,39),(155,-72,46),(168,-42,44),(200,-37,37),(98,-47,103),(106,-37,97),(112,-27,91),(121,-17,85),(128,-9,82),(122,-46,78),(120,-70,70),(122,-100,58),(125,-125,46),
 (120,20,97),(150,48,100),(175,48,93),(200,52,84),(222,66,72),(240,78,60),(262,82,42),(284,84,26),(100,0,None),(100,-50,None),(100,-100,None),(130,50,None),(160,80,None),(200,90,None),(230,110,None),(270,110,None),(80,-130,None),(300,90,None)]
P=np.array([t[:2] for t in T],float); D=at(P[:,0],P[:,1]); Y=np.array([d-8. if t[2] is None else t[2] for t,d in zip(T,D)]); w=np.array([1. if t[2] is None else 1.6 for t in T])
C=np.array([(x,y) for x in range(112,320,17) for y in range(-128,100,17) if min(np.hypot(P[:,0]-x,P[:,1]-y))<20]); r=15.
A=np.exp(-(np.hypot(P[:,None,0]-C[None,:,0],P[:,None,1]-C[None,:,1])/r)**4); n=len(C)
L=[]
for i in range(n):
    for j in range(i): 
        if np.hypot(*(C[i]-C[j]))<18: v=np.zeros(n); v[i]=.35; v[j]=-.35; L.append(v)
M=np.r_[A*w[:,None],np.array(L),np.eye(n)*.06]; b=np.r_[(Y-D)*w,np.zeros(len(L)+n)]; s=lsq_linear(M,b,bounds=(-60,4)).x; print(n,'max err',np.abs(A@s-(Y-D)).max().round(1),'rms',np.sqrt(((A@s-(Y-D))**2).mean()).round(1))
RISE2=[[int(x),int(y),r,round(float(h),1)] for (x,y),h in zip(C,s) if abs(h)>.6]
if __name__=='__main__':
    print(len(RISE2)); g=lambda x,y:sum(h*np.exp(-(np.hypot(x-a,y-b)/r_)**4) for a,b,r_,h in RISE2)
    for y in range(100,-140,-20): print(y,[round(float(GR.at(x,y))+174.18+g(x,y)) for x in range(80,340,20)])
    print('west',[(x,y,round(float(GR.at(x,y))+174)) for x,y in [(-80,-171),(-100,-171),(-60,-171),(-80,-185),(-80,-200),(-75,-215),(-68,-230),(-64,-245),(-120,-200),(-130,-240),(-134,-275),(20,-170),(20,-200),(60,-150),(100,-140)]])
