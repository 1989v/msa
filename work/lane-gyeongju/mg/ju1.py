p='sights.py'; s=open(p).read(); i=s.index('\nMAKE={k:v for k,v')
new='''
def drowned(trees,stumps=(),reeds=(),seed=5,h=9.5):
    """old broadleaf trees that stand in a pond: a short swollen trunk that is hollow and broken at the top, crooked limbs that turn sharply, one of them often reaching far out over the water, thin twigs with few leaves.
    trees: [x, y, size, turn], stumps: [x, y, size, turn] of dead spikes, reeds: [x, y, number, spread]. The foot lies at the level of the water"""
    S=H.Scene(); rr=np.random.default_rng(seed)
    def limb(m,r,p,d,l,rad,lv,mat):
        n=(11,7,4)[lv]; P_=[np.asarray(p,float)]; d=np.asarray(d,float)/np.linalg.norm(d); w=r.normal(size=3)
        for i in range(n):
            w=w*.45+r.normal(size=3)*(.62,.60,.40)[lv]; d=d+w*[1,1,.75]*.62+[0,0,(.10,.12,.10)[lv]]; d/=np.linalg.norm(d); P_.append(P_[-1]+d*l/n)
        P_=np.array(P_); t=np.linspace(0,1,n+1); branch(m,P_,rad*(1-(.80,.84,.75)[lv]*t**.8),(9,5,3)[lv],mat if lv<1 else 'bark',groove=(.10,.0,.0)[lv],seed=int(r.integers(1e6)),burl=(3,0,0)[lv])
        return P_,d
    def leaves(m,r,c,n,k): [tuft(m,c+r.normal(size=3)*k*[1,1,.6],r.uniform(.17,.30),'leaf',r) for _ in range(n)]
    for v in range(5):
        m,c=M(),M(); r=np.random.default_rng(seed*10+v); top=(3.4,2.7,4.3,3.0,3.7)[v]; R=(.80,1.02,.66,.90,.74)[v]; n=15; t=np.linspace(0,1,n); z=-1.6+(top+1.6)*t; lean=r.normal(size=2)*.32
        C=np.c_[lean[0]*np.clip(z,0,9)/3+gaussian_filter1d(r.normal(size=n),2.)*.55,lean[1]*np.clip(z,0,9)/3+gaussian_filter1d(r.normal(size=n),2.)*.55,z]; C[:,:2]-=np.array([np.interp(0,z,C[:,k]) for k in(0,1)]); rad=R*np.interp(z,[-1.6,-.2,.25,.8,1.6,top*.72,top*.93,top],[2.1,1.72,1.42,1.12,.96,1.06,1.0,.72]); branch(m,C,rad,19,'oldbark',groove=.20,seed=seed+v,burl=11); e=C[-1]
        for i in range(9):   # the broken rim of the hollow trunk
            a=i/9*6.283+r.random()*.4; o=np.array([np.cos(a),np.sin(a),0]); q=e+o*R*.66-[0,0,.35]; k=r.uniform(.5,1.35); branch(m,[q,q+o*r.uniform(-.05,.14)+[0,0,k*.55],q+o*r.uniform(-.12,.20)+[0,0,k]],[R*.34,R*.25,.03],5,'oldbark',seed=i)
        for i in range((2,1,2,1,2)[v]):   # dead leaders bleached by the weather
            a=r.random()*6.283; d=np.array([np.cos(a)*.42,np.sin(a)*.42,1.]); P_=[e-[0,0,.5]]
            for j in range(5): P_.append(P_[-1]+(d+r.normal(size=3)*.22)*r.uniform(.42,.62)*(1.25 if i else .9))
            branch(m,P_,R*np.array([.46,.40,.34,.27,.19,.03])*(1 if i else .85),7,'oldbark',groove=.22,seed=40+i,burl=2)
        k=(5,4,4,5,4)[v]
        for i in range(k):
            a=i*6.283/k+r.normal()*.35; far=i==0 and v in(1,3,4); el=.18 if far else r.uniform(.55,1.15); q=C[int(n*(.70 if far else r.uniform(.74,.93)))]; o=np.array([np.cos(a),np.sin(a),0]); L=r.uniform(6.2,7.6) if far else r.uniform(3.9,5.6); P_,d=limb(m,r,q+o*R*.35,o*np.cos(el)+[0,0,np.sin(el)],L,R*(.40 if far else r.uniform(.26,.36)),0,'oldbark')
            for u in np.linspace(.22,1.,8 if far else 7):
                j=min(int(u*(len(P_)-1)),len(P_)-1); b=r.random()*6.283; dd=np.array([np.cos(b),np.sin(b),r.uniform(.15,1.2)])+d*.5+o*.35; Q_,d1=limb(m,r,P_[j],dd,r.uniform(1.5,2.9)*(1.15-.35*u),R*.115*(1.2-.6*u),1,'bark')
                for w in(.45,.7,1.):
                    jj=min(int(w*(len(Q_)-1)),len(Q_)-1); T_,_=limb(m,r,Q_[jj],r.normal(size=3)*[1,1,.55]+[0,0,.45]+d1*.6,r.uniform(.7,1.5),.022,2,'bark'); full=r.random()>.22
                    if full: leaves(c,r,T_[-1],5,.26); leaves(c,r,T_[2],3,.24)
        S.lib[f'drowned{v}wood']=('m',m); S.lib[f'drowned{v}crown']=('m',c)
    for v in range(3):   # what is left of trees that have gone
        m=M(); r=np.random.default_rng(seed+90+v); lean=(.55,.18,.85)[v]; k=(2.1,2.6,1.3)[v]; t=np.linspace(0,1,8)[:,None]; P_=np.c_[t*lean*k,t*0,t*k*1.5-k*.5]+gaussian_filter1d(r.normal(size=(8,3)),1.,axis=0)*.12; branch(m,P_,.40*np.interp(t[:,0],[0,.35,.7,.9,1],[1.5,1.15,.75,.5,.06]),9,'oldbark',groove=.30,seed=v,burl=4); branch(m,P_[3:6]+[.18,.10,0],[.24,.17,.02],6,'oldbark',groove=.2,seed=v+5); S.lib[f'spike{v}']=('m',m)
    for i,(x,y,k,a) in enumerate(trees): [S.put(f'drowned{i%5}{q}',[T((x,y,0),rz=np.radians(a),s=k*h/9.5)]) for q in('wood','crown')]
    for i,(x,y,k,a) in enumerate(stumps): S.put(f'spike{i%3}',[T((x,y,0),rz=np.radians(a),s=k)])
    if len(reeds):
        m=M(); r=np.random.default_rng(seed+7)
        for i in range(17): a=r.random()*6.283; b=np.array([np.cos(a),np.sin(a),0])*r.random()**.5*.55; l=b*r.uniform(.2,.9)+r.normal(size=3)*[.10,.10,0]; k=r.uniform(.45,1.15); w=np.array([-np.sin(a),np.cos(a),0])*.020; m.add([b-w-[0,0,.5],b+w-[0,0,.5],b+l*.4+w+[0,0,k*.7],b+l*.4-w+[0,0,k*.7]],[[0,1,2,3]],None,I['culm'],r.random()); m.add([b+l*.4-w+[0,0,k*.7],b+l*.4+w+[0,0,k*.7],b+l+[0,0,k*(1 if i%3 else .86)]],[[0,1,2]],None,I['culm'],r.random())
        S.lib['sedge']=('m',m); q=np.concatenate([np.c_[rr.normal(size=(int(n),2))*w+[x,y],rr.uniform(.6,1.15,int(n)),rr.random(int(n))*6.28] for x,y,n,w in reeds]); S.put('sedge',[T((x,y,0),rz=a,s=(k,k,k)) for x,y,k,a in q])
    return S,None,[]
def lookout(ring,open_=(),z=.55,deep=2.2):
    """timber viewing deck beside water on posts, boarded across, with a post-and-rail parapet. ring: outline, open_: numbers of the sides one walks in by"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); c=q.mean(0); u=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); v=np.array([-u[1],u[0]]); from shapely.geometry import Polygon, box as rect
    p=Polygon(np.c_[(q-c)@u,(q-c)@v]); a0,b0,a1,b1=p.bounds; w=.145
    for i,x in enumerate(np.arange(a0,a1,w)):   # boards
        k=p.intersection(rect(x+.004,b0-1,min(x+w-.004,a1),b1+1))
        for k in getattr(k,'geoms',[k]):
            if k.geom_type!='Polygon' or k.area<1e-3: continue
            e=np.array(k.exterior.coords)[:-1]; e=e if k.exterior.is_ccw else e[::-1]; P_=np.c_[c+e[:,:1]*u+e[:,1:]*v,np.full(len(e),z)]; g.add(P_,[list(range(len(e)))],None,I['plank'],(i*.618)%1)
    n=len(q)
    for i in range(n):
        a,b=np.r_[q[i],z],np.r_[q[(i+1)%n],z]; L=np.linalg.norm(b-a); k=max(1,int(round(L/1.6))); beam(g,a-[0,0,.14],b-[0,0,.14],.09,.24,'timber'); pts=[a+(b-a)*t for t in np.linspace(0,1,k+1)]; [rod(g,x-[0,0,deep],x-[0,0,.02],.09,'timber',6) for x in pts[:-1]]
        if i in open_: continue
        [beam(g,x-[0,0,.1],x+[0,0,1.12],.10,.10,'timber') for x in pts]; beam(g,a+[0,0,1.12],b+[0,0,1.12],.13,.055,'timber'); [beam(g,a+[0,0,k],b+[0,0,k],.045,.085,'timber') for k in(.30,.58,.86)]
    return S,None,[]
'''
s=s[:i]+new.rstrip('\n')+s[i:]; open(p,'w').write(s)
