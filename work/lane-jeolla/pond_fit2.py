import re,os,itertools,numpy as np
from scipy.optimize import least_squares
s=open(os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/pond_fit.py')).read(); exec(s[:s.index('best=None')])
_c=cam
def cam(v,X,z=0.):
    x,y,h,yaw,pt,rl,f=v; d=np.c_[X[:,0]-x,X[:,1]-y,np.full(len(X),0.)+z-h]; F=np.array([np.cos(yaw)*np.cos(pt),np.sin(yaw)*np.cos(pt),np.sin(pt)]); R=np.array([np.sin(yaw),-np.cos(yaw),0]); U=np.cross(R,F); r=R*np.cos(rl)+U*np.sin(rl); u=-R*np.sin(rl)+U*np.cos(rl); w=np.maximum(d@F,1.); return np.c_[960+f*(d@r)/w,540-f*(d@u)/w]
C=[(445,240),(735,402),(690,478),(400,300)]   # corners of the float
out=[]
for sw in(0,1):
    f3=[((522,515),(920,665)),((625,580),((815,651),(1125,688))[sw]),((370,450),((1125,688),(815,651))[sw])]
    for k in range(4):
        for d in(1,-1):
            q=[((C[k]),(592,742)),(C[(k+d)%4],(437,668)),(C[(k-d)%4],(897,725))]
            A=np.array([W(*a) for a,_ in f3+q]); B=np.array([b for _,b in f3+q],float); best=None
            for px in(60,250,450,800,1100):
                for py in(-60,0,100,300,900):
                    for h in(3.,7.):
                        o=W(px,py); m=A.mean(0)-o; r=least_squares(lambda v:np.r_[np.nan_to_num((cam(v,A)-B).ravel(),nan=1e3),(v[6]-1305)/3,v[5]*300],[*o,h,np.arctan2(m[1],m[0]),0.,0.,1305],bounds=([-600,-400,.8,-7,-.6,-.1,1290],[-300,0,15,7,.6,.1,1320]),loss='soft_l1',f_scale=8)
                        if (best is None or r.cost<best.cost): best=r
            v=best.x; out.append((np.sqrt(np.mean((cam(v,A)-B)**2)),sw,k,d,((v[0]+450)*10.834,(-118-v[1])*10.834),v.round(2),(cam(v,A)-B).round(0).tolist()))
for o in sorted(out,key=lambda o:o[0])[:4]: print(o)
# fountains only
for sw in(0,1):
    f3=[((522,515),(920,665)),((625,580),((815,651),(1125,688))[sw]),((370,450),((1125,688),(815,651))[sw])]; A=np.array([W(*a) for a,_ in f3]); B=np.array([b for _,b in f3],float); R_=[]
    for px in(60,250,450,800):
        for py in(-60,0,100,300):
            o=W(px,py); m=A.mean(0)-o; r=least_squares(lambda v:np.r_[(cam(v,A)-B).ravel(),v[5]*300],[*o,4,np.arctan2(m[1],m[0]),0.,0.,1305],bounds=([-600,-400,.8,-7,-.6,-.1,1300],[-300,0,15,7,.6,.1,1310])); R_.append((r.cost,((r.x[0]+450)*10.834,(-118-r.x[1])*10.834),r.x.round(2)))
    print(sw,sorted(R_,key=lambda q:q[0])[:3])
best=sorted(out,key=lambda o:o[0])[0]
f3=[((522,515),(920,665)),((625,580),(815,651)),((370,450),(1125,688)),((445,240),(592,742)),((735,402),(437,668))]; A=np.array([W(*a) for a,_ in f3]); B=np.array([b for _,b in f3],float)
r=least_squares(lambda v:np.r_[(cam(v,A)-B).ravel(),(v[6]-1305)/3,v[5]*300],best[5],loss='soft_l1',f_scale=8); v=r.x; print('refined',v.round(3),(cam(v,A)-B).round(1).tolist()); np.save(os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/pondcam.npy'),v)
t=s[s.index('def ray('):s.index('for n,q in dict(')]; exec(t)
for n,q in dict(shore_left=(195,640),shore_mid=(400,640),shore_mid2=(700,632),reeds=(830,625),stair=(190,700),deckfar=(1090,637),deckrail_a=(1200,660),deckcorner=(1660,700),deckbend=(1395,668),platform=(1760,700),deckright=(1900,700)).items(): print(n,np.round(onz(*q),1),np.round(Z(onz(*q))))
for n,q,g in(('tree1',(205,150),(960,480)),('tree1base',(205,572),(960,480)),('tree_row_end',(790,265),(880,870)),('tree_row_end_base',(790,575),(880,870)),('tree8',(430,230),(930,620)),('rail',(1400,625),(250,560)),('deckfloor',(1400,650),(250,560)),('grass top',(300,600),(980,560)),('far lawn',(480,480),(1500,900)),('wall right deck',(1700,665),(110,490))):
    w=W(*g); d=np.hypot(*(w-v[:2])); print(n,'dist',d.round(0),'height over water',at(*q,d).round(2))
