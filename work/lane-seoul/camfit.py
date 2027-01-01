import numpy as np
from scipy.optimize import least_squares
def proj(p,P):
    c=p[:3]; y,t,r,f=p[3:7]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,F); R,U=R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r); d=np.asarray(P,float)-c; z=d@F; return np.stack([960+f*(d@R)/z,640-f*(d@U)/z],-1)
ax=63.8
pts=[((-3.2,ax-30,14.5),(836.7,672)),((-3.2,ax+30,14.5),(1353,675.7)),((3.1,ax-18,7.4),(934.7,739)),((3.1,ax+18,7.4),(1238,743.6)),((3.1,ax-18,0),(927,807)),((35,50,0),(910.5,900)),((35,59,0),(995.8,903)),((43,50,0),(891,931)),((43,59,0),(990.7,933))]
P=np.array([a for a,b in pts]); Q=np.array([b for a,b in pts])
def go(P,Q,free=None):
    best=None
    for cx in(90,120,150,180):
        for f in(900,1400,2000,2800):
            s=least_squares(lambda p:(proj(p,P)-Q).ravel(),[cx,70,30,np.pi,-.1,0,f],loss='soft_l1',f_scale=5)
            if best is None or s.cost<best.cost: best=s
    return best
if __name__=='__main__':
    b=go(P,Q); print('cost',b.cost,np.round(b.x,2)); print(np.round(proj(b.x,P)-Q,1))
    def solve_x(y,z,px): r=least_squares(lambda v:[proj(b.x,[(v[0],y,z)])[0,0]-px],[0.]); return r.x[0]
    print('S2 front x',solve_x(ax-42,14.5,763),'N2',solve_x(ax+42,14.5,1417),'N3',solve_x(ax+54,14.5,1451))
    for n,(px,py) in dict(S2=(763,667.4),N2=(1417,670),N3=(1451,661)).items(): r=least_squares(lambda v:proj(b.x,[(v[0],v[1],14.5)])[0]-(px,py),[0,60]); print(n,np.round(r.x,1))
    G=lambda px,py,z=0.:np.round(least_squares(lambda v:proj(b.x,[(v[0],v[1],z)])[0]-(px,py),[50,50]).x,1)
    C=lambda u,v:(380+u/1.957,820+v/1.957)
    for n,u,v in(('tower foot',828,320),('hedge1 W-N corner',912,262),('hedge1 S',757,352),('hedge1 E',880,350),('planter N edge mid',850,478),('deck NW',968,480),('hedge2 a',690,440),('hedge2 b',815,445),('hedge2 c',645,535),('hedge2 d',790,550),('bridge post',755,640),('deck N post',1278,655),('deck start',848,475),('deck end N',1255,492),('approach W edge S',915,268),('approach W N',1262,278),('lawn W tip',750,335),('lawn S tip',203,492),('lawn SE',118,742),('animal1',552,490),('animal2',375,520),('animal3',283,632),('animal4',345,680),('path edge',205,345),('stone a',777,82),('stone b',905,20),('shaft',830,160)): print(n,G(*C(u,v)))
