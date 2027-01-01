"""Mancheonha Skywalk, Danyang: an egg-shaped lookout of white steel tubes on a cliff above the Namhan river. A timber ramp winds up inside the ribs to a round deck, and three glass walks reach out from it over the river.
The outline of the deck and of the three walks comes from the map, heights and the lean of the ribs from two photographs scaled by it.
Makers follow landmarks.py: x east, y north, z up, metres, z=0 the ground at the foot. They return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod,slab
from masonry import pt
UP=np.array([0,0,1.]); D=np.radians; TUBE='zincwhite'; WOOD='deckwood'
OUT=D(12.8); TOP=25.; R0=12.53; RW=16.65
_Z=[-2.,0.,2.,5.5,11.,16.5,21.,25.]; _R=[14.2,14.5,14.7,14.9,14.7,14.1,13.1,R0]; _O=[2.6,2.6,2.7,2.7,2.5,1.8,.7,0.]
polar=lambda a:np.array([np.cos(a),np.sin(a),0.])
def shell(a,z):
    """point of the outer ribs at the bearing a and the height z: they lean back from the river below the deck and meet in a knot towards it above"""
    if z<=TOP: return -polar(OUT)*np.interp(z,_Z,_O)+polar(a)*np.interp(z,_Z,_R)+UP*z
    f=min((z-TOP)/10.3,1.); return polar(OUT)*3.7*f**3.6+polar(a)*R0*max(1-f**1.45,0.)**.6+UP*(z+.45*np.sin(np.pi*f**2))
def heart(a,z,r=0.): return -polar(OUT)*np.interp(z,_Z,_O)*.8+polar(a)*(np.interp(z,[0,12,25],[7.2,6.9,6.2])+r)+UP*z   # inner edge of the ramp
def tube(g,P,r,mat,n=6): [rod(g,a,b,r,mat,n) for a,b in zip(P[:-1],P[1:])]
def bar(g,p,q,up,w,h,mat):
    """straight bar of w by h between two points, its height along up"""
    L=np.linalg.norm(q-p); x=(q-p)/L; y=np.cross(up,x); y/=np.linalg.norm(y); box(g,(0,0,0),(L,w,h),0,I[mat],T=frame((p+q)/2,x,y,np.cross(x,y)))
RIB=[15,45,76,108,140,153,-176,-146,-113,-77,-46,-15]
START=D(160.); TURNS=4; LOW=2.9
def skywalk_tower():
    def make(lite):
        S=H.Scene(); g=S.g('b'); n_=4 if lite else 9
        # ribs, the pair that is braced like a ladder, feet
        zs=np.r_[-.2,np.linspace(2,TOP,5 if lite else 11),TOP+np.array([2.6,5.,7.4,9.,10.,10.3] if lite else [1.2,2.5,3.8,5.,6.2,7.3,8.3,9.1,9.7,10.1,10.3])]
        for d in RIB:
            a=OUT+D(d); tube(g,[shell(a,z) for z in zs],.25 if d in(140,153) else .20,TUBE,n_); p=shell(a,0); box(g,(0,0,-.55),(1.5,1.35,2.3),.03,I['concrete'],T=frame((p[0],p[1],0),polar(a),polar(a+np.pi/2),UP))
        A,B=OUT+D(140),OUT+D(153); lv=np.linspace(2.2,TOP+7,6 if lite else 11)
        for z0,z1 in zip(lv[:-1],lv[1:]):
            rod(g,shell(A,z0),shell(B,z0),.10,TUBE,n_-1); rod(g,shell(A,z0),shell(B,z1),.065,TUBE,n_-2); lite or rod(g,shell(B,z0),shell(A,z1),.065,TUBE,n_-2)
        k=18 if lite else 48; ring=lambda z,r,f=shell:tube(g,[f(a,z) for a in np.linspace(0,2*np.pi,k+1)],r,TUBE,n_-1)
        ring(1.3,.17); ring(4.1,.15); ring(TOP+4.7,.13); [ring(z,.11,lambda a,z:heart(a,z,-.2)) for z in((TOP-.5,) if lite else (4.1,TOP-.5))]
        for i in range(12): a=D(30*i+9); bar(g,polar(a)*1.5+UP*(TOP+.55),heart(a,TOP-.35,-.1),UP,.16,.26,TUBE)
        ring(TOP+.55,.14,lambda a,z:polar(a)*1.5+UP*z)
        K=shell(0,TOP+10.3); lathe(g,[(0,K[2]-.25),(.62,K[2]-.2),(.66,K[2]+.12),(.3,K[2]+.3),(0,K[2]+.32)],8 if lite else 16,I[TUBE],c=(K[0],K[1],0))
        R_=[15,45,76,108,146,-176,-146,-113,-77,-46,-15]
        for n in range(len(R_)):
            p,q=(OUT+D(R_[(n+k)%len(R_)]) for k in(0,1)); rod(g,shell(p,TOP+4.7),shell(q,TOP+.3),.065,TUBE,n_-2) if n%2==0 or not lite else None
            if not lite and n%2: rod(g,shell(q,TOP+4.7),shell(p,TOP+.3),.065,TUBE,n_-2)
            if n%2==0: rod(g,shell(p,TOP+4.7),shell(q,TOP+8.9),.065,TUBE,n_-2)
        # columns round the well
        C=[D(18+36*i) for i in range(10)]; zc=np.linspace(-.3,TOP-.3,4 if lite else 7)
        for i,a in enumerate(C):
            P=[heart(a,z,-.2) for z in zc]; tube(g,P,.21,TUBE,n_-1); p=P[0]; box(g,(p[0],p[1],-.5),(.9,.9,1.5),0,I['concrete'])
            b=C[(i+1)%10]
            for j,(z0,z1) in enumerate(zip(zc[:-1],zc[1:])):
                if (i+j)%2==0 or not lite and j%3==1: u,v=(a,b) if (i+j)%2==0 else (b,a); rod(g,heart(u,z0,-.2),heart(v,z1,-.2),.11,TUBE,n_-2)
        # the ramp: boards fanned round the well, joists, edge beams, rails
        W=2*np.pi*TURNS; zr=lambda t:LOW+(TOP-LOW)*t/W; st=D(9. if lite else 1.); T_=np.arange(0,W-1e-6,st); ro=np.random.default_rng(3)
        inn=lambda t,o=0.,h=0.:heart(START+t,zr(min(t,W)),.12+o)+UP*h
        def rim(t,o=0.,h=0.): z=zr(min(t,W)); p=shell(START+t,z); return p-polar(START+t)*(.28+o)+UP*h
        deck=[(inn,rim,T_)]; lev0,lev1=W,W+D(292); flatin=lambda t,o=0.,h=0.:heart(START+t,TOP,.12+o)+UP*h; flatrim=lambda t,o=0.,h=0.:shell(START+t,TOP)-polar(START+t)*(.28+o)+UP*h
        for f0,f1,TT in((inn,rim,T_),(flatin,flatrim,np.arange(lev0,lev1-1e-6,st))):
            for t in TT:
                q=min(t+st*.93,TT[-1]+st); V=np.array([f0(t),f1(t),f1(q),f0(q)]); L=np.linalg.norm(V[1]-V[0]); w=np.linalg.norm(V[2]-V[1]); u=ro.random()*9
                rn=float(ro.random()); uv=[[(u,0),(u,L),(u+w,L),(u+w,0)]]; g.add(V,[[0,1,2,3]],uv,I[WOOD],rn); g.add(V-UP*.05,[[3,2,1,0]],uv,I[TUBE],rn)
            E=np.linspace(TT[0],TT[-1]+st,max(3,int((TT[-1]+st-TT[0])/D(18. if lite else 7.5))+1))
            for f,s,h in((f1,-1,.34),(f0,1,.30)):
                for a,b in zip(E[:-1],E[1:]): bar(g,f(a,-.10*(1 if s<0 else 1),-.17),f(b,-.10*(1 if s<0 else 1),-.17),UP,.16,h,TUBE)
            for t in E: bar(g,f0(t,0,-.18),f1(t,0,-.18),UP,.10,.22,TUBE)
            lite or [bar(g,f0(a,0,-.13)*(1-k)+f1(a,0,-.13)*k,f0(b,0,-.13)*(1-k)+f1(b,0,-.13)*k,UP,.07,.14,TUBE) for a,b in zip(E[:-1],E[1:]) for k in(.2,.4,.6,.8)]
            P_=np.linspace(TT[0],TT[-1]+st,max(3,int((TT[-1]+st-TT[0])/D(18. if lite else 8.))+1))
            for f,s in((f1,1),(f0,1)):
                post=[(f(t,.14,0),f(t,.30,1.12)) for t in P_]
                for p,q in post: bar(g,p,q,polar(0) if abs(np.dot((q-p)/np.linalg.norm(q-p),polar(0)))<.8 else polar(1.5),.07,.045,'postdark')
                for (p,q),(p1,q1) in zip(post[:-1],post[1:]):
                    rod(g,q+UP*.02,q1+UP*.02,.036,'decking',4 if lite else 6)
                    for h in((.5,) if lite else (.12,.30,.48,.66,.84)): rod(g,p+(q-p)*h,p1+(q1-p1)*h,.010 if lite else .0055,'zincsteel',3)
        # the glass walk round the river side and its three arms
        a0,a1=D(-68.),D(64.); n=14 if lite else 44; az=np.linspace(a0,a1,n+1); c=lambda a,r,h=0.:polar(a)*r+UP*(TOP+h)
        for a,b in zip(az[:-1],az[1:]):
            L0,L1=a*14.6,b*14.6; g.add(np.array([c(a,R0+.15),c(a,RW),c(b,RW),c(b,R0+.15)]),[[0,1,2,3],[3,2,1,0]],[[(0,L0),(RW-R0,L0),(RW-R0,L1),(0,L1)]]*2,I['stepgrate'],.5)
        for a,b in zip(az[:-1],az[1:]): [bar(g,c(a,r,-.16),c(b,r,-.16),UP,.14,.34,TUBE) for r in(RW,(R0+RW)/2)]
        for a in az[::1 if lite else 2]: bar(g,c(a,R0),c(a,RW),UP,.09,.02,TUBE); bar(g,c(a,R0,-.14),c(a,RW,-.14),UP,.10,.22,TUBE)
        arms=[(D(12.0),34.25,1.5),(D(-30.6),23.8,1.0),(D(39.8),27.2,1.0)]
        def panes(p,q,lit=lite):
            """glass railing between two points of the floor"""
            L=np.linalg.norm(q-p); k=max(1,int(round(L/1.35))); x=(q-p)/L; y=np.cross(UP,x)
            for i in range(k+1): v=p+x*L*i/k; bar(g,v-UP*.2,v+UP*1.22,y,.07,.045,'zincsteel')
            bar(g,p+UP*1.24,q+UP*1.24,UP,.07,.05,'zincsteel')
            for i in range(k): u,v=p+x*(L*i/k+.06),p+x*(L*(i+1)/k-.06); V=np.array([u+UP*.08,v+UP*.08,v+UP*1.16,u+UP*1.16]); g.add(V,[[0,1,2,3],[3,2,1,0]],[[(0,0),(1.2,0),(1.2,1.1),(0,1.1)]]*2,I['aquaglass'],.5)
        for a,b in zip(az[:-1:1 if lite else 3],az[1 if lite else 3::1 if lite else 3]):
            m=(a+b)/2
            if all(abs(np.sin(m-e))*RW>hw+.25 for e,_,hw in arms): panes(c(a,RW-.08),c(b,RW-.08))
        for a in(a0,a1): panes(c(a,R0+.3),c(a,RW-.1))
        for e,far,hw in arms:
            x=polar(e); y=polar(e+np.pi/2); o=UP*TOP; s0=np.sqrt(RW**2-hw**2)-.1; L=far-s0; k=max(3,int(round(L/1.25)))
            for s in(-1,1): bar(g,o+x*(s0-1.8)+y*s*hw-UP*.18,o+x*far+y*s*hw-UP*.18,UP,.16,.38,TUBE); panes(o+x*s0+y*s*(hw-.06),o+x*(far-.06)+y*s*(hw-.06))
            panes(o+x*(far-.06)-y*(hw-.06),o+x*(far-.06)+y*(hw-.06)); bar(g,o+x*far-y*hw-UP*.18,o+x*far+y*hw-UP*.18,UP,.16,.38,TUBE)
            for i in range(k+1): u=s0+L*i/k; bar(g,o+x*u-y*hw-UP*.10,o+x*u+y*hw-UP*.10,UP,.10,.18,TUBE)
            for i in range(k):
                u,v=s0+L*i/k,s0+L*(i+1)/k; glassy=i>=k*.3; V=np.array([o+x*u-y*hw,o+x*v-y*hw,o+x*v+y*hw,o+x*u+y*hw])+UP*.01; g.add(V,[[0,1,2,3],[3,2,1,0]],[[(0,-hw),(v-u,-hw),(v-u,hw),(0,hw)]]*2,I['aquaglass' if glassy else 'stepgrate'],.5)
            for s in(-1,1): p=o+x*(s0+L*.52)+y*s*(hw-.1)-UP*.36; a=e+s*D(5); rod(g,p,shell(a,TOP-5.2),.13,TUBE,n_-2); rod(g,o+x*(s0-.3)+y*s*(hw-.1)-UP*.34,shell(a,TOP-5.2),.10,TUBE,n_-2)
        for d in(-60,-12,26,58): a=D(d); rod(g,c(a,RW-.4,-.3),shell(a,TOP-3.6),.10,TUBE,n_-2)
        # stairs of reddish timber from the slope up into the well
        SB=D(137.); x=polar(SB); y=polar(SB+np.pi/2); base=lambda u:-polar(OUT)*2.1+x*u; n=17; u0,u1=10.2,18.; w=1.25; z0=LOW-.02
        for i in range(n): u=u0+(u1-u0)*(i+.5)/n; z=z0*(1-(i+.5)/n); bar(g,base(u)-y*w+UP*z,base(u)+y*w+UP*z,UP,.50,.06,'decking'); lite or bar(g,base(u+.24)-y*w+UP*(z-.09),base(u+.24)+y*w+UP*(z-.09),UP,.03,.15,'decking')
        for s in(-1,1):
            p,q=base(u0)+y*s*w+UP*z0,base(u1)+y*s*w; bar(g,p-UP*.2,q-UP*.2,UP,.10,.34,'decking'); R=[p+(q-p)*t for t in np.linspace(0,1,4 if lite else 8)]
            for v in R: bar(g,v-UP*.5,v+UP*1.12,x,.10,.10,'decking')
            for h in(.55,1.12): bar(g,p+UP*h,q+UP*h,UP,.09,.07,'decking')
        A_=np.arange(SB-D(9),START+D(1.),st if lite else D(1.3)); far_=lambda a,h=0.:heart(a,LOW,min(3.3+.02*abs(a-SB),3.4))-UP*(.02-h)
        for a in A_: b=a+(A_[1]-A_[0])*.93; V=np.array([heart(a,LOW,.1)-UP*.02,far_(a),far_(b),heart(b,LOW,.1)-UP*.02]); g.add(np.r_[V,V-UP*.06],[[0,1,2,3],[7,6,5,4]],[[(0,0),(0,3.2),(.2,3.2),(.2,0)]]*2,I[WOOD],float(ro.random()))
        for a,b in zip(A_[:-1],A_[1:]): bar(g,far_(a,-.2),far_(b,-.2),UP,.12,.26,TUBE); bar(g,heart(a,LOW,.1)-UP*.2,heart(b,LOW,.1)-UP*.2,UP,.12,.26,TUBE)
        for a in A_[::4 if not lite else 1]: p=heart(a,LOW,.18); bar(g,p,p+UP*1.12,polar(a),.07,.045,'postdark')
        return S
    F,N=make(True),make(False); far=polar(D(12.))*33.6; rib=shell(OUT+D(140),14.); ramp=shell(START-.9,11.)
    return F,N,[pt('skyarm',far[0],far[1],TOP+.6,(0,0,1)),pt('spiralramp',*ramp[:2],ramp[2]+.4),pt('eggribs',*rib)]
MAKE=dict(skywalk_tower=skywalk_tower)
