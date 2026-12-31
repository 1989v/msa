"""Pit houses under straw, and what stands in a park built round them: bare log frames, a tunnel of made rock, log gates and
palisades, bronze people at work, a low museum under seamed metal roofs, plastic greenhouses.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import PchipInterpolator
from kit import *
from parts import I
from masonry import poly,quad,bump,wall,hole
from sights import rod
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4); UP3=np.array([0,0,1.])
turned=lambda x,y,a,z=0:T((x,y,z),rz=np.radians(a))
# ---------------------------------------------------------------- straw
def straws(w=.62,l=.42,n=21,lift=.05,seed=1,mat='thatch',wide=(.014,.029),tone=(.04,.96)):
    """ends of straw along the lower edge of a course: root on the line y=0, hanging down -Z, standing off along +Y"""
    r=np.random.default_rng(seed); m=M()
    for x in np.linspace(-w/2,w/2,n):
        x+=r.normal()*w/n; a=r.uniform(*wide); L=l*r.uniform(.45,1.12); d=r.normal()*.055; o=lift*r.uniform(.15,1.25); k=r.uniform(*tone)
        m.add([(x+a,.012,.05),(x-a,.012,.05),(x+d*.5-a*.8,o*.75,-L*.55),(x+d*.5+a*.8,o*.75,-L*.55),(x+d,o*.8,-L)],[[0,1,2,3],[3,2,4]],[[(x,0),(x+2*a,0),(x+2*a,.3),(x,.3)],[(x,.3),(x+2*a,.3),(x+a,.6)]],I[mat],k)
    return m
def bundle(g,a,b,r,ties=4,n=9,seed=1,lite=False):
    """sheaf of straw bound with rope, from a to b"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); z=(b-a)/L; x=np.cross(z,UP3 if abs(z[2])<.9 else (1.,0,0)); x/=np.linalg.norm(x); W=frame(a,x,np.cross(z,x),z); m=M(); R=np.random.default_rng(seed); K=[0]+[(i+.5)/ties for i in range(ties)]+[1]; pr=[]
    for i,(u,v) in enumerate(zip(K[:-1],K[1:])): pr+=[(r*(.90 if i else 1.1),u*L),(r*R.uniform(1.02,1.14),(u+v)/2*L)]
    lathe(m,pr+[(r*1.12,L)],n,I['thatch'],rnd=.5)
    if not lite: [lathe(m,[(r*.93,k*L-.018),(r*1.03,k*L),(r*.93,k*L+.018)],n,I['bark'],cap=False,rnd=.6) for k in K[1:-1]]
    g.merge(m,W)
def twigdoor(g,W,x,z0,w,h,y,seed=2,lite=False):
    """door of woven twigs before the dark"""
    poly(g,W,[(x-w/2,z0),(x+w/2,z0),(x+w/2,z0+h),(x-w/2,z0+h)],y+.05,'dark')
    if lite: return
    r=np.random.default_rng(seed); tr=lambda p:W[:3,:3]@np.asarray(p,float)+W[:3,3]; V=np.linspace(x-w/2+.06,x+w/2-.06,5)
    for u in V: rod(g,tr((u,y+.01,z0)),tr((u+r.normal()*.01,y+.01,z0+h)),.018,'oldbark',4)
    for i,z in enumerate(np.arange(z0+.05,z0+h-.03,.062)):
        P=[(u,y-.018*(-1)**(i+k),z+r.normal()*.008) for k,u in enumerate(np.r_[x-w/2,(V[1:]+V[:-1])/2,x+w/2])]; [rod(g,tr(p),tr(q),r.uniform(.011,.017),'oldbark' if r.random()<.7 else 'bark',3) for p,q in zip(P[:-1],P[1:])]
def mottled(g,n,q,lo=.12,hi=.88):
    """give each of the last n faces its own tone, as clumps of old and new straw have"""
    g.rnd[-n:]=[float(v) for v in q.uniform(lo,hi,n)]
class Roof:
    """straw thrown over a ring of poles down to the ground. The foot is a circle that runs forward and lifts over the door, so cone and hood are one skin.
    p: angle from the door, t: share of the way from the foot to the tip"""
    def __init__(s,r,h,out,wo,zc,seed,belly=.05):
        x=1.50*wo; y=np.sqrt((r+out*.4)**2-x*x); e=1.55; A0,R0=np.arctan2(x,y),r+out*.4
        F=[(0,0,-(r+out),zc),(.17,.52*wo,-(r+out)+.01,zc*.985),(.35,.92*wo,-(r+out)+.05,zc*.90),(.52,1.16*wo,-(r+out)*.6-.4*y+.02,zc*.55),(.70,x,-y,-.06)]
        for v in(.25,.5,.75): k=A0+(e-A0)*v; R=R0+(r-R0)*v; F+=[(.70+(e-.70)*v,R*np.sin(k),-R*np.cos(k),-.06)]
        F+=[(p,r*np.sin(p),-r*np.cos(p),-.06) for p in np.linspace(e,np.pi,14)]
        F=np.array(F); s.f=[PchipInterpolator(F[:,0],F[:,i]) for i in(1,2,3)]; s.r,s.h,s.belly,s.edge=r,h,belly,.70
        q=np.random.default_rng(seed); f=lambda a,b:(lambda v:v/v.std())(gaussian_filter(q.normal(size=(40,64)),(a,b),mode=('nearest','wrap'))); s.N=f(5,5)*.026*r/3.5+f(1.6,2.)*.012
    def foot(s,p):
        p=(np.asarray(p,float)+np.pi)%(2*np.pi)-np.pi; q=np.abs(p); return np.stack([s.f[0](q)*np.where(p<0,-1,1),s.f[1](q),s.f[2](q)],-1)
    def at(s,p,t,off=0.):
        p,t=np.broadcast_arrays(np.asarray(p,float),np.asarray(t,float)); B=s.foot(p); C=np.stack([.05*np.sin(p),-.05*np.cos(p),p*0+s.h],-1); sl=np.arctan2(s.h,s.r); n=np.stack([np.sin(p)*np.sin(sl),-np.cos(p)*np.sin(sl),p*0+np.cos(sl)],-1)
        w=map_coordinates(s.N,[np.atleast_1d(np.clip(t,0,1)*39),np.atleast_1d((p/(2*np.pi)*64)%64)],order=1,mode='wrap').reshape(p.shape)+off+s.belly*s.r*4*np.clip(t,0,1)*(1-np.clip(t,0,1))
        k=np.clip(t/.75,0,1); B[...,2]=-.06+(B[...,2]+.06)*(1-k*k*(3-2*k)); return B*(1-t[...,None])+C*t[...,None]+n*w[...,None]   # the hood runs nearly level into the cone and is lost in it higher up
    def level(s,z,off=0.,sag=.03,n=96):
        """line round the roof at one height, between its knots a little lower; below the brow it stops at the door"""
        p=np.linspace(0,2*np.pi,n+1); T_=np.linspace(0,1,40); out=[]
        for i,a in enumerate(p):
            Z=s.at(T_*0+a,T_,off)[:,2]; k=z-sag*abs(np.sin(i*np.pi/6))
            out.append(s.at(a,float(np.interp(k,Z,T_)),off) if k>Z[0]+.02 else None)
        q=[v for v in out if v is not None]; return np.array(q)
    def frame(s,p,t,off=0.,yaw=0.):
        """x across the slope, y out of it, z up it"""
        o=s.at(p,t,off); up=s.at(p,min(t+.03,1.),off)-s.at(p,max(t-.03,0.),off); up/=np.linalg.norm(up); x=s.at(p-.03,t,off)-s.at(p+.03,t,off); x-=up*(x@up); x/=np.linalg.norm(x); y=np.cross(up,x); return frame(o,x*np.cos(yaw)+up*np.sin(yaw),y,up*np.cos(yaw)-x*np.sin(yaw))
def strewn(S,g,c,top,step=.36,lite=False,seed=1):
    """long straw laid down the slope, held by ropes that run round it one above the other"""
    q=np.random.default_rng(seed); L=np.hypot(c.r,c.h); n=6 if lite else int(round(L*top/step)); K=np.linspace(0,top,n+1); e=c.edge*1.15; A=np.r_[np.linspace(-e,e,13 if lite else 33),np.linspace(e,2*np.pi-e,24 if lite else 58)[1:]]; m=len(A)-1; R=c.r*.6
    for k,(u,v) in enumerate(zip(K[:-1],K[1:])):
        jag=q.normal(size=m+1)*.012; jag[-1]=jag[0]; low=A*0+(0 if k==0 else u-.05/L); T_=[low,A*0+(u+v)/2,A*0+v+.012]; d=c.at(A,A*0+u+.02)-c.at(A,A*0+u); lip=np.clip((d[:,2]/np.linalg.norm(d,axis=1)-.25)/.35,.12,1); O=[(.032+jag)*lip,(.026+jag*.5)*lip,.004*lip]   # where the hood is level a raised edge would show the gap under it
        if lite: T_,O=[T_[0],T_[2]],[O[0],O[2]]
        uv=np.stack([np.stack([A*R,np.full(m+1,x)],1) for x in(0,step/2,step)[:len(T_)]])+[q.random()*3,q.random()*3]; grid(g,np.stack([c.at(A,t,o) for t,o in zip(T_,O)]),I['oldstraw'],uv=uv,rnd=.55 if lite else q.uniform(.38,.62),smooth=not lite,flip=True); lite and mottled(g,m,q,.25,.8)
        if lite: continue
        sweep(g,[(-.011,-.012),(.011,-.012),(.0,.014)],c.level(c.h*(u*.5+v*.5),.078),I['oldstraw'],up=(0,0,1),cap=False,rnd=.0)
        w=np.linalg.norm(np.diff(c.at(A,A*0+(u+v)/2),axis=0),axis=1); w=np.r_[0,np.cumsum(w)]; N=max(6,int(w[-1]/.17)); X=[c.frame(float(np.interp((i+q.random())/N*w[-1],w,A)),max(u+q.uniform(-.02,.9)*(v-u),.05),.040,q.normal()*.30)@T(s=(q.uniform(.6,1.1),q.uniform(.5,1.7),q.uniform(.5,1.2))) for i in range(N)]; X=[W for W in X if W[2,2]>.42]   # the hood is nearly level: loose ends would stand off it
        if k==0: w0=np.linalg.norm(np.diff(c.at(A,A*0),axis=0),axis=1); w0=np.r_[0,np.cumsum(w0)]; N=int(w0[-1]/.20); X+=[c.frame(float(np.interp((i+.5)/N*w0[-1],w0,A)),.075,.05,q.normal()*.10)@T(s=(.8,q.uniform(.9,1.9),q.uniform(.62,.90))) for i in range(N)]
        [S.put(f'straw{j}',X[j::3]) for j in range(3) if X[j::3]]
def hat(S,g,z,r,h,lite,seed=1):
    """small second roof tied over the smoke hole: its brim hangs clear of the roof below, its tip is bound"""
    q=np.random.default_rng(seed); pr=[(r*.40,z+.10),(r*.98,z-.09),(r*1.05,z+.01),(r*.76,z+h*.26),(r*.46,z+h*.54),(r*.21,z+h*.82),(r*.15,z+h*.88),(r*.17,z+h*.93),(r*.05,z+h)]; lathe(g,pr,9 if lite else 28,I['oldstraw'],rnd=.42)
    if lite: return
    sl=np.arctan2(h*.80,r*.80)
    for t,k in((-.02,1.05),(.12,.95),(.26,.83),(.42,.69),(.58,.51),(.95,.18)):
        R=r*k; n=max(6,int(2*np.pi*R/.24)); X=[]
        for i in range(n): a=(i+q.random()*.5)/n*2*np.pi; up=np.array([-np.cos(a)*np.cos(sl),-np.sin(a)*np.cos(sl),np.sin(sl)]); x=np.array([np.sin(a),-np.cos(a),0]); f=q.uniform(.75,1.2)*(.45 if t>.9 else 1); X.append(frame((R*np.cos(a),R*np.sin(a),z+h*t+.05),x,np.cross(up,x),up)@T(s=(.6*f,1.3,.50*f)))
        [S.put(f'straw{j}',X[j::3]) for j in range(3) if X[j::3]]
    for t,k in((.20,.90),(.44,.67),(.66,.44),(.88,.17)): B=np.linspace(0,2*np.pi,25); sweep(g,[(-.013,-.010),(.013,-.010),(.0,.014)],np.c_[np.cos(B)*r*k,np.sin(B)*r*k,B*0+z+h*t+.05],I['oldstraw'],cap=False,rnd=.0)
def _hut(r,h,out,w,dh,door,seed,sign,lite):
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed+5); st=I['oldstraw']; yb=-(r+out); wo=w/2+.32; zc=dh+.24; hh=h*.23; rc=max(.56,r*.185); zb=h-hh; c=Roof(r,(zb-.20)*r/(r-rc*.60),out,wo,zc,seed)   # rc, hh: brim and height of the hat
    if not lite:
        for j in range(3): S.lib[f'straw{j}']=('m',straws(w=.55,l=.60,n=17,lift=.055,seed=j+1,mat='oldstraw',wide=(.006,.015),tone=[(.04,.96),(.0,.45),(.55,1.)][j]))
        for i in range(60):   # straw that has come loose and lies about
            t=q.random()*2*np.pi; R=r+abs(q.normal())*.40+.05; p=np.array([np.cos(t)*R,np.sin(t)*R,.02]); d=q.random()*np.pi; l=q.uniform(.10,.26); u=np.array([np.cos(d),np.sin(d),0])*l; v=np.array([-np.sin(d),np.cos(d),0])*.012; g.add([p-u-v,p+u-v,p+u+v,p-u+v],[[0,1,2,3]],None,st,q.random())
    strewn(S,g,c,1-rc*.40/r,lite=lite,seed=seed); hat(S,g,zb,rc,hh,lite,seed)
    # brow: the cut edge of the straw, a hand thick, then the lining back to the wall
    p=np.linspace(-c.edge,c.edge,9 if lite else 25); B=c.at(p,p*0,.03); m=len(p); ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; back=yb+.32; E=lambda k,kz,y:np.c_[B[:,0]*k,(np.full(m,y) if np.isscalar(y) else y),(B[:,2]+.06)*kz-.06]
    F=[B,E(.95,.93,B[:,1]-.05),E(.86,.83,B[:,1]+.02),E(.84,.80,back)]; grid(g,np.stack(F[:3]),st,uv=np.stack([np.stack([ls,np.full(m,x)],1) for x in(0,.12,.26)]),rnd=.0,flip=False); grid(g,np.stack(F[2:]),st,uv=np.stack([np.stack([ls,np.full(m,x)],1) for x in(0,.6)]),rnd=.03,flip=False)
    L_=F[-1]; g.add(np.r_[L_,[(0,back,-.06)]],[[i,i+1,m] for i in range(m-1)],None,st,.12)
    y=back-.10; top=min(dh,float(np.interp(w/2,np.abs(L_[:m//2+1,0])[::-1],L_[:m//2+1,2][::-1]))-.02)
    for s in(-1,1): bundle(g,(s*(w/2+.12),y,-.05),(s*(w/2+.10),y,top+.10),.13,4,6 if lite else 12,seed+s,lite)
    bundle(g,(-w/2-.22,y,top+.07),(w/2+.22,y,top+.07),.085,5,6 if lite else 10,seed+9,lite)
    if door=='open': poly(g,E4,[(-w/2,-.05),(w/2,-.05),(w/2,top),(-w/2,top)],y+.02,'dark')
    else: twigdoor(g,E4,0,-.04,w,top+.04,y+.03,seed,lite)
    if not lite:   # ends of straw hanging over the edge
        X=[]; P=c.at(p,p*0,.05)
        for i in range(2,m-2):
            for f in(0,.33,.67): o=P[i]*(1-f)+P[i+1]*f+[0,.10*(f==.33),0]; dn=np.array([0,-.35,-1.]); dn/=np.linalg.norm(dn); n=np.array([0,-1.,0]); n-=dn*(n@dn); n/=np.linalg.norm(n); X.append(frame(o+[0,-.01,.02],np.cross(n,-dn),n,-dn)@T(s=(.34,q.uniform(.4,1.4),q.uniform(.30,.62))))
        [S.put(f'straw{j}',X[j::3]) for j in range(3)]
    if sign: x,y=.12,yb-.35; rod(g,(x,y,-.2),(x,y,.80),.018,'edgewhite',5); W=T((x,y-.02,.66)); box(g,(0,0,.17),(.40,.02,.30),0,I['edgewhite'],.5,T=W); lite or [box(g,(0,-.013,z),(l,.006,.022),0,I['maroon'],.5,T=W) for z,l in((.27,.30),(.09,.22))]+[box(g,(0,-.013,.18),(.09,.006,.09),0,I['maroon'],.5,T=W)]
    return S
def pithut(r=3.5,h=3.2,out=.2,w=1.05,dh=1.15,door='twigs',seed=1,sign=False):
    """pit house: a wide cone of straw down to the ground, a second small roof on its tip, the skirt carried forward over a low door. h: height to the tip; out: how far the brow stands before the foot of the cone"""
    return _hut(r,h,out,w,dh,door,seed,sign,True),_hut(r,h,out,w,dh,door,seed,sign,False),[pt('ieong',r*.42,-r*.42,h*.52,(.5,-.5,.6)),pt('sae-kki',-r*.52,-r*.30,h*.45,(-.6,-.4,.6)),pt('umjip-mun',0,-(r+out)+.1,dh*.7)]
def hutframe(r=2.9,h=3.3,n=24,seed=2):
    """the logs of a pit house before the straw goes on"""
    out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); k=5 if lite else 7; tip=lambda a,t,o=0.:np.array([np.cos(a)*(r*(1-t)+.10+o),np.sin(a)*(r*(1-t)+.10+o),h*.94*t]); m=n//2 if lite else n
        for i in range(m): a=(i+q.uniform(-.22,.22))/m*2*np.pi; t=q.uniform(.86,1.) if i%3 else 1.02; rod(g,tip(a,-.05),tip(a+q.normal()*.03,t),q.uniform(.055,.082),'bogwood',k)
        for z in np.linspace(.10,.88,4 if lite else 10):
            P=[tip(a,z+q.normal()*.010,.075) for a in np.linspace(0,2*np.pi,13 if lite else 25)]; P[-1]=P[0]; [rod(g,u,v,.022,'bark',3 if lite else 5) for u,v in zip(P[:-1],P[1:])]
        for sx in(-1,1):
            for sy in(-1,1): rod(g,(sx*r*.26,sy*r*.26,-.2),(sx*r*.26,sy*r*.26,h*.60),.09,'bogwood',k)
            rod(g,(sx*r*.26,-r*.26,h*.60),(sx*r*.26,r*.26,h*.60),.07,'bogwood',k); rod(g,(-r*.26,sx*r*.26,h*.64),(r*.26,sx*r*.26,h*.64),.07,'bogwood',k)
        for i in range(8): a=i*np.pi/4; rod(g,(np.cos(a)*.56,np.sin(a)*.56,h*.88),(-np.cos(a)*.03,-np.sin(a)*.03,h*1.10),.030,'bogwood',4)
        P=[(np.cos(a)*.54,np.sin(a)*.54,h*.885) for a in np.linspace(0,2*np.pi,9)]; [rod(g,u,v,.025,'bogwood',4) for u,v in zip(P[:-1],P[1:])]; out.append(S)
    return out[0],out[1],[pt('seokkarae',r*.4,-r*.4,h*.45,(.5,-.5,.6))]
# ---------------------------------------------------------------- tunnel of made rock
def _tunnel(path,w,h,sign,gate,seed,lite):
    from scipy.interpolate import CubicSpline
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); P=np.asarray(path,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    f=CubicSpline(d,P); n=int(d[-1]/(1.0 if lite else .26)); s=np.linspace(0,d[-1],n); C=f(s); D=f(s,1); D/=np.linalg.norm(D,axis=1)[:,None]; N=np.c_[-D[:,1],D[:,0]]
    # blocks as long as a man is tall, every one pushed in or out on its own, a crack between them
    cut=[0.];
    while cut[-1]<d[-1]: cut.append(cut[-1]+q.uniform(1.7,3.0))
    cut=np.array(cut); b=np.searchsorted(cut,s,'right')-1; e=np.minimum(s-cut[b],cut[np.minimum(b+1,len(cut)-1)]-s); crack=np.exp(-(e/.15)**2); wd=cut[np.minimum(b+1,len(cut)-1)]-cut[b]; plump=(1-np.clip(2*e/np.maximum(wd,.3),0,1))**3.2; m=9 if lite else 27; u=np.linspace(-1,1,m); sg=np.sign(u); v=np.abs(u)
    X=np.where(v>.42,1.,v/.42); Zs=np.where(v>.42,1-(v-.42)/.58,1.); X=X*(1-.10*np.clip((X-.7)/.3,0,1)*(Zs>.93)); foot=1+.10*(1-Zs)**2
    ps=q.normal(size=(len(cut)+1,3))*[.16,.16,.20]; F=lambda a,c:(lambda t:t/t.std())(gaussian_filter(q.normal(size=(n,m)),(a,c))); big=F(5 if not lite else 1.3,3); fine=F(1.2 if not lite else .5,1.0); side=np.where(u[None]<0,ps[b,0][:,None],ps[b,1][:,None]); lay=np.floor(Zs*3.2+big*.4)*.05
    off=X*foot*(w/2)+side*(X>.6)+(.08*big+.022*fine-.03*lay)*(X>.6)-(crack*.16+plump*.34)[:,None]*(X>.6); Z=Zs[None]*(h+ps[b,2][:,None])+(.05*big+.02*fine)*(X<.95)-(crack*.16+plump*.38)[:,None]*(Zs>.6)-.3*(1-Zs)**8
    V=np.stack([C[:,None,0]+N[:,None,0]*off*-sg,C[:,None,1]+N[:,None,1]*off*-sg,Z],2); L=np.linspace(0,w+2*h,m); grid(g,V,I['limestone'],uv=np.stack(np.broadcast_arrays(s[:,None],L[None]),2),smooth=True,rnd=.5,flip=False)
    for i,sgn in((0,1),(-1,-1)): c=np.vstack([V[i],V[i][:1]]); o=np.r_[C[i],h*.45]; [g.add([o,p_,r_][::sgn],[[0,1,2]],None,I['dark'],.3) for p_,r_ in zip(c[:-1],c[1:])]
    # the way in: a flat screen of brown battens in a steel frame, latticed posts on both sides of the opening
    W=turned(*gate[:2],gate[2]+90); a,t=2.95,4.35; o,oh=1.15,2.55
    for p,r in((-a,-o-.42),(o+.42,a)): bump(g,W,p,r,-.2,t,.10,'maroon',.10,cap=True); lite or [bump(g,W,p,r,z,z+.075,.045,'maroon',0) for z in np.arange(.05,t-.1,.112)]
    bump(g,W,-o-.42,o+.42,oh,t,.10,'maroon',.10); lite or [bump(g,W,-o-.42,o+.42,z,z+.075,.045,'maroon',0) for z in np.arange(oh+.02,t-.1,.112)]
    for x in(-a,-o-.42,o+.42,a): bump(g,W,x-.07,x+.07,-.2,t+.06,.20,'rail',.10)
    for z in(3.05,t): bump(g,W,-a-.07,a+.07,z-.05,z+.07,.20,'rail',.10)
    for s_ in(-1,1): bump(g,W,s_*a-.06,s_*a+.06,0,t,1.2,'maroon',1.3)
    for s_ in(-1,1):
        x0,x1=sorted((s_*(o-.02),s_*(o+.40))); [bump(g,W,x-.035,x+.035,0,oh+.12,.07,'rail',-.34) for x in(x0,x1)]; [bump(g,W,x-.035,x+.035,0,oh+.12,.07,'rail',-.05) for x in(x0,x1)]
        for i in range(0 if lite else 5): z0,z1=.05+i*.5,.55+i*.5; p,r=(x0,z0),(x1,z1); p,r=(p,r) if i%2 else ((x1,z0),(x0,z1)); tr=lambda c:W[:3,:3]@np.array([c[0],-.37,c[1]])+W[:3,3]; rod(g,tr(p),tr(r),.022,'rail',4); rod(g,tr((x0,z1)),tr((x1,z1)),.022,'rail',4)
    poly(g,W,[(-o,0),(o,0),(o,oh),(-o,oh)],.09,'dark'); bump(g,W,-1.42,1.42,oh+.10,oh+.62,.08,'maroon',-.40); bump(g,W,-o-.42,o+.42,oh,oh+.10,.40,'rail',0)
    if sign and not lite: from prison import letters; k=len(sign); letters(g,W,sign,lambda i:(-1.05+2.1*i/(k-1),oh+.36,0),.36,-.50,'edgewhite',.15)
    return S
def rocktunnel(path,w=5.2,h=3.5,sign='',gate=(0,0,-90),seed=3):
    """winding tunnel whose outside is moulded into jointed boulders, a screen of battens before its mouth. path: middle line; gate: x, y and facing of the screen"""
    return _tunnel(path,w,h,sign,gate,seed,True),_tunnel(path,w,h,sign,gate,seed,False),[]
# ---------------------------------------------------------------- logs
def log(g,a,b,r,mat='bogwood',n=9,seed=1,lite=False,end='timber'):
    """barked log with pale sawn ends, slightly crooked"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a); z=(b-a)/L; x=np.cross(z,UP3 if abs(z[2])<.9 else (1.,0,0)); x/=np.linalg.norm(x); y=np.cross(z,x); q=np.random.default_rng(seed); k=2 if lite else 5; A=np.arange(6 if lite else n)/(6 if lite else n)*2*np.pi; W=frame(a,x,y,z); R=[]
    for i in range(k): o=q.normal(size=2)*r*.06*(0<i<k-1); e=r*(1+q.normal()*.03)*(1+.05*np.cos(A*2+q.random()*6)); R.append(np.c_[o[0]+np.cos(A)*e,o[1]+np.sin(A)*e,np.full(len(A),L*i/(k-1))])
    V=np.stack(R); V=np.concatenate([V,V[:,:1]],1); m=M(); grid(m,V,I[mat],uv=np.stack([np.stack([np.r_[A,2*np.pi]*r,np.full(len(A)+1,L*i/(k-1))],1) for i in range(k)]),rnd=q.random(),flip=True)
    for e,s in((V[0][:-1],-1),(V[-1][:-1],1)): m.add(e,[list(range(len(A)))[::s]],[e[::s,:2]],I[end],.35)
    g.merge(m,W)
def palisade_run(S,g,rows,h=2.3,r=.15,lite=False,seed=4):
    """close row of upright logs, their heads rounded and uneven. rows: lists of [x, y, height of the ground]"""
    q=np.random.default_rng(seed)
    if not lite:
        for k in range(4): m=M(); log(m,(0,0,-.35),(0,0,h*(.92+.05*k)),r*(.90+.06*k),'bogwood',9,seed+k); lathe(m,[(r*(.90+.06*k)*.98,h*(.92+.05*k)-.01),(r*.62,h*(.92+.05*k)+.07),(0,h*(.92+.05*k)+.09)],9,I['timber'],rnd=.3); S.lib[f'pale{k}']=('m',m)
    for l in rows:
        l=np.asarray(l,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:2],axis=0),axis=1))]
        if lite:
            for a,b in zip(l[:-1],l[1:]): t=b-a; L=np.hypot(*t[:2]); W=frame(a,(t[0]/L,t[1]/L,0),(-t[1]/L,t[0]/L,0),(0,0,1)); bump(g,W,0,L,-.3,h,r*2,'bogwood',r)
            continue
        n=int(d[-1]/(r*2.02)); s=np.linspace(0,d[-1],n+1); [S.put(f'pale{k}',[T((*[np.interp(v,d,l[:,j]) for j in range(3)],),rz=q.random()*6.28) for i,v in enumerate(s) if (i*7+i//3)%4==k]) for k in range(4)]
def loggate(rows=(),w=5.4,h=3.5,board=None,title=''):
    """two trunks under a lying log, a palisade of logs beside it; board: x, y, turn, ground of a notice board framed in logs"""
    out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b')
        for s in(-1,1): log(g,(s*w/2,0,-.4),(s*w/2,0,h),.27,'bogwood',11,3+s,lite)
        log(g,(-w/2-1.1,0,h+.18),(w/2+1.1,0,h+.26),.23,'bogwood',11,8,lite); palisade_run(S,g,rows,lite=lite)
        for s in(-1,1): [bump(g,E4,*sorted((s*(w/2-.30),s*(w/2-1.45))),z,z+.05,.05,'steel',.0) for z in(.08,1.35)]; [bump(g,E4,s*(w/2-u)-.015,s*(w/2-u)+.015,.08,1.38,.03,'steel',.0) for u in np.arange(.32,1.46,.28 if lite else .095)]
        if board:
            x,y,t,z=board; W=turned(x,y,t+90,z); m=M(); X=((-4.05,-1.86,1.95),(-1.62,1.62,2.35),(1.86,4.05,1.95))
            for u,k in((-4.25,2.55),(-1.74,3.45),(1.74,3.45),(4.25,2.55)): log(m,(u,0,-.4),(u,0,k),.17,'bogwood',9,int(u*9)%50,lite,'pine')
            for a,b,k,c in((-4.7,-1.5,2.62,0),(1.5,4.7,2.62,1),(-2.6,2.5,3.52,2),(-2.35,2.7,3.20,3)): log(m,(a,-.02*c,k),(b,.03,k+.05),.13,'bogwood',9,40+c,lite,'pine')
            for a,b,k in X:
                quad(m,E4,(a,-.06,.42),(b,-.06,.42),(b,-.06,k),(a,-.06,k),'white'); quad(m,E4,(b,.06,.42),(a,.06,.42),(a,.06,k),(b,.06,k),'timber')
                if lite: continue
                for u0,u1,z0,z1 in((a-.06,b+.06,.36,.42),(a-.06,b+.06,k,k+.06),(a-.06,a,.36,k+.06),(b,b+.06,.36,k+.06)): bump(m,E4,u0,u1,z0,z1,.12,'blackmetal',.03)
                for z_ in(.24,k+.22): [rod(m,(u,-.12,z_),(u+.0,.10,z_),.055,'bogwood',6) for u in np.arange(a+.05,b,.125)]
            if not lite:
                from prison import letters
                say=lambda t,x,z,k:[letters(m,E4,c,lambda i,j=j:(x+(j-(len(t)-1)/2)*k*1.02,z,0),k,-.075,'dark',.13) for j,c in enumerate(t) if c!=' ']; say(title+' 안내도',0,2.17,.115)
                for a,b,k in(X[0],X[2]): say(title,(a+b)/2+.14,k-.20,.095); o=M(); lathe(o,[(.0,0),(.045,.05),(.075,.13),(.080,.17)],9,I['maroon']); m.merge(o,T((a+.28,-.09,k-.30))); [bump(m,E4,a+.18,b-(.18 if j%4 else .7),z,z+.018,.006,'steel',-.06) for j,z in enumerate(np.arange(.56,k-.42,.075))]
                r=np.random.default_rng(6); P=np.array([(-1.25,1.60),(-.95,1.85),(.35,1.35),(1.35,.72),(1.22,.60),(.55,.78),(-.55,1.10)]); poly(m,E4,P,-.068,'concrete')
                from shapely.geometry import Point,Polygon
                k_=Polygon(P); [bump(m,E4,x-.022,x+.022,z-.018,z+.018,.012,'pine' if r.random()<.2 else 'greendk',-.068) for x,z in r.uniform([-1.3,.6],[1.4,1.9],(150,2)) if k_.contains(Point(x,z))]
            g.merge(m,W)
        out.append(S)
    return out[0],out[1],[]
def logarch(sign='',w=5.6,h=3.5):
    """gate of round posts in pairs with a low gable of poles and a name board"""
    out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); k=6 if lite else 12; m_='maroon'
        for s in(-1,1): [(rod(g,(s*w/2,y,-.3),(s*w/2,y,h),.155,m_,k),rod(g,(s*w/2,y,h),(s*w/2,y,h+.015),.155,m_,k),rod(g,(s*w/2,y,-.02),(s*w/2,y,.22),.17,'steel',k)) for y in(-.17,.19)]; rod(g,(s*(w/2+.75),0,h-.42),(-s*.04,0,h+.95),.125,m_,k); rod(g,(s*.95,0,h-.55),(s*.95,0,h+.35),.10,m_,k)
        rod(g,(-w/2-.35,0,h-.62),(w/2+.35,0,h-.62),.13,m_,k); box(g,(0,-.16,h-.02),(3.35,.07,.46),.01,I[m_],.6)
        if sign and not lite: from prison import letters; t=[c for c in sign]; n=len(t); [letters(g,E4,c,lambda i,j=j:(-1.18+2.36*j/(n-1),h-.02,0),.30,-.21,'edgewhite',.13) for j,c in enumerate(t) if c!=' ']
        out.append(S)
    return out[0],out[1],[]
def logposts(rows,h=.62,every=1.9,r=.075,mat='timber',ropes=(.74,)):
    """short log posts along paths, white ropes slack between them. rows: lists of [x, y, height of the ground]"""
    S=H.Scene(); a=M(); log(a,(0,0,-.3),(0,0,h),r,mat,8,2,end='pine' if mat=='timber' else mat); S.lib['logpost']=('works',a); X=[]; g=S.g('b')
    for l in rows:
        l=np.array(l,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:2],axis=0),axis=1))]; n=max(1,int(round(d[-1]/every))); s=np.linspace(0,d[-1],n+1); P=np.stack([np.interp(s,d,l[:,k]) for k in range(3)],1); X+=[T(tuple(p),rz=i*1.7) for i,p in enumerate(P)]
        for p,q in zip(P[:-1],P[1:]):
            for z in ropes: c=[p+(q-p)*u+np.array([0,0,h*z-.10*4*u*(1-u)]) for u in(0,.25,.5,.75,1)]; [rod(g,e,f,.012,'edgewhite',3) for e,f in zip(c[:-1],c[1:])]
    S.put('logpost',X); return S,None,[]
# ---------------------------------------------------------------- people of bronze
def bronzes(kind='hearth',seed=3):
    """life-size bronze people in short skirts of hide with long hair. kind: net (two hauling a net), carry (two with a pole on the shoulder), hunter, hearth (a family round a fire), sit"""
    from sdf import S as D
    from landmarks import solid
    from dongnim import person
    lib={}
    def fig(name,lo,hi,f,tris):
        if name not in lib: s=D(lo,hi,.0145); f(s); lib[name]=(solid(s,1.,'bronze',tris//6),solid(s,1.,'bronze',tris))
        return lib[name]
    def hide(s,k=1.):
        x,y,z=(s.P[...,i]/k for i in range(3)); a=np.arctan2(x,-y); ra=np.interp(z,[.54,.80,1.02],[.240,.200,.150]); e=np.hypot(x/ra,y/(ra*.80)); d=np.maximum((e-1)*ra*.80-.007*np.cos(a*11)*np.clip((.9-z)/.3,0,1),np.maximum(.56-z+.022*np.cos(a*7+1),z-1.02)); s.u((d*k).astype(np.float32),.018*k); s.L((-.10*k,-.09*k,1.40*k),(.13*k,-.10*k,1.0*k),.030*k,.034*k,.02*k)
        s.E((0,.050*k,1.615*k),(.112*k,.090*k,.150*k),.02*k); s.L((0,.085*k,1.56*k),(0,.115*k,1.30*k),.082*k,.050*k,.03*k)
    box_=((-.62,-.62,-.02),(.62,.62,1.95))
    def hauler(s): person(s,right=((.26,-.16,1.10),(.10,-.42,.92)),left=((-.24,-.18,1.08),(-.06,-.44,.88)),coat='jacket',step=.16); hide(s)
    def bearer(s): person(s,right=((.27,-.05,1.18),(.16,-.18,1.42)),left=((-.27,.02,1.10),(-.25,-.08,.84)),coat='jacket',step=.14); hide(s)
    def hunter(s): person(s,right=((.29,.02,1.10),(.33,-.10,.86)),left=((-.30,-.04,1.12),(-.38,-.28,1.16)),coat='jacket',step=.05); hide(s)
    def sitter(s):   # one knee up, hands at work before the body
        s.E((0,.06,.22),(.20,.19,.14),.05); s.L((0,.06,.26),(0,.0,.66),.155,.165,.05); s.E((0,-.01,.72),(.215,.125,.10),.04); s.L((0,-.01,.78),(0,-.03,.90),.058,.054); s.E((0,-.035,1.005),(.080,.098,.110),.02); s.E((0,.025,.985),(.108,.092,.140),.02); s.L((0,.07,.93),(0,.10,.66),.080,.050,.03); s.L((0,-.13,1.00),(0,-.14,.975),.012,.016,.01)
        s.L((.12,.02,.18),(.30,-.30,.12),.095,.075); s.L((.30,-.30,.12),(.02,-.40,.06),.068,.048); s.L((-.12,.02,.20),(-.20,-.30,.50),.095,.072); s.L((-.20,-.30,.50),(-.17,-.34,.06),.065,.046); s.L((-.17,-.32,.04),(-.17,-.46,.035),.042,.036)
        for d in(-1,1): s.L((d*.20,-.02,.73),(d*.27,-.17,.50),.056,.048); s.L((d*.27,-.17,.50),(d*.06,-.34,.42),.048,.036); s.E((d*.05,-.36,.42),(.042,.036,.034),.01)
    def child(s): person(s,k=.66,coat='jacket',right=((.24,.0,1.12),(.26,-.10,.90)),left=((-.24,-.05,1.12),(-.16,-.30,1.05))); hide(s,.66)
    F=dict(hauler=(hauler,box_,7000),bearer=(bearer,box_,7000),hunter=(hunter,box_,8000),sitter=(sitter,((-.5,-.6,-.02),(.5,.4,1.30)),6500),child=(child,((-.45,-.45,-.02),(.45,.45,1.35)),4500)); out=[]; turn_=lambda x,y,a:turned(x,y,a)
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); k=4 if lite else 8
        def put(n,W): f,b,t=F[n]; m=fig(n,*b,f,t); S.lib[n]=('m',m[0 if lite else 1]); S.put(n,[W])
        if kind=='net':
            put('hauler',turn_(-1.30,0,62)); put('hauler',turn_(1.30,0,-62)); U=np.linspace(-1,1,7 if lite else 19); V=np.linspace(0,1,4 if lite else 9); P=np.array([[(u*(.92+.10*v),-.16-.30*np.sin(v*2.4)*(1-u*u*.6),.92*(1-v)+.03-.22*(1-u*u)*(1-v)) for u in U] for v in V])
            for i in range(len(V)):
                for j in range(len(U)):
                    for di,dj in((1,1),(1,-1)):
                        if (i+j)%2==0 and i+di<len(V) and 0<=j+dj<len(U) or (i+j)%2==1 and i+di<len(V) and 0<=j+dj<len(U) and not lite: rod(g,P[i,j],P[i+di,j+dj],.008,'bronze',3)
            for r in(P[0],P[-1]): [rod(g,a,b,.016,'bronze',4) for a,b in zip(r[:-1],r[1:])]
        elif kind=='carry': put('bearer',turn_(0,-1.1,0)); put('bearer',turn_(0,1.1,0)); rod(g,(.16,-1.75,1.47),(.16,1.55,1.47),.035,'bronze',k); [lathe(g,[(.02,1.45),(.14,1.30),(.17,1.05),(.10,.82),(0,.78)][::-1],k+4,I['bronze'],c=(.16,y,0)) for y in(.0,)]
        elif kind=='hearth':
            for t in(35,150,255): p=np.radians(t); put('sitter',turn_(np.cos(p)*1.35,np.sin(p)*1.35,t-90))
            put('child',turn_(np.cos(1.6)*1.75,np.sin(1.6)*1.75,-5)); put('hunter',turn_(np.cos(5.5)*1.9,np.sin(5.5)*1.9,235)); c,s_=np.cos(np.radians(235)),np.sin(np.radians(235)); x,y=np.cos(5.5)*1.9+(-.38*c+.30*s_),np.sin(5.5)*1.9+(-.38*s_-.30*c); rod(g,(x,y,.0),(x,y,2.0),.020,'bronze',k); lathe(g,[(.05,2.0),(.035,2.10),(0,2.24)],k,I['bronze'],c=(x,y,0))
            for i in range(13): p=i/13*2*np.pi; b=M(); lathe(b,[(.13,-.05),(.15,.05),(.09,.12),(0,.13)],7,I['fieldstone'],smooth=False,rnd=q.random()); g.merge(b,T((np.cos(p)*.55,np.sin(p)*.55,0),rz=q.random()*6,s=(1.1,.8,1)))
            for i in range(9): p=i/9*2*np.pi; rod(g,(np.cos(p)*.34,np.sin(p)*.34,.02),(-np.cos(p)*.04,-np.sin(p)*.04,.40),.026,'bark',5)
        elif kind=='hunter': put('hunter',turn_(0,0,0)); lathe(g,[(0,.62),(.07,.70),(.085,.86),(.045,1.02),(.018,1.14)],k+2,I['bronze'],sx=1.,sy=.7,c=(-.38,-.29,0))
        else: put('sitter',turn_(0,0,0)); lathe(g,[(.03,-.05),(.13,.10),(.17,.28),(.155,.30),(.10,.12)],k+4,I['bronze'],c=(.06,-.68,0))
        out.append(S)
    return out[0],out[1],[]
def lodge(w=11.,d=9.,h=3.1,top=5.6,doors=(0.,)):
    """one-storey keeper's house: boarded walls on a low plinth under four slopes of brown sheet"""
    out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b')
        for W,l,front in((T((-w/2,-d/2,0)),w,1),(frame((w/2,-d/2,0),(0,1.,0),(-1.,0,0),UP3),d,0),(frame((w/2,d/2,0),(-1.,0,0),(0,-1.,0),UP3),w,0),(frame((-w/2,d/2,0),(0,-1.,0),(1.,0,0),UP3),d,0)):
            quad(g,W,(0,0,.45),(l,0,.45),(l,0,h),(0,0,h),'timber'); bump(g,W,-.06,l+.06,-.5,.45,.06,'granite'); D_=[l/2+x for x in doors] if front else []
            if lite: continue
            [bump(g,W,x-.012,x+.012,.45,h,.018,'bogwood') for x in np.arange(.2,l,.24)]; [bump(g,W,x-.09,x+.09,.45,h,.05,'maroon') for x in(.09,l-.09)]
            for x in D_: bump(g,W,x-.95,x+.95,.0,2.35,.07,'maroon'); quad(g,W,(x-.85,-.08,.05),(x+.85,-.08,.05),(x+.85,-.08,2.25),(x-.85,-.08,2.25),'glass'); bump(g,W,x-.03,x+.03,.05,2.25,.10,'maroon')
            for x in np.arange(1.7,l-1.2,2.6):
                if any(abs(x-u)<2.0 for u in D_): continue
                bump(g,W,x-.78,x+.78,1.05,2.35,.07,'maroon'); quad(g,W,(x-.70,-.08,1.13),(x+.70,-.08,1.13),(x+.70,-.08,2.27),(x-.70,-.08,2.27),'glass'); bump(g,W,x-.025,x+.025,1.13,2.27,.09,'maroon')
        hipped(g,-w/2,w/2,-d/2,d/2,h,top,lite,.9,.24,(-(w-d)/2,(w-d)/2,0),'roofbrown'); out.append(S)
    return out[0],out[1],[]
def brook(line,w=2.4,seed=7,ends=()):
    """dry bed of a small stream: stones of all sizes along both edges and in the bed. line: [x, y, height of the ground]"""
    S=H.Scene(); q=np.random.default_rng(seed); g=S.g('b'); l=np.asarray(line,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:2],axis=0),axis=1))]
    for k in range(4):
        m=M(); A=np.arange(9)/9*2*np.pi; R=1+q.normal(size=(4,9))*.11; rows=[np.c_[np.cos(A)*R[i]*a,np.sin(A)*R[i]*a*.78,np.full(9,z)+q.normal(size=9)*.05] for i,(a,z) in enumerate(((.9,-.25),(1.,.12),(.80,.42),(.36,.58)))]; V=np.stack(rows); V=np.concatenate([V,V[:,:1]],1); grid(m,V,I['searock' if k%2 else 'slabrock'],smooth=False,rnd=q.random(),flip=True); m.add(rows[-1],[list(range(9))],None,I['searock' if k%2 else 'slabrock'],.5); S.lib[f'cobble{k}']=('works',m)
    X=[[] for _ in range(4)]
    for s in np.arange(.4,d[-1]-.2,.36):
        p=np.array([np.interp(s,d,l[:,k]) for k in range(3)]); e=np.array([np.interp(s+.2,d,l[:,k])-np.interp(s-.2,d,l[:,k]) for k in range(2)]); e/=np.linalg.norm(e); n=np.array([-e[1],e[0]])
        for o,z in((w/2,(.12,.34)),(-w/2,(.12,.34)),(q.uniform(-.8,.8)*w/2,(.07,.20)),(q.uniform(-.8,.8)*w/2,(.05,.13))):
            if q.random()<.30: continue
            k=q.uniform(*z); c=p[:2]+n*(o+q.normal()*.18); X[q.integers(4)].append(T((c[0],c[1],p[2]+.01),rz=q.random()*6.28,s=(k*q.uniform(.8,1.5),k,k*q.uniform(.7,1.1))))
    [S.put(f'cobble{k}',x) for k,x in enumerate(X) if x]; rod(g,(*l[0,:2],l[0,2]-.3),(*l[0,:2],l[0,2]-.25),.03,'fieldstone',4)
    for x,y,a,L in ends: W=turned(x,y,a,float(l[np.argmin(np.hypot(l[:,0]-x,l[:,1]-y)),2])); [box(g,(u,0,.12),(L/6-.03,1.3,.10),0,I['timber'],q.random(),T=W) for u in np.linspace(-L/2+L/12,L/2-L/12,6)]
    return S,None,[]
# ---------------------------------------------------------------- museum
def seams(g,A,B,C,D,lite,mat='seamgrey',gap=.62):
    """plane of sheet metal between the eave A-B and the top D-C, a standing seam every gap metres down the slope"""
    A,B,C,D=(np.asarray(p,float) for p in(A,B,C,D)); n=np.cross(B-A,D-A); n/=np.linalg.norm(n); u=(B-A)/np.linalg.norm(B-A); v=np.cross(n,u); P=np.array([A,B,C,D]) if np.linalg.norm(C-D)>1e-3 else np.array([A,B,C]); q=np.c_[(P-A)@u,(P-A)@v]; g.add(P,[list(range(len(P)))],[q],I[mat],.5)
    if lite: return
    L=np.linalg.norm(B-A); k=int(L/gap)
    lines=[(q[1],q[2]),(q[2],q[3]) if len(P)==4 else None,(q[-1],q[0])]
    for i in range(1,k):
        x=L*i/k; H_=[a[1]+(x-a[0])/(b[0]-a[0])*(b[1]-a[1]) for e in lines if e for a,b in(e,) if abs(b[0]-a[0])>1e-6 and min(a[0],b[0])-1e-6<=x<=max(a[0],b[0])+1e-6]
        if not H_ or max(H_)<.3: continue
        y=max(H_); a=A+u*x; b=a+v*y; s=u*.016; t=n*.042; g.add([a-s,a+s,b+s,b-s,a-s+t,a+s+t,b+s+t,b-s+t],[[0,4,7,3],[5,1,2,6],[4,5,6,7],[0,1,5,4]],None,I[mat],.45)
def hipped(g,x0,x1,y0,y1,z,top,lite,over=.8,fascia=.34,ridge=None,mat='seamgrey'):
    """four slopes over a box whose walls end at z. ridge: (x0, x1, y) of the ridge, else a point in the middle"""
    X0,X1,Y0,Y1=x0-over,x1+over,y0-over,y1+over; r0,r1,ry=ridge or ((x0+x1)/2,(x0+x1)/2,(y0+y1)/2); f=z+fascia; A=[(X0,Y0,f),(X1,Y0,f),(X1,Y1,f),(X0,Y1,f)]; P,Q=(r0,ry,top),(r1,ry,top)
    seams(g,A[0],A[1],Q,P,lite,mat); seams(g,A[1],A[2],Q,Q,lite,mat); seams(g,A[2],A[3],P,Q,lite,mat); seams(g,A[3],A[0],P,P,lite,mat); eaves(g,A,f,fascia,over)
def eaves(g,A,f,t,over):
    """dark board along an eave and the plane under it"""
    for a,b in zip(A,A[1:]+A[:1]): g.add([(a[0],a[1],f-t),(b[0],b[1],f-t),(b[0],b[1],f+.02),(a[0],a[1],f+.02)],[[0,1,2,3]],None,I['blackmetal'],.5)
    g.add([(p[0],p[1],f-t) for p in A[::-1]],[[0,1,2,3]],None,I['slate'],.4)
def skirt(g,x0,x1,y0,y1,z0,inner,z1,lite,sides='fbl',over=.8,fascia=.34):
    """lean-to roof round a higher hall; inner: the walls it ends against"""
    X0,X1,Y0,Y1=x0-over,x1+over,y0-over,y1+over; a0,a1,b0,b1=inner; f=z0+fascia; A=[(X0,Y0,f),(X1,Y0,f),(X1,Y1,f),(X0,Y1,f)]; B=[(a0,b0,z1),(a1,b0,z1),(a1,b1,z1),(a0,b1,z1)]
    for i,s in enumerate('frbl'):
        if s in sides: j=(i+1)%4; seams(g,A[i],A[j],B[j],B[i],lite)
    eaves(g,A,f,fascia,over)
def barrel(g,x0,x1,y0,y1,z,rise,lite,along='y',over=.7,fascia=.42,mat='seamgrey'):
    """curved metal roof: a shallow arc across, dark edges on both ends"""
    n=6 if lite else 16; a=(x1-x0 if along=='y' else y1-y0)/2+over; c=(x0+x1)/2 if along=='y' else (y0+y1)/2; lo,hi=(y0,y1) if along=='y' else (x0,x1); lo-=over; hi+=over; R=(a*a+rise*rise)/(2*rise); t=np.linspace(-1,1,n+1)*np.arcsin(a/R); U,Z=np.sin(t)*R,z+rise-R+np.cos(t)*R
    pos=lambda u,v,w:(c+u,v,w) if along=='y' else (v,c+u,w); s=1 if along=='y' else -1
    for i in range(n): q=[pos(U[i],lo,Z[i]),pos(U[i+1],lo,Z[i+1]),pos(U[i+1],hi,Z[i+1]),pos(U[i],hi,Z[i])]; g.add(q[::s],[[0,1,2,3]],None,I[mat],.5,True); g.add([(p[0],p[1],p[2]-fascia) for p in q[::-s]],[[0,1,2,3]],None,I['slate'],.4)
    for v,k in((lo,1),(hi,-1)):
        for i in range(n): q=[pos(U[i],v,Z[i]-fascia),pos(U[i+1],v,Z[i+1]-fascia),pos(U[i+1],v,Z[i+1]+.03),pos(U[i],v,Z[i]+.03)]; g.add(q[::s*k],[[0,1,2,3]],None,I['blackmetal'],.5)
    for u,k in((0,-1),(n,1)): q=[pos(U[u],lo,Z[u]-fascia),pos(U[u],hi,Z[u]-fascia),pos(U[u],hi,Z[u]+.03),pos(U[u],lo,Z[u]+.03)]; g.add(q[::s*k],[[0,1,2,3]],None,I['blackmetal'],.5)
    if lite: return
    for v in np.arange(lo+.7,hi-.2,.7): sweep(g,[(-.016,0),(.016,0),(.016,.045),(-.016,.045)],[pos(p,v,w) for p,w in zip(U,Z)],I[mat],up=(0,0,1),cap=False,rnd=.45)
    return U,Z
def screenblock(S,g,W,x0,x1,z0,z1,lite):
    """wall of pierced concrete blocks"""
    quad(g,W,(x0,.16,z0),(x1,.16,z0),(x1,.16,z1),(x0,.16,z1),'dark')
    k=.20; nx,nz=max(1,int(round((x1-x0)/k))),max(1,int(round((z1-z0)/k))); a,b=(x1-x0)/nx,(z1-z0)/nz; f=.052
    if lite: quad(g,W,(x0,.05,z0),(x1,.05,z0),(x1,.05,z1),(x0,.05,z1),'concrete'); return
    [bump(g,W,x0+a*i-f/2,x0+a*i+f/2,z0,z1,.16,'concrete',.16,cap=False) for i in range(nx+1)]; [bump(g,W,x0,x1,z0+b*j-f/2,z0+b*j+f/2,.155,'concrete',.16) for j in range(nz+1)]
    for i in range(nx):
        for j in range(nz):
            c=np.array([x0+a*(i+.5),z0+b*(j+.5)]); [poly(g,W,[(c[0]+sx*(a/2-f/2),c[1]+sz*(b/2-f/2)),(c[0]+sx*(a/2-f/2-.045),c[1]+sz*(b/2-f/2)),(c[0]+sx*(a/2-f/2),c[1]+sz*(b/2-f/2-.045))],.02,'concrete') for sx in(-1,1) for sz in(-1,1)]
def _porch(S,g,x0,x1,y0,floor,head,lite,sign,ramp,steps=5):
    """glazed way in under a deep dark canopy, screens of pierced block on both sides, broad steps and a walled ramp before it"""
    y1=0.; W=T((0,y0,0)); k=.9; box(g,((x0+x1)/2,(y0+y1)/2,floor/2-.3),(x1-x0,y1-y0,floor+.6),0,I['granite'],.5)
    for s,x in((-1,x0),(1,x1)): V=frame((x,y1 if s<0 else y0,0),(0,s,0),(-s,0,0),(0,0,1)); screenblock(S,g,V,0,y1-y0,floor,head,lite)
    a,b=x0+.35,x1-1.7; G=T((0,y0+.55,0)); quad(g,G,(a,0,floor),(b,0,floor),(b,0,head),(a,0,head),'glass'); n=max(3,int(round((b-a)/1.12))); X=np.linspace(a,b,n+1); [bump(g,G,x-.04,x+.04,floor,head,.10,'blackmetal') for x in X]; [bump(g,G,a,b,z-.04,z+.04,.09,'blackmetal') for z in(floor+.04,floor+2.12,head-.04)]
    if not lite: [bump(g,G,(p+q)/2+e*.09-.018,(p+q)/2+e*.09+.018,floor+.8,floor+1.35,.14,'steel') for p,q in zip(X[1:-1:2],X[2::2]) for e in(-1,1)]
    screenblock(S,g,T((0,y0+.3,0)),b+.05,x1-.02,floor,head,lite); O=.75; A=[(x0-O,y0-1.1),(x1+O,y0-1.1),(x1+O,.3),(x0-O,.3)]; lo,hi=head,head+.78; e=.32
    for i in range(4):
        p,q=A[i],A[(i+1)%4]; c=np.array([(x0+x1)/2,(y0+.2)/2]); f=lambda t:tuple(np.array(t)+np.sign(c-np.array(t))*e); g.add([(*f(p),lo),(*f(q),lo),(*q,hi),(*p,hi)],[[0,1,2,3]],None,I['signbg'],.5)
        if not lite and i<3: L=np.linalg.norm(np.array(q)-p); [g.add([(*(np.array(f(p))+(np.array(f(q))-f(p))*t+s_*(np.array(q)-p)/L*.014),lo) for s_ in(-1,1)]+[(*(np.array(p)+(np.array(q)-p)*t+s_*(np.array(q)-p)/L*.014),hi+.0) for s_ in(1,-1)],[[0,1,2,3]],None,I['slate'],.2) for t in np.arange(.6,L,.6)/L]
    g.add([(*p,hi) for p in A],[[0,1,2,3]],None,I['seamgrey'],.5); g.add([(p[0]+np.sign(c[0]-p[0])*e,p[1]+np.sign(c[1]-p[1])*e,lo) for p in A[::-1]],[[0,1,2,3]],None,I['slate'],.4)
    r0,r1=ramp[0],ramp[1]; sx1=r0-.05; t=.34; h=floor/steps
    for i in range(steps): z=floor-h*(i+1)+h; yy=y0-t*(i+1); box(g,((x0+sx1)/2,(y0-t*i+yy)/2,(z-h)/2-.15),(sx1-x0,t,z-h+.3),0,I['granite'],.35+.06*(i%3)) if z-h>.01 else None
    box(g,((x0+sx1)/2,y0-.6-.0,floor-.10),(sx1-x0,1.2,.20),0,I['granite'],.5); box(g,(x0-.10,y0-t*steps/2-.35,floor/2+.06),(.36,t*steps+.9,floor+.36),.02,I['granite'],.6)
    L=ramp[2]; q0=np.array([(y0-.2,floor+.42),(y0-.2,-.4),(y0-L,-.4),(y0-L,.62)])
    for x in(r0,r1): F=frame((x,0,0),(0,1.,0),(-1.,0,0),(0,0,1)); B=frame((x+.22,0,0),(0,-1.,0),(1.,0,0),(0,0,1)); poly(g,F,q0,0,'granite'); poly(g,B,q0*[-1,1],0,'granite'); g.add([(x,y0-L,.62),(x+.22,y0-L,.62),(x+.22,y0-.2,floor+.42),(x,y0-.2,floor+.42)],[[0,1,2,3]],None,I['granite'],.6); quad(g,T((0,y0-L,0)),(x,0,-.4),(x+.22,0,-.4),(x+.22,0,.62),(x,0,.62),'granite')
    g.add([(r0+.2,y0-L,.03),(r1,y0-L,.03),(r1,y0,floor),(r0+.2,y0,floor)],[[0,1,2,3]],None,I['granite'],.4)
    if sign:
        W=T((0,y0+.42,0)); bump(g,W,a+.30,a+2.45,floor+.55,floor+1.75,.06,'maroon')
        if not lite: from prison import letters; u,v=sign; c=a+1.375; letters(g,W,u,lambda i:(c-.26+.26*i,floor+1.42,0),.20,-.075,'yellow',.13); letters(g,W,v,lambda i:(c-.78+1.56*i/(len(v)-1),floor+1.05,0),.18,-.075,'yellow',.13)
def _museum(sign,lite):
    S=H.Scene(); g=S.g('b'); br='ashbrick'; lo=-.8; e=4.0; w=lambda p,q,z0,z1,o=():wall(g,frame((*p,0),(*(np.array(q)-p)/np.linalg.norm(np.array(q)-p),0),(-(q[1]-p[1])/np.linalg.norm(np.array(q)-p),(q[0]-p[0])/np.linalg.norm(np.array(q)-p),0),UP3),0,float(np.linalg.norm(np.array(q)-p)),z0,z1,list(o),br,.22)
    slot=lambda W,x,z,a=1.7,b=.42:(bump(g,W,x-a/2-.05,x+a/2+.05,z-b/2-.05,z+b/2+.05,.05,'blackmetal'),quad(g,W,(x-a/2,-.06,z-b/2),(x+a/2,-.06,z-b/2),(x+a/2,-.06,z+b/2),(x-a/2,-.06,z+b/2),'glass'))
    # outer walls, seen counter-clockwise
    for p,q in(((0,0),(13.9,0)),((24.2,0),(50.8,0)),((63.9,-.7),(72.9,-.7)),((72.9,-.7),(72.9,11.3)),((73.2,11.3),(73.2,33.8)),((73.2,33.8),(47,33.8)),((47,33.8),(47,34)),((47,34),(0,34)),((0,34),(0,0))): w(p,q,lo,e)
    [slot(E4,x,1.9) for x in(3.2,9.4)]; [slot(E4,x,2.2,1.2,.34) for x in(31.,46.6)]; [slot(T((0,-.7,0)),x,2.2,1.2,.34) for x in(67.2,)]; [slot(frame((0,34,0),(0,-1.,0),(1.,0,0),UP3),x,2.) for x in(6,14,22,29)]; [slot(frame((73.2,0,0),(0,1.,0),(-1.,0,0),UP3),x,2.2,1.4,.4) for x in(15,21,27)]; [slot(frame((73,34,0),(-1.,0,0),(0,-1.,0),UP3),x,2.2,1.4,.4) for x in(6,13,20,33,40,52,62)]
    # west hall: a high room under four slopes, a lower ring of rooms round it
    skirt(g,0,32.5,0,34,e,(5.5,30.5,4.5,29.5),6.35,lite,'frbl'); [w(p,q,5.6,7.5) for p,q in(((5.5,4.5),(30.5,4.5)),((30.5,4.5),(30.5,29.5)),((30.5,29.5),(5.5,29.5)),((5.5,29.5),(5.5,4.5)))]; hipped(g,5.5,30.5,4.5,29.5,7.5,12.0,lite,.95,.36)
    # rooms along the front under two slopes, a square garden behind them
    f=e+.34; c=(36.9,45.3,14.1,21.7); seams(g,(33.3,-.8,f),(73.8,-.8,f),(73.8,7.6,6.7),(30.,7.6,6.7),lite); seams(g,(73.8,c[2],f+.5),(32.6,c[2],f+.5),(30.,7.6,6.7),(73.8,7.6,6.7),lite)   # runs into the slope of the west hall along a valley
    g.add([(33.3,-.8,f-.34),(73.8,-.8,f-.34),(73.8,-.8,f+.02),(33.3,-.8,f+.02)],[[0,1,2,3]],None,I['signbg'],.5); g.add([(33.3,.3,f-.34),(73.8,.3,f-.34),(73.8,-.8,f-.34),(33.3,-.8,f-.34)],[[0,1,2,3]],None,I['slate'],.4)
    P=[(-.8,f-.34),(-.8,f),(7.6,6.7),(c[2],f+.5),(c[2],f-.34)]; F=frame((73.8,0,0),(0,1.,0),(-1.,0,0),UP3); poly(g,F,[(p,z) for p,z in P[1:4]]+[(c[2],e),(-.7,e)],.9,br); [poly(g,F,[(a,z-.34),(b,y-.34),(b,y+.02),(a,z+.02)],0,'signbg') for (a,z),(b,y) in zip(P[1:3],P[2:4])]
    for p,q in(((c[0],c[2]),(c[0],c[3])),((c[0],c[3]),(c[1],c[3])),((c[1],c[3]),(c[1],c[2])),((c[1],c[2]),(c[0],c[2]))): W=frame((*p,0),(*(np.array(q)-p)/np.linalg.norm(np.array(q)-p),0),(-(q[1]-p[1])/np.linalg.norm(np.array(q)-p),(q[0]-p[0])/np.linalg.norm(np.array(q)-p),0),UP3); L=float(np.linalg.norm(np.array(q)-p)); quad(g,W,(0,0,-.2),(L,0,-.2),(L,0,3.2),(0,0,3.2),'glass'); bump(g,W,0,L,3.2,5.0,.05,'blackmetal'); lite or [bump(g,W,x-.04,x+.04,-.2,3.2,.08,'blackmetal') for x in np.linspace(0,L,6)]
    # two curved roofs behind, one across the other; a lean-to along the east side
    for p,q in(((47,10.5),(66,10.5)),((66,10.5),(66,34)),((66,34),(47,34)),((47,34),(47,10.5))): w(p,q,3.6,6.1)
    U=np.linspace(-1,1,13); [poly(g,W,[(u*9.5,6.0+3.3*(1-u*u)) for u in U],.0,br) for W in(T((56.5,10.5,0)),frame((56.5,34,0),(-1.,0,0),(0,-1.,0),UP3))]
    barrel(g,47,66,10.5,34,6.1,3.9,lite,'y',.8); w((33,34),(47,34),3.6,5.0); w((47,21.9),(33,21.9),3.6,5.0); poly(g,frame((33,27.95,0),(0,-1.,0),(1.,0,0),UP3),[(u*6.05,4.9+2.3*(1-u*u)) for u in U],0,br); barrel(g,33.4,46.6,21.9,34,5.0,2.9,lite,'x',.7)
    seams(g,(74.,11.4,f),(74.,34.6,f),(66,34.6,6.1),(66,11.4,6.1),lite); g.add([(74.,11.4,f-.34),(74.,34.6,f-.34),(74.,34.6,f+.02),(74.,11.4,f+.02)],[[0,1,2,3]],None,I['signbg'],.5); poly(g,frame((74.,34.6,0),(-1.,0,0),(0,-1.,0),UP3),[(0,e-.1),(8,e-.1),(8,6.1),(0,f)],.5,br); poly(g,T((66,11.4,0)),[(0,e-.1),(8,e-.1),(8,f),(0,6.1)],.3,br)
    _porch(S,g,14.,24.2,-4.1,.75,3.75,lite,sign,(22.6,25.4,6.4)); _porch(S,g,50.8,63.9,-3.,.75,3.75,lite,None,(61.6,64.2,5.6))
    for m in S.m.values(): m.v=[np.asarray(v,float)-MID for v in m.v]
    return S
MID=np.array([36.5,14.,0])   # the plan is drawn from its corner, the maker stands in the middle
def lowmuseum(sign=None):
    """museum of one storey in thin brown brick: a square hall under two tiers of grey metal roof, rooms round a garden, curved roofs behind"""
    return _museum(sign,True),_museum(sign,False),[pt('jeonsisil',-18.5,-14.95,8.0,(0,-.4,.9)),pt('chulipgu',-18.,-19.2,4.1),pt('kumeong-byeokdol',-12.2,-16.,2.4,(1.,0,0))]
# ---------------------------------------------------------------- classroom, shade
def classroom(sign=''):
    """low workshop: a concrete portal beside a block clad in dark battens, a white-roofed bar behind, lanterns on the flat roof"""
    out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); c='concrete'
        def block(x0,x1,y0,y1,z,mat=c,roof='white',lip=.30):
            for W,l in((T((x0,y0,0)),x1-x0),(frame((x1,y0,0),(0,1.,0),(-1.,0,0),UP3),y1-y0),(frame((x1,y1,0),(-1.,0,0),(0,-1.,0),UP3),x1-x0),(frame((x0,y1,0),(0,-1.,0),(1.,0,0),UP3),y1-y0)): quad(g,W,(0,0,-.6),(l,0,-.6),(l,0,z),(0,0,z),mat); lite or bump(g,W,-.04,l+.04,z-.22,z+.04,.05,'steel',.04)
            g.add([(x0+lip,y0+lip,z-.12),(x1-lip,y0+lip,z-.12),(x1-lip,y1-lip,z-.12),(x0+lip,y1-lip,z-.12)],[[0,1,2,3]],None,I[roof],.5)
            for a,b in zip([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(x1,y0),(x1,y1),(x0,y1),(x0,y0)]): f=lambda p:(p[0]+(lip if p[0]==x0 else -lip),p[1]+(lip if p[1]==y0 else -lip)); g.add([(*a,z),(*b,z),(*f(b),z),(*f(a),z)],[[0,1,2,3]],None,I['steel'],.5); g.add([(*f(a),z),(*f(b),z),(*f(b),z-.12),(*f(a),z-.12)],[[0,1,2,3]],None,I['steel'],.3)
        block(0,9,.35,9.5,5.2); block(-14,8,8.5,17,5.5); block(-1,8,17,18.7,3.); block(-12,0,3.2,8.5,3.9,roof='slate'); block(-6,-1.7,3.6,8.2,5.); block(-11.7,-8.8,5.8,8.4,5.1)
        # battens on the street side in a concrete frame that stands proud
        for u,v,z0,z1 in((0,.36,-.6,5.5),(8.7,9.06,-.6,5.5),(0,9.06,5.2,5.55)): bump(g,E4,u,v,z0,z1,.45,c,.40)
        quad(g,E4,(.3,.20,-.6),(8.8,.20,-.6),(8.8,.20,5.25),(.3,.20,5.25),'dark'); lite or [bump(g,E4,.36,8.7,z,z+.14,.14,'timber',.20) for z in np.arange(.05,5.1,.20)]
        # portal: two piers and a deep lintel, glass set back in its shade
        for u,v,z0,z1 in((-8.4,-7.5,-.6,3.1),(-.5,.0,-.6,3.1),(-8.4,.0,3.1,4.35)): bump(g,E4,u,v,z0,z1,3.3,c,3.3)
        quad(g,E4,(-7.5,2.6,0),(-.5,2.6,0),(-.5,2.6,3.1),(-7.5,2.6,3.1),'glass'); g.add([(-7.5,0,.03),(-.5,0,.03),(-.5,2.6,.03),(-7.5,2.6,.03)],[[0,1,2,3]],None,I['granite'],.5); g.add([(-7.5,0,3.09),(-7.5,2.6,3.09),(-.5,2.6,3.09),(-.5,0,3.09)],[[0,1,2,3]],None,I['white'],.5)
        if not lite:
            [bump(g,E4,x-.04,x+.04,0,3.1,.09,'greendk',2.6) for x in np.linspace(-7.5,-.5,8)]; [bump(g,E4,-7.5,-.5,z-.04,z+.04,.09,'greendk',2.6) for z in(.05,2.3,3.05)]
            for W,X,z in((frame((9,.35,0),(0,1.,0),(-1.,0,0),UP3),(3,6),1.5),(frame((8,17,0),(-1.,0,0),(0,-1.,0),UP3),(11,14,17,20),1.5),(frame((-14,17,0),(0,-1.,0),(1.,0,0),UP3),(2.5,6),1.5),(T((-14,8.5,0)),(.9,),1.5)): [(bump(g,W,x-.95,x+.95,z-.75,z+.75,.04,'blackmetal'),quad(g,W,(x-.87,-.05,z-.67),(x+.87,-.05,z-.67),(x+.87,-.05,z+.67),(x-.87,-.05,z+.67),'glass'),bump(g,W,x-.03,x+.03,z-.7,z+.7,.07,'blackmetal')) for x in X]
            if sign: from prison import letters; n=len(sign); letters(g,E4,sign,lambda i:(-4.4+(i-(n-1)/2)*.62,3.46,0),.50,-.05,'rail',.13)
        out.append(S)
    return out[0],out[1],[]
def shade(line,w=2.6,h=2.7,every=2.8):
    """thin flat roof on slim posts along a curved line. line: [x, y, height of the ground]"""
    S=H.Scene(); g=S.g('b'); l=np.array(line,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:2],axis=0),axis=1))]; at=lambda s:np.array([np.interp(s,d,l[:,k]) for k in range(3)]); s=np.linspace(0,d[-1],max(2,int(d[-1]/1.2)+1)); P=np.stack([at(u) for u in s]); D=np.gradient(P[:,:2],axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; N=np.c_[-D[:,1],D[:,0]]; z=P[:,2].mean()+h; e=lambda o,t:np.c_[P[:,:2]+N*o,np.full(len(P),z+t)]
    grid(g,np.stack([e(-w/2,0),e(-w/2,.2),e(w/2,.2),e(w/2,0),e(-w/2,0)]),I['blackmetal'],smooth=False,flip=True)
    for i in(0,-1): q=[e(-w/2,0)[i],e(w/2,0)[i],e(w/2,.2)[i],e(-w/2,.2)[i]]; g.add(q[::1 if i==0 else -1],[[0,1,2,3]],None,I['blackmetal'],.5)
    n=max(1,int(round(d[-1]/every)))
    for u in np.linspace(.3,d[-1]-.3,n+1):
        p=at(u); j=int(np.argmin(abs(s-u)))
        for o in(-w*.36,w*.36): x,y=p[:2]+N[j]*o; rod(g,(x,y,p[2]-.3),(x,y,z),.05,'blackmetal',8)
    return S,None,[]
# ---------------------------------------------------------------- greenhouses
def vinyl(rows,seed=8):
    """rows of plastic greenhouses side by side. rows: [x, y, height of the ground, length, width, turn, number of tunnels, cover]; cover: 0 clear film, 1 silver blanket, 2 black net"""
    out=[]
    for lite in(1,0):
        S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); n=6 if lite else 12
        for x,y,z,l,w,a,k,c in rows:
            W0=turned(x,y,a,z); b=w/k; mat=('canvas','sheetgrey','slate')[int(c)]
            for i in range(int(k)):
                W=W0@T((0,-w/2+b*(i+.5),0)); t=np.linspace(0,np.pi,n+1); Y=np.cos(t)*b*.485; Z=np.clip(np.sin(t),0,1)**.62*min(2.9,b*.48)+.0; r=q.uniform(.3,.7); m=M(); X=np.linspace(-l/2,l/2,2 if lite else max(2,int(l/6)+1))
                grid(m,np.stack([np.c_[np.full(n+1,v),Y,Z] for v in X]),I[mat],rnd=r,flip=False); P=np.c_[Y,Z]
                for s in(-1,1): m.add(np.c_[np.full(n+1,s*l/2),Y,Z],[list(range(n+1))[::s]],[P[::s]],I['canvas'],r)
                if not lite:
                    for v in np.arange(-l/2+.4,l/2,2.4): sweep(m,[(-.02,0),(.02,0),(.02,.03),(-.02,.03)],np.c_[np.full(n+1,v),Y*1.004,Z*1.004],I['steel'],up=(1.,0,0),cap=False,rnd=.4)
                    for s in(-1,1): box(m,(s*(l/2+.02),0,1.0),(.05,1.3,2.0),0,I['steel'],.6); box(m,(s*(l/2+.05),0,1.0),(.03,1.12,1.86),0,I['canvas'],.3)
                g.merge(m,W)
        out.append(S)
    return out[0],out[1],[]
MAKE=dict(pithut=pithut,hutframe=hutframe,rocktunnel=rocktunnel,loggate=loggate,logarch=logarch,logposts=logposts,bronzes=bronzes,lodge=lodge,brook=brook,lowmuseum=lowmuseum,vinyl=vinyl,classroom=classroom,shade=shade)
