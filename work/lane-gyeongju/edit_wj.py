s=open('sights.py').read()
a=s.index('def woljeonggyo('); b=s.index('def mounds(at')
new='''def upturn(g,at,way,h=1.3,mat='ridgetile'):
    """ridge-end tile of the Silla kind: a tall fin whose head curls back over the ridge. way points along the ridge, inwards"""
    k=h/1.32; p=np.array([(.44,-.12),(.36,.34),(.33,.72),(.42,.98),(.62,1.14),(.60,1.27),(.38,1.32),(.10,1.24),(-.08,1.02),(-.16,.66),(-.15,.30),(-.10,-.12)])*k; w=np.asarray(way,float); w=w/np.linalg.norm(w); extrude(g,p,.30*k,I[mat],T=frame(at,w,np.cross(UP,w),UP))
    c=np.array([(-.17,.0),(-.21,.36),(-.22,.70),(-.13,1.06),(.08,1.30),(.0,1.0),(-.10,.68),(-.09,.32),(-.06,.0)])*k; extrude(g,c,.42*k,I[mat],T=frame(at,w,np.cross(UP,w),UP))
def fret(g,W,x0,x1,o,z0,z1,mat='green',unit=.92,t=.055):
    """railing panel of key-shaped bars, each unit turned round against the last"""
    n=max(1,int(round((x1-x0)/unit))); u=(x1-x0)/n; H_=z1-z0; b=lambda a,c,p,q:box(g,((a+c)/2,-o,(p+q)/2),(abs(c-a)+t,t,abs(q-p)+t),0,I[mat],T=W)
    for i in range(n):
        x=x0+u*i; f=(lambda z:z) if i%2 else (lambda z:H_-z); q=lambda k,z:(x+u*k,z0+f(H_*z)); 
        for (a,p),(c,r) in((q(0,0),q(.72,0)),(q(.72,0),q(.72,.62)),(q(.24,.40),q(.24,1.)),(q(.24,1.),q(1,1.)),(q(.24,.40),q(.50,.40)),(q(.72,.62),q(1.,.62))): b(a,c,p,r)
def strut(g,W,x,o,z,h=.62,w=.98,fine=True):
    """brace shaped like the letter for person that carries the purlin between two columns"""
    q=np.array([(-w/2,0),(-w/2+.20,0),(0,h-.24),(w/2-.20,0),(w/2,0),(.09,h),(-.09,h)]); extrude(g,q,.13,I['green'],T=W@frame((x,-o,z),(1,0,0),(0,1,0),(0,0,1)))
    if fine: q=np.array([(-w/2+.10,.05),(-w/2+.17,.05),(0,h-.15),(w/2-.17,.05),(w/2-.10,.05),(0,h-.07)]); extrude(g,q,.15,I['orange'],T=W@frame((x,-o,z),(1,0,0),(0,1,0),(0,0,1)))
SIGN=dict(jeong=((.02,.80,.40,.80),(.21,1,.21,0),(.05,.96,.11,.86),(.37,.96,.31,.86),(.19,.62,.02,.36),(.23,.62,.38,.44),(.48,.92,.98,.92),(.52,.80,.94,.80),(.46,.67,1,.67),(.73,1,.73,.67),(.54,.55,.54,.02),(.54,.55,.92,.55),(.92,.55,.92,.02),(.56,.38,.90,.38),(.56,.22,.90,.22)),
 wol=((.26,1,.26,.30),(.26,.30,.12,.0),(.26,1,.78,1),(.78,1,.78,.0),(.28,.70,.76,.70),(.28,.42,.76,.42)),
 gyo=((.02,.76,.36,.76),(.19,1,.19,0),(.18,.68,.02,.38),(.21,.66,.36,.48),(.48,.97,.92,1),(.42,.82,1,.82),(.70,.98,.44,.62),(.72,.82,.98,.62),(.58,.68,.84,.68),(.58,.68,.58,.52),(.84,.68,.84,.52),(.58,.52,.84,.52),(.46,.42,.46,0),(.46,.42,.96,.42),(.96,.42,.96,0),(.60,.30,.82,.30),(.60,.30,.60,.10),(.82,.30,.82,.10),(.60,.10,.82,.10)))
def signboard(g,W,o,z,w=2.5,h=1.0,words=('gyo','jeong','wol')):
    """name board under the eaves, read from right to left, leaning forward"""
    M_=W@frame((0,-o,z),(1,0,0),(0,np.cos(.16),-np.sin(.16)),(0,np.sin(.16),np.cos(.16))); box(g,(0,0,0),(w,.10,h),0,I['blackmetal'],T=M_); [box(g,(0,-.02,s*h/2),(w+.16,.16,.12),0,I['reddk'],T=M_) for s in(-1,1)]; [box(g,(s*w/2,-.02,0),(.12,.16,h),0,I['reddk'],T=M_) for s in(-1,1)]
    e=h*.70; n=len(words)
    for i,k in enumerate(words):
        x=(i-(n-1)/2)*w/n*.92
        for a,b,c,d in SIGN[k]: p,q=np.array([x+(a-.5)*e,(b-.5)*e]),np.array([x+(c-.5)*e,(d-.5)*e]); L=np.linalg.norm(q-p); box(g,(0,0,0),(L+.05,.03,.055),0,I['edgewhite'],T=M_@frame((*((p+q)/2)[:1],-.06,((p+q)/2)[1]),((q-p)[0]/L,0,(q-p)[1]/L),(0,1,0),(-(q-p)[1]/L,0,(q-p)[0]/L)))
def woljeonggyo(l=76.1,bays=23,w=10.6,at=44.45,gate=(16.8,9.4),piers=(-19.86,-6.62,6.62,19.86),shore=31.5,water=8.6,plat=13.6,ground=1.35):
    """roofed bridge on four boat-shaped stone piers with a gatehouse of two storeys at each end. x runs along the bridge, z = 0 is the floor"""
    import landmarks as L, works; F,N=H.Scene(),H.Scene(); P_=[]; two=((F,False),(N,True))
    def add(K,T_,keep):
        for Q,k in zip((F,N),K[:2]):
            for nm,m in L.full(k): Q.g(nm+'_p').merge(m,T_)
            for nm,q in k.inst.items(): Q.put(nm,T_@np.concatenate(q))
            Q.lib.update(k.lib)
        P_.extend((a,(T_@np.r_[np.asarray(p_,float),1])[:3],T_[:3,:3]@np.asarray(n_,float)) for a,p_,n_ in K[2] if a in keep)
    # roofed walk: outer columns with railings, two inner rows, a lean-to roof along each edge of the deck
    c=dict(w=l,d=w,nx=bays,ny=3,roof='mat',steps=0,col=2.9,base=0.,over=2.2,front='O',back='O',side='O',podium=False); add(L.hall(c),np.eye(4),('seokkarae','sumaksae','yongmaru')); X=np.linspace(-l/2,l/2,bays+1); X=np.array(H.spans(l,bays,1.16)).cumsum()-l/2; X=np.r_[-l/2,X]; e0,e1=w/2+.22,w/2+2.0; za,zb=-.12,-1.16; m=(X[:-1]+X[1:])/2
    for S,fine in two:
        g=S.g('walk'); S.lib.update(ik=('m',H.wing())) if fine else None; box(g,(0,0,-.10),(2*(at-gate[1]/2),w,.2),0,I['slab']); box(g,(0,0,-1.0),(2*shore+9,w-.5,1.7),0,I['dark']); [box(g,(0,s*(w/2-.02),-.16),(2*shore+13,.34,.34),0,I['red']) for s in(-1,1)]
        for s in(-1,1):
            W=T(rz=0 if s<0 else np.pi); [lathe(g,[(.25,0),(.235,3.9)],12 if fine else 6,I['red'],c=(x,s*2.6,0),cap=False) for x in X]; box(g,(0,s*2.6,3.55),(l,.24,.40),0,I['green']); [strut(g,W,x,w/2+.05,2.94,.52,.90,fine) for x in m]
            for x0,x1 in zip(X[:-1],X[1:]):
                a,b=x0+.2,x1-.2; [box(g,((a+b)/2,s*w/2,z),(b-a,d,h_),0,I['red']) for z,d,h_ in((.10,.16,.16),(.52,.09,.09),(.86,.11,.10))]; box(g,((a+b)/2,s*w/2,.68),(.09,.09,.34),0,I['red']); [fret(g,W,p+.05,q-.05,w/2,.21,.44,unit=.78,t=.045) for p,q in((a,(a+b)/2),((a+b)/2,b))] if fine else box(g,((a+b)/2,s*w/2,.32),(b-a,.04,.24),0,I['green'])
            x=l/2+1.1; sl=np.array([0,s*(e1-e0),zb-za]); sl/=np.linalg.norm(sl); nz=np.cross((s*1.,0,0),sl)*-1; nz*=np.sign(nz[2]); ln=np.hypot(e1-e0,zb-za)
            if fine:
                n=int(2*x/.36); S.put('cend',[frame((-x+.36*i+.18,s*e1,zb+.04),(1.,0,0) if s<0 else (-1.,0,0),-sl,nz) for i in range(n)]); S.put('kend',[frame((-x+.36*i,s*e1,zb),(1.,0,0) if s<0 else (-1.,0,0),-sl,nz) for i in range(n+1)])
                for i in range(n): H.strip(g,[(-x+.36*i+.18,s*e1,zb+.04),(-x+.36*i+.18,s*(e0+e1)/2,(za+zb)/2+.01),(-x+.36*i+.18,s*e0,za+.04)],None,H.RT,I['tile'],.345,4)
                S.put('rafter',[frame((-x+.36*i+.1,s*(e1-.10),zb-.16),(1.,0,0) if s<0 else (-1.,0,0),(-sl+[0,0,-.12])/np.linalg.norm(-sl+[0,0,-.12]),nz)@T(s=(.72,.55,.72)) for i in range(n)])
                S.put('ik',[W@frame((-s*u if s>0 else u,-(w/2+.10),-1.92),(1,0,0),(0,1,0),(0,0,1))@T(s=(.95,1.15,1.05)) for u in np.arange(-shore-2,shore+2.1,.8275)])
            q=np.array([(-x,s*e1,zb),(x,s*e1,zb),(x,s*e0,za),(-x,s*e0,za)]); ff=[[0,1,2,3]] if s<0 else [[3,2,1,0]]; uv=[(0,-x/.36),(0,x/.36),(ln*1.1/.345,x/.36),(ln*1.1/.345,-x/.36)]; g.add(q+[0,0,0 if fine else .07],ff,[uv if s<0 else uv[::-1]],I['tilec' if fine else 'roofpat'],.5); lo=np.array([(-x,s*e1,zb-.02),(x,s*e1,zb-.02),(x,s*e0,zb-.02),(-x,s*e0,zb-.02)])+[0,0,-.05]; g.add(lo,[f_[::-1] for f_ in ff],None,I['green'],.5)
            face(g,np.array([[(-x,s*e1,zb-.16),(-x,s*e1,zb+.06)],[(x,s*e1,zb-.16),(x,s*e1,zb+.06)]]),'green',(0,s,0)); box(g,(0,s*(e0-.03),za+.12),(2*x,.26,.20),0,I['ridgetile'])
            if not fine: face(g,np.array([[(-shore-4,s*(w/2+.3),-1.92),(-shore-4,s*(w/2+.7),-1.2)],[(shore+4,s*(w/2+.3),-1.92),(shore+4,s*(w/2+.7),-1.2)]]),'greendk',(0,s,-.4))
            box(g,(0,s*(w/2+.02),-2.18),(2*shore+9,.46,.52),0,I['reddk'])
        for x in np.arange(-shore-3,shore+3.1,1.655): box(g,(x,0,-2.18),(.34,w,.44),0,I['reddk'])
        # corbels: beams along the bridge, longer in each course, with the ends of cross beams between them
        for cx in(*piers,-shore-2.7,shore+2.7):
            for k,(hl,z) in enumerate(((2.75,-3.72),(3.55,-2.94))):
                h_=.50; r=np.array([(-hl,.16),(-hl+.10,.02),(-hl+.34,-.10),(-hl+.62,-.10),(-hl+.74,0),(hl-.74,0),(hl-.62,-.10),(hl-.34,-.10),(hl-.10,.02),(hl,.16),(hl,h_-.06),(hl-.08,h_),(-hl+.08,h_),(-hl,h_-.06)]) if fine else np.array([(-hl,.1),(-hl+.4,-.08),(hl-.4,-.08),(hl,.1),(hl,h_),(-hl,h_)])
                for y in np.linspace(-w/2+.1,w/2-.1,7 if fine else 3): extrude(g,r,.42,I['reddk'],T=frame((cx,y,z),(1,0,0),(0,1,0),(0,0,1)))
                for u in np.arange(-hl+.75,hl-.7,.80): box(g,(cx+u,0,z-.14),(.32,w+.62,.28),0,I['reddk'])
                box(g,(cx,0,z+.2),(2*hl-1.6,w-.5,.6),0,I['dark'])
            for u in np.arange(-3.,3.1,1.): box(g,(cx+u,0,-2.50),(.32,w+.62,.26),0,I['reddk'])
        g=S.g('piers')
        for x in piers:
            hull=lambda e,z0,z1,mat,top:L.prism(g,np.array([(-1.55-e,-w/2-.6),(0,-w/2-3.3-e*1.5),(1.55+e,-w/2-.6),(1.55+e,w/2+.6),(0,w/2+3.3+e*1.5),(-1.55-e,w/2+.6)])+[x,0],z0,z1,mat,top); hull(.10,-water-2.6,-water+.9,'ashlar','slab'); hull(0,-water+.8,-4.42,'ashlar','slab'); hull(.13,-4.44,-3.98,'stone','slab')
        for s in(-1,1):
            x0,x1,xe=s*shore,s*(at-gate[1]/2-3.9),s*(at+gate[1]/2+3.6); L.prism(g,[(x0,-w/2-.9),(x0+s*2.2,-w/2-3.2),(x1+s*1.,-w/2-3.2),(x1+s*1.,w/2+3.2),(x0+s*2.2,w/2+3.2),(x0,w/2+.9)],-water-2.6,-4.0,'ashlar','slab')
            H.ashlar(g,np.eye(4),*sorted((x1,xe)),-plat+.12,plat-.12,-water-2.6,-.30,'ashlar','slab'); H.ashlar(g,np.eye(4),*sorted((x1-s*.1,xe+s*.1)),-plat,plat,-.32,0.,'stone','slab')
            for y in (-1,1): r=[(xe-s*.15,y*6.6,0),(xe-s*.15,y*(plat-.2),0),(x1+s*.2,y*(plat-.2),0),(x1+s*.2,y*(w/2+2.2),0)]; works.rail(g,r,1.0,1.55,'stone',fine); box(g,(xe-s*.05,y*6.45,.62),(.36,.36,1.3),.04,I['stone'])
            W=frame((xe,0,0),(0,s*1.,0),(-s*1.,0,0),UP); run=8.2; q=lambda y0,y1:np.array([(y0,y1)]); g.add(np.array([(-2.6,0,.0),(-2.6,-run,-ground),(2.6,-run,-ground),(2.6,0,.0)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['slab'],.5)
            for y in(-1,1):
                extrude(g,np.array([(.05,-ground-.4),(-run-.1,-ground-.4),(-run-.1,-ground+.10),(.05,.16)]),.34,I['stone'],T=W@frame((y*2.72,0,0),(0,1,0),(-1,0,0),UP)); n=7
                for k in range(n): z=-ground*(k+1)/(n+1); box(g,(y*4.6,-(k+.5)*.36,z-.30),(3.5,.39,.60),0,I['stone'],T=W)
                extrude(g,np.array([(.05,-ground-.4),(-n*.36-.5,-ground-.4),(-n*.36-.5,-ground+.14),(.05,.20)]),.36,I['stone'],T=W@frame((y*6.5,0,0),(0,1,0),(-1,0,0),UP))
                # stone post with a lion on its capital
                p=W@np.array([y*4.7,-run-2.2,-ground,1.]); b=S.g('lions'); box(b,(*p[:2],p[2]+.06),(2.0,2.0,.44),.05,I['granite']); lathe(b,[(.40,.26),(.36,1.2),(.33,3.86)],8,I['granite'],c=p[:3],rot=np.pi/8,smooth=False); lathe(b,[(.34,3.84),(.54,3.96),(.54,4.20),(.44,4.26)],8,I['granite'],c=p[:3],rot=np.pi/8,smooth=False)
                k=LION[0] if LION else LION.append(works.haetae(1.15,0.)[0]) or LION[0]; mm=M(); src=k.m['far']; kp=[i for i,f_ in enumerate(src.f)]; b.merge(src,W@T((y*4.7,-run-2.2,-ground+4.24),s=(1.,1.,1.)))
    # gatehouses: an open lower storey between plastered corner bays, a railed gallery on brackets, one roof over both
    gw,gd=gate; lo,fl,rim=4.4,5.86,1.5; up=dict(w=gw,d=gd,nx=5,ny=3,roof='pal',steps=2,between=False,col=2.75,base=0.,over=3.6,mid=1.35,front='O',back='O',side='O',podium=False); hh=H.Hall(**up); K=L.hall(up); t=H.tiers(hh)[0]; A,Bc=H.dims(t,0)[2:]; rz_=lambda s:T((s*at,0,0),rz=s*np.pi/2)
    for s in(-1,1): add(K,rz_(s)@T((0,0,fl)),('changbang','gongpo','oemokdori','buyeon','chunyeo') if s<0 else ())
    Hz=lambda x,o:float(H.surf(t,A,Bc,x,o)); 
    for S,fine in two:
        for s in(-1,1):
            B=rz_(s); g=S.g('gates'); G=B@T((0,0,fl)); R=t.XG-.35; [upturn(g,(G@[y*(R+.02),0,Hz(0,0)-.1+.16+.012*R+.46,1])[:3],G[:3,:3]@[-y,0,0],1.42) for y in(-1,1)]
            for y in(-1,1):
                for v in(-1,1): q=np.array([-y*1.,-v*1.,0])/2**.5; upturn(g,(G@[y*(A-.42),-v*(Bc-.42)*-1*-1,Hz(A-.42,Bc-.42)+.36,1])[:3],G[:3,:3]@(q*[1,-1,1] if 0 else np.array([-y,v,0.])/2**.5),.58); oe=Bc-(A-t.XG)-.25; upturn(g,(G@[y*(t.XG-.16),-v*(oe-.05),Hz(t.XG-.16,oe)+.26,1])[:3],G[:3,:3]@[0,v*1.,0],.50)
            box(g,(0,0,fl-.12),(gw+2*rim-.1,gd+2*rim-.1,.22),0,I['red'],T=B); box(g,(0,0,fl-.45),(gw+.4,gd+.4,.5),0,I['dark'],T=B); cu,cv=t.cu,t.cv
            for x in cu[1:-1]: [lathe(g,[(.27,0),(.25,lo+.4)],10 if fine else 6,I['red'],c=(B@[x,y,0,1])[:3],cap=False) for y in cv[1:-1]]; box(g,(x,0,lo-.1),(.26,gd,.42),0,I['green'],T=B)
            for k in range(4):
                W=B@T(rz=k*np.pi/2); U,o,ov=(cu,gd/2,gw/2) if k%2==0 else (cv,gw/2,gd/2); bx=lambda x0,x1,o_,z0,z1,d,mat_:box(g,((x0+x1)/2,-o_,(z0+z1)/2),(x1-x0,d,z1-z0),0,I[mat_],T=W); n=len(U)-1
                for x in U[:-1]: lathe(g,[(.44,-.02),(.42,.06),(.32,.12)],10,I['stone'],c=(W@[x,-o,0,1])[:3]) if fine else None; lathe(g,[(.285,.02),(.28,1.9),(.255,lo)],12 if fine else 6,I['red'],c=(W@[x,-o,0,1])[:3],cap=False)
                if fine: S.put('cl2c',[W@frame((x,-o,lo),(1,0,0),(0,1,0),(0,0,.86)) for x in U]); S.put('cl2c',[W@frame((U[-1],-o,lo),(2**-.5,2**-.5,0),(-1.36*2**-.5,1.36*2**-.5,0),(0,0,.86))])
                else: bx(U[0],U[-1],o+.42,lo+.28,fl-.62,.55,'greendk')
                e=ov+rim; bx(-e,e,o+rim,fl-.66,fl+.04,.22,'red'); bx(-e-.3,e+.3,o+rim+.02,fl+.54,fl+.63,.10,'red'); bx(-e-.3,e+.3,o+rim+.04,fl+.90,fl+1.0,.10,'red'); ps=[-e,*U,e]; [bx(x-.06,x+.06,o+rim+.02,fl,fl+.92,.12,'red') for x in ps[:-1]]
                for x0,x1 in zip(ps[:-1],ps[1:]): (fret(g,W,x0+.10,x1-.10,o+rim+.01,fl+.12,fl+.46) if fine else bx(x0+.06,x1-.06,o+rim,fl+.08,fl+.50,.04,'green'))
                for i in range(n):
                    a,b=U[i]+.24,U[i+1]-.24; c_=(a+b)/2; nm=next(q for m_,q in H.CHB if b-a<=m_+1. or q=='chang2'); H.tbox(g,W,a-.04,b+.04,o+.02,lo-.42,lo,.24,nm); strut(g,W,c_,o+.05,lo+.06,.66,1.0,fine); strut(g,W,c_,o+.24,fl+2.80,.62,.96,fine)
                    # upper storey: red panels with a barred window
                    z0,z1=fl+.02,fl+2.33; bx(a,b,o-.06,z0,z1,.06,'red'); u,v=a+(b-a)*.10,b-(b-a)*.10; p_,q_=fl+1.02,fl+2.02; two_=k%2==0 and i==n//2
                    for x0,x1 in(((u,c_-.10),(c_+.10,v)) if two_ else ((u,v),)):
                        bx(x0,x1,o-.02,p_,q_,.03,'dark'); [bx(x0-.10,x1+.10,o+.02,z-.06,z+.06,.12,'red') for z in(p_-.06,q_+.06)]; [bx(z-.06,z+.06,o+.02,p_,q_,.12,'red') for z in(x0-.04,x1+.04)]; [bx(z-.028,z+.028,o+.02,p_,q_,.06,'red') for z in np.arange(x0+.12,x1-.04,.15 if fine else .30)]
                    if k%2==0 and 0<i<n-1: continue
                    # lower storey: plaster above and below a barred window
                    zs=(.10,.34,1.42,1.62,2.72,2.92,lo-.60,lo-.42); [bx(a,b,o,zs[j],zs[j+1],.20,'red') for j in(0,2,4,6)]; bx(a,b,o-.03,zs[1],zs[2],.10,'white'); bx(a,b,o-.03,zs[5],zs[6],.10,'white'); [bx(x0,x1,o,zs[3],zs[4],.18,'red') for x0,x1 in((a,a+.18),(b-.18,b))]; [bx(z-.03,z+.03,o,zs[3],zs[4],.07,'red') for z in np.arange(a+.30,b-.2,.17 if fine else .34)]
                if k==0: signboard(g,W,o+1.15,fl+3.35)
    y=-w/2; return F,N,P_+[pt('gyogak',piers[1],y-2.6,-water*.75),pt('chimi',*(rz_(-1)@[t.XG,-.2,fl+Hz(0,0)+1.2,1])[:3]),pt('seokju',*(rz_(-1)@[4.7,-gd/2-14.4,1.,1])[:3],(-1.,0,0))]
LION=[]
'''
s=s[:a]+new+s[b:]
open('sights.py','w').write(s)
