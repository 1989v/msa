"""camera of the 1937 postcard and the sizes of the theatre it shows. corner of the two street fronts at (0,0): south front along -x, east front along +y"""
import numpy as np
from scipy.optimize import least_squares
U=[657,603,555,507,464,422,383,346,313,280,247,218]; L=[576,483,399,324,265,215]; E=[1162,1190,1213,1233,1250,1265,1280,1292]
def unpack(v): return dict(zip('X Y Z f yaw cx hy p a b zc zs zt R'.split(),v*SC))
SC=np.array([10,-10,1,1000,.1,1000,1000,1,1,1,10,10,10,1.])
def proj(s,P):
    d=np.array(P,float)-[s['X'],s['Y'],s['Z']]; fw=np.array([np.sin(s['yaw']),np.cos(s['yaw'])]); r=np.array([fw[1],-fw[0]]); w=d[:2]@fw; return s['cx']+s['f']*(d[:2]@r)/w,s['hy']-s['f']*d[2]/w
def res(v):
    s=unpack(v); e=[]
    for i,x in enumerate(U): e.append(proj(s,(-(s['a']+i*s['p']),0,13))[0]-x)
    for i,x in enumerate(L[:5]): e.append(proj(s,(-(s['a']+(1.5+2*i)*s['p']),0,8))[0]-x)
    for i,x in enumerate(E): e.append((proj(s,(0,s['b']+2*i*s['p'],8))[0]-x)*.7)
    yl=lambda x,z,px,py:(proj(s,(x,0,z))[1]-py); far=-(s['a']+11.6*s['p'])
    q=proj(s,(far,0,s['zc'])); e+=[(q[1]-388)*.7,(proj(s,(far,0,s['zs']))[1]-490)*.7,(proj(s,(far,0,0))[1]-850)*.7]
    x=-(s['a']-1.0*s['p']/2); e+=[(proj(s,(x,0,s['zs']))[1]-331)*.7,(proj(s,(x,0,0))[1]-862)*.7]
    yy=s['b']+15.2*s['p']; e+=[(proj(s,(0,yy,s['zs']))[1]-560)*.7,(proj(s,(0,yy,s['zc']))[1]-492)*.7,(proj(s,(0,yy,0))[1]-812)*.7]
    e+=[(yy-41.)*8,(s['Z']-1.7)*20,(s['cx']-730)/40]; return np.array(e)
best=None
for X in(10,16,24):
    for yaw in(-.5,-.3,-.1):
        x0=np.array([X,-20,1.7,1100,yaw,730,800,2.2,5,5,16,12,20,4.])/SC
        try: r=least_squares(res,x0,max_nfev=3000)
        except Exception: continue
        if best is None or r.cost<best.cost: best=r
s=unpack(best.x); print(round(best.cost,1),{k:round(float(v),2) for k,v in s.items()}); print(res(best.x).round(1))
# heights on the south front read off at the first upper window column and the corner
def z_at(x,y,px_y): 
    d=np.array([x-s['X'],y-s['Y']]); w=d@[np.sin(s['yaw']),np.cos(s['yaw'])]; return s['Z']+(s['hy']-px_y)/s['f']*w
x0=-s['a']; [print(n,round(z_at(x0,0,y),2)) for n,y in dict(cornice_top=192,cornice_bot=225,win_top=272,win_sill=333,string=342,canopy_top=668,canopy_bot=700,ground=862).items()]
x1=-(s['a']+1.5*s['p']); [print('low',n,round(z_at(x1,0,y),2)) for n,y in dict(top=421,upsill=498,lowtop=553,lowsill=630).items()]
