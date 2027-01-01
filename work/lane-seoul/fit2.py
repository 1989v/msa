import sys,os; sys.path.insert(0,os.environ['S']); from fit import *; import itertools
def run(fixh=None):
    def rr(v): 
        e=res(v); c=[(v[30]-1.6)/.4,(v[23]-.5)/1.0]; return np.r_[e,np.array(c)*3]
    best=None
    for fr,xr,yr,fn,yn in itertools.product((1.5,2.5),(-40,),(60,90),(.4,.6),(-28,-20)):
        yaw=np.pi+np.arctan2(-xr,yr)*-1; v0=np.r_[x0,[fr,xr,yr,2,np.arctan2(-xr,-yr),.1,0],[fn,-2,yn,1.6,.05,.2,0]]
        s=least_squares(rr,v0,loss='soft_l1',f_scale=2,max_nfev=2000,x_scale=np.maximum(np.abs(v0),.1))
        if best is None or s.cost<best.cost: best=s; print(round(s.cost,1),{k:round(float(a),2) for k,a in zip(K,s.x)},s.x[20:].round(2))
    return best
b=run(); v=b.x; e=res(v)[:-20].reshape(-1,2); r,n=world(v[:20]); print('r'); [print(np.round(a,1),np.round(q,1)) for (a,_,_),q in zip(r,e)]; print('n'); [print(np.round(a,1),np.round(q,1)) for (a,_,_),q in zip(n,e[len(r):])]; np.save(os.environ['S']+'/fit.npy',v)
