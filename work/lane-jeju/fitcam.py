"""camera in front of a house from the picture columns of its posts"""
import numpy as np,json,sys
from scipy.optimize import least_squares
def fit(X,y0,U,W,f,D0,free=False):
    X=np.array(X,float); U=np.array(U,float)-W/2
    def r(p):
        cx,cy,t=p[:3]; ff=f*(p[3] if free else 1); d=np.array([np.sin(t),np.cos(t)]); s=np.array([np.cos(t),-np.sin(t)]); v=np.c_[X-cx,np.full(len(X),y0)-cy]; return ff*(v@s)/(v@d)-U
    q=least_squares(r,[0,y0-D0,0]+([1.] if free else [])); return q.x.round(3),np.abs(q.fun).max().round(1)
def world(i,loc):
    L={l['id']:l for l in map(json.loads,[x.rstrip(',') for x in open('landmarks.json').read().split('\n')[1:-2]])}[i]; o=json.load(open('../../public/dioramas/tours/tour-128834.json'))['origin']; x,y=(L['lon']-o['lon'])*111320*np.cos(np.radians(o['lat'])),(L['lat']-o['lat'])*110574; a=np.radians(L['turn']); n=np.array([np.cos(a),np.sin(a)]); s=np.array([-n[1],n[0]]); p=np.array([x,y])+s*loc[0]-n*loc[1]; return p.round(1).tolist()
def job(name,i,cam,t,up,z,ex,fov): c=world(i,cam); d=(cam[0]+np.sin(t)*10,cam[1]+np.cos(t)*10); e=world(i,d); return f'{name}=!{c[0]},{c[1]},{z},{e[0]},{e[1]},{round(z+10*np.tan(np.radians(up)),2)}{ex}:{fov}'
if __name__=='__main__':
    e=fit([-6.7,-3.5,-.3,3.05,6.7],-2.85,[243,437,640,873,1165],1400,1094,14,True); print('e',e)
    y=fit([6.65,4.05,1.9,-.25,-2.4],-3.55,[795,655,530,435,345],950,742,10,True); print('y',y)
    c=fit([-2.95,-1.45,1.45,2.95],-1.45,[210,340,592,735],960,753,9,True); print('c',c)
    P=np.array([(-3,-2),(-1,-2),(1,-2),(3,-2),(3,-1),(3,1),(3,2)],float); U=np.array([378,452,540,640,745,950,1040.])-700
    def r(p,f): d=np.array([np.sin(p[2]),np.cos(p[2])]); s=np.array([np.cos(p[2]),-np.sin(p[2])]); v=P-p[:2]; return f*(v@s)/(v@d)-U
    for f in(930,1094,1300): 
        q=min((least_squares(r,[a,b,t],args=(f,)) for a,b,t in((8,-8,-.8),(10,-6,-1.),(6,-11,-.5))),key=lambda q:q.cost); print('ak',f,q.x.round(2),q.fun.round())
    J=[job('e','jn-cheongjukheon',(3.15,-15.8),-.195,4.1,1.6,':1:15',58.9),job('y','jn-usongdang',(4.34,-16.2),-.286,1.4,1.6,':1:10',58.2),job('c','jn-pavilion-a',(1.19,-10.8),-.107,6.5,1.6,':1:10',46.4)]
    f=1094; q=min((least_squares(r,[a,b,t],args=(f,)) for a,b,t in((8,-8,-.8),(10,-6,-1.),(6,-11,-.5))),key=lambda q:q.cost).x; J.append(job('ak','jn-gwangpunggak',(q[0],q[1]),q[2],3.,1.6,':3:14',51.3)); print('\n'.join(J)); open('~/.cache/msa-diorama/lane-jeju/jn_jobs17.txt','w').write('\n'.join(J+['road=129.7,-322,1.6,107,-270,3.4','roadl=146,-312,1.6,108,-262,3','gate=82.5,-322,1.6,74.6,-299.1,3.2','top=230,-330,120,60,-120,0','n1=-40,150,14,-75,230,2'])+'\n')
