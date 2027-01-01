from vcfit import *
WHh=(720,540); kn=np.array([0,20,40,55,70,85,100,114.]); Ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(south,axis=0),axis=1))]; kn=np.linspace(0,Ls[-1],8); Ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(north,axis=0),axis=1))]; kN=np.linspace(0,Ln[-1],5)
def edge(line,L,k,z,n=80): t=np.linspace(0,L[-1],n); zz=np.interp(t,k,z); return np.c_[np.stack([np.interp(t,L,line[:,i]) for i in(0,1)],1)+K*zz[:,None],zz]
def dist(P,q):
    q=np.asarray(q,float); a,b=P[:-1],P[1:]; d=b-a; t=np.clip(((q-a)*d).sum(1)/((d*d).sum(1)+1e-9),0,1); e=q-(a+d*t[:,None]); i=np.hypot(*e.T).argmin(); n=np.array([-d[i,1],d[i,0]])/np.hypot(*d[i]); return float(e[i]@n),float(e[i]@(d[i]/np.hypot(*d[i])))
px=lambda X,Y:(140+X/4,380+Y/4)
SE=[px(*q) for q in((400,85),(500,118),(720,150),(900,215),(1060,285),(1200,340),(1400,390))]; NE=[px(*q) for q in((1000,72),(1150,95),(1330,150),(1480,200))]; E_=[(285.8,224.3),(320,231),(370,243.8),(407.5,255),(432.5,267.5),(450,280)]
def f2(p):
    c=p[:7]; zs=p[7:15]; zn=p[15:20]; A=edge(south,Ls,kn,zs); B=edge(north,Ln,kN,zn); h=proj(c,A,WHh); hn=proj(c,B,WHh); e=proj(ce,A,WHe); r=[]
    for q in SE: r+=list(np.array(dist(h,q))*[.7,.3])
    for q in NE: r+=list(np.array(dist(hn,q))*[.7,.3])
    r+=list((h[0]-px(375,45))*.7)+list((h[-1]-px(1565,415))*.7)+list((hn[-1]-px(1590,240))*.5); r+=[dist(e,q)[0]*.7 for q in E_]+list((e[0]-E_[0])*.5); en=proj(ce,B[:1],WHe)[0]; r+=[(en[1]-256)*.3]
    for q,y in(((127,540),-88.5),((163,414),-88.5),((79,540),-95)): o,d=rayc(c,*q,WHh); g_=o+d*(-o[2]/d[2]); r.append((g_[1]-y)/1.5)
    r+=[(c[0]-139.8)/1.5,(c[1]+84)/5,(c[2]-21.7)/.5,c[6]*25]; r+=list(np.diff(zs,2)*.25)+list(np.diff(zn,2)*.25); return np.array(r)
b=None
for yaw in(2.7,2.9,3.1):
    for f0 in(.45,.65): 
        f=least_squares(f2,np.r_[139.8,-84,21.7,yaw,-.1,f0,0,10.5,11,11.5,11,9,7,5,4,11,10,8,6,4],x_scale=np.r_[2,5,.5,.05,.05,.1,.02,[2]*13],loss='soft_l1',max_nfev=400); print(yaw,f0,round(f.cost,2)); b=f if b is None or f.cost<b.cost else b
p=b.x; print('cam',p[:7].round(3)); print('south z',p[7:15].round(1)); print('north z',p[15:20].round(1)); A=edge(south,Ls,kn,p[7:15],12); print('S edge',A.round(1).tolist()); B=edge(north,Ln,kN,p[15:20],9); print('N edge',B.round(1).tolist()); print(f2(p).round(1)[:22],'|',f2(p).round(1)[22:]); np.save(S+'/vc_h.npy',p)
