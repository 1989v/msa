"""Bamboo garden on a hill: sand paths cut into a wooded slope, the bank of dead leaves above them, the rope along the lower edge, the green gate at the head of wide plank steps, the two-storey pavilion that looks over the trees, the rough stone wall along the road and a glass dome.
Lines and outlines come from the map, looks and sizes from photographs with people in them.
x east, y north, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from cheongnam import rod
from namisum import Way
from bamboogrove import culms,clumps,leaves,_inside,_apart,pole,hangul
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
ease=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
# ------------------------------------------------------------------ ground
class Ground:
    """heights of the drawn terrain, read off the same triangles. net: [west, south, cell, rows from west to east of heights from south to north]; at: where the origin of the piece lies in the scene, so that neighbours share one pattern"""
    def __init__(s,net,at=(0,0)): s.x,s.y,s.c=net[:3]; s.Z=np.asarray(net[3],float); s.o=np.asarray(at,float)
    def __call__(s,x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float)); i=((x-s.x)/s.c).astype(int).clip(0,len(s.Z)-2); j=((y-s.y)/s.c).astype(int).clip(0,len(s.Z[0])-2); u,v=(x-s.x)/s.c-i,(y-s.y)/s.c-j; a,b,c,d=(s.Z[i+p,j+q] for p,q in((0,0),(1,0),(1,1),(0,1))); return np.where(u>=v,a+u*(b-a)+v*(c-b),a+u*(c-d)+v*(d-a))
    def wave(s,x,y,l=17.,k=0.):
        """slow noise between 0 and 1"""
        x,y=np.asarray(x,float)+s.o[0],np.asarray(y,float)+s.o[1]; return np.clip(.5+.5*sum(a*np.sin((x*np.cos(t)+y*np.sin(t))*6.283/(l*m)+p+k) for a,m,t,p in((.5,1.,.5,1.),(.4,.62,2.1,2.7),(.3,.41,3.9,.4))),0,1)
class Cut:
    """a path laid level across a slope: the hill is cut back on its upper side and falls away on the lower one"""
    def __init__(s,line,net,half,at=(0,0),avoid=()):
        s.w=Way(line); s.g=Ground(net,at); s.half=half; s.avoid=[(np.asarray(l,float),a) for l,a in avoid]; s.U=np.arange(0,s.w.L+1.,1.); V=np.linspace(-half-.3,half+.3,5); P=np.array([[s.w.at(u,v)[:2] for v in V] for u in s.U]); h=s.g(P[...,0],P[...,1]).max(1); from scipy.ndimage import gaussian_filter1d as gf; s.Z=np.maximum(gf(h,3.,mode='nearest'),h)+.05
        P=np.array([[s.w.at(u,v)[:2] for v in(-6.,6.)] for u in s.U]); z=s.g(P[...,0],P[...,1]); s.side=gf(z[:,1]-z[:,0],4.,mode='nearest'); q=s.w.q[:,:2]; s.q=q
    def uv(s,x,y):
        """metres along the path and to its left, for points near it"""
        x,y=np.asarray(x,float),np.asarray(y,float); p=np.stack([x.ravel(),y.ravel()],1)[:,None]; a,b=s.q[:-1],np.diff(s.q,axis=0); t=np.clip(((p-a)*b).sum(2)/np.maximum((b*b).sum(1),1e-9),0,1); d=p-(a+b*t[...,None]); r=np.linalg.norm(d,axis=2); i=r.argmin(1); k=np.arange(len(i)); u=s.w.l[i]+t[k,i]*np.linalg.norm(b[i],axis=1); c=b[i,0]*d[k,i,1]-b[i,1]*d[k,i,0]; return u.reshape(x.shape),(np.sign(c)*r[k,i]).reshape(x.shape)
    def level(s,u): return np.interp(u,s.U,s.Z)
    def high(s,u,v):
        """how much a side lies above the path: 1 on the upper side, 0 on the lower one"""
        return np.clip(.5+np.interp(u,s.U,s.side)*np.sign(v)*.55,0,1)
    def near(s,x,y):
        """0 on another path, 1 away from it"""
        k=np.ones(np.shape(x))
        for l,a in s.avoid: k=np.minimum(k,ease((_apart(l,np.ravel(x),np.ravel(y)).reshape(np.shape(x))-a)/3.))
        return k
    def top(s,x,y,uv=None):
        """height of the ground beside and on the path"""
        u,v=s.uv(x,y) if uv is None else uv; d=np.abs(v)-s.half; t=s.g(x,y)+.05; l=s.level(u); k=s.high(u,v); n=s.near(x,y); b=k*n*(.25+1.0*s.g.wave(x,y,19.))*ease(d/1.9)*(1-ease((d-5.)/6.)); m=ease(d/2.6); dip=-.10*(1-k)*ease(d/.5)*(1-m); return np.where(d<=0,np.maximum(l,np.where(n<1,t,-1e9)),np.maximum(l+(t-l)*m+b+dip,t))
def sprout(m,R,n=9,s=.30):
    """low leafy shoots on the open edge of the bank"""
    for i in range(n): a=R.random()*6.28; r=R.uniform(.05,.42); o=np.array([np.cos(a),np.sin(a),0]); c=o*r+[0,0,R.uniform(.04,.34)]; leaves(m,R,c,o*.7+[0,0,.8]+R.normal(size=3)*.3,s*R.uniform(.7,1.3),lo=.1)
def hilllane(line,net,u0,u1,half=1.9,deep=11.,at=(0,0),avoid=(),ring=None,lite=False,seed=5,k=(1.02,1.28),rope=True):
    """a stretch of path through the bamboo on a slope"""
    S=H.Scene(); g=S.g('b'); c=Cut(line,net,half,at,avoid); w=c.w; R=np.random.default_rng(seed); st=3.2 if lite else 1.05
    U=np.linspace(u0,u1,max(2,int((u1-u0)/st)+1)); V=np.linspace(-1,1,5 if lite else 9); P=[]; T_=[]
    for u in U:
        e=[half*(1+.10*np.sin((u+w.q[0,0]+at[0])*.31+i*2)+.07*np.sin((u+at[1])*.83+i)) for i in(0,1)]; q=np.array([w.at(u,v*(e[0] if v<0 else e[1])+0.) for v in V]); z=c.top(q[:,0],q[:,1],(np.full(len(V),u),np.zeros(len(V)))); q[:,2]=z+.045*(1-V**2)-.012*np.cos(V*7+u*.4)*(np.abs(V)<.9)-.06*(np.abs(V)>.99); P.append(q); T_.append([(u,v*half) for v in V])
    grid(g,np.array(P),I['grovepath'],np.array(T_),smooth=True,flip=True)
    o=np.array([-.25,.12,.5,1.,1.6,2.3,3.2]) if not lite else np.array([-.2,.6,1.8,3.2]); m=np.array([.20,.50,.85,1.2,1.5,1.6,1.6]) if not lite else np.array([.2,.9,1.5,1.6])
    for s in(1,-1):
        P=np.zeros((len(U),len(o),3)); T_=np.zeros((len(U),len(o),2))
        for i,u in enumerate(U):
            q=np.array([w.at(u,s*(half+a))[:2] for a in o]); z=c.top(q[:,0],q[:,1]); f=c.near(q[:,0],q[:,1]); P[i,:,:2]=q; P[i,:,2]=z+(.0 if lite else 1.)*R.normal(size=len(o))*.018*(o>.2)-.03*(o<0); T_[i,:,1]=m*f+.12*(1-f)
        grid(g,P,I['bamboolitter'],T_,smooth=True,flip=s>0)
    e=2.4 if lite else 1.25; q=np.array([w.at(u)[:2] for u in np.linspace(u0,u1,40)]); x0,y0=q.min(0)-deep-2; x1,y1=q.max(0)+deep+2; X,Y=np.meshgrid(np.arange(x0,x1+e,e),np.arange(y0,y1+e,e)); Ua,Va=c.uv(X,Y); D=np.abs(Va)-half; Z=c.top(X,Y,(Ua,Va)); F=c.near(X,Y); ok=(D>2.2)&(D<deep+2.)&(Ua>=u0-e*.6)&(Ua<=u1+e*.6)
    if ring is not None: ok&=_inside(ring,X.ravel(),Y.ravel()).reshape(X.shape)>-.5
    Z=Z-.10*(D<3.0); n_=X.shape[1]; idx=np.arange(X.size).reshape(X.shape); f=[[idx[i,j],idx[i,j+1],idx[i+1,j+1],idx[i+1,j]] for i in range(X.shape[0]-1) for j in range(n_-1) if ok[i,j]&ok[i,j+1]&ok[i+1,j+1]&ok[i+1,j]]
    if f: used=np.unique(f); re=np.full(X.size,-1); re[used]=np.arange(len(used)); uv_=1.6*F.ravel()+.12*(1-F.ravel()); g.add(np.c_[X.ravel(),Y.ravel(),Z.ravel()][used],[[int(re[a]) for a in t] for t in f],[[(0.,float(uv_[a])) for a in t] for t in f],I['bamboolitter'],.5,smooth=True)
    (clumps if lite else culms)(S); sp=2.6 if lite else .76; Q=[]
    for s in(1,-1):
        for v in np.arange(half+(1.7 if lite else .5),deep+half,sp):
            for u in np.arange(u0+sp*.5,u1,sp): Q.append((u+R.uniform(-.46,.46)*sp,s*(v+R.uniform(-.42,.42)*sp)))
    Q=np.array(Q); C=np.array([w.at(*q)[:2] for q in Q]); u_,v_=c.uv(C[:,0],C[:,1]); d=np.abs(v_)-half; hi=c.high(u_,v_); keep=d>(1.3 if lite else .28+hi*(.5+1.3*c.g.wave(C[:,0],C[:,1],11.,2.)))
    if not lite: keep&=R.random(len(Q))<np.interp(d,[0,1.5,deep],[.92,.86,.66])
    if ring is not None: keep&=_inside(ring,C[:,0],C[:,1])>(.9 if lite else .3)
    for l,a in c.avoid: keep&=_apart(l,C[:,0],C[:,1])>a+(1.3 if lite else .4)
    C,u_,v_,d,hi=C[keep],u_[keep],v_[keep],d[keep],hi[keep]; z=c.top(C[:,0],C[:,1],(u_,v_)); lean=c.g.wave(C[:,0],C[:,1],13.,5.)
    for p,u,v,e_,h_,z_,l_ in zip(C,u_,v_,d,hi,z,lean):
        s=R.uniform(*k); o=w.at(u,0)[:2]-p; a=np.arctan2(o[1],o[0]); i=int(np.clip(l_*6.6+R.normal()*1.2,0,7)); a+=R.normal()*.4 if i>5 else R.choice((-1,1))*R.uniform(.6,2.) if e_<5 else R.uniform(-3.14,3.14)
        if lite: S.put(f'{"bambe" if e_<4.5 else "bambi"}{R.integers(3)}',[T((*p,z_-.1),rz=R.uniform(0,6.28),s=(s,s,s))])
        else: S.put(f'bambn{i}' if e_<3.4 else f'bambl{R.integers(4)}',[T((*p,z_-.06),rz=a,s=(s,s,s*R.uniform(.94,1.08)))])
    if lite: return S
    for v in range(3): m=M(); sprout(m,np.random.default_rng(90+v)); S.lib[f'bsprout{v}']=('m',m)
    for u in np.arange(u0,u1,.42):
        for s in(1,-1):
            a=R.uniform(.15,3.); p=w.at(u+R.uniform(-.2,.2),s*(half+a))[:2]
            if c.g.wave(p[0],p[1],9.,7.)>.60 and c.near(*p)>.6 and (ring is None or _inside(ring,[p[0]],[p[1]])[0]>.3): j=R.uniform(.7,1.5); S.put(f'bsprout{R.integers(3)}',[T((*p,float(c.top(*p))-.03),rz=R.uniform(0,6.28),s=(j,j,j))])
    if rope:
        for s in(1,-1):
            last=None
            for u in np.arange(u0,u1+.1,2.7):
                p=w.at(u,s*(half+.20)); h_=float(c.high(u,s)); ok=c.near(p[0],p[1])>.7 and h_<.72
                if not ok: last=None; continue
                z=float(c.top(p[0],p[1])); b=np.array([p[0],p[1],z]); t=b+[R.normal()*.03,R.normal()*.03,.92]; pole(g,b-[0,0,.15],t,.030,R,6,mat='agedwood')
                if last is not None:
                    for k_,dr in((.90,.10),(.52,.13)):
                        A,B=last+(0,0,k_),b+(0,0,k_); C_=[A+(B-A)*f_-[0,0,dr*4*f_*(1-f_)] for f_ in np.linspace(0,1,6)]; [rod(g,x,y,.012,'oldstraw',4) for x,y in zip(C_[:-1],C_[1:])]
                last=b
    return S
def hilllane_(line,net,u0,u1,half=1.9,deep=11.,at=(0,0),avoid=(),ring=None,seed=5,k=(1.02,1.28),rope=True,label=False):
    a=dict(half=half,deep=deep,at=at,avoid=avoid,ring=ring,seed=seed,k=k,rope=rope); P=[]
    if label: c=Cut(line,net,half,at,avoid); m=(u0+u1)/2; f=lambda u,v,h:(lambda p:(p[0],p[1],float(c.top(p[0],p[1]))+h))(c.w.at(u,v)); s=1 if c.high(m,1.)<.5 else -1; P=[pt('bambooculm',*f(m,s*(half+1.),4.2)),pt('bamboohillpath',*f(m+5,0,.2)),pt('bambooduff',*f(m-3,-s*(half+1.8),.3))]
    return hilllane(line,net,u0,u1,lite=True,**a),hilllane(line,net,u0,u1,lite=False,**a),P
def hillgrove(ring,net,at=(0,0),lanes=(),holes=(),step=2.9,seed=3,h=1.1,low=None,floor=True):
    """the whole wood from outside. lanes: [line, half width] left open; holes: outlines taken up by other pieces; low: [line, reach, size] of an edge where the culms stay short; the ground there is raised to the height the line is given at"""
    S=H.Scene(); clumps(S); G=Ground(net,at); R=np.random.default_rng(seed); q=np.asarray(ring,float); x0,y0=q.min(0); x1,y1=q.max(0)
    def ground(x,y):
        z=G(x,y)
        if low: l=np.asarray(low[0],float); d=_apart(l,np.ravel(x),np.ravel(y)).reshape(np.shape(x)); t=np.interp(np.ravel(x),l[:,0],l[:,2]).reshape(np.shape(x)); z=np.maximum(z,t+(z-t)*ease(d/12.))
        return z
    X,Y=np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step)); X=(X+R.uniform(-.42,.42,X.shape)*step).ravel(); Y=(Y+R.uniform(-.42,.42,Y.shape)*step).ravel(); d=_inside(q,X,Y); w=d>.8*min(1,h); X,Y,d=X[w],Y[w],d[w]
    for l,a in lanes: e=_apart(np.asarray(l,float),X,Y); w=e>a+1.1; X,Y,d=X[w],Y[w],np.minimum(d[w],e[w]-a)
    for o in holes: w=_inside(o,X,Y)<-.7; X,Y,d=X[w],Y[w],np.minimum(d[w],99.)
    Z=ground(X,Y); size=h*(.84+.34*G.wave(X,Y,37.)+.10*G.wave(X,Y,11.,3.)); size=size*(low[2]+(1-low[2])*ease(_apart(np.asarray(low[0],float),X,Y)/low[1])) if low else size
    ox=_inside(q,X-1.,Y)-_inside(q,X+1.,Y); oy=_inside(q,X,Y-1.)-_inside(q,X,Y+1.); rim=_inside(q,X,Y)
    for x,y,c,e,s,a,b,k in zip(X,Y,Z,d,size,ox,oy,rim): s*=R.uniform(.9,1.12); hang=k<3.2 and R.random()<.55; S.put(('bambo' if hang else 'bambe' if e<5.2 else 'bambi')+str(R.integers(3)),[T((x,y,c-.1),rz=np.arctan2(b,a)+R.normal()*.35 if hang else R.uniform(0,6.28),s=(s,s,s))])
    if floor:
        e=6. if not low else 2.5; X,Y=np.meshgrid(np.arange(x0-e,x1+2*e,e),np.arange(y0-e,y1+2*e,e)); D=_inside(q,X.ravel(),Y.ravel()).reshape(X.shape); E_=np.max([_inside(o,X.ravel(),Y.ravel()) for o in holes],0).reshape(X.shape) if len(holes) else np.full(X.shape,-9.); Z=ground(X,Y)+.02; g=S.g('b'); ix=np.arange(X.size).reshape(X.shape); f=[[ix[i,j],ix[i,j+1],ix[i+1,j+1],ix[i+1,j]] for i in range(len(X)-1) for j in range(len(X[0])-1) if max(D[i,j],D[i,j+1],D[i+1,j+1],D[i+1,j])>-.6 and min(E_[i,j],E_[i,j+1],E_[i+1,j+1],E_[i+1,j])<1.]; used=np.unique(f); re=np.full(X.size,-1); re[used]=np.arange(len(used)); uv_=np.clip(.6+D.ravel()*.3,-.4,1.6); g.add(np.c_[X.ravel(),Y.ravel(),Z.ravel()][used],[[int(re[a]) for a in t] for t in f],[[(0.,float(uv_[a])) for a in t] for t in f],I['bamboolitter'],.5,smooth=True)
    return S
def hillgrove_(name=None,**a): return hillgrove(**a),None,([pt('bamboogrove',*name)] if name else [])
# ------------------------------------------------------------------ entrance
def swirl(g,W,z,r):
    """round emblem, red over blue, its halves turned a little"""
    from masonry import poly
    c=lambda x,y,R,A:np.c_[x+np.cos(A)*R,z+y+np.sin(A)*R]; e=.5; h=np.linspace(np.pi/2,-np.pi/2,9); turn=lambda q:(q-[0,z])@np.array([[np.cos(e),np.sin(e)],[-np.sin(e),np.cos(e)]])+[0,z]
    poly(g,W,c(0,0,r,np.linspace(0,2*np.pi,25)[:-1]),-.02,'tubeblue'); q=np.r_[c(0,0,r,np.linspace(0,np.pi,17)),c(-r/2,0,r/2,np.linspace(np.pi,2*np.pi,11))[1:-1],c(r/2,0,r/2,np.linspace(np.pi,0,11))[:-1]]; poly(g,W,turn(q),-.03,'sunsetpaint')
def gardengate(text='죽녹원',w=6.,h=6.3):
    """two stout green posts with pointed heads that lean towards each other, a pair of beams run through them, rods like spears, the red and blue emblem in the middle and a plank with the name on hooks; each post stands between two slabs of pale granite. Front: -y"""
    S=H.Scene(); g=S.g('b'); G='postgreen'
    for s in(-1,1):
        lean=lambda z:s*(w/2-.035*z); C=[(lean(z),0,z) for z in(-.1,.5,2.5,h-1.0)]; a=np.arange(21)/20*2*np.pi; rad=(.235,.235,.215,.18)
        grid(g,np.array([[(c[0]+np.cos(t)*r,np.sin(t)*r,c[2]) for t in a] for c,r in zip(C,rad)]),I[G],smooth=True); x=lean(h-.6); W=T((x,0,h-1.0),ry=-s*.035)
        lathe(g,[(.18,-.01),(.165,.03),(.20,.05),(.215,.20),(.205,.42),(.15,.70),(.07,.90),(.0,.98)],20,I[G],c=(x,0,h-1.0))
        for k,hh in((-1,1.42),(1,1.42)): q=np.array([(-.14,0),(.14,0),(.14,hh-.16),(-.14,hh)]) if k*s>0 else np.array([(-.14,0),(.14,0),(.14,hh),(-.14,hh-.16)]); extrude(g,q,.62,I['palegranite'],T=T((s*w/2+k*.42,0,0)),rnd=.5)
        lathe(g,[(.42,-.05),(.42,.07),(.30,.12)],16,I['palegranite'],c=(s*w/2,0,0))
    for z in(4.25,5.05): box(g,(0,0,z),(w+1.9,.17,.29),.01,I[G],.5); [box(g,(s*(w/2+.94),-.005,z),(.03,.19,.31),0,I['zincwhite'],.5) for s in(-1,1)]
    for i in range(6):
        for s in(-1,1):
            x=s*(.72+i*.37); lathe(g,[(.036,0),(.036,1.40),(.052,1.42),(.052,1.47),(.034,1.50),(.045,1.56),(.0,1.78)],8,I[G],c=(x,0,4.1))
    for s in(-1,1): P=[(s*.24,0,4.1),(s*.24,0,5.55),(s*.22,0,5.68),(s*.13,0,5.80)]; [rod(g,a,b,.034,G,8) for a,b in zip(P[:-1],P[1:])]; Q=[(s*.10,0,6.27),(s*.22,0,6.34),(s*.27,0,6.46),(s*.24,0,6.60),(s*.30,0,6.74)]; [rod(g,a,b,r,G,8) for a,b,r in zip(Q[:-1],Q[1:],(.034,.032,.028,.02))]
    lathe(g,[(.030,0),(.030,.34),(.050,.38),(.0,.62)],8,I[G],c=(0,0,6.22)); [swirl(g,T((0,y,0),rz=r),6.02,.27) for y,r in((-.05,0),(.05,np.pi))]; t=np.arange(24)/24*2*np.pi; extrude(g,np.c_[np.cos(t)*.285,np.sin(t)*.285],.09,I[G],T=T((0,0,6.02)))
    X=np.linspace(-.98,.98,15); up=.37+.035*np.sin(X*4.2+.6)+.05*(np.abs(X)>.9); lo=-.37+.04*np.sin(X*3.1+2.)-.05*(np.abs(X)>.9); q=np.r_[np.c_[X,lo],[(1.03,-.2),(.99,.02),(1.03,.2)],np.c_[X,up][::-1],[(-1.03,.2),(-.99,-.02),(-1.03,-.2)]]; W=T((0,0,3.58)); extrude(g,q,.10,I['palewood'],T=W,rnd=.5)
    for s in(-1,1): box(g,(s*.82,0,4.25),(.07,.20,.33),0,I[G],.5); box(g,(s*.82,0,3.58),(.055,.13,.80),0,I[G],.5); rod(g,(s*.82,0,3.96),(s*.82,0,4.10),.012,'metal',6)
    return S,g,W,text
def gardengate_(text='죽녹원',w=6.,h=6.3):
    def make(fine):
        S,g,W,t=gardengate(text,w,h)
        if fine:
            for y,r in((-.062,0),): [hangul(g,c,(i-1)*.52,3.66,.36,y,'postgreen',.052) for i,c in enumerate(t)]
            [box(g,(-.50+i*.20,-.062,3.33),(.13,.02,.11),0,I['bogwood'],.5) for i in range(3)]; [box(g,(.18+i*.075,-.062,3.33),(.045,.02,.085),0,I['bogwood'],.5) for i in range(9) if i!=5]
        return S
    return make(False),make(True),[pt('gatebeam',1.5,-.2,5.05),pt('nameplank',0,-.1,3.58)]
def planksteps(path,w=14.,n=30,mat='agedwood'):
    """broad flight of dark planks. path: [x, y, z] of the middle from the foot to the head"""
    S=H.Scene(); g=S.g('b'); A,B=np.asarray(path[0],float),np.asarray(path[-1],float); d=(B-A)[:2]; L=np.linalg.norm(d); d/=L; W=frame((*A[:2],0),(d[1],-d[0],0),(d[0],d[1],0),(0,0,1)); r=(B[2]-A[2])/n; t=L/n; R=np.random.default_rng(2)
    for i in range(n):
        z=A[2]+r*(i+1); y=t*i; c=np.sort(np.r_[-w/2,w/2,np.linspace(-w/2,w/2,5)[1:-1]+R.uniform(-.8,.8,3)])
        for a,b in zip(c[:-1],c[1:]): e=R.uniform(.3,.7); box(g,((a+b)/2,y+t/2,z-.035),(b-a-.012,t+.045,.07),.006,I[mat],e,T=W); box(g,((a+b)/2,y+.02,z-.035-r/2),(b-a-.012,.03,r),0,I['bogwood'],e,T=W)
    for s in(-1,1):   # the sides are closed by low stone walls
        q=np.array([(-.5,A[2]-1.2),(L+.4,A[2]-1.2),(L+.4,B[2]+.16),(-.5,A[2]+.34)]); extrude(g,q,.36,I['palegranite'],T=W@frame((s*(w/2+.20),0,0),(0,1,0),(-1,0,0),(0,0,1)),rnd=.5)
    return S,None,[pt('planksteps',*((A+B)/2)[:2],(A+B)[2]/2+.3)]
def crazywall(S,key,l,h,seed,mats=('creamstone','tansett','creamstone','palestone','limestone'),size=.30,deep=.07):
    """a panel of roughly broken stones fitted together, every one a little different in depth and tone; its face lies at y=0 and looks to -y"""
    from scipy.spatial import Voronoi
    from shapely.geometry import Polygon,box as rect
    m=M(); R=np.random.default_rng(seed); nx,nz=int(l/size/1.25),int(h/size*1.12); P=np.array([((i+.5*(j%2)+R.uniform(-.34,.34))*l/nx,(j+.5+R.uniform(-.32,.32))*h/nz) for j in range(-1,nz+1) for i in range(nx)]); P=np.r_[P-[l,0],P,P+[l,0],[(-9*l,-9),(9*l,-9),(0,40)]]; V=Voronoi(P); box_=rect(-.3,-.05,l+.3,h)
    for k,i in enumerate(V.point_region):
        f=V.regions[i]
        if -1 in f or not f or not 0<=P[k,0]<l: continue
        q=Polygon(V.vertices[f]).intersection(box_)
        if q.is_empty or q.area<.008: continue
        a=q.buffer(-.016,join_style=2); b=q.buffer(-.055,join_style=2)
        if a.is_empty or b.is_empty or b.geom_type!='Polygon' or a.geom_type!='Polygon': continue
        A=np.array(a.exterior.coords)[:-1]; A=A if area(A)>0 else A[::-1]; n=len(A); c=A.mean(0); e=deep*R.uniform(.35,1.3); r=R.random(); mt=I[mats[R.integers(len(mats))]]; B=c+(A-c)*.80; tilt=R.normal(size=2)*.05; yb=-e-(B-c)@tilt
        v=np.r_[np.c_[A[:,0],np.full(n,.03),A[:,1]],np.c_[c+(A-c)*.97,][:,[0]].repeat(1,1).reshape(-1,1)*0+np.c_[(c+(A-c)*.96)[:,0],np.full(n,-e*.55),(c+(A-c)*.96)[:,1]],np.c_[B[:,0],yb,B[:,1]]]
        m.add(v,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i,n+(i+1)%n,2*n+(i+1)%n,2*n+i] for i in range(n)]+[list(range(2*n,3*n))],None,mt,r)
    m.add(np.array([(0,0,-.05),(l,0,-.05),(l,0,h-.03),(0,0,h-.03)]),[[0,1,2,3]],None,I['mud'],.3); S.lib[key]=('m',m)
def roadwall(line,h=1.55,back=.55,seats=(),panel=3.6):
    """rough pale stone wall that holds the foot of the grove above the pavement, and seats made of bundled bamboo in front of it. line: [x, y, foot] with the road on its right; seats: metres along it"""
    def make(lite):
        S=H.Scene(); g=S.g('b'); w=Way(line); n=max(1,int(round(w.L/panel))); R=np.random.default_rng(6); k=4
        for i in range(k): crazywall(S,f'crazy{i}',panel,h,20+i,size=.44 if lite else .29)
        for i in range(n):
            a,b=w.at(w.L*i/n),w.at(w.L*(i+1)/n); d=b-a; L=np.linalg.norm(d[:2]); z=min(a[2],b[2]); W=T((a[0],a[1],z),rz=np.arctan2(d[1],d[0])); S.put(f'crazy{R.integers(k)}',[W@T(s=(L/panel,1,1))]); t=[(0,.0),(L,.0),(L,back),(0,back)]; rim=h+.02
            c=np.r_[0,np.sort(R.uniform(.25,L-.25,6 if lite else 9)),L]
            for p,q in zip(c[:-1],c[1:]): e=R.uniform(-.03,.05); o=R.uniform(-.06,.01); box(g,((p+q)/2,back/2+o/2,h-.06+e/2),(q-p-.02,back-o,.16+e),.012 if not lite else 0,I[('creamstone','tansett','palestone')[R.integers(3)]],R.random(),T=W)
            box(g,(L/2,back/2+.02,h/2-.3),(L,back,h+.5),0,I['mud'],.3,T=W)
        for u in seats:
            p=w.at(u,-.95); q=w.at(u+.5,-.95)-p; W=T(tuple(p),rz=np.arctan2(q[1],q[0]))
            for y,z in((-.20,.30),(-.07,.33),(.07,.33),(.20,.30),(-.22,.18),(.0,.20),(.22,.18),(.27,.52),(.30,.66)):
                l=2.2+R.uniform(-.1,.1); pole(g,(W@[-l/2,y,z,1])[:3],(W@[l/2,y,z,1])[:3],.065,R,5 if lite else 9)
            for x in(-.75,.75): box(g,(x,.02,.10),(.16,.62,.20),0,I['agedwood'],.5,T=W); box(g,(x,.30,.42),(.06,.05,.60),0,I['agedwood'],.5,T=W)
        return S
    w=Way(line); c=w.at(w.L*.5,-.1); return make(True),make(False),[pt('roughwall',*c[:2],c[2]+1.)]
def paving(ring,z,mat='greypaver',down=.6):
    """level paved yard"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; n=len(q); t,A=tri(q); up=lambda k:k if np.cross(A[k[1]]-A[k[0]],A[k[2]]-A[k[0]])>0 else k[::-1]; g.add(np.c_[A,np.full(len(A),z)],[[int(a) for a in up(k)] for k in t],[[(float(A[int(a)][0]),float(A[int(a)][1])) for a in up(k)] for k in t],I[mat],.5)
    for a,b in zip(q,np.roll(q,-1,0)): L=np.linalg.norm(b-a); g.add(np.array([(*a,z-down),(*b,z-down),(*b,z),(*a,z)]),[[0,1,2,3]],[[(0,0),(L,0),(L,down),(0,down)]],I['palegranite'],.5)
    return S,None,[]
def hangulboard(g,W,text,w,h,ink='edgewhite'):
    B=W@T(rx=.2); box(g,(0,0,0),(w,.07,h),0,I['blackmetal'],.5,T=B); f=.09; [box(g,(0,-.03,k*(h/2+f/2)),(w+2*f,.12,f),0,I['pine'],.5,T=B) for k in(-1,1)]; [box(g,(k*(w/2+f/2),-.03,0),(f,.12,h),0,I['pine'],.5,T=B) for k in(-1,1)]; m=M(); n=len(text); [hangul(m,c,(i-(n-1)/2)*w/n*.92,0,min(w/n*.78,h*.72),-.05,ink,.07) for i,c in enumerate(text)]; g.merge(m,B)
def phoenixhall(text='봉황루',yard=()):
    """two-storey pavilion over a white concrete storey let into the slope. Front (-y): the road below, open gallery upstairs and a glass rail round the terrace; back: the paved yard; left end: the outside stairs. z=0 is the yard"""
    import landmarks as LM; from hwaseong import board
    w,d=16.4,8.5; ny=(2.35,3.8,2.35); fl=3.35; spec=dict(w=w,d=d,nx=5,ny=3,roof='pal',paint='plain',col=6.35,base=.16,floor=fl,below='O',front='OOOOO',back='OOOOO',side='OOO',across=ny,stone_col=1.05,over=2.25,cr=.20,stair=0,steps=0)
    old=H.BALC; H.BALC=1.35
    try: F,N,P=LM.hall(spec)
    finally: H.BALC=old
    X=np.r_[0,np.cumsum(H.spans(w,5,1.16))]-w/2; Y=np.r_[0,np.cumsum(ny)]-d/2; z0=.16; zf=z0+fl; top=z0+6.35-.30; r=.20
    for S,fine in((F,False),(N,True)):
        g=S.g('b')
        def glaze(a,b,lo,hi,n,rail=0.,mat='smokeglass'):
            """a bay of folding doors in timber frames between two points"""
            a,b=np.array(a,float),np.array(b,float); D=b-a; L=np.linalg.norm(D); D/=L; W=frame((*a,0),(*D,0),(-D[1],D[0],0),(0,0,1)); e=r+.0; l=L-2*e; f=.07
            box(g,(L/2,0,(lo+hi)/2),(l,.02,hi-lo),0,I[mat],.5,T=W); box(g,(L/2,0,hi-.06),(l,.14,.12),0,I['pine'],.5,T=W); box(g,(L/2,0,lo+.05),(l,.14,.10),0,I['pine'],.5,T=W)
            if rail: box(g,(L/2,0,lo+rail/2),(l,.10,rail),0,I['pine'],.5,T=W)
            for i in range(n+1): box(g,(e+l*i/n,0,(lo+hi)/2),(f if 0<i<n else f*.8,.10,hi-lo),0,I['pine'],.5,T=W)
            if fine and not rail: [box(g,(e+l*(i+.5)/n,0,lo+.24),(l/n-.10,.07,.30),0,I['pine'],.5,T=W) for i in range(n)]
        # lower storey: glass all round, a dark entrance in the middle of the yard side
        hi=zf-.14
        for i in range(5):
            if i!=2: glaze((X[i+1],Y[3]),(X[i],Y[3]),z0,hi,4)
            glaze((X[i],Y[0]),(X[i+1],Y[0]),z0,hi,4)
        box(g,(0,Y[3]-.9,(z0+hi)/2),(X[3]-X[2]-.3,.06,hi-z0),0,I['dark'],.5); [box(g,(s*(X[3]-.2),Y[3]-.45,(z0+hi)/2),(.08,.9,hi-z0),0,I['pine'],.5) for s in(-1,1)]; box(g,(0,Y[3]-.45,hi-.04),(X[3]-X[2],.9,.06),0,I['pine'],.5)
        for x,s in((X[0],-1),(X[5],1)):
            for j in range(3): a,b=(x,Y[j]),(x,Y[j+1]); glaze(*((b,a) if s<0 else (a,b)),z0,hi,2 if j!=1 else 3,rail=.9)
        box(g,(0,0,z0+.03),(w+.2,d+.2,.08),0,I['plazastone'],.5); box(g,(0,0,zf-.07),(w+1.6,d+1.6,.14),0,I['pine'],.5)
        # a room upstairs takes the three bays at the stairs and the two rear rows; the rest is open floor
        a=zf+.14
        for i in range(3): glaze((X[i+1],Y[3]),(X[i],Y[3]),a,top,4); glaze((X[i],Y[1]),(X[i+1],Y[1]),a,top,4)
        glaze((X[0],Y[3]),(X[0],Y[2]),a,top,1,rail=.85,mat='paleaqua'); glaze((X[0],Y[2]),(X[0],Y[1]),a,top,2,rail=.85,mat='paleaqua'); glaze((X[3],Y[1]),(X[3],Y[3]),a,top,4)
        for i in range(1,5): lathe(g,[(.17,a),(.16,top+.2)],12,I['pine'],c=(X[i],Y[1],0),cap=False)
        # shaped posts of the railing and the rail of metal over it
        bx_,by_=w/2+1.35,d/2+1.35; pst=np.array([(0,-.30),(.10,-.26),(.15,-.10),(.09,.10),(.08,.30),(.16,.52),(.26,.66),(.26,.76),(.12,.76),(.02,.56),(-.03,.30),(-.04,-.20)])
        if fine: m=M(); extrude(m,pst,.10,I['pine'],T=frame((0,0,0),(0,-1,0),(1,0,0),(0,0,1)),rnd=.5); S.lib['gyeja_b']=('m',m)
        per=[((-bx_,-by_),(bx_,-by_)),((bx_,-by_),(bx_,by_)),((bx_,by_),(-bx_,by_)),((-bx_,by_),(-bx_,Y[1]))]
        for (p,q) in per:
            p,q=np.array(p),np.array(q); D=q-p; L=np.linalg.norm(D); D/=L; t=np.arctan2(D[1],D[0]); k=int(L/.62); O=np.array([D[1],-D[0]])
            if fine: S.put('gyeja_b',[T((*(p+D*L*i/k+O*.02),zf+.05),rz=t) for i in range(k+1)])
            W=frame((*p,0),(*D,0),(-D[1],D[0],0),(0,0,1)); box(g,(L/2,-.17,zf+.84),(L+.3,.10,.09),0,I['pine'],.5,T=W); box(g,(L/2,-.02,zf-.02),(L+.1,.16,.34),0,I['pine'],.45,T=W); rod(g,(W@[0,.10,zf+1.16,1])[:3],(W@[L,.10,zf+1.16,1])[:3],.026,'brownrail',6); [rod(g,(W@[u,.10,zf+.1,1])[:3],(W@[u,.10,zf+1.16,1])[:3],.018,'polishsteel',5) for u in np.linspace(.1,L-.1,max(2,int(L/1.9)))]
        # name boards
        hangulboard(g,T((0,-d/2-.50,top+.06)),text,2.6,.86); board(g,T((0,d/2+.50,top+.06),rz=np.pi),'鳳凰樓',2.3,.80,'blackmetal','edgewhite','pine')
        # stairs at the left end, up from the yard to a landing on posts
        x0,x1=-w/2-1.5-1.9,-w/2-1.5; n=20; ya,yb=Y[3]+.3,Y[0]+.95; st=(ya-yb)/n; rs=(zf+.10)/n
        for i in range(n): box(g,((x0+x1)/2,ya-st*(i+.5),rs*(i+1)-.03),(x1-x0-.1,st+.04,.06),0,I['palewood'],.4); box(g,((x0+x1)/2,ya-st*i,rs*(i+.5)),(x1-x0-.1,.03,rs),0,I['palewood'],.3)
        for x in(x0,x1):
            W=frame((x,ya,0),(0,-1,0),(1,0,0),(0,0,1)); l=ya-yb; z1=zf+.1; extrude(g,np.array([(-.15,-.1),(.35,-.1),(l,z1-.42),(l,z1+.10),(-.15,.16)]),.09,I['palewood'],T=W,rnd=.5)
            for a_,b_,t_ in((.78,.90,.09),(.30,.38,.05)): extrude(g,np.array([(0,a_+.1),(l,z1+a_),(l,z1+b_),(0,b_+.1)]),t_,I['palewood'],T=W,rnd=.5)
            for u in np.linspace(0,l,9): zz=z1*u/l; box(g,(x,ya-u,zz+.55),(.10,.10,1.06 if 0<u<l else 1.35),0,I['palewood'],.5)
        ys=yb; box(g,((x0-.1+(-w/2))/2,(ys-2.2+ys)/2-.0,zf+.03),(-w/2-x0+.2,2.3,.16),0,I['pine'],.5)
        for x,y in((x0,ys),(x0,ys-2.1),(x1,ys),(x1,ys-2.1)): box(g,(x,y,zf/2-.4),(.18,.18,zf+.8),0,I['palewood'],.5)
        for p,q in(((x0,ys-2.15),(-w/2-1.35,ys-2.15)),((x0,ys),(x0,ys-2.15))):
            p,q=np.array(p),np.array(q); D=q-p; L=np.linalg.norm(D); D/=L; O=np.array([D[1],-D[0]]); k=max(2,int(L/.62)); O=O if (O@((p+q)/2-np.array([-w/2,0])))>0 else -O
            if fine: S.put('gyeja_b',[T((*(p+D*L*i/k),zf+.05),rz=np.arctan2(O[0],-O[1])) for i in range(k+1)])
            box(g,(*((p+q)/2+O*.17),zf+.84),(abs(D[0])*L+.1,abs(D[1])*L+.1,.09),0,I['pine'],.5); box(g,(*((p+q)/2),zf-.02),(abs(D[0])*L+.12,abs(D[1])*L+.12,.34),0,I['pine'],.45)
        # the concrete storey: deep white edge, windows under it, a glass rail on top
        X0,X1,Yf=-w/2-3.9,w/2+2.9,-d/2-4.0; box(g,((X0+X1)/2,(Yf+d/2+1.)/2,-.48),(X1-X0,d/2+1.-Yf,.96),.01,I['cleanwhite'],.5); box(g,((X0+X1)/2,(Yf+d/2+1.)/2+.02,.01),(X1-X0-.1,d/2+1.-Yf-.1,.04),0,I['plazastone'],.5)
        wx0,wx1,wy=X0+.9,X1-.9,Yf+.9; box(g,((wx0+wx1)/2,(wy+d/2)/2,-2.9),(wx1-wx0,d/2-wy,4.),0,I['cleanwall'],.5); box(g,((wx0+wx1)/2-.2,(wy+d/2)/2,-7.),(wx1-wx0+.6,d/2-wy+.4,4.6),0,I['cleanwall'],.45)
        for i in range(6): x=wx0+1.9+i*(wx1-wx0-3.8)/5; box(g,(x,wy-.005,-2.35),(2.3,.05,1.5),0,I['smokeglass'],.5); [box(g,(x+o,wy-.03,-2.35),(.07,.08,1.5),0,I['blackmetal'],.5) for o in(-1.15,0,1.15)]; [box(g,(x,wy-.03,z),(2.36,.08,.07),0,I['blackmetal'],.5) for z in(-3.1,-1.6)]
        for y in(-d/2-1.5,d/2-3.5): box(g,(wx0-.005,y,-2.35),(.05,2.1,1.5),0,I['smokeglass'],.5); box(g,(wx1+.005,y,-2.35),(.05,2.1,1.5),0,I['smokeglass'],.5)
        box(g,(X0-2.6,-d/2-.6,-3.7),(6.6,5.4,2.4),.01,I['cleanwhite'],.5); box(g,(X0-2.6,-d/2-.6,-6.9),(6.2,5.,4.4),0,I['cleanwall'],.5)
        for p,q in(((X0,Yf),(X1,Yf)),((X1,Yf),(X1,d/2-.6)),((X0,d/2-2.2),(X0,Yf))):
            p,q=np.array(p),np.array(q); D=q-p; L=np.linalg.norm(D); D/=L; n_=int(L/1.55); W=frame((*p,0),(*D,0),(-D[1],D[0],0),(0,0,1)); box(g,(L/2,.10,.62),(L,.016,.92),0,I['clearpane'],.5,T=W); rod(g,(W@[0,.10,1.14,1])[:3],(W@[L,.10,1.14,1])[:3],.024,'polishsteel',6); [box(g,(L*i/n_,.14,.58),(.045,.05,1.12),0,I['polishsteel'],.5,T=W) for i in range(n_+1)]
    return F,N,P+[pt('hyeonpan',0,-d/2-.6,top),pt('glassrail',w/2-1,-d/2-4.,.9),pt('outerstair',(x0+x1)/2,0,2.6)]
def artdome(r=8.9,h=6.2):
    """low glass dome of curved green ribs with a black porch and a footbridge. Front: -y"""
    S=H.Scene(); g=S.g('b'); n=28; a=np.arange(n+1)/n*2*np.pi; t=np.linspace(0,np.pi/2,9); rr=r*np.cos(t)**.82; zz=1.0+(h-1.0)*np.sin(t); P=np.array([[(x*np.cos(b),x*np.sin(b),z) for b in a] for x,z in zip(rr,zz)]); grid(g,P,I['tealglass'],smooth=True)
    lathe(g,[(r+.25,-3.),(r+.25,.95),(r+.02,1.05)],n,I['cleanwall'],smooth=False,cap=False)
    for j in range(n): [rod(g,P[i,j]*1.004,P[i+1,j]*1.004,.045,'zincwhite',5) for i in range(8 if j%2==0 else 6)]
    for i in(1,3,5): [rod(g,P[i,j]*1.004,P[i,j+1]*1.004,.04,'zincwhite',5) for j in range(n)]
    y=-r-.9; box(g,(0,y+1.1,1.75),(5.2,3.2,3.5),0,I['blackmetal'],.5); box(g,(0,y-.52,1.25),(2.5,.1,2.5),0,I['smokeglass'],.5); [box(g,(s*1.3,y-.58,1.25),(.1,.1,2.5),0,I['polishsteel'],.5) for s in(-1,0,1)]; [hangul(g,c,(i-3.5)*.34,3.02,.24,y-.53,'cleanwhite',.03) for i,c in enumerate('이이남아트센터')]
    box(g,(0,y-3.,-.12),(3.,5.2,.24),0,I['plazastone'],.5)
    for s in(-1,1): [box(g,(s*1.45,y-.7-i*1.5,.5),(.08,.08,1.1),0,I['blackmetal'],.5) for i in range(4)]; [rod(g,(s*1.45,y-.6,z),(s*1.45,y-5.3,z),.03,'blackmetal',5) for z in(.3,.6,.85,1.05)]
    return S,None,[]
MAKE=dict(bamboohillpath=hilllane_,bamboohillwood=hillgrove_,gardengate=gardengate_,planksteps=planksteps,bambooroadwall=roadwall,bambooyard=paving,phoenixhall=phoenixhall,artdome=artdome)
