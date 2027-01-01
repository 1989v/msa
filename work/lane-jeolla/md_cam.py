"""camera of the photo taken from Namsan and the sizes of the cathedral it shows, solved together
u along the nave from the west buttress, d towards the south, z up"""
import numpy as np
from scipy.optimize import least_squares
A=lambda x,y:(x/2.1333+346.9,y/2.1333+56.25); B=lambda x,y:(x/2.1333+1012.5,y/2.1333+525)
# name: (pixel, function of the structure s)
N=['ut','hn','ai','T','zg','zf','th','uT','ze','za','zt','zc','zk','ua','p','u1','zb','rc']
S0=dict(ut=4.45,hn=5.3,ai=11.1,T=13.8,zg=23.6,zf=19.8,th=4.7,uT=46.7,ze=19.,za=9.2,zt=13.3,zc=31.,zk=21.9,ua=56.5,p=5.1,u1=11.9,zb=0.,rc=3.6)
O=[(A(220,190),lambda s:(s['ut'],0,46.7),1.),(A(65,888),lambda s:(s['ut']-s['rc']-.3,s['rc']+.3,s['zc']),1),(A(371,888),lambda s:(s['ut']+s['rc']+.3,s['rc']+.3,s['zc']),1),(A(218,1250),lambda s:(s['ut'],s['rc'],s['zk']),1),
 (A(380,1148),lambda s:(s['ut']+3.95,0,23.43),1),(B(910,158),lambda s:(s['ua'],0,23.43),1),(B(400,161),lambda s:(s['uT'],0,23.43),1.5),(B(515,266),lambda s:(s['uT'],s['T']+.1,s['zg']),1.5),(B(302,48),lambda s:(s['uT'],-s['T']-.1,s['zg']),1.5),
 (B(325,415),lambda s:(s['uT']-s['th'],s['T'],s['zf']),1),(B(698,415),lambda s:(s['uT']+s['th'],s['T'],s['zf']),1),(B(215,374),lambda s:(s['uT']-s['th'],s['hn']+.3,s['ze']),1),
 (B(600,1200),lambda s:(s['uT']+2.4,s['T'],.75),1),(B(20,1165),lambda s:(35.,s['ai'],.75),1),(A(440,1812),lambda s:(9.7,s['ai']+.3,s['za']),1),(A(440,1600),lambda s:(9.7,s['hn'],s['zt']),1),(B(40,802),lambda s:(35.2,s['ai']+.3,s['za']),1),(A(450,1370),lambda s:(10.,s['hn']+.3,s['ze']),1)]
for i,x in enumerate((592,690,787,883,979,1073)): O.append(((x,None),(lambda i:lambda s:(s['u1']+i*s['p'],s['hn'],16.))(i),1))
for i,x in enumerate((591.6,691.5,791.4,888,986)): O.append(((x,None),(lambda i:lambda s:(s['u1']+i*s['p'],s['ai'],7.))(i),1))
def proj(c,P):
    cu,cd,cz,f,yaw,pit,px,py=c; q=np.array(P,float)-[cu,cd,cz]; a=np.array([np.cos(yaw),np.sin(yaw),0]); fw=np.array([np.sin(yaw)*np.cos(pit),-np.cos(yaw)*np.cos(pit),-np.sin(pit)]); r=np.array([np.cos(yaw),np.sin(yaw),0]); up=np.cross(r,fw); up=up if up[2]>0 else -up
    w=q@fw; return px+f*(q@r)/w,py-f*(q@up)/w
def res(v):
    c=v[:8]*SC; s=dict(zip(N,v[8:])); e=[]
    for (x,y),fn,w in O:
        X,Y=proj(c,fn(s)); e.append((X-x)*w); y is not None and e.append((Y-y)*w)
    e+=[(s[k]-S0[k])*G.get(k,1.) for k in N]+[(s['T']-13.8)*4,(c[6]-900)/300,(c[7]-697)/300,(c[4])*5]; return np.array(e)
G=dict(ai=8.,hn=8.,rc=8.,zb=20,ze=2.,za=1.)
SC=np.array([10,100,10,1000,.1,.1,100,100.]); best=None
for D in(150,250,400,700):
    x0=np.r_[np.array([30,D,D*.25+20,19*D,0,.22,900,697])/SC,[S0[k] for k in N]]; r=least_squares(res,x0,max_nfev=4000); print(D,round(r.cost,1)); best=r if best is None or r.cost<best.cost else best
v=best.x; c=v[:8]*SC; s=dict(zip(N,v[8:])); print('camera',c.round(3)); print({k:round(float(x),2) for k,x in s.items()})
for (x,y),fn,w in O: X,Y=proj(c,fn(s)); print(np.round((x,y or 0),0),np.round((X-x,(Y-y) if y else 0),1),np.round(fn(s),1))
np.savez(__file__.replace('.py','.npz'),c=c)
print('--- u from x on a plane d')
def u_at(x,d,z):
    lo,hi=-10,90
    for _ in range(50):
        m=(lo+hi)/2
        if proj(c,(m,d,z))[0]<x: lo=m
        else: hi=m
    return m
def z_at(u,d,y):
    lo,hi=-10,60
    for _ in range(50):
        m=(lo+hi)/2
        if proj(c,(u,d,m))[1]>y: lo=m
        else: hi=m
    return m
for n,x,d,z in(('choir win',857,4.9,16),('choir pil',787,5.1,16),('choir corner pil',945,5.3,16),('apse win l',970,4.5,15),('apse win r',1003,4.5,15),('apse pier l',1050,3,15),('apse eave end',1118,0,19),('caisle w1',745,11.2,7),('caisle butt',825,11.6,7),('caisle w2',890,11.2,7),('caisle end',985,9,11),('ring end d0',1270,0,0),('ring end d10',1270,10,0),('ring end d13',1270,13,0),('tr butt l',250,14,10),('tr butt r',722,14,10),('tr wall l',300,14,10),('tr wall r',680,14,10),('annex l',62,13.4,5),('annex door',165,13.4,2)): X=B(x,0)[0]; print(n,round(u_at(X,d,z),2))
for n,x,y,u,d in(('aisle hood apex',0,1840,12,11.2),('aisle roundel',0,1865,12,11.2),('aisle lancet top',0,1895,12,11.2),('cler apex',0,1405,12,4.9),('cler roundel',0,1440,12,4.9),('cler lancet',0,1468,12,4.9),('cler sill',0,1568,12,4.9),('dormer base',0,1750,12,8.2),('dormer apex',0,1685,12,8.2),('turret eave',0,1315,7.8,5.4),('turret tip',0,1172,7.8,5.4),('turret string',0,1515,7.8,5.4),('tower string1',0,1852,4.5,3.5),('win sill',0,1802,4.5,3.5),('win apex',0,1412,4.5,3.5),('string2',0,1340,4.5,3.5),('string3',0,1157,4.5,3.5),('louvre sill',0,1140,4.5,3.5),('louvre apex',0,950,4.5,3.5),('deck',0,888,4.5,3.8),('kiosk ledge',0,740,4.5,3.6),('gable',0,655,4.5,3.4),('pinn',0,560,2.,2.6),('lucarne',0,490,4.5,1.5)): print(n,round(z_at(u,d,A(0,y)[1]),2))
for n,y,u,d in(('tr hood apex',595,45,13.9),('tr rose',650,45,13.9),('tr roundel',708,45,13.9),('tr lancet',735,45,13.9),('tr sill',962,45,13.9),('tr pinn',345,40,14.2),('tr pier',450,40,14.2),('annex eave',912,37.7,13.6),('annex rose',975,37.7,13.3),('annex door apex',1060,37.7,13.3),('annex base',1225,37.7,13.3),('choir win apex',410,54,4.9),('choir win sill',570,54,4.9),('caisle eave',800,55,11.4),('caisle top',595,55,4.9),('caisle win apex',830,55,11.2),('caisle win sill',972,55,11.2),('ring roof top',985,59,11),('ring eave',1065,60,14),('ring base',1235,64,10),('ring base14',1235,60,14),('choir pinn',270,57,5.4),('caisle pinn',670,54,11.6)): print(n,round(z_at(u,d,B(0,y)[1]),2))
