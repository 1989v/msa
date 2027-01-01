class Roof:
    """straw thrown over a ring of poles down to the ground. The foot is a circle that runs forward and lifts over the door, so cone and hood are one skin.
    p: angle from the door, t: share of the way from the foot to the tip"""
    def __init__(s,r,h,out,wo,zc,seed,belly=.05):
        F=[(0,0,-(r+out),zc),(.17,.52*wo,-(r+out)+.01,zc*.985),(.32,.88*wo,-(r+out)+.06,zc*.85),(.45,1.06*wo,-(r+out)+.16,zc*.50),(.56,1.20*wo,-(r+out)+.34,-.06)]; e=1.25
        F+=[(p,*(np.array(F[-1][1:3])*(1-v)+np.array([r*np.sin(e),-r*np.cos(e)])*v+np.array([.10,-.10])*r*v*(1-v)),-.06) for v in(.33,.67) for p in(.56+(e-.56)*v,)]; F+=[(p,r*np.sin(p),-r*np.cos(p),-.06) for p in np.linspace(e,np.pi,14)]
        F=np.array(F); s.f=[PchipInterpolator(F[:,0],F[:,i]) for i in(1,2,3)]; s.r,s.h,s.belly,s.edge=r,h,belly,.56
        q=np.random.default_rng(seed); f=lambda a,b:(lambda v:v/v.std())(gaussian_filter(q.normal(size=(40,64)),(a,b),mode=('nearest','wrap'))); s.N=f(5,5)*.026*r/3.5+f(1.6,2.)*.012
    def foot(s,p):
        p=(np.asarray(p,float)+np.pi)%(2*np.pi)-np.pi; q=np.abs(p); return np.stack([s.f[0](q)*np.where(p<0,-1,1),s.f[1](q),s.f[2](q)],-1)
    def at(s,p,t,off=0.):
        p,t=np.broadcast_arrays(np.asarray(p,float),np.asarray(t,float)); B=s.foot(p); C=np.stack([.05*np.sin(p),-.05*np.cos(p),p*0+s.h],-1); sl=np.arctan2(s.h,s.r); n=np.stack([np.sin(p)*np.sin(sl),-np.cos(p)*np.sin(sl),p*0+np.cos(sl)],-1)
        w=map_coordinates(s.N,[np.clip(t,0,1)*39,(p/(2*np.pi)*64)%64],order=1,mode='wrap')+off+s.belly*s.r*4*np.clip(t,0,1)*(1-np.clip(t,0,1)); return B*(1-t[...,None])+C*t[...,None]+n*w[...,None]
    def frame(s,p,t,off=0.,yaw=0.):
        """x across the slope, y out of it, z up it"""
        o=s.at(p,t,off); up=s.at(p,min(t+.03,1.),off)-s.at(p,max(t-.03,0.),off); up/=np.linalg.norm(up); x=s.at(p-.03,t,off)-s.at(p+.03,t,off); x-=up*(x@up); x/=np.linalg.norm(x); y=np.cross(up,x); return frame(o,x*np.cos(yaw)+up*np.sin(yaw),y,up*np.cos(yaw)-x*np.sin(yaw))
def strewn(S,g,c,top,step=.36,lite=False,seed=1):
    """long straw laid down the slope, held by ropes that run round it one above the other"""
    q=np.random.default_rng(seed); L=np.hypot(c.r,c.h); n=6 if lite else int(round(L*top/step)); K=np.linspace(0,top,n+1); e=c.edge*1.15; A=np.r_[np.linspace(-e,e,13 if lite else 33),np.linspace(e,2*np.pi-e,24 if lite else 58)[1:]]; m=len(A)-1; R=c.r*.6
    for k,(u,v) in enumerate(zip(K[:-1],K[1:])):
        jag=q.normal(size=m+1)*.012; jag[-1]=jag[0]; low=A*0+(0 if k==0 else u-.05/L); T_=[low,A*0+(u+v)/2,A*0+v+.012]; O=[.032+jag,.026+jag*.5,.004+jag*0]
        if lite: T_,O=[T_[0],T_[2]],[O[0],O[2]]
        uv=np.stack([np.stack([A*R,np.full(m+1,x)],1) for x in(0,step/2,step)[:len(T_)]])+[q.random()*3,q.random()*3]; grid(g,np.stack([c.at(A,t,o) for t,o in zip(T_,O)]),I['oldstraw'],uv=uv,rnd=.55 if lite else q.uniform(.38,.62),smooth=not lite,flip=True); lite and mottled(g,m,q,.25,.8)
        if lite: continue
        B=np.r_[np.linspace(-e,e,31),np.linspace(e,2*np.pi-e,49)[1:]]; sag=np.abs(np.sin(np.arange(len(B))*np.pi/4))*.030; sag[-1]=sag[0]; k and sweep(g,[(-.015,-.012),(.015,-.012),(.0,.016)],c.at(B,B*0+u-sag/L,.058),I['bark'],up=(0,0,1),cap=False,rnd=.42)
        w=np.linalg.norm(np.diff(c.at(A,A*0+(u+v)/2),axis=0),axis=1); w=np.r_[0,np.cumsum(w)]; N=max(6,int(w[-1]/.42)); X=[c.frame(float(np.interp((i+q.random())/N*w[-1],w,A)),max(u+q.uniform(-.02,.9)*(v-u),.05),.040,q.normal()*.13)@T(s=(q.uniform(.8,1.2),q.uniform(.5,1.3),q.uniform(.7,1.25))) for i in range(N)]
        if k==0: w0=np.linalg.norm(np.diff(c.at(A,A*0),axis=0),axis=1); w0=np.r_[0,np.cumsum(w0)]; N=int(w0[-1]/.30); X+=[c.frame(float(np.interp((i+.5)/N*w0[-1],w0,A)),.075,.05,q.normal()*.10)@T(s=(.8,q.uniform(.9,1.9),q.uniform(.62,.90))) for i in range(N)]
        [S.put(f'straw{j}',X[j::3]) for j in range(3) if X[j::3]]
def hat(S,g,z,r,h,lite,seed=1):
    """small second roof tied over the smoke hole: its brim hangs clear of the roof below, its tip is bound"""
    q=np.random.default_rng(seed); pr=[(r*.40,z+.16),(r*.97,z-.02),(r*1.04,z+.07),(r*.80,z+h*.30),(r*.50,z+h*.58),(r*.22,z+h*.84),(r*.15,z+h*.88),(r*.17,z+h*.93),(r*.05,z+h)]; lathe(g,pr,9 if lite else 28,I['oldstraw'],rnd=.42)
    if lite: return
    sl=np.arctan2(h*.80,r*.80)
    for t,k in((-.02,1.05),(.12,.95),(.26,.83),(.42,.69),(.58,.51),(.95,.18)):
        R=r*k; n=max(6,int(2*np.pi*R/.24)); X=[]
        for i in range(n): a=(i+q.random()*.5)/n*2*np.pi; up=np.array([-np.cos(a)*np.cos(sl),-np.sin(a)*np.cos(sl),np.sin(sl)]); x=np.array([np.sin(a),-np.cos(a),0]); f=q.uniform(.75,1.2)*(.45 if t>.9 else 1); X.append(frame((R*np.cos(a),R*np.sin(a),z+h*t+.05),x,np.cross(up,x),up)@T(s=(.6*f,1.3,.50*f)))
        [S.put(f'straw{j}',X[j::3]) for j in range(3) if X[j::3]]
    for t,k in((.20,.90),(.44,.67),(.66,.44),(.88,.17)): B=np.linspace(0,2*np.pi,25); sweep(g,[(-.013,-.010),(.013,-.010),(.0,.014)],np.c_[np.cos(B)*r*k,np.sin(B)*r*k,B*0+z+h*t+.05],I['bark'],cap=False,rnd=.42)
def _hut(r,h,out,w,dh,door,seed,sign,lite):
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed+5); st=I['oldstraw']; yb=-(r+out); wo=w/2+.52; zc=dh+.30; hh=h*.25; rc=max(.55,r*.205); zb=h-hh; c=Roof(r,zb*r/(r-rc*.86),out,wo,zc,seed)   # rc, hh: brim and height of the hat
    if not lite:
        for j in range(3): S.lib[f'straw{j}']=('m',straws(w=.55,l=.60,n=17,lift=.055,seed=j+1,mat='oldstraw',wide=(.009,.021)))
        for i in range(60):   # straw that has come loose and lies about
            t=q.random()*2*np.pi; R=r+abs(q.normal())*.40+.05; p=np.array([np.cos(t)*R,np.sin(t)*R,.02]); d=q.random()*np.pi; l=q.uniform(.10,.26); u=np.array([np.cos(d),np.sin(d),0])*l; v=np.array([-np.sin(d),np.cos(d),0])*.012; g.add([p-u-v,p+u-v,p+u+v,p-u+v],[[0,1,2,3]],None,st,q.random())
    strewn(S,g,c,1-rc*.55/r,lite=lite,seed=seed); hat(S,g,zb,rc,hh,lite,seed)
    # brow: the cut edge of the straw, a hand thick, then the lining back to the wall
    p=np.linspace(-c.edge,c.edge,9 if lite else 25); B=c.at(p,p*0,.03); m=len(p); ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; back=yb+.62; E=lambda k,kz,y:np.c_[B[:,0]*k,(np.full(m,y) if np.isscalar(y) else y),(B[:,2]+.06)*kz-.06]
    F=[B,E(.95,.93,B[:,1]-.05),E(.86,.83,B[:,1]+.02),E(.84,.80,back)]; grid(g,np.stack(F[:3]),st,uv=np.stack([np.stack([ls,np.full(m,x)],1) for x in(0,.12,.26)]),rnd=.20,flip=False); grid(g,np.stack(F[2:]),st,uv=np.stack([np.stack([ls,np.full(m,x)],1) for x in(0,.6)]),rnd=.03,flip=False)
    L_=F[-1]; poly(g,E4,[(x,z) for x,_,z in L_],back-.005,'oldstraw') if False else g.add(np.r_[L_,[(0,back,-.06)]],[[i,i+1,m] for i in range(m-1)],None,st,.12)
    y=back-.10; top=min(dh,float(np.interp(w/2,np.abs(L_[:m//2+1,0])[::-1],L_[:m//2+1,2][::-1]))-.02)
    for s in(-1,1): bundle(g,(s*(w/2+.12),y,-.05),(s*(w/2+.10),y,top+.10),.12,4,6 if lite else 10,seed+s,lite)
    bundle(g,(-w/2-.22,y,top+.07),(w/2+.22,y,top+.07),.085,5,6 if lite else 10,seed+9,lite)
    if door=='open': poly(g,E4,[(-w/2,-.05),(w/2,-.05),(w/2,top),(-w/2,top)],y+.02,'dark')
    else: twigdoor(g,E4,0,-.04,w,top+.04,y+.03,seed,lite)
    if not lite:   # ends of straw hanging over the edge
        X=[]; P=c.at(p,p*0,.05)
        for i in range(2,m-2):
            for f in(0,.5): o=P[i]*(1-f)+P[i+1]*f; dn=np.array([0,-.35,-1.]); dn/=np.linalg.norm(dn); n=np.array([0,-1.,0]); n-=dn*(n@dn); n/=np.linalg.norm(n); X.append(frame(o+[0,-.01,.02],np.cross(n,-dn),n,-dn)@T(s=(.34,q.uniform(.5,1.1),q.uniform(.24,.44))))
        [S.put(f'straw{j}',X[j::3]) for j in range(3)]
    if sign: x,y=.12,yb-.35; rod(g,(x,y,-.2),(x,y,.80),.018,'edgewhite',5); W=T((x,y-.02,.66)); box(g,(0,0,.17),(.40,.02,.30),0,I['edgewhite'],.5,T=W); lite or [box(g,(0,-.013,z),(l,.006,.022),0,I['maroon'],.5,T=W) for z,l in((.27,.30),(.09,.22))]+[box(g,(0,-.013,.18),(.09,.006,.09),0,I['maroon'],.5,T=W)]
    return S
def pithut(r=3.5,h=3.2,out=.9,w=1.05,dh=1.15,door='twigs',seed=1,sign=False):
    """pit house: a wide cone of straw down to the ground, a second small roof on its tip, the skirt carried forward over a low door. h: height to the tip; out: how far the brow stands before the foot of the cone"""
    return _hut(r,h,out,w,dh,door,seed,sign,True),_hut(r,h,out,w,dh,door,seed,sign,False),[pt('ieong',r*.42,-r*.42,h*.52,(.5,-.5,.6)),pt('sae-kki',-r*.52,-r*.30,h*.45,(-.6,-.4,.6)),pt('umjip-mun',0,-(r+out)+.1,dh*.7)]
