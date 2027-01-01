s=open('sights.py').read()
def r1(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r1("L,k_=label(F>0);","L,k_=label(F>.03);")
r1("own=binary_dilation(own,iterations=2)","own=binary_dilation(own,iterations=1)")
i=s.index("    for P_,k,b in tips:\n        if b: d=np.min("); j=s.index("    m.add(V,Q.tolist(),list(uv),kind,.5,True); return ax",i); e=s.index("\n",j)
s=s[:i]+"""    G=np.full(len(V),-1.)   # how far a point lies inside the bleached wood of a dead leader; squares on its edge are cut along the edge
    for P_,k,b in tips:
        if b: d=np.min([np.linalg.norm(V-(p+(q-p)*u),axis=1) for p,q in zip(P_[:-1],P_[1:]) for u in(0,.25,.5,.75,1)],0); sl=nz(.13,.95)[tuple(np.clip(np.round((V-lo)/cell).astype(int),0,n-1).T)]; G=np.maximum(G,np.minimum(k*1.55-d,V[:,2]-top*1.10+.30*sl))
    side=(G[Q]>0).sum(1); kind[side==4]=I[dead]; whole=(side==0)|(side==4); FQ=Q[whole].tolist(); FU=list(uv[whole]); FK=kind[whole].tolist(); new={}; more=[]
    for q,t_ in zip(Q[~whole],uv[~whole]):
        half={True:([],[]),False:([],[])}
        for i in range(4):
            a,b=int(q[i]),int(q[(i+1)%4]); ga,gb=G[a]>0,G[b]>0; half[bool(ga)][0].append(a); half[bool(ga)][1].append(t_[i])
            if ga!=gb:
                w_=G[a]/(G[a]-G[b]); key=(min(a,b),max(a,b))
                if key not in new: new[key]=len(V)+len(more); more.append(V[a]+(V[b]-V[a])*w_)
                for g in(True,False): half[g][0].append(new[key]); half[g][1].append(t_[i]+(t_[(i+1)%4]-t_[i])*w_)
        for g,(f_,x_) in half.items():
            if len(f_)>2: FQ.append(f_); FU.append(np.array(x_)); FK.append(I[dead] if g else I[mat])
    m.add(np.r_[V,np.array(more).reshape(-1,3)],FQ,FU,FK,.5,True); return ax"""+s[e:]
open('sights.py','w').write(s)
