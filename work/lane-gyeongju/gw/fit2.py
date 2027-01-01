import sys,os,json,numpy as np; sys.path[:0]=[os.environ['S']+'/gw','.']
from fit import *; import terr
SS=json.load(open('../../public/dioramas/tours/tour-2723688.json')); WAY={p['osm']:np.array(p['line'],float).reshape(-1,2)*[1,-1] for p in SS['paths']}
dz=lambda x,y:-12.9-.0039*(x-21.4)+.019*(y+101.4)
D=[((15.4,-50.1),(400,752)),((6.6,-51.7),(517,751)),((36.,-151.2),(615,490)),((27.4,-152.8),(700,490))]; AD=np.array([[x,y,dz(x,y)] for (x,y),_ in D]); BD=np.array([b for _,b in D],float)
def house(q): uf,zf,za,zs,a1=q; return np.array([W(*a) for a in((4.6,0,za),(4.6,12.75,za),(a1,10.85,zf),(a1,1.,zf),(uf,10.85,zf),(uf,1.,zf),(.3,0,zs),(.3,12.75,zs))])
q0=np.array([9.,4.32,8.55,2.7,16.15])
dens=lambda q:np.concatenate([a+(b-a)*np.linspace(0,1,30)[:,None] for a,b in zip(q[:-1],q[1:])])
road=dens(WAY['way/185426014'][:6]); road=np.c_[road,[terr.T(*v) for v in road]]
pa=WAY['way/134198560']; pa=pa[[i for i,v in enumerate(pa) if np.hypot(v[0]+27,v[1]-15)<30]]; pa=dens(pa); pa=np.c_[pa,[terr.T(*v) for v in pa]]
RP=np.array([(160,929),(800,909),(900,920),(1000,933),(1100,958)],float); PP=np.array([(690,1010),(760,1060),(830,1115),(905,1180),(780,1215),(600,1235),(450,1275),(300,1318),(150,1365),(40,1410)],float)
def near(c,L,Q,dh): s=proj(c,L+[0,0,dh]); d=np.hypot(*(s[None]-Q[:,None]).transpose(2,0,1)); k=d.argmin(1); return s[k]-Q
def f(w): c=w[:7]; return np.r_[((proj(c,house(w[9:]))-B)/3).ravel(),((proj(c,AD)-BD)/4).ravel(),(near(c,road,RP,w[7])/6).ravel(),(near(c,pa,PP,w[8])/9).ravel(),(w[:7]-c0)/[10,10,15,8,8,2,500],w[7]/1.,w[8]/1.5,(w[9:]-q0)/[.5,.4,.3,.4,.4]]
best=None
for st in(c0,np.array([-38.22,54.17,30.21,158.41,-19.93,.97,1760.17]),np.array([-36,60,35,158,-21,0,1900.])):
    s=least_squares(f,np.r_[st,0,0,q0],loss='soft_l1'); best=s if best is None or s.cost<best.cost else best
w=best.x; c=w[:7]; print('cost',round(best.cost,1),'camera',c.round(2).tolist(),'dh',w[7:9].round(2).tolist(),'house',w[9:].round(2).tolist()); print('house off',(proj(c,house(w[9:]))-B).round(0).tolist()); print('deck off',(proj(c,AD)-BD).round(0).tolist()); print('road',near(c,road,RP,w[7]).round(0).tolist()); print('path',near(c,pa,PP,w[8]).round(0).tolist())
