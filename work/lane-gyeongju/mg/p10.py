F='../../src/pages/place/tour3d/diorama/'
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
ed(F+'gable.ts',[("sides[2] === DOOR || (sides[2] >> 2) === DOOR ? 2 : 0","(sides[2] & 3) === DOOR ? 2 : 0")])
ed(F+'palette.ts',[("claytile: 40, lawn: 31","claytile: 40, ocherbrick: 17, lawn: 31"),("claytile: [198, 98, 62],","claytile: [198, 98, 62], ocherbrick: [184, 128, 84],")])
ed('parts.py',[("'sheetroof','claytile']","'sheetroof','claytile','ocherbrick']")])
ed('pack.py',[("**({'town':True} if D['spec'].get('hillside') else {})","**({'town':True} if (D['spec'].get('hillside') or {}).get('gable') is None and D['spec'].get('hillside') else {})")])
s=open('sights.py').read(); a="def cloth(g,a,b,drop,mat,r,sway=.18):"; assert s.count(a)==1
s=s.replace(a,'''def clockgate(w=8.5,d=8.3,eave=2.7,rise=6.1,tower=(2.6,-.7,3.3,14.2,4.3),arch_=(-10.2,1.4,7.2,8.0,4.9,5.3),brick='ocherbrick',seed=2):
    """brick arch and clock tower of a village square: a steep gabled shop with the tower rising through its roof, and an arched gate beside it joined by a wall. The square lies to the front (-y).
    tower: x, y, side, height, spire. arch_: x, y, width, height, width and height of its opening"""
    import landmarks as L; S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); clay=lambda i,s=.5:(i+.08+s*.84)/8; k=rise/(w/2)
    def tiled(P,uv,m='claytile',n=1,s=.5): P=np.asarray(P,float); g.add(P,[list(range(len(P)))],[[tuple(v) for v in uv]],I[m],clay(n,s))
    # shop: walls run up into the gable, a door under an arch and a mullioned window on either side
    G=np.array([(-w/2,-1.2),(w/2,-1.2),(w/2,eave),(0,eave+rise),(-w/2,eave)]); extrude(g,G,d,I['white']); box(g,(0,0,-.3),(w+.12,d+.12,1.0),0,I['stone'])
    o,e,t=.55,.45,.2; sl=np.hypot(w/2+o,(w/2+o)*k)
    for s in(-1,1):
        q=lambda x,y,dz=0:(s*x,y,eave+rise+.12-x*k+dz); A=[q(w/2+o,-d/2-e),q(w/2+o,d/2+e),q(0,d/2+e),q(0,-d/2-e)]; U_=[(1,1),(1+d+2*e,1),(1+d+2*e,1+sl),(1,1+sl)]; A,U_=(A,U_) if s>0 else (A[::-1],U_[::-1]); tiled(A,U_)
        lo=[(x,y,z-t) for x,y,z in A][::-1]; g.add(lo,[[0,1,2,3]],None,I['white'],.5); E=[q(w/2+o,-d/2-e,-t),q(w/2+o,d/2+e,-t),q(w/2+o,d/2+e),q(w/2+o,-d/2-e)]; g.add(E if s>0 else E[::-1],[[0,1,2,3]],None,I['timber'],.5)
        for y in(-1,1):
            Y=y*(d/2+e); B=[q(w/2+o,Y,-.34),q(0,Y,-.34),q(0,Y,.02),q(w/2+o,Y,.02)]; B=B if (s>0)==(y>0) else B[::-1]; g.add(B,[[0,1,2,3]],None,I['timber'],.5); g.add([(a,b-y*.07,c) for a,b,c in B][::-1],[[0,1,2,3]],None,I['timber'],.5)
    box(g,(0,0,eave+rise+.12),(.26,d+2*e+.04,.16),0,I['claytile'])
    F_=T((0,-d/2,0)); B_=T((0,d/2,0),rz=np.pi)
    def pane(W,x,z,a,b,n=2,shut=True):
        box(g,(x,-.03,z+b/2),(a+.2,.10,b+.2),0,I['white'],T=W); box(g,(x,-.06,z+b/2),(a,.10,b),0,I['glass'],T=W); [box(g,(x+a*(i/n-.5),-.10,z+b/2),(.05,.07,b),0,I['white'],T=W) for i in range(1,n)]; [box(g,(x,-.10,z+b*i/3),(a,.06,.035),0,I['white'],T=W) for i in(1,2)]; box(g,(x,-.14,z-.12),(a+.34,.26,.09),0,I['stone'],T=W)
        for s in(-1,1):
            if shut: box(g,(x+s*(a*.75+.12),-.06,z+b/2),(a*.46,.09,b+.08),0,I['timber'],T=W); [box(g,(x+s*(a*.75+.12),-.12,z+b*(i+.5)/7),(a*.38,.03,.05),0,I['blackmetal'],T=W) for i in range(7)]
    pane(F_,0,eave+1.55,1.15,1.5); pane(F_,-2.3,.95,2.3,1.35,4,False); pane(B_,0,eave+1.55,1.15,1.5); pane(B_,.5,.9,3.0,1.4,5,False); [pane(T((s*w/2,0,0),rz=s*np.pi/2),y,.95,1.8,1.25,3,False) for s in(-1,) for y in(-2.,2.)]
    # door arch with alternating stones
    P=F_@T((1.35,0,0)); extrude(g,L.arch(1.6,2.7),.24,I['dark'],T=P); a=np.linspace(0,np.pi,12); n_=11
    for i in range(n_):
        u0,u1=np.pi*i/n_,np.pi*(i+1)/n_; R0,R1=.82,1.10; q=np.array([(R1*np.cos(u0),1.9+R1*np.sin(u0)),(R1*np.cos(u1),1.9+R1*np.sin(u1)),(R0*np.cos(u1),1.9+R0*np.sin(u1)),(R0*np.cos(u0),1.9+R0*np.sin(u0))]); extrude(g,q,.34,I[('dark','redroof','yellow')[i%3]],T=P)
    [box(g,(s*.96,0,.2+.36*i),(.28,.34,.34),0,I[('yellow','redroof','dark')[i%3]],T=P) for s in(-1,1) for i in range(5)]
    # clock tower
    x,y,a,h,sp=tower; W=T((x,y,0)); box(g,(0,0,h/2-.6),(a,a,h+1.2),0,I[brick],T=W); [box(g,(0,0,z),(a+b,a+b,c),0,I[m],T=W) for z,b,c,m in((h-.1,.16,.2,brick),(h+.06,.34,.14,'copper'))]
    p=a/2+.28; sl=np.hypot(p,sp)
    for i in range(4):
        R=T((x,y,0),rz=i*np.pi/2); V=np.array([(-p,-p,h+.13),(p,-p,h+.13),(0,0,h+.13+sp)]); tiled(V@R[:3,:3].T+R[:3,3],[(1,1),(1+2*p,1),(1+p,1+sl)],n=6)
        f=R@T((0,-a/2,0)); z=h-2.1
        for j in range(12): u=j*np.pi/6; box(g,(np.sin(u)*1.02,-.03,z+np.cos(u)*1.02),(.09,.08,.30 if j%3 else .38),0,I['white'],T=f@T((np.sin(u)*1.02,0,z+np.cos(u)*1.02))@np.block([[np.array([[np.cos(u),0,np.sin(u)],[0,1,0],[-np.sin(u),0,np.cos(u)]]),np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]])@T((-np.sin(u)*1.02,0,-z-np.cos(u)*1.02)))
        for u,l,b in((.35,.62,.10),(1.25,.86,.07)): q=np.array([(-b/2,-.12),(b/2,-.12),(b*.35,l),(-b*.35,l)])@np.array([[np.cos(u),-np.sin(u)],[np.sin(u),np.cos(u)]]); extrude(g,q+[0,z],.07,I['white'],T=f@T((0,-.05,0)))
        for s in(-1,1): extrude(g,L.arch(.52,1.25),.08,I['stone'],T=f@T((s*.42,-.02,z-2.9))); extrude(g,L.arch(.38,1.10),.08,I['white'],T=f@T((s*.42,-.05,z-2.84)))
    rod(g,(x,y,h+sp),(x,y,h+sp+1.),.03,'blackmetal',5)
    # gate
    x,y,W_,h,ow,oh=arch_; t=1.5; W=T((x,y,0)); q=L.arch(ow,oh,n=17)[2:]; V=np.r_[[(-W_/2,-1.2),(-ow/2,-1.2),(-ow/2,0)],q[::-1][1:-1],[(ow/2,0),(ow/2,-1.2),(W_/2,-1.2),(W_/2,h),(-W_/2,h)]]; extrude(g,V,t,I[brick],T=W)
    c=L.arch(ow,oh,n=17)[2:]; O=(c-[0,oh-ow/2])*[1+.62/ow*2,1+.62/ow*2]+[0,oh-ow/2]; O[[0,-1],1]=c[[0,-1],1]
    for s in(-1,1):
        f=W@T((0,s*(t/2+.03),0))
        for i in range(len(c)-1): extrude(g,np.array([c[i],O[i],O[i+1],c[i+1]]),.16,I['granite'],T=f,rnd=.3+.4*r.random())
        for u in(-1,1): [box(g,(u*(ow/2+.31),0,.25+.5*i),(.62,.16,.48),.02,I['granite'],T=f) for i in range(int((oh-ow/2)/.5)+1)]
        b=f@T((0,0,0)) if s<0 else f@T(rz=np.pi)
        for u,wd,z,hh in((0,.62,6.05,1.45),(-.86,.56,6.05,1.15),(.86,.56,6.05,1.15)): extrude(g,L.arch(wd+.14,hh+.1) if u==0 else np.array([(-wd/2-.07,0),(wd/2+.07,0),(wd/2+.07,hh+.07),(-wd/2-.07,hh+.07)]),.12,I['granite'],T=b@T((u,0,z))); extrude(g,L.arch(wd,hh) if u==0 else np.array([(-wd/2,0),(wd/2,0),(wd/2,hh),(-wd/2,hh)]),.12,I['white'],T=b@T((u,-.05,z+.03)))
        for u in(-1,1): box(g,(u*2.6,0,6.6),(.34,.14,1.3),0,I['granite'],T=b); box(g,(u*2.6,-.05,6.6),(.2,.12,1.12),0,I['white'],T=b)
    box(g,(0,0,5.72),(W_+.28,t+.28,.16),0,I['granite'],T=W); box(g,(0,0,5.58),(W_+.16,t+.16,.12),0,I[brick],T=W); box(g,(0,0,h+.06),(W_+.24,t+.24,.14),0,I['granite'],T=W)
    [box(g,(0,0,h+.2+.32*i),(1.9-.55*i,.5,.34),0,I['granite'],T=W) for i in range(3)]
    for u in(-1,1): box(g,(u*(W_/2-.75),0,h+.3),(.7,.7,.4),0,I['granite'],T=W); C=W@T((u*(W_/2-.75),0,h+.5)); V=np.array([(-.3,-.3,0),(.3,-.3,0),(.3,.3,0),(-.3,.3,0),(0,0,.95)]); g.add(V@C[:3,:3].T+C[:3,3],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],None,I['granite'],.6)
    a0,a1=x+W_/2-.1,-w/2+.1; box(g,((a0+a1)/2,y,2.0),(a1-a0,.6,6.2),0,I[brick]); box(g,((a0+a1)/2,y,5.15),(a1-a0,.76,.14),0,I['granite'])
    return S,None,[]
'''+a); open('sights.py','w').write(s)
