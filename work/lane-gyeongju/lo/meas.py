"""measuring on the solved pictures, in the castle's own frame: u to the east along the gate wall, v along the axis away from the bridge, z above the island ground"""
import sys,json,os; sys.path.insert(0,'~/.cache/msa-diorama/lane-gyeongju/lo')
import numpy as np
from cam2 import *
J=os.environ.get('CAMS','~/.cache/msa-diorama/lane-gyeongju/lo/cams.json')
if not os.path.exists(J):
    c,p,g=run(K,G,S,C,WH,guess,dict(FP,d1=(6035,150)),shift=('d1',),pos=POS,show=False); json.dump(dict(c={k:v.tolist() for k,v in c.items()},p={k:np.asarray(v).tolist() for k,v in p.items()},g=g),open(J,'w'))
D=json.load(open(J)); CAM={k:np.array(v) for k,v in D['c'].items()}; PT={k:np.array(v) for k,v in D['p'].items()}
O=np.array([186.,-267.5]); AX=np.array([45.55,-83.81])/np.hypot(45.55,83.81); BX=np.array([-AX[1],AX[0]]); Z0=-2.
def loc(p): d=np.asarray(p)[:2]-O; return np.array([d@BX,d@AX,p[2]-Z0])
def wor(q): w=O+BX*q[0]+AX*q[1]; return np.array([w[0],w[1],q[2]+Z0])
def ray(pic,uv):
    c=CAM[pic]; F,R,U=axes(*c[3:6]); d=F+R*((uv[0]-WH[pic][0]/2-c[7])/c[6])-U*((uv[1]-WH[pic][1]/2-c[8])/c[6]); return c[:3],d/np.linalg.norm(d)
def tri(**uv):
    A=np.zeros((3,3)); b=np.zeros(3)
    for k,q in uv.items(): o,d=ray(k,q); M=np.eye(3)-np.outer(d,d); A+=M; b+=M@o
    x=np.linalg.solve(A,b); return loc(x)
def atz(pic,uv,z): o,d=ray(pic,uv); return loc(o+d*((z+Z0-o[2])/d[2]))
def plane(pic,uv,q,n):
    """on the upright plane through local (u,v)=q whose local normal is n"""
    o,d=ray(pic,uv); N=BX*n[0]+AX*n[1]; w=wor((*q,0)); t=((w[:2]-o[:2])@N)/(d[:2]@N); return loc(o+d*t)
def axisz(pic,uv,q): o,d=ray(pic,uv); n=-np.array([d[0],d[1]]); n/=np.hypot(*n); w=wor((*q,0)); t=((w[:2]-o[:2])@n)/(d[:2]@n); x=loc(o+d*t); return x[2],float(np.hypot(*(x[:2]-np.asarray(q)))) # height, distance sideways from the axis
def px(pic,q): return proj(CAM[pic],wor(q)[None],WH[pic])[0]
if __name__=='__main__':
    for n,p in PT.items():
        if n in('top','east','north','west','look','grif','tall','octa','lant','stack','bwi','bei','bwo','beo','NW','SWb'): print(n,loc(p).round(1))
    d=json.load(open('~/IdeaProjects/msa-diorama-gyeongju/portal-fe/public/dioramas/tours/tour-126498.json'))
    for b in d['buildings']:
        if b['osm'].endswith('737958'): print('map',[tuple(loc((b['ring'][i],-b['ring'][i+1],0))[:2].round(1)) for i in range(0,len(b['ring']),2)])
