# joint solve of cameras h1,h2,h3 and the shared lines of the garden front; axes x east along the front, y into the building, z up
import numpy as np,json,sys,os
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
def c(o,s): return lambda u,v:(o[0]+u/s,o[1]+v/s)
c1=c((380,320),1.8); c2=c((1180,140),2.2); c3=c((760,240),1.6); c4=c((0,300),2.2); c5=c((0,280),1.9); c6=c((980,380),2.0); c7=c((240,340),1.8)
# name: (x key, y key, z key, {photo: pixel})
P=[('ax0','w','as',dict(h1=c1(605,588),h3=c5(1335,812))),('ax1','w','as',dict(h1=c1(890,583),h3=c5(1674,824))),('axm','w','at',dict(h1=c1(748,418),h3=c5(1504,612))),
('dx0','d','dt',dict(h1=c1(688,618),h3=c5(1411,855))),('dx1','d','dt',dict(h1=c1(824,618),h3=c5(1575,857))),('dx0','d','db',dict(h3=c5(1408,1092))),('dx1','d','db',dict(h3=c5(1575,1090))),
('f0','g','wb',dict(h1=c1(628,383),h3=c5(1338,548))),('f1','g','wb',dict(h1=c1(896,373),h3=c5(1652,580))),('f0','g','wt',dict(h1=c1(628,263),h3=c5(1338,400))),('f1','g','wt',dict(h1=c1(896,250),h3=c5(1652,440))),
('t0','g','wb',dict(h1=c1(942,365),h3=c5(1705,583),h2=c4(8,480))),('t1','g','wb',dict(h1=c1(1078,362),h3=c5(1832,593),h2=c4(252,487))),('t0','g','wt',dict(h1=c1(942,243),h3=c5(1705,447),h2=c4(18,298))),('t1','g','wt',dict(h1=c1(1078,235),h3=c5(1835,460),h2=c4(266,308))),
('s0','g','wb',dict(h1=c1(1125,362),h2=c4(337,493),h3=c6(20,430))),('s1','g','wb',dict(h1=c1(1220,358),h3=c6(98,438))),('s0','g','wt',dict(h1=c1(1127,236),h2=c4(345,317),h3=c6(20,300))),('s1','g','wt',dict(h1=c1(1220,232),h2=c4(500,325),h3=c6(98,308))),
('p0','g','wt',dict(h1=c1(1267,228),h2=c4(572,330),h3=c6(148,315))),('p1','g','wt',dict(h1=c1(1465,217),h2=c4(860,340),h3=c6(300,332))),('p1','g','wb',dict(h1=c1(1465,350),h2=c4(855,508),h3=c6(300,455))),
('l0','g','wb',dict(h1=c1(238,398))),('l1','g','wb',dict(h1=c1(308,396))),('l0','g','wt',dict(h1=c1(244,290))),('m0','g','wb',dict(h1=c1(348,393))),('m1','g','wb',dict(h1=c1(420,391))),('m0','g','wt',dict(h1=c1(352,284))),('n0','g','wb',dict(h1=c1(462,388))),('n1','g','wb',dict(h1=c1(578,384))),('n0','g','wt',dict(h1=c1(464,276))),
('bx0','w','bb',dict(h1=c1(130,418))),('bx1','w','bb',dict(h1=c1(1475,366),h2=c4(865,537),h3=c6(327,482))),
('cx','cy','so',dict(h1=c1(1628,145),h2=c4(1085,275),h3=c6(410,290))),('cx','cy','cb',dict(h1=c1(1642,785),h2=c4(1055,1080),h3=c6(425,890))),
('ex','ey','ez',dict(h1=c1(1812,112),h2=c4(1325,258),h3=c6(637,288))),('rx','ry','rz',dict(h1=c1(1010,80),h2=c4(180,72),h3=c5(1177,215))),
('Tx0','Ty0','Tz',dict(h1=c2(930,80),h2=c3(80,32),h3=c6(655,40))),('Tx1','Ty0','Tz',dict(h1=c2(1247,43),h2=c3(258,45),h3=c6(780,68))),('Tx0','Ty1','Tz',dict(h1=c2(850,250),h2=c3(25,130),h3=c6(445,118))),
('Tx0','Ty0','Bz',dict(h1=c2(988,806),h2=c3(80,512))),('Tx1','Ty0','Bz',dict(h1=c2(1281,797),h2=c3(244,514))),
('Tx1','u','Bz2',dict(h2=c3(247,514),h3=c6(805,530))),('ux1','u','Bz2',dict(h2=c3(1040,533),h3=c6(1315,572))),
('u0','ug','uwt',dict(h2=c3(318,408),h3=c6(848,430))),('u1','ug','uwb',dict(h2=c3(495,515),h3=c6(965,540))),('u2','ug','uwt',dict(h2=c3(584,420),h3=c6(1020,450))),('u3','ug','uwb',dict(h2=c3(747,520),h3=c6(1120,552))),('u4','ug','uwt',dict(h2=c3(828,430),h3=c6(1172,468))),('u5','ug','uwb',dict(h2=c3(985,528),h3=c6(1258,565))),
('ue0','ue','uez',dict(h1=c2(1112,530),h2=c3(172,333))),('ue1','ue','uez',dict(h2=c3(1190,383),h3=c6(1448,438))),
('v1','v','vb',dict(h2=c3(1333,563),h3=c6(1410,607))),
('k0','k','kt',dict(h2=c3(1033,690),h3=c6(1311,737))),('k1','k','kt',dict(h2=c3(1243,690),h3=c6(1437,737))),('k2','k','kt',dict(h2=c3(1436,690),h3=c6(1549,737))),('k3','k','kt',dict(h2=c3(1620,690),h3=c6(1652,740))),('k4','k','kt',dict(h2=c3(1783,690),h3=c6(1745,742))),
('k0','k','kb',dict(h2=c3(1037,832),h3=c6(1313,838))),('k1','k','kb',dict(h2=c3(1249,826),h3=c6(1440,838))),('k2','k','kb',dict(h2=c3(1445,811),h3=c6(1553,846))),
('ge','gy','gz',dict(h2=(1916,652),h3=c6(1838,716))),
('px0','py','pb',dict(h2=c3(832,682),h3=c6(1196,707))),('px0','py','pw',dict(h2=c3(838,842),h3=c6(1206,838)))]
P+=[('Tx0','Ty0','Tz',dict(h4=c7(605,125))),('Tx1','Ty0','Tz',dict(h4=c7(667,65))),('Tx1','Ty1','Tz',dict(h4=c7(850,108))),('ux1','u','Bz2',dict(h4=c7(1136,430))),('ux1','v','vb',dict(h4=c7(1430,478))),
('u0','ug','uwb',dict(h4=c7(625,583))),('u1','ug','uwb',dict(h4=c7(708,558))),('u2','ug','uwb',dict(h4=c7(765,530))),('u3','ug','uwb',dict(h4=c7(868,492))),('u5','ug','uwb',dict(h4=c7(1105,410))),
('v2','vg','uwb',dict(h4=c7(1495,443),h2=c3(1150,556))),('v3','vg','uwb',dict(h4=c7(1740,375),h2=c3(1272,558))),
('k0','k','kt',dict(h4=c7(1138,770))),('k1','k','kt',dict(h4=c7(1522,718))),('k0','k','kb',dict(h4=c7(1131,1066))),('k1','k','kb',dict(h4=c7(1510,1110))),
('cx','cy','so',dict(h4=c7(312,545))),('cx','cy','cb',dict(h4=c7(243,1030))),('ex','ey','ez',dict(h4=c7(216,490))),
('ue1','ue','uez',dict(h4=c7(1085,8))),('ue0','ue','uez',dict(h4=c7(418,443))),('px0','py','pb',dict(h4=c7(888,752))),('px0','py','pw',dict(h4=c7(858,1035))),('px0','pr','pw',dict(h4=c7(1085,1055))),
('sk0','gy','gz',dict(h4=c7(700,747),h2=c3(560,676))),('sk1','gy','gz',dict(h4=c7(1500,612),h2=c3(1060,674))),
('pl1','plf','plt',dict(h4=c7(160,712),h2=c4(1258,592),h1=c1(1787,390))),('pl0','plf','plt',dict(h4=c7(73,705),h2=c4(1090,595),h1=c1(1660,400))),('pl1','plf','plb',dict(h4=c7(155,803),h2=c4(1265,745),h1=c1(1797,512))),
('Tx0','bal','balt',dict(h4=c7(522,687),h1=c2(925,850),h2=c4(1722,598))),('Tx0','bal','balb',dict(h1=c2(925,935),h2=c4(1722,668))),
('lk1','lk','lkt',dict(h1=c2(880,758),h2=c4(1693,512),h4=c7(535,592)))]
fix=dict(w=0.,as_=None); 
keys=sorted({('x',a) for a,_,_,_ in P}|{('y',b) for _,b,_,_ in P}|{('z',d) for _,_,d,_ in P}); keys=[k for k in keys if k not in(('y','w'),('z','bb'),('x','axm'),('x','cx'))]
ix={k:i for i,k in enumerate(keys)}; OLD=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/cn_cam.npy'); KEY3=[('x', 'Tx0'), ('x', 'Tx1'), ('x', 'ax0'), ('x', 'ax1'), ('x', 'bx0'), ('x', 'bx1'), ('x', 'dx0'), ('x', 'dx1'), ('x', 'ex'), ('x', 'f0'), ('x', 'f1'), ('x', 'ge'), ('x', 'k0'), ('x', 'k1'), ('x', 'k2'), ('x', 'k3'), ('x', 'k4'), ('x', 'l0'), ('x', 'l1'), ('x', 'm0'), ('x', 'm1'), ('x', 'n0'), ('x', 'n1'), ('x', 'p0'), ('x', 'p1'), ('x', 'px0'), ('x', 'rx'), ('x', 's0'), ('x', 's1'), ('x', 't0'), ('x', 't1'), ('x', 'u0'), ('x', 'u1'), ('x', 'u2'), ('x', 'u3'), ('x', 'u4'), ('x', 'u5'), ('x', 'ue0'), ('x', 'ue1'), ('x', 'ux1'), ('x', 'v1'), ('y', 'Ty0'), ('y', 'Ty1'), ('y', 'cy'), ('y', 'd'), ('y', 'ey'), ('y', 'g'), ('y', 'gy'), ('y', 'k'), ('y', 'py'), ('y', 'ry'), ('y', 'u'), ('y', 'ue'), ('y', 'ug'), ('y', 'v'), ('z', 'Bz'), ('z', 'Bz2'), ('z', 'Tz'), ('z', 'as'), ('z', 'at'), ('z', 'cb'), ('z', 'db'), ('z', 'dt'), ('z', 'ez'), ('z', 'gz'), ('z', 'kb'), ('z', 'kt'), ('z', 'pb'), ('z', 'pw'), ('z', 'rz'), ('z', 'so'), ('z', 'uez'), ('z', 'uwb'), ('z', 'uwt'), ('z', 'vb'), ('z', 'wb'), ('z', 'wt')]; V='h1 h2 h3 h4'.split(); n=len(keys)
CX=22.0  # metres from the arch axis (x=0) to ... replaced by scale prior below
def unpack(p):
    f=p[0]; C={v:p[1+6*i:7+6*i] for i,v in enumerate(V)}; return f,C,p[1+6*len(V):]
def val(q,ax,k):
    if (ax,k)==('y','w'): return 0.
    if (ax,k)==('z','bb'): return 3.75
    if (ax,k)==('x','axm'): return (q[ix['x','ax0']]+q[ix['x','ax1']])/2
    if (ax,k)==('x','cx'): return 12.0
    return q[ix[ax,k]]
LAB=[(v,a,b,d,uv) for a,b,d,o in P for v,uv in o.items()]; UV=np.array([l[4] for l in LAB]); CI=np.array([V.index(l[0]) for l in LAB]); PI=[]; 
_uni={}; [ _uni.setdefault((l[1],l[2],l[3]),len(_uni)) for l in LAB]; PI=np.array([_uni[(l[1],l[2],l[3])] for l in LAB]); UN=list(_uni)
def res(p,full=False):
    f,C,q=unpack(p); X=np.array([[val(q,'x',a),val(q,'y',b),val(q,'z',d)] for a,b,d in UN]); Q=np.array([C[v] for v in V]); R=Ro.from_euler('zxy',Q[:,3:]).as_matrix(); d=np.einsum('nij,ni->nj',R[CI],X[PI]-Q[CI,:3]); y=np.where(d[:,1]>.5,d[:,1],.5)
    e=np.c_[960+f*d[:,0]/y,540-f*d[:,2]/y]-UV
    if full: return [(*l[:4],x.round(1)) for l,x in zip(LAB,e)]
    g=lambda ax,k:val(q,ax,k); r=list((e/2.).ravel())+[(f-1307)/20,(g('y','g')-.10)/.05,(g('y','d')-.35)/.1,(g('y','ug')-g('y','u')-.15)/.05,(g('y','vg')-g('y','v')-.12)/.05]+[C[v][5]/.05 for v in V]; return np.array(r)
def start():
    q=np.zeros(n); gx=dict(ax0=-2,ax1=2,dx0=-.9,dx1=.9,f0=-2,f1=2,t0=2.6,t1=4.6,s0=5.2,s1=6.5,p0=7,p1=9.8,l0=-9,l1=-8,m0=-7,m1=-6,n0=-5,n1=-3,bx0=-11,bx1=10,ex=14.5,rx=3,Tx0=18,Tx1=21.5,ux1=36,u0=22.5,u1=25.5,u2=27,u3=30,u4=31.5,u5=34.5,ue0=20,ue1=37.5,v1=42,k0=35,k1=39,k2=43,k3=47,k4=51,ge=53,px0=32,v2=42,v3=44,sk0=30,sk1=36,pl0=12,pl1=12.8,lk1=16)
    gy=dict(g=.1,d=.35,cy=-1,ey=-2,ry=8,Ty0=3,Ty1=6,u=3,ug=3.15,ue=1.5,v=5,k=1.5,gy=0,py=2.5,vg=5.2,pr=5,plf=-1.5,bal=2,lk=4); gz=dict(at=3.6,dt=1.8,db=-.3,wb=3.9,wt=5.6,so=6.3,cb=-.4,ez=6.4,rz=9,Tz=11,Bz=3.8,Bz2=3.8,uwb=3.9,uwt=5.6,uez=6.4,vb=3.8,kt=2.6,kb=0,gz=2.7,pb=2.6,pw=0,plt=3.4,plb=2.6,balt=3.9,balb=3.3,lkt=4.7); gz['as']=1.8
    for (ax,k),i in ix.items(): q[i]={'x':gx,'y':gy,'z':gz}[ax][k]
    return np.r_[1307,5,-24,1.6,0,.0,0,14,-22,1.6,-.5,.05,0,-2,-18,1.4,-.35,.05,0, 36,-10,1.5,.9,.25,.05,q]
x0=start()
if os.path.exists(OLD):
    o=np.load(OLD); x0[:19]=o[:19]
    import importlib.util; k3=[k for k in keys if k in KEY3]; [x0.__setitem__(25+ix[k],o[19+KEY3.index(k)]) for k in k3]
    best=None
    for ex in((36,-6,1.4,.9,.2,0),(30,-8,1.4,.8,.25,0),(26,-7,1.2,.6,.3,0),(40,-5,1.2,1.1,.2,0),(34,-4,1.2,1.2,.25,0),(28,-4,1.2,1.0,.3,0)):
        x=x0.copy(); x[19:25]=ex; m=np.arange(19,25); t=least_squares(lambda z:res(np.r_[x[:19],z,x[25:]]),x[m],loss='soft_l1',max_nfev=80); 
        if best is None or t.cost<best[0]: best=(t.cost,t.x)
    print('h4 first',round(best[0],1),best[1].round(2)); x0[19:25]=best[1]
s=least_squares(res,x0,loss='soft_l1',x_scale='jac',max_nfev=150); f,C,q=unpack(s.x)
if __name__=='__main__':
    print('cost',round(s.cost,1),'f',round(f,1)); [print(v,C[v][:3].round(2),np.degrees(C[v][3:]).round(2)) for v in V]
    for ax in 'xyz': print(ax,{k[1]:round(float(q[i]),2) for k,i in ix.items() if k[0]==ax})
    L=res(s.x,True); E=np.array([np.hypot(*l[4]) for l in L]); print('px rms',np.sqrt((E**2).mean()).round(2),'max',E.max()); [print(l) for l,e in zip(L,E) if e>5]
    np.save(sys.argv[0].replace('.py','.npy'),s.x)
