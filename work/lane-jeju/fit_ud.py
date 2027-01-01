import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from cam_ud import *; from scipy.optimize import least_squares
PZ=rel.raw(*np.array(Pn).T).min()-rel.z0-sea; print('pond z',PZ, 'pond',np.round(Pn).tolist())
sh=np.array([(80,372),(165,378),(180,410),(238,432),(290,390),(415,395),(450,362),(580,367),(725,345),(770,395),(850,440),(925,468)],float); px=np.array([(257,65),(345,62),(276,44),(346,43)],float)
Pc=np.c_[Pn,np.full(len(Pn),PZ)]; coast=np.c_[q[::3],0*q[::3,0]]; far=np.array([[9000*np.sin(a),9000*np.cos(a),0] for a in np.linspace(0.1,1.1,9)])

sel=(f[:,0]>-420)&(f[:,0]<330)&(f[:,1]<-250); print('foot',[(round(float(a)),round(float(b_))) for a,b_ in f[sel][::6]])
K=[((-262,-372),(205,425),1.),((-222,-310),(325,285),.6),((-152,-420),(560,372),1.),((-62,-350),(650,318),.6)]
def res(v):
    pr=cam(v[:3],v[3],v[4],v[5],960,539); r=[]
    for (X,Y),s,w in K0: p,_=pr(np.array([[X,Y,0.]])); r+=[(p[0,0]-s[0])*w,(p[0,1]-s[1])*w]
    c,ok=pr(coast); c=c[ok] if ok.any() else np.zeros((1,2)); r+=[np.minimum(np.hypot(*(c-s).T).min(),40)*.3 for s in sh]
    Pz=np.c_[Pn,np.full(len(Pn),v[6])]; p,_=pr(Pz); r+=[np.hypot(*(p-s).T).min()*.5 for s in px]; h_,_=pr(far); r+=[(np.median(h_[:,1])-5)*1.]; return np.array(r)
def near(x,y,far_=True): return f[np.hypot(f[:,0]-x,f[:,1]-y).argmin()]
K0=[(tuple(near(*a)),s,w) for a,s,w in K]; print(K0)
best=min((least_squares(res,[x0,y0,z0_,hd,pt,fv,55],loss='soft_l1',f_scale=8,bounds=([-420,-720,70,15,10,50,35],[-180,-480,220,50,35,90,75])) for x0 in(-330,-290) for y0 in(-640,-580) for z0_ in(110,140) for hd in(28,34) for pt in(22,) for fv in(66,74)),key=lambda r:r.cost); print(best.x.round(1),best.cost,res(best.x).round(1)); draw(sys.argv[1],sys.argv[2],best.x[:3],*best.x[3:6],lines())
