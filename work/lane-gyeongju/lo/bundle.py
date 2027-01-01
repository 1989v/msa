"""cameras of several pictures and places seen in more than one of them, solved together.
known: name -> (x, y, z or 'group'); seen: picture -> {name: (u, v[, weight])}; ties are names without a known place"""
import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-gyeongju')
import numpy as np; from scipy.optimize import least_squares; from solve import axes
def proj(c,X,wh):
    F,R,U=axes(*c[3:6]); d=np.atleast_2d(X)-c[:3]; z=d@F; z=np.where(np.abs(z)<.1,.1,z); return np.c_[wh[0]/2+c[7]+c[6]*(d@R)/z,wh[1]/2+c[8]-c[6]*(d@U)/z]
def run(known,groups,seen,cams,wh,guess,fprior,shift=(),pos={},cz={},show=True,loss=4.,rounds=1):
    P=list(seen); G=list(groups); T=sorted({n for s in seen.values() for n in s}-set(known)); ng=len(G); ti={n:i for i,n in enumerate(T)}
    v0=np.r_[np.concatenate([np.r_[cams[p][:6],cams[p][6],0,0] for p in P]),[groups[g][0] for g in G],np.concatenate([guess(n) for n in T]) if T else []]
    sc=np.r_[np.tile([10,10,10,3,3,1,500,100,100],len(P)),np.ones(ng)*3,np.ones(3*len(T))*5]
    def place(v,n):
        if n in known: k=known[n]; return np.array([k[0],k[1],v[9*len(P)+G.index(k[2])] if isinstance(k[2],str) else k[2]])
        i=9*len(P)+ng+3*ti[n]; return v[i:i+3]
    def res(v):
        R=[]
        for i,p in enumerate(P):
            c=v[9*i:9*i+9]; X=np.array([place(v,n) for n in seen[p]]); Y=np.array([q[:2] for q in seen[p].values()],float); w=np.array([q[2] if len(q)>2 else 1. for q in seen[p].values()]); E=(proj(c,X,wh[p])-Y)*w[:,None]/wh[p][0]*4000; R.append(E.ravel()); f,s=fprior[p]; R.append(np.array([(c[6]-f)/s*3,c[5]*1.,c[7]/(300 if p in shift else 2),c[8]/(300 if p in shift else 2)]))
            if p in pos: R.append((c[:3]-pos[p][0])/np.array(pos[p][1])*3)
        R.append(np.array([(v[9*len(P)+i]-groups[g][0])/groups[g][1]*3 for i,g in enumerate(G)])); return np.concatenate(R)
    r=least_squares(res,v0,x_scale=sc,loss='soft_l1',f_scale=loss,max_nfev=4000); v=r.x
    if show:
        print('cost',round(r.cost,1),{g:round(float(v[9*len(P)+i]),2) for i,g in enumerate(G)})
        for i,p in enumerate(P):
            c=v[9*i:9*i+9]; X=np.array([place(v,n) for n in seen[p]]); E=proj(c,X,wh[p])-np.array([q[:2] for q in seen[p].values()]); print('##',p,'at',c[:3].round(1),'angles',c[3:6].round(2),'f',round(c[6]),'shift',c[7:9].round()); print('   ',' '.join(f'{n}:{e[0]:.0f},{e[1]:.0f}' for n,e in zip(seen[p],E)))
    return {p:v[9*i:9*i+9] for i,p in enumerate(P)},{n:place(v,n) for n in list(known)+T},{g:float(v[9*len(P)+i]) for i,g in enumerate(G)}
