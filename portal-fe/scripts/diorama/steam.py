"""Steam locomotives: the rusted hulk of a 4-8-2 with its torn jacket, bullet holes and stripped running gear, and a painted 2-8-2 with its tender and a coach.
Makers follow landmarks.py: local axes front = -Y (the smokebox), x right, z up, metres, z=0 the top of the rails, returning (far, near, parts).
Sheet iron is drawn with skin(), which cuts holes and ragged edges out of a curved surface, so what lies behind them shows."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod
from garden import curve, unit
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
R_='rustiron'
# ---------------------------------------------------------------- sheet metal
def skin(g,F,U,V,mat,keep=None,out=1,rnd=.5,smooth=True):
    """surface F(u,v) over the grid U x V. keep(u,v): where it is negative the sheet is cut away, along a line and not along the cells"""
    u,v=np.meshgrid(U,V,indexing='ij'); P=F(u,v); f=keep(u,v) if keep else np.ones(u.shape); A,B=u.shape; Q=[p for p in P.reshape(-1,3)]; f=f.ravel(); cut={}; C=[]
    if keep:
        def mid(a,b):
            k=(a,b) if a<b else (b,a)
            if k not in cut:
                t=f[a]/(f[a]-f[b]); ua,ub=u.ravel()[[a,b]]; va,vb=v.ravel()[[a,b]]; cut[k]=len(Q); Q.append(F(np.array(ua+(ub-ua)*t),np.array(va+(vb-va)*t)).reshape(3))
            return cut[k]
    for i in range(A-1):
        for j in range(B-1):
            q=[i*B+j,(i+1)*B+j,(i+1)*B+j+1,i*B+j+1]; s=[f[a]>0 for a in q]
            if not any(s): continue
            if not all(s):
                w=[]
                for a,b,x,y in zip(q,q[1:]+q[:1],s,s[1:]+s[:1]):
                    if x: w.append(a)
                    if x!=y: w.append(mid(a,b))
                q=w
                if len(q)<3: continue
                C+=[[q[0],q[k],q[k+1]] for k in range(1,len(q)-1)]
            else: C.append(q)
    if not C: return
    used=sorted({a for c in C for a in c}); ix={a:i for i,a in enumerate(used)}; g.add(np.array([Q[a] for a in used]),[[ix[a] for a in (c if out>0 else c[::-1])] for c in C],None,I[mat],rnd,smooth)
def sheet(g,F,U,V,mat,keep=None,rnd=.5,t=.012):
    """a plate seen from both sides"""
    skin(g,F,U,V,mat,keep,1,rnd); skin(g,F,U,V,mat,keep,-1,rnd*.8)
def ragged(c,r,seed,k=(1.,1.),n=11,jag=.34):
    """distance outside a torn hole round c with radius r, stretched by k"""
    w=1+np.random.default_rng(seed).uniform(-jag,jag,n); w=np.r_[w,w[:1]]; a0=np.linspace(-np.pi,np.pi,n+1)
    def f(u,v): x,y=(u-c[0])/k[0],(v-c[1])/k[1]; return np.hypot(x,y)-r*np.interp(np.arctan2(y,x),a0,w)
    return f
def torn(line,seed,amp=.06,step=.11):
    """height of a ragged edge along v: line = [(v, u)]"""
    v0,v1=line[0][0],line[-1][0]; n=max(3,int(abs(v1-v0)/step)); s=np.linspace(v0,v1,n); e=np.random.default_rng(seed).uniform(-amp,amp,n); L=np.array(line,float); return lambda v:np.interp(v,L[:,0],L[:,1])+np.interp(v,s,e)
all_=lambda *f:(lambda u,v:np.min([k(u,v) for k in f],0))
def drum(r,z,x=0.):
    """skin of a lying cylinder: u the angle from +X over the top, v along Y. r a number or a function of y"""
    q=r if callable(r) else (lambda y:np.full(np.shape(y),float(r))); return lambda a,y:np.stack([x+q(y)*np.cos(a),np.asarray(y,float)*1.,z+q(y)*np.sin(a)],-1)
def turned(g,c,prof,mat,n=24,ax=(0,-1.,0),rnd=.5,smooth=True):
    """turned part: prof = [(radius, distance along the axis ax from c)]"""
    z=unit(np.asarray(ax,float)); x=np.cross((0,0,1.) if abs(z[2])<.9 else (1.,0,0),z); x=unit(x); W=frame(np.asarray(c,float),x,np.cross(z,x),z); a=np.arange(n+1)/n*2*np.pi; P=np.array([np.c_[np.cos(a)*r,np.sin(a)*r,np.full(n+1,h)] for r,h in prof])@W[:3,:3].T+W[:3,3]
    if smooth: grid(g,P,I[mat],smooth=True,rnd=rnd,flip=True)
    else: [grid(g,P[i:i+2],I[mat],smooth=True,rnd=rnd,flip=True) for i in range(len(P)-1)]
def tube(g,C,r,mat,n=8,rnd=.5,cap=True):
    """round bar along the points C, whatever way it runs: its section is carried from point to point without a twist. r: one radius or one for every point"""
    C=np.asarray(C,float); r=np.broadcast_to(np.asarray(r,float),len(C)); d=np.gradient(C,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; x=np.cross((0,0,1.) if abs(d[0][2])<.9 else (1.,0,0),d[0]); a=np.arange(n+1)/n*2*np.pi; P=[]
    for c,u,q in zip(C,d,r): x=unit(x-u*np.dot(x,u)); y=np.cross(u,x); P.append(c+(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y)*q)
    P=np.array(P); grid(g,P,I[mat],smooth=True,rnd=rnd,flip=True)
    if cap: g.add(P[0][:-1],[list(range(n))[::-1]],None,I[mat],rnd); g.add(P[-1][:-1],[list(range(n))],None,I[mat],rnd)
# ---------------------------------------------------------------- small parts that repeat
def small(S,mat=R_,tag=''):
    """dome rivet, hexagon bolt, stay bolt end and bullet hole, each with its foot on z=0"""
    def dome(m,r=1.,h=.62,n=7): turned(m,(0,0,0),[(r,0),(r*.80,h*.62),(r*.34,h*.96),(.001,h)],mat,n,(0,0,1.))
    def bolt(m): turned(m,(0,0,0),[(1.,0),(1.,.8),(.001,.8)],mat,6,(0,0,1.),smooth=False); turned(m,(0,0,.8),[(.52,0),(.52,.5),(.001,.5)],mat,5,(0,0,1.),smooth=False)
    def stay(m): turned(m,(0,0,0),[(.62,0),(.50,1.),(.001,1.1)],mat,6,(0,0,1.))
    def shot(m): a=np.arange(8)/8*2*np.pi; w=1+.28*np.sin(a*3+1); m.add(np.c_[np.cos(a)*w,np.sin(a)*w,np.full(8,.12)],[list(range(8))],None,I['dark'],.2); P=np.array([np.c_[np.cos(np.r_[a,a[0]])*np.r_[w,w[0]]*k,np.sin(np.r_[a,a[0]])*np.r_[w,w[0]]*k,np.full(9,h)] for k,h in((1.55,0.),(1.22,.26),(1.0,.12))]); grid(m,P,I[mat],smooth=True,rnd=.7,flip=True)
    for n,f in dict(rivet=dome,bolt=bolt,stay=stay,shot=shot).items():
        m=M(); f(m); S.lib[n+tag]=('m',m)
def seat(p,n,r,k=1.,spin=0.):
    """matrix that sets a small part at p along the normal n"""
    n=unit(np.asarray(n,float)); x=np.cross((0,0,1.) if abs(n[2])<.9 else (0,1.,0),n); x=unit(x); y=np.cross(n,x); c,s=np.cos(spin),np.sin(spin); return frame(np.asarray(p,float),(x*c+y*s)*r*k,(y*c-x*s)*r,n*r)
def on(F,u,v,e=1e-3,out=1):
    """point and outward normal of a skin"""
    p=F(np.array(u),np.array(v)); a=F(np.array(u+e),np.array(v))-p; b=F(np.array(u),np.array(v+e))-p; return p,np.cross(a,b)*out
def row(S,F,uv,r,kind='rivet',out=1,keep=None,rng_=None):
    X=[]
    for u,v in uv:
        if keep is not None and float(keep(np.array(u),np.array(v)))<r*1.4: continue
        p,n=on(F,u,v,out=out); X.append(seat(p,n,r*(1 if rng_ is None else rng_.uniform(.55,1.5)),1 if rng_ is None else rng_.uniform(.75,1.6),0 if rng_ is None else rng_.uniform(0,6)))
    if X: S.put(kind,X)
def lap(a,b,step): return np.linspace(a,b,max(2,int(round(abs(b-a)/step))+1))
# ---------------------------------------------------------------- wheels
def wheel(g,c,R,lite,mat=R_,spokes=9,side=1,weight=None,hub=.17,disc=False,rim=None,w=.13):
    """wheel on a cross axle: flanged tyre, spokes that widen at both ends, hub, balance weight between angles weight. side: +1 when its face looks to +X"""
    x,y,z=c; o=(side*1.,0,0); n=16 if lite else 30; tn=rim or mat
    turned(g,(x-side*w/2,y,z),[(R*.86,0),(R+.028,0),(R+.028,.03),(R,.045),(R*.985,w),(R*.90,w),(R*.895,w*.82),(R*.86,w*.80),(R*.86,0)],tn,n,o,.55,False)
    turned(g,(x-side*w/2,y,z),[(R*.87,.02),(R*.87,w*.82),(R*.75,w*.86),(R*.75,.02)],mat,n,o,.45,False)
    turned(g,(x-side*w/2,y,z),[(hub,0),(hub,w*1.15),(hub*.8,w*1.3),(hub*.5,w*1.3),(hub*.5,w*1.18),(.001,w*1.18)],mat,10 if lite else 16,o,.5,False)
    if lite and not disc: a=np.arange(12)/12*2*np.pi; V=np.c_[np.full(12,x+side*w*.02),y+np.cos(a)*R*.8,z+np.sin(a)*R*.8]; g.add(V,[list(range(12))[::side]],None,I['dark'],.4)
    P=lambda a,r,t:(x+side*t,y+np.cos(a)*r,z+np.sin(a)*r); fan=np.pi/spokes
    for i in range(spokes):
        a=i*2*np.pi/spokes+.2; q=[(hub*.9,fan*.86),(hub+.10*R,fan*.56 if disc else fan*.42),(R*.50,fan*.42 if disc else .062/R),(R*.68,fan*.52 if disc else .070/R),(R*.78,fan*.90 if disc else .13/R)]
        for s,t in((1,w*.30),(-1,-w*.24)):
            V=np.array([[P(a+e*b,r,t) for r,b in q] for e in(-1,1)]); g.add(V.reshape(-1,3),[(lambda f:f if s*side>0 else f[::-1])([k,k+1,k+6,k+5]) for k in range(4)],None,I[mat],.45)
        if not lite:
            for e in(-1,1): V=np.array([[P(a+e*b,r,t) for r,b in q] for t in(-w*.24,w*.30)]).reshape(-1,3); g.add(V,[(lambda f:f if e*side<0 else f[::-1])([k,k+1,k+6,k+5]) for k in range(4)],None,I[mat],.42)
    if weight:
        a=np.linspace(*weight,9); I_=[(x+side*w*.40,y+np.cos(t)*R*.80,z+np.sin(t)*R*.80) for t in a]; c0,c1=np.array(I_[0]),np.array(I_[-1]); J=[c0+(c1-c0)*k for k in np.linspace(0,1,9)]; grid(g,np.array([I_,J]),I[mat],smooth=False,rnd=.55,flip=side>0)
def axle(g,y,z,x=.72,r=.09,mat=R_): turned(g,(-x,y,z),[(r,0),(r,2*x)],mat,8,(1.,0,0),.4)
def coil(g,c,r,h,n=5,mat=R_,t=.018): a=np.linspace(0,2*np.pi*n,n*9); tube(g,np.c_[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,c[2]+np.linspace(0,h,len(a))],t,mat,5)
def leaves(g,x,y0,y1,z,n,lite,w=.11,sag=.17,mat=R_):
    """laminated spring lying along Y, its ends higher than its middle"""
    for i in range(n):
        k=1-.62*i/n; m=(y0+y1)/2; e=(y1-y0)/2*k; Y=np.linspace(m-e,m+e,5 if lite else 11); Z=z-i*.021+sag*((Y-m)/((y1-y0)/2))**2; sweep(g,[(-w/2,-.0085),(w/2,-.0085),(w/2,.0085),(-w/2,.0085)],np.c_[np.full(len(Y),x),Y,Z],I[mat],rnd=.35+.3*(i%2))
    box(g,(x,(y0+y1)/2,z-n*.0105),(w+.03,.13,n*.021+.05),0,I[mat],.45)
def bar(g,a,b,w,h,mat=R_,rnd=.5):
    """flat bar from a to b, w wide across and h high"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); d/=L; s=np.cross(d,(0,0,1.) if abs(d[2])<.95 else (1.,0,0)); s=unit(s); box(g,(0,0,0),(w,L,h),0,I[mat],rnd,T=frame((a+b)/2,s,d,np.cross(s,d)))
def plate_x(g,P,x,t,mat=R_,rnd=.5):
    """steel plate of outline P (y, z) and thickness t about the plane x"""
    extrude(g,np.asarray(P,float),t,I[mat],T=frame((x,0,0),(0,1.,0),(-1.,0,0),(0,0,1.)),rnd=rnd)
def plate_y(g,P,y,t,mat=R_,rnd=.5):
    """the same with outline P (x, z) about the plane y"""
    extrude(g,np.asarray(P,float),t,I[mat],T=T((0,y,0)),rnd=rnd)
# ---------------------------------------------------------------- the hulk
RB,ZB=.98,2.72; Y0,Y1=-6.55,-3.92; WY=(-2.95,-1.35,.25,1.85); RW=.74; FY=(2.55,5.42); ZM=1.12
def hull(s,y):
    """section of the firebox: s runs 0..1 from the foot on +X over the crown to the foot on -X; its crown falls a little towards the back and its edge there is rounded"""
    s=np.asarray(s,float); y=np.asarray(y,float); e=np.clip((y-(FY[1]-.24))/.24,0,1); d=.24*(1-np.sqrt(np.clip(1-e*e,0,1))); a=np.radians(-14+208*np.clip((s-.27)/.46,0,1)); drop=.055*(y-FY[0]); r=1.03-d; zc=ZB+.02-drop
    x=np.cos(a)*r; z=zc+np.sin(a)*r; f0=np.array([np.cos(np.radians(-14)),np.sin(np.radians(-14))]); k0=np.clip(s/.27,0,1); k1=np.clip((1-s)/.27,0,1)
    x=np.where(s<.27,(1.19-d)*(1-k0)+f0[0]*r*k0,np.where(s>.73,-((1.19-d)*(1-k1)+f0[0]*r*k1),x)); zf=zc+f0[1]*r; z=np.where(s<.27,ZM+(zf-ZM)*k0,np.where(s>.73,ZM+(zf-ZM)*k1,z)); return np.stack([x,y*np.ones_like(x),z],-1)
def fire(off):
    """the firebox section moved out by off"""
    def F(s,y): p=hull(s,y); c=np.stack([np.zeros_like(p[...,0]),p[...,1],np.maximum(np.minimum(p[...,2],ZB-.055*(p[...,1]-FY[0])),ZM)],-1); d=p-c; return p+d/np.maximum(np.linalg.norm(d,axis=-1,keepdims=True),1e-6)*off
    return F
def hulk_boiler(S,g,lite):
    r=np.random.default_rng(5); n=22 if lite else 64; A=np.linspace(0,2*np.pi,n+1); wrap=lambda a:(np.asarray(a,float)+np.pi)%(2*np.pi)-np.pi
    # smokebox: a hole blown through its top, slits lower down, the front edge torn at the crown
    F=drum(RB,ZB); hs=[ragged((np.radians(84),-5.22),.17,3,(1.0,1.75)),ragged((np.radians(-11),-5.24),.050,4,(.8,1.7)),ragged((np.radians(12),-5.52),.040,5,(.9,1.3)),ragged((np.radians(17),-4.13),.062,6,jag=.02),ragged((np.radians(168),-4.9),.05,8),ragged((np.radians(200),-5.9),.045,9),ragged((np.radians(128),-4.5),.04,10)]; lip=torn([(np.radians(50),-6.60),(np.radians(72),-6.42),(np.radians(96),-6.36),(np.radians(108),-6.52),(np.radians(120),-6.62)],7,.05,.10)
    keep=all_(*hs[:1 if lite else None],lambda a,y:np.where((a>np.radians(50))&(a<np.radians(120)),y-lip(a),1.)); V=np.linspace(Y0,Y1,9 if lite else 46)
    skin(g,F,A,V,R_,keep,-1,.50); skin(g,drum(RB-.022,ZB),A,V,R_,keep,1,.2)
    # front plate: round door opening, a tear from it to the crown and a crack towards the hinges
    Q=lambda a,k:np.stack([k*np.cos(a),Y0-.055*np.sin(np.pi*np.clip((k-.47)/(RB-.12-.47),0,1)),ZB+k*np.sin(a)],-1); xy=lambda f:(lambda a,k:f(k*np.cos(a),k*np.sin(a))); t0,t1=ragged((.10,.70),.27,11,(1.05,1.1)),ragged((.50,.20),.13,12,(1.9,.8)); hole=lambda a,k:k-.47
    K=np.linspace(.40,RB+.012,6 if lite else 22); kp=all_(hole,xy(t0),xy(t1)); skin(g,Q,np.linspace(0,2*np.pi,n+1 if lite else 97),K,R_,kp,-1,.38); skin(g,lambda a,k:Q(a,k)+[0,.016,0],np.linspace(0,2*np.pi,n+1 if lite else 97),K,R_,kp,1,.2)
    a=np.linspace(np.radians(108),np.radians(395),12 if lite else 34); tube(g,np.c_[np.cos(a)*.50,np.full(len(a),Y0-.012),ZB+np.sin(a)*.50],.026,R_,5 if lite else 6)
    turned(g,(0,Y0+.02,ZB),[(RB+.012,0),(RB+.03,0),(RB+.03,-.055),(RB,-.055)],R_,n,(0,-1.,0),.45,False)
    turned(g,(0,-4.02,ZB),[(.97,0),(.30,0),(.001,.02)],'dark',12 if lite else 24)            # tube plate deep inside
    for a_,h in((24,.17),(-34,.19),(62,.15)):                                                    # hinges on the left edge of the door plate
        a=np.radians(a_); c=np.array([np.cos(a)*(RB-.10),Y0-.03,ZB+np.sin(a)*(RB-.10)]); u=np.array([np.cos(a),0,np.sin(a)]); w=np.array([-np.sin(a),0,np.cos(a)]); W=frame(c,u,(0,1.,0),w); box(g,(-.06,0,0),(.24,.05,h*.55),0,I[R_],.55,T=W); box(g,(.10,.02,0),(.07,.11,h),0,I[R_],.4,T=W); lite or turned(g,c+u*.12-w*h*.72,[(.032,0),(.032,h*1.44),(.001,h*1.46)],R_,8,w,.6,False)
    B=drum(RB-.055,ZB); skin(g,B,A,np.linspace(Y1-.02,2.6,5 if lite else 14),R_,None,-1,.30)     # the bare boiler under the jacket
    turned(g,(0,Y1+.06,ZB),[(RB-.02,.10),(RB+.028,.10),(RB+.028,-.02),(RB-.02,-.02)],R_,n,(0,-1.,0),.42,False)
    # jacket: three courses, each ending below in its own ragged edge
    J=[]
    for i,(y0,y1,off,lo,hi,sd) in enumerate(((-3.82,-1.98,.040,[(-3.82,-48),(-3.45,-30),(-3.0,-20),(-2.5,-34),(-1.98,-40)],[(-3.82,214),(-2.9,206),(-1.98,215)],21),(-1.96,-.52,.050,[(-1.96,-36),(-1.3,-46),(-.52,-42)],[(-1.96,212),(-1.2,196),(-.52,208)],22),(-.50,1.16,.036,[(-.50,-50),(.3,-44),(1.16,-52)],[(-.50,206),(.4,196),(1.16,212)],23))):
        G=drum(RB+off,ZB); L=torn([(y,np.radians(q)) for y,q in lo],sd,.09,.14); U_=torn([(y,np.radians(q)) for y,q in hi],sd+30,.09,.14); ho=[] if lite else [ragged((np.radians(q),y),e,sd+k+40,(1.,w)) for k,(q,y,e,w) in enumerate({0:((26,-3.02,.055,1.),(12,-2.95,.05,1.9),(-14,-2.70,.075,1.4),(-20,-2.36,.09,.8),(5,-2.22,.045,1.5),(170,-2.6,.07,1.4),(150,-3.2,.05,1.)),1:((-22,-1.75,.05,2.2),(30,-1.1,.035,1.),(176,-1.4,.08,1.1),(140,-.9,.045,1.6)),2:((8,.2,.04,1.2),(165,.1,.06,1.4),(-20,.75,.05,1.))}[i])]
        kp=all_(lambda a,y,L=L:a-L(y),lambda a,y,U_=U_:U_(y)-a,*ho); V=np.linspace(y0,y1,5 if lite else int((y1-y0)/.055)); AA=np.linspace(np.radians(-62),np.radians(236),n if lite else 72); skin(g,G,AA,V,R_,kp,-1,(.62,.46,.56)[i]); lite or skin(g,drum(RB+off-.014,ZB),AA,V,R_,kp,1,.25); J.append((G,kp,y0,y1))
    for y in(-1.97,-.51): turned(g,(0,y+.03,ZB),[(RB+.03,0),(RB+.064,0),(RB+.064,.06),(RB+.03,.06)],R_,n,(0,-1.,0),.38,False)
    # combustion chamber: bare plate with rows of stay bolts, half hidden by what is left of its jacket
    C=drum(RB-.01,ZB); skin(g,C,A,np.linspace(1.12,FY[0]+.03,4 if lite else 12),R_,None,-1,.34); top=torn([(1.16,np.radians(40)),(1.7,np.radians(30)),(2.4,np.radians(46))],61,.10,.14); top2=torn([(1.16,np.radians(142)),(1.9,np.radians(128)),(2.4,np.radians(150))],62,.10,.14); kc=all_(lambda a,y:a-top(y),lambda a,y:top2(y)-a); CJ=drum(RB+.045,ZB); skin(g,CJ,np.linspace(.3,2.8,10 if lite else 40),np.linspace(1.14,2.36,4 if lite else 22),R_,kc,-1,.5); skin(g,drum(RB+.03,ZB),np.linspace(.3,2.8,10 if lite else 40),np.linspace(1.14,2.36,4 if lite else 22),R_,kc,1,.25)
    # domes
    for y,q,top_ in((-3.02,.43,4.36),(-1.22,.37,4.06)):
        z0=ZB+RB-.05; a=np.arange((14 if lite else 28)+1)/(14 if lite else 28)*2*np.pi; ring=lambda k,z:np.c_[np.cos(a)*k,y+np.sin(a)*k,np.full(len(a),z) if z is not None else ZB+np.sqrt(np.clip((RB+.045)**2-(np.cos(a)*k)**2,0,None))]
        P=[ring(q+.15,None),ring(q+.05,None)+[0,0,.035],ring(q+.005,None)*[1,1,.0]+[0,0,z0+.20],ring(q,top_-q*.62)]+[ring(q*np.cos(t),top_-q*.62+q*.62*np.sin(t)) for t in np.linspace(.15,1.45,3 if lite else 7)]+[ring(.02,top_)]; grid(g,np.array(P),I[R_],smooth=True,rnd=.55,flip=True)
        if not lite: turned(g,(0,y,top_-.015),[(.13,0),(.13,.03),(.05,.03),(.05,.055),(.001,.055)],R_,12,(0,0,1.),.4,False); [box(g,(s*q*.98,y,z0+.27),(.07,.12,.12),0,I[R_],.4) for s in(-1,1)]
    if lite: return
    # rivets, bolts, hand-rail knobs, shots
    row(S,F,[(a,y) for y in(Y0+.10,Y1-.05) for a in np.arange(0,2*np.pi,.127)],.022,out=-1,keep=keep); row(S,drum(RB+.028,ZB),[(a,y) for y in(Y1+.0,Y1+.045) for a in np.arange(0,2*np.pi,.127)],.018,out=-1)
    X=[(np.cos(a)*(RB-.055),np.sin(a)*(RB-.055)) for a in np.arange(0,2*np.pi,2*np.pi/38)]+[(np.cos(a)*.60,np.sin(a)*.60) for a in np.arange(0,2*np.pi,2*np.pi/14)]; S.put('bolt',[seat((x,Y0-.002,ZB+z),(0,-1,0),.030) for x,z in X if min(float(t0(np.array(x),np.array(z))),float(t1(np.array(x),np.array(z))))>.03])
    row(S,C,[(np.radians(q)+(k%2)*.05,1.24+k*.115) for k in range(12) for q in(*np.arange(-58,38,6.2),*np.arange(144,238,6.2))],.026,'stay',-1)
    for y,q,l in((-6.2,38,.17),(-6.0,142,.16),(-4.0,38,.17),(-2.9,33,.15),(-1.5,33,.15),(-.1,34,.15),(-4.1,145,.16),(-2.3,146,.15),(-.6,146,.15)): p,n_=on(drum(RB+.03,ZB),np.radians(q),y,out=-1); turned(g,p-unit(n_)*.05,[(.036,0),(.022,.06),(.018,l),(.034,l+.01),(.034,l+.06),(.001,l+.07)],R_,8,n_,.6)
    for G,kp,y0,y1 in J: row(S,G,[(r.uniform(-.6,3.75),r.uniform(y0+.06,y1-.06)) for _ in range(64)],.021,'shot',-1,kp,r)
    row(S,F,[(r.uniform(-.7,3.9),r.uniform(Y0+.2,Y1-.15)) for _ in range(46)],.019,'shot',-1,keep,r); row(S,CJ,[(r.uniform(.7,2.4),r.uniform(1.2,2.3)) for _ in range(22)],.022,'shot',-1,kc,r)
    # fittings: washout valve with its cock, clack box with an eye, bent pipes
    for q,y in((8,-2.62),(-12,-1.72),(18,-.35),(172,-1.5)): p,n_=on(drum(RB+.05,ZB),np.radians(q),y,out=-1); n_=unit(n_); turned(g,p-n_*.02,[(.085,0),(.085,.05),(.052,.06),(.052,.15),(.07,.16),(.07,.20),(.001,.20)],R_,10,n_,.55,False)
    p,n_=on(drum(RB+.05,ZB),np.radians(-30),-1.92,out=-1); n_=unit(n_); turned(g,p,[(.15,0),(.15,.16),(.10,.16),(.10,.05),(.001,.05)],R_,14,n_,.5,False); box(g,p+n_*.05,(.10,.42,.30),0,I[R_],.4)
def curled(g,P,lite,rnd=.55,keep=None):
    """sheet bent away from the hulk: P rows of points, each row across the sheet"""
    from scipy.interpolate import RectBivariateSpline as Sp
    P=np.asarray(P,float); a,b=np.arange(P.shape[0]),np.arange(P.shape[1]); f=[Sp(a,b,P[...,i],kx=min(3,len(a)-1),ky=min(3,len(b)-1),s=0) for i in range(3)]; F=lambda u,v:np.stack([h(u,v,grid=False) for h in f],-1); n=5 if lite else 14; sheet(g,F,np.linspace(0,len(a)-1,n),np.linspace(0,len(b)-1,n),R_,keep,rnd)
def hulk_fire(S,g,lite):
    """firebox: riveted foundation, stay bolts, what is left of the lagging sheets, the back plate with its broken fire door"""
    r=np.random.default_rng(9); F=fire(0.); s=np.unique(np.r_[np.linspace(0,.27,3 if lite else 9),np.linspace(.27,.73,10 if lite else 30),np.linspace(.73,1,3 if lite else 9)]); y=np.r_[np.linspace(FY[0],FY[1]-.24,3 if lite else 7),FY[1]-.24+.24*np.sin(np.linspace(0,np.pi/2,3 if lite else 7)[1:])]; skin(g,F,s,y,R_,None,-1,.42)
    E=hull(np.linspace(0,1,16 if lite else 60),np.full(16 if lite else 60,FY[1])); plate_y(g,E[:,[0,2]],FY[1]-.012,.02,R_,.45); f=hull(np.linspace(0,1,16 if lite else 60),np.full(16 if lite else 60,FY[0])); plate_y(g,f[:,[0,2]],FY[0]+.01,.02,R_,.3)
    for x0,x1,y0,y1 in((-1.24,-1.12,FY[0],FY[1]),(1.12,1.24,FY[0],FY[1]),(-1.2,1.2,FY[1]-.06,FY[1]+.05),(-1.2,1.2,FY[0]-.05,FY[0]+.06)): box(g,((x0+x1)/2,(y0+y1)/2,ZM+.06),(x1-x0,y1-y0,.17),0,I[R_],.4)
    box(g,(0,3.7,ZM-.16),(1.9,1.9,.34),0,I[R_],.25)       # ash pan
    # lagging: s along the section, so 0..0.27 is the side on +X and 0.73..1 the side on -X
    Sh=[((.735,.965),(3.08,4.42),.055,.70,71,((.80,3.35,.05),(.80,3.85,.075),(.875,4.05,.10),(.82,4.25,.04),(.90,3.3,.05))),((.745,.945),(4.46,5.10),.075,.52,72,((.80,4.7,.035),(.90,4.95,.05),(.915,4.62,.07))),((.52,.745),(2.62,4.50),.045,.58,73,((.70,2.9,.07),(.60,3.4,.05),(.66,4.2,.06))),((.50,.74),(4.52,5.16),.060,.44,74,((.66,4.8,.05),)),((.05,.235),(3.55,4.62),.055,.48,75,((.17,3.8,.08),(.12,4.35,.05))),((.24,.50),(2.62,4.10),.045,.55,76,((.36,3.2,.06),(.44,3.75,.05))),((.23,.48),(4.14,5.14),.060,.50,77,((.33,4.6,.07),)),((.10,.24),(4.70,5.14),.070,.40,78,())]; per=3.6
    for (a,b),(y0,y1),off,q,sd,ho in Sh:
        G=fire(off); lo=torn([(y0,b if b>.75 else a),(y1,b if b>.75 else a)],sd,.022,.12); e0=torn([(a,y0),(b,y0)],sd+9,.05,.03); e1=torn([(a,y1),(b,y1)],sd+19,.05,.03); hs=[] if lite else [ragged((u*per,v),k,sd+int(v*7),(1.,1.2)) for u,v,k in ho]
        kp=all_(*([lambda u,v,lo=lo:(lo(v)-u)*per] if b>.75 else [lambda u,v,lo=lo:(u-lo(v))*per]),lambda u,v,e0=e0:v-e0(u),lambda u,v,e1=e1:e1(u)-v,*[(lambda u,v,h=h:h(u*per,v)) for h in hs]); U=np.linspace(a-.02,b+.02,5 if lite else 30); V=np.linspace(y0-.06,y1+.06,4 if lite else 26); skin(g,G,U,V,R_,kp,-1,q)
        if not lite: skin(g,fire(off-.014),U,V,R_,kp,1,.25); row(S,G,[(r.uniform(a,b),r.uniform(y0,y1)) for _ in range(int(52*(b-a)*per*(y1-y0)/1.6))],.021,'shot',-1,kp,r); row(S,G,[(u,v) for u in(a+.015,b-.03) for v in lap(y0+.08,y1-.08,.30)],.026,'bolt',-1,kp)
    # sheets that stand off the crown
    curled(g,[[(-.62,4.42,3.70),(-.60,4.80,3.70),(-.52,5.16,3.62)],[(-.98,4.36,3.66),(-.94,4.86,3.72),(-.80,5.32,3.74)],[(-1.12,4.40,3.88),(-1.04,4.92,4.02),(-.86,5.40,4.08)],[(-1.04,4.62,4.18),(-.92,5.02,4.34),(-.74,5.36,4.34)]],lite,.6); curled(g,[[(.10,4.5,3.74),(.10,5.1,3.70)],[(.45,4.46,3.86),(.45,5.16,3.86)],[(.74,4.52,4.12),(.70,5.10,4.16)]],lite,.5)
    curled(g,[[(-.30,2.10,3.66),(-.30,2.80,3.68)],[(-.66,2.06,3.78),(-.68,2.86,3.80)],[(-.92,2.16,4.10),(-.96,2.70,4.16)],[(-.90,2.30,4.42),(-1.0,2.52,4.40)]],lite,.35); curled(g,[[(.36,1.70,3.62),(.36,2.5,3.62)],[(.74,1.66,3.52),(.80,2.5,3.56)],[(1.16,1.74,3.60),(1.22,2.34,3.66)],[(1.42,1.90,3.86),(1.46,2.20,3.86)]],lite,.4)
    # fire door and what hangs on the back plate
    yb=FY[1]; a=np.linspace(0,2*np.pi,13 if lite else 25); oval=lambda k,d:np.c_[np.cos(a)*.36*k,np.full(len(a),yb+d),2.30+np.sin(a)*.27*k]; g.add(oval(.92,.022)[:-1],[list(range(len(a)-1))[::-1]],None,I['dark'],.3); grid(g,np.array([oval(1.28,.015),oval(1.24,.07),oval(1.02,.07),oval(.92,.024)]),I[R_],smooth=False,rnd=.5)
    for s_,q in((-1,.55),(1,.35)): c=np.array([s_*.34,yb+.10,2.31]); W=frame(c,(np.cos(q),s_*np.sin(q),0),(-s_*np.sin(q),np.cos(q),0),(0,0,1.)); h=.26; P=np.array([(0,-h),(-s_*.18,-h*.92),(-s_*.31,-h*.42),(-s_*.22,0),(-s_*.33,h*.30),(-s_*.20,h*.86),(0,h)]); extrude(g,P,.035,I[R_],T=W,rnd=.6)
    box(g,(0,yb+.12,1.93),(.62,.16,.05),0,I[R_],.45)
    plate_y(g,[(-.44,3.78),(.40,3.80),(.38,4.06),(.24,4.05),(.23,3.96),(.12,3.97),(.11,4.08),(-.02,4.07),(-.03,3.98),(-.15,3.98),(-.16,4.09),(-.30,4.07),(-.31,3.97),(-.45,3.96)],5.36,.022,R_,.5); bar(g,(.62,5.36,3.62),(-.9,5.62,4.28),.022,.022); bar(g,(.3,5.42,3.44),(.62,6.10,3.50),.05,.02); bar(g,(-.28,5.42,3.52),(-.42,6.02,3.66),.05,.05); turned(g,(-.42,6.02,3.66),[(.09,-.02),(.09,.02),(.05,.02),(.05,-.02),(.09,-.02)],R_,10,(1.,.2,0),.5,False)
    if lite: return
    st=[]; h_=lambda x:ZB-.055*(FY[1]-FY[0])+np.sqrt(max(0.,(.79)**2-x*x));
    for i in range(23):
        for j in range(int(1.9/.112)+1):
            x=-.95+j*.112; z=ZM+.24+i*.112; e=.79 if z>ZB-.35 else 1.0-.13*(z-ZM)/1.3
            if abs(x)<e*.985 and (z<ZB-.1 or z<h_(x)-.02) and ((x/.50)**2+((z-2.30)/.40)**2>1): st.append((x,z))
    S.put('stay',[seat((x,yb-.004,z),(0,1.,0),.024) for x,z in st]); row(S,F,[(s_,y_) for s_ in(*np.linspace(.045,.262,9),*np.linspace(.738,.955,9)) for y_ in np.arange(2.70,5.1,.115)],.022,'stay',-1)
    S.put('rivet',[seat((e*1.241,y_,ZM+z_),(e,0,0),.026) for e in(-1,1) for z_ in(.02,.10) for y_ in np.arange(FY[0]+.05,FY[1],.082)]+[seat((x,FY[1]+.051,ZM+z_),(0,1.,0),.026) for z_ in(.02,.10) for x in np.arange(-1.15,1.17,.082)])
    turned(g,(-.96,5.30,1.52),[(.085,0),(.085,.03),(.055,.03),(.055,.06),(.001,.06)],R_,10,(-.8,.6,0),.4,False)
    for x,z in((-.62,3.05),(.60,3.02),(.05,3.10),(-.74,2.60),(.78,2.5)): turned(g,(x,yb-.01,z),[(.062,0),(.062,.05),(.035,.05),(.035,.12),(.05,.13),(.05,.16),(.001,.16)],R_,8,(0,1.,0),.5,False)
    # safety valves, turret, long pipes along the right side
    turned(g,(0,3.62,3.60),[(.21,0),(.21,.09),(.15,.10),(.001,.10)],R_,14,(0,0,1.),.45,False); [turned(g,(x,3.62+q,3.70),[(.055,0),(.055,.12),(.035,.13),(.035,.19),(.001,.19)],R_,7,(0,0,1.),.5,False) for x,q in((0,-.09),(-.09,.06),(.09,.06))]; turned(g,(-.42,4.35,3.68),[(.09,0),(.09,.18),(.11,.18),(.11,.23),(.001,.23)],R_,8,(-.3,0,1.),.4,False)
    for P,q in(([(-.62,4.4,3.72),(-.66,3.4,3.70),(-.70,2.6,3.66)],.032),([(-1.10,3.5,2.98),(-1.13,1.9,2.93),(-1.16,-.1,2.74)],.036),([(-1.20,.95,2.0),(-1.05,1.65,3.05)],.020),([(-1.05,1.95,3.12),(-1.34,1.98,2.7),(-1.42,2.06,2.1),(-1.30,2.14,1.42)],.024),([(1.06,2.5,2.9),(1.16,3.6,2.72),(1.10,4.4,2.86)],.022),([(-1.08,.9,3.0),(-1.10,.2,2.96),(-1.13,.1,2.5)],.020)): tube(g,curve(P,14) if len(P)>2 else np.array(P,float),q,R_,7)
def hulk_cylinder(S,g,s,lite):
    """cylinder block of one side: the piston valve over the steam cylinder in one casting, both open in front, its jacket torn open; the steam pipe comes down to it from the smokebox"""
    a=lambda c,r,t0,t1,n:[(c[0]+r*np.cos(t),c[1]+r*np.sin(t)) for t in np.radians(np.linspace(t0,t1,n))]; n=5 if lite else 11; q=a((1.18,.98),.50,-150,28,n)+a((1.15,1.74),.36,8,172,n)+[(.62,1.70),(.60,.72)]; q=np.array(q); y0,y1=-5.92,-4.56
    plate_y(g,q*[s,1],(y0+y1)/2,y1-y0,R_,.5)
    if not lite:
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:-2],axis=0),axis=1))]; c=np.array([1.0,1.36]); Q=q[:-2]+(q[:-2]-c)/np.linalg.norm(q[:-2]-c,axis=1)[:,None]*.030; G=lambda u,v:np.stack([s*np.interp(u,d,Q[:,0]),np.asarray(v,float)*1.,np.interp(u,d,Q[:,1])],-1); um=d[-1]
        win=lambda u,v:np.maximum(abs(u-um*.50)-.19,abs(v+5.10)-.21); e=torn([(0,-4.74),(um*.3,-4.62),(um*.6,-4.80),(um,-4.66)],31+s,.07,.09); lo=torn([(y0,.30),(y1,.42)],33+s,.10,.10); kp=all_(win,lambda u,v:e(u)-v,lambda u,v:u-lo(v),ragged((um*.70,-4.86),.07,35)); U=np.linspace(0,um,46); V=np.linspace(y0+.05,y1,24); skin(g,G,U,V,R_,kp,-s,.62); row(S,G,[(u,v) for u in np.linspace(.1,um-.1,14) for v in(y0+.10,)],.02,'bolt',-s,kp); row(S,G,[(np.random.default_rng(i).uniform(.2,um),np.random.default_rng(i+99).uniform(y0,y1)) for i in range(16)],.02,'shot',-s,kp)
        w=um*.5; p,_=on(G,w,-5.1); box(g,p-[s*.05,0,0],(.02,.46,.42),0,I['dark'],.3); turned(g,p+[-s*.02,-.20,-.04],[(.07,0),(.07,.40)],R_,9,(0,1.,0),.6)
    for (x,z),ro,ri,deep,boss in(((1.18,.98),.55,.335,.24,.15),((1.15,1.74),.37,.245,.42,.05)):
        c=(s*x,y0,z); m=16 if lite else 32; turned(g,c,[(ro*.9,-.06),(ro,-.06),(ro,.055),(ri*1.08,.055),(ri,.035),(ri,-deep),(boss*1.1,-deep),(boss*.9,-deep+.10),(boss*.45,-deep+.17),(.001,-deep+.18)],R_,m,(0,-1.,0),.52,False)
        if not lite: S.put('bolt',[seat((s*x+np.cos(t)*(ro+ri)*.51,y0-.055,z+np.sin(t)*(ro+ri)*.51),(0,-1,0),.030) for t in np.arange(0,2*np.pi,2*np.pi/(22 if ro>.5 else 14))])
        turned(g,(s*x,y1,z),[(ro*.94,0),(ro*.94,.07),(ro*.4,.07),(ro*.3,.22),(.06,.24),(.06,.34),(.001,.34)],R_,m,(0,1.,0),.45,False)
        if ro<.5 and not lite: [bar(g,(s*x+np.cos(t)*ri,y0+.05,z+np.sin(t)*ri),(s*x-np.cos(t)*ri*.2,y0+.05,z-np.sin(t)*ri*.2),.03,.03) for t in(.3,2.4,4.5)]; turned(g,(s*x,y0+.1,z),[(.03,0),(.03,.30),(.001,.30)],R_,7,(0,-1.,0),.6)
    # steam pipe
    A,B_=np.array([s*.86,-5.05,2.52]),np.array([s*1.17,-5.05,2.06]); u=unit(B_-A); m=10 if lite else 20; turned(g,A-u*.10,[(.31,0),(.31,.05),(.24,.09),(.19,.16),(.155,.22),(.155,.30)],R_,m,u,.45); turned(g,A,[(.15,.08),(.15,.60)],R_,m,u,.55); [turned(g,A+u*k,[(.15,0),(.225,0),(.225,.055),(.15,.055)],R_,m,u,.5,False) for k in(.36,.44)]
    if not lite: x_=unit(np.cross(u,(0,1.,0))); y_=np.cross(u,x_); S.put('bolt',[seat(A+u*.36+(x_*np.cos(t)+y_*np.sin(t))*.188,-u,.024) for t in np.arange(0,6.2,.785)]+[seat(A+u*.495+(x_*np.cos(t)+y_*np.sin(t))*.188,u,.024) for t in np.arange(0,6.2,.785)])
def hulk_gear(S,g,s,lite):
    """what is left of the valve gear and of the footplate on one side"""
    x=s*1.24; f=lambda y0,z0,y1,z1,w=.07,h=.09,xx=x,rnd=.5:bar(g,(xx,y0,z0),(xx,y1,z1),w,h,R_,rnd)
    f(-4.50,1.36,-2.62,1.36,.10,.13); f(-4.50,.62,-2.75,.62,.10,.11); plate_x(g,[(-2.92,.50),(-2.66,.50),(-2.60,1.1),(-2.60,1.98),(-3.02,2.02),(-3.02,1.62),(-2.86,1.48)],s*1.20,.05,R_,.4); box(g,(s*.92,-2.80,1.72),(.62,.07,.34),0,I[R_],.45)
    f(-4.20,1.98,-2.45,2.0,.09,.05,s*1.22,.6); f(-4.10,1.60,-3.05,1.62,.09,.07,s*1.30,.45); plate_x(g,[(-3.62,1.40),(-3.44,1.40),(-3.30,1.75),(-2.55,1.92),(-1.86,1.96),(-1.84,2.12),(-2.6,2.12),(-3.40,2.02),(-3.66,1.80)],s*1.38,.075,R_,.62); turned(g,(s*1.33,-3.0,1.93),[(.075,0),(.075,.13),(.001,.13)],R_,10,(s,0,0),.4,False)
    f(-3.92,.86,-3.86,2.04,.05,.09,s*1.36,.55); f(-4.36,1.16,-3.88,.92,.05,.08,s*1.36,.6); f(-3.86,2.02,-3.62,2.42,.05,.08,s*1.30,.5); box(g,(s*1.28,-4.05,1.78),(.24,.34,.10),0,I[R_],.6); box(g,(s*1.28,-4.05,1.66),(.24,.30,.05),0,I[R_],.4)
    bar(g,(s*.6,-3.36,2.10),(s*1.42,-3.36,2.02),.10,.05); bar(g,(s*.7,-2.2,2.12),(s*1.40,-2.2,2.0),.10,.05); bar(g,(s*.75,-.6,2.06),(s*1.42,-.6,1.96),.10,.05)
    for y0,y1,z,t in((-6.02,-5.40,2.13,-.16),(-4.35,-3.55,2.12,.05),(-2.9,-2.0,2.05,.03),(-1.55,-.60,2.02,-.04)): m=(y0+y1)/2; box(g,(0,0,0),(.36,y1-y0,.018),0,I[R_],.6,T=T((s*1.22,m,z),rx=t)); box(g,(0,0,-.05),(.02,y1-y0,.10),0,I[R_],.5,T=T((s*1.40,m,z),rx=t))
    curled(g,[[(s*.80,-6.25,2.02),(s*.80,-5.95,2.02)],[(s*1.04,-6.20,2.20),(s*1.04,-5.90,2.20)],[(s*1.20,-6.10,2.06),(s*1.20,-5.80,2.06)],[(s*1.44,-6.02,2.04),(s*1.44,-5.72,2.04)]],lite,.6)
    if not lite: S.put('bolt',[seat((s*1.418,y,z),(s,0,0),.028) for y,z in((-3.52,1.55),(-3.36,1.88),(-2.2,2.03),(-1.95,2.04))]+[seat((s*1.226,y,z),(s,0,0),.026) for y in(-2.95,-2.72) for z in(.62,.85,1.7,1.92)])
def hulk_pumps(S,g,lite):
    """two steam-driven air pumps on the right side, on the last piece of footplate"""
    x=-1.30; box(g,(x+.05,.18,1.94),(.62,2.3,.035),0,I[R_],.6); box(g,(x-.25,.18,1.87),(.03,2.3,.15),0,I[R_],.5); [bar(g,(-.80,y,1.70),(-1.5,y,1.90),.08,.06) for y in(-.8,.2,1.2)]
    for y in(.62,-.26):
        n=10 if lite else 18; turned(g,(x,y,1.96),[(.10,0),(.10,.12),(.235,.13),(.235,.17),(.205,.175),(.205,.44),(.24,.45),(.24,.50),(.19,.52),(.11,.54),(.09,.62),(.001,.63)],R_,n,(0,0,1.),.5,False); turned(g,(x,y,1.90),[(.07,0),(.07,.16),(.21,.17),(.21,.50),(.17,.52),(.17,.58),(.001,.58)],R_,n,(0,0,-1.),.42,False)
        if lite: continue
        [turned(g,(x,y,1.70-k*.045),[(.205,0),(.235,0),(.235,.016),(.205,.016)],R_,n,(0,0,-1.),.5,False) for k in range(8)]; S.put('bolt',[seat((x+np.cos(t)*.205,y+np.sin(t)*.205,2.46),(0,0,1),.022) for t in np.arange(0,6.2,.785)]); [bar(g,(x+np.cos(t)*.15,y+np.sin(t)*.15,1.96),(x+np.cos(t)*.15,y+np.sin(t)*.15,2.1),.03,.03) for t in(.8,2.4,3.9,5.5)]
        tube(g,curve([(x,y+.2,2.30),(x-.02,y+.36,2.28),(x+.05,y+.40,2.48),(x+.25,y+.42,2.62)],10),.036,R_,7); tube(g,curve([(x-.20,y,1.62),(x-.30,y-.1,1.60),(x-.28,y-.42,1.70),(x-.1,y-.6,1.72)],10),.032,R_,7)
def hulk_frame(S,g,lite):
    """plate frame, front beam with its coupler, lead truck, trailing truck and drawbar plates"""
    for s in(-1,1):
        plate_x(g,[(-6.0,.72),(2.7,.62),(2.7,1.02),(-6.0,1.20)],s*.50,.10,R_,.3); plate_x(g,[(-7.42,.92),(-5.9,.78),(-5.9,1.42),(-6.35,1.30),(-7.42,1.30)],s*.66,.045,R_,.55); box(g,(s*.66,-6.9,1.31),(.16,1.05,.03),0,I[R_],.5)
        plate_x(g,[(5.3,.60),(7.45,.66),(7.45,1.02),(6.9,1.05),(5.3,1.0)],s*.92,.05,R_,.5); plate_x(g,[(6.75,.18),(7.18,.22),(7.25,.70),(6.62,.70)],s*.98,.03,R_,.6); bar(g,(s*1.02,5.95,1.28),(s*1.12,6.75,.55),.03,.16); bar(g,(s*1.02,5.95,1.28),(s*.98,5.6,1.18),.03,.16)
        if not lite: S.put('bolt',[seat((s*.683,y,z),(s,0,0),.045) for y in np.arange(-7.3,-6.3,.19) for z in(1.02,1.22)]+[seat((s*.946,y,z),(s,0,0),.045) for y in(5.6,5.95,6.4,6.7,7.0,7.3) for z in(.76,.93)]+[seat((s*.76,y,z),(s,0,0),.036) for y in(-5.86,-4.62) for z in np.arange(.85,2.0,.12)])
    box(g,(0,-7.45,1.03),(3.02,.05,.50),0,I[R_],.5); box(g,(0,-7.39,1.27),(3.02,.13,.035),0,I[R_],.45); box(g,(0,-7.39,.79),(3.02,.13,.035),0,I[R_],.4); [bar(g,(x0,-7.38,1.24),(x1,-6.1,1.30),.10,.07) for x0,x1 in((-.42,-.22),(0,.02),(.42,.26))]; box(g,(0,-6.5,1.22),(1.3,.14,.10),0,I[R_],.4)
    plate_y(g,[(.98,.22),(1.24,.22),(1.22,.80),(.92,.80)],-7.43,.03,R_,.5); plate_y(g,[(-1.24,.22),(-.98,.22),(-.92,.80),(-1.22,.80)],-7.43,.03,R_,.5)
    # coupler: shank, open jaw, pivot
    box(g,(0,-7.62,1.0),(.26,.36,.26),0,I[R_],.4); P=np.array([(-.24,-7.72),(.20,-7.72),(.24,-7.86),(.12,-7.96),(.10,-8.10),(.0,-8.16),(-.05,-8.02),(-.12,-7.98),(-.30,-8.08),(-.34,-7.9)]); extrude(g,P,.27,I[R_],T=frame((0,0,1.0),(1.,0,0),(0,0,-1.),(0,1.,0)),rnd=.55); turned(g,(.13,-7.92,.80),[(.05,0),(.05,.44),(.07,.44),(.07,.48),(.001,.48)],R_,8,(0,0,1.),.4,False); box(g,(0,-7.52,1.0),(.46,.10,.42),0,I[R_],.55)
    if not lite: S.put('bolt',[seat((x,-7.476,z),(0,-1,0),.034) for x in np.arange(-1.38,1.4,.23) if abs(x)>.3 for z in(.90,1.16)]); tube(g,curve([(-.55,-6.35,2.0),(-.62,-6.45,1.7),(-.55,-6.5,1.45),(-.4,-6.55,1.33)],10),.035,R_,7); tube(g,curve([(.1,-6.6,1.32),(.35,-6.62,1.40),(.42,-6.4,1.42),(.2,-6.25,1.36)],10),.022,R_,6)
    # saddle between the cylinders
    box(g,(0,-5.25,1.30),(1.52,1.32,1.10),0,I[R_],.38); W=[(-.76,1.84),(.76,1.84),(.62,2.02),(.44,1.90),(.2,1.83),(-.2,1.83),(-.44,1.90),(-.62,2.02)]; plate_y(g,W,-5.25,1.24,R_,.45); [box(g,(s*.44,-5.93,1.35),(.05,.04,.95),0,I[R_],.5) for s in(-1,1)]; lite or [turned(g,(x,-5.92,z),[(.11,0),(.11,.03),(.06,.03),(.06,.0),(.001,.0)],R_,12,(0,-1.,0),.4,False) for x,z in((-.2,1.5),(.24,1.12))]
    # wheels
    for y in(-6.52,-4.28): axle(g,y,.43); [wheel(g,(s*.74,y,.43),.43,lite,spokes=8,side=s,hub=.13) for s in(-1,1)]
    for i,y in enumerate(WY):
        axle(g,y,RW,r=.11)
        for s in(-1,1):
            t=(1.9,.6,-.5,2.6)[i]+(0 if s>0 else np.pi/2); wheel(g,(s*.76,y,RW),RW,lite,spokes=9,side=s,hub=.20,disc=True,weight=(t+np.pi-.62,t+np.pi+.62)); L=.34 if i==1 else .16; c=(s*.86,y+np.cos(t)*.33,RW+np.sin(t)*.33); turned(g,c,[(.13,0),(.13,.05),(.085,.05),(.085,L),(.06,L),(.06,L+.10),(.001,L+.10)],R_,12,(s,0,0),.55,False)
            if i<3: box(g,(s*.70,y+.80,.62),(.10,.12,.62),0,I[R_],.35); box(g,(s*.72,y+.80,.40),(.14,.22,.16),0,I[R_],.5)
            if not lite: leaves(g,s*.50,y-.62,y+.62,1.42,7,lite,.10,.10); bar(g,(s*.50,y-.62,1.50),(s*.50,y-.62,1.02),.05,.05); bar(g,(s*.50,y+.62,1.50),(s*.50,y+.62,1.02),.05,.05)
    axle(g,4.28,.50); [wheel(g,(s*.78,4.28,.50),.50,lite,spokes=8,side=s,hub=.15) for s in(-1,1)]
    for s in(-1,1):
        leaves(g,s*1.14,3.25,5.25,.92,9,lite,.13,.16); box(g,(s*1.14,4.28,.56),(.26,.36,.34),0,I[R_],.4); P=curve([(3.0,.46),(3.5,.36),(4.3,.30),(5.1,.36),(5.7,.52),(6.3,.60)],12); sweep(g,[(-.05,-.06),(.05,-.06),(.05,.06),(-.05,.06)],np.c_[np.full(len(P),s*1.24),P],I[R_],rnd=.55); plate_x(g,[(2.75,.55),(3.2,.55),(3.2,1.05),(2.75,1.0)],s*1.0,.20,R_,.35); bar(g,(s*1.14,3.25,1.1),(s*1.14,3.2,.5),.05,.05); bar(g,(s*1.14,5.25,1.1),(s*1.14,5.3,.55),.05,.05); box(g,(s*1.10,5.55,.96),(.30,.42,.30),0,I[R_],.6)
    box(g,(0,6.2,.92),(1.8,.20,.16),0,I[R_],.4); box(g,(0,7.4,.86),(1.86,.10,.34),0,I[R_],.45); box(g,(0,5.75,.80),(1.8,.30,.10),0,I[R_],.35)
    # a loose plate leaning on the right spring, a strip hanging in front
    M_=T((-1.36,4.15,1.30),rz=.12,rx=.55,ry=.12); box(g,(0,0,0),(.02,.62,.58),0,I[R_],.7,T=M_); bar(g,(.95,1.1,1.55),(1.32,1.7,.95),.02,.12)
def jangdan():
    """the locomotive left at Jangdan station: 15 m long, 4 m high, rusted through and shot at more than a thousand times"""
    out=[]
    for lite in(True,False):
        S=H.Scene(); lite or small(S); g=S.g('hulk'); hulk_boiler(S,g,lite); hulk_fire(S,g,lite); hulk_frame(S,g,lite); hulk_pumps(S,g,lite)
        for s in(-1,1): hulk_cylinder(S,g,s,lite); hulk_gear(S,g,s,lite)
        out.append(S)
    return out[0],out[1],[pt('smokebox',.55,-6.6,2.35),pt('boilertube',1.0,-2.2,3.0,(1,0,.3)),pt('steamdome',.42,-3.02,4.1,(1,0,.4)),pt('firebox',-1.2,3.9,2.1,(-1,0,0)),pt('steamcyl',1.5,-5.95,1.0,(.6,-1,0)),pt('drivewheel',.92,-1.35,.9,(1,0,0)),pt('bulletmark',1.02,-1.2,2.7,(1,0,0)),pt('airpump',-1.5,.62,2.3,(-1,0,0))]
# ---------------------------------------------------------------- the painted engine
K_='blackmetal'; W_='cleanwhite'; ZC=2.70   # paint, trim, height of the boiler's axis
DR=.725; DY=(-3.72,-2.18,-.64,.90)          # driving wheels: radius, places along the engine
def ring_(g,c,r0,r1,side,t=.006,mat=W_,n=36): turned(g,c,[(r0,0),(r0,t),(r1,t),(r1,0)],mat,n,(side,0,0),.5,False)
def number(g,W,rows,mat=W_):
    """painted letters on the plate W. rows: (text, height, middle x, middle z, step)"""
    import hwaseong; hwaseong._H or hwaseong.board(M(),np.eye(4),'미',1,1)
    for words,e,x,z,step in rows:
        for i,c in enumerate(words):
            for part in hwaseong._H[c]:
                q,A=tri(np.array(part[0]),[np.array(p) for p in part[1:]]); V=np.c_[A[:,0]*e+x+(i-(len(words)-1)/2)*step,np.zeros(len(A)),A[:,1]*e+z]; up=lambda k:k if np.cross(A[k[1]]-A[k[0]],A[k[2]]-A[k[0]])>0 else k[::-1]; g.add(V@W[:3,:3].T+W[:3,3],[[int(a) for a in up(k)] for k in q],None,I[mat],.5)
def mika_boiler(S,g,lite):
    n=16 if lite else 40; fw=(0,-1.,0); put=lambda k,X:lite or S.put(k,X)
    turned(g,(0,3.15,ZC),[(.99,0),(.99,2.0),(.95,2.02),(.95,4.1),(.92,4.12),(.92,8.05)],K_,n,fw,.42,False); turned(g,(0,-4.90,ZC),[(.92,0),(.965,0),(.965,1.92),(.93,2.0)],K_,n,fw,.5,False)
    # smokebox front: ring with bolts, dished door with its clamps, the round plate
    F=-6.90; turned(g,(0,F,ZC),[(.955,0),(.945,.035),(.74,.045),(.73,.075),(.60,.105),(.30,.150),(.001,.165)],K_,n,fw,.6)
    if not lite:
        put('bolt',[seat((np.cos(a)*.86,F-.038,ZC+np.sin(a)*.86),fw,.022) for a in np.arange(28)/28*2*np.pi]); put('bolt',[seat((np.cos(a)*.60,F-.10,ZC+np.sin(a)*.60),fw,.020) for a in np.arange(12)/12*2*np.pi+.1])
        for a in np.arange(12)/12*2*np.pi+.13: c,s=np.cos(a),np.sin(a); bar(g,(c*.82,F-.070,ZC+s*.82),(c*.64,F-.105,ZC+s*.64),.055,.05,K_,.65)
        for z in(.27,-.27): bar(g,(.20,F-.165,ZC+z),(.78,F-.085,ZC+z),.035,.075,K_,.7); turned(g,(.80,F-.09,ZC+z-.09),[(.032,0),(.032,.18),(.001,.18)],K_,8,(0,0,1.),.6,False)
        # hand rail in a bow under the door
        a=np.radians(np.linspace(183,362,26)); tube(g,np.c_[np.cos(a)*.76,np.full(26,F-.19),ZC-.02+np.sin(a)*.76],.024,W_,8); [tube(g,[(np.cos(q)*.76,F-.19,ZC-.02+np.sin(q)*.76),(np.cos(q)*.76,F-.03,ZC-.02+np.sin(q)*.76)],.018,W_,6) for q in np.radians((185,270,360))]
        for sx,z in((-1,.62),(1,.62)): bar(g,(sx*.52,F-.05,ZC+z),(sx*.52,F-.05,ZC+z-.16),.07,.03,K_,.7)
    P=frame((-.02,F-.168,ZC+.08),(1.,0,0),(0,1.,0),(0,0,1.)); turned(g,(-.02,F-.150,ZC+.08),[(.245,0),(.245,.022),(.001,.022)],W_,24,fw,.5,False); turned(g,(-.02,F-.160,ZC+.08),[(.222,0),(.222,.015),(.001,.015)],K_,24,fw,.5,False)
    if not lite: Q=P.copy(); Q[1,3]=F-.178; number(g,Q,(('미카',.125,-.035,.085,.128),('3',.085,.135,.055,.1),('244',.155,0,-.085,.110)))
    # lamp on its bracket, chimney, domes, turret, whistle
    box(g,(0,F+.20,ZC+1.02),(.46,.50,.16),0,I[K_],.5); box(g,(0,F+.30,ZC+1.37),(.40,.50,.46),0,I[K_],.42); turned(g,(0,F+.10,ZC+1.38),[(.235,0),(.265,.05),(.265,.30),(.001,.30)],K_,20,fw,.5,False); turned(g,(0,F-.19,ZC+1.38),[(.262,0),(.262,.05),(.215,.05),(.205,-.02)],W_,24,fw,.5,False); turned(g,(0,F-.17,ZC+1.38),[(.212,0),(.13,.035),(.001,.045)],'domeglass',20,fw,.5)
    if not lite: [box(g,(s*.205,F+.30,ZC+1.37+k*.10),(.012,.36,.02),0,I[K_],.8) for s in(-1,1) for k in(-1,0,1)]
    up=(0,0,1.); c=(0,-6.02,ZC+.86); turned(g,c,[(.40,0),(.33,.06),(.285,.16),(.275,.80)],K_,24,up,.45); turned(g,c,[(.275,.78),(.30,.82),(.36,.90),(.365,.97),(.33,1.0),(.27,1.0),(.255,.80)],W_,24,up,.5,False); turned(g,c,[(.262,.86),(.001,.86)],'dark',16,up,.2,False)
    for y,r,h in((-3.95,.50,.64),(-2.10,.37,.50)): turned(g,(0,y,ZC+.84),[(r*1.22,-.06),(r*1.12,.02),(r,.10),(r,h*.52),(r*.93,h*.74),(r*.72,h*.92),(r*.38,h),(.001,h*1.02)],K_,28,up,.5)
    for x,y,h in((-.18,1.25,.34),(.18,1.25,.34),(0,2.55,.42)): turned(g,(x,y,ZC+.90),[(.09,0),(.09,h*.5),(.13,h*.55),(.13,h*.7),(.07,h*.76),(.07,h),(.001,h)],K_,12,up,.55,False)
    turned(g,(0,2.55,ZC+.92),[(.20,0),(.20,.16),(.12,.20),(.001,.20)],K_,14,up,.5,False)
    for y in(-4.90,-3.0,-1.15,.62,2.45): turned(g,(0,y+.04,ZC),[(.93,0),(.945 if y<.9 else 1.0,0),(.945 if y<.9 else 1.0,.075),(.93,.075)],K_,n,fw,.66,False)
    # hand rails, pipes to the front of the boiler, washout plugs
    for s in(-1,1):
        L=[(s*.55,-6.60,ZC+.96),(s*.62,-5.6,ZC+.91),(s*.80,-4.2,ZC+.72),(s*.93,-1.6,ZC+.55),(s*1.04,2.95,ZC+.42)]; tube(g,L,.026,W_,8 if not lite else 5)
        if lite: continue
        for x,y,z in L: u=unit(np.array([x,0,z-ZC])); tube(g,[(x,y,z),(u[0]*.92,y,ZC+u[2]*.92)],.016,W_,6)
        A=lambda a,y,r=1.0:(s*np.cos(np.radians(a))*r,y,ZC+np.sin(np.radians(a))*r)
        for q,r in(([A(58,-3.42),A(40,-3.40),A(18,-3.30),A(-8,-3.10),A(-30,-3.0,1.05)],.030),([A(54,-2.75),A(34,-2.72),A(20,-2.45),A(2,-2.0),A(-14,-1.5),A(-32,-1.42,1.05)],.026),([A(50,-1.7),A(30,-1.72),A(12,-2.0),A(-12,-2.55),A(-32,-2.62,1.05)],.026),([A(30,2.9,1.05),A(29,1.2),A(27,-.4),A(8,-.62),A(-20,-.70)],.024),([A(20,2.9,1.06),A(19,1.4),A(5,1.1),A(-22,1.0,1.03)],.022)): tube(g,curve(q,30),r,W_ if r!=.024 else K_,7)
        put('bolt',[seat(A(a,y,1.0),(s*np.cos(np.radians(a)),0,np.sin(np.radians(a))),.035) for a in(8,-18) for y in(1.5,2.1,2.7)]); box(g,(0,0,0),(.05,.34,.22),0,I[K_],.6,T=T(A(22,-5.9,.99),ry=-s*np.radians(22))); g_=A(-4,1.9,1.12); turned(g,(g_[0],1.55,g_[2]),[(.001,0),(.13,0),(.13,.62),(.09,.70),(.001,.70)],K_,14,(0,1.,0),.55,False)
        row(S,drum(.965,ZC),[(np.radians(90-s*b),y) for y in(-6.80,-4.98) for b in np.arange(10,150,7.5)],.016,'rivet')
def mika_cylinder(S,g,s,lite):
    n=14 if lite else 30; x=s*1.12; a=lambda c,r,t0,t1,k:[(c[0]+r*np.cos(t),c[1]+r*np.sin(t)) for t in np.radians(np.linspace(t0,t1,k))]; q=np.array(a((1.13,.98),.44,-160,25,12)+a((1.10,1.68),.31,5,175,10)+[(.62,1.62),(.62,.80)]); plate_y(g,q*[s,1],-5.58,1.10,K_,.5)
    for z,r in((.98,.46),(1.68,.325)):
        for y,d in((-6.13,-1),(-5.03,1)):
            turned(g,(x if z<1.5 else s*1.10,y,z),[(r,-.05),(r,.045),(r*.80,.065),(r*.30,.075),(r*.26,.14),(.001,.14)],K_,n,(0,d,0),.6,False)
            if not lite: S.put('bolt',[seat((x+np.cos(t)*r*.88,y+d*.055,z+np.sin(t)*r*.88),(0,d,0),.024) for t in np.arange(0,6.2,2*np.pi/(14 if r>.4 else 10))])
    if not lite: box(g,(s*1.585,-5.58,1.10),(.03,.62,.52),0,I[K_],.66); S.put('bolt',[seat((s*1.60,-5.58+i*.27,1.10+j*.22),(s,0,0),.018) for i in(-1,0,1) for j in(-1,1)])
    A,B_=np.array([s*.80,-5.60,3.02]),np.array([s*1.13,-5.60,1.92]); u=unit(B_-A); L=float(np.linalg.norm(B_-A)); turned(g,A,[(.30,-.06),(.27,.05),(.20,.13),(.185,L-.08),(.235,L-.07),(.235,L)],K_,n,u,.5)
def mika_gear(S,g,s,lite):
    """driving wheels, rods and valve gear of one side"""
    x=s*.74; th=.55 if s>0 else .55+np.pi/2; c=np.array([np.cos(th),np.sin(th)])*.355; X=s*.99
    for i,y in enumerate(DY): wheel(g,(x,y,DR),DR,lite,K_,14,s,(th+np.pi-.62,th+np.pi+.62) if i!=2 else (th+np.pi-.85,th+np.pi+.85),.17); ring_(g,(x+s*.066,y,DR),DR*.925,DR*.995,s); lite or turned(g,(x,y+c[0],DR+c[1]),[(.13,0),(.13,.10),(.075,.10),(.075,.36),(.001,.36)],K_,12,(s,0,0),.6,False)
    wheel(g,(x,-6.62,.43),.43,lite,K_,9,s,None,.13); ring_(g,(x+s*.066,-6.62,.43),.385,.425,s); turned(g,(x+s*.07,-6.62,.43),[(.115,0),(.115,.03),(.001,.03)],W_,16,(s,0,0),.5,False)
    wheel(g,(x+s*.02,3.10,.53),.53,lite,K_,10,s,None,.14); ring_(g,(x+s*.086,3.10,.53),.48,.525,s)
    pin=lambda y:np.array([X,y+c[0],DR+c[1]]); r=lambda p,q,w,h,m='steel',k=.55:bar(g,p,q,w,h,m,k)
    for a,b in zip(DY,DY[1:]): r(pin(a),pin(b),.055,.115)
    for y in DY: turned(g,pin(y)-[s*.05,0,0],[(.105,0),(.105,.11),(.05,.12),(.05,.17),(.001,.17)],'steel',14,(s,0,0),.5,False)
    xh=np.array([s*1.12,-4.15+c[0]*.9,.98]); big=pin(DY[2])+[s*.13,0,0]; r(xh,big,.06,.13); turned(g,big-[s*.05,0,0],[(.13,0),(.13,.12),(.06,.13),(.001,.13)],'steel',14,(s,0,0),.5,False); turned(g,(s*1.12,-5.0,.98),[(.035,0),(.035,float(xh[1]+5.0))],'steel',10,(0,1.,0),.7); box(g,xh,(.20,.36,.34),0,I[K_],.55); [box(g,(s*1.12,-4.05,z),(.13,1.75,.055),0,I[K_],.7) for z in(1.20,.76)]
    box(g,(s*1.10,-3.18,1.40),(.10,.10,1.1),0,I[K_],.5); plate_x(g,[(-3.05,1.15),(-2.85,1.15),(-2.55,1.72),(-2.05,1.80),(-2.05,1.95),(-3.05,1.95)],s*1.06,.05,K_,.5)
    if lite: return
    e=pin(DY[2])+[s*.20,-c[0]*.55+c[1]*.35,-c[1]*.55-c[0]*.35]; lk=np.array([s*1.24,-2.72,1.42]); r(big+[s*.10,0,0],e+[s*.04,0,0],.05,.08); r(e,lk-[0,0,.34],.035,.07)
    a=np.linspace(-.42,.42,9); P=np.array([[(lk[0]+w,lk[1]-.55*(1-np.cos(t))+k,lk[2]+.62*np.sin(t)) for t in a] for w,k in((-.03,-.05),(.03,-.05),(.03,.05),(-.03,.05),(-.03,-.05))]); grid(g,P,I[K_],smooth=False,rnd=.6,flip=s<0); turned(g,lk-[s*.08,0,0],[(.07,0),(.07,.16),(.001,.16)],'steel',10,(s,0,0),.6,False)
    v=np.array([s*1.16,-4.45,1.68]); r(lk+[0,0,.12],v,.03,.06); r(v+[0,0,.04],v+[0,.10,-.72],.03,.06); r(v+[0,.10,-.72],xh+[s*.05,.0,-.08],.03,.05); turned(g,(s*1.10,-5.0,1.68),[(.022,0),(.022,.6)],'steel',8,(0,1.,0),.7); r(lk+[0,0,.12],lk+[-s*.05,.35,.62],.03,.05); r(lk+[-s*.05,.35,.62],(s*1.05,2.6,2.05),.03,.05)
    for y in DY[:3]: leaves(g,s*.60,y+.35,y+1.2,1.30,5,lite,.10,.08,K_)
    for y in DY: box(g,(s*.70,y-DR-.10,.86),(.12,.05,.42),0,I[K_],.6); r((s*.74,y-DR-.08,1.35),(s*.74,y-DR-.08,1.05),.05,.05,K_)
    box(g,(s*1.02,3.10,.86),(.06,1.5,.24),0,I[K_],.5); leaves(g,s*1.02,2.5,3.7,1.16,6,lite,.10,.12,K_); [box(g,(s*1.02,3.10+k*.55,.62),(.07,.12,.4),0,I[K_],.6) for k in(-1,1)]
    # sand pipes, injector under the cab
    tube(g,curve([(s*.90,-2.1,ZC+.1),(s*1.0,-2.5,2.1),(s*.86,-2.85,1.5),(s*.80,-2.98,.42)],16),.024,K_,6); tube(g,curve([(s*.96,2.6,1.9),(s*1.10,2.7,1.2),(s*1.10,3.9,.9),(s*1.0,5.2,.9)],16),.035,K_,7); turned(g,(s*1.12,4.2,1.02),[(.09,0),(.09,.5),(.05,.55),(.05,.8)],K_,10,(0,1.,0),.6,False)
def mika_deck(S,g,lite):
    """frame, footplates with their white edge, front beam, steps, coupler and foot board"""
    for s in(-1,1):
        box(g,(s*.52,-.95,1.06),(.06,12.6,.56),0,I[K_],.45); L=[(-4.80,2.03),(-6.12,2.03),(-6.42,1.98),(-6.62,1.78),(-6.72,1.50),(-6.90,1.32),(-7.40,1.27)]; Y=[(3.1,2.03),*L]
        P=lambda x,dz:np.array([(x,y,z+dz) for y,z in Y]); grid(g,np.array([P(s*.86,0),P(s*1.47,0)]),I[K_],smooth=False,rnd=.6,flip=s<0); grid(g,np.array([P(s*.86,-.03),P(s*1.47,-.03)]),I[K_],smooth=False,rnd=.4,flip=s>0)
        E=P(s*1.47,.005); grid(g,np.array([E+[0,0,.0],E+[0,0,-.085]]),I[W_],smooth=False,rnd=.5,flip=s>0); grid(g,np.array([E+[0,0,0],E+[-s*.035,0,0]]),I[W_],smooth=False,rnd=.5,flip=s<0)
        if not lite:
            for y,z in((-6.55,1.60),(-6.35,1.99)): box(g,(s*1.16,y,z),(.58,.26,.025),0,I[K_],.75); box(g,(s*1.16,y+.12,z-.16),(.58,.02,.32),0,I[K_],.45)
            [bar(g,(s*.90,y,1.80),(s*1.42,y,1.98),.05,.05,K_) for y in(-4.6,-3.1,-1.4,.2,1.8)]; [box(g,(s*1.30,y,1.92),(.03,.05,.16),0,I[K_],.6) for y in np.arange(-4.5,3,.75)]
            bar(g,(s*.50,-6.92,2.02),(s*.40,-7.42,1.28),.07,.07,K_,.6); tube(g,curve([(s*.98,-6.60,2.02),(s*.62,-6.98,1.88),(s*.52,-7.10,1.62),(s*.62,-7.28,1.36),(s*.52,-7.40,1.30)],22),.028,W_,8)
            tube(g,curve([(s*1.38,-7.60,.95),(s*1.40,-7.72,1.02),(s*1.40,-7.72,1.28),(s*1.36,-7.70,1.35),(s*1.0,-7.68,1.36),(s*.42,-7.66,1.36)],24),.024,W_,8)
        box(g,(s*.62,-7.78,.62),(.07,.05,.72),0,I[K_],.5); box(g,(s*.62,-7.66,.95),(.07,.28,.05),0,I[K_],.5)
    box(g,(0,-7.53,1.03),(2.86,.16,.46),0,I[K_],.55); box(g,(0,-7.20,1.27),(2.86,.62,.03),0,I[K_],.7); box(g,(0,-5.6,1.72),(1.3,1.5,.55),0,I[K_],.4); box(g,(0,-7.90,.28),(2.0,.26,.05),0,I[W_],.6)
    box(g,(0,-7.72,.90),(.34,.30,.34),0,I[K_],.5); box(g,(0,-7.96,.88),(.17,.36,.24),0,I[K_],.6); turned(g,(.05,-8.16,.72),[(.13,0),(.13,.32),(.001,.32)],K_,12,(0,0,1.),.6,False); box(g,(-.15,-8.18,.88),(.12,.24,.26),0,I[K_],.65)
    if lite: return
    tube(g,curve([(.52,-7.62,1.0),(.54,-7.78,.98),(.46,-7.86,.80),(.30,-7.86,.62),(.24,-7.82,.55)],16),.034,K_,8); turned(g,(.52,-7.62,1.0),[(.06,0),(.06,.10),(.001,.10)],K_,10,(0,-1.,0),.6,False); S.put('rivet',[seat((x,-7.615,z),(0,-1,0),.020) for x in np.arange(-1.32,1.33,.22) for z in(.86,1.20)])
    for y in(-6.62,*DY,3.1): axle(g,y,.43 if y<-6 else .53 if y>3 else DR,.70,.085,K_)
def mika_cab(S,g,lite):
    y0,y1=3.10,5.35; w=1.44; z0,z1=1.42,3.30; a=np.linspace(0,np.pi,13); arch=lambda k,e=0.:[(np.cos(t)*(w+e),z1+k*np.sin(t)) for t in a]
    for s in(-1,1):   # side with its window, rounded in front
        O=np.array([(y0,z0+.55),(y0+.35,z0),(y1,z0),(y1,z1),(y0,z1)]); H_=[(y0+.45,2.42),(y0+1.25,2.42),(y0+1.25,3.05),(y0+.80,3.12),(y0+.55,3.02),(y0+.45,2.80)]
        for x,f in((s*w,s>0),(s*(w-.04),s<0)): q,A=tri(O,[np.array(H_)]); V=np.c_[np.full(len(A),x),A]; up=lambda k:k if (np.cross(A[k[1]]-A[k[0]],A[k[2]]-A[k[0]])>0)==f else k[::-1]; g.add(V,[[int(b) for b in up(k)] for k in q],None,I[K_],.5)
        if not lite:
            [tube(g,[(s*(w+.03),y1-.08+d,z0+.3),(s*(w+.03),y1-.08+d,z1-.35)],.018,W_,7) for d in(0,)]; Q=frame((s*(w+.006),y0+1.62,2.0),(0,s*1.,0),(-s*1.,0,0),(0,0,1.)); box(g,(s*w,y0+1.62,2.0),(.012,.78,.26),0,I[W_],.5); box(g,(s*(w+.003),y0+1.62,2.0),(.012,.74,.22),0,I[K_],.5); Q[0,3]=s*(w+.012); number(g,Q,(('미카',.13,-.21,0,.14),('3',.09,-.03,-.03,.1),('244',.15,.18,0,.115)))
            box(g,(s*w,y0+.85,2.40),(.10,.86,.04),0,I[K_],.7); [box(g,(s*(w-.02),y1+.02,z),(.34,.24,.03),0,I[K_],.7) for z in(.62,1.02)]; [box(g,(s*(w-.02)+k*.17,y1+.12,.98),(.02,.03,.9),0,I[K_],.5) for k in(-1,1)]
            box(g,(s*(w+.02),y0+1.32,2.75),(.03,.04,.62),0,I[K_],.6)
    f=[(-w,1.95),(w,1.95),*arch(.42)]; h=[[(s*x,z) for x,z in(((1.06,2.55),(1.32,2.55),(1.32,3.22),(1.06,3.38))[::s])] for s in(-1,1)]; q,A=tri(np.array(f),[np.array(k) for k in h])
    for y,o in((y0,1),(y0+.04,-1)): V=np.c_[A[:,0],np.full(len(A),y),A[:,1]]; up=lambda k:k if (np.cross(A[k[1]]-A[k[0]],A[k[2]]-A[k[0]])>0)==(o>0) else k[::-1]; g.add(V,[[int(b) for b in up(k)] for k in q],None,I[K_],.45)
    for r,o in((.05,1),(.0,-1)): P=np.array([[(x,y,z+r) for x,z in arch(.46,.10)] for y in(y0-.16,y1+.42)]); grid(g,P,I[K_],smooth=True,rnd=.55,flip=o<0)
    [grid(g,np.array([[(x,y,z+k) for x,z in arch(.46,.10)] for k in(0,.05)]),I[K_],smooth=True,rnd=.6,flip=y>4) for y in(y0-.16,y1+.42)]; box(g,(0,4.2,1.90),(2*w-.1,2.3,.05),0,I['dark'],.3); turned(g,(0,3.7,ZC-.1),[(.85,0),(.85,.5),(.80,.55),(.001,.55)],K_,20,(0,1.,0),.35,False); lite or [box(g,(s*1.0,4.75,2.25),(.55,.5,.08),0,I['umber'],.4) for s in(-1,1)]
def mika_tender(S,g,lite):
    y0,y1=5.85,13.15; w=1.42; m=(y0+y1)/2; box(g,(0,m,1.13),(2.5,y1-y0,.26),0,I[K_],.45); [box(g,(s*1.32,m,1.13),(.10,y1-y0+.1,.30),0,I[K_],.55) for s in(-1,1)]
    c=lambda k,z:[(np.array([x,y,z])) for x,y in [(sx*(w-.22)+np.cos(t)*.22*1,sy+np.sin(t)*.22) for sx,sy,t0 in((1,y0+.22,-90),(1,y1-.22,0),(-1,y1-.22,90),(-1,y0+.22,180)) for t in np.radians(np.linspace(t0,t0+90,2 if lite else 5))]]
    for z0,z1,r in((1.27,3.02,.45),): R=np.array([c(0,z0),c(0,z1)]); R=np.concatenate([R,R[:,:1]],1); grid(g,R,I[K_],smooth=False,rnd=r); g.add(np.array(c(0,z1-.02)),[list(range(len(c(0,0))))],None,I[K_],.5)
    # coal space: plates lean out over the sides, an open back
    for s in(-1,1): grid(g,np.array([[(s*w,y0+.1,3.02),(s*w,y0+3.6,3.02)],[(s*(w+.02),y0+.1,3.42),(s*(w+.02),y0+3.3,3.42)]]),I[K_],smooth=False,rnd=.5,flip=s<0); grid(g,np.array([[(s*(w-.03),y0+.1,3.02),(s*(w-.03),y0+3.6,3.02)],[(s*(w-.02),y0+.1,3.42),(s*(w-.02),y0+3.3,3.42)]]),I[K_],smooth=False,rnd=.35,flip=s>0)
    box(g,(0,y0+3.55,3.22),(2*w-.05,.04,.40),0,I[K_],.5); turned(g,(0,y1-1.2,3.0),[(.30,0),(.30,.12),(.33,.13),(.33,.17),(.001,.20)],K_,18,(0,0,1.),.6,False)
    for y in(y0+1.45,y1-1.45):
        for q in(-.88,.88):
            [wheel(g,(s*.74,y+q,.43),.43,lite,K_,9,s,None,.13,True) or ring_(g,(s*(.74+.066),y+q,.43),.385,.425,s) for s in(-1,1)]; lite or axle(g,y+q,.43,.70,.07,K_)
        for s in(-1,1): plate_x(g,[(y-1.12,.62),(y-.66,.62),(y-.36,.34),(y+.36,.34),(y+.66,.62),(y+1.12,.62),(y+1.12,.80),(y+.52,.86),(y-.52,.86),(y-1.12,.80)],s*1.02,.10,K_,.5); [turned(g,(s*1.06,y+q,.62),[(.12,0),(.12,.10),(.05,.12),(.001,.12)],K_,10,(s,0,0),.65,False) for q in(-.88,.88)]; lite or [coil(g,(s*1.05,y+k,.42),.07,.34,5,K_) for k in(-.18,0,.18)]
    if lite: return
    for s in(-1,1): S.put('rivet',[seat((s*(w+.0),y,z),(s,0,0),.014) for y in np.arange(y0+.4,y1-.3,.16) for z in(1.36,2.94)]+[seat((s*w,y,z),(s,0,0),.014) for y in(y0+2.4,y0+4.9) for z in np.arange(1.5,2.9,.16)]); Q=frame((s*(w+.008),m,2.15),(0,s*1.,0),(-s*1.,0,0),(0,0,1.)); [tube(g,[(s*(w+.05),y,1.45),(s*(w+.05),y,2.85)],.018,W_,7) for y in(y0+.16,y1-.16)]
    [tube(g,[(x,y1+.05,1.0),(x,y1+.05,3.3),(x,y1-.12,3.36)],.018,K_,6) for x in(.55,.95)]; [tube(g,[(.55,y1+.05,z),(.95,y1+.05,z)],.014,K_,6) for z in np.arange(1.15,3.1,.30)]; box(g,(0,y1+.10,1.0),(2.6,.14,.36),0,I[K_],.55); box(g,(0,y1+.34,.88),(.2,.4,.26),0,I[K_],.6)
def ballast(S,P,n,half,z=0.,seed=7,size=(.04,.085),mat='railstone'):
    """loose broken stone strewn over a track bed. P: points (x, y, z) along its middle; n: stones for each metre; half: half the width it covers"""
    r=np.random.default_rng(seed); P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
    for v in range(3):
        V=r.normal(size=(6,3)); V=V/np.linalg.norm(V,axis=1)[:,None]*[1.,.8,.62]; m=M(); m.add(np.array([[1,0,0],[0,.8,0],[-1,0,0],[0,-.8,0],[.1,.1,.62],[-.1,-.1,-.5]])*r.uniform(.8,1.15,(6,1)),[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],None,I[mat],.15+.35*v); S.lib[f'ballast{mat}{v}']=('m',m); k=int(n*d[-1]/3); s=r.uniform(0,d[-1],k); q=np.array([np.interp(s,d,P[:,i]) for i in range(3)]).T; i=np.clip(np.searchsorted(d,s)-1,0,len(P)-2); u=(P[i+1]-P[i])[:,:2]; u/=np.linalg.norm(u,axis=1)[:,None]; o=r.uniform(-half,half,k)
        S.put(f'ballast{mat}{v}',[T((a[0]-w[1]*b,a[1]+w[0]*b,a[2]+z),rz=r.uniform(0,6.28),s=(e,e,e)) for a,w,b,e in zip(q,u,o,r.uniform(*size,k))])
def mika():
    """the painted 2-8-2 beside the road: number 244 of the third Mikado class, 21 m with its tender, on its own piece of track"""
    out=[]
    for lite in(True,False):
        S=H.Scene(); lite or small(S,K_); g=S.g('mika'); mika_boiler(S,g,lite); mika_deck(S,g,lite); mika_cab(S,g,lite); mika_tender(S,g,lite)
        for s in(-1,1): mika_cylinder(S,g,s,lite); mika_gear(S,g,s,lite)
        lite or ballast(S,[(0,-9.6,-.17),(0,14.6,-.17)],34,1.6); y0,y1=-9.6,14.6; m=(y0+y1)/2; t=S.g('bed'); [box(t,(s*.755,m,-.075),(.07,y1-y0,.15),0,I['rail'],.5) for s in(-1,1)]; [box(t,(s*.755,m,-.004),(.05,y1-y0,.012),0,I['steel'],.6) for s in(-1,1)]; extrude(t,[(-2.2,-.9),(2.2,-.9),(1.55,-.17),(-1.55,-.17)],y1-y0,I['greygravel'],T=T((0,m,0)),rnd=.5)
        b=M(); box(b,(0,0,0),(2.45,.22,.16),0,I['umber'],.5); S.lib['tie']=('m',b); S.put('tie',[T((0,y,-.23)) for y in np.arange(y0+.3,y1,.62)]); out.append(S)
    return out[0],out[1],[pt('mikaplate',-.02,-7.1,ZC+.08),pt('headlamp',0,-7.15,ZC+1.38),pt('sidedome',.5,-3.95,ZC+1.2,(1,0,.3)),pt('sidecyl',1.62,-5.58,1.1,(1,0,0)),pt('siderod',1.05,-1.4,1.0,(1,0,0)),pt('tender',1.45,9.6,2.2,(1,0,0))]
MAKE=dict(jangdan=jangdan,mika=mika)
