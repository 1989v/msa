"""gatefit.py : 푼 카메라로 문(어수문 모양)의 치수를 사진 화소에서 읽는다"""
import numpy as np, palcam as q; from scipy.optimize import least_squares
c=np.array([-36.087,-8.004,7.225,.363,-.150,2016.3]); pj=lambda X:q.proj(c,X)[0]
def r(v):
    x0,y0,a,b,zc,rr,zr,zp=v; return np.r_[pj((x0-b,y0-a,zc))-(742,392),pj((x0+b,y0-a,zc))-(962,322),pj((x0,y0-rr,zr))-(636,200),pj((x0,y0+rr,zr))-(236,200),(x0+20.3)*25,(y0-2.8)*25]
s=least_squares(r,[-20.3,2.8,3.8,3,5.3,2,7,0]).x; print('x0 y0 halfwidth halfdepth zcorner halfridge zridge',s.round(2)[:7]); x0,y0=s[:2]
ray=lambda u,v:(lambda d:d/np.linalg.norm(d))(np.array([np.cos(c[3])*np.cos(c[4]),np.sin(c[3])*np.cos(c[4]),np.sin(c[4])])+(u-900)/c[5]*np.array([np.sin(c[3]),-np.cos(c[3]),0])-(v-506)/c[5]*np.cross([np.sin(c[3]),-np.cos(c[3]),0],[np.cos(c[3])*np.cos(c[4]),np.sin(c[3])*np.cos(c[4]),np.sin(c[4])]))
def atx(u,v,x): d=ray(u,v); return (c[:3]+d*(x-c[0])/d[0]).round(2)[1:]
for n,u,v in(('left post L',248,760),('left post R',325,760),('right post L',572,760),('right post R',640,760),('door L',326,800),('door l-in',396,800),('door r-in',510,800),('door r-out',570,800),('post base l',290,925),('beam bottom',450,585),('lattice top',450,530),('beam top',450,490),('beam end L',130,505),('beam end R(front)',690,540),('eave mid',450,452),('head L',285,148),('head R',570,148),('head base',285,205),('door top',360,612),('door bottom',360,938)): print(n,atx(u,v,x0))
for n,u,v in(('rdoor arch L',693,790),('rdoor arch R',935,830),('rdoor apex',858,695),('rdoor post L',745,870),('rdoor post R',925,870),('ldoor apex',60,645),('ldoor R',185,760),('ldoor base',110,895)): print(n,atx(u,v,-20.4))
for n,X in dict(islandpine=(0,0,0)).items(): pass
def atz(u,v,z): d=ray(u,v); return (c[:3]+d*(z-c[2])/d[2]).round(2)[:2]
print('pine foot',atz(1052,548,.5),'rail near posts',[atz(u,v,0) for u,v in((418,722),(508,724),(718,752),(1058,790),(1318,815),(1445,790))],'rail top',[atx(u,v,-13.6) for u,v in((1058,738),(1318,772))]); print('lantern',atz(112,636,0),'grass tuft',atz(1362,775,-.5)); print('canopy',[atx(u,v,.4) for u,v in((1070,420),(1335,440),(1190,350),(1200,455))]); print('pav eaves',[atx(u,v,14.9) for u,v in((1045,330),(1475,320),(1235,250),(1400,250),(1150,455),(1430,470),(1100,265))])
