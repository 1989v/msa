def beast(lite):
    """small stone sheep from before a tomb: a round body, curled horns on a lowered head, the stone left solid between the legs. Head to the south"""
    from sdf import S as D
    from landmarks import solid
    S=H.Scene(); s=D((-.44,-1.16,-.05),(.44,.80,1.30),.022)
    s.E((0,.06,.80),(.31,.66,.30),.05); s.E((0,.44,.80),(.295,.30,.31),.06); s.E((0,-.36,.84),(.265,.28,.30),.06); s.L((0,-.50,.94),(0,-.74,1.02),.21,.175,.07); s.E((0,-.80,1.02),(.165,.19,.165),.05); s.L((0,-.90,.95),(0,-1.04,.80),.125,.085,.05)
    for q in(-1,1):
        s.L((q*.17,-.36,.70),(q*.185,-.40,.04),.125,.085,.05); s.L((q*.18,.46,.70),(q*.19,.50,.04),.135,.085,.05); s.E((q*.19,-.44,.03),(.095,.125,.07),.03); s.E((q*.19,.47,.03),(.095,.125,.07),.03)
        t=np.linspace(0,1,9); R_=.125*(1-.45*t); C=[(q*(.145+.05*u),-.72+r*np.cos(5.2*u+1.9),1.02+r*np.sin(5.2*u+1.9)) for u,r in zip(t,R_)]; [s.L(x,y,.040*(1-.4*u),.040*(1-.4*u),.012) for x,y,u in zip(C[:-1],C[1:],t)]
        s.E((q*.085,-1.005,.945),(.020,.022,.016),.008)
    s.u(s.box((0,.03,.30),(.15,.50,.34),.04),.05); s.L((0,.70,.86),(0,.755,.52),.050,.060,.03); s.u(s.box((0,.02,-.02),(.24,.64,.05),.02),.03); s.cut(s.cap((-.06,-1.11,.77),(.06,-1.11,.77),.008),.01)
    S.g('b').merge(solid(s,1.,'palestone',520 if lite else 4200)); return S
def pierced(m,x0,x1,z0,z1,y,t,mat):
    """stone panel with a wide lobed opening, its edge splayed, seen from both sides"""
    c=np.array([(x0+x1)/2,(z0+z1)/2]); A=np.linspace(0,2*np.pi,21)[:-1]; f=lambda a:1+.13*np.cos(4*a)+.05*np.cos(8*a); q=np.array([(np.cos(a)*(x1-x0)*.335*f(a),np.sin(a)*(z1-z0)*.335*f(a)) for a in A])
    def edge(a): u=np.array([np.cos(a)*(x1-x0)/2,np.sin(a)*(z1-z0)/2]); return c+u/max(abs(np.cos(a)),abs(np.sin(a)))
    e=np.array([edge(a) for a in A]); j=lambda Q,v:np.c_[Q[:,0],np.full(len(Q),v),Q[:,1]]; w=lambda R:np.concatenate([R,R[:,:1]],1)
    grid(m,w(np.stack([j(e,y-t/2),j(q*1.17+c,y-t/2),j(q+c,y-t*.22),j(q+c,y+t*.22),j(q*1.17+c,y+t/2),j(e,y+t/2)])),I[mat],smooth=False,flip=True)
def _stream(lite,l=13.,w=17.6,deep=2.9,n=5):
    """palace bridge over two arches: a broad deck of long stones in three lanes between raised kerbs; round arches of wedge stones with a carved face between them, weathered boulders left sticking out under the edge; pierced panels with lotus balusters between ball-headed posts, and a beast on each end post"""
    from sdf import S as D
    from landmarks import solid
    S=H.Scene(); g=S.g('bridge'); r_=S.g('rail'); K='palestone'; zz=lambda y:.06+.30*(1-(2*y/l)**2); R=np.random.default_rng(31); hw=w/2; ac,ar=2.55,1.80; zs=-deep+.55      # arch centres, radius, springing
    Y=np.linspace(-l/2,l/2,11); arc=lambda c,r=ar,k=9:[(c+np.cos(q)*r,zs+np.sin(q)*r) for q in np.linspace(np.pi,0,k if not lite else 7)]
    for s_ in(-1,1):
        W=frame((s_*hw,0,0),(0,s_*1.,0),(-s_*1.,0,0),(0,0,1)); O=[]; zk=lambda u:zz(u)-.30
        out=[(-l/2,-deep)]; [out.extend([(c-ar,-deep),*arc(c),(c+ar,-deep)]) for c in(-ac,ac)]; out+=[(l/2,-deep)]+[(u,zk(u)) for u in Y[::-1]]; poly(g,W,out,0.,K)
        for c in(-ac,ac):
            N=5 if lite else 13; A=np.linspace(np.pi,0,N+1)
            for i,(a,b) in enumerate(zip(A[:-1],A[1:])): d=.055+.012*(i%2); f=lambda q,r,y:(c+np.cos(q)*r,y,zs+np.sin(q)*r); e=.010 if not lite else 0; a_,b_=a-e,b+e; quad(g,W,f(b_,ar,-d),f(b_,ar+.44,-d),f(a_,ar+.44,-d),f(a_,ar,-d),K); quad(g,W,f(a_,ar+.44,-d),f(b_,ar+.44,-d),f(b_,ar+.44,0),f(a_,ar+.44,0),K); quad(g,W,f(b_,ar,-d),f(a_,ar,-d),f(a_,ar,.1),f(b_,ar,.1),K)
            [bump(g,W,c+q*(ar+.22)-.22,c+q*(ar+.22)+.22,-deep,zs,.06,K) for q in(-1,1)]
        if not lite:          # joints of the courses, left out where the arches stand
            zc=np.arange(-deep+.46,-.30,.46)
            for k,z in enumerate([-deep,*zc]):
                free=lambda u,z_:all(np.hypot(u-c,max(z_-zs,0))>ar+.47 for c in(-ac,ac))
                U=np.arange(-l/2,l/2,.2); k and [quad(g,W,(u,-.004,z-.008),(u+.2,-.004,z-.008),(u+.2,-.004,z+.008),(u,-.004,z+.008),'ledger') for u in U if free(u,z) and free(u+.2,z) and z<zk(u)-.05]
                [quad(g,W,(u-.007,-.004,z),(u+.007,-.004,z),(u+.007,-.004,z+.46),(u-.007,-.004,z+.46),'ledger') for u in np.arange(-l/2+.7+.55*(k%2),l/2-.2,1.15) if free(u,z) and free(u,z+.46) and z+.46<zk(u)]
        grid(r_,np.array([[(s_*(hw+o),u,zz(u)+h) for o,h in((-.62,-.30),(.16,-.30),(.16,-.10),(.10,-.06),(.10,.12),(-.50,.12),(-.50,-.1))] for u in Y]),I[K],smooth=False,flip=s_<0)
        for u in(-l*.355,-l*.12,l*.12,l*.355):       # old stones, darker than the rest
            m=D((-.36,-.66,-.30),(.36,.30,.30),.035); m.E((0,-.12,0),(.25,.46,.20),.05); m.E((.03,-.44,.05),(.19,.17,.15),.06); m.E((-.05,-.30,-.05),(.22,.20,.17),.06); b_=solid(m,1.,'reefrock',60 if lite else 420); g.merge(b_,W@T((u,-.10,zk(u)-.10),rz=R.uniform(-.1,.1)))
        m=D((-.40,-.16,-.46),(.40,.16,.46),.024); m.E((0,.05,0),(.30,.09,.36),.02); m.two(lambda q:m.E((q*.12,-.04,.10),(.075,.05,.060),.015)); m.E((0,-.06,-.02),(.075,.06,.075),.02); m.two(lambda q:m.E((q*.13,-.02,.21),(.11,.04,.04),.02)); m.cut(m.cap((-.15,-.06,-.17),(.15,-.06,-.17),.030),.01); m.two(lambda q:m.E((q*.24,.0,.26),(.07,.04,.09),.02)); g.merge(solid(m,1.,K,80 if lite else 900),W@T((0,-.02,-.95)))
        # the railing
        x=s_*(hw-.20); P=np.linspace(-l/2+.28,l/2-.28,n+2)
        for i,y in enumerate(P):
            end=i in(0,n+1); h=zz(y)+.12; q=.25 if end else .18; top=1.18 if end else .86; E=frame((x,y,h),(1,0,0),(0,1,0),(0,0,1)); c_=.05
            lathe(r_,[(q*1.30,-.35),(q*1.30,top-.03),(q*1.14,top)],4,I[K],c=(x,y,h),smooth=False,rot=np.pi/4)
            if end: lathe(r_,[(q*1.0,top),(q*1.02,top+.05),(q*1.50,top+.20),(q*1.55,top+.27),(q*1.42,top+.30)],12 if not lite else 8,I[K],c=(x,y,h)); lite or [lathe(r_,[(.01,0),(.055,.06),(.060,.14),(.02,.20)],6,I[K],c=(x+np.cos(a)*q*1.36,y+np.sin(a)*q*1.36,h+top+.04),cap=False) for a in np.arange(12)*np.pi/6]
            else: lathe(r_,[(q*.92,top),(q*.86,top+.05),(q*1.16,top+.11),(q*1.18,top+.15),(q*.72,top+.18),(q*.70,top+.21),(q*1.0,top+.28),(q*1.04,top+.36),(q*.86,top+.45),(q*.45,top+.51),(.01,top+.53)],8 if lite else 12,I[K],c=(x,y,h))
            if i==n+1: continue
            y1=P[i+1]; A0,A1=y+(.24 if end else .17),y1-(.24 if i==n else .17); L=A1-A0; h0,h1=zz(A0)+.12,zz(A1)+.12; c=np.array([0,1.,(h1-h0)/L]); c/=np.linalg.norm(c); G=frame((x,A0,h0),c,(-1.,0,0),np.cross(c,(-1.,0,0))); m=M(); zt=.66
            if lite: box(m,(L/2,0,zt/2),(L,.13,zt),0,I[K])
            else:
                for k in(0,1): u0,u1=L*k/2+.10,L*(k+1)/2-.10; pierced(m,u0,u1,.06,zt,0.,.13,K)
                for u,k in((L/2,1.),(.03,.8),(L-.03,.8)): lathe(m,[(.13*k,.0),(.15*k,.05),(.09*k,.10),(.155*k,.24),(.13*k,.36),(.075*k,.43),(.10*k,.46),(.17*k,.58),(.15*k,zt)],9,I[K],c=(u,0,0),cap=False); box(m,(u,0,zt/2),(.20,.10,zt),0,I[K])
            sweep(m,[(-.13,-.07),(.13,-.07),(.15,.0),(.10,.09),(-.10,.09),(-.15,.0)],np.array([(0,0,zt+.07),(L,0,zt+.07)]),I[K]); r_.merge(m,G)
        for y,d in((P[0],1),(P[-1],-1)):       # crouching beast, chest to the way in
            m=D((-.30,-.40,-.02),(.30,.42,.52),.018); m.E((0,.10,.19),(.185,.26,.185),.05); m.E((0,-.08,.20),(.165,.19,.17),.05); m.E((.03,-.21,.33),(.125,.125,.118),.03); m.E((.04,-.315,.30),(.085,.065,.060),.02); m.two(lambda q:(m.E((q*.14,.17,.09),(.075,.15,.095),.02),m.L((q*.10,-.12,.14),(q*.115,-.27,.04),.060,.050,.02),m.E((.03+q*.105,-.16,.42),(.030,.040,.045),.01),m.E((.035+q*.045,-.325,.345),(.022,.018,.018),.006))); m.L((0,.33,.20),(.06,.30,.36),.045,.030,.03); m.u(m.box((0,0,.015),(.24,.34,.03),.01),.01)
            r_.merge(solid(m,1.,K,180 if lite else 1700),T((x,y,zz(y)+.12+1.46),rz=0 if d>0 else np.pi))
    for c in(-ac,ac): Q=arc(c,ar,9); grid(g,np.array([[(x,u,z) for u,z in [(c-ar,-deep),*Q,(c+ar,-deep)]] for x in(-hw,hw)]),I['ledger'],smooth=False,flip=False)
    X=(-hw+.50,-2.95,-2.60,2.60,2.95,hw-.50); up=(0,.06,.03,.06,0)
    grid(g,np.array([[(x,u,zz(u)-.03) for u in Y] for x in(-hw+.45,hw-.45)]),I['moss' if 'moss' in I else 'duff'],smooth=False)
    for k,(a,b) in enumerate(zip(X[:-1],X[1:])):
        narrow=b-a<.5; V=np.linspace(-l/2,l/2,(7 if lite else 9) if narrow else (11 if lite else 22))
        for i,(u,v) in enumerate(zip(V[:-1],V[1:])):
            U=[a,b] if narrow or lite else [a,*np.clip(np.arange(a+(.55 if i%2 else 1.15)+R.uniform(-.12,.12),b-.45,1.45),a,b),b]
            for p,q in zip(U[:-1],U[1:]): e=.016 if not lite else 0; d=up[k]+R.uniform(-.006,.006); g.add(np.array([(p+e,u+e,zz(u)+d),(q-e,u+e,zz(u)+d),(q-e,v-e,zz(v)+d),(p+e,v-e,zz(v)+d)]),[[0,1,2,3]],[[(p,u),(q,u),(q,v),(p,v)]],I['rawgranite' if not narrow else K],R.random())
    return S
