import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from cam_ud import *; from camfit import cam; from scipy.optimize import least_squares
far=np.array([[9000*np.sin(a),9000*np.cos(a),0] for a in np.linspace(0.3,.8,5)]); k=1500/960
notch=q[(q[:,0]>-190)&(q[:,0]<-165)]; notch=notch[notch[:,1].argmin()]; head=np.c_[q[(q[:,0]<-225)&(q[:,1]<-370)],0*q[(q[:,0]<-225)&(q[:,1]<-370)][:,0]]
K=[((-113,-474,0),(697,410)),((*notch,0),(428,396)),((192,-156,121),(735,11))]; tip=np.array([(165,378),(180,410),(238,432)],float)
def pts(v): pr=cam(np.array(v[:3]),v[3],v[4],73.6,960,539); return pr
def res(v,w=1.):
    pr=pts(v); r=[]
    for i,(X,s) in enumerate(K): p=pr(np.array([X],float))[0][0]; r+=[(p[0]-s[0])*(w if i==2 else 1),(p[1]-s[1])*(w if i==2 else 1)]
    c=pr(head)[0]; r+=[min(np.hypot(*(c-s).T).min(),60)*.7 for s in tip]; h=pr(far)[0]; r.append((np.median(h[:,1])-8)); return np.array(r)
for w in(.3,1.,2.):
    b=min((least_squares(res,[x,y,z,h,22],args=(w,)) for x in(-300,-240) for y in(-640,-580) for z in(110,130) for h in(20,28)),key=lambda r:r.cost); print(w,b.x.round(1),round(b.cost,1),res(b.x).round(1))
