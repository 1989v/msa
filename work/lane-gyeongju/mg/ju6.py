s=open('sights.py').read(); i=s.index('def drowned('); j=s.index('def shoredeck(')
new='''def hulk(m,R,top,snags,knots,hollows,seed=0,cell=.085,mat='bogwood',dead='oldbark'):
    """trunk of a very old tree cut out of a volume: stems grown together, burls, roots at the foot, broken leaders and hollows are one skin.
    snags: [height it leaves the trunk, direction, lean, length, radius, bleached] of dead leaders, knots: [height, direction, radius, length] of rotten stubs with an open end, hollows: [height, direction, half width, half height]. Returns the axis of the trunk"""
    r=np.random.default_rng(seed); up=max([top+.5]+[z+l*np.cos(q)+.3 for z,a,q,l,k,b in snags]); w=R*1.75+.5; w=max([w]+[abs(l*np.sin(q))+R+.4 for z,a,q,l,k,b in snags]); lo=np.array([-w,-w,-.9]); n=np.ceil((np.array([w,w,up])-lo)/cell).astype(int)+1; X,Y,Z=np.meshgrid(*[lo[k]+cell*np.arange(n[k]) for k in range(3)],indexing='ij')
    nz=lambda a,b:(lambda v:(v/v.std()).astype(np.float32))(gaussian_filter(r.normal(size=n).astype(np.float32),(a/cell,a/cell,b/cell))); t=np.linspace(-1.,top+.6,12); ax=np.c_[gaussian_filter1d(r.normal(size=(12,2)),2.2,axis=0)*R*.55,t]; ax[:,:2]-=[np.interp(0,t,ax[:,k]) for k in(0,1)]; cx,cy=(np.interp(Z,t,ax[:,k]) for k in(0,1)); join=lambda a,b,k:np.maximum(a,b)+k*.25*np.maximum(1-np.abs(a-b)/k,0)**2
    pr=R*np.interp(Z,[-.9,0,.45,1.2,top*.6,top*.85,top+.1],[1.20,1.14,1.02,.94,.92,1.02,.92]); F=pr*.80-np.hypot(X-cx,Y-cy); c=lambda a:np.array([np.cos(a),np.sin(a)]); near=lambda z:np.array([np.interp(z,t,ax[:,k]) for k in(0,1)])
    for i in range(7):   # the stems it has grown together from
        a=i/7*6.283+r.normal()*.22; k=r.uniform(.30,.46); tw=r.uniform(-.16,.22); F=join(F,pr*k*(1+.10*np.sin(Z*r.uniform(1.6,3.)+r.random()*6))-np.hypot(X-cx-pr*(1.03-k)*np.cos(a+tw*Z),Y-cy-pr*(1.03-k)*np.sin(a+tw*Z)),.16*R)
    F=np.minimum(F,(top+.35*nz(.22,.5)*R-Z)*.8)
    def bone(F,P_,rad,k):   # a limb of the same wood along the points P_
        P_=np.asarray(P_,float); rad=np.asarray(rad,float); best=np.full(F.shape,-9.,np.float32)
        for a,b,ra,rb in zip(P_[:-1],P_[1:],rad[:-1],rad[1:]): d=b-a; u=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1); best=np.maximum(best,ra+(rb-ra)*u-np.sqrt((X-a[0]-d[0]*u)**2+(Y-a[1]-d[1]*u)**2+(Z-a[2]-d[2]*u)**2))
        return join(F,best,k) if k>0 else np.minimum(F,-best-k)
    for i in range(6):   # roots that run down into the water
        a=i/6*6.283+r.normal()*.3; e=near(0); q=r.uniform(1.12,1.42)*R; F=bone(F,[[*(e+c(a)*R*.78),.95],[*(e+c(a+.12)*q*.86),.30],[*(e+c(a+r.normal()*.3)*q),-.25],[*(e+c(a+r.normal()*.4)*q*1.1),-.9]],np.array([.22,.27,.23,.2])*R,.20)
    for i in range(9): z=r.uniform(.5,top*.95); a=r.random()*6.283; k=r.uniform(.16,.34)*R; F=bone(F,[[*(near(z)+c(a)*R*.88),z],[*(near(z)+c(a)*R*.95),z+k]],[k,k*.8],.12)
    for z,a,k,l in knots: a=np.radians(a); p=near(z); A=np.r_[p+c(a)*R*.55,z]; B=np.r_[p+c(a)*(R*.80+l*.62),z+l*.80]; F=bone(F,[A,B],[k*1.15,k],.22); F=bone(F,[A+(B-A)*.62,A+(B-A)*1.5],[k*.42,k*.80],-.0)
    tips=[]
    for z,a,q,l,k,b in snags:
        a=np.radians(a); p=np.r_[near(z)+c(a)*R*.35,z-.4]; d=np.r_[c(a)*np.sin(q),np.cos(q)]; P_=[p]; m_=6
        for i in range(m_): d=d+np.r_[r.normal(size=2)*.16,0]; d/=np.linalg.norm(d); P_.append(P_[-1]+d*(l+.4)/m_)
        P_=np.array(P_); F=bone(F,P_,k*np.interp(np.arange(m_+1),[0,1,m_-1,m_],[1.5,1.12,.80,.52]),.25); s=np.r_[c(a+1.2),0]; F=bone(F,P_[2:]+s*k*.62+[0,0,.1],k*np.array([.05,.34,.40,.46,.50])[-len(P_[2:]):],0.); tips.append((P_,k,b))
    for z,a,u,v in hollows: a=np.radians(a); p=near(z)+c(a)*R*.98; x=(X-p[0])*np.sin(a)-(Y-p[1])*np.cos(a); y=(X-p[0])*np.cos(a)+(Y-p[1])*np.sin(a); F=np.minimum(F,(np.sqrt((x/u)**2+(y/(R*.62))**2+((Z-z)/v)**2)-1)*u)
    F=F+nz(.10,.62)*.050+nz(.26,.34)*.062+nz(.075,.16)*.020; V,Q=nets(F,lo,cell); from scipy.ndimage import label
    L,k_=label(F>0); big=np.argmax(np.bincount(L.ravel())[1:])+1; ij=np.clip(np.round((V-lo)/cell).astype(int),0,n-1); own=np.zeros(L.shape,bool); own[L==big]=True; from scipy.ndimage import binary_dilation; own=binary_dilation(own,iterations=2); Q=Q[own[tuple(ij[Q[:,0]].T)]]   # chips that hang in the air fall away
    u_,inv=np.unique(Q,return_inverse=True); V=V[u_]; Q=inv.reshape(-1,4); C=V[Q].mean(1); e=np.array([near(z) for z in C[:,2]]); th=np.arctan2(C[:,1]-e[:,1],C[:,0]-e[:,0]); va=np.array([near(z) for z in V[:,2]]); tv=np.arctan2(V[:,1]-va[:,1],V[:,0]-va[:,0])[Q]; tv=tv+2*np.pi*np.round((th[:,None]-tv)/(2*np.pi)); uv=np.stack([V[Q][:,:,2],tv*R],2); kind=np.full(len(Q),I[mat])
    for P_,k,b in tips:
        if b: d=np.min([np.linalg.norm(C-(p+(q-p)*u),axis=1) for p,q in zip(P_[2:-1],P_[3:]) for u in(0,.5,1)],0); kind[(d<k*1.25)&(C[:,2]>top*.9)]=I[dead]
    m.add(V,Q.tolist(),list(uv),kind,.5,True); return ax
def drowned(trees,stumps=(),reeds=(),seed=5,h=10.5,near=40.):
    """old broadleaf trees that stand in a pond: a gnarled trunk, hollow and broken, whose slender living limbs fork again and again into a high fan of twigs.
    trees: [x, y, size, turn], stumps: [x, y, size, turn] of dead spikes, reeds: [x, y, number, spread]. The foot lies at the level of the water. Trees farther than `near` from the middle are lighter"""
    S=H.Scene(); rr=np.random.default_rng(seed)
    FORM=[dict(R=.80,top=3.5,snags=[(3.2,150,.34,3.3,.30,1),(3.3,-20,.30,3.4,.34,0)],knots=[(2.7,165,.42,1.0),(2.6,-10,.36,.8)],hollows=[(1.6,-100,.26,.62)],limbs=[(100,.95),(200,.70),(-60,.80),(20,.78),(-130,1.05)],far=None),
          dict(R=.66,top=4.1,snags=[(3.9,60,.12,2.1,.30,0)],knots=[(3.0,190,.34,.8)],hollows=[(2.2,-60,.20,.70)],limbs=[(80,1.15),(-20,.80),(-110,.85),(170,.95)],far=(150,.34,6.6)),
          dict(R=.72,top=3.0,snags=[(2.7,-150,.42,2.6,.32,1)],knots=[(2.2,20,.38,.9),(2.4,110,.32,.7)],hollows=[(1.3,70,.30,.50)],limbs=[(-70,.85),(60,.80),(170,.75),(-10,1.05),(120,1.1)],far=None),
          dict(R=.62,top=4.4,snags=[(4.1,-90,.20,2.6,.26,1),(3.8,100,.55,1.5,.24,0)],knots=[(3.3,-30,.30,.7)],hollows=[(2.5,160,.18,.80)],limbs=[(30,.90),(140,.85),(-60,1.0),(-160,.80)],far=(-20,.28,6.0))]
    unit=lambda v:v/np.linalg.norm(v)
    def grow(m,c,r,p,d,l,rad,lv,last,mid,leaf):
        n=(5,4,3,3,2,2,2)[lv]; P_=[np.asarray(p,float)]; out=unit(np.r_[P_[0][:2]-mid,1e-3])*[1,1,0]
        for i in range(n): d=unit(d+r.normal(size=3)*(.17,.20,.22,.24,.24,.2,.2)[lv]+[0,0,.05]+out*.035); P_.append(P_[-1]+d*l/n)
        two=lv<last; r1=rad*(.80 if two else .45); branch(m,P_,np.linspace(rad,r1,n+1),(8,7,5,4,3,3,3)[lv],'bogwood',groove=.06 if lv<2 else 0.,seed=int(r.integers(1e6)),burl=1 if lv<1 else 0)
        if two:
            x=unit(np.cross(d,r.normal(size=3))); a=r.uniform(.30,.46); b=r.uniform(.40,.72); k=r.uniform(.70,.84); grow(m,c,r,P_[-1],d*np.cos(a)+x*np.sin(a)+out*.10,l*r.uniform(.70,.86),r1*.94,lv+1,last,mid,leaf); grow(m,c,r,P_[-1],d*np.cos(b)-x*np.sin(b)+out*.10,l*r.uniform(.62,.82),r1*k,lv+1,last,mid,leaf)
            if lv in(1,2,3) and r.random()<.75: q=P_[n//2]; x=unit(np.cross(d,r.normal(size=3))); grow(m,c,r,q,d*.55+x*.85+[0,0,.25],l*.60,rad*.42,min(lv+2,last),last,mid,leaf)
        if lv>=last-1:
            for _ in range(leaf if lv==last else leaf//2): u=r.uniform(.2,1.)*n; j=min(int(u),n-1); q=P_[j]+(P_[j+1]-P_[j])*(u-j); e=unit(unit(P_[j+1]-P_[j])+r.normal(size=3)*.70+[0,0,.10]); k=r.uniform(.16,.25)*(1 if last>4 else 1.75); spray(c,q+e*k*[1,1,.8],e,k,r,'sprig',.8)
    for v,f in enumerate(FORM):
        for hi in(1,0):
            m,c=M(),M(); r=np.random.default_rng(seed*10+v); ax=hulk(m,f['R'],f['top'],f['snags'],f['knots'],f['hollows'],seed=seed*7+v,cell=.080 if hi else .16); at=lambda z:np.r_[[np.interp(z,ax[:,2],ax[:,k]) for k in(0,1)],z]
            for i,(a,el) in enumerate(f['limbs']): a=np.radians(a); o=np.array([np.cos(a),np.sin(a),0]); z=f['top']*r.uniform(.74,.97); grow(m,c,r,at(z)+o*f['R']*.62,o*np.cos(el)+[0,0,np.sin(el)],r.uniform(1.75,2.25),r.uniform(.15,.20),0,5 if hi else 4,at(z)[:2],7 if hi else 5)
            if f['far']:   # one bough reaches far out over the water and lifts its shoots from there
                a,el,l=f['far']; a=np.radians(a); o=np.array([np.cos(a),np.sin(a),0]); d=o*np.cos(el)+[0,0,np.sin(el)+.35]; P_=[at(f['top']*.80)+o*f['R']*.4]
                for i in range(9): d=unit(d+r.normal(size=3)*[.30,.30,.24]-[0,0,.07]+o*.12); P_.append(P_[-1]+d*l/9)
                branch(m,P_,.25*np.linspace(1.1,.28,10),9,'bogwood',groove=.12,seed=v,burl=3)
                for j in(3,4,5,6,7,8,9): e=unit(r.normal(size=3)*[.8,.8,.2]+[0,0,.85]+o*.3); grow(m,c,r,P_[j],e,r.uniform(.9,1.3),.075-.004*j,2,5 if hi else 4,at(3)[:2],7 if hi else 5)
            S.lib[f'drowned{v}{"n" if hi else "f"}']=('m',m); S.lib[f'willowleaf{v}{"n" if hi else "f"}']=('m',c)
    for v in range(3):   # what is left of trees that have gone
        m=M(); hulk(m,(.36,.42,.30)[v],(.7,.5,.5)[v],[(.4,0,(.42,.20,.70)[v],(1.9,2.3,1.3)[v],(.30,.34,.25)[v],0)],[],[],seed=seed+60+v,cell=.075); S.lib[f'spike{v}']=('m',m)
    for i,(x,y,k,a) in enumerate(trees): [S.put(f'{q}{i%4}{"n" if np.hypot(x,y)<near else "f"}',[T((x,y,0),rz=np.radians(a),s=k*h/10.5)]) for q in('drowned','willowleaf')]
    for i,(x,y,k,a) in enumerate(stumps): S.put(f'spike{i%3}',[T((x,y,0),rz=np.radians(a),s=k)])
    if len(reeds):
        m=M(); r=np.random.default_rng(seed+7)
        for i in range(17): a=r.random()*6.283; b=np.array([np.cos(a),np.sin(a),0])*r.random()**.5*.55; l=b*r.uniform(.2,.9)+r.normal(size=3)*[.10,.10,0]; k=r.uniform(.45,1.15); w=np.array([-np.sin(a),np.cos(a),0])*.020; m.add([b-w-[0,0,.5],b+w-[0,0,.5],b+l*.4+w+[0,0,k*.7],b+l*.4-w+[0,0,k*.7]],[[0,1,2,3]],None,I['culm'],r.random()); m.add([b+l*.4-w+[0,0,k*.7],b+l*.4+w+[0,0,k*.7],b+l+[0,0,k*(1 if i%3 else .86)]],[[0,1,2]],None,I['culm'],r.random())
        S.lib['sedge']=('m',m); q=np.concatenate([np.c_[rr.normal(size=(int(n),2))*w+[x,y],rr.uniform(.6,1.15,int(n)),rr.random(int(n))*6.28] for x,y,n,w in reeds]); S.put('sedge',[T((x,y,0),rz=a,s=(k,k,k)) for x,y,k,a in q])
    return S,None,[]
'''
open('sights.py','w').write(s[:i]+new+s[j:])
