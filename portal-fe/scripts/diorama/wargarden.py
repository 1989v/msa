"""The memorials and the garden at Imjingak: the black triangles of the American forces' monument in their ring of flags, the jet fighter on its pylon, the road sign pillar, the song stone, the six-sided pavilion on the pond, and paving laid over uneven ground.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly, quad
from garden import octo, rubble, sides, unit
from steam import tube, turned, skin, number, ballast
from imjin import both, pt, E4
from sights import rod
from cape import lay, LAY0, write
# ---------------------------------------------------------------- flags
R_,B_,N_,W_,Y_,G_,K_,O_,S_='postred','blue','navy','cleanwhite','yellow','postgreen','blackmetal','orangered','skypaint'
rows=lambda *c:(lambda u,v:c[min(int((1-v)*len(c)),len(c)-1)])
cols=lambda *c:(lambda u,v:c[min(int(u*len(c)),len(c)-1)])
def cross(f,c,m=.36,a=.07,w=None,b=0.):
    """cross set towards the hoist, with a second colour round it"""
    def at(u,v):
        d=min(abs((u-m)*1.5),abs(v-.5)); return c if d<a else w if w and d<b else f
    return at
def union(u,v):
    d=min(abs((u-.5)*1.7),abs(v-.5)); e=min(abs((v-.5)-(u-.5)),abs((v-.5)+(u-.5))); return R_ if d<.075 else W_ if d<.14 else R_ if e<.035 else W_ if e<.11 else N_
canton=lambda f,cu,cv,inner:(lambda u,v:inner(u/cu,(v-1+cv)/cv) if u<cu and v>1-cv else f(u,v))
spots=lambda f,c,P,r:(lambda u,v:c if any(((u-a)*1.5)**2+(v-b)**2<r*r for a,b in P) else f(u,v))
solid_=lambda c:(lambda u,v:c)
def wedge(f,c,k=.55,sun=None): return lambda u,v:(sun if sun and (u*1.5-.22)**2+(v-.5)**2<.012 else c) if u<k*(1-2*abs(v-.5)) else f(u,v)
def chakra(u,v): d=np.hypot((u-.5)*1.5,v-.5); return N_ if .09<d<.14 or d<.03 else rows(O_,W_,G_)(u,v)
def maple(u,v): x,y=abs(u-.5)*1.5,v-.5; return R_ if u<.25 or u>.75 or x<.27*(1-abs(y-.03)/.33)*(1. if int((y+.5)*12)%2 else .6) or (x<.03 and -.36<y<0) else W_
def wreath(u,v): d=np.hypot((u-.5)*1.5,v-.5); return W_ if d<.16 or (.21<d<.27 and v<.62) else S_
def southafrica(u,v): y=abs(v-.5); a=.5-u*.95; return G_ if y<.09 or (u<.45 and abs(y-a)<.10) else (K_ if u<.45 and y<a-.16 else Y_ if u<.45 and y<a else W_ if y<.15 else R_ if v>.5 else N_)
FLAGS=dict(philippines=wedge(rows(B_,R_),W_,.58,Y_),turkey=lambda u,v:W_ if (np.hypot(u*1.5-.5,v-.5)<.25 and np.hypot(u*1.5-.56,v-.5)>.20) or np.hypot(u*1.5-.80,v-.5)<.07 else R_,france=cols(N_,W_,R_),
 australia=spots(canton(solid_(N_),.5,.5,union),W_,((.25,.25),(.75,.80),(.63,.55),(.87,.60),(.75,.20)),.055),canada=maple,newzealand=spots(spots(canton(solid_(N_),.5,.5,union),W_,((.75,.78),(.64,.56),(.86,.60),(.75,.22)),.065),R_,((.75,.78),(.64,.56),(.86,.60),(.75,.22)),.04),
 uk=union,usa=canton(rows(*((R_,W_)*6+(R_,))),.4,7/13,lambda u,v:W_ if (int(u*9)+int(v*7))%2 else N_),luxembourg=rows(R_,W_,S_),belgium=cols(K_,Y_,R_),colombia=rows(Y_,Y_,B_,R_),southafrica=southafrica,greece=canton(rows(*((B_,W_)*4+(B_,))),.37,5/9,lambda u,v:W_ if abs(u-.5)<.12 or abs(v-.5)<.12 else B_),
 thailand=rows(R_,W_,N_,N_,W_,R_),netherlands=rows(R_,W_,N_),ethiopia=spots(rows(G_,Y_,R_),B_,((.5,.5),),.2),sweden=cross(B_,Y_),denmark=cross(R_,W_),norway=cross(R_,N_,.36,.045,W_,.10),italy=cols(G_,W_,R_),india=chakra,un=wreath)
ORDER=('un','italy','norway','philippines','turkey','france','australia','canada','newzealand','uk','usa','korea','luxembourg','belgium','colombia','southafrica','greece','thailand','netherlands','ethiopia','sweden','denmark','india')
def cloth(m,f,w=1.75,h=1.15,nu=20,nv=14,ph=0.):
    """flag hanging from its hoist in a light wind, both faces"""
    at=lambda u,v:np.array([w*(.72*u-.10*u*u),.16*u*np.sin(u*7+ph+v*1.2),(v-1)*h-.52*u**1.5*(.75+.35*v)]); P=np.array([[at(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)]); 
    for i in range(nu):
        j=0
        while j<nv:
            c=f((i+.5)/nu,(j+.5)/nv); k=j+1
            while k<nv and k-j<5 and f((i+.5)/nu,(k+.5)/nv)==c: k+=1
            q=np.array([P[i,j],P[i+1,j],P[i+1,k],P[i,k]]); m.add(q,[[0,1,2,3],[3,2,1,0]],None,I[c],.45+.1*(i%2)); j=k
def usforces(a=4.15,h=3.75,R=13.,n=23,drop=.9):
    """four black triangles stand on their points and hold each other up at the corners, a marble block between them; round the paved circle fly the flags of Korea, the United Nations and the countries that sent troops or doctors"""
    def make(S,g,lite):
        m=72 if not lite else 32; q=M(); lathe(q,[(R+.55,-drop),(R+.55,.0),(R+.45,.05),(R-.75,.05)],m,I['granite'],smooth=False,cap=False,rnd=.5); g.merge(q); t=np.arange(m)/m*2*np.pi; disc=lambda r,z,mat,rnd=.5:g.add(np.c_[np.cos(t)*r,np.sin(t)*r,np.full(m,z)],[list(range(m))],[np.c_[np.cos(t)*r,np.sin(t)*r]],I[mat],rnd); disc(R-.7,.045,'pavewash')
        if not lite: [box(g,(0,0,.046),(2*(R-.8),.025,.006),0,I['darkgranite'],.3,T=T(rz=k)) for k in(0,np.pi/2)]; [tube(g,np.c_[np.cos(np.linspace(0,2*np.pi,61))*r,np.sin(np.linspace(0,2*np.pi,61))*r,np.full(61,.046)],.012,'darkgranite',4) for r in(6.9,9.8)]
        for i in range(3): box(g,(0,-(R+.55+.34*(2-i)+.17-.34),-drop+.15+.30*i-.15+.0),(3.4,.36,.30),0,I['granite'],.55)
        q=M(); lathe(q,[(5.5,.0),(5.5,.24),(5.44,.27),(0.01,.27)],m,I['granite'],smooth=False,cap=False,rnd=.55); g.merge(q)
        # one triangle: its broad edge up, cut off at the foot
        L=a*np.sqrt(2); d=.52; z0=.27; foot=.44
        for k in range(4):
            W=T(rz=k*np.pi/2+np.pi/4)@T((0,-a/np.sqrt(2),0)); O=np.array([(-foot,z0),(foot,z0),(L/2,z0+h),(-L/2,z0+h)]); extrude(g,O,d,I['blackstone'],T=W@T((0,d/2,0)),rnd=.42+.05*k)
            if not lite:
                for z in(z0+h*.34,z0+h*.67): e=foot+(L/2-foot)*(z-z0)/h; box(g,(0,-.001,z),(2*e-.02,.012,.012),0,I['dark'],.3,T=W)
                for x in(-1.35,0,1.35): zb=z0+max(0,(abs(x)-foot)/(L/2-foot))*h; box(g,(x,-.001,(zb+z0+h)/2),(.012,.012,z0+h-zb-.02),0,I['dark'],.3,T=W)
        box(g,(0,0,.50),(2.7,1.5,.46),0,I['blackstone'],.5); box(g,(0,0,1.33),(2.5,1.1,1.22),0,I['palestone'],.6)
        if not lite:
            for s in(-1,1): [box(g,(s*.58,-.553,1.72-.105*i),(.86*(1-.18*((i*5)%3)/2),.008,.035),0,I['dark'],.4) for i in range(8)]
        # flags
        X=[]; ped=M(); z=-.0; V=np.array([(-.36,-.42,0),(.36,-.42,0),(.36,.42,0),(-.36,.42,0),(-.30,-.20,.62),(.30,-.20,.62),(.30,.36,.62),(-.30,.36,.62)]); ped.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I['granite'],.6); lathe(ped,[(.13,.0),(.135,.03),(.10,.05)],14,I['darkbronze'],c=(0,0,0)) if 0 else None
        for r0,z1,z2 in((.20,.62,.70),(.165,.70,.77),(.125,.77,.85)): lathe(ped,[(r0,z1),(r0,z1+.03),(r0*.80,z2)],16 if not lite else 8,I['steel'],c=(0,.08,0),rnd=.7)
        lathe(ped,[(.062,.8),(.058,3.2),(.072,3.22),(.060,3.34),(.042,3.38),(.036,7.5)],12 if not lite else 6,I['steel'],c=(0,.08,0),rnd=.6); lathe(ped,[(.0,7.48),(.055,7.54),(.055,7.60),(.0,7.66)],10,I['steel'],c=(0,.08,0),rnd=.8); S.lib['flagstaff']=('m',ped)
        import memorial
        for i in range(n):
            t_=-np.pi/2+(i+.5)*2*np.pi/n+np.pi; W=T((np.cos(t_)*(R-.15),np.sin(t_)*(R-.15),.05),rz=t_+np.pi/2); X.append(W); c=ORDER[i%len(ORDER)]; m_=M()
            if c=='korea': memorial._cloth(m_,1.75,1.17,not lite,1.); z=6.8
            else: cloth(m_,FLAGS[c],ph=i*.9,nu=5 if lite else 20,nv=6 if lite else 14); z=7.4
            p=W@np.array([0,.08,z,1]); g.merge(m_,T(tuple(p[:3]),rz=.35+.12*np.sin(i*2.1)))
        S.put('flagstaff',X)
    F,N=both(make); return F,N,[pt('usforces',-1.9,-3.0,2.6,(-.5,-.8,0)),pt('uncflags',0,-R+.2,1.0)]
# ---------------------------------------------------------------- the jet
def phantom(lift=4.6,pitch=14.):
    """twin-engined jet fighter of 1958 on a steel column, its nose up: drooped tailplanes, upturned wing tips, a broad intake on each side with a red warning mark, two cockpits under one long glass. The nose points to the front"""
    M1,M2='jetgrey','jetbelly'
    def make(S,g,lite):
        Q=M(); n=14 if lite else 34; a=np.linspace(0,2*np.pi,n+1)
        # stations: distance from the nose, half width, bottom, top, height of the widest line
        st=np.array([(0,.02,-.02,.02,0),(.25,.17,-.18,.17,0),(.8,.34,-.36,.33,0),(1.6,.50,-.53,.48,0),(2.3,.58,-.63,.57,0),(3.2,.64,-.68,.66,.02),(4.4,.70,-.70,.78,.04),(5.6,.76,-.70,.86,.05),(7.0,.80,-.70,.92,.08),(9.0,.80,-.68,.92,.08),(11.0,.78,-.60,.88,.10),(12.8,.64,-.38,.80,.18),(14.2,.44,-.06,.74,.32),(15.6,.28,.16,.70,.42),(17.0,.14,.34,.60,.46),(17.75,.04,.42,.50,.46)])
        Y=np.array(sorted(set(np.r_[st[:,0],np.linspace(0,17.75,10 if lite else 44)]))); f=lambda k:np.interp(Y,st[:,0],st[:,k]); w,b,t,c=f(1),f(2),f(3),f(4); pw=lambda v,e:np.sign(v)*np.abs(v)**e
        P=np.array([[(w_*pw(np.cos(u),.86),y,c_+(t_-c_ if np.sin(u)>0 else c_-b_)*pw(np.sin(u),.86)) for u in a] for y,w_,b_,t_,c_ in zip(Y,w,b,t,c)])
        half=n//2; up=np.r_[0:half+1]; lo=np.r_[half:n+1]; grid(Q,P[:,up],I[M1],smooth=True,rnd=.5,flip=False); grid(Q,P[:,lo],I[M2],smooth=True,rnd=.5,flip=False)
        # radome ring, chin sensor
        ring=lambda y,e=.006:np.array([[(np.interp(y+d,Y,w)*pw(np.cos(u),.86)*(1+e/.5),y+d,np.interp(y+d,Y,c)+(np.interp(y+d,Y,t)-np.interp(y+d,Y,c) if np.sin(u)>0 else np.interp(y+d,Y,c)-np.interp(y+d,Y,b))*pw(np.sin(u),.86)*(1+e/.5)) for u in a] for d in(0,.03)])
        if not lite: [grid(Q,ring(y),I['seamgrey'],smooth=False,rnd=.3) for y in(1.85,3.0,5.2,7.6,9.9,12.0,14.0)]
        turned(Q,(0,2.3,-.66),[(.001,-.95),(.07,-.85),(.12,-.6),(.13,0),(.12,.4),(.05,.8),(.001,.9)],M1,12,(0,1.,0),.45); turned(Q,(0,1.45,-.66),[(.06,0),(.001,-.10)],'dark',8,(0,1.,0),.3)
        # glass over two seats, its frames
        cy=np.array([(2.75,.02,.60),(3.1,.24,.78),(3.7,.36,1.05),(4.5,.38,1.17),(5.4,.38,1.18),(6.2,.34,1.10),(6.9,.20,.96),(7.3,.06,.90)]); yy=np.linspace(2.75,7.3,8 if lite else 22); v=np.linspace(0,np.pi,7 if lite else 13); G=np.array([[(np.interp(y,cy[:,0],cy[:,1])*np.cos(u),y,np.interp(y,Y,t)-.14+(np.interp(y,cy[:,0],cy[:,2])-np.interp(y,Y,t)+.14)*np.sin(u)) for u in v] for y in yy]); k=int((yy<6.25).sum()); grid(Q,G[:k],I['smokeglass'],smooth=True,rnd=.4,flip=False); grid(Q,G[k-1:],I[M1],smooth=True,rnd=.5,flip=False)
        if not lite:
            for y in(3.45,4.55,4.95,6.2): q=np.array([(np.interp(y,cy[:,0],cy[:,1])*np.cos(u)*1.01,y,np.interp(y,Y,t)-.14+(np.interp(y,cy[:,0],cy[:,2])-np.interp(y,Y,t)+.14)*np.sin(u)*1.012) for u in v]); tube(Q,q,.030,M1,5)
            for s in(-1,1): tube(Q,[(s*np.interp(y,cy[:,0],cy[:,1])*1.01,y,np.interp(y,Y,t)-.13) for y in np.linspace(3.0,6.3,12)],.035,M1,5)
        for s in(-1,1):
            # intake box and engine housing
            E=[(5.55,1.38,-.40,.46),(6.2,1.45,-.52,.52),(7.6,1.50,-.58,.56),(9.5,1.48,-.60,.54),(11.6,1.36,-.62,.46),(13.2,1.18,-.60,.30),(14.5,1.05,-.58,.14)]; B=np.array([[(s*x0,y,z) for x0,z in((.60,zt),(x1-.16,zt),(x1-.04,zt-.10),(x1,zt-.28),(x1,zb+.26),(x1-.05,zb+.10),(x1-.20,zb),(.30,zb-.02))] for y,x1,zb,zt in E]); grid(Q,B[:,:5],I[M1],smooth=not lite,rnd=.52,flip=s>0); grid(Q,B[:,4:],I[M2],smooth=not lite,rnd=.5,flip=s>0)
            o=B[0]; Q.add(o,[list(range(8))[::s]],None,I['dark'],.15); L=np.r_[o,o[:1]]; tube(Q,L+[0,.0,0],.028,M1,5); grid(Q,np.array([o[1:7]+[s*.010,.06,0],o[1:7]+[s*.018,.24,0]]),I['postred'],smooth=False,rnd=.5,flip=s<0)
            plate=np.array([(4.75,-.42),(5.75,-.50),(5.75,.52),(5.05,.48)]); extrude(Q,plate,.035,I[M1],T=frame((s*.90,0,0),(0,1,0),(-1,0,0),(0,0,1)),rnd=.6)
            # jet pipe
            turned(Q,(s*.56,14.3,-.24),[(.52,-.3),(.50,.05),(.44,.55),(.40,.80),(.36,.80),(.34,.2),(.001,.2)],'blackmetal',12 if lite else 24,(0,np.cos(.14),-np.sin(.14)),.6,False)
            # wing: thick inner part, outer part turned up twelve degrees with a longer chord
            def wing(secs,mat_up,mat_lo):
                pr=[(0,0),(.04,.55),(.16,.92),(.38,1.),(.68,.66),(1.,.04)]; U=np.array([[(s*x,y0+(y1-y0)*q,z+th*h) for q,h in pr] for x,y0,y1,z,th in secs]); D=np.array([[(s*x,y0+(y1-y0)*q,z-th*h*.7) for q,h in pr] for x,y0,y1,z,th in secs]); grid(Q,U,I[mat_up],smooth=True,rnd=.5,flip=s>0); grid(Q,D,I[mat_lo],smooth=True,rnd=.5,flip=s<0); e=[*U[-1],*D[-1][::-1]]; Q.add(np.array(e),[list(range(len(e)))[::-s],list(range(len(e)))[::s]],None,I[mat_up],.5)
            dz=np.tan(np.radians(12)); wing([(1.0,7.1,12.9,-.42,.17),(1.5,7.55,12.95,-.42,.16),(4.05,10.15,13.15,-.42,.085)],M1,M2); wing([(4.05,9.85,13.15,-.42,.085),(5.85,12.0,13.45,-.42+1.8*dz,.035)],M1,M2)
            an=-np.tan(np.radians(23)); wing([(.30,13.9,16.5,.26,.07),(2.72,16.25,17.35,.26+2.42*an,.02)],M1,M1)
            if lite: continue
            for x in(2.05,3.35): extrude(Q,np.array([(8.9 if x<3 else 9.9,-.45),(11.6 if x<3 else 12.0,-.45),(11.2 if x<3 else 11.7,-.80),(9.4 if x<3 else 10.3,-.80)]),.10,I[M1],T=frame((s*x,0,0),(0,1,0),(-1,0,0),(0,0,1)),rnd=.45)
            [box(Q,(s*(1.515),y,z),(.012,w_,h_),0,I[c_],.6) for y,z,w_,h_,c_ in((6.9,.10,.50,.30,'seamgrey'),(8.3,.30,1.2,.10,'seamgrey'))]; [box(Q,(s*1.53,8.3,.30),(.012,1.1,.05),0,I['cleanwhite'],.6)]; [box(Q,(s*(np.interp(y,Y,w)+.004),y,z),(.02,.22,.07),0,I['yellow'],.6) for y,z in((4.25,.16),(4.6,-.25),(5.0,.35))]
            # national mark under and on the wing: red over blue in a disc between white bars
            c0=np.array([s*3.1,11.5]); zt=-.42+.13
            for z,o in((zt+.02,1),(-.60,-1)):
                W=frame((c0[0],c0[1],z),(1,0,0),(0,0,1. if 0 else 1.),(0,1,0)) if 0 else None; r=.42; th=np.linspace(0,np.pi,11); D=lambda q:np.c_[c0[0]+q[:,0],c0[1]+q[:,1],np.full(len(q),z)]; fl=lambda q:list(range(len(q)))[::o]
                for q,m_ in((np.array([(-1.05,-.20),(1.05,-.20),(1.05,.20),(-1.05,.20)]),'cleanwhite'),(np.c_[np.cos(th),-np.sin(th)][::-1]*r,'postred'),(np.c_[np.cos(th),np.sin(th)]*r,'blue')): q=q if area(q)>0 else q[::-1]; Q.add(D(q)+[0,0,o*(.004 if m_=='cleanwhite' else .010)],[fl(q)],None,I[m_],.5)
        # fin
        pr=[(0,0),(.06,.7),(.3,1.),(.65,.7),(1,.05)]; sec=[(11.9,17.2,.62,.085),(13.4,17.15,1.15,.085),(15.9,17.55,2.95,.035)]
        for s in(-1,1): U=np.array([[(s*th*h,y0+(y1-y0)*q,z) for q,h in pr] for y0,y1,z,th in sec]); grid(Q,U,I[M1],smooth=True,rnd=.5,flip=s<0)
        tube(Q,[(0,15.95,2.97),(0,17.6,2.97)],.055,M1,7); lite or [box(Q,(s*.10,16.2,2.0),(.012,.9,.28),0,I['seamgrey'],.5) for s in(-1,1)]
        A=T((0,0,lift+.55))@T(rx=-np.radians(pitch))@T((0,-9.3,0)); g.merge(Q,A)
        q=M(); lathe(q,[(.62,-.4),(.62,.06),(.50,.10),(.47,lift-1.1),(.52,lift-.75),(.80,lift-.25),(1.05,lift-.02)],20 if not lite else 9,I['slatepaint'],rnd=.45); g.merge(q)
        if not lite:
            for k in range(14): t_=k*2*np.pi/14; W=frame((np.cos(t_)*.52,np.sin(t_)*.52,lift-1.0),(np.cos(t_),np.sin(t_),0),(-np.sin(t_),np.cos(t_),0),(0,0,1)); extrude(g,np.array([(0,0),(.05,0),(.50,.95),(.28,.95)]),.03,I['slatepaint'],T=W,rnd=.5)
    F,N=both(make); return F,N,[pt('phantom',.9,-4.6,lift+2.5,(1,0,.2)),pt('wingtip',5.3,3.2,lift-.1,(1,0,0))]
def jetyard(r=7.2,n=11,R=12.,ground=None):
    """low ring of brick round the jet's column and the leaning rows of round concrete posts that carry pictures"""
    def make(S,g,lite):
        m=40 if not lite else 20; t=np.linspace(.35,2*np.pi-.35,m)-np.pi/2; z=lay(ground) if ground else (lambda x,y:np.zeros(np.shape(x)))
        for ra,rb,o in((r,r,0),(r-.38,r-.38,1)): a=np.c_[np.cos(t)*ra,np.sin(t)*ra]; h=z(a[:,0],a[:,1]); grid(g,np.array([np.c_[a,h-.3],np.c_[a,h+.36]]),I['brownbrick'],smooth=False,rnd=.5,flip=bool(o))
        a=np.c_[np.cos(t)*(r+.04),np.sin(t)*(r+.04)]; b=np.c_[np.cos(t)*(r-.42),np.sin(t)*(r-.42)]; h=z(a[:,0],a[:,1])+.37; grid(g,np.array([np.c_[a,h],np.c_[b,h]]),I['granite'],smooth=False,rnd=.5)
        r_=np.random.default_rng(4); c=M(); H_=2.5; u=np.linspace(0,2*np.pi,17 if not lite else 9); grid(c,np.array([np.c_[np.cos(u)*.34,np.sin(u)*.34,np.full(len(u),q)] for q in(-.4,H_)]),I['concrete'],smooth=True,rnd=.5); c.add(np.c_[np.cos(u[:-1])*.34,np.sin(u[:-1])*.34,np.full(len(u)-1,H_)],[list(range(len(u)-1))],None,I['concrete'],.6)
        for z0,z1,m_ in((1.45,2.35,'slatepaint'),(.95,1.38,'brownsteel')): w=np.linspace(-np.pi/2-.75,-np.pi/2+.75,9); grid(c,np.array([np.c_[np.cos(w)*.352,np.sin(w)*.352,np.full(9,q)] for q in(z0,z1)]),I[m_],smooth=True,rnd=.5)
        S.lib['picpost']=('m',c); X=[]
        for k in range(n): t_=-np.pi/2+.55+k*(2*np.pi-1.1)/(n-1); R1=R+r_.uniform(-2.2,2.6); x,y=np.cos(t_)*R1,np.sin(t_)*R1; X.append(T((x,y,float(z(x,y))),rz=r_.uniform(-.5,.5)))
        S.put('picpost',X)
    F,N=both(make); return F,N,[]
# ---------------------------------------------------------------- sign pillar and song stone
def signpillar(h=14.):
    """road sign of Imjingak: a grey blade with the name down its face, a red sail beside it, and two white arms that hold up a figure"""
    def make(S,g,lite):
        P=np.array([(-1.15,-.5),(1.25,-.5),(.98,h*.35),(.84,h),(-.62,h+.25),(-.78,h*.35)]); extrude(g,P,1.1,I['sheetgrey'],rnd=.5); extrude(g,np.array([(-1.35,-.5),(-1.17,-.5),(-.80,h*.35),(-.64,h+.25),(-.95,h+.25),(-1.42,h*.92),(-1.28,h*.4)]),.9,I['postred'],rnd=.5); box(g,(0,0,-.1),(4.2,3.,.5),0,I['granite'],.5)
        for s in(-1,1): number(g,frame((0,-.56*1,0),(1,0,0),(0,1,0),(0,0,1)) if s>0 else frame((0,.56,0),(-1,0,0),(0,-1,0),(0,0,1)),[(c,1.35,.10*s,h*.80-1.75*i,1.) for i,c in enumerate('임진각')],'navy')
        for s in(-1,1):
            u=np.linspace(-.25,1.25,9 if lite else 16); c=np.array([(.1+s*(.35+.95*np.sin(t*1.9)),0,h+.1+1.9*t) for t in u]); r=np.interp(u,[-.25,.5,1.25],[.42,.34,.06]); tube(g,c,r,'cleanwhite',6 if lite else 10)
        from dongnim import person
        tube(g,[(.1,0,h+.3),(.1,0,h+1.5)],.16,'darkbronze',7); tube(g,[(.1,0,h+1.4),(.08,0,h+2.3),(.12,0,h+2.9)],[.16,.20,.09],'darkbronze',8); tube(g,[(-.42,0,h+3.35),(-.05,0,h+2.72),(.27,0,h+2.72),(.64,0,h+3.35)],.07,'darkbronze',6); turned(g,(.12,0,h+2.95),[(.05,0),(.15,.10),(.15,.24),(.001,.34)],'darkbronze',10,(0,0,1.),.5)
    F,N=both(make); return F,N,[pt('signpillar',0,-.7,h*.8)]
def songstone(h=3.7):
    """stone for a song of homesickness: two leaning granite slabs hold a tapering block with the words, an open frame above"""
    def make(S,g,lite):
        box(g,(0,0,.12),(4.2,2.2,.5),0,I['granite'],.5); box(g,(0,-.05,.44),(3.5,1.6,.2),0,I['granite'],.6)
        for s in(-1,1): extrude(g,np.array([(s*1.45,.5),(s*1.02,.5),(s*.66,h),(s*1.0,h)][::s]),.85,I['rawgranite'],rnd=.5); extrude(g,np.array([(s*1.12,.5),(0,.5),(0,h*.80),(s*.72,h*.80)][::s]),.62,I['rawgranite'],rnd=.58)
        box(g,(0,0,h-.09),(1.5,.7,.22),0,I['rawgranite'],.62); box(g,(0,-.325,h*.36),(1.0,.05,1.15),0,I['bronze'],.5)
        if not lite: number(g,frame((0,-.318,0),(1,0,0),(0,1,0),(0,0,1)),[('망향의',.24,0,h*.71,.28),('노래비',.24,0,h*.62,.28)],'dark'); [box(g,(0,-.354,h*.36+.45-.10*i),(.78*(1-.12*(i%3)),.006,.03),0,I['dark'],.4) for i in range(10)]
    F,N=both(make); return F,N,[pt('songstone',0,-.45,h*.66)]
# ---------------------------------------------------------------- pavilion on the pond
def hexpavilion(r=2.35,h=2.45,lift=1.2,legs=(0,1,2,3,4,5),depth=1.6):
    """six-sided pavilion with a tiled roof: round posts, a low railing, a timber floor on stone legs that stand in the water"""
    def make(S,g,lite):
        q=octo(r,6); n=6; K=np.pi/6
        for i in legs: lathe(g,[(.20,-depth),(.17,lift-.28)],8,I['granite'],c=(*q[i],0),rnd=.5)
        fl=octo(r+.42,6); sides(g,fl,lift-.30,lift-.04,'umber','oldwood' if 'oldwood' in I else 'umber')
        for i in range(6):
            a,b=q[i],q[(i+1)%6]; lathe(g,[(.14,lift),(.125,lift+h)],12 if not lite else 6,I['umber'],c=(*a,0),rnd=.55); d=unit(np.r_[b-a,0]); nn=np.array([d[1],-d[0],0]); L=np.linalg.norm(b-a); W=frame((*((a+b)/2),0),d,-nn,(0,0,1)); box(g,(0,0,lift+h-.14),(L+.3,.16,.26),0,I['umber'],.5,T=W); box(g,(0,0,lift+h-.44),(L,.07,.12),0,I['umber'],.45,T=W)
            if i==4: continue
            box(g,(0,-.10,lift+.62),(L+.1,.10,.08),0,I['umber'],.6,T=W); box(g,(0,-.02,lift+.14),(L,.07,.10),0,I['umber'],.5,T=W)
            if not lite:
                for x in np.linspace(-L/2,L/2,7)[1:-1]: box(g,(x,-.05,lift+.36),(.06,.05,.46),0,I['umber'],.5,T=W)
                for x0,x1 in zip(np.linspace(-L/2,L/2,7)[:-1],np.linspace(-L/2,L/2,7)[1:]): box(g,((x0+x1)/2,-.04,lift+.36),(x1-x0-.12,.02,.28),0,I['umber'],.35,T=W)
        r0,r1,z0,z1=(r+1.02)*np.cos(K),.14,lift+h-.10,lift+h+1.55; rise=lambda v:z0+(z1-z0)*(.58*v+.42*np.maximum(v,0)**2.1); af=lambda v:r0*(1-v)+r1*v; tn=np.tan(K)
        def at(u,v): x=af(v)*tn*u; return np.array([x,-af(v)-.10*abs(u)**3*(1-v)**2,rise(v)+.24*abs(u)**3*(1-v)**2])
        U,V=np.linspace(-1,1,9),np.linspace(0,1,7)
        for i in range(n):
            W=T(rz=i*np.pi/3+(0 if abs((octo(1,6)[0]@[1,0]))>.9 else 0)); m=M(); P=np.array([[at(u,v) for u in U] for v in V]); grid(m,P,I['tilecj'],smooth=True,rnd=.4,flip=True); E=P[0]; grid(m,np.stack([E-[0,0,.10],E]),I['tilej'],smooth=False,rnd=.3,flip=True); Lw=E-[0,0,.10]; Oi=np.array([[x*.66,-r*np.cos(K),lift+h] for x in Lw[:,0]]); grid(m,np.stack([Lw,Oi]),I['umber'],smooth=False,rnd=.4)
            if not lite:
                w=af(0)*tn; k_=11
                for j in range(k_): x=(j-(k_-1)/2)/(k_/2)*w; ve=min(1.,(r0-abs(x)/tn)/(r0-r1))-.03; vs=np.linspace(0,ve,6 if ve>.5 else 4); C=np.array([at(x/(af(v)*tn),v)+[0,0,.03] for v in vs]); C[0,1]-=.04; tube(m,C,.052,'tilej',6,rnd=.35+.05*(j%3)); a=np.arange(8)*np.pi/4; m.add(np.c_[x+np.cos(a)*.062,np.full(8,C[0,1]-.004),C[0,2]+np.sin(a)*.062],[list(range(8))],None,I['tilej'],.7)
                for x in np.linspace(-w*.86,w*.86,13): a_=np.array([x,-af(0)+.10-.10*abs(x/w)**3,rise(0)-.14+.24*abs(x/w)**3]); b_=np.array([x*.62,-r*np.cos(K)+.1,lift+h+.10]); tube(m,[a_,b_],.042,'umber',6,rnd=.6)
            C=np.array([at(1,v)+[0,0,.06] for v in np.linspace(-.02,1,9)]); C[0]=at(1,0)+[.03,-.05,.16]; sweep(m,[(-.08,-.06),(.08,-.06),(.08,.05),(.04,.10),(-.04,.10),(-.08,.05)],C,I['tilej'],rnd=.42); g.merge(m,W)
        lathe(g,[(z*1.,a+z1-.06) for z,a in((.24,0),(.27,.10),(.16,.14),(.24,.28),(.22,.40),(.09,.46),(.13,.56),(.09,.66),(.03,.80),(0,.80))],12,I['tilej'],rnd=.45)
    F,N=both(make); return F,N,[pt('hexpavilion',.5,-r*.8,lift+h+.7,(.2,-.8,.5))]
# ---------------------------------------------------------------- paving
def apron(floors,ground=LAY0,lift=.07,curb=None):
    """paving that lies on the drawn ground. floors: [outline, material, size of the cast slabs or 0]; its joints are left open over a dark bed"""
    from shapely.geometry import Polygon,box as rect; z=lay(ground); S=H.Scene(); g=S.g('b'); x0,y0,e,Z=ground; nx,ny=np.shape(Z)
    def spread(A,mat,up,rnd,o):
        a,b,c,d=A.bounds
        for i in range(max(0,int((a-x0)//e)),min(nx-1,int((c-x0)//e)+1)):
            for j in range(max(0,int((b-y0)//e)),min(ny-1,int((d-y0)//e)+1)):
                X,Y=x0+i*e,y0+j*e
                for t in(((X,Y),(X+e,Y),(X+e,Y+e)),((X,Y),(X+e,Y+e),(X,Y+e))):
                    q=A.intersection(Polygon(t))
                    for p in getattr(q,'geoms',[q]):
                        if p.geom_type!='Polygon' or p.area<.02: continue
                        P=np.array(p.exterior.coords)[:-1]; f,V=tri(P,[np.array(h.coords)[:-1] for h in p.interiors]); cx,cy=(P[:,0].mean(),P[:,1].mean()); h=z(np.clip(V[:,0]*.99999+cx*.00001,None,None),V[:,1]*.99999+cy*.00001); up_=lambda k:k if np.cross(V[k[1]]-V[k[0]],V[k[2]]-V[k[0]])>0 else k[::-1]; F=[[int(a) for a in up_(k)] for k in f]; g.add(np.c_[V,h+up],F,[V[k]-o for k in F],I[mat],rnd)
    r=np.random.default_rng(3)
    for ring,mat,size in floors:
        A=Polygon(ring).buffer(0); o=np.round(np.array(A.centroid.coords[0])); Q=np.array(A.exterior.coords); 
        for a,b in zip(Q[:-1],Q[1:]): n=max(1,int(np.linalg.norm(b-a)/3)); L=a+(b-a)*np.linspace(0,1,n+1)[:,None]; h=z(L[:,0],L[:,1]); grid(g,np.array([np.c_[L,h-.35],np.c_[L,h+lift]]),I['concrete'],smooth=False,rnd=.5,flip=area(Q[:-1])<0)
        if not size: spread(A,mat,lift,.5,o); continue
        spread(A,'darkgranite',lift-.025,.2,o); c=np.array(A.minimum_rotated_rectangle.exterior.coords); d=c[1]-c[0]; d=d if np.linalg.norm(d)>np.linalg.norm(c[2]-c[1]) else c[2]-c[1]; d=d/np.linalg.norm(d); n=np.array([-d[1],d[0]]); uv=Q@np.array([d,n]).T; u0,v0=uv.min(0); u1,v1=uv.max(0)
        for i in range(int((u1-u0)/size)+1):
            for j in range(int((v1-v0)/size)+1):
                a_,b_=u0+i*size+.012,v0+j*size+.012; w=size-.024; C=np.array([(a_,b_),(a_+w,b_),(a_+w,b_+w),(a_,b_+w)])@np.array([d,n]); q=A.intersection(Polygon(C))
                for p in getattr(q,'geoms',[q]):
                    if p.geom_type=='Polygon' and p.area>.04: spread(p,mat,lift,float(r.uniform(.3,.7)),o)
    return S,None,[]
def railstrip(line,bed=1.9):
    """old track kept in the ground: two rusty rails on sleepers in a strip of gravel. line: points (x, y, z) along its middle"""
    def make(S,g,lite):
        L=np.asarray(line,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L[:,:2],axis=0),axis=1))]; at=lambda s:np.array([np.interp(s,d,L[:,k]) for k in range(3)]).T; s=np.linspace(0,d[-1],max(2,int(d[-1]/(3 if lite else 1.5)))); P=at(s); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0],np.zeros(len(t))]; n/=np.linalg.norm(n,axis=1)[:,None]
        grid(g,np.array([P+n*w+[0,0,h] for w,h in((-bed,-.10),(-bed+.25,.10),(bed-.25,.10),(bed,-.10))]),I['greygravel'],uv=None,smooth=False,rnd=.45)
        for e in(-1,1): sweep(g,[(-.035,0),(.035,0),(.035,.15),(-.035,.15)],P+n*e*.755+[0,0,.10],I['rustiron'],rnd=.5)
        lite or ballast(S,P,16,bed-.3,.10,seed=11)
        b=M(); box(b,(0,0,0),(.22,2.4,.14),0,I['umber'],.5); S.lib['oldtie']=('m',b); u=np.arange(.3,d[-1],.62); Q=at(u); a=np.interp(u,s,np.unwrap(np.arctan2(t[:,1],t[:,0]))); S.put('oldtie',[T((*q[:2],q[2]+.08),rz=float(k)) for q,k in zip(Q,a)])
    F,N=both(make); return F,N,[]
def islet(ring,top=.34,depth=1.,rocks=3,seed=2):
    """island in the pond: a low curb of pale stone blocks, earth heaped inside it, a few boulders"""
    def make(S,g,lite):
        q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; q=np.array([(a*.75+b*.25) if k else (a*.25+b*.75) for a,b in zip(q,np.roll(q,-1,0)) for k in(1,0)]); q=np.array([(a*.75+b*.25) if k else (a*.25+b*.75) for a,b in zip(q,np.roll(q,-1,0)) for k in(1,0)]); c=q.mean(0); w=c+(q-c)*(1-.24/np.linalg.norm(q-c,axis=1)[:,None]); sides(g,q,-depth,top,'palestone',rnd=.5); n=len(q)
        for i in range(n): j=(i+1)%n; g.add(np.array([(*q[i],top),(*q[j],top),(*w[j],top),(*w[i],top)]),[[0,1,2,3]],None,I['palestone'],.45+.2*((i*7)%5)/5)
        for k0,k1,z0,z1 in((1.,.6,top-.05,top+.22),(.6,.0,top+.22,top+.36)): a,b=c+(w-c)*k0,c+(w-c)*max(k1,.001); grid(g,np.array([np.c_[np.r_[a,a[:1]],np.full(n+1,z0)],np.c_[np.r_[b,b[:1]],np.full(n+1,z1)]]),I['lawn'] if 'lawn' in I else I['gravel'],smooth=True,rnd=.5,uv=None)
        import garden; r=np.random.default_rng(seed)
        for k in range(rocks): a=r.uniform(0,6.3); p=c+np.array([np.cos(a),np.sin(a)])*r.uniform(.25,.5)*np.linalg.norm(q-c,axis=1).min(); s=r.uniform(.30,.62); u=np.linspace(0,2*np.pi,9); v=np.linspace(0,np.pi*.55,5); f=1+.18*r.standard_normal((5,9)); f[:,-1]=f[:,0]; f[0]=f[0].mean(); g_=np.array([[(p[0]+np.cos(x)*np.sin(y)*s*f[i,j],p[1]+np.sin(x)*np.sin(y)*s*f[i,j]*.8,top+.12+np.cos(y)*s*.95*f[i,j]) for j,x in enumerate(u)] for i,y in enumerate(v)]); grid(g,g_,I['rawgranite'],smooth=True,rnd=float(r.uniform(.2,.8)))
    F,N=both(make); return F,N,[]
def quaywall(line,h=1.05,posts=2.2):
    """low wall of pale stone blocks along the water, black posts with a slack chain on it. line: its edge (x, y), the water on its left, z 0 the top"""
    def make(S,g,lite):
        q=np.asarray(line,float)
        for a,b in zip(q[:-1],q[1:]):
            d=b-a; L=np.linalg.norm(d); d=d/L; n=np.array([d[1],-d[0]]); W=frame((*((a+b)/2+n*.20),0),(*d,0),(-d[1],d[0],0),(0,0,1)); k=max(1,round(L/(3. if lite else 1.1)))
            for i in range(k): x=-L/2+L*(i+.5)/k; box(g,(x,0,-.09),(L/k-.015,.46,.18),0,I['palestone'],.35+.3*((i*7)%5)/5,T=W); [box(g,(x+.5*(j%2)*L/k*.5,.02,-.18-(j+.5)*(h-.18)/3),(L/k-.02,.38,(h-.18)/3-.012),0,I['palestone'],.25+.4*((i*3+j*5)%7)/7,T=W) for j in range(3)]
        if lite: return
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s=np.linspace(.3,d[-1]-.3,max(2,round(d[-1]/posts))); P=np.c_[np.interp(s,d,q[:,0]),np.interp(s,d,q[:,1])]
        for p in P: m=M(); lathe(m,[(.055,0),(.055,.62),(.075,.64),(.075,.68),(.03,.74)],9,I['blackmetal'],c=(*p,0)); g.merge(m)
        for a,b in zip(P[:-1],P[1:]): u=np.linspace(0,1,7); tube(g,[(*(a+(b-a)*k),.58-.55*k*(1-k)) for k in u],.016,'blackmetal',4)
    F,N=both(make); return F,N,[]
def paintlines(lines):
    """lines painted on the ground. lines: [material, width, points (x, y, z)]"""
    def make(S,g,lite):
        for c,w,L in lines:
            P=np.asarray(L,float); t=np.gradient(P[:,:2],axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0],np.zeros(len(t))]; grid(g,np.stack([P-n*w/2,P+n*w/2]),I[c],uv=None,smooth=False,rnd=.5)
    F,N=both(make); return F,N,[]
def showboards(at,boxes=()):
    """upright picture panels on the plaza, and orange-topped bins. at: x, y, height of the ground, turn"""
    def make(S,g,lite):
        b=M(); box(b,(0,0,.07),(1.0,.50,.16),0,I['concrete'],.5); box(b,(0,0,1.22),(.84,.16,2.15),0,I['brownsteel'],.45)
        for s in(-1,1): box(b,(0,s*.084,1.40),(.74,.006,1.62),0,I['cleanwhite'],.5); box(b,(0,s*.089,1.72),(.66,.006,.82),0,I['slatepaint'],.5); [box(b,(-.04*(k%2),s*.089,1.18-.10*k),(.58-.08*(k%2),.006,.035),0,I['dark'],.5) for k in range(5)]
        S.lib['panel']=('m',b); S.put('panel',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in at]); c=M(); box(c,(0,0,.42),(.56,.56,.84),0,I['ocherbrick'],.5); box(c,(0,0,.87),(.62,.62,.08),0,I['sheetgrey'],.5); S.lib['bin']=('m',c)
        if boxes: S.put('bin',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in boxes])
    F,N=both(make); return F,N,[]
MAKE=dict(usforces=usforces,phantom=phantom,jetyard=jetyard,signpillar=signpillar,songstone=songstone,hexpavilion=hexpavilion,apron=apron,railstrip=railstrip,islet=islet,quaywall=quaywall,paintlines=paintlines,showboards=showboards)
