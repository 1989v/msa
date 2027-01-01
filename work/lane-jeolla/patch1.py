import re
p='~/IdeaProjects/msa-diorama-jeolla/portal-fe/scripts/diorama/yeosuexpo.py'; s=open(p).read()
def swap(name,new,end=None):
    """replace a whole top-level function"""
    global s
    i=s.index(f'def {name}('); j=min(k for k in(s.find('\ndef ',i+5),s.find('\n# ------',i+5),s.find('\nMAKE',i+5),*( [s.find(end,i+5)] if end else [])) if k>0); s=s[:i]+new.strip('\n')+s[j:]
swap('intlhall','''
def intlhall(blocks,bands,domes,shells,street,podiums=(),h=17.5,glaze=(),open_=()):
    """hall of rounded blocks clad in pale metal under rows of leaning white blades. blocks: [outline, height]; bands: outline, height and number of the blades of the raised white ribbons; domes: bulging skylights [x,y,length,width,heading,height of the roof]; shells: smooth white humps [outline]; street: [start, end, width, height of the crown] of the vaulted walk; podiums: lower terraces [outline, height]; glaze: blocks with a front of blue glass; open_: blocks that stand on columns. Heights from the floor"""
    from shapely.geometry import Polygon,LineString
    from shapely.ops import unary_union
    def make(S,g,fine):
        a,b=np.array(street[0],float),np.array(street[1],float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); w=street[2]; lane=Polygon([a+n*w/2-d*9,a-n*w/2-d*9,b-n*w/2+d*9,b+n*w/2+d*9]); hump=unary_union([Polygon(q) for q in shells]) if shells else Polygon()
        ribbon=unary_union([Polygon([*q[0][0],*q[0][1][::-1]]).buffer(0) for q in bands]) if bands else Polygon()
        for i_,(ring,z) in enumerate(blocks):
            P=Polygon(ring).buffer(0).difference(lane); P=max(P.geoms,key=lambda k:k.area) if hasattr(P,'geoms') else P; P=_round(P,6.); E=_ccw(P); n_=len(E); N=_out(E); z0=4.2 if i_ in open_ else .9
            # a dark recess at the foot, then pale metal in level courses, a rounded shoulder above
            loft(g,[np.c_[E-N*(2.2 if z0>2 else .5),np.full(n_,0.)],np.c_[E-N*(2.2 if z0>2 else .5),np.full(n_,z0)]],'smokeglass',smooth=False); grid(g,np.stack([np.c_[np.r_[E,E[:1]]-np.r_[N,N[:1]]*2.3,np.full(n_+1,z0)],np.c_[np.r_[E,E[:1]],np.full(n_+1,z0)]],1),I['hallpanel'],smooth=False,rnd=.4)
            T_=[z0,*np.arange(z0+2.1,z-3.,2.1),z-2.1]
            for k,(t0,t1) in enumerate(zip(T_[:-1],T_[1:])): loft(g,[np.c_[E,np.full(n_,t0)],np.c_[E,np.full(n_,t1)]],'hallpanel',smooth=True,rnd=.5+(.05 if k%2 else -.05))
            loft(g,[np.c_[E+N*o,np.full(n_,t)] for o,t in((0.,z-2.1),(-.18,z-1.2),(-.6,z-.5),(-1.3,z-.05),(-1.3,z-.45))],'hallpanel',smooth=True,rnd=.55)
            if fine:
                Q=np.r_[E,E[:1]]; M=np.r_[N,N[:1]]
                for t in np.arange(z0+.35,z-2.,.525): grid(g,np.stack([np.c_[Q+M*.005,np.full(n_+1,t-.05)],np.c_[Q+M*.055,np.full(n_+1,t)],np.c_[Q+M*.005,np.full(n_+1,t+.05)]],1),I['hallpanel'],smooth=False,rnd=.5)
            if z0>2:
                per=LineString(np.r_[E,E[:1]]-np.r_[N,N[:1]]*.9)
                for s in np.arange(0,per.length,8.): x,y=per.interpolate(s).coords[0]; rod(g,(x,y,0),(x,y,z0),.32,'cleanwhite',7 if fine else 5)
            # long grilles high on the straight walls and low strips of window; one block has a front of blue glass
            for p,q,m in zip(E,np.roll(E,-1,0),np.c_[np.roll(E,-1,0)-E][:,[1,0]]*[1,-1]):
                l=np.linalg.norm(q-p)
                if l<9 or lane.distance(LineString([p,q]))<1.: continue
                u=(q-p)/l; m=m/np.linalg.norm(m); W=lambda x,zz,o:np.r_[p+u*x+m*o,zz]; blue=i_ in glaze and m@np.array([.80,.60])>.1
                def pane(x0,x1,zl,zh,mat,o,rnd=.5): g.add([W(x0,zl,o),W(x1,zl,o),W(x1,zh,o),W(x0,zh,o)],[[0,1,2,3]],None,I[mat],rnd)
                if blue:
                    pane(.6,l-.6,1.,z-2.4,'azureglass',.12)
                    for zz in np.arange(4.6,z-2.,3.7): c=(W(.5,zz,.2)+W(l-.5,zz,.2))/2; box(g,(0,0,0),(l-1.,.5,.55),0,I['cleanwhite'],.5,T=T(tuple(c),rz=np.arctan2(u[1],u[0])))
                    for x in np.arange(1.,l-.9,2.2 if fine else 6.6): rod(g,W(x,1.,.2),W(x,z-2.4,.2),.05,'satinsteel',4)
                    continue
                k=max(1,int(l//30)); 
                for j in range(k):
                    c=l*(j+.5)/k; r=min(8.,l/k*.34); pane(c-r,c+r,z-6.4,z-3.5,'drumgrey',.07,.35); pane(c-r*.9,c-r*.1,2.2,3.5,'smokeglass',.07); pane(c+r*.1,c+r*.9,2.2,3.5,'smokeglass',.07)
                    if fine: [rod(g,W(x,z-6.4,.14),W(x,z-3.5,.14),.055,'hallpanel',4) for x in np.arange(c-r,c+r+.01,.42)]; [rod(g,W(c-r,zz,.14),W(c+r,zz,.14),.07,'hallpanel',4) for zz in(z-6.4,z-3.5)]
            top=Polygon(E+N*-1.3).buffer(0); F_,V=slab2d(top); g.add(np.c_[V,np.full(len(V),z-.42)],F_,[V[f] for f in F_],I['roofmoss'],.5)
            th=ANG; u=np.array([np.cos(th),np.sin(th)]); v=np.array([-u[1],u[0]]); free=top.difference(ribbon.buffer(.6)).difference(hump.buffer(1.)); c=np.array(top.centroid.coords[0]); ext=max(np.abs((E-c)@v))
            for k in np.arange(-ext+1.2,ext,RIB):
                seg=LineString([c+v*k-u*200,c+v*k+u*200]).intersection(free)
                for l in getattr(seg,'geoms',[seg]):
                    if l.length<4: continue
                    A=np.array(l.coords); gableribs(g,A[0]-u*(.5 if (A[-1]-A[0])@u>0 else -.5),A[-1]+u*(.5 if (A[-1]-A[0])@u>0 else -.5),RIB*.72,z-.1,1.55,fine)
        for ring,z in podiums:
            P=_round(Polygon(ring),5.); E=_ccw(P); N=_out(E); n_=len(E); loft(g,[np.c_[E,np.full(n_,t)] for t in(0.,z+1.1)],'hallpanel',smooth=True); q=np.r_[E,E[:1]]; M=np.r_[N,N[:1]]; grid(g,np.stack([np.c_[q,np.full(n_+1,z+1.1)],np.c_[q-M*.35,np.full(n_+1,z+1.1)],np.c_[q-M*.35,np.full(n_+1,z)]],1),I['cleanwhite'],smooth=False,rnd=.5); F_,V=slab2d(Polygon(E-N*.35)); g.add(np.c_[V,np.full(len(V),z)],F_,[V[f] for f in F_],I['ashstone'],.5)
            loft(g,[np.c_[E+N*.06,np.full(n_,t)] for t in(z*.30,z*.58)],'drumgrey',smooth=True,rnd=.4); [rod(g,(*(e+m*.12),z*.30),(*(e+m*.12),z*.58),.06,'hallpanel',4) for e,m in zip(E,N)]
        for ring,z,k in bands: ribbonroof(g,ring,z,k,fine)
        for x,y,l,w_,a_,z in domes: blister(g,x,y,l*1.06,w_*1.06,a_,z-.3,fine)
        for q in shells: humproof(g,q,h-1.,4.6,fine)
        arcade(S,g,a,b,w,street[3],h-1.6,fine)
    F,N=both(make); return F,N,[pt('expohall',*(np.array(street[0])+[0,0]),street[3]+1.5),pt('exporibbon',*np.array(np.mean(bands[0][0][0],0)),h+3.2)]
''')
swap('gableribs','''
def gableribs(g,a,b,w,z,t,fine):
    """one white blade leaning over a flat roof: low along one edge, high and open along the other"""
    d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])*w/2; P=lambda q,o,h_:(*(q+n*o),z+h_); pro=[(-1,.10),(.72,t),(1,t*.90),(.92,t*.80),(.66,t*.90),(-.98,0)]; A,B=([P(q,o,k) for o,k in pro] for q in(a,b)); grid(g,np.array([A+A[:1],B+B[:1]]),I['cleanwhite'],smooth=False,rnd=.5)
    for q,f in((a,1),(b,0)): V=[P(q,o,k) for o,k in((-1,.1),(.72,t),(.72,-.15),(-1,-.15))]; g.add(V,[[0,1,2,3][::1 if f else -1]],None,I['hallpanel'],.5)
    L=np.linalg.norm(b-a)
    if fine: [rod(g,P(a+d*s,.72,0),P(a+d*s,.72,t*.9),.05,'satinsteel',4) for s in np.arange(1.,L,4.2)]
''')
swap('ribbonroof','''
def ribbonroof(g,ring,z,k,fine):
    """raised white ribbon: leaning blades that follow its two long edges with open gaps between them, tied by cross bars and carried on posts. ring: [left edge, right edge]"""
    from shapely.geometry import LineString
    A,B=(LineString(q) for q in ring); m=30 if fine else 18; s=np.linspace(0,1,m); P=np.array([A.interpolate(t,normalized=True).coords[0] for t in s]); Q=np.array([B.interpolate(t,normalized=True).coords[0] for t in s]); zz=z+1.5*np.sin(s*np.pi)**.5; f=_hand(P,Q)
    for i in range(k):
        pr=[(i+.04,.05),(i+.56,1.55),(i+.64,1.42),(i+.14,-.10),(i+.04,.05)]; G=np.stack([np.c_[P*(1-u/k)+Q*u/k,zz+o] for u,o in pr],1); grid(g,G,I['cleanwhite'],smooth=False,rnd=.5,flip=f)
        for j,e in((0,1),(-1,0)): g.add(G[j,:4],[[0,1,2,3][::-1 if bool(e)^f else 1]],None,I['hallpanel'],.5)
    for t in range(0,m,2 if fine else 3): q=[(*(P[t]*(1-u)+Q[t]*u),zz[t]-.05) for u in(0,1)]; rod(g,*q,.13,'cleanwhite',5 if fine else 4)
    if fine:
        for t in range(0,m-2,2):
            for i in range(k): u0,u1=(i+.1)/k,(i+.9)/k; rod(g,(*(P[t]*(1-u0)+Q[t]*u0),zz[t]-.05),(*(P[t+2]*(1-u1)+Q[t+2]*u1),zz[t+2]-.05),.06,'cleanwhite',4)
''')
swap('blister','''
def blister(g,x,y,l,w,a,z,fine):
    """skylight swelling out of the roof like a tall bud: a white membrane held by a net of thin bars"""
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); n=20 if fine else 14; k=7 if fine else 5; R=[]; A=np.arange(n)*TAU/n; H_=.44*min(l,w)
    for j in range(k): e=j/k*np.pi/2; q=np.cos(e)**.72; X=l/2*q*np.cos(A)*(1+.16*np.cos(A)); Y=w/2*q*np.sin(A)*(1-.18*np.cos(A)); R.append(np.c_[x+X*c-Y*s,y+X*s+Y*c,np.full(n,z+H_*np.sin(e))])
    R.append(np.repeat([[x+l*.03*c,y+l*.03*s,z+H_*1.01]],n,0)); loft(g,R,'netmembrane',smooth=True)
    [tube(g,[r[i]+[0,0,.05] for r in R],.055 if fine else .07,'zincsteel',3) for i in range(0,n,2)]; [tube(g,np.r_[r,r[:1]]+[0,0,.05],.055 if fine else .07,'zincsteel',3) for r in R[1:-1:1 if fine else 2]]
    if fine: [tube(g,[R[j][(i+o*j)%n]+[0,0,.05] for j in range(k-1)],.045,'zincsteel',3) for i in range(0,n,2) for o in(1,-1)]
    E=np.array([(x+(l*.20+.5*np.cos(t))*c-(w*.20*np.sin(t))*s*1.,y+(l*.20+.5*np.cos(t))*s+(w*.20*np.sin(t))*c,z+H_*.86) for t in np.arange(8)*TAU/8])
''')
swap('arcade','''
def arcade(S,g,a,b,w,h,z0,fine):
    """wide shallow vault over the walk between the halls: a grey metal skin, a field of white trusses on top of it, and a deep curved fascia at both mouths. z0: springing, h: crown"""
    L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); f=h-z0; R=((w/2)**2+f*f)/(2*f); A0=np.arcsin(w/2/R); k=17 if fine else 11; A=np.linspace(-A0,A0,k); pos=lambda s,t,o=0.:np.r_[a+d*s+n*(R+o)*np.sin(t),h-R+(R+o)*np.cos(t)]
    half=lambda o,s0=0.,s1=L:np.array([[pos(s,t,o) for t in A] for s in(s0,s1)]); grid(g,half(0.),I['satinsteel'],smooth=True,rnd=.5,flip=True); grid(g,half(-1.1),I['postdark'],smooth=True,rnd=.3)
    for s in np.arange(4,L,7.5 if fine else 15.): tube(g,[pos(s,t,.05) for t in A],.09,'hallpanel',4)
    # the white trusses: one length made once and set many times
    m=M(); q=5.2; r=.085 if fine else .11; e=4; H1=1.75
    for x in(-.75,.75): rod(m,(0,x,.25),(q,x,.25),r,'cleanwhite',e)
    rod(m,(0,0,H1),(q,0,H1),r*1.25,'cleanwhite',e); rod(m,(0,-2.1,.25),(0,2.1,.25),r,'cleanwhite',e)
    for x0,x1 in((0,q/4),(q/4,q/2),(q/2,q*3/4),(q*3/4,q)):
        up=round(x0/(q/4))%2==0
        for x in(-.75,.75): rod(m,(x0,x,.25) if up else (x0,0,H1),(x1,0,H1) if up else (x1,x,.25),r*.8,'cleanwhite',e)
    rod(m,(0,-.75,.25),(q,-2.9,.0),r*.7,'cleanwhite',e); name='expotruss'; S.lib[name]=('m',m); J=[]; W=np.linspace(-.80*A0,.80*A0,8)
    for t in W:
        c=pos(0,t,.25)
        for i in range(int((L-6)/q)): F4=np.eye(4); F4[:3,0]=[*d,0]; up=np.r_[n*np.sin(t),np.cos(t)]; F4[:3,2]=up; F4[:3,1]=np.cross(up,F4[:3,0]); F4[:3,3]=c+np.r_[d*(3+i*q),0]; J.append(F4)
    S.put(name,J)
    for s in(1,-1):   # inner fronts of the halls under the vault
        P=[(*(a+n*s*w/2),0),(*(b+n*s*w/2),0),(*(b+n*s*w/2),z0),(*(a+n*s*w/2),z0)]; face_(g,P,'hallpanel',(*(-n*s),0)); face_(g,[(*(np.array(p[:2])-n*s*.06),1. if p[2]<1 else z0*.72) for p in P],'smokeglass',(*(-n*s),0)); D=lambda x,o,zz:np.r_[a+d*x+n*s*(w/2-o),zz]
        for zz in(5.4,10.6): g_=[D(0,0,zz),D(L,0,zz),D(L,3.4,zz),D(0,3.4,zz)]; face_(g,g_,'hallpanel',(0,0,1)); face_(g,[v-[0,0,.5] for v in g_],'hallpanel',(0,0,-1)); face_(g,[D(0,3.4,zz+.6),D(L,3.4,zz+.6),D(L,3.4,zz-.6),D(0,3.4,zz-.6)],'cleanwhite',(*(-n*s),0))
        [rod(g,D(x,3.2,0),D(x,3.2,10.4),.30,'cleanwhite',7 if fine else 5) for x in np.arange(3,L,13.)]
    for q_,e_ in((0.,-1),(L,1)):   # the curved fascia, leaning out over the mouth
        s0,s1=q_-e_*1.5,q_+e_*4.2; out=[pos(s1,t,.55) for t in A]; low=[pos(s1,t,-2.3)*[1,1,1] for t in A]; top=[pos(s0,t,.35) for t in A]; und=[pos(s0,t,-2.0) for t in A]; G=np.array([top,out,low,und]); grid(g,G,I['hallpanel'],smooth=False,rnd=.55,flip=e_<0); tube(g,[v+[0,0,.05] for v in out],.16,'cleanwhite',5); tube(g,low,.12,'satinsteel',4)
        for s in(1,-1): c=np.r_[a+d*(q_+e_*1.2)+n*s*(w/2-.4),0.]; rod(g,c,c+[0,0,z0],.55,'cleanwhite',8 if fine else 6)
''')
swap('sailtower','''
def sailtower(h=86.):
    """hotel like two blue glass sails set side by side: the tall one with its outer edge in a white lattice, a lower one beside it, a white wall rising between them. The sails face the front, x along them"""
    zs=np.array([0,8.7,16.8,24.2,33.5,46.,57.,67.7,77.,84.8])/84.8*h; XL=lambda z:np.interp(z,zs,[-6.5,-7.8,-9.9,-11.7,-13.,-14.,-14.3,-13.4,-12.4,-10.9]); XR=lambda z:np.interp(z,zs,[12.,12.3,12.5,13.3,13.6,13.7,13.1,11.6,9.,7.]); k_=h/84.8
    LAT=np.array([(-8.,10.),(-11.5,15),(-13.,21),(-15.2,27),(-16.5,36.6),(-17.1,49),(-17.7,63.3),(-16.9,74),(-16.,85.4)])*[1,k_]
    def sail(g,fine,xl,xr,top,y0,y1,z0,step,bulge,mat='azureglass'):
        nu=15 if fine else 9; nv=26 if fine else 13; U=np.linspace(0,1,nu); V=np.linspace(0,1,nv); xa=lambda u,z:xl(z)*(1-u)+xr(z)*u; G=[]
        for y,sg in((y0,-1),(y1,1)):
            f=lambda u,z,y=y,sg=sg:np.r_[xa(u,z),y*(1-.30*(z/h)**2)+sg*bulge*(1-(2*u-1)**2),z]; P=np.array([[f(u,z0+(top(u)-z0)*v) for v in V] for u in U]); grid(g,P,I[mat],smooth=True,rnd=.5,flip=sg>0); G.append(P)
            for z in np.arange(z0+step,h,step*(1 if fine else 2)):
                q=[f(u,z)+[0,sg*.06,0] for u in np.linspace(0,1,nu*2) if top(u)>z]
                if len(q)>2: tube(g,q,.13 if fine else .17,'blindpale' if 'blindpale' in I else 'satinsteel',4)
            if fine: [tube(g,[f(u,z0+(top(u)-z0)*v)+[0,sg*.05,0] for v in V[::3]],.06,'satinsteel',3) for u in np.linspace(0,1,nu*2-1)[1:-1]]
            tube(g,[p+[0,sg*.05,.05] for p in P[:,-1]],.16,'cleanwhite',4)
        A,B=G
        for i,fl in((0,False),(-1,True)): grid(g,np.stack([A[i],B[i]],1),I[mat],smooth=True,rnd=.45,flip=fl)
        grid(g,np.stack([A[:,-1],B[:,-1]],1),I['concrete'],smooth=False,rnd=.5)
    def make(S,g,fine):
        F=3.35*k_; T1=lambda u:np.interp(u,[0,.40,.60,.80,1],[84.8,82.6,78.9,74.5,69.6])*k_; sail(g,fine,XL,XR,T1,-5.,5.5,1.,F,2.6)
        x2=lambda z:np.interp(z,[0,52*k_],[15.5,16.8]); r2=lambda z:np.interp(z/k_,[0,16,33,45,51],[27.5,29.5,30.8,29.9,28.]); sail(g,fine,x2,r2,lambda u:np.interp(u,[0,.55,1],[46.5,48.8,51.])*k_,-3.2,7.,1.,F,1.8)
        # white wall between the sails, spreading out towards its top
        W=np.array([(12.6,0),(17.2,0),(17.,51),(14.9,73),(14.3,80.7),(4.,82.6),(3.,79.5),(7.5,74.),(11.,69.)])*[1,k_]; y0,y1=-3.4,3.6
        for y,o in((y0,1),(y1,-1)): f,A=tri(W); up=lambda t:t if np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]])>0 else t[::-1]; g.add(np.c_[A[:,0],np.full(len(A),y),A[:,1]],[[int(i) for i in up(t)][::o] for t in f],None,I['cleanwhite'],.5)
        q=np.r_[W,W[:1]]; grid(g,np.stack([np.c_[q[:,0],np.full(len(q),y0),q[:,1]],np.c_[q[:,0],np.full(len(q),y1),q[:,1]]],1),I['cleanwhite'],smooth=False,rnd=.55,flip=False)
        # lattice along the outer edge, and the ladder frame on the lower sail
        z=np.arange(LAT[0,1],LAT[-1,1],F); X=np.interp(z,LAT[:,1],LAT[:,0])
        for y in(-3.6,3.8):
            o=np.c_[X,np.full(len(z),y*.8),z]; i=np.c_[XL(z),y*(1-.30*(z/h)**2),z]; tube(g,o,.16,'cleanwhite',5 if fine else 4)
            for j in range(len(z)): rod(g,o[j],i[j],.09,'cleanwhite',4); j+1<len(z) and (fine or j%2==0) and rod(g,o[j] if j%2 else i[j],i[j+1] if j%2 else o[j+1],.08,'cleanwhite',4)
        for zz in z[::1 if fine else 3]: x=np.interp(zz,LAT[:,1],LAT[:,0]); rod(g,(x,-2.9,zz),(x,3.,zz),.09,'cleanwhite',4)
        L=[(12.4,-5.6),(15.6,-5.6)]
        for x,y in L: rod(g,(x+1.6,y,14*k_),(x,y,49*k_),.16,'cleanwhite',5)
        for t in np.linspace(0,1,8): zz=(14+35*t)*k_; rod(g,(12.4+1.6*(1-t),-5.6,zz),(15.6+1.6*(1-t),-5.6,zz),.14,'cleanwhite',4)
    F,N=both(make); return F,N,[pt('expohotel',0,-9,h*.55)]
''')
swap('tentarc','''
def tentarc(c,r0,r1,a0,a1,n,h=4.6):
    """half ring of white canopies slung from a row of tall leaning masts round a small square"""
    def make(S,g,fine):
        A=np.radians(np.linspace(a0,a1,n+1)); k=7 if fine else 5; at=lambda r,a,z:np.array([c[0]+r*np.cos(a),c[1]+r*np.sin(a),z]); pk=lambda u:np.abs(2*u-1)**2.2
        for a,b in zip(A[:-1],A[1:]): G=np.array([[at(r0+(r1-r0)*(v*(1-.10*(1-pk(u)))+.06*(1-pk(u))),a+(b-a)*u,h+.5*v+pk(u)*(2.6*np.exp(-((v-.62)/.20)**2)+.5)) for v in np.linspace(0,1,k+1)] for u in np.linspace(0,1,2*k-1)]); grid(g,G,I['milkroof'],smooth=True,rnd=.5,flip=True)
        for a in A:
            rod(g,at(r1+.9,a,0),at(r1*.38+r0*.62,a,h+6.2),.17,'cleanwhite',7 if fine else 5); [rod(g,at(r,a,0),at(r,a,h+.6),.09,'cleanwhite',5) for r in(r0+.3,r1-.3)]; p=at(r1*.38+r0*.62,a,h+6.); rod(g,p,at(r0+(r1-r0)*.62,a,h+3.3),.035,'satinsteel',3); rod(g,p,at(r0,a,h+.8),.03,'satinsteel',3); rod(g,p,at(r1+2.2,a,0),.03,'satinsteel',3)
    F,N=both(make); return F,N,[]
''')
s=s.replace("""I[('stone','greygravel','tidestone','stone')[k%4]]""","""I[('pierstone','stone','pierstone','ashrock','pierstone','ashrock','mossrock','mossrock')[k%8]]""")
s=s.replace("z1=top-.9; prof=[(0.,z1),(out*.5,z1*.52),(out,-.3),(out+1.6,-2.2)]; grid(g,np.stack([np.c_[C+N*o,np.full(n,z)] for o,z in prof],1),I['tidestone']","z1=top-.9; prof=[(0.,z1),(out*.5,z1*.52),(out,-.3),(out+1.6,-2.2)]; grid(g,np.stack([np.c_[C+N*o,np.full(n,z)] for o,z in prof],1),I['pierstone']")
s=s.replace("for k in range(6): S.lib[f'qs{k}']=('m',_block(k))","for k in range(8): S.lib[f'qs{k}']=('m',_block(k))").replace("J=[[] for _ in range(6)]; C,D,N=_along(line,size*.62)","J=[[] for _ in range(8)]; C,D,N=_along(line,size*.72)").replace("np.arange(.15,out+.7,size*.60)","np.arange(.15,out+.7,size*.70)").replace("J[r.integers(6)].append(T((*q,z+.10*e)","J[6+r.integers(2) if z<.75+r.uniform(-.3,.3) else r.integers(6)].append(T((*q,z+.10*e)")
s=s.replace("w=[(out*.80,z1*.16+.30),(out*.92,.28),(out+.35,-.25)]","w=[(out*.74,1.05),(out*.90,.45),(out+.35,-.25)]")
s=s.replace("seed=1,size=.95):","seed=1,size=.72):")
# the bridge
s=s.replace("rows=9,piles=6,strip=None","rows=16,piles=5,strip=None").replace("box(g,(0,0,0),(w-1.2,1.1,.9),0,I['tideconcrete'],.5,T=T(tuple(P(s,0,h-1.4)),rz=ang)); [lathe(g,[(.42,-3.),(.42,h-1.3)],9 if fine else 5,I['tideconcrete']","box(g,(0,0,0),(w-1.2,.8,.7),0,I['tideconcrete'],.5,T=T(tuple(P(s,0,h-1.3)),rz=ang)); [lathe(g,[(.30,-3.),(.30,h-1.3)],8 if fine else 5,I['ashrock']").replace("[lathe(g,[(.47,-.6),(.47,.35)],7,I['mossrock']","[lathe(g,[(.34,-.6),(.34,.55)],7,I['mossrock']")
# cones of the theme pavilion as tall as the photographs show them
s=s.replace("h=26.5,tilt","h=33.,tilt").replace("rows=(8.,20.)","rows=(10.,25.)").replace("h=17.5,tilt","h=23.5,tilt").replace("h=17.2,tilt","h=21.5,tilt").replace("rows=(4.,13.)","rows=(5.,17.)").replace("h=13.,tilt","h=20.5,tilt").replace("rows=(3.,9.)","rows=(4.,14.)").replace("h=21.5,tilt=(.02,-.10)","h=26.,tilt=(.02,-.10)").replace("top=24.9\n","top=31.4\n").replace("pt('expogarden',4.,-15.,27.2)","pt('expogarden',4.,-15.,33.8)")
i=s.index('def bigo('); j=s.index('\ndef ',i+5); s=s[:i]+s[i:j].replace("slatepanel","drumgrey")+s[j:]
s=s.replace("def tentrow(path,w=8.,bay=8.,h=4.4):","def tentrow(path,w=6.,bay=6.4,h=4.2):")
open(p,'w').write(s)
q='~/IdeaProjects/msa-diorama-jeolla/portal-fe/scripts/diorama/parts.py'; t=open(q).read(); print([l for l in t.split('\n') if 'ringbronze' in l][:2])
