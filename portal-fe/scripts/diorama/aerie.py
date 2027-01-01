"""Mancheonha Skywalk, Danyang: an egg-shaped lookout of white steel tubes on a cliff above the Namhan river. A timber ramp winds up inside the ribs to a round deck, and three glass walks reach out from it over the river.
The outline of the deck and of the three walks comes from the map, heights and the lean of the ribs from photographs scaled by it. The tower is drawn the wrong way round and turned over at the end: three of the aerial photographs in circulation are printed mirrored, which the map and press photographs give away.
Makers follow landmarks.py: x east, y north, z up, metres, z=0 the ground at the foot. They return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod,slab
from masonry import pt
UP=np.array([0,0,1.]); D=np.radians; TUBE='zincwhite'; INNER='zincsteel'; BELLY='steel'; WOOD='deckwood'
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
def mirrored(S):
    """turns a finished scene over the axis of the long arm"""
    c,s=np.cos(2*OUT),np.sin(2*OUT); A=np.array([[c,s,0],[s,-c,0],[0,0,1.]])
    for m in S.m.values(): m.v=[np.asarray(v,float).reshape(-1,3)@A.T for v in m.v]; m.f=[list(f)[::-1] for f in m.f]; m.uv=[None if u is None else list(u)[::-1] for u in m.uv]
    return S
def over(p): c,s=np.cos(2*OUT),np.sin(2*OUT); return np.array([c*p[0]+s*p[1],s*p[0]-c*p[1],p[2]])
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
        ring(1.3,.17); ring(4.1,.15); ring(TOP+4.7,.13); [tube(g,[heart(a,z,-.2) for a in np.linspace(0,2*np.pi,k+1)],.11,INNER,n_-1) for z in((TOP-.5,) if lite else (4.1,TOP-.5))]
        for i in range(12): a=D(30*i+9); bar(g,polar(a)*1.5+UP*(TOP+.55),heart(a,TOP-.35,-.1),UP,.16,.26,INNER)
        ring(TOP+.55,.14,lambda a,z:polar(a)*1.5+UP*z)
        K=shell(0,TOP+10.3); lathe(g,[(0,K[2]-.25),(.62,K[2]-.2),(.66,K[2]+.12),(.3,K[2]+.3),(0,K[2]+.32)],8 if lite else 16,I[TUBE],c=(K[0],K[1],0))
        R_=[15,45,76,108,146,-176,-146,-113,-77,-46,-15]
        for n in range(len(R_)):
            p,q=(OUT+D(R_[(n+k)%len(R_)]) for k in(0,1)); rod(g,shell(p,TOP+4.7),shell(q,TOP+.3),.065,TUBE,n_-2) if n%2==0 or not lite else None
            if not lite and n%2: rod(g,shell(q,TOP+4.7),shell(p,TOP+.3),.065,TUBE,n_-2)
            if n%2==0: rod(g,shell(p,TOP+4.7),shell(q,TOP+8.9),.065,TUBE,n_-2)
        # columns round the well
        zc=np.linspace(-.3,TOP-.3,5 if lite else 9); tri=lambda z:1-abs(z/(TOP/2)-1)   # they lean towards each other in pairs and meet half way up
        for i in range(10):
            a=D(18+36*i); P=[heart(a+(1 if i%2 else -1)*D(16.5)*tri(z),z,-.2) for z in zc]; tube(g,P,.25,INNER,n_-1); p=P[0]; box(g,(p[0],p[1],-.5),(1.,1.,1.5),0,I['concrete'])
            b=a+D(36); lite or rod(g,heart(a,TOP*.06,-.2),heart(b,TOP*.06,-.2),.10,INNER,n_-2)
            if i%2==0: m=a-D(18); [rod(g,heart(m,TOP/2,-.2),heart(m+k*D(36),TOP*.98,-.2),.15,INNER,n_-2) for k in(-1,1)]
        tube(g,[heart(a,TOP/2,-.2) for a in np.linspace(0,2*np.pi,k+1)],.16,INNER,n_-1)
        # the ramp: boards fanned round the well, joists, edge beams, rails
        W=2*np.pi*TURNS; zr=lambda t:LOW+(TOP-LOW)*t/W; st=D(9. if lite else 1.); T_=np.arange(0,W-1e-6,st); ro=np.random.default_rng(3)
        inn=lambda t,o=0.,h=0.:heart(START+t,zr(min(t,W)),.12+o)+UP*h
        def rim(t,o=0.,h=0.): z=zr(min(t,W)); p=shell(START+t,z); return p-polar(START+t)*(.28+o)+UP*h
        deck=[(inn,rim,T_)]; lev0,lev1=W,W+D(292); flatin=lambda t,o=0.,h=0.:heart(START+t,TOP,.12+o)+UP*h; flatrim=lambda t,o=0.,h=0.:shell(START+t,TOP)-polar(START+t)*(.28+o)+UP*h
        for f0,f1,TT in((inn,rim,T_),(flatin,flatrim,np.arange(lev0,lev1-1e-6,st))):
            for t in TT:
                q=min(t+st*.93,TT[-1]+st); V=np.array([f0(t),f1(t),f1(q),f0(q)]); L=np.linalg.norm(V[1]-V[0]); w=np.linalg.norm(V[2]-V[1]); u=ro.random()*9
                rn=float(ro.random()); uv=[[(u,0),(u,L),(u+w,L),(u+w,0)]]; g.add(V,[[0,1,2,3]],uv,I[WOOD],rn); g.add(V-UP*.05,[[3,2,1,0]],uv,I[BELLY],rn)
            E=np.linspace(TT[0],TT[-1]+st,max(3,int((TT[-1]+st-TT[0])/D(18. if lite else 7.5))+1))
            for f,s,h in((f1,-1,.34),(f0,1,.30)):
                for a,b in zip(E[:-1],E[1:]): bar(g,f(a,-.10*(1 if s<0 else 1),-.17),f(b,-.10*(1 if s<0 else 1),-.17),UP,.16,h,INNER)
            for t in E: bar(g,f0(t,0,-.18),f1(t,0,-.18),UP,.10,.22,INNER)
            lite or [bar(g,f0(a,0,-.13)*(1-k)+f1(a,0,-.13)*k,f0(b,0,-.13)*(1-k)+f1(b,0,-.13)*k,UP,.07,.14,BELLY) for a,b in zip(E[:-1],E[1:]) for k in(.2,.4,.6,.8)]
            P_=np.linspace(TT[0],TT[-1]+st,max(3,int((TT[-1]+st-TT[0])/D(18. if lite else 8.))+1))
            for f,s in((f1,1),(f0,1)):
                post=[(f(t,.14,0),f(t,.30,1.12)) for t in P_]
                for p,q in post: bar(g,p,q,polar(0) if abs(np.dot((q-p)/np.linalg.norm(q-p),polar(0)))<.8 else polar(1.5),.07,.045,'postdark')
                for (p,q),(p1,q1) in zip(post[:-1],post[1:]):
                    rod(g,q+UP*.02,q1+UP*.02,.036,'decking',4 if lite else 6)
                    for h in((.5,) if lite else (.12,.30,.48,.66,.84)): rod(g,p+(q-p)*h,p1+(q1-p1)*h,.010 if lite else .0055,'zincsteel',3)
        # the glass walk round the river side and its three arms
        a0,a1=D(-38.4),D(93.6); n=14 if lite else 44; az=np.linspace(a0,a1,n+1); c=lambda a,r,h=0.:polar(a)*r+UP*(TOP+h)
        for a,b in zip(az[:-1],az[1:]):
            L0,L1=a*14.6,b*14.6; g.add(np.array([c(a,R0+.15),c(a,RW),c(b,RW),c(b,R0+.15)]),[[0,1,2,3],[3,2,1,0]],[[(0,L0),(RW-R0,L0),(RW-R0,L1),(0,L1)]]*2,I['stepgrate'],.5)
        for a,b in zip(az[:-1],az[1:]): [bar(g,c(a,r,-.16),c(b,r,-.16),UP,.14,.34,TUBE) for r in(RW,(R0+RW)/2)]
        for a in az[::1 if lite else 2]: bar(g,c(a,R0),c(a,RW),UP,.09,.02,TUBE); bar(g,c(a,R0,-.14),c(a,RW,-.14),UP,.10,.22,INNER)
        arms=[(D(13.6),34.25,1.5),(D(56.2),23.8,1.0),(D(-14.2),27.2,1.0)]
        def panes(p,q,lit=lite):
            """glass railing between two points of the floor"""
            L=np.linalg.norm(q-p); k=max(1,int(round(L/1.35))); x=(q-p)/L; y=np.cross(UP,x)
            for i in range(k+1): v=p+x*L*i/k; bar(g,v-UP*.2,v+UP*1.22,y,.07,.045,'blackmetal')
            bar(g,p+UP*1.24,q+UP*1.24,UP,.07,.05,'steel')
            for i in range(k): u,v=p+x*(L*i/k+.06),p+x*(L*(i+1)/k-.06); V=np.array([u+UP*.08,v+UP*.08,v+UP*1.16,u+UP*1.16]); g.add(V,[[0,1,2,3],[3,2,1,0]],[[(0,0),(1.2,0),(1.2,1.1),(0,1.1)]]*2,I['clearpane'],.5)
        for a,b in zip(az[:-1:1 if lite else 3],az[1 if lite else 3::1 if lite else 3]):
            m=(a+b)/2
            if all(abs(np.sin(m-e))*RW>hw+.25 for e,_,hw in arms): panes(c(a,RW-.08),c(b,RW-.08))
        for a in(a0,a1): panes(c(a,R0+.3),c(a,RW-.1))
        for e,far,hw in arms:
            x=polar(e); y=polar(e+np.pi/2); o=UP*TOP; s0=np.sqrt(RW**2-hw**2)-.1; L=far-s0; k=max(3,int(round(L/1.25)))
            for s in(-1,1): bar(g,o+x*(s0-1.8)+y*s*hw-UP*.18,o+x*far+y*s*hw-UP*.18,UP,.16,.38,TUBE); panes(o+x*s0+y*s*(hw-.06),o+x*(far-.06)+y*s*(hw-.06))
            panes(o+x*(far-.06)-y*(hw-.06),o+x*(far-.06)+y*(hw-.06)); bar(g,o+x*far-y*hw-UP*.18,o+x*far+y*hw-UP*.18,UP,.16,.38,TUBE)
            for i in range(k+1): u=s0+L*i/k; bar(g,o+x*u-y*hw-UP*.10,o+x*u+y*hw-UP*.10,UP,.10,.18,INNER)
            for i in range(k):
                u,v=s0+L*i/k,s0+L*(i+1)/k; glassy=i>=k*.3; V=np.array([o+x*u-y*hw,o+x*v-y*hw,o+x*v+y*hw,o+x*u+y*hw])+UP*.01; g.add(V,[[0,1,2,3],[3,2,1,0]],[[(0,-hw),(v-u,-hw),(v-u,hw),(0,hw)]]*2,I['aquaglass' if glassy else 'stepgrate'],.5)
            for s in(-1,1): p=o+x*(s0+L*.52)+y*s*(hw-.1)-UP*.36; a=e+s*D(5); rod(g,p,shell(a,TOP-5.2),.13,TUBE,n_-2); rod(g,o+x*(s0-.3)+y*s*(hw-.1)-UP*.34,shell(a,TOP-5.2),.10,TUBE,n_-2)
        for d in(-34,0,38,80): a=D(d); rod(g,c(a,RW-.4,-.3),shell(a,TOP-3.6),.10,TUBE,n_-2)
        # stairs of reddish timber from the slope up into the well
        SB=D(137.); x=polar(SB); y=polar(SB+np.pi/2); base=lambda u:-polar(OUT)*2.1+x*u; n=17; u0,u1=10.2,18.; w=1.25; z0=LOW-.02
        for i in range(n): u=u0+(u1-u0)*(i+.5)/n; z=z0*(1-(i+.5)/n); bar(g,base(u)-y*w+UP*z,base(u)+y*w+UP*z,UP,.50,.06,'decking'); lite or bar(g,base(u+.24)-y*w+UP*(z-.09),base(u+.24)+y*w+UP*(z-.09),UP,.03,.15,'decking')
        for s in(-1,1):
            p,q=base(u0)+y*s*w+UP*z0,base(u1)+y*s*w; bar(g,p-UP*.2,q-UP*.2,UP,.10,.34,'decking'); R=[p+(q-p)*t for t in np.linspace(0,1,4 if lite else 8)]
            for v in R: bar(g,v-UP*.5,v+UP*1.12,x,.10,.10,'decking')
            for h in(.55,1.12): bar(g,p+UP*h,q+UP*h,UP,.09,.07,'decking')
        A_=np.arange(SB-D(9),START+D(1.),st if lite else D(1.3)); far_=lambda a,h=0.:heart(a,LOW,min(3.3+.02*abs(a-SB),3.4))-UP*(.02-h)
        for a in A_: b=a+(A_[1]-A_[0])*.93; V=np.array([heart(a,LOW,.1)-UP*.02,far_(a),far_(b),heart(b,LOW,.1)-UP*.02]); g.add(np.r_[V,V-UP*.06],[[0,1,2,3],[7,6,5,4]],[[(0,0),(0,3.2),(.2,3.2),(.2,0)]]*2,I[WOOD],float(ro.random()))
        for a,b in zip(A_[:-1],A_[1:]): bar(g,far_(a,-.2),far_(b,-.2),UP,.12,.26,INNER); bar(g,heart(a,LOW,.1)-UP*.2,heart(b,LOW,.1)-UP*.2,UP,.12,.26,INNER)
        for a in A_[::4 if not lite else 1]: p=heart(a,LOW,.18); bar(g,p,p+UP*1.12,polar(a),.07,.045,'postdark')
        return mirrored(S)
    F,N=make(True),make(False); far=polar(D(12.))*33.6; rib=over(shell(OUT+D(140),14.)); ramp=over(shell(START-.9,11.))
    return F,N,[pt('skyarm',far[0],far[1],TOP+.6,(0,0,1)),pt('spiralramp',*ramp[:2],ramp[2]+.4),pt('eggribs',*rib)]
def timberwalk(path,feet,w=2.0,roof=(),mat='decking',brace=False):
    """boardwalk of reddish timber on posts, over a slope or along the foot of a cliff. path: centre line with heights, feet: ground height under every point of it, roof: stretches [from, to] in metres under a sheet roof, brace: struts back to the rock on its left"""
    from sights import run
    P=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; gz=lambda u:np.interp(u,L,feet)
    def make(lite):
        S=H.Scene(); g=S.g('b'); ro=np.random.default_rng(5); at=lambda u:np.array([np.interp(u,L,P[:,k]) for k in range(3)])
        def nrm(u): d=at(min(u+.6,L[-1]))-at(max(u-.6,0)); n=np.array([-d[1],d[0],0]); return n/(np.linalg.norm(n)+1e-9)
        st=1.5 if lite else .30; U=np.arange(0,L[-1]-1e-6,st); F=[(at(u),nrm(u)) for u in np.r_[U,L[-1]]]
        for i in range(len(U)):
            (p,n),(q,m)=F[i],F[i+1]; q_=p+(q-p)*(1. if lite else .95); V=np.array([p+n*w/2,p-n*w/2,q_-m*w/2,q_+m*w/2]); g.add(V,[[0,1,2,3]],[[(0,0),(0,w),(.3,w),(.3,0)]],I[mat],float(ro.uniform(.2,.9)))
            lite or g.add(V-UP*.05,[[3,2,1,0]],None,I[mat],.2)
        sp=3. if lite else 2.; K=np.linspace(0,L[-1],max(2,int(round(L[-1]/sp))+1)); Q=[(at(u),nrm(u),float(gz(u))) for u in K]
        for (p,n,z0),(q,m,z1) in zip(Q[:-1],Q[1:]):
            for s in(-1,1):
                a,b=p+n*s*w/2,q+m*s*w/2
                if np.linalg.norm(b-a)<.05: continue
                bar(g,a-UP*.17,b-UP*.17,UP,.09,.26,mat); bar(g,a+UP*1.12,b+UP*1.12,UP,.11,.06,mat)
                for h in((.58,) if lite else (.30,.57,.84)): bar(g,a+UP*h,b+UP*h,UP,.04,.10,mat)
        for p,n,z in Q:
            for s in(-1,1): a=p+n*s*w/2; bar(g,np.r_[a[:2],min(z-.5,a[2]-.6)],a+UP*1.18,n,.11,.11,mat)
            bar(g,p+n*w/2-UP*.28,p-n*w/2-UP*.28,UP,.10,.16,mat)
            if brace and not lite: bar(g,p-n*w/2-UP*.3,p+n*(w/2+.9)-UP*2.1,n if abs(n[2])<.9 else UP,.10,.12,mat)
        for r0,r1 in roof:
            k=max(2,int(round((r1-r0)/(4. if lite else 2.)))+1); R_=[(at(u),nrm(u)) for u in np.linspace(r0,r1,k)]; h=lambda p,n,e:p+n*e*(w/2+.45)+UP*(2.75+.35*e)
            for (p,n),(q,m) in zip(R_[:-1],R_[1:]): V=np.array([h(p,n,1),h(p,n,-1),h(q,m,-1),h(q,m,1)]); g.add(np.r_[V,V-UP*.07],[[0,1,2,3],[7,6,5,4],[1,5,6,2],[4,0,3,7]],None,I['zincsteel'],.5)
            for p,n in R_: [bar(g,p+n*s*w/2+UP*1.1,p+n*s*w/2+UP*(2.66+.3*s),n,.09,.09,mat) for s in(-1,1)]; bar(g,h(p,n,1)-UP*.12,h(p,n,-1)-UP*.12,UP,.08,.12,mat)
        return S
    a,b=make(True),make(False); return a,b,[]
def bowtruss(l=466.,spans=5,drop=22.,w=6.4,rise=15.,sag=8.5,slim=1.):
    """white railway bridge whose trusses bow up over the track and hang below it by turns, on tall twin piers"""
    def make(lite):
        S=H.Scene(); g=S.g('b'); e=l/spans; n=10; C=TUBE
        for m in range(spans):
            x0=-l/2+m*e+1.; p=(e-2.)/n; up=m%2==0; arc=lambda i:(rise*(1-(2*i/n-1)**2)**.85 if up else -sag*(1-(2*i/n-1)**2)**.9); base=-1.3
            for s in(-1,1):
                y=s*w/2; B=[np.array([x0+i*p,y,base]) for i in range(n+1)]; A=[np.array([x0+i*p,y,base+arc(i)]) for i in range(n+1)]
                for i in range(n):
                    bar(g,B[i],B[i+1],UP,.7*slim,1.3*slim,C); bar(g,A[i],A[i+1],np.array([0,1.,0]),.95*slim,.8*slim,C)
                    i and bar(g,B[i],A[i],np.array([1.,0,0]),.5*slim,.5*slim,C)
                    if 0<i<n-1: a,b=(A[i],B[i+1]) if i<n/2 else (B[i],A[i+1]); bar(g,a,b,np.array([0,1.,0]),.34*slim,.34*slim,C)
            for i in range(1,n):
                h=arc(i)
                if h>6.5 or h<-2: bar(g,np.array([x0+i*p,-w/2,base+h]),np.array([x0+i*p,w/2,base+h]),UP,.4*slim,.45*slim,C); i<n-1 and abs(arc(i+1))>2 and not lite and (bar(g,np.array([x0+i*p,-w/2,base+h]),np.array([x0+(i+1)*p,w/2,base+arc(i+1)]),UP,.2,.2,C),bar(g,np.array([x0+i*p,w/2,base+h]),np.array([x0+(i+1)*p,-w/2,base+arc(i+1)]),UP,.2,.2,C))
                box(g,(x0+i*p,0,-.75),(.5,w,.9),0,I[C])
            for y in(-1.6,1.6): box(g,(x0+(e-2)/2,y,-.5),(e-2.,.4,.7),0,I['postgrey'])
        box(g,(0,0,-.18),(l,w-1.5,.16),0,I['concrete'])
        for y in(-.72,.72): box(g,(0,y,0),(l,.09,.17),0,I['steel'])
        lite or [box(g,(x,0,-.06),(.24,2.5,.16),0,I['concrete'],.5) for x in np.arange(-l/2,l/2,1.4)]
        for s in(-1,1): box(g,(0,s*(w/2-.7),.9),(l,.05,.06),0,I['zincsteel']); [box(g,(x,s*(w/2-.7),.35),(.06,.06,1.1),0,I['zincsteel']) for x in np.arange(-l/2,l/2,12. if lite else 3.)]
        for m in range(spans+1): x=-l/2+m*e; box(g,(x,0,-3.),(4.4,w+3.2,2.2),.1,I['concrete']); [box(g,(x,s*(w/2-.6),-(drop+8)/2-3.5),(3.,2.9,drop+5),.2,I['concrete']) for s in(-1,1)]; box(g,(x,0,-drop-.2),(4.,w+2.4,1.6),.1,I['concrete'])
        return S
    a,b=make(True),make(False); return a,b,[pt('bowtruss',0,-w/2,rise*.6)]
def greentruss(l=466.,spans=9,drop=22.,w=5.,h=6.2,mat='postgreen'):
    """the older line beside it: level trusses of light green steel with crossing diagonals"""
    def make(lite):
        S=H.Scene(); g=S.g('b'); e=l/spans; n=8
        for m in range(spans):
            x0=-l/2+m*e+.4; p=(e-.8)/n
            for s in(-1,1):
                y=s*w/2
                for z in(-1.,h-1.): box(g,(x0+(e-.8)/2,y,z),(e-.8,.36,.46),0,I[mat])
                for i in range(n+1): box(g,(x0+i*p,y,h/2-1.),(.26,.28,h),0,I[mat])
                for i in range(n): a,b=(-1.,h-1.) if i%2 else (h-1.,-1.); bar(g,np.array([x0+i*p,y,a]),np.array([x0+(i+1)*p,y,b]),np.array([0,1.,0]),.26,.24,mat)
            for i in range(n+1): box(g,(x0+i*p,0,h-1.),(.24,w,.30),0,I[mat]); box(g,(x0+i*p,0,-1.1),(.3,w,.5),0,I[mat])
        box(g,(0,0,-.5),(l,2.6,.5),0,I['postgrey']); [box(g,(0,y,0),(l,.09,.17),0,I['steel']) for y in(-.72,.72)]
        for m in range(spans+1): x=-l/2+m*e; box(g,(x,0,-1.9),(2.6,w+1.6,1.),.1,I['concrete']); box(g,(x,0,-(drop+8)/2-2.4),(1.9,w+.4,drop+8),.2,I['concrete'])
        return S
    a,b=make(True),make(False); return a,b,[]
def girderbridge(l=380.,spans=7,drop=17.,w=12.5,lamps=9):
    """road bridge of concrete: a white box girder on single stout piers with flared heads, low parapets with a rail, lamps along both sides"""
    def make(lite):
        S=H.Scene(); g=S.g('b'); e=l/spans; c=I['concrete']; p=I['white']
        sec=[(-w/2,0.),(w/2,0.),(w/2,-.42),(w*.27,-1.0),(w*.22,-2.7),(-w*.22,-2.7),(-w*.27,-1.0),(-w/2,-.42)]; V=[(x,y,z) for x in(-l/2,l/2) for y,z in sec]; n=len(sec); g.add(V,[[n+i,n+(i+1)%n,(i+1)%n,i] for i in range(n)],None,p,.6)
        box(g,(0,0,.03),(l,w-1.2,.06),0,I['asphalt'])
        for y in(-w/2+.2,w/2-.2): box(g,(0,y,.36),(l,.34,.78),0,p); box(g,(0,y,1.02),(l,.12,.10),0,I['steel'])
        for m in range(1,spans):
            x=-l/2+m*e; q=[(-w*.30,-2.7),(w*.30,-2.7),(w*.17,-5.6),(-w*.17,-5.6)]; V=[(x+s*1.15,y,z) for s in(-1,1) for y,z in q]; g.add(V,[[0,1,2,3],[7,6,5,4],[4,5,1,0],[5,6,2,1],[6,7,3,2],[7,4,0,3]],None,c,.5); box(g,(x,0,-5.5-(drop+8)/2),(2.3,w*.34,drop+8),.2,c)
        for s in(-1,1): box(g,(s*(l/2+1.),0,-(drop)/2-1.),(6.,w,drop+2.),0,c)
        for i in range(lamps):
            for s in(-1,1): x=-l/2+(i+.5)*l/lamps; rod(g,(x,s*(w/2-.25),.4),(x,s*(w/2-.25),8.6),.10,'steel',5); rod(g,(x,s*(w/2-.25),8.5),(x,s*(w/2-2.4),9.0),.07,'steel',4); lite or box(g,(x,s*(w/2-2.6),8.95),(.34,.95,.16),0,p)
        return S
    a,b=make(True),make(False); return a,b,[]
def limestone(moss=.22,grey=.5,bushes=0,**a):
    """the broken rock of works.rockface as bleached grey limestone: bare earth only here and there on its ledges"""
    import works; A=works.rockface(**a); d=I['duff']
    for S in A[:2]:
        g=S.g('b'); r=np.random.default_rng(a.get('seed',5)); m=np.array(g.mat); w=np.nonzero(m==d)[0]; k=w[r.random(len(w))>moss]
        for i in k: g.mat[i]=I['plasterd'] if i%3 else I['stone']; g.rnd[i]=float(r.random()) if i%3 else .161
        for i in np.nonzero(np.array(g.mat)==I['plasterd'])[0]:
            if r.random()<grey: g.mat[i]=I['stone']; g.rnd[i]=(.161,.194,0.)[i%3]
    if bushes:   # thicket that hangs over the upper part of the rock
        from sights import tuft
        r=np.random.default_rng(a.get('seed',5)+40); V=np.concatenate(A[1].g('b').v)[:,:3]; lo,hi=V[:,2].min(),V[:,2].max(); h=(V[:,2]-lo)/(hi-lo); P_=V[r.choice(len(V),bushes,p=(w:=np.where(h>.42,np.clip((h-.34)*2.2,0,1)**1.5,.004))/w.sum())]; Q=[(p,r.integers(3),r.uniform(.75,1.5),r.random()*6.28) for p in P_]
        for S,n,s_ in((A[0],34,.62),(A[1],120,.36)):
            for v in range(3):
                b=M(); q=np.random.default_rng(70+v)
                for _ in range(n): d=q.normal(size=3); d/=np.linalg.norm(d); tuft(b,d*[1.35,1.35,.95]*q.uniform(.55,1.)+[0,0,.55],s_*q.uniform(.8,1.25),'leaf',q)
                b.rnd=[.3*v+.1*y for y in b.rnd]; S.lib[f'bush{v}']=('m',b)
            for v in range(3): S.put(f'bush{v}',[T(p,rz=z,s=(k,k,k)) for p,u,k,z in Q if u==v])
    return A
def railbank(l=200.,h=9.,w=11.):
    """grassed bank that carries the two lines on from the end of the bridges, along X, z=0 the level of the bridge floor"""
    def make(lite):
        S=H.Scene(); g=S.g('b'); n=max(2,int(l/9)); xs=np.linspace(-l/2,l/2,n+1); r=np.random.default_rng(3); k=r.normal(0,.35,(2,n+1))
        for s in(-1,1):
            j=0 if s<0 else 1; A=np.array([(x,s*w/2,-.35) for x in xs]); B=np.array([(x,s*(w/2+h*1.55+k[j,m]),-h-.35) for m,x in enumerate(xs)]); q=[[m,m+1,n+2+m,n+1+m] for m in range(n)]; g.add(np.r_[A,B],q if s>0 else [f[::-1] for f in q],None,I['grass'],.4)
        box(g,(0,0,-.42),(l,w,.2),0,I['greygravel'])
        for y in(-2.3,2.3):
            V=np.array([(x,y+dy,z) for x in(-l/2,l/2) for dy,z in((-2.,-.33),(-1.45,.02),(1.45,.02),(2.,-.33))]); g.add(V,[[4,5,1,0],[5,6,2,1],[6,7,3,2]],None,I['gravel'],.5); [box(g,(0,y+e,.14),(l,.07,.15),0,I['steel']) for e in(-.72,.72)]
        return S
    a,b=make(True),make(False); return a,b,[]
def greycliff(mat='crag',**a):
    """limestone that weather has turned grey: one stone over the whole face, parted by upright cracks"""
    A=limestone(**a)
    for S in A[:2]: g=S.g('b'); k={I['plasterd'],I['stone']}; g.mat[:]=[I[mat] if m in k else m for m in g.mat]
    return A
def ledgeshore(path,top,rise,foot=-2.,reach=6.5,seed=3,cell=1.1,outcrop=.5):
    """river bank under a cliff walk: an overgrown slope comes down to worn beds of pale rock that step into the water. path runs along the top with the river on its right. top: heights of the slope's upper edge, rise: how high the beds stand over the water, foot: height of the lowest bed's foot, all three per station"""
    from scipy.ndimage import gaussian_filter1d as G1,gaussian_filter as G2
    from sights import run
    out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b'); s,C,_,N=run(path,cell*(2.2 if lite else 1.)); n=len(s); q=np.linspace(0,1,n); f=lambda a:np.interp(q,np.linspace(0,1,len(a)),a); tz,rz,fz=f(top),f(rise),f(foot); O=np.arange(0,s[-1]+.3,.25)
        r=np.random.default_rng(seed); wave=lambda w,o=O:(lambda v:np.interp(s,o,v/(v.std()+1e-9)))(G1(r.normal(size=len(o)),w/.25,mode='nearest'))
        def broken(lo,hi):   # the edge of a bed: pieces of it have come away along joints
            e=np.r_[0,np.cumsum(r.uniform(lo,hi,int(s[-1]/lo)+3))]; v=r.normal(size=len(e)); return np.interp(s,O,G1(v[np.searchsorted(e,O)%len(v)],1.1,mode='nearest'))
        R_=[]; M_=[]; ground=wave(5.); warp=[wave(7.)*.085+wave(2.4)*.035 for _ in range(6)]
        # the slope, from the walk down to the head of the beds
        Z0=fz+rz; m=5 if lite else 9; lump=G2(r.normal(size=(m,n)),(1.,2. if lite else 4.)); lump/=lump.std()
        for i in range(m): u=i/(m-1); z=tz+(Z0+.25-tz)*u**1.12; w_=np.sin(u*np.pi); R_.append((reach*u+w_*.65*lump[i]+.5*ground*u,z+w_*.35*lump[i])); M_.append(0)
        t=R_[-1][0]; k=5; h=np.array([1.15,.85,1.3,.95,1.5])*np.exp(r.normal(size=5)*.12); h/=h.sum(); lev=[1.]+[1-v for v in np.cumsum(h)]
        for j in range(k):
            a=fz+rz*(low if j else 1.); low=np.clip(lev[j+1]+(warp[j] if j<k-1 else 0),0,(low if j else 1.)-.02); b=fz+rz*low; H_=np.maximum(a-b,.12); step=np.clip(.80+.60*wave(2.2)+.75*broken(1.6,6.5)+(.5 if j==k-1 else 0),.04,3.); T_=t+step; l=np.minimum(np.minimum(step*.62,H_*.55),.55)
            rows=[(T_-l,a-.05*step),(T_-.30*l,a-.05*step-.28*l),(T_,a-.05*step-l),(T_-.10-.08*H_,b+.06)] if not lite else [(T_-.6*l,a-.05*step),(T_,a-.05*step-.8*l),(T_-.12,b+.04)]
            R_+=rows; M_+=[1]*len(rows); t=T_-.10-.08*H_
        X=np.array([x for x,_ in R_]); Z=np.array([z for _,z in R_]); X[:,0]-=.0; P_=np.stack([C[:,0]-N[:,0]*X,C[:,1]-N[:,1]*X,Z],2); V=P_.reshape(-1,3); K=len(R_)
        bare=G2(np.random.default_rng(seed+9).normal(size=(40,160)),(3.,4.)); bare/=bare.std()
        a_,c_=np.meshgrid(np.arange(K-1),np.arange(n-1),indexing='ij'); a_,c_=a_.ravel(),c_.ravel(); F=np.stack([a_*n+c_,(a_+1)*n+c_,(a_+1)*n+c_+1,a_*n+c_+1],1); k0=len(g.mat); g.add(V,F.tolist(),None,I['rustbed'],.5,True); cut=np.interp(outcrop,[0,.5,1],[3.,0.,-3.])
        for e,(i,c) in enumerate(zip(a_,c_)):
            if i<m-1: rock=bare[int(i/(m-1)*39),int(s[c]/1.4)%160]>cut; g.mat[k0+e]=I['turfcrag' if rock else 'litter']; g.rnd[k0+e]=.5 if rock else float(r.random())
        out.append(S)
    return out[0],out[1],[]
MAKE=dict(skywalk_tower=skywalk_tower,timberwalk=timberwalk,bowtruss=bowtruss,greentruss=greentruss,girderbridge=girderbridge,limestone=limestone,railbank=railbank,greycliff=greycliff,ledgeshore=ledgeshore)
