import numpy as np
from scipy.optimize import least_squares
# photo 13 (1280x894): f, centre
f=35/36*6240*1280/5070; cx,cy=640,447
def solve(pts,f,cy,hc=1.55):
    def F(q):
        D,p,zf=q; return [ (D-r)*np.tan(p+np.arctan((cy-y)/f))+hc-(zf+z) for y,r,z in pts]
    return least_squares(F,[40,.1,1.5])
r=solve([(748,6.2,0),(604,6.6,4.15),(100,.3,18.9)],f,cy); D,p,zf=r.x; print('13: D',D,'pitch',np.degrees(p),'foot',zf,'err',r.fun)
def w(px,y,dep): # width in metres of px at depth D-dep, at image row y
    return px/f*(D-dep)/np.cos(p+np.arctan((cy-y)/f))*np.cos(np.arctan((cy-y)/f))
def z(y,dep): return (D-dep)*np.tan(p+np.arctan((cy-y)/f))+1.55-zf
for n,x0,x1,y,dep in(('lotus',350,918,604,0),('neck of pedestal (relief band)',392,882,680,0),('lower lotus',378,880,735,0),('knees',395,880,545,2.5),('shoulders',482,792,340,0),('elbows',474,811,470,1),('waist',540,700,440,1),('head',566,700,175,.8),('face',578,690,200,1.2),('halo',508,766,190,-1),('neck',586,676,290,.5),('ears',566,706,230,.3)): print(n,'w',round(w(x1-x0,y,dep),2),'centre',round(w((x0+x1)/2-640,y,dep),2),'z',round(z(y,dep),2))
for n,y,dep in(('halo tip',50,-1),('halo spike',25,-1),('halo bottom',290,-1),('ushnisha top',100,.3),('hairline',152,1.6),('brow',188,1.9),('eyes',190,1.9),('nose tip',222,2.3),('mouth',235,2.1),('chin',280,1.8),('neck base',305,1.2),('shoulder top',300,0),('navel drape',470,1.5),('hand L (on knee) top',470,4),('fingers end',552,5),('left palm',490,4),('knee top',500,4),('knee bottom',590,5.2),('lotus rim top',595,6.6),('lotus petal tip lower',636,6.3),('relief top',642,6),('relief bottom',694,6),('lower lotus top',710,6.1),('foot',748,6.3),('plinth',775,7)): print(n,'z',round(z(y,dep),2))
