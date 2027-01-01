BW=59.4; BT=(41.1,40.9); BB=(46.6,46.7)   # the library: depth, and how far its roof and its foot reach to the south and to the north
def _sag(X,xs,xn,zs,zn,x0,z0,p): X=np.asarray(X,float); return z0+np.where(X<x0,(zs-z0)*(np.abs(X-x0)/(x0+xs))**p,(zn-z0)*(np.abs(X-x0)/(xn-x0))**p)
def book_top(X,Y): v=(np.asarray(Y,float)/BW+.5); return (1-v)*_sag(X,*BT,23.35,18.7,3.,12.85,1.94)+v*_sag(X,*BT,25.15,26.2,0.,13.2,1.94)
def book_foot(X,Y): v=(np.asarray(Y,float)/BW+.5); X=np.asarray(X,float); return (1-v)*_sag(X,*BB,12.45,5.35,0.,1.,2.19)+v*_sag(X,*BB,12.45,12.9,0.,1.,2.19)-3.6*v*(1-v)*np.clip(-X/46.6,0,1)**2
def open_book():
    """library shaped like an opened book lying face up: two curved sheets of pale stone, folded together at both ends, where the foot stands out further than the roof. The roof corners have a height each, so the sheets are twisted. Long side along X, the lake side is -Y, z=0 the forecourt.
    Corner heights, the fold and everything in front of the building are read from two photographs with the camera solved from the building's outline."""
    def make(fine):
        S=H.Scene(); g=S.g('b'); h=BW/2; n=44 if fine else 14; u=np.unique(np.r_[np.linspace(-1,1,n+1),[-20/41.1,12/40.9]]); fx=lambda u,R:np.where(u<0,u*R[0],u*R[1]); xt,xb=fx(u,BT),fx(u,BB); ys=np.array([-h,-11.,11.,h]) if not fine else np.array([-h,-20,-11,0,11,20,h]); ins=3.6; band=1.15
        top=np.stack([np.c_[xt,np.full(len(u),y),book_top(xt,y)] for y in ys],1); foot=np.stack([np.c_[xb,np.full(len(u),y),book_foot(xb,y)] for y in ys],1)
        for j in range(len(ys)-1):   # the roof with an open court in the middle, and the underside
            hole=(ys[j]>=-11)&(ys[j+1]<=11); k0,k1=[int(np.abs(xt-v).argmin()) for v in(-20,12)]
            for a,b in (((0,k0),(k1,len(u)-1)) if hole else ((0,len(u)-1),)): face(g,top[a:b+1,j:j+2],'wallwhite',UP,smooth=True)
            face(g,foot[:,j:j+2],'wallwhite',-UP,smooth=True)
        zc=12.6; prism(g,[(-20,-11),(12,-11),(12,11),(-20,11)],zc-.3,zc,'lawn','lawn'); prism(g,[(-20,-11),(-6,-11),(-6,11),(-20,11)],zc-.1,zc+.06,'greypaver','greypaver'); prism(g,[(-6,-11),(12,-11),(12,-3),(-6,-3)],zc-.1,zc+.05,'greydeck','greydeck')
        for p,q,to in(((-20,-11),(-20,11),(1,0,0)),((12,-11),(12,11),(-1,0,0)),((-20,-11),(12,-11),(0,1,0)),((-20,11),(12,11),(0,-1,0))): Q=np.linspace(p,q,9); face(g,np.stack([np.c_[Q,book_top(Q[:,0],Q[:,1])],np.c_[Q,0*Q[:,0]+zc]],1),'curtainglass',to,uv=np.stack([np.c_[np.linspace(0,np.hypot(*np.subtract(q,p)),9),book_top(Q[:,0],Q[:,1])],np.c_[np.linspace(0,np.hypot(*np.subtract(q,p)),9),0*Q[:,0]+zc]],1))
        for s in(-1,1):   # a long side: stone edge, deep reveal, glass
            y,yi=s*h,s*(h-ins); to=(0,s,0); E=lambda Y:(np.c_[xt,0*xt+Y,book_top(xt,Y)],np.c_[xb,0*xb+Y,book_foot(xb,Y)])
            def rim(Y): A,B=E(Y); d=B-A; d/=np.linalg.norm(d,axis=1)[:,None]; slope=np.abs(np.gradient(A[:,2])/np.gradient(A[:,0])); w=band*np.sqrt(1+np.minimum(slope,1.)**2)[:,None]; a=A+d*w; b=B-d*w; e=np.clip((1-np.abs(u))*9,0,1)[:,None]; return A,B,a,b
            A,B,a,b=rim(y); A2,B2,a2,b2=rim(yi); inx=lambda P,k:np.r_[P[:1]+np.array([[k,0,0]]),P[1:-1],P[-1:]-np.array([[k,0,0]])]; a,a2,b,b2=[inx(P,1.45) for P in(a,a2,b,b2)]
            face(g,np.stack([A,a],1),'wallwhite',to); face(g,np.stack([b,B],1),'wallwhite',to); face(g,np.stack([a,a2],1),'wallwhite',-UP,smooth=True); face(g,np.stack([b,b2],1),'wallwhite',UP,smooth=True)
            for e,q in((0,1.),(-1,-1.)): face(g,np.stack([np.stack([A[e],B[e]]),np.stack([a[e],b[e]])],1),'wallwhite',to); face(g,np.stack([np.stack([a[e],b[e]]),np.stack([a2[e],b2[e]])],1),'wallwhite',(q,0,0))
            hh=np.linalg.norm(a2-b2,axis=1); k=np.r_[0,np.cumsum(np.linalg.norm(np.diff((a2+b2)/2,axis=0),axis=1))]; face(g,np.stack([a2,b2],1),'bookglass',to,uv=np.stack([np.stack([k,hh],1),np.stack([k,0*k],1)],1))
            def edge(x):   # top and foot of the glass over one place of the long axis; the slanting ends cut it short
                hi=np.interp(x,a2[:,0],a2[:,2]); lo=np.interp(x,b2[:,0],b2[:,2])
                for e in(0,-1):
                    x0,z0,x1,z1=a2[e,0],a2[e,2],b2[e,0],b2[e,2]
                    if (x<x0 if e==0 else x>x0): hi=z0+(z1-z0)*(x-x0)/(x1-x0)
                return lo,hi
            X=np.arange(-43.4,43.5,1.07)
            if fine:
                r=np.random.default_rng(5+s)
                for i,x in enumerate(X):
                    lo,hi=edge(x)
                    if hi-lo<.5: continue
                    box(g,(x,yi+s*.16,(lo+hi)/2),(.11,.34,hi-lo),0,I['satinsteel'],.6)
                    if i+1<len(X):
                        l2,h2=edge(X[i+1]); z=max(lo,l2)+r.uniform(.6,2.8)
                        while z<min(hi,h2)-.3: box(g,(x+.535,yi+s*.05,z),(1.0,.10,.05),0,I['satinsteel'],.5); z+=r.choice([2.3,2.9,3.4]); r.random()<.10 and z<min(hi,h2)-.3 and box(g,(x+.535,yi+s*.05,z-2.),(1.0,.10,.05),0,I['satinsteel'],.5)
                if s<0: [box(g,(x,yi+s*.06,np.mean(edge(x))+d_),(.95,.10,.55),0,I['smokeglass'],.5) for x,d_ in((-32.6,3.1),(-26.2,2.),(-30.1,-2.6),(-19.8,-1.2),(-12.3,1.9),(-5.9,-1.),(6.9,1.2),(17.7,-.6),(26.3,.9))]
        V=lambda s_,Y,f:(lambda a_,b_:a_+(b_-a_)*f)(np.array([s_*BT[s_>0],Y,float(book_top(s_*BT[s_>0],Y))]),np.array([s_*BB[s_>0],Y,float(book_foot(s_*BB[s_>0],Y))]))
        for s in(-1,1):   # the folded ends lean outwards to their foot
            Y=np.linspace(-h,h,7); P=np.stack([[V(s,y,f) for f in(0,1)] for y in Y]); face(g,P,'wallwhite',(s,0,.3),smooth=True)
            for y,f,w_,h_,lv in(((-18.7,.66,3.1,1.3,1),(-9.2,.6,.5,1.3,0),(-4.4,.55,3.6,1.3,0),(4.8,.5,4.8,1.3,1),(-19.3,.9,3.6,1.3,0),(-13.4,.92,3.8,1.5,1),(-7.,.85,3.2,1.5,1),(.9,.85,4.6,1.5,1),(-25.3,.45,1.1,1.2,0)) if s<0 else ((-19.,.52,6.8,2.1,1),(-10.5,.5,1.4,1.1,0),(-5.5,.52,2.9,1.7,0))):
                c=V(s,y,f); d=V(s,y,1.)-V(s,y,0.); d/=np.linalg.norm(d); t_=V(s,y+1,f)-V(s,y-1,f); t_/=np.linalg.norm(t_); nn=np.cross(t_,d); nn*=np.sign(nn[0]*s); W=frame(c,t_,-d,np.cross(t_,-d)); o=np.sign(np.cross(t_,-d)@nn)
                box(g,(0,0,o*.02),(w_,h_,.08),0,I['smokeglass'],.5,T=W); fine and [box(g,(0,z_,o*.05),(w_,.07,.10),0,I['satinsteel'],.5,T=W) for z_ in (np.arange(-h_/2+.15,h_/2,.26) if lv else ())]; fine and [box(g,(0,z_*h_/2,o*.04),(w_+.16,.09,.14),0,I['wallwhite'],.5,T=W) for z_ in(-1,1)]
        def wall(p,q,mat,up=None,lo=0.,m=10):   # a wall from the ground to the underside of the building
            Q=np.linspace(p,q,m+1); z=np.array([float(book_foot(*c)) for c in Q])+.12; z=np.minimum(z,up) if up else z; d=np.subtract(q,p); L=np.linalg.norm(d); N=(d[1]/L,-d[0]/L,0); k=np.linspace(0,L,m+1); face(g,np.stack([np.c_[Q,z],np.c_[Q,0*z+lo]],1),mat,N,uv=np.stack([np.c_[k,z],np.c_[k,0*k]],1)); return N
        # stone rooms below the raised south end, with their windows
        wall((-39.1,17.),(-39.1,-20.6),'creampaint'); wall((-39.1,-20.6),(-12,-20.6),'creampaint'); wall((-12,20.),(-39.1,17.),'creampaint')
        for y,z,w_,h_ in((-.6,8.5,4.6,1.7),(-9.2,8.7,5.4,1.9),(5.6,8.2,.8,1.7),(-5.9,6.1,.9,1.7),(-15.,6.0,2.1,1.9),(-18.5,4.6,1.5,1.5),(-11.2,4.5,1.7,1.6),(-.9,4.3,5.,2.),(6.4,4.2,3.2,1.9),(-2.1,2.3,1.,1.7),(-6.,2.2,1.5,1.2),(9.6,2.2,1.2,1.7)): box(g,(-39.14,y,z),(.12,w_,h_),0,I['smokeglass'],.5); fine and [box(g,(-39.2,y+e*w_/2,z),(.10,.07,h_),0,I['blackmetal'],.5) for e in(-1,0,1)]
        q=[(-43.3,-12.),(-43.3,10.5),(-39.3,10.5),(-39.3,-12.)]; face(g,np.array([[(x,y,float(book_foot(x,y))-.06) for x,y in(q[0],q[1])],[(x,y,float(book_foot(x,y))-.06) for x,y in(q[3],q[2])]]),'blackmetal',-UP)
        for x,y,a_,b_ in((-44.3,-22.7,.7,2.),(-41.5,-25.,2.2,.6),(-40.3,-18.8,1.2,.9)): z=float(book_foot(x,y)); face(g,np.array([[(x+i*a_/2,y+j*b_/2,float(book_foot(x+i*a_/2,y+j*b_/2))-.05) for j in(-1,1)] for i in(-1,1)]),'satinsteel',-UP)
        for x in(-39.,-33.4,-27.8): posts(g,[(x,-27.8)],0,float(book_foot(x,-27.8))+.2,.46,16 if fine else 8,'satinsteel')
        # halls of glass: towards the lake, and the entrance at the north-west
        wall((-31,-20.5),(-12,-23.),'curtainglass',m=14); wall((-12,-23.),(33,-23.),'curtainglass',m=18); wall((33,-23),(33,21.),'curtainglass',m=10); wall((33,21.),(4,21.),'curtainglass',m=18); wall((4,21.),(-12,20.),'curtainglass',m=8)
        for x,m_ in((-23.,'orangered'),(-21.4,'yellow'),(-19.8,'turfcrag')): fine and box(g,(x,-21.75,1.25),(1.45,.10,2.4),.0,I[m_],.5)
        z_=float(book_foot(20,21)); box(g,(19.,21.6,1.45),(10.5,1.3,2.9),.03,I['wallwhite'],.5); box(g,(19.,22.28,1.3),(9.9,.06,2.5),0,I['curtainglass'],.5); fine and [box(g,(x,22.33,1.3),(.10,.08,2.5),0,I['wallwhite'],.5) for x in np.arange(14.05,24.1,1.65)]
        # on the roof: the long glazed storey on the lake side, two blocks under solar panels and their stair heads
        zt=21.8; gy,gx0,gx1=-19.5,-20.,30.; f0=lambda x,y:float(book_top(x,y))-.3; X=np.linspace(gx0,gx1,26); k=X-gx0
        for y,to in((gy,(0,-1,0)),(-11.2,(0,1,0))): face(g,np.stack([np.c_[X,0*X+y,0*X+zt],np.c_[X,0*X+y,np.minimum([f0(x,y) for x in X],zt-.05)]],1),'aquaglass',to,uv=np.stack([np.c_[k,0*k+8],np.c_[k,0*k]],1))
        face(g,np.array([[(gx1,gy,zt),(gx1,-11.2,zt)],[(gx1,gy,f0(gx1,gy)),(gx1,-11.2,f0(gx1,-11.2))]]),'aquaglass',(1,0,0)); prism(g,[(gx0,gy-.1),(gx1+.1,gy-.1),(gx1+.1,-11.1),(gx0,-11.1)],zt,zt+.3,'satinsteel','greypaver')
        for x in np.arange(gx0+.8,gx1,1.35 if fine else 5.4): z=f0(x,gy); z<zt-.3 and box(g,(x,gy-.07,(z+zt)/2),(.09,.14,zt-z),0,I['satinsteel'],.5)
        for z in((zt-2.4,zt-4.6,zt-6.8) if fine else ()): J=[x for x in X if f0(x,gy)<z]; J and box(g,((J[0]+J[-1])/2,gy-.06,z),(J[-1]-J[0],.10,.08),0,I['satinsteel'],.5)
        for x,l_ in(((-4.5,4.),(10.5,19.)) if fine else ()): box(g,(x,gy-.05,zt-3.4),(l_,.10,1.7),0,I['smokeglass'],.5)
        for x0,x1,y0,y1,z in((13.8,30.,1.6,18.4,20.6),(-44.,-22.6,-8.,10.8,0.)):
            z=z or 22.; x0=max(x0,-39.5); zz=min(f0(a_,b_) for a_ in(x0,x1) for b_ in(y0,y1)); prism(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],zz,z,'wallwhite','greypaver')
            m_=5; L_=(x1-x0-1.6)/m_
            for i in range(m_): c=x0+.8+(i+.5)*L_; box(g,(c,(y0+y1)/2,z+.55),(L_*.72,y1-y0-1.6,.08),0,I['jetgrey'],.5,T=T((0,0,0))); fine and [box(g,(c,y0+1.2+j*(y1-y0-2.4)/4,z+.26),(.10,.10,.52),0,I['satinsteel'],.5) for j in range(5)]
        box(g,(22.,-3.5,20.),(7.4,9.,3.6),0,I['wallwhite'],.5); box(g,(-30.,-14.2,21.3),(10.4,9.2,3.4),0,I['wallwhite'],.5)
        # forecourt at the south-east corner, seen in the photograph: frosted glass room, timber seat on a yard of pebbles, kerbs, stairs to the upper terrace
        x0,x1,y0,y1,zt=-42.7,-31.8,-34.3,-25.7,4.05; prism(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],0,zt,'frostpanel','greypaver'); prism(g,[(x0-.08,y0-.08),(x1+.08,y0-.08),(x1+.08,y1),(x0-.08,y1)],zt-.05,zt+.18,'satinsteel','greypaver')
        for x in np.linspace(x0,x1,12 if fine else 5): box(g,(x,y0-.05,zt/2),(.09,.12,zt),0,I['blackmetal'],.5)
        for y in np.linspace(y0,y1,10 if fine else 4): box(g,(x0-.05,y,zt/2),(.12,.09,zt),0,I['blackmetal'],.5)
        for z in(.25,1.95): box(g,((x0+x1)/2,y0-.05,z),(x1-x0,.11,.08),0,I['blackmetal'],.5); box(g,(x0-.05,(y0+y1)/2,z),(.11,y1-y0,.08),0,I['blackmetal'],.5)
        fine and [box(g,(x,y0-.06,.85),(.8,.10,1.1),0,I['smokeglass'],.5) for x in(-40.2,-37.3,-34.4)]; fine and box(g,(-40.,-30.,zt+.6),(1.5,1.,.9),.03,I['wallwhite'],.5)
        pave=[(-62,-30),(-49,-30),(-49,-24),(-24,-24),(-24,-37),(-30,-42),(-31,-53),(-62,-60)]; prism(g,pave,-.5,.05,'greypaver','greypaver')
        for i in range(7): y=-33.5-i*3.9; prism(g,[(-61.5,y+1.6),(-50.5,y-.2),(-50.5,y-.95),(-61.5,y+.85)],0,.062,'brownsteel','brownsteel')
        prism(g,[(-49,-47.2),(-31,-44),(-31.2,-53),(-52,-57)],0,.064,'umberboard','umberboard'); [prism(g,[(a_,b_),(a_+4.2,b_+.9),(a_+4.,b_+2.3),(a_-.2,b_+1.4)],0,.072,'pavewash','pavewash') for a_,b_ in((-42.,-50.5),(-36.6,-48.9),(-45.,-54.))]
        yard=np.array([(-48.1,-33.),(-49.6,-45.4),(-44.,-46.1),(-43.9,-44.6),(-40.6,-44.9),(-39.4,-41.6),(-37.8,-36.2),(-44.6,-35.)]); prism(g,yard,0,.16,'gravel','gravel')
        def kerb(P,w=.42,z=.36):
            for p,q in zip(P[:-1],P[1:]): p,q=np.array((*p,z/2)),np.array((*q,z/2)); d=(q-p)/np.linalg.norm(q-p); bar(g,p-d*w*.5,q+d*w*.5,w,z,'darkgranite'); fine and bar(g,p-d*w*.5+UP*(z/2+.02),q+d*w*.5+UP*(z/2+.02),w+.05,.05,'plazastone')
        kerb(np.r_[yard,yard[:1]]); kerb([(-43.9,-44.6),(-38.6,-46.6),(-36.6,-43.4),(-33.6,-44.6)],.5,.45); kerb([(-40.6,-44.9),(-36.8,-41.2),(-33.,-42.2)],.5,.42); fine and [box(g,(a_,b_,.45),(.22,.22,.75),.02,I['darkgranite'],.5) for a_,b_ in((-48.2,-33.2),(-48.9,-38.6),(-49.7,-45.5))]
        for x,y,l_,w_,z in((-39.4,-48.1,5.2,1.3,.55),(-36.2,-46.9,4.,1.2,.5),(-32.5,-47.6,5.,2.2,.6),(-31.5,-40.5,4.,2.4,.5)): W=T((x,y,0),rz=.18); box(g,(0,0,z/2),(l_,w_,z),0,I['darkgranite'],.5,T=W); box(g,(0,0,z+.02),(l_-.3,w_-.3,.08),0,I['bamboolitter' if 'bamboolitter' in I else 'duff'],.5,T=W)
        box(g,(-36.8,-35.9,.55),(4.6,.45,1.1),.02,I['concrete'],.5); W=T((-43.,-37.3,0),rz=-.42); w_,d_,z_=3.9,1.7,2.55; prism(g,[tuple((W@np.array([a_,b_,0,1]))[:2]) for a_,b_ in((-2.5,-1.3),(2.5,-1.3),(2.5,1.3),(-2.5,1.3))],0,.42,'darkgranite','plazastone')
        for e in((-1,1) if fine else (0,)):   # two bent timber frames tied by slats
            r_=.38; loop=[(-w_/2,.45),(-w_/2,z_-r_),(-w_/2+.11,z_-.11),(-w_/2+r_,z_),(w_/2-r_,z_),(w_/2-.11,z_-.11),(w_/2,z_-r_),(w_/2,.45)]; P=[np.array((a_,e*d_/2,b_)) for a_,b_ in loop]; w3=.30 if fine else d_
            for p,q in zip(P,P[1:]+P[:1]): p_,q_=[(W@np.r_[v,1])[:3] for v in(p,q)]; bar(g,p_,q_,w3,.20,'ruststeel',up=W[:3,:3]@np.array([0,0,1.]) if abs(p[2]-q[2])<.05 else W[:3,:3]@np.array([1.,0,0]))
        if fine: [box(g,(0,y,z_-.02),(w_-.5,.06,.05),0,I['brownsteel'],.5,T=W) for y in np.linspace(-.65,.65,8)]; [box(g,(e*(w_/2-.05),y,1.3),(.06,.10,1.5),0,I['ruststeel'],.5,T=W) for e in(-1,1) for y in np.linspace(-.6,.6,6)]; [box(g,(e*1.15,0,.86),(1.3,d_-.2,.07),0,I['ruststeel'],.5,T=W) for e in(-1,1)]; box(g,(0,0,z_+.07),(w_-.9,d_-.2,.03),0,I['smokeglass'],.5,T=W)
        # stairs: the steps run slantwise to the rail
        d=np.array([-.857,.515])*9.6; n_,rise,go=12,.265,.5; F=np.array([-48.9,-33.])
        for i in range(n_ if fine else 4):
            m_=1 if fine else 3; o=F+np.array([0,i*go*m_]); z=(i+1)*rise*m_; prism(g,[tuple(o),tuple(o+[0,go*m_+.02]),tuple(o+d+[0,go*m_+.02]),tuple(o+d)],0,z,'umberboard','brownsteel'); fine and bar(g,np.r_[o+[0,.04],z+.01],np.r_[o+d+[0,.04],z+.01],.06,.03,'satinsteel')
        Zl=n_*rise; o=F+np.array([0,n_*go]); land_=[tuple(o),(o[0],-6.),(-58.5,-6.),tuple(o+d)]; prism(g,land_,0,Zl,'concrete','greypaver')
        E=np.array([(*F,0.),(*(F+[0,n_*go]),Zl),(o[0],-6.,Zl)]); railing(g,E+np.array([.1,0,0]),fine,'postdark',bars=(.25,.45,.65,.85)); railing(g,np.array([(o[0],-6.,Zl),(-58.5,-6.,Zl),(*(o+d),Zl)]),fine,'postdark')
        for a_,b_ in((-49.6,-26.),(-49.6,-17.),(-50.6,-37.2)): z=Zl if b_>-27 else 0.; rod(g,np.array([a_,b_,z]),np.array([a_,b_,z+4.2]),.07,'satinsteel',6); box(g,(a_+.5,b_,z+4.2),(1.2,.16,.10),0,I['satinsteel'],.5)
        # the long louvred shelter that leads to it
        u_=np.array([-.25,-.968]); v_=np.array([-.968,.25]); O=np.array([-54.2,-38.6]); W=frame((*O,0),(*u_,0),(*v_,0),UP); L_,B_=48.,6.4; [box(g,(L_/2,y,4.45),(L_,.22,.42),0,I['postdark'],.5,T=W) for y in(0,B_)]; [box(g,(x,B_/2,4.45),(.18,B_,.30),0,I['postdark'],.5,T=W) for x in np.linspace(0,L_,13 if fine else 5)]; box(g,(L_/2,B_/2,4.62),(L_,B_,.05),0,I['postdark'],.5,T=W)
        for x in np.linspace(2,L_-2,8): [box(g,(x,y,2.2),(.20,.20,4.4),0,I['postdark'],.5,T=W) for y in(.9,B_-.9)]
        return S
    return make(False),make(True),[]
