import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
from silpose import RING; import numpy as np
from scipy.optimize import least_squares
W_,H_=1900,1297
def pr(p,P):   # level camera: eye, yaw, focal length, horizon row, middle column
    P=np.atleast_2d(np.asarray(P,float)); d=P-p[:3]; c,s=np.cos(p[3]),np.sin(p[3]); z=d[:,0]*c+d[:,1]*s; x=d[:,0]*s-d[:,1]*c; z=np.where(z<1,1,z); return np.c_[p[6]+p[4]*x/z,p[5]-p[4]*d[:,2]/z]
SIL=[('357630219','L',80,46),('357630220','R',1601,20),('914963586','L',840,100),('914963586','R',1198,100)]
PTS=[((172.7,185,36.2),(948,805)),((172.7,185,0),(946,1057)),((172.7,185,7.6),(946,1005)),((55.7,135.5,24),(1384,790)),((18.8,118.2,24),(1463,782)),((18.8,118.2,45),(1454,681))]
def res(p,all=False):
    o=[]
    for s in SIL[1:]: q=pr(p,np.c_[RING[s[0]],np.full(len(RING[s[0]]),s[3])])[:,0]; o.append((q.min() if s[1]=='L' else q.max())-s[2])
    for i,(a,b) in enumerate(PTS): o+=list((pr(p,a)[0]-b)*([1,1] if i not in(3,4) else [1,.15]))
    return np.array(o+[(p[6]-950)/400,(p[2]-60)/30])
if __name__=='__main__':
    best=None
    for e in((300,330,60),(250,360,60),(330,300,70),(200,330,60),(350,420,60),(280,280,55)):
        for f,cx0 in[(a,b) for a in(700,1000,1500,2200) for b in(950,400,1500,-300)]:
            d=np.array([110,110])-e[:2]; r=least_squares(res,[*e,np.arctan2(d[1],d[0]),f,690,cx0],x_scale=[50,50,10,.2,300,50,100],loss='soft_l1',f_scale=6,max_nfev=900)
            if best is None or r.cost<best.cost: best=r
    p=best.x; np.save('~/.cache/msa-diorama/lane-seoul/lw_p1.npy',p); print('eye',p[:3].round(1),'yaw',np.degrees(p[3]).round(1),'f',p[4].round(),'hor',p[5].round(),'cx',p[6].round()); print(res(p).round(1)); print('drumL',pr(p,np.c_[RING['357630219'],np.full(len(RING['357630219']),46)])[:,0].min().round())
    for n,q in dict(drumW=(193.3,181.7,46),drumN=(199.5,192.2,46),d2=(209.5,199.2,46),d3=(224.5,205.6,46),d4=(241,209.5,46),d5=(254.7,204.3,46),d6=(271,174,46),d7=(284,136,46),top=(241,209.5,82),top3=(224.5,205.6,82),bot=(241,209.5,0),ridgeN=(150,112,49),ridge=(165,90,76.5)).items(): print(n,[round(float(v)) for v in pr(p,q)[0]])
