import numpy as np
from scipy.optimize import least_squares
# local axes: x to the south along the west front, y into the building (east), z up; metres
def proj(c,P,w,h):
    x,y,z,yaw,pit,f=c; d=np.asarray(P,float)-[x,y,z]; cy,sy=np.cos(yaw),np.sin(yaw); r=d[0]*cy+d[1]*-sy; q=d[0]*sy+d[1]*cy; cp,sp=np.cos(pit),np.sin(pit); fw=q*cp+d[2]*sp; up=-q*sp+d[2]*cp
    return np.array([w/2+f*r/fw,h/2-f*up/fw])
N=['x28','y28','yaw28','pit28','f28','x76','y76','z76','yaw76','pit76','f76','xa','ya','m','xt','xc','yc','z2','xd','xe','yd','zp','xf1','xf2','yf','zf','xg1','xg2','yg','zg','z28','zt','yt']
p0=dict(x28=10,y28=-42,yaw28=0,pit28=.13,f28=1700,x76=-5,y76=-65,z76=1.6,yaw76=.2,pit76=.09,f76=1480,xa=23,ya=-12.3,m=.3,xt=-27,xc=27,yc=-9.5,z2=8.3,xd=0,xe=23.5,yd=-5,zp=11.7,xf1=-6.5,xf2=-1.5,yf=-4,zf=13.3,xg1=14,xg2=23.5,yg=-2,zg=14.4,z28=1.6,zt=15,yt=-12.3)
prior=dict(ya=(-12.3,.7),xc=(26.5,1.),yc=(-9.3,.8),xf1=(-6.5,1.5),yf=(-4,2.),yd=(-5,1.5),yg=(-1,2),f28=(1650,200),f76=(1450,60),yt=(-12,2.),zg=(15,1.5),z28=(1.6,.15),z76=(1.6,.5),xt=(-28,2.5),pit28=(.13,.1),xa=(24,2))
def res(v,full=False):
    p=dict(zip(N,v)); a=(p['x28'],p['y28'],p['z28'],p['yaw28'],p['pit28'],p['f28']); b=(p['x76'],p['y76'],p['z76'],p['yaw76'],p['pit76'],p['f76']); R=lambda x:(x,p['ya'],.45+p['m']*(p['xa']-x)); r=[]; W1=(1920,1440); W2=(1920,933); L=[]
    def add(n,c,P,u,W,s=6.): e=(proj(c,P,*W)-u)/s; r.extend(e); L.append((n,np.round(e*s,1)))
    def online(n,c,xs,W,pts,s=6.):
        q0,q1=[proj(c,R(x),*W) for x in xs]; d=(q1-q0)/np.linalg.norm(q1-q0)
        for u in pts: e=(np.array(u)-q0)@[-d[1],d[0]]; r.append(e/s); L.append((n,round(e,1)))
    add('A',a,R(p['xa']),(1690,1090),W1); online('ramp28',a,(20,-6),W1,((0,575),(800,808)))
    add('C',a,(p['xc'],p['yc'],p['z2']),(1845,703),W1); add('D',a,(p['xd'],p['yd'],p['zp']),(460,563),W1); add('E',a,(p['xe'],p['yd'],p['zp']),(1616,558),W1)
    add('F1',a,(p['xf1'],p['yf'],p['zf']),(288,517),W1); add('F2',a,(p['xf2'],p['yf'],p['zf']),(428,515),W1); add('G1',a,(p['xg1'],p['yg'],p['zg']),(1170,466),W1); add('G2',a,(p['xg2'],p['yg'],p['zg']),(1588,464),W1)
    add('tip',b,(p['xt'],p['yt'],p['zt']),(115,192),W2); online('ramp76',b,(-20,5),W2,((790,340),(1060,430))); add('f1',b,(p['xf1'],p['yf'],p['zf']),(788,310),W2); add('f2',b,(p['xf2'],p['yf'],p['zf']),(878,310),W2); add('d',b,(p['xd'],p['yd'],p['zp']),(888,338),W2); add('g1',b,(p['xg1'],p['yg'],p['zg']),(1152,303),W2); add('g2',b,(p['xg2'],p['yg'],p['zg']),(1352,310),W2)
    for k,(m,s) in prior.items(): r.append((p[k]-m)/s)
    return (p,L) if full else np.array(r)
s=least_squares(res,[p0[k] for k in N],loss='soft_l1',x_scale=np.maximum(np.abs([p0[k] for k in N]),.1),max_nfev=4000); p,L=res(s.x,True); print(s.cost); print({k:round(float(v),2) for k,v in p.items()}); print(L); print('tip height',.45+p['m']*(p['xa']-p['xt']))
def back(c,u,W,y=None,z=None):
    x0,y0,z0,yaw,pit,f=c; r=(u[0]-W[0]/2)/f; up=(W[1]/2-u[1])/f; cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit); q=cp-up*sp; dz=sp+up*cp; d=np.array([r*cy+q*sy,-r*sy+q*cy,dz]); k=(y-y0)/d[1] if y is not None else (z-z0)/d[2]; return np.round(np.array([x0,y0,z0])+d*k,1)
a=(p['x28'],p['y28'],p['z28'],p['yaw28'],p['pit28'],p['f28']); b=(p['x76'],p['y76'],p['z76'],p['yaw76'],p['pit76'],p['f76']); W1=(1920,1440); W2=(1920,933)
print('76 west edge plane'); [print(u,back(b,u,W2,y=-12.2)) for u in((300,229),(500,262),(640,305),(790,340),(900,376),(1060,430),(215,212),(500,235),(185,255),(400,300),(690,370),(560,340))]
print('76 feet z=0'); [print(u,back(b,u,W2,z=0.)) for u in((345,560),(625,590),(650,595),(400,600),(430,600),(680,590),(455,600),(640,600))]
print('76 far edge corner (290,370) for y'); [print(y,back(b,(290,370),W2,y=y)) for y in(-6,0,6,12)]
print('28 facade plane y=-9.3'); [print(u,back(a,u,W1,y=-9.3)) for u in((1845,735),(1800,740),(1790,905),(1190,740),(925,740),(740,960),(950,960),(100,1100),(1185,1000),(1810,990),(1810,1140),(0,700))]
print('28 3F plane y=-4.5'); [print(u,back(a,u,W1,y=-4.2)) for u in((460,625),(1616,620),(520,640),(1120,625),(1120,700),(670,700),(1575,625),(1575,690),(518,455),(634,455),(650,473),(768,473),(784,451),(902,451),(941,451),(1058,451),(1095,430),(1172,430),(1208,451),(1326,451),(1362,470),(1422,470),(1455,443),(1531,443))]
print('28 ramp plane'); [print(u,back(a,u,W1,y=-12.6)) for u in((0,660),(0,575),(400,775),(1000,960),(1500,1110),(1200,1130),(1140,1080),(1310,1040),(715,850),(660,1060),(340,1060),(440,770),(180,700),(260,1050),(130,680),(180,680),(495,770),(566,785),(618,808),(655,812))]
