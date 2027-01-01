"""Jangtaesan forest of dawn redwoods, Daejeon: a ramped steel tower, a suspension footbridge with one tall mast, a timber walk on forked steel posts through the trees, the pond with its curved deck, and the houses at the edge of the wood.
Sizes on record: bridge 140 m long with a 45 m mast, walk 196 m long and 10 to 16 m up, tower 27 m high with a 175 square metre deck. All other proportions are read off photographs.
Makers follow landmarks.py: x east, y north, z up, metres, z=0 the ground at the foot. They return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod,run,slab,face
from masonry import pt
from fishpond import redwood
UP=np.array([0,0,1.]); ORANGE='ruststeel'; DECK='greydeck'
def tube(g,P,r,mat,n=5): [rod(g,a,b,r,mat,n) for a,b in zip(P[:-1],P[1:])]
def curl(P,k=3):
    """rounds the corners of an open path"""
    P=np.asarray(P,float)
    for _ in range(k): P=np.r_[P[:1],np.stack([P[:-1]*.75+P[1:]*.25,P[:-1]*.25+P[1:]*.75],1).reshape(-1,P.shape[1])[1:-1],P[-1:]]
    return P
def loft(g,C,X,Y,w,d,mat):
    """a tapering bar of four sides along the centres C, w wide along X and d along Y"""
    C=np.asarray(C,float); Q=np.stack([C+X*w[:,None]*a/2+Y*d[:,None]*b/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],1); n=len(C); V=Q.reshape(-1,3); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; F=[];U=[]
    for i in range(n-1):
        for k in range(4): j=(k+1)%4; F.append([4*i+k,4*i+j,4*i+4+j,4*i+4+k]); s=(w if k%2==0 else d)[i]; U.append([(0,L[i]),(s,L[i]),(s,L[i+1]),(0,L[i+1])])
    F+= [[3,2,1,0],[4*n-4,4*n-3,4*n-2,4*n-1]]; U+=[[(0,0),(1,0),(1,1),(0,1)]]*2; g.add(V,F,U,I[mat],.5)
def leaf_plate(g,c,u,v,mat): g.add([c-u,c+v*.55,c+u,c-v*.55],[[0,1,2,3],[3,2,1,0]],[[(0,0),(1,0),(1,1),(0,1)]]*2,I[mat],.5)

def strokes(c):
    """like prison.syllable, with the khieukh, the vowel we and the closing phieuph its table lacks"""
    from prison import JAMO
    J={**JAMO,'ㅋ':((.05,.95,.92,.95),(.92,.95,.80,0),(.05,.52,.88,.52)),'ㅞ':((0,.38,.50,.38),(.26,.38,.26,.02),(.68,.96,.68,.04),(.96,1,.96,0),(.48,.20,.68,.20))}
    n=ord(c)-0xAC00; a='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'[n//588]; v='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'[n//28%21]; f={1:'ㄱ',4:'ㄴ',8:'ㄹ',16:'ㅁ',17:'ㅂ',21:'ㅇ',26:'ㅍ'}.get(n%28); lo=.40 if f else 0.
    P=[(a,(.12,lo+(1-lo)*.52,.88,1)),(v,(0,lo,1,lo+(1-lo)*.44))] if v in 'ㅗㅛㅜㅡㅠ' else [(a,(.06,lo+(1-lo)*.45,.56,1)),(v,(0,lo,1,1))] if v in 'ㅘㅚㅝㅢㅞ' else [(a,(.02,lo+.04,.55,.96)),(v,(.56,lo-.02,1,1))]
    if f: P.append((f,(.18,0,.86,.32)))
    return [(x0+(x1-x0)*p,z0+(z1-z0)*q,x0+(x1-x0)*r,z0+(z1-z0)*t) for k,(x0,z0,x1,z1) in P for p,q,r,t in J[k]]
def words(g,W,text,at,e,y,mat='white',t=.12):
    """raised Hangul, e high, on the plane y of W"""
    for i,c in enumerate(text):
        x,z=at(i)
        for s in strokes(c): p,q=(np.array(s).reshape(2,2)-.5)*e+[x,z]; L=np.linalg.norm(q-p); u=(q-p)/L; box(g,(0,0,0),(L+t*e*.8,.05,t*e),0,I[mat],.5,T=W@frame(((p+q)[0]/2,y,(p+q)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))

SCRIPT=[[(.9,1.5),(.6,1.7),(.25,1.5),(.3,1.15),(.7,.8),(.75,.35),(.4,.05),(0,.2)],[(1.2,1.7),(1.1,0)],[(1.6,.8),(1.15,.45),(1.65,0),(1.9,.2)],[(1.95,.8),(2.0,.3),(2.3,.2),(2.5,.8),(2.35,-.4),(2.05,-.6),(1.95,-.3),(2.7,.3)],[(3.0,1.5),(2.9,.25),(3.15,0),(3.4,.3)],[(2.7,1.0),(3.3,1.05)],[(3.75,.8),(3.45,.5),(3.55,.05),(3.9,.05),(4.0,.5),(3.75,.8),(4.3,.7)],[(4.3,.8),(4.35,.1),(4.7,.2),(4.8,.7),(4.85,.1),(5.2,.2),(5.25,.8),(5.5,.7)],[(5.5,.4),(5.9,.55),(5.85,.8),(5.55,.6),(5.6,.05),(6.1,.2)],[(6.15,.75),(6.2,0)],[(6.2,.45),(6.4,.8),(6.65,.7)]]
# the tower
def sky_tower(h=25.3,low=12.3,pitch=2.97,R=7.9,r=5.55,sign='스카이타워'):
    """eight steel posts round a hollow core with a ramp that climbs from the skyway to an open deck under a white parasol"""
    A=lambda k:np.radians(22.5+45*np.asarray(k,float)); at=lambda k,q,z:np.stack([q*np.cos(A(k)),q*np.sin(A(k)),np.broadcast_to(np.asarray(z,float),np.shape(np.cos(A(k))))],-1); N=int(round((h-low)/pitch*8)); k0=0; Z=lambda i:low+i*pitch/8; O=ORANGE
    def make(lite):
        S=H.Scene(); g=S.g('b'); m=6 if lite else 10
        box(g,(0,0,-.2),(.1,.1,.1),0,I['concrete']); q=at(np.arange(8),R+1.3,.12); g.add(np.r_[q,q-[0,0,.9]],[list(range(8))]+[[(i+1)%8,i,8+i,8+(i+1)%8] for i in range(8)],None,I['concrete'],.5)
        for k in range(8):
            p=at(k,R,0.); rod(g,p,p+UP*(h+1.95),.20,O,m); lathe(g,[(.20,h+1.95),(.17,h+2.03),(0,h+2.10)],m,I[O],c=(*p[:2],0)); p=at(k,r,0.); rod(g,p,p+UP*(h-.2),.15,O,m)
            a,b=at(k,R,0.),at(k,r,0.)
            for z in np.arange(4.1,low-1,4.1): rod(g,a+UP*z,b+UP*z,.09,O,4); rod(g,a+UP*z,at(k+1,R,z),.10,O,m-1); lite or rod(g,b+UP*z,at(k+1,r,z),.08,O,5)
            if k%2==0: [rod(g,at(k+i,R,z0),at(k+1-i,R,z1),.075,O,4) for z0,z1 in((.2,4.1),(4.1,8.2),(8.2,low-.4)) for i in(0,1)]
            for i in range(N+1):   # a beam under the ramp at every post
                if (k0+i)%8==k: rod(g,a+UP*(Z(i)-.28),b+UP*(Z(i)-.28),.10,O,4)
            # forked struts that carry the deck from the inner posts
            for s in(-1,1): c=at(k,r,h-5.2); rod(g,c,at(k+s*.30,2.5,h-.35),.11,O,m-1)
            rod(g,at(k,r,h-.32),at(k,.3,h-.32),.10,O,4); rod(g,a+UP*(h-.32),b+UP*(h-.32),.10,O,4)
        def flat(i,j,z0,z1,q0=r,q1=R-.16):   # one side of the eight-sided ring, level across
            a,b,c,d=at(i,q0,z0),at(i,q1,z0),at(j,q1,z1),at(j,q0,z1); L=np.linalg.norm(b-c); w=q1-q0; g.add([a,b,c,d],[[0,1,2,3]],[[(0,0),(w,0),(w,L),(0,L)]],I[DECK],.5); dn=UP*.12; g.add([a-dn,b-dn,c-dn,d-dn],[[3,2,1,0]],None,I['blackmetal'],.5)
            for p,q in((b,c),(a,d)): e=(q-p)/np.linalg.norm(q-p); n_=np.cross(e,UP); n_/=np.linalg.norm(n_); box(g,(0,0,-.13),(np.linalg.norm(q-p),.10,.34),0,I[O],T=frame((p+q)/2,e,-n_,np.cross(e,-n_)))
        def rails(p,q,n):
            d=q-p; o=((p+q)/2)*[1,1,0]; o/=np.linalg.norm(o); [rod(g,p+UP*t,q+UP*t,.018 if t<1.1 else .032,'zincwhite',3 if t<1.1 else 5) for t in ((.36,.72,1.12) if lite else (.14,.30,.46,.62,.78,.94,1.12))]
            for t in np.arange(1,n)/n: c=p+d*t; rod(g,c-UP*.2,c+UP*1.10,.035,O,4)
        for i in range(N):
            a,b=k0+i,k0+i+1; flat(a,b,Z(i),Z(i+1)); rails(at(a,R-.10,Z(i)),at(b,R-.10,Z(i+1)),3); rails(at(a,r+.02,Z(i)),at(b,r+.02,Z(i+1)),2)
        # the deck: the whole eight sides but for the well the ramp comes up through
        q=at(np.arange(8),r,h); g.add(q,[list(range(8))],[q[:,:2]],I[DECK],.5); q=q-UP*.14; g.add(q,[list(range(8))[::-1]],None,I['blackmetal'],.5); e=(k0+N)%8
        for i in range(8):
            if i<3: flat(e+i,e+i+1,h,h); rails(at(e+i,R-.10,h),at(e+i+1,R-.10,h),3)
            elif i<7: rails(at(e+i,r+.10,h),at(e+i+1,r+.10,h),2)
        rails(at(e+3,r,h),at(e+3,R-.1,h),1)
        # parasol
        rod(g,(0,0,h),(0,0,h+4.1),.085,'steel',8); rod(g,(0,0,h+4.1),(0,0,h+7.2),.028,'steel',4); n=8 if lite else 16; t=np.arange(n)/n*2*np.pi; pr=[(.12,4.12),(.95,3.90),(1.9,3.50),(2.75,3.02)]; K=[np.c_[np.cos(t)*a,np.sin(t)*a,np.full(n,h+b)-(.10*(np.cos(t*8)*.5-.5)*(a>2.7) if not lite else 0)] for a,b in pr]+[np.c_[np.cos(t)*2.74,np.sin(t)*2.74,np.full(n,h+2.80)]]
        for a,b in zip(K[:-1],K[1:]): g.add(np.r_[a,b],[[n+i,n+(i+1)%n,(i+1)%n,i] for i in range(n)],None,I['cleanwhite'],.5,True); g.add(np.r_[a,b]-[0,0,.03],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I['cleanwhite'],.5,True)
        for i in range(8): b=i/8*2*np.pi+.2; o=np.array([np.cos(b),np.sin(b),0]); rod(g,(0,0,h+2.35),o*1.7+UP*(h+3.42),.022,'blackmetal',3); lite or rod(g,o*.1+UP*(h+3.98),o*2.7+UP*(h+2.95),.016,'blackmetal',3)
        # curled silver stems with leaves in the hollow core
        rn=np.random.default_rng(4)
        for s in range(5):
            u=np.linspace(0,1,14 if lite else 40); b=s/5*2*np.pi+np.sin(u*5+s)*.7+u*1.5; q=2.6+.9*np.sin(u*7+s*1.7); P=np.c_[np.cos(b)*q,np.sin(b)*q,.1+u*(h-2.2)]; tube(g,P,.055,'steel',4 if lite else 6)
            for i in range(3 if lite else 1,len(P),3 if lite else 2):
                w=rn.uniform(0,6.28); v=np.array([np.cos(w),np.sin(w),rn.uniform(-.2,.7)])*rn.uniform(.32,.5); leaf_plate(g,P[i]+v,v,np.array([-v[1],v[0],.1]),('steel','slateblue','slateblue','sheetgrey')[int(rn.integers(4))])
        for c in range(6 if not lite else 0):   # butterflies on the stems
            b=rn.uniform(0,6.28); p=np.array([np.cos(b)*3.,np.sin(b)*3.,rn.uniform(12,h-3)]); [leaf_plate(g,p+np.array([np.cos(b+s*1.2),np.sin(b+s*1.2),.25])*.32,np.array([np.cos(b+s*1.2),np.sin(b+s*1.2),.35])*.34,np.array([-np.sin(b),np.cos(b),.8])*.30,'cobaltglass') for s in(-1,1)]
        # the English name in script on the railing next to it
        a,c=at(1,R+.10,h-7.6),at(2,R+.10,h-7.6); e=(c-a)/np.linalg.norm(c-a); W=frame(a*.62+c*.38,e if np.cross(e,UP)@a<0 else -e,-(a+c)*[1,1,0]/np.linalg.norm(((a+c)*[1,1,0])),UP); lite or [rod(g,(W@[x0*.42-1.35,0,z0*.42,1])[:3],(W@[x1*.42-1.35,0,z1*.42,1])[:3],.028,'cleanwhite',4) for q in SCRIPT for (x0,z0),(x1,z1) in zip(q[:-1],q[1:])]
        # name down the post that faces the wood
        a=A(1); o=np.array([np.cos(a),np.sin(a),0]); W=frame(o*(R+.24),(-o[1],o[0],0),-o,(0,0,1.)); box(g,(0,.02,h-3.0-2.6),(.10,.06,6.3),0,I[O],T=W); words(g,W,sign,lambda i:(0,h-3.0-i*1.28),.98,-.05,'cleanwhite',.13)
        return S
    return make(True),make(False),[pt('skytower',R*.7,R*.7,h-6),pt('skyparasol',0,0,h+3.6)]

# the bridge
def sky_span(n_end=(-10.2,105.,28.6),s_end=(3.3,-33.,21.2),deck=20.8,sag=1.2,mast=45.,w=1.9):
    """suspension footbridge with one mast near its southern end: two leaning legs that meet under a pair of horns and draw in again below the walkway"""
    n,s=np.array(n_end,float),np.array(s_end,float); m=np.array([0,0,deck]); d=(s-n)*[1,1,0]; d/=np.linalg.norm(d); X=np.array([-d[1],d[0],0]); X=X if X[0]>0 else -X; Ln=np.linalg.norm((m-n)[:2]); Ls=np.linalg.norm((s-m)[:2]); top=mast-3.4   # X points east
    def line(t):   # t: metres from the northern end
        t=np.asarray(t,float); u=np.clip(t/Ln,0,1); v=np.clip((t-Ln)/Ls,0,1); z=np.where(t<=Ln,n[2]+(deck-n[2])*u-sag*4*u*(1-u),deck+(s[2]-deck)*v-.25*4*v*(1-v)); k=np.where(t<=Ln,0,1)[...,None]; q=np.where(k==0,n+(m-n)*u[...,None],m+(s-m)*v[...,None]); return np.concatenate([q[...,:2],z[...,None]],-1)
    def cable(t,e):   # and the cable of side e above it
        t=np.asarray(t,float); p=line(t); u=np.clip(t/Ln,0,1); v=np.clip((t-Ln)/Ls,0,1); lo=n[2]+1.75-1.1*np.sin(np.pi*np.clip(u/.36,0,1)); z=np.where(t<=Ln,lo+(top-n[2]-1.75)*u**2.35,top+(s[2]+1.3-top)*(v*1.28-.28*v*v)); o=np.where(t<=Ln,1.62-.77*u**1.6,.85+.77*v**.8); return np.concatenate([p[...,:2]+X[:2]*(e*o)[...,None],z[...,None]],-1)
    def make(lite):
        S=H.Scene(); g=S.g('b'); st=3.; L=Ln+Ls; T_=np.linspace(0,L,int(round(L/st))+1); C=line(T_); NN=np.broadcast_to(X,C.shape)
        def strip(a,b,z0,z1,mat,low=True):
            p,q=C+X*a+UP*z0,C+X*b+UP*z0; face(g,np.stack([p,q],1),mat); low and face(g,np.stack([p-UP*(z0-z1),q-UP*(z0-z1)],1),mat,-UP)
        for a,b,mt in((-w/2,-.31,'sheetgrey'),(-.31,.31,'blackmetal'),(.31,w/2,'sheetgrey')): strip(a,b,0,-.05,mt)
        for a,b in zip(C[:-1],C[1:]):
            c=(a+b)/2; e=(b-a)/np.linalg.norm(b-a); W=frame(c,e,-X,np.cross(e,-X)); l=np.linalg.norm(b-a)
            for u in(-1,1): box(g,(0,u*(w/2+.05),-.10),(l,.10,.30),0,I['zincwhite'],T=W)
            if not lite:
                for u in(-.31,.31): box(g,(0,u,-.16),(l,.08,.20),0,I['zincwhite'],T=W)
                for k in(-1,0): [box(g,(k*l/2+.02,u*.63,.006),(.03,.60,.006),0,I['metal'],T=W) for u in(-1,1)]
                for k in np.arange(-l/2+.1,l/2,.16): box(g,(k,0,.008),(.045,.60,.012),0,I['steel'],T=W)
        for t,p in zip(T_[1:-1],C[1:-1]):   # crossbeams reach out to the hangers
            if abs(t-Ln)<1.: continue
            box(g,(0,0,-.30),(3.5,.13,.20),0,I['zincwhite'],T=frame(p,X,d,UP))
            for e in(-1,1):
                k=cable(t,e); f=p+X*e*1.62-UP*.2; rod(g,f,k,.014 if not lite else .022,'blackmetal',3 if lite else 5); lite or (rod(g,k-UP*.08,k-UP*.82,.036,'zincwhite',6),rod(g,k-(cable(t+.2,e)-k),k+(cable(t+.2,e)-k),.078,'metal',8))
        tt=np.linspace(0,Ln,24 if lite else 60); t2=np.linspace(Ln,L,10 if lite else 22)
        for e in(-1,1):
            for q in(tt,t2):
                P=cable(q,np.full(len(q),e)); P[0 if q is t2 else -1]=[*(m+X*e*.85)[:2],top]; tube(g,P,.055,'zincwhite',4) if lite else [tube(g,P+X*a+UP*b,.021,'zincwhite',5) for a,b in((-.042,-.022),(0,-.022),(.042,-.022),(-.021,.022),(.021,.022))]
            # wind ropes in a flat bow under the walkway
            P=C+X*e*(1.62+2.3*np.sin(np.pi*np.clip(T_/Ln,0,1)))[:,None]-UP*(.4+3.2*np.sin(np.pi*np.clip(T_/Ln,0,1)))[:,None]; tube(g,P[T_<=Ln],.028,'steel',3); lite or [rod(g,p,q,.012,'steel',3) for p,q in zip(P[2:-13:2],(C+X*e*1.62-UP*.3)[2:-13:2])]
            # railing that leans out and curls back to the hand
            K=[(w/2,-.05),(w/2+.17,.28),(w/2+.25,.66),(w/2+.16,1.12)]; off=lambda z:np.interp(z,[k[1] for k in K],[k[0] for k in K]); E=lambda q,z,o=0.:q+X*e*(off(z)+o)+UP*z; Tr=np.linspace(0,L,int(L/1.5)+1); q=line(Tr)
            if lite: [tube(g,E(C,z),.024,'zincwhite',3) for z in(.35,.72)]; tube(g,E(C,1.14),.045,'pine',4); [tube(g,[E(p,z) for z in(0.,.66,1.12)],.04,'slatepaint',3) for p in C]
            else:
                for z in(.16,.35,.54,.73,.92): tube(g,E(q,z,-.04),.024,'zincwhite',5)
                tube(g,E(q,1.15),.045,'pine',8)
                for p in q:
                    J=[E(p,z) for _,z in K]; [box(g,(0,0,0),(np.linalg.norm(b-a)+.03,.13,.035),0,I['slatepaint'],T=frame((a+b)/2,(b-a)/np.linalg.norm(b-a),np.cross(d,(b-a)/np.linalg.norm(b-a)),d)) for a,b in zip(J[:-1],J[1:])]
        # mast
        zz=np.array([.6,4.,9.,14.,18.,deck,27.,33.3,38.,top]); half=np.array([1.05,1.45,2.2,2.78,2.98,2.92,2.45,1.92,1.40,.84]); wd=np.array([1.0,.95,.95,.95,.95,.92,.86,.80,.74,.70]); dp=np.array([1.5,1.5,1.5,1.45,1.4,1.35,1.25,1.15,1.05,1.0])
        if not lite: q=np.linspace(0,1,25); u=np.linspace(0,1,len(zz)); from scipy.interpolate import PchipInterpolator as Pc; z2=np.interp(q,u,zz); half,wd,dp=(Pc(zz,v)(z2) for v in(half,wd,dp)); zz=z2
        for e in(-1,1):
            loft(g,X*(e*half)[:,None]+UP*zz[:,None],X,d,wd,dp,'cleanwhite')
            h_=[(.42,top-.05),(1.24,top-.05),(1.50,top+1.2),(2.12,mast),(1.38,top+1.75),(.86,top+.85),(.42,top+.55)]; q=np.array(h_); q=q if e>0 else (q*[-1,1])[::-1]; extrude(g,q,.80,I['cleanwhite'],T=frame((0,0,0),X,np.cross(UP,X),UP))
            box(g,(e*.83,0,top-.10),(.92,1.10,.30),0,I['zincwhite'],T=frame((0,0,0),X,d,UP)); rod(g,X*e*1.0+UP*top,X*e*1.0+UP*(mast+1.6),.022,'steel',4)
        W=frame((0,0,0),X,d,UP); box(g,(0,0,33.3),(3.2,.80,.85),0,I['cleanwhite'],T=W); box(g,(0,0,deck-1.0),(5.2,.75,.80),0,I['cleanwhite'],T=W); box(g,(0,0,top-.1),(.9,.5,.5),0,I['zincwhite'],T=W); box(g,(0,0,-.1),(5.2,3.6,1.5),0,I['concrete'],T=W)
        # timber landings and the blocks that hold the cables
        for p,k,l,b in((n,-1,5.,4.6),(s,1,6.2,5.6)):
            W=frame(p+d*k*l/2,d,-X,UP); step=.16 if not lite else 1.24
            for u in np.arange(-l/2+step/2,l/2,step): box(g,(u,0,-.04),(step*.93,b,.06),0,I[DECK],T=W)
            for v in(-1,1): box(g,(0,v*b/2,-.22),(l,.12,.30),0,I['decking'],T=W)
            sides=[((-l/2,v*b/2),(l/2,v*b/2)) for v in(-1,1)]+([((l/2,-b/2),(l/2,b/2))] if k>0 else [])+[((-k*l/2,v*b/2),(-k*l/2,v*1.45)) for v in(-1,1)]
            for a,c in sides:
                a,c=np.array(a),np.array(c); q=max(1,int(np.linalg.norm(c-a)/1.4)); P=[W[:3,:3]@np.array([*(a+(c-a)*i/q),0])+W[:3,3] for i in range(q+1)]
                for x in P: rod(g,x-UP*(2.8 if k>0 else 1.),x+UP*1.15,.065,'decking',4)
                [rod(g,P[0]+UP*z,P[-1]+UP*z,.040,'decking',4) for z in((.55,1.1) if lite else (.28,.56,.84,1.12))]
            for v in(-1,1): box(g,(k*.7,v*3.0,.1),(2.4,1.3,3.0),0,I['concrete'],T=W)
        return S
    c=line(np.array([Ln*.45]))[0]; return make(True),make(False),[pt('skybridge',*(c+UP*2.2)),pt('skymast',X[0]*1.6,X[1]*1.6,33.)]

# the walk between the trees
def sky_walk(path,feet,gate=None,w=1.85,stub=()):
    """timber deck on orange steel posts that fork like branches. path: centre line with its heights, feet: [metres along it, ground height] of the pairs of posts, gate: metres along it of the arch at its head, stub: further short decks"""
    decks=[(np.asarray(path,float),feet)]+[(np.asarray(p,float),f) for p,f in stub]
    def make(lite):
        S=H.Scene(); g=S.g('b')
        for no,(P,F) in enumerate(decks):
            s,C,d,N=run(P,2.6 if lite else .86); L=s[-1]; a=C+N*w/2; b=C-N*w/2
            if lite: slab(g,C,N,w,.10,DECK,'blackmetal')
            else:
                at=lambda q:(np.stack([np.interp(q,s,C[:,i]) for i in range(3)],-1),np.stack([np.interp(q,s,N[:,i]) for i in range(3)],-1))
                for u in np.arange(0,L-.05,.155):
                    (p,n_),(q,m_)=at(u),at(min(u+.147,L)); V=np.array([p-n_*w/2,q-m_*w/2,q+m_*w/2,p+n_*w/2]); g.add(np.r_[V,V-UP*.05],[[0,1,2,3],[4,7,6,5],[0,3,7,4]],[[(0,0),(0,.15),(w,.15),(w,0)]]*2+[[(0,0),(w,0),(w,.05),(0,.05)]],I[DECK],float(np.random.default_rng(int(u*977+no)).random()))
            for e in(-1,1):
                E=C+N*e*(w/2+.02); tube(g,E-UP*.16,.085,'skysteel',4 if lite else 7); tube(g,C+N*e*.45-UP*.26,.075,'skysteel',3 if lite else 6)
                for z,r_ in(((.45,.016),(1.12,.030)) if lite else ((.16,.014),(.32,.014),(.48,.014),(.64,.014),(.80,.014),(.96,.014),(1.13,.030))): tube(g,E+N*e*np.interp(z,[0,.5,1.15],[.03,.14,.02])[...,None]+UP*z,r_,'zincwhite',3 if r_<.02 else 5)
                for p,n_,t in zip(E[::1 if lite else 2],N[::1 if lite else 2],d[::1 if lite else 2]):
                    J=[p+n_*e*o+UP*z for o,z in((.02,-.2),(.14,.30),(.17,.62),(.05,1.14))]
                    if lite: tube(g,J[::3],.035,'skysteel',3)
                    else:
                        for x,y in zip(J[:-1],J[1:]): v=(y-x)/np.linalg.norm(y-x); box(g,(0,0,0),(np.linalg.norm(y-x)+.03,.10,.03),0,I['skysteel'],T=frame((x+y)/2,v,np.cross(t,v),t))
            for p,q in zip(C[::1 if lite else 3],N[::1 if lite else 3]): rod(g,p+q*w/2-UP*.18,p-q*w/2-UP*.18,.05,'skysteel',3 if lite else 5)
            for u,zg in F:   # a pair of posts, each forking twice under the deck
                c=np.array([np.interp(u,s,C[:,i]) for i in range(3)]); n_=np.array([np.interp(u,s,N[:,i]) for i in range(3)]); t=np.array([np.interp(u,s,d[:,i]) for i in range(3)]); H_=c[2]-zg
                for e in(-1,1):
                    f=np.array([*(c+n_*e*.62)[:2],zg]); k=max(H_-3.1,H_*.4); j=f+UP*k; rod(g,f-UP*1.2,j,.145,'skysteel',6 if lite else 10); lathe(g,[(.36,zg-1.9),(.36,zg+.42),(.28,zg+.50),(0,zg+.50)],7 if lite else 14,I['concrete'],c=(*f[:2],0))
                    for v,o in((-1.75,.80),(1.75,.80),(-.55,.48),(.55,.48)):
                        if lite and abs(v)<1: continue
                        e_=np.array([*(c+n_*e*o+t*v)[:2],c[2]-.22]); mid=j+(e_-j)*.45+n_*e*.05-t*v*.10+UP*.10; tube(g,[j-UP*.3,mid,e_],.085 if abs(v)>1 else .065,'skysteel',4 if lite else 7)
        if gate is not None:
            s,C,d,N=run(decks[0][0],.5); ix=[int(np.abs(s-(gate+k)).argmin()) for k in np.linspace(0,2.8,3 if lite else 5)]; a=np.linspace(0,np.pi,9 if lite else 17); prev=None
            for i in ix:
                p,n_=C[i],N[i]; Q=np.array([p+n_*(w/2+.12),*[p+n_*(w/2+.12)*np.cos(t)+UP*(1.95+1.0*np.sin(t)) for t in a],p-n_*(w/2+.12)]); tube(g,Q,.040,'boomyellow',4 if lite else 7)
                if prev is not None: [rod(g,x,y,.018,'boomyellow',3) for x,y in zip(prev[1:-1:2],Q[1:-1:2])]; [rod(g,(x*[1,1,0]+UP*(p[2]+z)),(y*[1,1,0]+UP*(p[2]+z)),.016,'boomyellow',3) for x,y in((prev[0],Q[0]),(prev[-1],Q[-1])) for z in np.arange(.3,2.,.24 if not lite else .8)]
                prev=Q
            p,n_,t=C[ix[0]],N[ix[0]],d[ix[0]]; W=frame(p-t*.10+UP*2.28,-n_ if np.cross(-n_,t)@UP>0 else n_,t,UP); e=np.linspace(0,2*np.pi,21)[:-1]; extrude(g,np.c_[np.cos(e)*.92,np.sin(e)*.27],.05,I['boomyellow'],T=W)
            if not lite: words(g,W,'숲체험스카이웨이',lambda i:((i-3.5)*.208,.01),.168,-.06,'blackmetal',.085)
        return S
    P=np.asarray(path,float); k=P[len(P)//2]; q=run(P,.5)[1][int((gate or 0)/.5)]; return make(True),make(False),[pt('skywalkway',*(k+UP*1.2)),pt('skygate',*(q+UP*2.6))]

# the trees
CORE=[(.4918,.455)]*4   # a spot inside a leaf, so that the shaded heart of a crown shows no gaps
def giant(lite,seed,tall=26.,bare=.20,wide=2.9,part=None):
    """dawn redwood of an old plantation: a straight fluted trunk under a full, narrow cone of feathery twigs that point up and out. From afar the heart of the crown is a dark solid"""
    from namisum import fluted
    m=M(); R=np.random.default_rng(seed); z=np.array([-.3,.25,.9,2.2,6,11,16,21,24.6,tall])[::3 if lite else 1]; rr=np.interp(z,[-.3,.3,1.2,3,12,21,tall],[.50,.37,.29,.25,.165,.065,.010]); C=np.c_[np.sin(z*.21+seed)*.05,np.cos(z*.17+seed)*.05,z]
    if part!='crown': fluted(m,z,rr*[1.,1.12][not lite],seed,5 if lite else 15,flute=.26,sway=.05)
    if part=='trunk': return m
    env=lambda t:wide*np.clip((1-t)*1.24,0,1)**.96*np.interp(t,[bare,bare+.10],[.55,1.])
    if lite:
        T_=np.linspace(bare+.02,.97,6); K=[np.array([[np.cos(a)*env(t)*.52,np.sin(a)*env(t)*.52,t*tall] for a in np.arange(6)/6*2*np.pi+i*.4]) for i,t in enumerate(T_)]
        for i,(a,b) in enumerate(zip(K[:-1],K[1:])): m.add(np.r_[a,b],[[k,(k+1)%6,6+(k+1)%6,6+k] for k in range(6)],[[(4,0),(5,0),(5,1),(4,1)]]*6,I['redwoodspray'],.10+.05*i)
    n=78 if lite else 108
    for i in range(n):
        t=bare+(1-bare)*((i+.5)/n)**.96*.99; a=i*2.399+R.normal()*.3; l=env(t)*R.uniform(.82,1.14); o=np.array([np.cos(a),np.sin(a),0]); s_=np.array([-o[1],o[0],0]); h=t*tall
        if lite:   # broad plumes that stand on the cone and lean out, seen from the side
            k=(.43+1.12*(1-t)**.8)*R.uniform(.85,1.2)
            for q in(-1,1): c=o*l*.84+s_*q*l*.36*R.uniform(.6,1.2)+[0,0,h+R.uniform(-.5,.5)]; u=UP*.80+o*.55+s_*q*R.uniform(.05,.55); u/=np.linalg.norm(u); w=np.cross(o*.9+UP*-.35+s_*q*.45,u); w/=np.linalg.norm(w); m.add([c-u*k-w*k*.66,c+u*k-w*k*.66,c+u*k+w*k*.66,c-u*k+w*k*.66],[[0,1,2,3]],[[(2,0),(3,0),(3,1),(2,1)]],I['redwoodspray'],float(np.clip(.12+.42*t+R.normal()*.14,.04,1)))
            continue
        up=R.uniform(.55,1.0); p=np.array([0,0,h]); e=p+o*l+[0,0,l*up]; rod(m,p,e,.028*(1-t)+.007,'redwoodbark',3)
        for k in(.22,.40,.56,.72,.88,1.02):
            c=p+(e-p)*k+R.normal(size=3)*[.13,.13,.10]; s=(.60-.18*t)*R.uniform(.8,1.25); u=o*(1 if R.random()<.55 else .25)+s_*R.normal()*.8+UP*R.uniform(.05,.6); u/=np.linalg.norm(u); nn=UP*.8+R.normal(size=3)*.55; w=np.cross(nn,u); w/=np.linalg.norm(w)+1e-9; m.add([c-u*s-w*s*.64,c+u*s-w*s*.64,c+u*s+w*s*.64,c-u*s+w*s*.64],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['redwoodspray'],float(np.clip(.25+.5*k*R.random()+.3*t,.05,1)))
    return m
def redwoods(at,seed=0,tall=26.,mark=False,lift=0.):
    """dawn redwoods planted in rows: [x, y, height of the foot, size]"""
    def make(lite):
        S=H.Scene(); r=np.random.default_rng(seed+5); more={} if lite else dict(part='crown'); [S.lib.__setitem__(f'rw{seed}{v}{int(lift*100)}',('works',giant(lite,seed*3+v+2,tall,(.09,.15,.12)[v]+lift,(4.3,3.9,4.6)[v],**more))) for v in range(3)]
        lite or [S.lib.__setitem__(f'bole{seed}{v}',('works',giant(False,seed*3+v+2,tall,part='trunk'))) for v in range(3)]
        for v in range(3):
            q=at[v::3]
            if not q: continue
            P_=[T((x,y,z-.12),rz=r.uniform(0,6.28),s=(k*r.uniform(.94,1.12),k*r.uniform(.94,1.12),k)) for x,y,z,k in q]; S.put(f'rw{seed}{v}{int(lift*100)}',P_); lite or S.put(f'bole{seed}{v}',P_)
        x,y,z,k=at[0]; box(S.g('b'),(x,y,z-.1),(.5,.5,.24),0,I['needlefloor']); return S
    x,y,z,k=at[len(at)//2]; return make(True),make(False),[pt('redwoodrows',x,y,z+15)] if mark else []

# pond
def heart_gate(g,W,lite):
    """two curved halves of timber slats in red frames that lean together and leave a heart open between them, on two legs"""
    from shapely.geometry import Polygon,box as rect
    from masonry import tri
    u=np.linspace(0,2*np.pi,16 if lite else 44)[:-1]; heart=Polygon(np.c_[16*np.sin(u)**3*.0215,1.46+(13*np.cos(u)-5*np.cos(2*u)-2*np.cos(3*u)-np.cos(4*u))*.0238])
    half=curl([(.93,0),(.86,.62),(.66,1.45),(.50,2.08),(.33,2.24),(.16,2.16),(0,1.98)],2); out=Polygon(np.r_[half,half[::-1]*[-1,1]]).buffer(0)
    gap=curl([(.56,-.1),(.55,.45),(.44,.80),(.26,.92),(.10,.82),(0,.70)],2); A=out.difference(heart).difference(Polygon(np.r_[gap,gap[::-1]*[-1,1]]).buffer(0)); B=A.buffer(-.055)
    def sheet(P,y,mat,rnd=.5):
        for q in getattr(P,'geoms',[P]):
            if q.geom_type!='Polygon' or q.area<1e-4: continue
            o=np.array(q.exterior.coords)[:-1]; F,v=tri(o,[np.array(h.coords)[:-1] for h in q.interiors]); v=np.asarray(v,float)[:,:2]
            for s in(-1,1): V=np.c_[v[:,0],np.full(len(v),s*y),v[:,1]]@W[:3,:3].T+W[:3,3]; g.add(V,[[int(k) for k in (f if (np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0)==(s<0) else f[::-1])] for f in F],[[(v[k][0],v[k][1]) for k in (f if (np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0)==(s<0) else f[::-1])] for f in F],I[mat],rnd)
    sheet(A.difference(B),.19,'postred'); rn=np.random.default_rng(2); sheet(B,.13,'decking') if lite else [sheet(B.intersection(rect(-2,z,2,z+.086)),.15,'pine',float(rn.random())) for z in np.arange(0,2.3,.096)]; lite or sheet(B,.13,'blackmetal')
    for P in(A,B):
        for q in getattr(P,'geoms',[P]):
            for ring in [q.exterior,*q.interiors]:
                o=np.array(ring.coords); o=o if (ring.is_ccw==(ring is q.exterior)) else o[::-1]
                for a,b in zip(o[:-1],o[1:]): V=np.array([(a[0],-.19,a[1]),(b[0],-.19,b[1]),(b[0],.19,b[1]),(a[0],.19,a[1])])@W[:3,:3].T+W[:3,3]; g.add(V,[[0,1,2,3] if P is A else [3,2,1,0]],None,I['postred'],.5)
def drops(m,P,V,w,l,r):
    for p,v,a,b in zip(P,V,w,l): v=v/(np.linalg.norm(v)+1e-9); x=np.cross(v,(.3,.2,.9)); x/=np.linalg.norm(x); y=np.cross(v,x); m.add(np.array([p+x*a,p-x*a*.5+y*a*.87,p-x*a*.5-y*a*.87,p-v*b,p+v*b*.6]),[[1,0,3],[2,1,3],[0,2,3],[0,1,4],[1,2,4],[2,0,4]],None,I['foam'],float(r.random()),True)
def bubbler(h,lite,seed=0):
    """low fountain: a bell of white water that boils up and falls back on itself, with froth round its foot"""
    m=M(); r=np.random.default_rng(seed+40); n=7 if lite else 11; z=np.array([-.02,.10,.26,.42,.62,.82,1.])[::2 if lite else 1]; q=np.array([.23,.20,.155,.13,.115,.08,.015])[::2 if lite else 1]; a=np.arange(n+1)/n*2*np.pi
    k=1+r.normal(size=(len(z),n))*.16; k=np.c_[k,k[:,:1]]; grid(m,np.stack([np.cos(a)*q[:,None]*k,np.sin(a)*q[:,None]*k,np.broadcast_to((z*h)[:,None],k.shape)+np.c_[(lambda e:np.c_[e,e[:,:1]])(r.normal(size=(len(z),n))*.02)]],-1),I['foam'],smooth=True)
    n=40 if lite else 260; t=r.random(n); b=r.uniform(0,6.283,n); o=.06+.30*t**1.3; drops(m,np.c_[np.cos(b)*o,np.sin(b)*o,h*(1.04-t**1.7)+r.normal(size=n)*.03],np.c_[np.cos(b),np.sin(b),.6-2.6*t],r.uniform(.006,.013,n)*(2.4 if lite else 1),r.uniform(.02,.06,n)*(2 if lite else 1),r)
    n=12 if lite else 90; b=r.uniform(0,6.283,n); o=.22+.34*r.random(n)**.8; drops(m,np.c_[np.cos(b)*o,np.sin(b)*o,np.full(n,.012)],np.c_[np.cos(b),np.sin(b),np.full(n,.05)],r.uniform(.012,.035,n)*(2 if lite else 1),r.uniform(.03,.08,n),r); return m
def spurt(h,lite):
    """tall fountain: thin streams that rise together from one nozzle and bend over as they fall"""
    m=M(); r=np.random.default_rng(51); lathe(m,[(.30,-.05),(.30,.06),(.07,.10),(.05,.34)],8 if lite else 14,I['blackmetal'],smooth=False)
    for i in range(7):
        a=i/7*2*np.pi+r.normal()*.1; top=h*r.uniform(.86,1.); out=r.uniform(.9,1.5); n=26 if lite else 190; t=np.sort(r.random(n)); x=out*t; z=.3+(top-.3)*(1-((t-.46)/.46)**2)*(t<.46)+(t>=.46)*top*(1-((t-.46)/.54)**2); s=.006+.05*t**1.5; P=np.c_[np.cos(a)*x,np.sin(a)*x,z]+r.normal(size=(n,3))*s[:,None]; V=np.c_[np.full(n,np.cos(a)*out),np.full(n,np.sin(a)*out),np.where(t<.46,(.46-t)*9*top/2,-(t-.46)*7*top/2)]; drops(m,P,V,r.uniform(.006,.014,n)*(2.6 if lite else 1),r.uniform(.05,.15,n)*(2.4 if lite else 1),r)
    n=16 if lite else 200; b=r.uniform(0,6.283,n); o=1.15+r.normal(size=n)*.28; drops(m,np.c_[np.cos(b)*o,np.sin(b)*o,abs(r.normal(size=n))*.05],np.c_[np.cos(b)*.4,np.sin(b)*.4,np.ones(n)],r.uniform(.01,.03,n)*(2 if lite else 1),r.uniform(.03,.09,n),r); return m
def pond_margin(ring,deck,marsh=(),shrubs=(),stones=(),open_=(),bank=.26,cell=.60,seed=11):
    """what grows round a pond, seen from its water level: sedge that stands in the shallows and on the bank, low shrubs behind it, boulders. ring: outline, deck: [line, half width] to keep free, marsh: outlines where the sedge closes over the water, shrubs and stones: outlines of the stretches that have them, open_: x, y, r without plants"""
    from shapely.geometry import LineString,Point,Polygon
    from presidents import bushes
    from land import lump,LUMP
    Q=Polygon(ring); edge=Q.exterior; free=LineString(deck[0]).buffer(deck[1]); M_=[Polygon(q) for q in marsh]; B_=[Polygon(q) for q in shrubs]; R_=[Polygon(q) for q in stones]; x0,y0,x1,y1=Q.buffer(4.5).bounds
    def make(lite):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); bushes(S,lite,np.random.default_rng(seed+1)); clear=lambda p:not any(np.hypot(p[0]-a,p[1]-b)<c for a,b,c in open_) and not free.contains(Point(p))
        for v,(n,h,lean,w) in enumerate(((52,.78,.55,.010),(40,1.05,.40,.013),(64,.50,.85,.008))):
            m=M(); n=n//5 if lite else n; w=w*(2.6 if lite else 1)
            for i in range(n):
                a=r.uniform(0,6.283); o=np.array([np.cos(a),np.sin(a),0]); b=o*np.sqrt(r.random())*.26; k=h*r.uniform(.55,1.1); l=o*lean*k*r.uniform(.25,1.1); q=np.array([-np.sin(a),np.cos(a),0])*w; c=b+l*.30+UP*k*.66; e=b+l+UP*k*(1-.28*lean*r.random()); mt=I['reed' if r.random()<.12 else 'culm']; rn=float(np.clip(r.normal(.5,.22),.05,1))
                m.add([b-q-UP*.3,b+q-UP*.3,c+q*.8,c-q*.8],[[0,1,2,3],[3,2,1,0]],None,mt,rn); m.add([c-q*.8,c+q*.8,e],[[0,1,2],[2,1,0]],None,mt,min(1.,rn+.18))
            S.lib[f'sedge{v}']=('works',m)
        put={v:[] for v in range(3)}
        for x in np.arange(x0,x1,cell):
            for y in np.arange(y0,y1,cell):
                p=(x+r.uniform(-.5,.5)*cell,y+r.uniform(-.5,.5)*cell); P=Point(p); d=edge.distance(P); u=r.random(); wet=Q.contains(P)
                if d>4.5 and not wet or not clear(p): continue
                wild=any(q.contains(P) for q in M_); k=(.92 if wild else .72-.62*d) if wet else (.62-.34*d)
                if u<k: put[1 if wild and u<.4 else 0 if wet or u<.3 else 2].append(T((*p,0. if wet else bank),rz=r.uniform(0,6.28),s=(s:=r.uniform(.75,1.25),s,s*r.uniform(.8,1.15))))
        [S.put(f'sedge{v}',q) for v,q in put.items() if q]
        for key in('azalea','azalea2','boxbush'):
            T_=[]
            for b in B_:
                a=b.area; X0,Y0,X1,Y1=b.bounds
                for _ in range(int(a*.42)):
                    p=(r.uniform(X0,X1),r.uniform(Y0,Y1))
                    if b.contains(Point(p)) and not Q.buffer(.7).contains(Point(p)) and clear(p): s=r.uniform(.55,1.0); T_.append(T((*p,bank-.06),rz=r.uniform(0,6.28))@np.diag([s,s,s*r.uniform(1.0,1.5),1.]))
            T_ and S.put(key,T_)
        for b in R_:
            X0,Y0,X1,Y1=b.bounds
            for _ in range(int(b.area*1.5)):
                p=(r.uniform(X0,X1),r.uniform(Y0,Y1)); 
                if b.contains(Point(p)) and edge.distance(Point(p))<.9 and clear(p): s=r.uniform(.28,.72); g.add(lump(r)*[s,s*r.uniform(.7,1.1),s*.62]@np.array([[np.cos(a:=r.uniform(0,6.28)),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]])+[*p,.06],LUMP,None,I['mossrock'],float(r.random()))
        # needles and leaves drift over the outer line of the bank, which the ground draws as straight cuts
        V=np.array(edge.segmentize(1.1).coords)[:-1]; V=V if edge.is_ccw else V[::-1]; t_=np.roll(V,-2,0)-np.roll(V,2,0); t_/=np.linalg.norm(t_,axis=1)[:,None]; out_=np.c_[t_[:,1],-t_[:,0]]; wob=np.convolve(np.tile(r.normal(size=len(V)),3),np.ones(4)/2,'same')[len(V):2*len(V)]; off=(.5,1.5,2.3,3.4,4.6); cov=(-.45,.35,.86,.80,-.45); rows=[np.c_[V+out_*(o+(.35*wob if 0<j<4 else 0*wob))[:,None],np.full(len(V),bank+.05+.02*min(j,2))] for j,o in enumerate(off)]; n=len(V)
        g.add(np.concatenate(rows),[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(4) for i in range(n)],[[(0,cov[j]),(0,cov[j+1]),(0,cov[j+1]),(0,cov[j])] for j in range(4) for i in range(n)],I['litter'],.5,True)
        x,y=ring[0]; box(g,(x,y,-.6),(.2,.2,.2),0,I['lawn']); return S
    return make(True),make(False),[]
def pond_deck(path,plaza,water,w=1.9,pads=(),jets=(),high=.75):
    """timber deck that bends across a lily pond, wide in the middle, on short posts. path: centre line, plaza: x, y, r of the wide part, water: height of the water"""
    from shapely.geometry import LineString,Point,Polygon
    P=curl(path,2); hull=LineString(P).buffer(w/2,cap_style='flat',join_style='round').union(Point(plaza[:2]).buffer(plaza[2],2)); zt=water+high
    def make(lite):
        S=H.Scene(); g=S.g('b'); a,b=np.array(P[0]),np.array(P[-1]); d=(b-a)/np.linalg.norm(b-a); n_=np.array([-d[1],d[0]]); L=np.linalg.norm(b-a); st=.16 if not lite else 1.6
        for u in np.arange(-3,L+3,st):
            q=Polygon([a+d*u+n_*9,a+d*u-n_*9,a+d*(u+st*.94)-n_*9,a+d*(u+st*.94)+n_*9]).intersection(hull)
            for f in getattr(q,'geoms',[q]):
                if f.geom_type=='Polygon' and f.area>.01: c=np.array(f.exterior.coords)[:-1]; c=c if area(c)>0 else c[::-1]; g.add(np.c_[c,np.full(len(c),zt)],[list(range(len(c)))],[(c-a)@np.array([n_,d]).T],I[DECK],float(np.random.default_rng(int(abs(u)*997)).random())); g.add(np.c_[c,np.full(len(c),zt-.05)],[list(range(len(c)))[::-1]],None,I['decking'],.5) if lite else None
        ring=np.array(hull.simplify(.05).exterior.coords)
        for a_,b_ in zip(ring[:-1],ring[1:]):
            l=np.linalg.norm(b_-a_); m_=(a_+b_)/2
            if l<.05: continue
            e=(b_-a_)/l; W=frame((*m_,zt),(*e,0),(-e[1],e[0],0),UP); box(g,(0,0,-.16),(l+.03,.06,.26),0,I['decking'],T=W)
            if min(np.linalg.norm(m_-P[0]),np.linalg.norm(m_-P[-1]))<.8: continue
            for h_ in((.45,.95) if lite else (.20,.42,.64,.92)): box(g,(0,0,h_),(l+.03,.035 if h_<.9 else .10,.11 if h_<.9 else .05),0,I['decking'],T=W)
            for k in range(max(1,int(round(l/1.7)))): x=-l/2+l*k/max(1,int(round(l/1.7))); box(g,(x,0,.42),(.09,.09,1.12),0,I['decking'],T=W); box(g,(x,0,-.9),(.12,.12,1.6),0,I['decking'],T=W)
        x,y,r_=plaza; C=np.array([x,y])+n_*(r_-.55); heart_gate(g,frame((*C,zt),(*d,0),(*-n_,0),UP),lite)
        r=np.random.default_rng(6); m=M(); e=np.linspace(.25,2*np.pi-.25,6 if lite else 10); m.add(np.r_[[(0,0,0)],np.c_[np.cos(e),np.sin(e),0*e]],[[0,i+1,i+2] for i in range(len(e)-1)],None,I['lotuspad'],.5); S.lib['pad']=('works',m)
        for x,y,R_,n in pads: n=n//5 if lite else n; q=np.c_[r.normal(size=(n,2))*R_*.5+[x,y],np.full(n,water+.025)]; S.put('pad',[T((*p[:2],p[2]+r.uniform(0,.02)),rz=r.uniform(0,6.28),s=(r.uniform(.12,.24)*(2.1 if lite else 1),)*3) for p in q])
        for i,(x,y,h_) in enumerate(jets): g.merge(bubbler(h_,lite,i) if h_<1.5 else spurt(h_,lite),T((x,y,water)))
        return S
    return make(True),make(False),[pt('ponddeck',plaza[0],plaza[1],zt+1.6)]

# houses
def _fine(f):
    def g(*a,**k): S=[f(q,*a,**k) for q in(True,False)]; return S[0],S[1],[]
    return g
def _white_hall(lite,w=17.5,d=8.2,h=3.5,awn=5.2):
    """two-storey hall of pale plaster under a flat white roof that oversails it, with a white canopy at one end. front = -y"""
    S=H.Scene(); g=S.g('b'); E=np.eye(4); z1=h*2; H.ashlar(g,E,-w/2,w/2,-d/2,d/2,-1.6,z1,'limewash','concrete')
    box(g,(0,0,z1+.16),(w+1.3,d+1.3,.34),0,I['cleanwhite']); box(g,(0,0,z1+.02),(w+.5,d+.5,.10),0,I['steel'])
    for a,L,y in((0,w,d/2),(np.pi,w,d/2),(np.pi/2,d,w/2),(-np.pi/2,d,w/2)):
        W=T((0,0,0),rz=a); box(g,(0,-y-.02,-.3),(L+.08,.12,1.),0,I['fieldstone'],T=W); box(g,(0,-y-.03,h),(L+.06,.10,.22),0,I['concrete'],T=W); n=max(2,int(L/2.4)); st=L/n
        for k in(0,1):
            for i in range(n):
                x=-L/2+st*(i+.5); z=h*k+1.75; door=a==0 and k==0 and i==n//2; hh=2.5 if door else 1.65; zc=1.25 if door else z; box(g,(x,-y+.02,zc),(st-.65,.10,hh),0,I['pane'],T=W)
                if lite: continue
                for u in(-1,0,1): box(g,(x+u*(st-.65)/2,-y-.04,zc),(.06,.08,hh+.06),0,I['blackmetal'],T=W)
                for v in(-1,1): box(g,(x,-y-.04,zc+v*hh/2),(st-.60,.08,.06),0,I['blackmetal'],T=W)
                door or box(g,(x,-y-.09,zc-hh/2-.06),(st-.45,.20,.07),0,I['concrete'],T=W)
    box(g,(0,-d/2-1.2,2.95),(4.4,2.4,.16),0,I['cleanwhite']); [rod(g,(x,-d/2-2.2,-.6),(x,-d/2-2.2,2.9),.06,'steel',6) for x in(-2,2)]; box(g,(0,-d/2-1.3,-.55),(5.,2.7,.9),0,I['concrete'])
    x0=-w/2-awn/2-.6; box(g,(x0,-.6,4.0),(awn,d*.72,.14),0,I['cleanwhite']); [rod(g,(x0+u*(awn/2-.2),-.6+v*(d*.36-.2),-.8),(x0+u*(awn/2-.2),-.6+v*(d*.36-.2),3.95),.07,'steel',6) for u in(-1,1) for v in(-1,1)]; box(g,(x0,-.6,-.5),(awn+.4,d*.76,.8),0,I['concrete']); return S
def _rest_house(lite,ring,z0=3.3,z1=3.1):
    """two-storey lodge with a bend in it: timber cladding, deep balconies with crossed rails, a wing of red stone, and one long roof that climbs towards the south. ring: outline whose first two points are the front, north to south"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); f0,f1,f2,b2,b1,b0=q; ztop=lambda t:6.9+2.2*t   # front line f0-f1-f2, back line b0-b1-b2
    def block(a,b,c,d_,ta,tb,kind):   # a,b on the front, c,d_ behind them
        L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([e[1],-e[0]]); n=n if (c-b)@n<0 else -n; W=frame((*a,0),(*e,0),(*(-n),0),UP); Z=lambda x:ztop(ta+(tb-ta)*x/L); P=lambda x,y,z:(x,y,z); mat='redwoodbark' if kind else 'redpave'; D=np.linalg.norm(c-b); back=lambda x:np.interp(x,[0,L],[(d_-a)@(-n),(c-b)@(-n)])
        rec=1.7 if kind else 0.   # upper and lower rooms stand back behind the balconies
        g2=M(); qd=lambda P_,mt,uv=None:g2.add(P_,[[0,1,2,3]],uv,I[mt],.5); y=rec
        qd([(0,y,-1.5),(L,y,-1.5),(L,y,Z(L)),(0,y,Z(0))],'pine' if kind else 'redpave'); qd([(L,back(L),-1.5),(0,back(0),-1.5),(0,back(0),Z(0)),(L,back(L),Z(L))],'limewash'); qd([(L,0,-1.5),(L,back(L),-1.5),(L,back(L),Z(L)),(L,0,Z(L))],'redpave'); qd([(0,back(0),-1.5),(0,0,-1.5),(0,0,Z(0)),(0,back(0),Z(0))],'pine' if kind else 'redpave')
        o=.95; R0=[(-o*(ta==0),-1.3,Z(0)+.05-.02*o),(L+o*(tb==1),-1.3,Z(L)+.05),(L+o*(tb==1),back(L)+.8,Z(L)+.05),(-o*(ta==0),back(0)+.8,Z(0)+.05-.02*o)]; R0=np.array(R0); g2.add(np.r_[R0+[0,0,.28],R0],[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]],None,I['blackmetal'],.5)
        m_=max(3,int(L/3.6)); st=L/m_
        for i in range(m_):
            x=st*(i+.5)
            for k in(0,1):
                z=z0*k
                if kind:
                    box(g2,(x,y-.02,z+1.25),(st-1.1,.08,2.2),0,I['pane']); box(g2,(x,y/2,z-.10+.0),(st,y+.2,.22),0,I['limewash']); lite or [box(g2,(x+u*(st-1.1)/2,y-.07,z+1.25),(.07,.08,2.3),0,I['white']) for u in(-1,0,1)]
                    if k: box(g2,(x,-.02,z+.18),(st,.14,.62),0,I['limewash'])
                    zr=z+(.50 if k else .06); [box(g2,(x,-.03,zr+h_),(st-.3,.05,.07),0,I['decking']) for h_ in(.02,.62)]; lite or [rod(g2,(x+s*(u-.5)*(st-.4)/2,-.03,zr+.05),(x+s*(u+.5)*(st-.4)/2,-.03,zr+.60),.022,'decking',4) for u in(-.5,.5) for s in(-1,1)]
                elif i%2 or k==0: box(g2,(x,-.03,z+1.55),(1.15 if not k else st-1.,.08,1.45),0,I['pane']); [box(g2,(x+u*.6,-.07,z+1.55),(.07,.08,1.55),0,I['white']) for u in(-1,0,1)]
            if kind: box(g2,(st*i,y/2-.05,Z(st*i)/2-.8),(.42,y+.3,Z(st*i)+1.5),0,I['decking'])
        if kind: box(g2,(L,y/2-.05,Z(L)/2-.8),(.42,y+.3,Z(L)+1.5),0,I['decking'])
        else:
            box(g2,(L*.46,-1.0,z0+.55),(L*.62,2.1,1.25),0,I['redpave']); box(g2,(L*.46,-1.0,z0-.15),(L*.62+.1,2.2,.22),0,I['limewash']); box(g2,(L*.46,-.02,z0+1.9),(L*.60,.10,1.5),0,I['pane'])
        g.merge(g2,W)
    block(f0,f1,b1,b0,0.,.58,True); block(f1,f2,b2,b1,.58,1.,False); return S
def _snack_bar(lite,w=9.,d=6.,h=2.9):
    """kiosk with a blue pitched sheet roof and an open counter. front = -y"""
    S=H.Scene(); g=S.g('b'); H.ashlar(g,np.eye(4),-w/2,w/2,-d/2,d/2,-1.,h,'limewash','concrete'); z=h+1.35
    for s in(-1,1): V=np.array([(-w/2-.6,s*(d/2+.7),h-.15),(w/2+.6,s*(d/2+.7),h-.15),(w/2+.6,0,z),(-w/2-.6,0,z)]); g.add(np.r_[V,V-[0,0,.08]],[[0,1,2,3],[7,6,5,4]] if s<0 else [[3,2,1,0],[4,5,6,7]],None,I['sheetroof'],.5)
    for s in(-1,1): g.add([(s*w/2,-d/2,h),(s*w/2,d/2,h),(s*w/2,0,z-.1)],[[0,1,2]] if s>0 else [[1,0,2]],None,I['limewash'],.5)
    box(g,(-1.2,-d/2-.02,1.6),(4.6,.08,1.5),0,I['pane']); box(g,(-1.2,-d/2-.25,.85),(4.8,.6,.08),0,I['steel']); box(g,(2.7,-d/2-.03,1.1),(1.,.08,2.2),0,I['decking']); return S

# things along the way
def rest_places(tables=(),lamps=(),wall=(),hut=None):
    """low timber platforms to lie on, lamp posts, a dry wall of field stone at the foot of the slope and a small timber hut. tables: [x, y, z, turn], lamps: [x, y, z], wall: [x, y, z]"""
    def make(lite):
        S=H.Scene(); g=S.g('b'); a=M()
        for i in range(9 if not lite else 1): box(a,(-.9+.225*i if not lite else 0,0,.42),(.205 if not lite else 2.,1.9,.05),0,I['timber'])
        for x in(-.8,.8): box(a,(x,0,.34),(.09,1.85,.12),0,I['decking']); [box(a,(x,y,.12),(.09,.09,.5),0,I['decking']) for y in(-.8,.8)]
        S.lib['bed']=('works',a); b=M(); rod(b,(0,0,-.3),(0,0,3.6),.055,'slatepaint',5 if lite else 8); lathe(b,[(.10,3.55),(.17,3.72),(.15,4.10),(.24,4.14),(.05,4.36),(0,4.36)],6 if lite else 12,I['zincwhite']); lathe(b,[(.12,-.1),(.12,.35),(.06,.42)],6,I['slatepaint']); S.lib['post']=('works',b)
        tables and S.put('bed',[T((x,y,z),rz=np.radians(t)) for x,y,z,t in tables]); lamps and S.put('post',[T((x,y,z)) for x,y,z in lamps]); r=np.random.default_rng(3)
        if len(wall):
            s,C,d,N=run(np.asarray(wall,float),1.3 if not lite else 5.); h_=1.55
            if lite: slab(g,C+UP*h_,N,.55,h_+.6,'fieldstone')
            else:
                from land import lump,LUMP
                slab(g,C+UP*(h_-.12),N,.50,h_+.5,'fieldstone'); L=s[-1]; u=0.   # a course of loose stones along the top
                while u<L: l=r.uniform(.45,.85); c,n_=(np.array([np.interp(u+l/2,s,q[:,i]) for i in range(3)]) for q in(C,N)); e=np.array([n_[1],-n_[0],0]); V=lump(r)*[l*.56,.34,.17]; g.add(c+UP*(h_-.06)+e*V[:,:1]+n_*V[:,1:2]+UP*V[:,2:],LUMP,None,I['fieldstone'],float(r.random())); u+=l*.97
        if hut:
            x,y,z,t=hut; W=T((x,y,z),rz=np.radians(t)); H.ashlar(g,W,-1.9,1.9,-1.5,1.5,-.6,2.5,'decking','decking'); [g.add((np.array([(-2.4,s*2.1,2.45),(2.4,s*2.1,2.45),(2.4,0,3.5),(-2.4,0,3.5)])@W[:3,:3].T+W[:3,3]),[[0,1,2,3],[3,2,1,0]],None,I['roofbrown'],.5) for s in(-1,1)]; box(g,(0,-1.52,1.05),(.95,.06,2.1),0,I['bogwood'],T=W)
        return S
    x,y,z=lamps[len(lamps)//2] if lamps else tables[0][:3]; return make(True),make(False),[]
def rock_weirs(l=26.,w=6.4,n=5,fall=2.6,seed=8,top=0.):
    """stream between walls of rough stone that drops over sills of flat rock from pool to pool, running along +y down to -y. top: height of the banks over the water, where boulders lie along the edge"""
    from land import lump,LUMP
    from sights import flowing
    def make(lite):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); st=l/n
        def stone(c,s): box(g,c,np.array(s)*1.7,0,I['fieldstone'],float(r.random()),T=T(rz=0)) if lite else g.add(np.asarray(c,float)+lump(r)*s,LUMP,None,I['fieldstone'],float(r.random()))
        for i in range(n):
            y0=-l/2+st*i; z=fall*i/n; g.add([(-w/2,y0,z),(w/2,y0,z),(w/2,y0+st,z),(-w/2,y0+st,z)],[[0,1,2,3]],None,I['water'],.5); zt=z+fall/n; y=y0+st
            for x in np.arange(-w/2,w/2,.9 if not lite else 1.8): stone((x+r.uniform(.2,.6),y+r.normal()*.12,zt-.18),(r.uniform(.6,.85)*(1.6 if lite else 1),.55,.24)); stone((x+r.uniform(.1,.7),y-.35+r.normal()*.1,z+.02),(.45,.4,.2))
            for x in r.uniform(-w/2+.5,w/2-.5,3 if lite else 8): q=r.uniform(.25,.75); u=np.linspace(-1,1,3); prof=[(-.05,.07),(-.52,.06),(-.66,-.12),(-.72,-fall/n*.6),(-.80,-fall/n+.03)]; grid(g,np.stack([np.c_[x+u*q*(1+.04*k),0*u+y+a_,0*u+zt+b_] for k,(a_,b_) in enumerate(prof)]),I['falls'],uv=np.stack([np.stack([u+flowing(.35,.67),0*u+w_],1) for w_ in np.r_[0,.1,.25,.6,1]*96]),rnd=float(r.random()))
        k=.95 if not lite else 1.9
        for s in(-1,1):
            for y in np.arange(-l/2,l/2+st,k*.92):
                z=fall*np.clip((y+l/2)/l,0,1)
                if top: [stone((s*(w/2+.10+.62*i+r.normal()*.12),y+r.normal()*.25,z+top+r.uniform(-.16,.10)),(r.uniform(.42,.62),k*r.uniform(.44,.62),r.uniform(.30,.44))) for i in(0,1)]
                if r.random()<.55: stone((s*(w/2-.15+r.normal()*.12),y+r.normal()*.2,z-.05),(r.uniform(.3,.55),k*r.uniform(.35,.6),r.uniform(.22,.4)))
        return S
    return make(True),make(False),[pt('rockweirs',0,0,2.)]
MAKE=dict(sky_tower=sky_tower,sky_span=sky_span,sky_walk=sky_walk,redwoods=redwoods,pond_deck=pond_deck,white_hall=_fine(_white_hall),rest_house=_fine(_rest_house),snack_bar=_fine(_snack_bar),rest_places=rest_places,rock_weirs=rock_weirs,pond_margin=pond_margin)
