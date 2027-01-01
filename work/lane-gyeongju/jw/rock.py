"""the massif of 기암 measured off photo w/002: outlines in pixels of the enlarged crop v7.jpg (x/2.6+300, y/2.6+120), depths along the axis of that view"""
import sys,os,json,numpy as np; sys.path[:0]=[os.environ['S'],os.environ['S']+'/jw']; from solve import ray,axes
import land
J=json.load(open(os.environ['S']+'/jw/ba.json')); CAM=np.array(J['cam']['002']); WH=J['wh']['002']; TURN=49.
E_=np.array([np.cos(np.radians(TURN)),np.sin(np.radians(TURN))]); S_=np.array([E_[1],-E_[0]]); AT=CAM[:2]
DZ=.73   # the measured heights count from the yard, the scene from its centre
def px(X,Y,D):
    o,d=ray(CAM,(300+X/2.6,120+Y/2.6),WH); t=D/(d[:2]@E_); return float(d[:2]@S_*t),float(o[2]+d[2]*t)
def line(D,*q): return [[round(v,1) for v in px(x,y,D)] for x,y in q]
# name, depth the outline is read at, front [height, depth], back, rounding, roughness, outline
W=[('L1',500,[(90,478),(150,484),(195,494)],[(90,524),(170,522),(200,514)],11,.45,[(40,800),(70,670),(95,560),(125,480),(155,395),(180,378),(230,368),(290,355),(335,430),(345,800)]),
 ('L2',486,[(110,464),(165,470),(212,478)],[(110,522),(180,520),(212,508)],11,.35,[(268,760),(282,440),(286,340),(318,266),(352,254),(440,262),(490,285),(516,400),(524,760)]),
 ('A',448,[(100,430),(135,433),(150,437),(205,443)],[(100,484),(180,484),(215,474)],12,.30,[(436,760),(450,530),(465,420),(490,290),(520,215),(552,165),(590,142),(640,135),(668,160),(700,300),(716,440),(722,760)]),
 ('A2',436,[(100,424),(150,428),(178,436)],[(100,462),(180,462)],7,.9,[(585,760),(592,520),(598,430),(612,388),(634,325),(660,318),(684,350),(692,470),(700,760)]),
 ('B',438,[(100,421),(160,425),(190,430),(218,436)],[(100,482),(190,482),(220,472)],11,.75,[(668,760),(660,420),(662,250),(664,112),(690,90),(740,76),(795,105),(825,165),(845,230),(862,330),(876,420),(884,520),(890,760)]),
 ('B2',428,[(100,414),(150,418),(176,426)],[(100,455),(180,455)],6,1.,[(684,760),(692,470),(694,372),(716,338),(770,342),(790,400),(797,500),(800,760)]),
 ('C',452,[(100,440),(160,444),(205,450)],[(100,494),(190,492),(210,482)],11,.35,[(790,800),(796,420),(806,300),(832,184),(900,174),(965,177),(1000,194),(1040,260),(1070,310),(1086,370),(1098,430),(1090,800)]),
 ('C2',442,[(90,428),(150,433),(180,443)],[(90,470),(185,468)],12,.45,[(872,860),(880,420),(890,358),(925,332),(985,320),(1030,345),(1060,400),(1076,470),(1078,600),(1074,860)]),
 ('D',424,[(85,409),(130,412),(165,418)],[(85,446),(150,445),(170,438)],9,.45,[(1056,880),(1072,600),(1082,490),(1100,430),(1145,399),(1195,435),(1212,470),(1220,560),(1232,640),(1238,880)]),
 ('E1',432,[(80,420),(140,424)],[(80,462),(145,456)],7,.9,[(1226,900),(1232,650),(1238,590),(1262,586),(1300,600),(1328,632),(1338,700),(1345,900)]),
 ('E2',420,[(80,408),(125,413)],[(80,440),(130,436)],5,1.,[(1236,920),(1240,700),(1262,662),(1296,668),(1310,760),(1318,920)]),
 ('F0',470,[(80,455),(130,460)],[(80,496),(135,492)],7,.8,[(1310,960),(1322,650),(1345,642),(1372,676),(1388,960)]),
 ('F',466,[(75,450),(125,456)],[(75,498),(130,490)],7,.8,[(1366,960),(1376,690),(1402,667),(1446,680),(1466,740),(1478,815),(1490,960)]),
 ('G',462,[(70,452),(105,455)],[(70,484),(105,478)],5,.9,[(1476,960),(1484,790),(1500,782),(1516,830),(1526,960)])]
T=[dict(line=line(D,*q),front=[list(v) for v in f],back=[list(v) for v in b],round=r,rough=k) for n,D,f,b,r,k,q in W]
# the side that looks north-west is hidden from the yard: two more towers and a needle behind it, after a photo taken from the cliff across the valley
def loc(x,y): v=np.array([x,y],float)-AT; return float(v@S_),float(v@E_)
def extra(x,y,w,dep,zt,r,k,tilt=.14):
    s,d=loc(x,y); z0=zt-95; q=[(-.60,z0),(-.50,zt-40),(-.40,zt-12),(-.22,zt-1.5),(.12,zt),(.34,zt-5),(.47,zt-30),(.56,z0)]
    return dict(line=[[round(s+a*w,1),round(z,1)] for a,z in q],front=[[round(z0),round(d-dep/2-tilt*40)],[round(zt),round(d-dep/2)]],back=[[round(z0),round(d+dep/2+tilt*30)],[round(zt),round(d+dep/2)]],round=r,rough=k)
T+=[extra(258,422,30,34,199,10,.5),extra(280,441,24,26,195,8,.7),extra(262,446,11,12,166,5,1.,.3)]
HOLLOW=[]
def hol(X,Y,D,rx,ry,rz,dp): s,z=px(X,Y,D); HOLLOW.append([round(s,1),D,round(z,1),rx,ry,rz,dp])
hol(820,410,431,5,9,11,4.5); hol(545,455,434,13,8,10,2.6); hol(960,420,434,9,7,9,1.8); hol(1018,560,430,5,7,7,2.)
WARM=[]
MARK=[[k,px(X,Y,D)[0],D,px(X,Y,D)[1]] for k,X,Y,D in(('weldtuff',750,230,422),('cooljoint',663,330,426))]; MARK=[[k,*(round(v,1) for v in q)] for k,*q in MARK]
def wrm(X,Y,D,rx,rz,k): s,z=px(X,Y,D); WARM.append([round(s,1),round(z,1),rx,rz,k])
wrm(540,455,436,17,13,.75); wrm(480,505,436,9,11,.8); wrm(815,420,428,7,13,.7); wrm(760,265,428,12,12,.35); wrm(1018,560,432,6,8,.95); wrm(370,420,474,13,10,.5); wrm(1160,600,414,14,16,.35); wrm(350,300,474,14,7,.3)
# ground: outside the towers the height model, whose surface is that of the trees; behind them a wooded back that falls to the saddle
R=land.Relief(36.396866,129.145445,450); zc=float(R.raw(np.array([20.]),np.array([-30.]))[0])
def dem(x,y): return R.raw(np.atleast_1d(np.asarray(x,float)).ravel(),np.atleast_1d(np.asarray(y,float)).ravel()).reshape(np.shape(x))-zc
def foot(t,z):   # half-way outline of a tower at the height z: left, right, front, back
    q=np.array(t['line']); k=q[:,1].argmax(); return np.interp(z,q[:k+1,1],q[:k+1,0]),np.interp(z,q[k:,1][::-1],q[k:,0][::-1]),np.interp(z,*np.array(t['front']).T),np.interp(z,*np.array(t['back']).T)
ax=np.linspace(-450,450,76)   # the corners of the ground that is drawn
LOW=7.   # the height model measures the crowns of the wood
def ground():
    """heights of the corners. A corner is lifted into the towers only where the corners round it lie in rock or on the wooded back too: the ground is drawn in straight pieces and would stick out of the face"""
    from scipy.ndimage import binary_erosion
    X,Y=np.meshgrid(ax,ax,indexing='ij'); m=(X>180)&(X<430)&(Y>150)&(Y<452); Z=dem(X,Y); v=np.stack([X-AT[0],Y-AT[1]],-1); s,d=v@S_,v@E_; rock=np.zeros(X.shape,bool); top=np.full(X.shape,-1e9); back=np.full(X.shape,-1e9)
    for t in T:
        zt=max(p[1] for p in t['line']); l,r,f,b=foot(t,max(zt-60,110)); k=(s>l+1.5)&(s<r-1.5)&(d>f+2.5)&(d<b); rock|=k; top=np.where(k,np.maximum(top,zt-22),top)
        l2,r2,_,b2=foot(t,zt-12); k=(s>l2-16)&(s<r2+16)&(d>=b2-4); h=zt-14-.60*(d-b2)-.6*np.clip(np.maximum(l2+4-s,s-r2+4),0,None); back=np.where(k&(h>Z)&m,np.maximum(back,h),back)
    G=np.where(rock,Z,np.maximum(Z,back)); up=(G>Z)&~rock
    for _ in range(40):   # the back falls no steeper than a wooded slope can
        n=G.copy()
        for i,j in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)): q=np.roll(G,(i,j),(0,1)); rk=np.roll(rock,(i,j),(0,1)); n=np.where(up&~rk,np.minimum(n,q+10.5*np.hypot(i,j)),n)
        G=np.maximum(n,Z)
    nb=np.stack([np.roll(np.where(up,G,-1e9),(i,j),(0,1)) for i in(-1,0,1) for j in(-1,0,1)]).max(0); core=rock&binary_erosion(rock|up,np.ones((3,3)))&(nb>-1e8); G=np.where(core,np.maximum(G,nb-3),G)
    rim=450-np.maximum(np.abs(X),np.abs(Y)); G=Z+np.minimum(G-Z,rim*.9); G=G-LOW*np.clip((Z-45)/45,0,1)*np.where(G>Z+1,0,1)*np.clip(rim/60,0,1)
    from scipy.ndimage import gaussian_filter1d; rim0=np.zeros(X.shape,bool); rim0[-1,:]=rim0[:,-1]=True; G[:,-1]=gaussian_filter1d(Z[:,-1],2.); G[-1,:]=gaussian_filter1d(Z[-1,:],2.)   # along the edge the ground outside is drawn in longer pieces
    return X,Y,Z,G,m&(np.abs(G-Z)>.5)|rim0&(X>100)&(Y>60)
def args(**k):
    X,Y,Z,G,m=ground(); i=np.nonzero((ax>170)&(ax<452))[0]; j=np.nonzero((ax>140)&(ax<452))[0]; g=[round(float(ax[i[0]]),2),round(float(ax[j[0]]),2),12.,len(i),len(j),[round(float(v),1) for v in G[np.ix_(i,j)].ravel()]]
    return dict(towers=T,at=[round(float(v),2) for v in AT],turn=TURN,ground=g,hollows=HOLLOW,warm=WARM,marks=MARK,**k)
if __name__=='__main__':
    X,Y,Z,G,m=ground(); i=(ax>190)&(ax<400); j=(ax>160)
    print('       '+' '.join(f'{int(x):4d}' for x in ax[i])); 
    for b in np.nonzero(j)[0][::-1]: print(f'{int(ax[b]):5d}  '+' '.join(f'{int(round(v)):4d}'+('*' if q else ' ') for v,q in zip(G[i,b],m[i,b])))
