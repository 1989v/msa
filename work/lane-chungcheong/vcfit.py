"""camera of the photograph from the west path (e) from the outline of the glasshouse, then heights of the visitor centre where lines of sight meet its outline in the satellite picture"""
from castna import *; import glasshouse as G
from scipy.optimize import least_squares
import deckfit as D
w=G.petal('NW'); rim=w.p3(w.E,.1)+[*O,0]; F,_=D.out([80.1,100.64,2.75,2.,.05]); dk=np.c_[F+O,np.full(len(F),20.15)]; WHe=(960,540)
def obs(c):
    r=proj(c,rim,WHe); d=proj(c,dk,WHe); i=r[:,0].argmin(); o=[r[i,0]-489,(r[i,1]-283)*.5]; up=r[r[:,1]<r[i,1]+25]; top=lambda x:min([a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]+1e-9) for a,b in zip(r[:-1],r[1:]) if min(a[0],b[0])<=x<=max(a[0],b[0])] or [400.]); o+=[top(x)-y for x,y in((500,277.5),(520,271.5),(550,267.8),(580,266.3),(610,267.5),(640,272.3),(660,281),(672,291),(680,307))]
    L=d[d[:,0].argmin()]; R=d[d[:,0].argmax()]; o+=[L[0]-545,L[1]-296.5,R[0]-628,R[1]-291,(np.interp(585,d[np.argsort(d[:,0]),0],d[np.argsort(d[:,0]),1])-293)]; return o
sm=lambda X,Y:np.array([-64.83+X*.10291,-6.13-Y*.10222]); K=-s
def fe(p): c=p[:7]; z=p[7]; zn=p[8]; A=proj(c,np.array([[*(sm(205,682)+K*z),z],[*(sm(300,435)+K*zn),zn]]),WHe); return np.array([v*.6 for v in obs(c)]+[A[0,0]-286,A[0,1]-224.3,(A[1,0]-8)*.5,(A[1,1]-256)*.5,(c[1]+95)/3.,(c[2]-1.6)*3,(c[6])*30,(c[5]*1000-700)/60])
best=None
for x0 in(-130,-100,-80,-60):
    f=least_squares(fe,[x0,-95,1.6,.2,.08,.70,0.,12,12],x_scale=[10,2,.5,.05,.05,.1,.01,3,3],loss='soft_l1'); print(x0,f.x.round(3),round(f.cost,2)); best=f if best is None or f.cost<best.cost else best
ce=best.x; print('res',fe(ce).round(1)); np.save(S+'/vc_ce.npy',ce)
def rayc(c,px,py,wh): o,R,f=cam(c[:6]); t=c[6]; a,b=px-wh[0]/2,py-wh[1]/2; X,Y=a*np.cos(-t)-b*np.sin(-t),a*np.sin(-t)+b*np.cos(-t); d=R[2]*f+R[0]*X-R[1]*Y; return o,d/np.linalg.norm(d)
def meet(c,wh,px,py,line):
    """line: outline as it lies in the satellite picture; returns place and height where the line of sight touches the raised edge"""
    o,d=rayc(c,px,py,wh); out=[]
    for a,b in zip(line[:-1],line[1:]):
        # a+(b-a)t+K z = o+d k ; z=oz+dz k
        A=np.array([[*(b-a)[:1],K[0]*d[2]-d[0]],[*(b-a)[1:],K[1]*d[2]-d[1]]]); t,k=np.linalg.solve(A,o[:2]-a-K*o[2])
        if -.02<=t<=1.02 and k>0: z=o[2]+d[2]*k; out.append((round(k,1),np.round(a+(b-a)*t+K*z,1).tolist(),round(z,1)))
    return sorted(out)[:2]
south=np.array([sm(*q) for q in((205,682),(300,690),(390,695),(500,697),(600,693),(760,670),(900,635),(1050,580),(1150,520),(1200,470),(1212,430))]); west=np.array([sm(*q) for q in((205,682),(212,610),(255,520),(300,435))]); north=np.array([sm(*q) for q in((300,435),(420,438),(560,440),(690,425),(800,395),(900,355),(1000,300))])
if __name__=='__main__':
    print('NW,SW z',ce[7:])
    for q in((285.8,224.3),(320,231),(370,243.8),(407.5,255),(432.5,267.5),(450,280)): print('S',q,meet(ce,WHe,*q,south))
    for q in((285.8,224.3),(220,233.8),(145,243.8),(60,252.5),(20,255)): print('W',q,meet(ce,WHe,*q,west))
