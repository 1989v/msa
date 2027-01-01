s=open('sights.py').read(); a=s.index('def cheomseongdae('); b=s.index('def upturn(')
new='''def cheomseongdae():
    """observatory of 27 rings of dressed granite, 9.17 m high in all: 4.93 m across at the foot, 2.85 m under the well-shaped frame, on a square base. The window faces -Y"""
    F,N=H.Scene(),H.Scene(); r=np.random.default_rng(31); n=27; z0,h=.475,8.08; Z=np.r_[0,np.cumsum(1+r.uniform(-.09,.09,n))]; Z=Z/Z[-1]*h+z0
    R=lambda z:np.interp((z-z0)/h,[0,.08,.17,.29,.41,.50,.60,.69,.81,.90,1],[2.465,2.45,2.40,2.22,2.00,1.84,1.65,1.51,1.43,1.41,1.425]); W0,W1=12,15; jamb=.74
    two=((F,False),(N,True)); one=lambda:(np.array([r.integers(-60,60)+.5,r.integers(-60,60)+.5])*[1.15,.48])
    def stone(S,fine,t0,t1,za,zb,q,uv,out=0.,k=None):
        """one block of a ring: a dressed face that swells a little and rolls off into the joints"""
        w=np.r_[0,.05,.30,.70,.95,1] if fine else np.array([0,.5,1]); v=np.r_[0,.13,.5,.87,1] if fine else np.array([0,1]); T_=t0+(t1-t0)*w; P_=np.empty((len(v),len(w),3)); e=lambda x:np.clip(np.minimum(x,1-x)/.05,0,1)**.5; e2=lambda x:np.clip(np.minimum(x,1-x)/.13,0,1)**.5
        for i,y in enumerate(v):
            zz=za+(zb-za)*y; b_=np.minimum(e(w),e2(np.full(len(w),y))) if fine else np.ones(len(w)); rr=R((za+zb)/2)+out-.052*(1-b_)+(k[i] if fine else 0); P_[i]=np.c_[np.cos(T_)*rr,np.sin(T_)*rr,np.full(len(w),zz)]
        g=S.g('b'); U_=np.broadcast_to(uv,(*P_.shape[:2],2)); face(g,P_,'ashlar',away(P_,(0,0,(za+zb)/2)),uv=U_,smooth=fine,rnd=q)
        c=np.array([1,1,0.]); 
        for i,s_ in((-1,1),(0,-1)): Q=np.stack([P_[i],P_[i]*[.80,.80,1]]); face(g,Q,'ashlar',UP*s_,uv=np.broadcast_to(uv,(2,len(w),2)),rnd=q)
        if fine:
            for j,s_ in((0,-1),(-1,1)): Q=np.stack([P_[:,j],P_[:,j]*[.84,.84,1]]); face(g,Q,'ashlar',np.array([-np.sin(T_[j]),np.cos(T_[j]),0])*s_,uv=np.broadcast_to(uv,(2,len(v),2)),rnd=q)
    for k in range(n):
        za,zb=Z[k]+.007,Z[k+1]-.007; rm=R((za+zb)/2); m=16 if k<8 else 15 if k<12 else 14 if k<18 else 12 if k<23 else 15; win=W0<=k<W1
        if win: a=np.arcsin(jamb/rm); lo,hi=-np.pi/2+a,1.5*np.pi-a; m-=2
        elif k==W1: a=np.arcsin(.72/rm); lo,hi=-np.pi/2-a,1.5*np.pi-a
        else: lo=r.uniform(0,2*np.pi); hi=lo+2*np.pi
        w=r.uniform(.72,1.30,m); w=w/w.sum(); 
        if k==W1: w=np.r_[2*a/(2*np.pi),w[1:]/w[1:].sum()*(1-2*a/(2*np.pi))]
        t=lo+(hi-lo)*np.r_[0,np.cumsum(w)]
        for i in range(m):
            q=r.uniform(.1,.9); uv=one(); out=r.normal(0,.013); kk=r.normal(0,.006,5); g_=.008/rm; dz=r.uniform(-.004,.004)
            for S,fine in two: stone(S,fine,t[i]+g_,t[i+1]-g_,za+dz,zb+dz,q,uv,out,kk)
    for S,fine in two:
        g=S.g('b'); lathe(g,[(2.36,z0),(2.34,1.8),(2.08,2.9),(1.72,4.2),(1.55,Z[W0])],20,I['dark'],cap=True); lathe(g,[(1.44,Z[W1]),(1.36,6.6),(1.28,z0+h-.1)],20,I['dark'],cap=False); a=np.linspace(-np.pi/2+.42,1.5*np.pi-.42,24); P_=np.array([np.c_[np.cos(a)*(R(z)-.12),np.sin(a)*(R(z)-.12),np.full(24,z)] for z in(Z[W0],Z[W1])]); face(g,P_,'dark',away(P_,(0,0,5))); grid(g,P_[:,::-1]*[.96,.96,1],I['dark'],smooth=False)
    def cut(c,s,rz=0,bev=.035,ry=0.):
        q=r.uniform(.15,.85); u=one()
        for S,fine in two:
            m=M(); box(m,c if rz==0 else (0,0,0),s,bev if fine else 0,I['ashlar'],q,T=None if rz==0 else T(c,rz=rz)); m.uv=[np.broadcast_to(u,(len(f),2)) for f in m.f]; S.g('b').merge(m)
    # window frame: one tall stone each side, a wide sill and lintel belong to the rings
    y=-R((Z[W0]+Z[W1])/2); [cut((x*.605,y+.20,(Z[W0]+Z[W1])/2),(.25,.52,Z[W1]-Z[W0]-.012)) for x in(-1,1)]
    # ends of the two pairs of long stones that tie the inside
    for k,s in((18,1),(18,-1),(19,1),(19,-1)): z=(Z[k]+Z[k+1])/2; yy=(.72 if k==18 else -.72); [cut((s*(np.sqrt(R(z)**2-yy**2)+.06),yy,z),(.42,.30,.27))]
    # square base, two courses
    for s_,za,zb,k in((5.36,-.35,.085,5),(5.18,.085,z0,4)):
        for e in range(4):
            w=np.r_[0,np.cumsum(r.uniform(.6,1.5,k))]; w=w/w[-1]*(s_-.75); 
            for i in range(k): u=-s_/2+(w[i]+w[i+1])/2; c=T(rz=e*np.pi/2)@[u,-s_/2+.375,(za+zb)/2,1]; cut(tuple(c[:3]),(w[i+1]-w[i]-.014,.75,zb-za-.006),rz=e*np.pi/2 or 1e-6)
    for S,_ in two: box(S.g('b'),(0,0,.2),(3.9,3.9,.53),0,I['ashlar'])
    # frame in the shape of the letter for well, two layers whose ends cross
    for i,z in enumerate((z0+h+.155,z0+h+.465)):
        for s in(-1,1):
            c=(0,s*1.22,z) if i==0 else (s*1.22,0,z); d=(3.06,.33,.305) if i==0 else (.33,3.06,.305); cut(c,d); c2=(s*1.22,0,z) if i==0 else (0,s*1.22,z); d2=(.33,2.09,.30) if i==0 else (2.09,.33,.30); cut(c2,d2)
            for e in(-1,1): cut((s*1.22,e*1.455,z) if i==0 else (e*1.455,s*1.22,z),(.31,.13,.27) if i==0 else (.13,.31,.27))
    return F,N,[pt('gidan',2.0,-2.68,.3),pt('namchang',0,y-.1,(Z[W0]+Z[W1])/2),pt('jeongjaseok',.9,-1.5,z0+h+.3)]
def paling(ring,h=.95,step=.19,mat='wood',post=2.2):
    """low fence of pointed pales on a kerb, along a line"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); s,C,d,n=run(q,post); m=M(); box(m,(0,0,h*.46),(.075,.028,h*.92),0,I[mat]); extrude(m,np.array([(-.0375,h*.92),(.0375,h*.92),(0,h)]),.028,I[mat]); S.lib['pale']=('m',m)
    for a,b in zip(C[:-1],C[1:]):
        t=(b-a)[:2]; L=np.linalg.norm(t); rz=np.arctan2(t[1],t[0]); c=(a+b)/2; [box(g,(c[0],c[1],z),(L+.02,.05,.07),0,I[mat],T=None) if 0 else box(g,(0,0,0),(L+.02,.05,.07),0,I[mat],T=T((c[0],c[1],z),rz=rz)) for z in(h*.26,h*.72)]; box(g,(0,0,0),(L+.05,.30,.36),0,I['stone'],T=T((c[0],c[1],-.08),rz=rz)); box(g,(0,0,0),(.11,.11,h+.1),0,I[mat],T=T((a[0],a[1],(h+.1)/2),rz=rz)); k=max(1,int(L/step)); S.put('pale',[T((a[0]+t[0]*(i+.5)/k,a[1]+t[1]*(i+.5)/k,.06),rz=rz) for i in range(k)])
    return S,None,[]
'''
s=s[:a]+new+s[b:]; open('sights.py','w').write(s)
