s=open('square.py').read()
i=s.index('def coil('); j=s.index('def king(')
new='''# dragon reliefs: ridges drawn in the plane of a panel and laid on any surface
DRG=np.array([(.10,.06),(.34,.14),(.46,.40),(.28,.64),(-.06,.66),(-.36,.80),(-.70,.66),(-.74,.32),(-.50,.12),(-.52,-.14),(-.78,-.34),(-.68,-.68),(-.36,-.72),(-.16,-.46),(.10,-.32),(.32,-.46),(.40,-.74),(.68,-.76),(.80,-.44),(.70,-.10),(.80,.20),(.72,.52),(.56,.78)])
def ridge(m,W,P,w,h,mat,n=5):
    """raised cord along the points P of the plane, w wide and h high at each point, laid on the surface W(x, z, height)"""
    P=np.asarray(P,float); w,h=np.broadcast_to(np.asarray(w,float),len(P)),np.broadcast_to(np.asarray(h,float),len(P)); e=np.gradient(P,axis=0); e/=np.hypot(*e.T)[:,None]+1e-9; s=np.linspace(-1,1,n); o=np.c_[-e[:,1],e[:,0]]; X=P[:,None]+o[:,None]*(s[None,:,None]*w[:,None,None])
    Q=W(X[...,0],X[...,1],h[:,None]*(1-s**2)**.6-.012*(np.abs(s)>.99)); a=np.cross(Q[1,0]-Q[0,0],Q[0,-1]-Q[0,0]); up=W(X[0,2,0],X[0,2,1],1.)-W(X[0,2,0],X[0,2,1],0.); grid(m,Q,I[mat],smooth=True,flip=bool(a@up>0)!=GRIDUP)
def _gridup(): m=M(); grid(m,np.array([[(0,0,0),(0,1,0)],[(1,0,0),(1,1,0)]],float),0); v=np.concatenate(m.v); f=m.f[0]; return bool(np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])[2]>0)
GRIDUP=_gridup()
def dragon(m,W,a,b,deep,mat,seed=1,clouds=12,fine=1.,fins=True):
    """a dragon winding among curled clouds, in relief over 2a by 2b metres; fine: how closely the cords are divided"""
    R=np.random.default_rng(seed); g=-1 if seed%2 else 1; k=np.sqrt(a*b); S_=np.array([a*g,b]); n=int(96*fine); f=np.linspace(0,1,n); s_=f*(len(DRG)-1); Q=np.stack([PchipInterpolator(range(len(DRG)),gaussian_filter(DRG[:,i],.45,mode='nearest'))(s_) for i in(0,1)],-1)*S_; w=np.interp(f,[0,.06,.30,.7,1],[.055,.078,.092,.066,.014])*k
    line=lambda P,w_,h_,n=3:ridge(m,W,P,np.asarray(w_)*k,np.asarray(h_)*deep,mat,n); line(Q,w/k,np.interp(f,[0,.8,1],[1,.85,.4])*(1-.16*(np.arange(n)%2)),5); e=np.gradient(Q,axis=0); e/=np.hypot(*e.T)[:,None]; o=np.c_[-e[:,1],e[:,0]]*g
    if fins: [line([Q[i]+o[i]*w[i]*.7,Q[i]+o[i]*(w[i]+.045*k)-e[i]*.03*k],[.022,.004],[.6,.25],3) for i in range(6,n-6,max(2,int(n/34)))]
    c=Q[0]; H_=lambda *p:[c+np.array([x*g,z])*k for x,z in p]
    line(H_((.10,.0),(.0,.02),(-.10,.0)),[.07,.12,.07],[.8,1.25,1.0],5); line(H_((-.04,-.02),(-.16,-.02),(-.25,.0),(-.28,.0)),[.075,.055,.062,.02],[1.1,1.1,1.15,.5],5); line(H_((-.05,-.09),(-.16,-.12),(-.22,-.10)),[.04,.032,.012],[.8,.8,.5],3); line(H_((-.05,.05),(-.09,.055)),[.028,.028],[1.5,1.4],3)
    line(H_((.02,.09),(.12,.19),(.24,.22),(.30,.30)),[.022,.02,.016,.006],[.9,.9,.8,.5]); line(H_((-.03,.11),(.02,.22),(.11,.29)),[.022,.018,.006],[.9,.9,.5]); line(H_((-.24,.02),(-.34,.10),(-.32,.20),(-.24,.22)),[.012,.012,.010,.004],[.8,.7,.6,.4]); line(H_((-.20,-.10),(-.28,-.18),(-.24,-.26)),[.012,.010,.004],[.7,.6,.4]); [line(H_((.06,-.02-.05*i),(.18,-.08-.07*i),(.28,-.06-.085*i)),[.026,.02,.004],[.8,.7,.3]) for i in range(3)]
    for t,z in((.17,1),(.37,-1),(.60,1),(.78,-1)):      # legs with spread claws
        i=int(t*n); p1=Q[i]+(o[i]*z*.15+e[i]*.07)*k; p2=p1+(o[i]*z*.11-e[i]*.10)*k; line([Q[i],p1,p2],[.050,.045,.030],[.9,.95,.9],5); f0=np.arctan2(*(p2-p1)[::-1]); [line([p2,p2+np.array([np.cos(f0+d),np.sin(f0+d)])*.055*k,p2+np.array([np.cos(f0+d*1.35),np.sin(f0+d*1.35)])*.10*k],[.018,.016,.004],[.9,.85,.3]) for d in(-1.2,-.4,.4,1.2)]
    C=[]
    for _ in range(3000):      # curled clouds in the gaps
        if len(C)>=clouds: break
        p=R.uniform(-.92,.92,2)*[a,b]; r0=R.uniform(.085,.13)*k
        if np.min(np.hypot(*(Q-p).T)-w)<r0*.80 or any(np.hypot(*(p-q))<(r0+r)*.95 for q,r in C) or np.hypot(*(p-c+[.12*g*k,0]))<r0+.17*k or abs(p[0])>a-r0 or abs(p[1])>b-r0: continue
        C.append((p,r0)); d=R.choice([-1,1]); t=np.linspace(0,1,max(8,int(13*fine))); u=-np.pi/2+d*t*3.4*np.pi; q=p+np.c_[np.cos(u),np.sin(u)]*(r0*(1-.86*t))[:,None]; q=np.r_[[p+[-d*r0*1.7,-r0*.92]],q]; line(q,np.r_[.004,np.full(len(t),.017)],np.r_[.2,np.interp(t,[0,1],[.55,.75])])
    return m
def relief(w,z,mat,deep=.05,seed=1,rim=.07,cut=.16,clouds=10,fine=.7):
    """framed panel w by z metres with a dragon among clouds, corners cut; front = -Y, origin at its lower middle"""
    m=M(); X,Z=w/2,z/2; c=cut*min(w,z); r=rim; V4=lambda e,o:(e[0],o,e[1]+Z); quad(m,E4,V4((-X+r,-Z+r),.03),V4((X-r,-Z+r),.03),V4((X-r,Z-r),.03),V4((-X+r,Z-r),.03),mat)
    dragon(m,lambda x,y,h:np.stack(np.broadcast_arrays(np.asarray(x,float),.03-np.asarray(h,float),np.asarray(y,float)+Z),-1),X-r-.02,Z-r-.02,deep,mat,seed,clouds,fine)
    out=np.array([(-X,-Z),(X,-Z),(X,Z),(-X,Z)])
    for i in range(4): p,q=out[i],out[(i+1)%4]; ip=p*np.array([(X-r)/X,(Z-r)/Z]); iq=q*np.array([(X-r)/X,(Z-r)/Z]); quad(m,E4,V4(p,0),V4(q,0),V4(q*.985,-.028),V4(p*.985,-.028),mat); quad(m,E4,V4(p*.985,-.028),V4(q*.985,-.028),V4(iq,-.028),V4(ip,-.028),mat); quad(m,E4,V4(ip,-.028),V4(iq,-.028),V4(iq,.03),V4(ip,.03),mat)
    for sx in(-1,1):
        for sz in(-1,1): P=[(sx*(X-r),sz*(Z-r)),(sx*(X-r-c),sz*(Z-r)),(sx*(X-r),sz*(Z-r-c))]; poly(m,E4,[(p[0],p[1]+Z) for p in P],-.018,mat)
    return m
def skin(s,c,n,reach=.9):
    """the surface of a field seen from the side n of the point c: W(x, z, height) -> points, x and z metres across and up from c"""
    from scipy.ndimage import map_coordinates as mc
    c,n=np.asarray(c,float),np.asarray(n,float)/np.linalg.norm(n); r=np.cross((0,0,1.),n); r/=np.linalg.norm(r); u=np.cross(n,r); T_=np.linspace(reach,-reach,90)
    def W(x,z,h):
        x,z,h=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float),np.asarray(h,float)); b=c+x[...,None]*r+z[...,None]*u; P=b[...,None,:]+T_[:,None]*n; D=mc(s.d,np.moveaxis((P-s.lo)/s.h,-1,0),order=1,mode='nearest'); i=np.clip((D<0).argmax(-1),1,None); d1=np.take_along_axis(D,i[...,None],-1)[...,0]; d0=np.take_along_axis(D,i[...,None]-1,-1)[...,0]; t=T_[i-1]+(T_[i]-T_[i-1])*np.clip(d0/(d0-d1+1e-9),0,1); return b+n*(t+h)[...,None]
    return W
'''
s=s[:i]+new+s[j:]
# body: reliefs are laid on afterwards
a=s.index("    C=coil(120,4,False); m=(z>3.42)"); b=s.index("    s.d[...,0]=np.maximum(s.d[...,0],.01); return s\ndef crowned"); s=s[:a]+s[b:]
# hanging left sleeve with a hollow mouth, and the hand under the book
old=s[s.index("arm(((.74,.24,4.34),(1.22,.06,3.66),.43,.45)"):]; old=old[:old.index('\n')]
s=s.replace(old,"""arm(((.74,.24,4.34),(1.22,.06,3.66),.43,.45),((1.22,.06,3.66),(1.28,-.40,3.36),.41,.33))
    T0,T1,B0,B1=(np.array(v,float) for v in((1.24,.10,3.60),(1.16,-1.30,3.20),(1.50,.10,3.02),(1.56,-1.10,2.72))); hull=np.minimum.reduce([s.cap(T0+(B0-T0)*t,T1+(B1-T1)*t,.30-.08*t,.25-.09*t) for t in np.linspace(0,1,6)]); wv=(P-T0.astype(np.float32))@V3(.05,-.35,-.94); hull+=(.022*np.cos(wv*13+y*2.2+x*1.5)*ease((-.05-y)/.3)).astype(np.float32); nm=np.array([-.10,-.95,.30]); nm/=np.linalg.norm(nm); pl=((P-V3(1.36,-.86,2.98))@nm.astype(np.float32)).astype(np.float32); s.u(np.maximum(hull,pl),.05); s.cut(np.maximum(hull+.065,-pl-.42),.015); s.u(np.maximum(np.maximum(hull-.012,hull*-1-.055),np.abs(pl+.045)-.035),.01)
    limb(s,(1.27,-.40,3.27),(1.24,-1.02,3.17),.15,.115,.03); dab(s,(1.22,-1.16,3.20),(.15,.14,.075),.04,None); [limb(s,(1.32-.02*i,-1.10-.105*i+.05,3.25-.012*i),(1.02-.03*i,-1.10-.115*i,3.20-.02*i),.046,.034,.02) for i in range(4)]; limb(s,(1.30,-1.22,3.24),(1.36,-1.50,3.36),.050,.038,.02); limb(s,(1.36,-1.50,3.36),(1.32,-1.58,3.48),.038,.030,.015)""")
s=s.replace(",(V3(1.50,-.20,3.0),V3(.95,-.1,.15),(-.14,.04,.20),.045,.04,ease((x-1.1)/.1)*ease((3.4-z)/.2))","")
# throne panels, posts
old=s[s.index("    L['drgsq']=relief("):]; old=old[:old.index('\n')]
s=s.replace(old,"    L['drgsq']=relief(.74,.66,mat,seed=3,clouds=7); L['drgsm']=relief(.70,.44,mat,seed=5,clouds=6,fine=.6); L['drgtall']=relief(.66,1.36,mat,seed=7,clouds=9); L['drgwide']=relief(2.10,1.36,mat,seed=9,clouds=16,fine=.9); L['drgarm']=relief(1.90,.98,mat,seed=11,clouds=14,fine=.8); L['drgback']=relief(1.08,1.10,mat,seed=14,clouds=10,fine=.8)")
a=s.index("n=38; e=coil(n,seed=11+v"); b=s.index("S.lib[f'post{v}']=g",a)
s=s[:a]+"q=r+.012; lathe(g,[(q,1.53),(q,2.63)],22,I['warmbronze'],cap=False); [lathe(g,[(q,z0),(q+.035,z0+.01),(q+.035,z0+.05),(q,z0+.06)],22,I['warmbronze'],cap=False) for z0 in(1.53,2.57)]; [dragon(g,lambda x,z,h,f=f:np.stack(np.broadcast_arrays((q+np.asarray(h))*np.sin(np.asarray(x)/q+f),-(q+np.asarray(h))*np.cos(np.asarray(x)/q+f),np.asarray(z)+2.08),-1),.46,.46,.045,'warmbronze',11+v+i,8,.7) for i,f in enumerate((0,np.pi))]; "+s[b:]
# sejong: patches on the robe
s=s.replace("g=S.g('king'); g.merge(cast(king(),mat,56000),H_); g.merge(cast(crowned(),mat,12000),H_@hd)","""g=S.g('king'); K=king(); g.merge(cast(K,mat,50000),H_); m=M(); dragon(m,skin(K,(0,-.40,4.0),(0,-1,.10)),.60,.56,.034,mat,4,16,1.5); [dragon(m,skin(K,(q*1.02,-.02,4.36),(q*.62,-.62,.48)),.42,.40,.030,mat,5 if q>0 else 6,8,.9) for q in(-1,1)]; g.merge(m,H_); g.merge(cast(crowned(),mat,12000),H_@hd)""")
s=s.replace("R=leaves(1.60+.90*u,3.60+.30*np.sin(u*np.pi*.78)-.16*u**2,.085-.045*u)","R=leaves(1.60+.86*u,3.60+.20*np.sin(u*np.pi*.78)-.14*u**2,.085-.045*u); leaves(1.60+.80*u,3.70+.25*np.sin(u*np.pi*.72)-.05*u**2,.014-.004*u,1)")
s=s.replace("rainx","rainx")
open('square.py','w').write(s)
t=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); t=t.replace('warmbronze: [134, 107, 90]','warmbronze: [140, 114, 76]'); open('../../src/pages/place/tour3d/diorama/palette.ts','w').write(t)
