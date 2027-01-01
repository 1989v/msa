import numpy as np,os
from scipy.optimize import least_squares
S=os.environ['S']
G=[((-36,26,.7),(1286,780)),((-62,89,1),(1300,944)),((125,-47,.6),(867,573)),((-51,12,1),(1385,778)),((-55,26,1),(1385,804)),((150,-107,1.5),(903,517)),((-29,-151,1),(1508,561)),((-52,88,.6),(1250,934)),((97,-53,.6),(958,583)),((54,119,1),(632,803)),((6,160,1),(628,1003)),((-12,-205,1),(1490,540))]
# extreme left of three curved shores: the curve is known, the point on it is not
SH=[(np.array([(29,-39),(29.5,-34),(29.5,-28),(29,-19),(26,-8),(24,-3),(22,1),(20,5),(15,12)]),1096),(np.array([(-29,40),(-28,48),(-28,54),(-28,62),(-29,66),(-30,70),(-34,76),(-37,79)]),1168),(np.array([(110,84.5),(119,83),(123,82),(126,79),(129,74),(133,66),(137,50),(143,22)]),531),(np.array([(185,-36),(193,-36.5),(200,-38.5),(205,-42),(208,-46),(209.5,-50),(210,-55)]),661)]
def left(q):
    o=[]
    for c,x in SH:
        s=np.linspace(0,len(c)-1,80); C=np.c_[[np.interp(s,range(len(c)),c[:,k]) for k in(0,1)]].T; o.append((proj(q,np.c_[C,np.full(80,.5)])[:,0].min()-x))
    return np.array(o)
A=np.array([g for g,_ in G],float); B=np.array([p for _,p in G],float)
def proj(q,P):
    P=np.atleast_2d(P); x,y,z,yaw,pit,rol,f,cx,cy=q; d=P-[x,y,z]; c,s=np.cos(yaw),np.sin(yaw); f0=np.array([s*np.cos(pit),c*np.cos(pit),np.sin(pit)]); r=np.array([c,-s,0]); u=np.cross(r,f0)
    r,u=r*np.cos(rol)+u*np.sin(rol),u*np.cos(rol)-r*np.sin(rol); w=d@f0; return np.c_[cx+f*(d@r)/w,cy-f*(d@u)/w]
def high(px,xy):
    zs=np.linspace(-3,40,4301); P=proj(Q,np.c_[np.full(4301,xy[0]),np.full(4301,xy[1]),zs]); i=np.argmin(abs(P[:,1]-px[1])); return zs[i],P[i,0]-px[0]
if __name__=='__main__':
    o=least_squares(lambda q:np.r_[(proj(q,A)-B).ravel(),left(q),(q[7]-800)/40,(q[8]-561)/40],[-132,270,110,np.radians(138),-.25,-.04,1366,800,561],loss='soft_l1',f_scale=4,x_scale=[50,50,20,.2,.1,.05,300,100,100]); q=o.x
    print('camera',q[:3].round(1),'yaw',np.degrees(q[3]).round(1),'pitch',np.degrees(q[4]).round(1),'roll',np.degrees(q[5]).round(2),'f',q[6].round(0)); print('px err',np.hypot(*(proj(q,A)-B).T).round(1)); print('left',left(q).round(1),'centre',q[7:].round(0)); np.save(S+'/sc/cam2.npy',q)
Q=np.load(S+'/sc/cam2.npy') if os.path.exists(S+'/sc/cam2.npy') else None
if __name__=='__main__':
    def fit(line,obs,n):  # heights along a path whose plan is known, from where its picture runs
        pass
    for n,p,xy in (('bonghwa top N',(790,603),(97,48)),('bonghwa top S',(706,619),(92,30)),('inje top',(1250,645),(-12,-8)),('haeryong top',(1045,517),(90,-82)),('angmu top',(833,523),(147,-60)),('nanbong top',(1268,836),(-46,61)),('fan rim',(920,478),(163,-127)),('fan rim2',(1000,495),(122,-129)),('gazebo top',(1383,752),(-51,12)),('P crest left',(610,664),(125,45)),('Q left',(655,645),(116,43)),('P2 left',(682,634),(109,45)),('grove west',(1386,549),(0,-130)),('inje neck',(1276,612),(-1,-45)),('angmu neck',(735,529),(185,-46)),('bridge north end',(652,793),(56,113)),('bridge mid',(790,742),(48,75)),('bridge w',(873,700),(55,46)),('bridge isl',(884,640),(84,2))): print(n,[round(float(v),1) for v in high(p,xy)])
