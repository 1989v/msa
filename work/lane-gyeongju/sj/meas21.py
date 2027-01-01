"""stones of photograph 21, foot of each in pixels of m/L21.jpg"""
import numpy as np
X,Y,Z,YAW,P,F_=360.4,188.9,3.5,151.86,1.,1399.6
def at(u,v): a,b=np.radians(YAW),np.radians(P); f=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]); r=np.array([np.sin(a),-np.cos(a),0]); d=f+r*(u-960)/F_-np.cross(r,f)*(v-720)/F_; t=-Z/d[2]; return np.array([X,Y])+d[:2]*t,t
# foot x, foot y, width, height, bare stone, in the water or not (1, 0)
C=[(1355,1368,160,80,.1,1),(1640,1042,66,26,.1,1),(1856,1044,128,34,.05,1),(1835,1230,112,54,.25,1),(1890,1238,66,36,.15,1),(1900,1178,46,24,0.,1),(1685,1350,92,52,.1,1),(1790,1344,66,46,.05,1),(1880,1334,80,32,.1,1),(1512,1346,90,32,.1,1),(1415,1368,70,40,.05,1),(1905,1284,40,26,.1,1),(790,1192,54,20,.35,1),(990,1432,54,28,.05,1),(1250,1052,50,10,.2,1),(1520,1388,44,20,.3,1),(1690,1386,54,18,.3,1),(1560,1312,56,22,.1,1),(1650,1438,80,24,.4,1),(1440,1308,80,22,.3,1),(1900,964,34,10,0.,1),(1808,896,28,8,0.,1),(1750,1096,44,8,0.,1),(1620,1160,40,10,0.,1)]
def stones():
    r=np.random.default_rng(4); out=[]
    for u,v,w,h,t,sea in C: p,d=at(u,v); W=w/F_*d*1.1; out.append((*p,-.10 if h>14 else -.16,W,W*r.uniform(.6,.9),max(h/F_*d*1.3,.2)+.1,YAW-90+r.uniform(-16,16),t,sea))
    for _ in range(46):   # the ones that hardly break the surface
        p=np.array([355.-r.uniform(0,16)**1.05,r.uniform(178,214)]); w=r.uniform(.35,1.1); out.append((*p,-.16,w,w*r.uniform(.55,.9),r.uniform(.20,.36),r.uniform(0,180),.1,0))
    return out
if __name__=='__main__':
    for s in stones()[:24]: print([round(float(v),2) for v in s])
