import re
f='works.py'; c=open(f).read(); k=c.index('\nMAKE.update(rampart=rampart'); new='''
def chunk(g,R,mat,r=None,b=.016):
    """one dressed stone with worn edges. R: outlines (x0,x1,y0,y1,z) from bottom to top"""
    R=[np.array(q,float) for q in R]; lo,hi=R[0].copy(),R[-1].copy(); s=np.array([1,-1,1,-1,0])*b; R=[lo+s,lo+[0,0,0,0,b],*R[1:-1],hi-[0,0,0,0,b],hi+s]
    V=np.concatenate([[(x0+b,y0,z),(x1-b,y0,z),(x1,y0+b,z),(x1,y1-b,z),(x1-b,y1,z),(x0+b,y1,z),(x0,y1-b,z),(x0,y0+b,z)] for x0,x1,y0,y1,z in R]); n=len(R); F=[[k*8+i,k*8+(i+1)%8,k*8+8+(i+1)%8,k*8+8+i] for k in range(n-1) for i in range(8)]
    g.add(V,F+[list(range(8))[::-1],[(n-1)*8+i for i in range(8)]],None,I[mat],r)
THIRDS=lambda a=.335,b=.665:[(p,q,u,v) for i,(p,q) in enumerate(((0,a),(a,b),(b,1))) for j,(u,v) in enumerate(((0,a),(a,b),(b,1))) if not i==j==1]
def PIN(c=.62,e=.38): return [(0,c,0,e),(1-e,1,0,c),(1-c,1,1-e,1),(0,e,1-c,1)]
def masonry_course(g,r,z,P,cells,mat='stone',gap=.004,core=True):
    """a ring of stones on a square plan. P: (half width, height above z) from bottom to top; cells: outlines of the stones as fractions of the width"""
    for a,b,c,d in cells:
        f=lambda t,w,s:-w+2*w*t+(0 if t in(0,1) else s*gap); o=r.uniform(-.004,.004); chunk(g,[(f(a,w+o,1),f(b,w+o,-1),f(c,w+o,1),f(d,w+o,-1),z+h) for w,h in P],mat,r.random())
    if core: w=min(p[0] for p in P)-.03; box(g,(0,0,z+P[-1][1]/2),(2*w,2*w,P[-1][1]-.01),0,I['dark'])
def eave_stones(g,r,z,W,wi,t,rise,lift,cuts=(.34,.66),mat='granite',under='stone'):
    """thin wide roof stone in eight pieces: a gentle slope, a soft ridge along each hip and tips that turn up"""
    n=9; q=np.linspace(0,1,n); e=np.r_[-W,-W+.03,-W+(2*W*cuts[0]-.0)*q[1:]] ; L=[np.unique(e.round(4)),np.linspace(-W+2*W*cuts[0],-W+2*W*cuts[1],4),np.unique((-e[::-1]).round(4))]; L[2]=np.unique(np.r_[-W+2*W*cuts[1],L[2][L[2]>-W+2*W*cuts[1]+.02]])
    def top(x,y):
        d=np.maximum(abs(x),abs(y)); s=np.minimum(abs(x),abs(y)); k=np.clip((W-d)/(W-wi),0,1); c=np.clip((s/W-.66)/.34,0,1); return z+t+rise*k**.92+lift*c**2.2+np.where(d-s<.012,.030*np.clip(1-k,0,1)**.5+.012,0)-np.where(d>W-.012,.022,0)
    def bot(x,y): d=np.maximum(abs(x),abs(y)); s=np.minimum(abs(x),abs(y)); c=np.clip((s/W-.66)/.34,0,1); return z+lift*.72*c**2.2+.03*np.clip((d-wi)/(W-wi),0,1)
    for i in range(3):
        for j in range(3):
            if i==j==1: continue
            X,Y=L[i].copy(),L[j].copy(); G=.004
            if i>0: X[0]+=G
            if i<2: X[-1]-=G
            if j>0: Y[0]+=G
            if j<2: Y[-1]-=G
            o=r.uniform(-.004,.004); a,b=len(X),len(Y); x,y=np.meshgrid(X,Y,indexing='ij'); rn=r.random()
            for h,m,up in((top,mat,True),(bot,under,False)):
                V=np.stack([x,y,h(x,y)+o],-1).reshape(-1,3); F=[]
                for u in range(a-1):
                    for v in range(b-1):
                        A,B,C,D=u*b+v,(u+1)*b+v,(u+1)*b+v+1,u*b+v+1; f=[[A,B,C],[A,C,D]] if X[u]*Y[v]>=0 else [[A,B,D],[B,C,D]]; F+=f if up else [w[::-1] for w in f]
                g.add(V,F,None,I[m],rn,up)
            ed=[(x[:,0],y[:,0]),(x[-1],y[-1]),(x[::-1,-1],y[::-1,-1]),(x[0,::-1],y[0,::-1])]
            for ex,ey in ed: zb,zt=bot(ex,ey)+o,top(ex,ey)+o; grid(g,np.stack([np.c_[ex,ey,zb],np.c_[ex,ey,zt]],0),I[mat],smooth=False,rnd=rn)
def baekje_pagoda(foot=((1.8375,.30),(1.655,.27),(1.525,.41),(1.60,.245)),
                  tiers=((1.225,1.205,1.545,1.275,.22,1.49,.30,2.00,.355,0,0),(.925,.915,.33,.965,.21,1.215,.275,1.755,.315,1.00,.225),(.750,.740,.30,.785,.20,1.045,.255,1.545,.325,.795,.175),(.565,.555,.255,.595,.16,.875,.25,1.325,.32,.63,.165),(.405,.40,.19,.44,.15,.665,.275,1.12,.33,.475,.165)),noban=(.275,.40)):
    """five-storey stone pagoda put together like timber: a low plinth, corner posts that lean in with slabs between them, square and round-bellied corbels, thin wide roof stones"""
    S=H.Scene(); g=S.g('pagoda'); r=np.random.default_rng(9); z=0.; P=[]
    masonry_course(g,r,-.35,[(foot[0][0]+.10,0),(foot[0][0]+.10,.37)],THIRDS(.3,.62),'rock'); w,h=foot[0]; masonry_course(g,r,z,[(w,0),(w,h)],THIRDS(.325,.67)); z+=h; w,h=foot[1]; masonry_course(g,r,z,[(w,0),(w-.01,h)],THIRDS(.335,.66)); z+=h
    w,h=foot[2]; f=[0,.18,.41,.59,.82,1]; masonry_course(g,r,z,[(w,0),(w-.006,h)],[c for i in range(5) for j in range(5) if i in(0,4) or j in(0,4) for c in[(f[i],f[i+1],f[j],f[j+1])]]); P.append(pt('gidan',.3,-w,z+h*.5)); z+=h
    w,h=foot[3]; masonry_course(g,r,z,[(w,0),(w,h-.035),(w-.09,h)],THIRDS(.34,.655)); box(g,(0,0,z+h-.02),(w*.8,w*.8,.03),0,I['stone']); z+=h
    for i,(w0,w1,h,wa,ha,wb,hb,W,hr,wp,hp) in enumerate(tiers):
        if hp: masonry_course(g,r,z,[(wp,0),(wp,hp*.62),(wp-.035,hp)],PIN(.40,.30) if i%2 else PIN(.62,.36)); z+=hp
        if i==0:   # posts stand a little proud of the slabs and lean inwards
            e=.208; [chunk(g,[(-w0 if a<0 else w0-2*e*w0,-w0+2*e*w0 if a<0 else w0,-w0 if b<0 else w0-2*e*w0,-w0+2*e*w0 if b<0 else w0,z),*[(*(lambda v,k:(-v if a<0 else v-k,-v+k if a<0 else v,-v if b<0 else v-k,-v+k if b<0 else v))(w0+(w1-w0)*u,2*e*w0*(1-.10*u**1.6)),z+h*u) for u in(.35,.7,1.)]],'stone',r.random()) for a in(-1,1) for b in(-1,1)]
            for k in range(4):
                W_=T(rz=k*np.pi/2); m=M(); [chunk(m,[(x0+.004,x1-.004,-w0+.014,-w0+.32,z),(x0+.004,x1-.004,-w1+.016,-w1+.32,z+h)],'stone',r.random()) for x0,x1 in((-w0+2*e*w0-.005,0),(0,w0-2*e*w0+.005))]; g.merge(m,W_)
            box(g,(0,0,z+h/2),(2*w1-.3,2*w1-.3,h-.01),0,I['dark']); P.append(pt('tapsin',.35,-w0,z+h*.5))
        else: cut={1:[0,.21,.47,.74,1],2:[0,.24,.50,.75,1],3:[0,.31,.66,1],4:[0,.31,.68,1]}[i]; n=len(cut)-1; masonry_course(g,r,z,[(w0,0),(w1,h)],[(cut[a],cut[a+1],cut[b],cut[b+1]) for a in range(n) for b in range(n) if a in(0,n-1) or b in(0,n-1)])
        z+=h; masonry_course(g,r,z,[(wa,0),(wa,ha)],PIN(.62,.36)); z+=ha
        a=np.linspace(.18,1,6)*np.pi/2; s0,c0=np.sin(a[0]),1-np.cos(a[0]); masonry_course(g,r,z,[(wa+.02+(wb-wa-.02)*(np.sin(u)-s0)/(1-s0),hb*(1-np.cos(u)-c0)/(1-c0)) for u in a],THIRDS(.345,.665)); z+=hb
        nx=tiers[i+1][9] if i<4 else noban[0]+.05; t=.185-.012*i; eave_stones(g,r,z,W,nx,t,hr-t,.062*W); box(g,(0,0,z+hr-.05),(2*nx+.04,2*nx+.04,.09),0,I['stone']); i==0 and P.append(pt('okgaeseok',W*.45,-W,z+.1)); z+=hr
    b,h=noban; lathe(g,[(b*1.02,z-.02),(b*1.05,z+h*.12),(b*.92,z+h*.45),(b*.66,z+h*.80),(b*.48,z+h*.95),(b*.20,z+h)],12,I['granite'],super_=3.2); P.append(pt('noban',0,-b,z+h*.4)); return S,None,P
def iron_lattice(paths,h=.80,step=1.42):
    """low iron fence whose panels are filled with a key pattern, along closed or open paths (x, y)"""
    S=H.Scene(); m=M(); mt=I['blackmetal']; u=h*.70/4; z0=h*.17; bar_=lambda x0,x1,za,zb:box(m,((x0+x1)/2,0,(za+zb)/2),(max(x1-x0,.018),.018,max(zb-za,.018)),0,mt); n=12; s=(step-.05)/n
    for k in(0,4): box(m,(0,0,z0+u*k),(step-.05,.026,.028),0,mt)
    for i in range(n//2):
        x=-step/2+.025+s*2*i; up=i%2; bar_(x+s,x+s,z0+(0 if up else u),z0+(3*u if up else 4*u)); bar_(x,x,z0+(u if up else 0),z0+(4*u if up else 3*u)) if i else None
        for z_,a,b in((1,0,1.) ,(2,.5,1.5),(3,1.,2.)) if up else ((3,0,1.),(2,.5,1.5),(1,1.,2.)): bar_(x+s*a,x+s*b,z0+u*z_,z0+u*z_)
    S.lib['panel']=('m',m); q=M(); box(q,(0,0,h/2-.1),(.055,.055,h+.2),0,mt); lathe(q,[(.045,h),(.030,h+.04),(.012,h+.09)],6,mt); S.lib['post']=('m',q)
    for p in paths:
        p=np.array([[*v,0.][:3] for v in p],float)
        for a,b in zip(p[:-1],p[1:]):
            L=np.linalg.norm((b-a)[:2]); d=(b-a)/L; k=max(1,round(L/step)); nr=np.array([d[1],-d[0],0]); nr/=np.linalg.norm(nr)
            for i in range(k): S.put('panel',[H.frame(a+(b-a)*(i+.5)/k,d*(L/k/step),-nr,(0,0,1))]); S.put('post',[H.frame(a+(b-a)*i/k,d,-nr,(0,0,1))])
        S.put('post',[H.frame(p[-1],(1,0,0),(0,1,0),(0,0,1))])
    return S,None,[]
def tile_plinth(rings,h=.32,flat=(),pads=(),skirt=.4,fill='aggregate'):
    """building platforms faced with roof tiles: tiles set on edge in a zigzag over a flat course (rings listed in flat are stacked flat to their own height), a coping of ridge tiles, gravel on top with the footing stones showing"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(3); L0=1.2; c=M(); mt=('tilec','clay','ridgetile')
    for i in range(5): box(c,(-L0/2+.12+.24*i,-.02,.035),(.225,.10,.030),0,I[mt[i%3]])
    for k in range(4):
        for i in range(5): x=-L0/2+.30*k+.06*i+.03; s=1 if k%2 else -1; box(c,(0,0,0),(.255,.09,.022),0,I[mt[r.integers(3)]],T=T((x,-.02+r.uniform(-.008,.008),.150),ry=s*np.pi/4))
    S.lib['zig']=('m',c); k=M(); sweep(k,[(np.cos(u)*.075,np.sin(u)*.065) for u in np.linspace(np.pi,0,6)],[np.array([-.145,0,0]),np.array([.145,0,0])],I['ridgetile'],smooth=True); S.lib['cope']=('m',k)
    for j,q in enumerate(rings):
        q=np.array(q,float); q=q if area(q)>0 else q[::-1]; hh=dict(flat).get(j,h); tr,_=tri(q); g.add(np.c_[q,np.full(len(q),hh-.03)],[list(map(int,f)) for f in tr],[q[f] for f in tr],I[fill],.5); st=j in dict(flat)
        if st and f'row{j}' not in S.lib:
            m=M(); n=max(2,round((hh-.03)/.05))
            for a in range(n):
                for i in range(4): w=L0/4; box(m,(-L0/2+w*(i+.5)+(w/2 if a%2 else 0)-(w/4),-.012+r.uniform(-.012,.012),(a+.5)*(hh-.03)/n),(w-.02,.10,(hh-.03)/n-.014),0,I[mt[r.integers(3)]])
            S.lib[f'row{j}']=('m',m)
        for a,b in zip(q,np.roll(q,-1,0)):
            L=np.linalg.norm(b-a); d=np.r_[(b-a)/L,0]; n=np.array([d[1],-d[0],0]); a3,b3=np.r_[a,0],np.r_[b,0]; zz=np.array([0,0,1.]); g.add([a3-zz*skirt,b3-zz*skirt,b3+zz*(hh-.02),a3+zz*(hh-.02)],[[0,1,2,3]],None,I['clay'],.3)
            e=max(1,round(L/L0)); [S.put(f'row{j}' if st else 'zig',[H.frame(a3+(b3-a3)*(i+.5)/e+(zz*0 if st else zz*(hh-.32)),d*(L/e/L0),-n,zz)]) for i in range(e)]
            e=max(1,round(L/.29)); [S.put('cope',[H.frame(a3+(b3-a3)*(i+.5)/e-n*.06+zz*(hh-.03),d*(L/e/.29),-n,zz)]) for i in range(e)]
    for x,y,w,d,z in pads: box(g,(x,y,z-.02),(w,d,.05),0,I['granite'],T=None)
    return S,None,[]
def turf_mound(w=20.5,d=15.6,steps=((0,.42,.5),(1.7,.36,.5))):
    """grass-covered platform of a vanished hall, in low steps with a thin stone kerb round the foot"""
    S=H.Scene(); g=S.g('b'); z=0.
    for s in((1,0),(-1,0),(0,1),(0,-1)): L=(d if s[0] else w)+.16; box(g,(s[0]*(w/2+.02),s[1]*(d/2+.02),.03),(.14 if s[0] else L,L if s[0] else .14,.20),0,I['stone'])
    for i,h,b in steps:
        lo=[(w/2-i,d/2-i,z-.1 if i==0 else z-.02),(w/2-i,d/2-i,z+.02),(w/2-i-b*.35,d/2-i-b*.35,z+h*.7),(w/2-i-b,d/2-i-b,z+h)]; V=np.array([(sx*a,sy*c,e) for a,c,e in lo for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]); g.add(V,[[k*4+j,k*4+(j+1)%4,k*4+4+(j+1)%4,k*4+4+j] for k in range(3) for j in range(4)]+[[12,13,14,15]],None,I['lawn'],.5,True); z+=h
    return S,None,[]
def worn_buddha():
    """weathered seated stone figure on a tall lotus pedestal, its later head under a round millstone hat"""
    S=H.Scene(); g=S.g('b'); m=I['granite']; box(g,(0,0,.22),(3.1,3.1,.44),0,I['stone'])
    lathe(g,[(1.40,.44),(1.42,.62),(1.25,.86),(.98,.98)],12,m); lathe(g,[(.80,.98),(.78,1.62)],8,m,smooth=False,rot=np.pi/8); lathe(g,[(.86,1.62),(1.18,1.80),(1.30,2.02),(1.26,2.14)],12,m)
    lathe(g,[(1.05,2.14),(1.10,2.36),(.92,2.62),(.60,2.74)],14,m,sy=.80); lathe(g,[(.60,2.60),(.66,2.95),(.63,3.40),(.56,3.80),(.38,4.06),(.24,4.16)],14,m,sy=.74)
    for s in(-1,1): lathe(g,[(.05,2.60),(.20,2.78),(.21,3.25),(.20,3.66),(.12,3.92)],8,m,c=(s*.60,-.04,0)); lathe(g,[(.02,2.30),(.27,2.42),(.27,2.56),(.05,2.70)],8,m,sx=1.7,c=(s*.52,-.56,0))
    lathe(g,[(.20,4.08),(.30,4.26),(.33,4.62),(.31,5.02),(.26,5.12)],12,m); box(g,(0,-.31,4.62),(.07,.08,.26),0,m); lathe(g,[(.62,5.12),(.70,5.18),(.68,5.32),(.40,5.38)],16,m); lathe(g,[(.24,5.36),(.22,5.62)],10,m); return S,None,[]
MAKE.update(baekje_pagoda=baekje_pagoda,iron_lattice=iron_lattice,tile_plinth=tile_plinth,turf_mound=turf_mound,worn_buddha=worn_buddha)
'''
c=c[:k]+c[k:]+'' ; c=c.rstrip('\n')+'\n'+new.lstrip('\n'); open(f,'w').write(c)
