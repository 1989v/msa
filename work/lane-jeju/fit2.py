import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from cam_ud import *; from scipy.optimize import least_squares
m=(q[:,0]>-215)&(q[:,0]<-150)&(q[:,1]<-380); print(q[m].round().tolist())
m=(q[:,0]>-300)&(q[:,0]<-225)&(q[:,1]<-330); print(q[m].round().tolist()[::3])
Pc=Pn.copy(); far=np.array([[9000*np.sin(a),9000*np.cos(a),0] for a in np.linspace(0.3,.8,5)])
notch=q[(q[:,0]>-190)&(q[:,0]<-165)]; notch=notch[notch[:,1].argmin()]
K=[((-113,-474,0),(697,410),1.),((*notch,0),(428,396),1.),((192,-156,121),(730,10),.3)]
px=np.array([(257,65),(345,62),(276,44),(346,43)],float); tip=np.array([(165,378),(180,410),(238,432)],float); head=np.c_[q[(q[:,0]<-225)&(q[:,1]<-370)],0*q[(q[:,0]<-225)&(q[:,1]<-370)][:,0]]
def res(v):
    pr=cam(v[:3],v[3],v[4],v[5],960,539); r=[]
    for X,s,w in K: p,_=pr(np.array([X],float)); r+=[(p[0,0]-s[0])*w,(p[0,1]-s[1])*w]
    c,_=pr(head); r+=[np.minimum(np.hypot(*(c-s).T).min(),60)*.7 for s in tip]; p,_=pr(np.c_[Pc,np.full(len(Pc),v[6])]); r+=[np.hypot(*(p-s).T).min()*.5 for s in px]; h_,_=pr(far); r+=[(np.median(h_[:,1])-8)]; return np.array(r)
best=min((least_squares(res,[x0,y0,z0_,hd,22,73.7,55],loss='soft_l1',f_scale=10,bounds=([-420,-720,60,10,10,73.6,40],[-150,-480,220,50,38,73.8,70])) for x0 in(-330,-290,-250) for y0 in(-620,-560) for z0_ in(90,120) for hd in(25,33) for fv in(66,74,82)),key=lambda r:r.cost); v=best.x; print(v.round(1),best.cost,res(v).round(1)); draw(sys.argv[1],sys.argv[2],v[:3],*v[3:6],[(np.c_[q,0*q[:,0]],'lime'),(np.c_[Pn,np.full(len(Pn),v[6])],'yellow'),(z_(f+n*4),'orange'),(np.array([[192,-156,121],[192,-156,137]]),'magenta')])
