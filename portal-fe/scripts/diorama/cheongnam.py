"""Cheongnamdae, the lakeside villa of 1983: ledger-stone walls under white upper storeys, wide flat eaves and hipped roofs of teal glazed tiles, a stone tower, an arcade, a porch for cars, a round fountain.
Sizes of the garden side come from three photographs whose cameras were solved together; the entrance side follows two photographs and the aerial view, so its window rhythm is an estimate.
Same axes as masonry.py: front = -Y, x right, z up, metres, z=0 the sill of the garden door, LAWN the grass before it. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,hole,shape,wall,ring,frame_y,pt
from cathedral import band,line,grown
from sights import rod,tuft
E_=np.eye(4); L,W_,G,F,T_,D='ledger','cleanwall','granite','zincsteel','glazetile','dark'; LAWN=-.5; PITCH=.30; EAVE=7.02; SL=.332
S_=lambda y:frame_y((0,y),(0,-1)); N_=lambda y:frame_y((0,y),(0,1)); O_=lambda x:frame_y((x,0),(1,0)); V_=lambda x:frame_y((x,0),(-1,0))
block=lambda g,x0,x1,y0,y1,z0,z1,mat=L,top=None:H.ashlar(g,E_,x0,x1,y0,y1,z0,z1,mat,top or mat)
def lib(S):
    """small parts set many times: round eave tile, snow guard, lantern"""
    a=M(); lathe(a,[(.090,0),(.090,.045),(.066,.085),(0,.10)],8,I[T_]); S.lib['eavecap']=('works',a)
    a=M(); box(a,(0,0,.06),(.028,.028,.20),0,I['blackmetal']); lathe(a,[(.034,.13),(.034,.17),(0,.19)],5,I['blackmetal']); S.lib['guard']=('works',a)
    a=M(); K='blackmetal'; box(a,(0,-.05,.0),(.10,.03,.34),0,I[K]); rod(a,(0,-.05,.05),(0,-.24,.13),.016,K,5); lathe(a,[(.03,-.30),(.09,-.24),(.075,-.20),(.13,.10),(.13,.12)],6,I[K],c=(0,-.24,0)); lathe(a,[(.072,-.19),(.122,.09)],6,I['pane'],c=(0,-.247,0),cap=False)
    lathe(a,[(.17,.11),(.15,.15),(.06,.25),(.07,.27),(.02,.31),(.03,.35),(0,.39)],6,I[K],c=(0,-.24,0)); S.lib['lantern']=('works',a)
def slope(S,g,P,Q,z,s,knots,lite,rows=True,fascia=.17,over=None,soffit=W_):
    """one side of a tiled roof. P to Q: the eave, seen from outside from left to right; knots: [(distance along the eave, depth up the roof)]; over: depth of the flat soffit"""
    P,Q=np.array(P,float),np.array(Q,float); L_=np.linalg.norm(Q-P); d=(Q-P)/L_; n=np.array([-d[1],d[0]]); k=np.hypot(1,s); at=lambda u,v,h=0.:np.array([*(P+d*u+n*v),z+s*v+h]); K=[(0.,0.)]*(knots[0][0]>0)+[tuple(q) for q in knots]
    for (u0,v0),(u1,v1) in zip(K[:-1],K[1:]):
        if u1-u0<1e-6: continue
        R=[(u0,0),(u1,0)]+([(u1,v1)] if v1>1e-6 else [])+([(u0,v0)] if v0>1e-6 else [])
        if len(R)>2: g.add(np.array([at(*q) for q in R]),[list(range(len(R)))],[[(u,v*k) for u,v in R]],I[T_],.5)
    W=frame_y(tuple(P),tuple(-n)); bump(g,W,0,L_,z-fascia,z-.012,.0,W_) if 0 else quad(g,W,(0,0,z-fascia),(L_,0,z-fascia),(L_,0,z-.02),(0,0,z-.02),W_)
    if over: v=over; quad(g,W,(0,v,z-fascia),(L_,v,z-fascia),(L_,0,z-fascia),(0,0,z-fascia),soffit)
    if lite: quad(g,W,(0,-.03,z-.03),(L_,-.03,z-.03),(L_,-.03,z+.05),(0,-.03,z+.05),T_); return
    quad(g,W,(0,-.05,z-.035),(L_,-.05,z-.035),(L_,-.02,z+.012),(0,-.02,z+.012),T_); U=np.array([q[0] for q in K]); X=np.array([q[1] for q in K]); up=np.cross(np.r_[d,0],np.r_[n,s]/k); up=up if up[2]>0 else -up; ds=np.r_[d,0]; fall=-np.r_[n,s]/k
    A=np.radians([180,142,108,72,38,0]); r=.088; C=[]
    for j in range(int(L_/PITCH)):
        u=(j+.5)*PITCH; v=float(np.interp(u,U,X))
        if v<.30 or not rows: continue
        e=np.array([ds*np.cos(a)*r+up*(np.sin(a)*r*.92) for a in A]); a,b=at(u,-.07),at(u,v); m=max(1,int(v/4)); Z=np.linspace(0,1,m+1); grid(g,np.stack([a+(b-a)*t+e for t in Z]),I[T_],uv=np.stack([np.c_[u+np.cos(A)*r,np.full(6,(v+.07)*k*t)] for t in Z]),rnd=.5)
        C.append(frame(a+up*.018,ds,np.cross(fall,ds),fall))
    S.put('eavecap',C)
    X=[T(tuple(at(u,.95,.06))) for u in np.arange(.75,L_-.5,1.8) if np.interp(u,U,[q[1] for q in K])>1.1]; S.put('guard',X)
def crest(S,g,a,b,lite,r=.125,bulb=True,pins=True):
    """ridge or hip: a rope of half-round tiles with guards along the top and a knob of tiles at its lower end"""
    a,b=np.array(a,float),np.array(b,float); q=b-a; L_=np.linalg.norm(q); z=q/L_; x=np.cross(z,(0,0,1.)); x/=np.linalg.norm(x); m=M(); n=1 if lite else max(2,int(L_/.40))
    P=[(r,0),(r,L_)] if lite else [v for i in range(n) for v in((r*1.10,L_*i/n),(r*1.02,L_*(i+.12)/n),(r*.94,L_*(i+.97)/n))]+[(r*.94,L_)]
    lathe(m,P,5 if lite else 8,I[T_],cap=False); g.merge(m,frame(a+[0,0,.03],x,np.cross(z,x),z))
    if lite: return
    if bulb: [lathe(g,[(0,-w),(w*.8,-w*.6),(w,0),(w*.8,w*.6),(0,w)],8,I[T_],c=tuple(a+z*o+[0,0,h])) for o,h,w in((-.02,.06,.17),(.20,.17,.14),(.40,.25,.115))]
    if pins:
        X=[a+z*u+[0,0,r*.95] for u in np.arange(.75,L_-.2,.92)]; S.put('guard',[T(tuple(p)) for p in X]); rod(g,a+z*.75+[0,0,r+.16],b+[0,0,r+.16],.006,'blackmetal',3) if L_>1.5 else None
def spike(g,p,h=.95):
    """lightning rod on the top of a roof"""
    x,y,z=p; lathe(g,[(.30,z-.12),(.24,z+.10),(.12,z+.20),(.05,z+.24)],8,I[T_],c=(x,y,0)); rod(g,(x,y,z+.2),(x,y,z+h),.014,'metal',4); lathe(g,[(0,z+h-.09),(.055,z+h),(0,z+h+.09)],6,I['blackmetal'],c=(x,y,0))
def hipped(S,g,x0,x1,y0,y1,z,s,lite,over=1.3,sides=(1,1,1,1),bulbs=(1,1,1,1),peak=False):
    """hipped roof given by its eaves. sides: south, east, north, west"""
    w,d=x1-x0,y1-y0; e=min(w,d)/2; q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; R=[(x0+e,y0+e),(x1-e,y0+e),(x1-e,y1-e),(x0+e,y1-e)]; h=s*e
    for i in range(4):
        if not sides[i]: continue
        P,Q=q[i],q[(i+1)%4]; l=np.hypot(*np.subtract(Q,P)); slope(S,g,P,Q,z,s,[(0,0),(e,e),(l-e,e),(l,0)] if l-2*e>1e-6 else [(0,0),(l/2,l/2),(l,0)],lite,over=over)
    for i in range(4):
        if sides[i] and sides[i-1]: crest(S,g,(*q[i],z+.02),(*R[i],z+h),lite,bulb=bulbs[i])
    a,b=(R[0],R[1]) if w>d else (R[0],R[3])
    if np.hypot(*np.subtract(a,b))>.2: crest(S,g,(*a,z+h),(*b,z+h),lite,bulb=False)
    if peak and not lite: spike(g,((a[0]),(a[1]),z+h))
    return z+h
def light(g,W,o,cuts=(1,),y=.16,lite=False,mat=F,pane='glass',door=False,rail_=0.):
    """window of polished frames. cuts: relative widths of the lights; door: a lower rail and a pull"""
    x,w,s,t=o['x'],o['w'],o['s'],o['t']; q=shape(o); poly(g,W,q,y,pane); f=.055; X=np.r_[0,np.cumsum(cuts)]/sum(cuts)*(w-2*f)+x-w/2+f
    if lite: [bump(g,W,a-.03,a+.03,s,t,.04,mat,y,False) for a in X[1:-1]]; return
    for a,b,c,d in((x-w/2,x+w/2,s,s+f),(x-w/2,x+w/2,t-f,t),(x-w/2,x-w/2+f,s,t),(x+w/2-f,x+w/2,s,t)): bump(g,W,a,b,c,d,.07,mat,y)
    [bump(g,W,a-.028,a+.028,s+f,t-f,.055,mat,y) for a in X[1:-1]]
    if rail_: bump(g,W,x-w/2+f,x+w/2-f,rail_-.03,rail_+.03,.05,mat,y)
    if door:
        for a,b in zip(X[:-1],X[1:]): bump(g,W,a+.02,b-.02,s+f,s+.24,.045,mat,y); bump(g,W,a+.02,b-.02,s+.92,s+1.0,.045,mat,y); bump(g,W,a+.02,a+.09,s+.2,t-f,.045,mat,y); bump(g,W,b-.09,b-.02,s+.2,t-f,.045,mat,y)
        m=X[len(X)//2]; [rod(g,(W@[m+e*.09,y-.12,s+.75,1])[:3],(W@[m+e*.09,y-.12,s+1.35,1])[:3],.014,'metal',5) for e in((-1,1) if len(X)>2 else (1,))]
def storey(g,W,x0,x1,z0,z1,win,mat,lite,y=0.,deep=.16):
    """one storey of a wall with its windows. win: [(x0, x1, sill, top, cuts)] or a dict for more"""
    O=[]; X=[]
    for v in win: v=v if isinstance(v,dict) else dict(zip(('a','b','s','t','c'),v)); o=hole((v['a']+v['b'])/2,v['s'],v['b']-v['a'],v['t']); O.append(o); X.append((o,v))
    wall(g,W,x0,x1,z0,z1,O,mat,deep,y); [light(g,W,o,v.get('c',(1,)),y+deep,lite,door=v.get('door',False),pane=v.get('pane','curtainglass' if v['s']>3 else 'glass')) for o,v in X]
def belt(g,W,x0,x1,z=4.62,h=.26,p=.09,y=0.): bump(g,W,x0,x1,z,z+h,p,G,y)
def lamp(S,W,x,z): S.put('lantern',[W@T((x,0,z))])
def column(g,x,y,z0,z1,r=.2,lite=False,base=G):
    if base: block(g,x-r*1.35,x+r*1.35,y-r*1.35,y+r*1.35,z0,z0+.12,base,base)
    lathe(g,[(r,z0+.1),(r,z1)],8 if lite else 12,I[W_],c=(x,y,0),cap=False)
def shrub(g,c,r,lite,R,mat='leaf2',k=.86):
    """clipped round bush"""
    from works import ball
    c=np.asarray(c,float); ball(g,c,r*.93,'pineblade',(1,1,k),8 if lite else 12)
    for _ in range(0 if lite else int(520*(r/.45)**2)): n=R.normal(size=3); n/=np.linalg.norm(n); n[2]=abs(n[2])*1.1-.25; tuft(g,c+n*r*.95*[1,1,k],.085,mat,R)
def planter(g,x0,x1,y0,y1,top,lite,R,rows=1,size=(.42,.56),seed_mix=.2,foot=.0):
    """bed behind a low ledger wall on a granite footing, with a granite coping and round shrubs"""
    block(g,x0-.03,x1+.03,y0-.03,y1,LAWN-.3,foot,G,G); block(g,x0,x1,y0,y1,foot,top-.10,L,G); block(g,x0-.05,x1+.05,y0-.05,y0+.26,top-.10,top,G,G); [block(g,a-.05,a+.05,y0,y1,top-.10,top,G,G) for a in(x0,x1)]; box(g,((x0+x1)/2,(y0+y1)/2+.12,top-.06),(x1-x0-.1,y1-y0-.3,.06),0,I['duff'])
    x=x0+.45
    while x<x1-.3: r=R.uniform(*size); shrub(g,(x,y0+.60+R.uniform(-.06,.10),top+r*.66),r,lite,R,'azaleasprig' if R.random()<seed_mix else 'boxsprig'); x+=r*R.uniform(1.45,1.8)
def arch_door(S,g,W,x,lite):
    """garden door in a round arch: a white ring on two short lintel ends and three rows of radial stones stepping back to a fanlight"""
    zs=2.6; R=[1.56,1.32,1.08,.84]; wall_=hole(x,0,2*R[0],zs+R[0],R[0])
    for i in range(3):
        y=.07+.10*i; a,b=R[i],R[i+1]; n=5 if lite else 24; A=np.radians(np.linspace(-90,90,n+1)); at=lambda r,t,y_:(x+np.sin(t)*r,y_,zs+np.cos(t)*r)
        for u,v in zip(A[:-1],A[1:]):
            rm=(a+b)/2; o=i*2.7+.13; V=np.array([at(b,u,y),at(b,v,y),at(a,v,y),at(a,u,y)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0+o,(u+2)*rm),(0+o,(v+2)*rm),(a-b+o,(v+2)*rm),(a-b+o,(u+2)*rm)]],I[L],.5); V=np.array([at(b,u,y+.10),at(b,v,y+.10),at(b,v,y),at(b,u,y)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(o,(u+2)*b),(o,(v+2)*b),(o+.1,(v+2)*b),(o+.1,(u+2)*b)]],I[L],.5)
        for e in(-1,1): p=sorted((x+e*a,x+e*b)); poly(g,W,[(p[0],0),(p[1],0),(p[1],zs),(p[0],zs)],y,L); q=x+e*b; quad(g,W,*([(q,y,0),(q,y+.10,0),(q,y+.10,zs),(q,y,zs)] if e<0 else [(q,y+.10,0),(q,y,0),(q,y,zs),(q,y+.10,zs)]),L)
    y=.39; r=R[3]; o=hole(x,0,2*r,zs+r,r); q=shape(o); poly(g,W,[(x-r,0),(x+r,0),(x+r,2.13),(x-r,2.13)],y,'ocherbrick' if 0 else 'glass'); f=hole(x,2.13,2*r,zs+r,r); poly(g,W,shape(f),y,'glass'); band(g,W@T((0,-.05,0)),shape(f),grown(f,-.06),y,F)
    for a in(0,-52,52): t=np.radians(a); line(g,W,(x,zs-.40),(x+np.sin(t)*r*.98,zs-.40+np.cos(t)*(r+.36)*(1. if a==0 else .93)),.04,y-.03,F)
    line(g,W,(x-r,zs+.02),(x+r,zs+.02),.04,y-.035,F)
    for e in(-1,1): line(g,W,(x+e*r*.5,2.13),(x+e*r*.5,zs+.0),.035,y-.03,F)
    ring(g,W,x,zs,r*.42,r*.42+.035,-90,90,1,[F],.03,y,False); light(g,W,hole(x,0,2*r,2.16),(1,1),y,lite,pane='glass',door=True)
    ring(g,W,x,zs,1.56,1.74,-90,90,1 if lite else 6,[W_],.07); lamp(S,W,x-1.66,2.12); lamp(S,W,x+1.66,2.12); return wall_
def stair(S,g,lite):
    """stainless stair from the lawn to the balcony: two box strings with a landing on four legs, and a bridge back over the low roof"""
    M_='metal'; y0,y1=-15.0,-13.65; K=[(-14.6,-.28),(-12.75,.92),(-9.4,1.98),(-5.0,3.02),(-3.45,3.02)]
    for y in(y0,y1):
        for (a,p),(b,q) in zip(K[:-1],K[1:]):
            e=np.array([b-a,0,q-p]); l=np.linalg.norm(e); x=e/l; z=np.array([-x[2],0,x[0]]); box(g,(0,0,0),(l+.04,.055,.27),0,I[M_],T=frame(((a+b)/2,y,(p+q)/2-.02),x,(0,1,0),z))
            for h,r in((.92,.030),(.74,.016),(.16,.016)): rod(g,(a,y,p+h),(b,y,q+h),r,M_,6)
            n=max(1,int(round((b-a)/1.15)))
            for i in range(n+1):
                u=i/n; X=a+(b-a)*u; Z=p+(q-p)*u; rod(g,(X,y,Z),(X,y,Z+.92),.022,M_,6); i<n and not lite and rod(g,(X+.10,y,Z+.12),(X+.10,y,Z+.75),.011,M_,4)
    n=17
    for (a,p),(b,q),m in zip(K[:-1],K[1:],(7,8,11,1)):
        for i in range(m): X=a+(b-a)*(i+.5)/m; Z=p+(q-p)*(i+.5)/m; box(g,(X,(y0+y1)/2,Z+.02),((b-a)/m*(1.02 if m==1 else .92),y1-y0,.035),0,I['stepgrate'])
    for y in(y0,y1): c=[(-14.6-.62*np.sin(t),y,.02+.31+.31*np.cos(t)) for t in np.linspace(0,np.pi,7)]; [rod(g,a,b,.030,M_,6) for a,b in zip(c[:-1],c[1:])]
    for x in(-4.85,-3.55):
        for y in(y0+.05,y1-.05): rod(g,(x,y,LAWN-.2),(x,y,2.9),.055,M_,8)
        if not lite: [rod(g,(x,y0+.05,z),(x,y1-.05,z),.025,M_,5) for z in(1.75,2.05,2.3)]
    [rod(g,(-4.85,y,z),(-3.55,y,z),.025,M_,5) for y in(y0+.05,y1-.05) for z in(1.75,2.05,2.3)]; rod(g,(-10.2,y0+.1,LAWN-.2),(-10.2,y0+.1,1.6),.04,M_,6); rod(g,(-10.2,y1-.1,LAWN-.2),(-10.2,y1-.1,1.6),.04,M_,6)
    a,b=np.array([-4.2,y1,3.02]),np.array([-4.2,-7.75,3.80])
    for s in(-.72,.72):
        for h,r in((-.08,.05),(.92,.030),(.74,.016),(.16,.016)): rod(g,a+[s,0,h],b+[s,0,h],r,M_,6)
        for u in np.linspace(0,1,6): p=a+(b-a)*u+[s,0,0]; rod(g,p,p+[0,0,.92],.022,M_,6)
    d=b-a; l=np.linalg.norm(d); y=d/l; box(g,(0,0,0),(1.40,l,.05),0,I['stepgrate'],T=frame((a+b)/2,(1,0,0),y,np.cross((1,0,0),y))); quad(g,E_,(-3.45,y0,2.98),(-3.45,y1,2.98),(-3.45,y1,3.05),(-3.45,y0,3.05),M_)
    for h,r in((.92,.030),(.74,.016),(.16,.016)): rod(g,(-3.45,y0,3.02+h),(-3.45,y1,3.02+h),r,M_,6)
def fountain_(S,g,lite,c=(-.6,-17.2),r=4.75):
    """round basin walled in ledger stone, a stepped white cone in the middle and a tall jet"""
    R=np.random.default_rng(5); x,y=c; n=20 if lite else 56; A=np.linspace(0,2*np.pi,n+1); at=lambda q,a,z:(x+np.cos(a)*q,y+np.sin(a)*q,z)
    for a,b in zip(A[:-1],A[1:]):
        def f(p,za,q,zb,mat,u=1.): V=[at(p,a,za),at(p,b,za),at(q,b,zb),at(q,a,zb)]; l=np.hypot(q-p,zb-za); g.add(np.array(V),[[0,1,2,3]],[[(a*r,za),(b*r,za),(b*r,za+l),(a*r,za+l)]],I[mat],.5)
        f(r,LAWN-.3,r,.46,L); f(r+.10,.46,r+.10,.60,G); f(r+.10,.60,r-.34,.60,G); f(r-.34,.60,r-.34,.20,G); f(r+.0,.46,r+.10,.46,G) if not lite else None
    poly(g,frame((x,y,.42),(1,0,0),(0,0,-1),(0,1,0)),np.c_[np.cos(A[:-1]),np.sin(A[:-1])]*(r-.3),0,'poolwater')
    lathe(g,[v for i in range(6) for v in((2.35-.36*i,.36+.11*i),(2.35-.36*i,.47+.11*i))]+[(0,1.02)],16 if lite else 24,I['marble'],c=(x,y,0),smooth=False)
    for a,b,h in((0,0,3.12),(.13,.05,2.65),(-.12,.08,2.75),(.02,-.14,2.45),(-.07,-.09,2.2)): lathe(g,[(.03,.95),(.055,1.5),(.06,2.0),(.035,h-.3),(0,h)],4 if lite else 6,I['foam'],c=(x+a,y+b,0),cap=False)
    for i in range(0 if lite else 1500):
        t=R.random()**.75; z=1.02+2.05*t; q=abs(R.normal())*(.25-.14*t)+.02; a=R.uniform(0,6.28); w=R.uniform(.006,.020); l=R.uniform(.05,.20)*(1.1-.5*t); p=np.array([x+np.cos(a)*q,y+np.sin(a)*q,z]); V=p+np.array([(w,0,0),(-w*.5,w*.87,0),(-w*.5,-w*.87,0),(np.cos(a)*l*.12,np.sin(a)*l*.12,-l),(0,0,l*.6)]); g.add(V,[[1,0,3],[2,1,3],[0,2,3],[0,1,4],[1,2,4],[2,0,4]],None,I['foam'],float(R.random()),True)
def hedge(g,line_,w,h,lite,R,mat='azaleasprig',z=LAWN):
    """clipped hedge along a line: a solid heart under a skin of leaves"""
    P=np.array(line_,float); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; sec=[(-w/2,0),(-w/2,h*.82),(-w*.34,h*.97),(w*.34,h*.97),(w/2,h*.82),(w/2,0)]
    grid(g,np.stack([np.c_[P+n*o*.95,np.full(len(P),z+q*.96)] for o,q in sec],1),I['duff'],flip=False); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for _ in range(int(l[-1]*(w+2*h)*(26 if lite else 150))):
        u=R.uniform(0,l[-1]); p=np.array([np.interp(u,l,P[:,0]),np.interp(u,l,P[:,1])]); m=np.array([np.interp(u,l,n[:,0]),np.interp(u,l,n[:,1])]); q=R.uniform(0,w+2*h); o,k=(-w/2,q) if q<h else (q-h-w/2,h) if q<h+w else (w/2,q-h-w); tuft(g,(*(p+m*o),z+k+R.normal()*.02),.20 if lite else .105,mat,R)
def villa_main(lite=False):
    S=H.Scene(); g=S.g('b'); r_=S.g('roof'); lib(S); R=np.random.default_rng(11); up=4.88; sf=6.86
    # west block, garden side
    x0,x1,yf=-23.06,-6.64,-12.0; W=S_(yf); a=arch_door(S,g,W,-14.81,lite)
    pic=[(-21.70,-17.04),(-12.58,-7.9)]; O=[hole((p+q)/2,.35,q-p,2.24) for p,q in pic]; wall(g,W,x0,x1,LAWN-.3,4.64,[O[0],a,O[1]],L,.36); [light(g,W,o,(1,),.30,lite) for o in O]; [bump(g,W,p,q,2.24,2.51,.07,W_) for p,q in((-22.08,-16.36),(-13.26,x1))]
    U=[(-21.71,-20.74,(1,)),(-20.18,-19.20,(1,)),(-18.64,-17.11,(1,1)),(-16.47,-13.15,(1.15,.95,.95,1.15)),(-12.56,-10.98,(1,1)),(-10.42,-9.39,(1,)),(-8.85,-6.75,(1,))]; belt(g,W,x0-.09,x1+.05); storey(g,W,x0,x1,up,sf,[(p,q,4.92,6.29,c) for p,q,c in U],W_,lite,.12)
    for x in(-18.95+.02,-16.80,-12.86,-10.70,-9.12): bump(g,W,x-.14,x+.14,up,sf,.10,W_,.12)
    for x in(-16.79,-12.87): bump(g,W,x-.055,x+.055,.0,4.62,.10,'roofbrown')
    # chamfered corner, its round column, east and west sides
    q0,q1=np.array([x1,yf]),np.array([-5.2,-10.3]); d=q1-q0; l=np.linalg.norm(d); d/=l; C_=frame_y(tuple(q0),(d[1],-d[0])); wall(g,C_,0,l,LAWN-.3,4.64,(),L); belt(g,C_,-.05,l+.05); storey(g,C_,0,l,up,sf,[(.08,l-.10,4.92,6.29,(1,1))],W_,lite,.12)
    W=O_(-5.2); storey(g,W,-10.3,8.5,LAWN-.3,4.64,[(-9.6,-8.2,.35,2.24,(1,1))],L,lite); belt(g,W,-10.35,-6.4); storey(g,W,-10.3,-6.4,up,sf,[(-9.9,-7.0,4.92,6.29,(1,1,1))],W_,lite,.12); column(g,-5.09,-11.68,LAWN+.1,sf,.27,lite); column(g,-24.6,-11.6,LAWN+.1,sf,.27,lite)
    W=V_(x0); low=[(a,a+1.05,.35,2.24,(1,)) for a in(-7.6,-6.3,-3.4,-2.1,.6,1.9,4.6,5.9,8.2,9.6)]; storey(g,W,-8.5,12.0,LAWN-.3,4.64,low,L,lite); bump(g,W,-8.5,12.0,2.24,2.51,.07,W_); belt(g,W,-8.5,12.05); storey(g,W,-8.5,12.0,up,sf,[(-7.4,-5.9,4.92,6.29,(1,1)),(-4.2,-3.2,4.92,6.29,(1,)),(-1.6,1.4,4.92,6.29,(1,1,1)),(3.0,4.0,4.92,6.29,(1,)),(6.2,7.7,4.92,6.29,(1,1)),(9.0,10.9,4.92,6.29,(1,1))],W_,lite,.12); lamp(S,W,7.3,2.75); lamp(S,W,-.7,2.75)
    # recess between the blocks: glazed hall on the ground, gallery and balcony over it
    W=S_(-6.5); storey(g,W,-5.2,1.0,3.7,6.76,[dict(a=-4.7,b=-3.25,s=3.86,t=6.05,c=(1,1),door=True),(-2.8,.8,3.98,5.95,(1,1))],W_,lite); lamp(S,W,-3.02,5.35); W=S_(-7.6); storey(g,W,-5.2,1.0,LAWN,2.8,[dict(a=-4.75,b=-3.05,s=.05,t=2.2,c=(1,1),door=True),(-2.75,.35,.08,2.2,(1,1.4))],L,lite)
    box(g,(-2.15,-7.1,3.78),(6.1,1.5,.12),0,I['stone'])
    for h,r in((.92,.030),(.74,.016),(.16,.016)): rod(g,(-3.4,-7.78,3.84+h),(.92,-7.78,3.84+h),r,'metal',6)
    [rod(g,(x,-7.78,3.84),(x,-7.78,4.76),.022,'metal',6) for x in np.linspace(-3.4,.92,5 if lite else 6)]
    # tower
    a,b,c,e=.94,3.20,-10.30,-5.60; block(g,a,b,c,e,LAWN-.3,11.02,L); block(g,a-.07,b+.07,c-.07,e+.07,11.02,11.14,G,G); belt(g,S_(c),a-.09,b); belt(g,V_(a),5.6,10.39); W=O_(b); bump(g,W,-8.6,-7.5,9.55,10.35,.03,F); poly(g,W,[(-8.53,9.62),(-7.57,9.62),(-7.57,10.28),(-8.53,10.28)],-.034,'glass')
    if not lite: [rod(g,(a-.18,y,7.5),(a-.18,y,11.3),.02,F,5) for y in(-7.6,-7.2)]; [rod(g,(a-.18,-7.6,z),(a-.18,-7.2,z),.013,F,4) for z in np.arange(7.7,11.2,.32)]; [rod(g,(x,y,11.14),(x,y,11.32),.012,'blackmetal',4) for x in(a+.1,2.07,b-.1) for y in(c+.1,e-.1)]
    # east block, garden side
    x0,x1,yf=3.2,15.2,-10.3; W=S_(yf); storey(g,W,.94,11.5,LAWN-.3,2.9,[(4.18,4.99,.28,2.22,(1,)),(5.51,9.24,.28,2.22,(1,1.1,1.1,1)),(9.75,10.58,.28,2.22,(1,))],L,lite); storey(g,W,x0,x1,2.8,4.64,[],L,lite); belt(g,W,x0,x1+.09)
    lod=hole(13.12,up+.02,2.5,6.27); wall(g,W,x0,11.0,up,sf,[hole(5.46,4.92,2.48,6.27),hole(9.285,4.92,2.41,6.27)],W_,.16,.12); [light(g,W,hole(x,4.92,w,6.27),(1,1.5,1),.28,lite,pane='curtainglass') for x,w in((5.46,2.48),(9.285,2.41))]; wall(g,W,11.0,x1,up,sf,[lod],W_,.24,.12)
    W2=O_(x1); wall(g,W2,-10.3+.12,-7.7,up,sf,[hole(-8.95,up+.02,1.7,6.27)],W_,.24,.12); belt(g,W2,-10.39,-7.6); wall(g,W2,-10.3,-7.7,2.8,4.64,(),L)
    b=S_(-7.72); poly(g,b,[(11.4,up),(15.0,up),(15.0,sf),(11.4,sf)],0,W_); light(g,b,hole(13.3,4.95,2.6,6.2),(1,1,1),-.02,lite); quad(g,O_(11.5),(-10.2,0,up),(-7.7,0,up),(-7.7,0,sf),(-10.2,0,sf),W_); box(g,(13.2,-8.95,6.50),(3.8,2.5,.05),0,I['pine']); box(g,(13.2,-8.95,up-.02),(3.8,2.5,.05),0,I['stone'])
    for x in(1.5,2.2): bump(g,S_(-10.3),x-.05,x+.05,0,2.7,.10,'roofbrown')
    lamp(S,S_(-10.3),.0+1.15,2.05); xs=22.9; yf=-7.7; W=S_(yf); wall(g,W,x1,xs,3.6,4.64,(),L); belt(g,W,x1,xs+.09); storey(g,W,x1,xs,up,sf-.04,[(16.95,18.95,4.92,6.24,(1,1.3)),(19.55,21.75,4.92,6.24,(1,1.7,1))],W_,lite,.12); bump(g,W,22.45,22.58,up,sf,.10,W_)
    # east side with its terrace
    W=O_(xs); storey(g,W,yf,8.5,up-.7,sf-.04,[dict(a=-6.6,b=-5.0,s=4.24,t=6.3,c=(1,1),door=True),(-3.2,-.4,4.92,6.24,(1,1,1)),(1.4,3.4,4.92,6.24,(1,1)),(5.4,7.0,4.92,6.24,(1,1))],W_,lite); lamp(S,W,-4.4,5.7); box(g,(24.55,-1.5,4.10),(3.3,12.3,.14),0,I['stone'])
    for w_,a,b in((S_(-7.7),xs,26.2),(O_(26.2),-7.7,4.6),(N_(4.6),-26.2,-xs)): wall(g,w_,a,b,3.6,4.50,(),L); bump(g,w_,a-.05,b+.05,4.50,4.62,.06,G,cap=True); quad(g,w_,(a,.22,4.62),(a,.0,4.62),(b,.0,4.62),(b,.22,4.62),G); quad(g,w_,(b,.22,4.1),(a,.22,4.1),(a,.22,4.62),(b,.22,4.62),W_)
    # arcade under the low roof
    W=S_(-7.0); storey(g,W,11.5,30.3,-.1,2.72,[(13.7,14.9,.75,2.25,(1,1)),(16.2,18.7,.75,2.25,(1,1.2,1)),dict(a=19.95,b=20.95,s=.05,t=2.25,c=(1,),door=True),(21.0,22.4,.75,2.25,(1,1)),(23.75,26.25,.55,2.25,(1,1.3)),(27.5,29.7,.55,2.25,(1,1))],W_,lite); wall(g,O_(11.5),-10.3,-7.0,-.1,2.8,(),L); cx=[15.1,18.8,22.45,26.2,29.7]
    box(g,((11.5+31.0)/2,-8.9,2.70),(19.6,3.9,.04),0,I['timber']); W=S_(-10.17); bump(g,W,11.5,30.05,2.42,2.86,.0,W_) if 0 else H.ashlar(g,E_,11.5,30.1,-10.2,-9.8,2.45,2.86,W_,W_); block(g,11.5,30.6,-10.6,-6.9,-.28,.0,L,G); block(g,11.46,30.64,-10.64,-6.9,LAWN-.3,-.28,G,G); H.ashlar(g,E_,29.5,29.9,-9.8,6.0,2.45,2.86,W_,W_)
    for x in cx: column(g,x,-10.0,0,2.46,.2,lite); lamp(S,S_(-10.2),x,2.12)
    for y in(-6.2,-2.4,1.4,5.0): column(g,29.7,y,0,2.46,.2,lite); lamp(S,O_(29.9),y,2.12)
    for a,b in((11.9,14.75),(15.45,18.45),(19.15,20.0),(22.8,25.85),(26.55,29.35)): block(g,a,b,-10.3,-9.9,-.0,.52,L,G); block(g,a-.05,b+.05,-10.36,-9.84,.52,.64,G,G)
    W=O_(28.2); storey(g,W,-7.0,5.6,-.1,2.72,[(-5.6,-3.6,.75,2.25,(1,1)),(-1.9,-.8,.75,2.25,(1,)),(.8,2.9,.75,2.25,(1,1)),(3.6,4.6,.05,2.25,(1,))],W_,lite); block(g,22,30.6,-7,6.2,LAWN-.3,.0,G,G)
    # low terrace wall in a half round before the arcade
    A=np.linspace(np.pi,2*np.pi,9 if lite else 25); c=(20.9,-10.7); Q=lambda r,z:np.c_[c[0]+np.cos(A)*r,c[1]+np.sin(A)*r,np.full(len(A),z)]; u=(A-A[0])*3.4; uv=lambda a,b:np.stack([np.c_[u,np.full(len(A),a)],np.c_[u,np.full(len(A),b)]],1)
    for r,z0,z1,m in((3.4,LAWN-.3,.36,L),(3.47,.36,.48,G)): grid(g,np.stack([Q(r,z0),Q(r,z1)],1),I[m],uv=uv(z0,z1),smooth=False,flip=True)
    grid(g,np.stack([Q(3.47,.48),Q(3.02,.48)],1),I[G],uv=uv(0,.45),smooth=False,flip=True); grid(g,np.stack([Q(3.02,.48),Q(3.02,.0)],1),I[L],uv=uv(0,.48),smooth=False,flip=True); poly(g,frame((c[0],c[1],-.02),(1,0,0),(0,0,-1),(0,1,0)),np.c_[np.cos(A),np.sin(A)]*3.1,0,G)
    # entrance side
    W=N_(8.5); hi=[(-20.4,-17.4),(-15.2,-13.6),(-11.6,-9.2),(-6.6,-3.6),(4.2,6.6),(8.6,10.0),(12.2,15.4),(17.6,20.6)]; storey(g,W,-22.9,23.06,2.6,4.64,[],L,lite); belt(g,W,-22.9,23.1); storey(g,W,-22.9,23.06,up,sf,[(a,b,4.92,6.29,(1,)*max(1,round((b-a)/.95))) for a,b in hi],W_,lite,.12)
    W=N_(8.45); lo=[(-20.6,-18.8,.95,2.25,(1,1)),(-16.6,-15.6,.05,2.25,(1,)),(-13.0,-11.9,.05,2.25,(1,)),(-8.4,-7.4,.05,2.25,(1,)),dict(a=-1.6,b=2.8,s=.05,t=2.35,c=(1,1,1,1),door=True),(5.4,6.6,.95,2.25,(1,)),(9.0,11.6,.95,2.25,(1,1,1))]; storey(g,W,-28.2,14.0,-.1,2.72,lo,W_,lite); block(g,-14.6,30.4,8.4,11.1,LAWN-.3,.0,G,G)
    for x in(-12.6,-9.2,5.6,9.4,13.2,17.0,20.8): column(g,x,10.0,.62,2.46,.17,lite,None); lamp(S,N_(10.17),-x,2.12)
    H.ashlar(g,E_,-14.1,21.6,9.8,10.2,2.45,2.86,W_,W_); box(g,(3.6,9.6,2.70),(36.4,2.5,.04),0,I[W_])
    for a,b in((-14.0,-4.6),(4.3,21.4)): block(g,a,b,9.75,10.25,LAWN-.2,.52,L,G); block(g,a-.05,b+.05,9.69,10.31,.52,.64,G,G)
    # low wing at the north-west corner
    a,b,c,e=-24.2,-15.1,8.5,23.3; block(g,a,b,c,e,LAWN-.3,.95,L); block(g,a-.05,b+.05,c-.05,e+.05,.95,1.07,G,G)
    for w_,p,q,win in((V_(a),-e,-c,[(-21.6,-20.4),(-18.2,-15.8),(-13.4,-12.2),(-11.2,-10.0)]),(O_(b),c,e,[(12.4,13.6),(15.4,17.8),(19.6,20.8)]),(N_(e),-b,-a,[(16.4,18.0),(19.6,21.6)])): storey(g,w_,p,q,1.07,2.75,[(u,v,1.25,2.35,(1,)*max(1,round((v-u)/.9))) for u,v in win],W_,lite,.06)
    # chimneys
    for x,y,z in((-24.35,-8.9,8.9),(-24.1,21.3,6.2)): block(g,x-.72,x+.72,y-.62,y+.62,LAWN,z,L); block(g,x-.80,x+.80,y-.70,y+.70,z,z+.10,W_,W_); [block(g,x+s*.55-.1,x+s*.55+.1,y+t*.45-.1,y+t*.45+.1,z+.1,z+.42,W_,W_) for s in(-1,1) for t in(-1,1)]; block(g,x-.86,x+.86,y-.76,y+.76,z+.42,z+.56,W_,W_)
    # tiled roofs: the upper ones run into each other
    o=1.38; hipped(S,r_,-26.45,-3.25,-13.34,9.90,EAVE,SL,lite,3.6,peak=True)
    z=6.95; k=(9.27-z)/8.5; slope(S,r_,(-10.,-7.1),(6.,-7.1),z,k,[(0,8.5),(16.,8.5)],lite,rows=not lite,over=1.0); slope(S,r_,(6.,9.9),(-10.,9.9),z,k,[(0,8.5),(16.,8.5)],lite,over=1.4); crest(S,r_,(-9.,1.4,9.27),(9.,1.4,9.27),lite,bulb=False)
    hipped(S,r_,1.76,16.85,-11.70,9.90,EAVE,SL,lite,1.75,peak=True); hipped(S,r_,10.0,24.6,-9.12,9.90,EAVE-.04,SL,lite,1.95,peak=True)
    low=.30; z=2.98; f=.29
    slope(S,r_,(-5.2,-11.35),(31.3,-11.35),z,low,[(0,3.62),(6.14,3.62),(6.15,1.05),(20.4,1.05),(20.41,3.62),(31.4,3.62),(32.88,3.62),(36.5,0)],lite,fascia=f,over=1.3)
    slope(S,r_,(31.3,-11.35),(31.3,7.6),z,low,[(0,0),(5.05,5.05),(13.9,5.05),(18.95,0)],lite,fascia=f,over=1.9); slope(S,r_,(31.3,7.6),(21.9,7.6),z,low,[(0,0),(3.9,3.9),(9.4,3.9)],lite,fascia=f,over=1.6); crest(S,r_,(31.3,-11.35,z),(26.25,-6.3,z+low*5.05),lite); crest(S,r_,(31.3,7.6,z),(27.4,3.7,z+low*3.9),lite)
    slope(S,r_,(21.9,11.1),(-14.1,11.1),z,low,[(0,2.6),(36.0,2.6)],lite,fascia=f,over=1.0); hipped(S,r_,-25.5,-13.8,3.0,24.6,z,SL,lite,1.35)
    # porch for cars
    a,b,c,e=-4.5,3.6,10.6,21.0; zt=3.55; hipped(S,r_,a,b,c-3.5,e,zt+.1,SL,lite,.1,sides=(0,1,1,1)); H.ashlar(g,E_,a+.12,b-.12,c-1.,e-.12,zt-.55,zt-.06,W_,W_); box(g,((a+b)/2,(c+e)/2-.2,zt-.56),(b-a-1.2,e-c-.6,.04),0,I['pine'])
    for x in(a+.85,b-.85):
        for y in(e-1.1,e-5.6,c+.4): block(g,x-.36,x+.36,y-.36,y+.36,LAWN-.2,1.46,L); block(g,x-.42,x+.42,y-.42,y+.42,1.46,1.58,G,G); column(g,x,y,1.56,zt-.54,.19,lite)
    lite or [lathe(g,[(.06,zt-.60),(.06,zt-.575)],8,I['bloomw'],c=(x,y,0)) for x in np.linspace(a+1.8,b-1.8,4) for y in np.linspace(c+.8,e-1.4,5)]
    # steps, beds, stair and fountain
    for i in range(4): block(g,-17.9+.28*i,-11.8-.28*i,-14.15+.36*i,-11.9,LAWN-.2+.125*i,LAWN+.125*(i+1),G,G)
    block(g,-5.2,3.4,-12.4,-7.5,LAWN-.3,.0,G,G); [block(g,-5.0,3.3,-12.4-.36*(3-i),-12.3,LAWN-.2,LAWN+.125*(i+1),G,G) for i in range(3)]
    stair(S,g,lite); fountain_(S,g,lite)
    return S
def crazy(g,line_,w,lite,seed=4,size=.62,z=LAWN,bed='sand'):
    """path of irregular flat stones with narrow joints on a bed of sand"""
    from scipy.spatial import Voronoi
    from shapely.geometry import LineString,Polygon,Point
    R=np.random.default_rng(seed); A=LineString(line_).buffer(w/2,cap_style=2,join_style=1); x0,y0,x1,y1=A.bounds; L_=LineString(line_); P=[]; n=int(L_.length*(w+1.6)/(size*size)*1.05); cell={}
    for _ in range(n*14):
        d=R.uniform(-1,L_.length+1); p=np.array(L_.interpolate(np.clip(d,0,L_.length)).coords[0])+R.uniform(-1,1,2)*(w/2+.9); k=tuple((p//size).astype(int)); r=size*R.uniform(.62,1.)
        if any(np.hypot(*(p-q))<r for a in(-1,0,1) for b in(-1,0,1) for q in cell.get((k[0]+a,k[1]+b),())): continue
        P.append(p); cell.setdefault(k,[]).append(p)
    V=Voronoi(np.array(P)); r=A.buffer(.10); c=np.array(r.exterior.coords[:-1]); bed and poly(g,frame((0,0,z+.012),(1,0,0),(0,0,-1),(0,1,0)),c if area(c)>0 else c[::-1],0,bed)
    for i in range(len(P)):
        f=V.regions[V.point_region[i]]
        if -1 in f or not f: continue
        q=Polygon(V.vertices[f]).intersection(A).buffer(-.022)
        if q.is_empty or q.geom_type!='Polygon' or q.area<.02: continue
        k=.045; q=q.buffer(-k).buffer(k*.9,quad_segs=1).simplify(.02)
        if q.is_empty or q.geom_type!='Polygon' or q.area<.03: continue
        e=np.array(q.exterior.coords[:-1]); e=e if area(e)>0 else e[::-1]; h=z+.045+R.uniform(-.008,.010); m=len(e); s_=float(R.random()); mat=I['flagstone' if R.random()<.8 else 'oldgranite']; t,_=tri(e); up=[[int(a) for a in (x if np.cross(e[x[1]]-e[x[0]],e[x[2]]-e[x[0]])>0 else x[::-1])] for x in t]
        g.add(np.c_[e,np.full(m,h)],up,[[tuple(e[a]*.35) for a in x] for x in up],mat,s_)
        if not lite: g.add(np.r_[np.c_[e,np.full(m,h)],np.c_[e,np.full(m,z)]],[[a,m+a,m+(a+1)%m,(a+1)%m] for a in range(m)],None,mat,s_)
def stakes(S,g,line_,lite,every=2.6,h=.72,z=LAWN,off=0.):
    """brown posts with steel caps and a slack rope"""
    P=np.array(line_,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(1,int(round(d[-1]/every))); u=np.linspace(0,d[-1],n+1); at=lambda v:np.array([np.interp(v,d,P[:,0]),np.interp(v,d,P[:,1])]); X=[]
    for v in u: t=at(v+.1)-at(v-.1); t/=np.linalg.norm(t); X.append(at(v)+np.array([-t[1],t[0]])*off)
    S.put('stake',[T((*p,z)) for p in X])
    for a,b in zip(X[:-1],X[1:]):
        if np.hypot(*(b-a))>every*1.6: continue
        C=[np.r_[a+(b-a)*q,z+h-.13-.16*4*q*(1-q)] for q in((0,.5,1) if lite else (0,.17,.34,.5,.66,.83,1))]; [rod(g,p,q,.013,'canvas',3 if lite else 4) for p,q in zip(C[:-1],C[1:])]
def snow_lantern(g,x,y,z=LAWN,h=1.5):
    """stone lantern"""
    k=h/1.5; lathe(g,[(r*k,z+v*k) for r,v in((.34,0),(.34,.12),(.20,.18),(.13,.26),(.12,.66),(.24,.76),(.26,.84),(.17,.86),(.17,1.08),(.42,1.12),(.38,1.18),(.14,1.32),(.07,1.36),(.09,1.44),(0,1.52))],8,I['oldgranite'],c=(x,y,0),smooth=False)
WAYS=[[(59.7,24.1),(60.8,14.9),(60.5,2.9),(59.9,-.8),(57.5,-4.),(45.2,-15.4),(40.5,-19.2),(35.4,-20.),(30.4,-19.1),(26.8,-18.9),(22.9,-20.2),(1.,-35.7),(-13.6,-44.4),(-16.9,-43.5),(-24.3,-36.1),(-24.7,-29.5),(-26.4,-25.7),(-34.8,-20.7)],[(-47.8,-24.5),(-35.4,-21.8),(-34.8,-20.7),(-31.9,-15.6),(-31.6,-10.2),(-33.9,-2.1),(-39.7,19.2),(-39.3,26.1),(-36.8,29.1),(-29.5,30.),(-21.7,29.6),(-10.4,28.9)]]
def smooth(P,n=3):
    P=np.array(P,float)
    for _ in range(n): Q=np.empty((2*len(P)-2,2)); Q[0::2]=P[:-1]*.75+P[1:]*.25; Q[1::2]=P[:-1]*.25+P[1:]*.75; P=np.r_[P[:1],Q,P[-1:]]
    return P
def myrtle(S,g,c,lite,h=4.3,seed=9):
    """old crape myrtle: smooth pale stems that twist from one foot, forking to a wide open crown with leaves only at its ends"""
    R=np.random.default_rng(seed); tips=[]
    def grow(p,d,l,r,k):
        n=3; q=p
        for i in range(n):
            d=d+R.normal(size=3)*[.20,.20,.08]; d/=np.linalg.norm(d); e=q+d*l/n; rod(g,q,e,r*(1-.12*i),'oldbark',4 if lite or k>2 else 7); q=e
        if k==4 or (lite and k==3): tips.append(q); return
        for j in range(3 if k<3 else 2): a=R.uniform(0,6.283); s=.55+.12*k; grow(q,d*.75+np.array([np.cos(a)*s,np.sin(a)*s,.30]),l*R.uniform(.60,.78),r*.60,k+1)
    x,y=c
    for i in range(3): a=i*2.1+.5; grow(np.array([x+np.cos(a)*.16,y+np.sin(a)*.16,LAWN-.1]),np.array([np.cos(a)*.42,np.sin(a)*.42,.9]),h*.34,.105,0)
    for t in tips:
        for _ in range(3 if lite else 11): tuft(g,t+R.normal(size=3)*[.20,.20,.16],.17 if lite else .058,'leaf',R)
LOOP=[(18.9,34.4),(14.8,36.6),(11,37.4),(6.5,37.6),(.2,36.9),(-3.9,35.5),(-7.8,31.1),(-9,28.9),(-8.8,23.3),(-7.5,20.7),(-3.9,19.3),(4.1,19),(10.4,21.4),(13.6,24),(15.8,26.7),(17.7,30.9)]
def cone(g,x,y,h,r,lite,R,z=LAWN):
    """conifer clipped to a cone"""
    from presidents import needles
    lathe(g,[(r*.86,z+.12),(r*.80,z+.4),(r*.40,z+h*.6),(.04,z+h*.96)],7 if lite else 14,I['pineblade'],c=(x,y,0))
    for _ in range(40 if lite else 760): k=1-np.sqrt(1-R.random()*.98); a=R.uniform(0,6.283); w=r*(1-k)**.85; needles(g,(x+np.cos(a)*w,y+np.sin(a)*w,z+.15+k*(h-.2)),(np.cos(a)*.7,np.sin(a)*.7,.2),.34 if lite else .12,1,R,(.03,.03,.03))
def bench(g,x,y,t,z=LAWN):
    W=T((x,y,z),rz=t); [box(g,(0,o,.44),(1.7,.11,.05),0,I['decking'],T=W) for o in(-.18,-.06,.06,.18)]; [box(g,(s*.62,0,.21),(.09,.42,.42),0,I['decking'],T=W) for s in(-1,1)]
def court(S,g,lite,R):
    """paved ring before the porch round a mound with old red pines, a broad table pine and clipped cones by the wall"""
    from shapely.geometry import Polygon
    from presidents import dishpine
    P=smooth(LOOP+LOOP[:1],3)[:-1]; A=Polygon(P).buffer(2.3); B=Polygon(P).buffer(-4.2).buffer(1.9); W=frame((0,0,LAWN),(1,0,0),(0,0,-1),(0,1,0)); c=lambda q,s=1:(lambda e:e if area(e)*s>0 else e[::-1])(np.array(q.exterior.coords[:-1]))
    o,i=c(A.simplify(.06)),c(B.simplify(.06)); t,_=tri(o,[i]); V=np.r_[o,i]; g.add(np.c_[V,np.full(len(V),LAWN+.05)],[[int(a) for a in (f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])>0 else f[::-1])] for f in t],[[tuple(V[a]) for a in (f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])>0 else f[::-1])] for f in t],I['blockpaver'],.5)
    for q in(o,i): m=len(q); [rod(g,(*q[a],LAWN+.03),(*q[(a+1)%m],LAWN+.03),.09,'granite',4) for a in range(m)]
    m0=np.array(B.centroid.coords[0]); k=[1.,.93,.72,.42,.12]; h=[.0,.16,.42,.60,.66]; n=len(i); G_=np.stack([np.c_[m0+(i-m0)*a,np.full(n,LAWN+b)] for a,b in zip(k,h)],1); G_=np.r_[G_,G_[:1]]; grid(g,G_,I['lawn'],smooth=True,flip=area(i)>0)
    for _ in range(500 if lite else 5200):
        a=R.uniform(0,6.283); s=np.sqrt(R.random())*.96; e=m0+np.array([np.cos(a),np.sin(a)])*s*7.2
        if B.contains(__import__('shapely').Point(e)): tuft(g,(*e,LAWN+float(np.interp(1-s,[0,.07,.28,.58,.88],h))+.05),.20 if lite else .085,'sprig',R)
    dishpine(g,-15.6,25.,LAWN,3.2,4.6,lite,R)
    for x,y,h_,r_ in((-6.6,16.2,3.3,1.05),(8.4,16.3,3.1,1.0),(12.8,15.6,3.5,1.1),(-12.2,16.2,3.0,1.)): cone(g,x,y,h_,r_,lite,R)
    for a in(.6,1.5,2.5,3.5,5.6): e=m0+np.array([np.cos(a)*1.0,np.sin(a)*1.0])*6.; q=np.array(B.exterior.interpolate(B.exterior.project(__import__('shapely').Point(e))).coords[0]); d=(m0-q)/np.linalg.norm(m0-q); bench(g,*(q-d*.75),np.arctan2(d[1],d[0])+np.pi/2,LAWN+.05)
    for x0,y0,a in((20.6,20.4,.5),(-13.4,34.,1.)):
        for j in range(16 if lite else 46): b=R.uniform(0,6.283); s=np.sqrt(R.random()); w=R.uniform(.34,.60); S.put('azalea' if j%4 else 'azalea2',[T((x0+np.cos(a)*np.cos(b)*s*3.4-np.sin(a)*np.sin(b)*s*1.3,y0+np.sin(a)*np.cos(b)*s*3.4+np.cos(a)*np.sin(b)*s*1.3,LAWN-.03),rz=b)@np.diag([w,w,w*1.25,1.])])
def beds(lite,porch=False):
    """what is planted along the front, or round the porch: files of their own beside the villa"""
    from presidents import bushes
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(7)
    if porch: bushes(S,lite,R); court(S,g,lite,R); return S
    planter(g,-22.6,-16.75,-13.1,-12.02,.27,lite,R); planter(g,-12.9,-6.9,-13.1,-12.02,.27,lite,R); planter(g,3.5,11.4,-11.95,-10.32,.30,lite,R,size=(.38,.58),seed_mix=.3); planter(g,-24.3,-23.10,-6.,2.,.27,lite,R)
    A=np.radians(np.linspace(196,338,12 if lite else 30)); hedge(g,np.c_[-.6+np.cos(A)*5.75,-17.2+np.sin(A)*5.75],1.15,.72,lite,R); hedge(g,[(-8.9,-15.2),(-7.6,-15.35),(-6.3,-15.6),(-5.6,-16.4)],1.5,.85,lite,R); return S
def garden(lite=False):
    """paths round the lawn: irregular paving between roped posts, stepping stones to the arcade and lanterns"""
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(12); a=M(); lathe(a,[(.058,-.25),(.058,.70)],6 if lite else 9,I['bogwood']); lathe(a,[(.064,.66),(.064,.72),(.045,.735),(0,.74)],6 if lite else 9,I['metal']); S.lib['stake']=('works',a)
    for i,w in enumerate(WAYS):
        p=smooth(w,2); crazy(g,p,2.3,lite,4+i); [stakes(S,g,p,lite,off=s*1.65) for s in(-1,1)]
    q=smooth([(3.,-13.2),(9.,-13.6),(15.,-15.2),(21.,-17.2),(25.5,-18.)],2); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    crazy(g,q,1.25,lite,21,.56,LAWN,None); myrtle(S,g,(-7.2,-16.7),lite)
    for _ in range(260 if lite else 2600): a=R.uniform(0,6.283); s=np.sqrt(R.random())*2.7; tuft(g,(-23.6+np.cos(a)*s,-16.3+np.sin(a)*s*.85,LAWN+.07+.05*R.random()),.17 if lite else .075,'sprig',R)   # ground cover round the quince
    [snow_lantern(g,x,y) for x,y in((-37.4,9.5),(-40.6,24.0),(-29.6,-6.0))]; return S
def garden_(): return garden(True),garden(),[]
def beds_(porch=False): return beds(True,porch),beds(False,porch),[]
PARTS=lambda:[pt('dressedarch',-14.81,-12.1,4.33),pt('ledgerstone',-9.6,-12.05,3.5),pt('glazedtile',-13,-10.6,7.95),pt('stonetower',2.05,-10.35,9.2),pt('roundcolumns',18.8,-10.25,1.5),pt('portecochere',-.4,20.95,3.3,(0,1.,0)),pt('fountain',-.6,-17.6,2.6)]
def villa_(): return villa_main(True),villa_main(),PARTS()
MAKE={'cheongnam_villa':villa_,'cheongnam_garden':garden_,'cheongnam_beds':beds_}
