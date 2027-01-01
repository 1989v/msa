"""The harbour grounds of the 2012 Yeosu Expo: the steel ring that stands in the basin, the pavilion with the gill-like front and the concrete cones in the sea, the floating stage and the white canopy round the basin, the tower made of two cement silos, the long exhibition halls, the station, the aquarium and the sail-shaped hotel.
Same axes as works.py: front = -Y, x right, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from works import pt
from sights import rod
from steam import tube
from lightisle import both,ringwall
TAU=2*np.pi
def loft(g,R,mat,closed=True,cap=(0,0),rnd=.5,smooth=False,uv=None):
    """skin through a row of outlines with the same number of points, turned outward by itself"""
    P=np.asarray(R,float); Q=np.concatenate([P,P[:,:1]],1) if closed else P; c=P.mean(1); k=len(P)//2; i=max(0,min(k,len(P)-2)); s=0.
    for j in range(Q.shape[1]-1):
        a,b,d=Q[i,j],Q[i+1,j],Q[i,j+1]; s+=np.dot(np.cross(b-a,d-a),(a+d)/2-c[i])
    grid(g,Q,I[mat] if isinstance(mat,str) else mat,uv=uv,smooth=smooth,rnd=rnd,flip=s<0)
    for e,f in((0,cap[0]),(-1,cap[1])):
        if f: face_(g,P[e],mat if f is True or f==1 else f,P[e].mean(0)-P[0 if e else -1].mean(0),rnd)
def face_(g,P,mat,to,rnd=.5,uv=None):
    """flat face of any outline, turned towards `to`"""
    P=np.asarray(P,float); n=np.zeros(3)
    for a,b in zip(P,np.roll(P,-1,0)): n+=np.cross(a,b)
    k=int(np.argmax(np.abs(n))); ax=[(1,2),(0,2),(0,1)][k]; tr,_=tri(P[:,ax]); F=[list(map(int,t)) for t in tr]; a,b,c=(P[i] for i in F[0])
    if np.dot(np.cross(b-a,c-a),np.asarray(to,float))<0: F=[f[::-1] for f in F]
    g.add(P,F,[P[f][:,ax] for f in F] if uv is None else [np.asarray(uv)[f] for f in F],I[mat],rnd)
def prism(g,ring,z0,z1,mat,top=None,rnd=.5,smooth=False,under=None):
    """walls and lid over an outline"""
    q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; n=len(q); s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]; g.add(np.r_[np.c_[q,np.full(n,z0)],np.c_[q,np.full(n,z1)]],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],[[(s[i],z0),(s[i+1],z0),(s[i+1],z1),(s[i],z1)] for i in range(n)],I[mat],rnd,smooth)
    if top: face_(g,np.c_[q,np.full(n,z1)],top,(0,0,1),rnd)
    if under: face_(g,np.c_[q,np.full(n,z0)],under,(0,0,-1),rnd)
def oval(a,b,n,c=(0,0),p=2.): t=np.arange(n)*TAU/n; f=lambda v:np.sign(v)*np.abs(v)**(2/p); return np.c_[c[0]+a*f(np.cos(t)),c[1]+b*f(np.sin(t))]
# ---------------------------------------------------------------- the ring in the basin
def pod():
    """one bronze capsule with two glass balls and a lamp between them: x along the ring, z away from it"""
    m=M(); lathe_=[]; n=5; a=np.linspace(-np.pi/2,np.pi/2,n); E=[(.78+.50*np.cos(t),.50*np.sin(t)) for t in a]+[(-.78-.50*np.cos(t),-.50*np.sin(t)) for t in a]; E=np.array(E); R=[np.c_[E*k,np.full(len(E),z)] for k,z in((.80,-.30),(1.,-.12),(1.,.14),(.86,.30))]; loft(m,R,'ringbronze',cap=(1,1),smooth=False)
    for x in(-.76,.76):
        b=np.linspace(-.35,1.,5)*np.pi/2; lathe(m,[(max(.43*np.cos(t),.01),.43*np.sin(t)) for t in b],10,I['iceglass'],c=(x,0,.46),cap=False); lathe(m,[(.30,.25),(.30,.42),(.02,.62)],8,I['postdark'],c=(x,0,0),cap=False); lathe(m,[(.48,.26),(.48,.36),(.36,.36)],10,I['brownbronze'],c=(x,0,0),cap=False)
    box(m,(0,0,.46),(.34,.44,.32),0,I['postdark'],.5); rod(m,(-.1,.0,.6),(.22,.1,.98),.07,'postdark',5); rod(m,(.05,-.1,.6),(.12,-.3,.9),.05,'postdark',4); return m
def bigo(bays=26,r0=14.2,r1=17.3,d=2.6,zc=29.3,top=5.5):
    def make(S,g,fine):
        at=lambda a,r,y:np.array([r*np.sin(a),y,zc-r*np.cos(a)]); N=bays*(6 if fine else 3); A=np.arange(N+1)*TAU/N; ns=8 if fine else 5
        loop=lambda r,y,t,mat:tube(g,[at(a,r,y) for a in A],t,mat,ns,cap=False)
        for y in(-d,d): loop(r1,y,.27,'ringbronze'); loop(r0,y*.92,.24,'umberbronze' if 'umberbronze' in I else 'brownbronze')
        band=lambda y0,ra,y1,rb,mat,rnd=.5:grid(g,np.array([[at(a,ra,y0),at(a,rb,y1)] for a in A]),I[mat],smooth=False,rnd=rnd,flip=y0<0)
        band(-d*.80,r0+.30,-d*.80,r0+1.62,'cleanwhite'); band(-d*.80,r0+1.62,-d*.80+.5,r0+1.62,'cleanwhite',.4); band(d*.80,r0+.30,d*.80,r0+1.2,'postdark'); band(-d*.5,r0+.12,d*.5,r0+.12,'brownbronze',.4)
        for k in range(bays):
            a0,a1=k*TAU/bays,(k+1)*TAU/bays; am=(a0+a1)/2
            for y in(-d,d):
                i=y*.92; rod(g,at(am,r0,i),at(a0,r1,y),.13,'ringbronze',5 if fine else 4); rod(g,at(am,r0,i),at(a1,r1,y),.13,'ringbronze',5 if fine else 4)
            rod(g,at(a0,r1,-d),at(a0,r1,d),.15,'ringbronze',5 if fine else 4); rod(g,at(a0,r0,-d*.92),at(a0,r0,d*.92),.12,'brownbronze',4); rod(g,at(a0,r1,-d),at(am,r1,d),.10,'ringbronze',4); rod(g,at(a1,r1,-d),at(am,r1,d),.10,'ringbronze',4); rod(g,at(am,r1,d),at(am,r0,0),.08,'brownbronze',4)
            # the small level stages the crew climb over
            c=at(am,(r0+r1)/2+.1,0.); w=2.7; box(g,c,(w,2.9,.07),0,I['postdark'],.5)
            if fine:
                for y in(-1.4,1.4):
                    for x in(-w/2,0,w/2): rod(g,c+[x,y,0],c+[x,y,1.05],.025,'postdark',4)
                    for h in(.55,1.05): rod(g,c+[-w/2,y,h],c+[w/2,y,h],.022,'postdark',4)
                n=at(a1,(r0+r1)/2+.1,0.); e=n-c; L=np.linalg.norm(e)
                if abs(e[2])>.5:
                    for y in(-.28,.28): rod(g,c+[0,y+.7,0],n+[0,y+.7,0],.03,'postdark',4)
                    for t in np.linspace(.08,.92,7): rod(g,c+e*t+[0,.42,0],c+e*t+[0,.98,0],.02,'postdark',4)
                for t in(.25,.75): a=a0+(a1-a0)*t; rod(g,at(a,r0+.3,-d*.7),at(a,r0+.3,d*.7),.05,'brownbronze',4)
                for t in(.15,.5,.85): a=a0+(a1-a0)*t; box(g,at(a,r0-.20,-d*.5),(.10,.3,.10),0,I['postdark'],.5)
            if k%2==0: lathe(g,[(.02,-.24),(.24,0),(.02,.24)],6,I['ringbronze'],c=at(a0,r1+.35,d))
        S.lib['ogpod']=('m',pod()); X=[]
        for k in range(bays):
            a=(k+.5)*TAU/bays; u=np.array([np.sin(a),0,-np.cos(a)]); n=(u+[0,-1.,0])/np.sqrt(2); t=np.array([np.cos(a),0,np.sin(a)]); X.append(frame(at(a,r1,-d)+n*.52,t,np.cross(n,t),n))
        S.put('ogpod',X)
        # the cradle and the four legs
        G='ringgrey' if 'ringgrey' in I else 'postgrey'; ri=r1+.36; phi=np.radians(np.linspace(-41,41,29)); up=np.array([(ri*np.sin(p),zc-ri*np.cos(p)) for p in phi]); zk=top+6.9
        low=np.array([(11.5,zc-ri*np.cos(np.radians(41))-.35),(10.85,top+8.6),(10.2,zk),(5.1,zk),(4.4,top+7.0),(3.6,top+6.55),(2.2,top+5.9),(.9,top+5.62)]); low=np.r_[low,low[::-1]*[-1,1]]; extrude(g,np.r_[up,low],2*d-.1,I[G],rnd=.5)
        for s in(-1,1):
            for f in(-1,1):
                R=[]
                for z,x0,x1,y0,y1 in((zk+.3,5.0,10.3,.02,2.55),(top+5.6,5.1,9.7,.5,2.9),(top+4.2,5.2,9.15,1.3,3.3),(top+2.2,5.35,8.35,2.05,3.8),(top-.02,5.5,7.5,2.6,4.35)): R.append([(s*x0,f*y0,z),(s*x1,f*y0,z),(s*x1,f*y1,z),(s*x0,f*y1,z)])
                loft(g,R,G)
        # the drum it stands on
        n=36; E=oval(15.,11.4,n,p=2.25); K='slatepanel'
        for z0,z1,k in((-4.,.5,1.0),(.5,top-.35,1.0)): prism(g,E*k,z0,z1,'tideconcrete' if z1<1 else K)
        prism(g,E*1.03,top-.40,top+.02,G,top='concrete'); q=E
        for i in range(n):
            a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); t=(b-a)/L; W=frame((*a,0),(*t,0),(-t[1],t[0],0),(0,0,1)); box(g,(0,-.03,(top+.4)/2),(.10,.10,top-.9),0,I[G],.45,T=W)
            if i%9 in(1,2,3) : 
                z=top-1.75; box(g,(L/2,-.02,z),(L-.12,.08,1.35),0,I['smokeglass'],.4,T=W); [box(g,(x,-.08,z),(.07,.08,1.35),0,I[G],.5,T=W) for x in np.linspace(.1,L-.1,3)]
            if i%9==6: box(g,(L/2,-.05,top-2.2),(1.1,.08,2.2),0,I['postdark'],.5,T=W)
        e=E*1.0; e=np.r_[e,e[:1]]
        for h,r in((.38,.02),(.72,.02),(1.1,.035)): tube(g,np.c_[e,np.full(n+1,top+h)],r,'satinsteel',4,cap=False)
        for a,b in zip(e[:-1],e[1:]): [rod(g,(*(a+(b-a)*t),top),(*(a+(b-a)*t),top+1.1),.03,'satinsteel',4) for t in((0,.5) if fine else (0,))]
        m=M(); lathe(m,[(.42,0),(.42,.18),(.16,.24),(.16,.62),(.34,.70),(.34,.78)],8,I['postdark']); b=np.linspace(-.8,1.,6)*np.pi/2; lathe(m,[(max(.50*np.cos(t),.01),.50*np.sin(t)) for t in b],10,I['iceglass'],c=(0,0,1.14),cap=False); lathe(m,[(.22,.8),(.22,1.12),(.02,1.3)],8,I['postdark'],cap=False); S.lib['oglamp']=('m',m)
        S.put('oglamp',[T((x,y,top)) for x,y in((-12.4,-5.4),(-11.2,-6.5),(-2.6,-9.6),(6.2,-9.0),(10.8,-7.0),(12.0,-5.8),(12.6,5.0),(-12.4,5.2),(0,9.6))])
        for x,y,w,l in((-10.2,1.5,2.2,3.0),(10.6,1.0,1.8,2.4)): box(g,(x,y,top+.9),(w,l,1.8),0,I[K],.5)
    F,N=both(make); a=np.radians(118); p=lambda a,r,y:(r*np.sin(a),y,zc-r*np.cos(a)); return F,N,[pt('expobigo',*p(np.radians(236),r1+.9,-d-.9)),pt('expopod',*p(a,r1+.9,-d-1.)),pt('expocradle',-6.6,-4.4,top+3.4)]
def fountainarcs(lines,w=5.2):
    """low dark barges with rows of nozzles that lie in the water before the ring"""
    from sights import run
    S=H.Scene(); g=S.g('b'); m=M(); lathe(m,[(.16,0),(.10,.3),(.10,.7)],6,I['postdark']); box(m,(0,0,.1),(.5,.5,.2),0,I['postgrey']); S.lib['ognozzle']=('m',m); X=[]
    for q in lines:
        s,C,d,N=run(np.asarray(q,float),4.); P=C[:,:2]; N=N[:,:2]; at=lambda o,z:np.c_[P+N*o,np.full(len(P),z)]
        grid(g,np.stack([at(-w/2,.34),at(w/2,.34)],1),I['postdark'],smooth=False,rnd=.5,flip=True)
        for k in(-1,1): grid(g,np.stack([at(k*w/2,-.8),at(k*w/2,.34)],1),I['tubeblue'],smooth=False,rnd=.35,flip=k>0); tube(g,at(k*(w/2-.25),.62),.09,'tubeblue',5)
        for i in range(len(P)-1):
            for o in(-1.5,0,1.5): X.append(T((*(P[i]+N[i]*o+(P[i+1]-P[i])*.5),.34)))
    S.put('ognozzle',X); return S,None,[]
# ---------------------------------------------------------------- the pavilion with the gills
HT=([0,.1,.27,.5,.65,.75,.85,.95,1.],[6.2,9.,13.,16.9,17.6,17.5,16.2,13.2,11.5])
def onewave(a=(-2.,84.),b=(-37.,-58.),lamellas=108,plaza=6.4,east=((-1,85),(8,70),(14,61),(25,50),(27,47),(26.2,41),(22.5,36),(20,30),(16,20),(10,8),(4,-20),(0,-36),(-8,-50),(-20,-62),(-33,-59))):
    """a: north tip, b: south end of the gill front, which looks west; heights count from the sea. east: the other edge of its roof, from north to south"""
    A_,B_=np.array(a,float),np.array(b,float); L=np.linalg.norm(B_-A_); u=(B_-A_)/L; o_=np.array([u[1],-u[0]]); o_=o_ if o_[0]<0 else -o_
    from scipy.interpolate import PchipInterpolator
    H_=PchipInterpolator(*HT)
    bump=lambda t,c,w:np.where(np.abs(t-c)<w,(.5+.5*np.cos(np.pi*np.clip((t-c)/w,-1,1)))**.85,0.)
    def sec(t,ns=9):   # outline of the skin at t, from the roof down to the lip: outward, height over the plaza
        h=H_(t); w1,w2=bump(t,.50,.125),bump(t,.755,.125); cut=np.clip((t-.93)/.07,0,1); zc=max(1.5+5.3*w1,1.5+6.7*w2,1.5+4.2*cut); zi=max(.05+3.2*w1,.05+6.9*w2,.05+4.0*cut); di=1.3+3.0*w1+3.4*w2+.5*cut; lean=np.interp(t,[0,.05,.3,.6,1],[1.2,2.2,2.9,1.2,.4])
        j=min(1.,.25+t/.10); top=[(-2.6*j,h+.02),(-1.5*j,h-.05),(-.62*j,h-.42),(-.12*j,h-1.0),(0.,h-1.62)]; zj=h-1.72; zs=np.linspace(zj,zc,ns); f=(zj-zs)/max(zj-zc,1e-6); body=[(-.10+.95*np.sin(f_*np.pi*.62),z) for f_,z in zip(f,zs)]; e=body[-1]; roll=[(e[0]-(e[0]+di)*(1-np.cos(q)),zc-(zc-zi)*np.sin(q)) for q in np.linspace(0,np.pi/2,6)[1:]]
        return [(p-lean*max(0.,z/h)**1.5,z) for p,z in top],[(p-lean*max(0.,z/h)**1.5,z) for p,z in body+roll]
    P=lambda t,q:np.array([(*(A_+u*L*t+o_*o),z+plaza) for o,z in q])
    def make(S,g,fine):
        n=lamellas; E=np.linspace(0,1,n+1); ns=9 if fine else 6
        for i in range(n):
            t0,t1=E[i],E[i+1]; (r0,s0),(r1,s1)=sec(t0,ns),sec(t1,ns); R0,R1,Q0,Q1=P(t0,r0),P(t1,r1),P(t0,s0),P(t1,s1); k=.13*np.minimum(1,np.linspace(0,3,len(Q0)))[:,None]*np.r_[o_,0]; grid(g,np.stack([R0,R1]),I['satinsteel'],smooth=True,rnd=.5+.12*(i%2),flip=True)
            grid(g,np.stack([Q0+k,Q1-k*.3]),I['gillsteel' if 'gillsteel' in I else 'satinsteel'],smooth=True,rnd=.35+.3*((i*7)%5)/5,flip=True)
            if fine: grid(g,np.stack([Q1-k*.3,Q1+k]),I['postgrey'],smooth=False,rnd=.2)
            grid(g,np.stack([R0[-1:],R1[-1:]]).repeat(2,1)*1.-np.array([[[0,0,0],[0,0,.16]]]),I['postdark'],smooth=False,rnd=.3) if t0>.26 else None
        # the south end, cut off and dark inside
        r,s=sec(1.,ns); q=P(1.,r+s); c=q.mean(0); face_(g,(q-c)*[.97,.97,.94]+c-np.r_[u*.5,0],'slatepanel',(*u,0)); [rod(g,x,y,.10,'satinsteel',4) for x,y in zip(q[:-1],q[1:])]
        # the walls behind the two waves
        W=frame((*(A_-o_*3.9),plaza),(*u,0),(*-o_,0),(0,0,1))
        for c0,w,z,mat in((.50,.118,3.3,'pavewash'),(.755,.116,7.3,'clearpane')):
            X=np.linspace(c0-w,c0+w,15); wb=lambda t,k=w,cc=c0:np.array([float(bump(x,cc,.125)) for x in t]); Zt=wb(X)*z+.2; g.add(np.array([(W@np.array([x*L,0.,zz,1.]))[:3] for x,zz in[(x,0.) for x in X]+list(zip(X,Zt))]),[[i,i+1,15+i+1,15+i] for i in range(14)],None,I[mat],.5)
            if mat=='clearpane':
                for x in np.linspace(c0-w*.8,c0+w*.8,13): h=float(bump(x,c0,.125))*z+.1; box(g,(x*L,-.08,h/2),(.09,.16,h),0,I['postdark'],.5,T=W)
                for h in(2.6,4.9): k=w*(.86 if h<3 else .62); box(g,(c0*L,-.08,h),(2*k*L,.14,.10),0,I['postdark'],.5,T=W)
            else: [box(g,(x*L,-.05,1.15),(1.9,.10,2.3),0,I['smokeglass'],.4,T=W) for x in(c0-.04,c0+.035)]
        for x in(.50,.755):   # dark ceiling of the hollow
            X=np.linspace(x-.118,x+.118,13); lo=[P(t,sec(t,ns)[1])[-1] for t in X]; hi=[(W@np.array([t*L,0.,z[2]-plaza+.1,1.]))[:3] for t,z in zip(X,lo)]; grid(g,np.stack([np.array(lo),np.array(hi)]),I['slatepanel'],smooth=False,rnd=.35)
        # the roof, falling a little towards the sea
        n2=27; T_=np.linspace(0,1,n2); W0=np.array([P(t,sec(t)[0])[0] for t in T_]); e=np.array(east,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))]; s/=s[-1]; v=np.interp(T_,[0,.25,.5,1],[0,.30,.52,1]); EE=np.c_[np.interp(v,s,e[:,0]),np.interp(v,s,e[:,1])]; ez=plaza+np.interp(T_,[0,.08,.25,.4,.6,1],[6.1,6.6,8.8,12.,14.5,10.5]); EE=np.c_[EE,ez]; k=np.linspace(0,1,7)[:,None,None]; G=W0[None]*(1-k)+EE[None]*k; G[...,2]+=(np.sin(k[...,0]*np.pi)*.5); grid(g,G.transpose(1,0,2),I['roofslate' if 'roofslate' in I else 'zincsteel'],smooth=True,rnd=.5,flip=False)
        def onroof(x,y): t=np.interp(y,[B_[1],A_[1]],[1,0]); w=np.array([np.interp(t,T_,W0[:,j]) for j in range(3)]); q=np.array([np.interp(t,T_,EE[:,j]) for j in range(3)]); f=np.clip((x-w[0])/(q[0]-w[0]),0,1); return w[2]+(q[2]-w[2])*f+np.sin(f*np.pi)*.5
        # the sea side of the north wing curls under the roof down to the water
        m_=(T_<=.46)&(T_>=.03); X=EE[m_]; c=np.array([-4.,30.]); inn=np.array([(*(p[:2]+(np.array([A_[0]+u[0]*L*t,A_[1]+u[1]*L*t])-p[:2])*.34),0.) for p,t in zip(X,T_[m_])]); R=[]
        for f,z in((0,0),(.02,-.9),(.18,-2.4),(.45,-4.2),(.72,-6.),(.86,None)): R.append(np.array([(*(p[:2]+(q[:2]-p[:2])*f),p[2]+z if z is not None else 1.4) for p,q in zip(X,inn)]))
        for r_ in R: r_[:,2]=np.maximum(r_[:,2],1.4)
        grid(g,np.stack(R,1),I['satinsteel'],smooth=True,rnd=.45,flip=True); grid(g,np.stack([R[-1],R[-1]*[1,1,0]+[0,0,-2.]],1),I['tideconcrete'],smooth=False,rnd=.4)
        # solar panels in nine rows
        for i in range(9):
            y=45.8-4.78*i; x=-.6-1.18*i+.0; zl,zr,zn=onroof(x-3.,y),onroof(x+3.,y),onroof(x,y+1.5); z=(zl+zr)/2+.12; W1=T((x,y,z),rz=-.17)@T(ry=-np.arctan2(zr-zl,6.))@T(rx=np.arctan2(zn-onroof(x,y-1.5),3.)); box(g,(0,0,.28),(9.6,3.5,.07),0,I['solarblue'],.35,T=W1); [box(g,(a_,0,.33),(.05,3.5,.03),0,I['satinsteel'],.5,T=W1) for a_ in np.linspace(-4.8,4.8,9)]; [box(g,(a_,0,.1),(.06,3.2,.3),0,I['postgrey'],.5,T=W1) for a_ in(-4,0,4)]
    return make
def seacones(g,fine,plaza=6.4):
    """the cluster of leaning concrete cones in the sea. base and top outlines, heights from the sea"""
    C=[dict(b=(10.5,-16,22.5,21.5),t=(6.,-15,17.8,17.3),h=26.5,tilt=(-.05,.07),rows=(8.,20.),a=(-50,75)),
       dict(b=(20.,-46,14.,13.6),t=(15.,-43,9.6,8.1),h=17.5,tilt=(.03,.05),rows=(4.,13.),a=(-60,40)),
       dict(b=(6.,-60,14.2,12.),t=(2.,-57,10.2,7.7),h=17.2,tilt=(.0,.06),rows=(4.,13.),a=(-110,-20)),
       dict(b=(17.5,24,12.5,12.),t=(15.,26,11.,9.2),h=13.,tilt=(-.03,.02),rows=(3.,9.),a=(-40,60)),
       dict(b=(5.,10,9.5,9.),t=(4.,13,7.8,7.6),h=21.5,tilt=(.02,-.10),rows=None,a=(0,0))]
    n=28 if fine else 20; nz=7
    for c in C:
        (bx,by,ba,bb),(tx,ty,ta,tb)=c['b'],c['t']; A=np.arange(n)*TAU/n; f=np.linspace(0,1,nz); q=f**.72; R=[]
        def at(a,f_): q_=f_**.72; return np.array([bx+(tx-bx)*q_+(ba+(ta-ba)*q_)*np.cos(a),by+(ty-by)*q_+(bb+(tb-bb)*q_)*np.sin(a),0.])
        def up(p,f_): z=-3.+(c['h']+3.)*f_; p=p.copy(); p[2]=z+f_**2*((p[0]-tx)*c['tilt'][0]+(p[1]-ty)*c['tilt'][1]); return p
        R=[[up(at(a,f_),f_) for a in A] for f_ in f]; loft(g,R,'tideconcrete',smooth=True,rnd=.5); top=np.array(R[-1]); m=top.mean(0); inn=(top-m)*[.955,.955,1]+m; Q=lambda r:np.r_[r,r[:1]]; grid(g,np.stack([Q(top),Q(inn)],1),I['precast' if False else 'tideconcrete'],smooth=False,rnd=.62); low=inn-[0,0,1.7]; grid(g,np.stack([Q(inn),Q(low)],1),I['tideconcrete'],smooth=False,rnd=.35); face_(g,low,'concrete',(0,0,1),.5)
        if c['rows']:   # triangular openings in a hexagonal net
            lo,hi=c['rows']; r=(ba+ta)/2; st=1.15; a0,a1=np.radians(c['a'])
            for j,z in enumerate(np.arange(lo,hi,st*.5)):
                f_=(z+3)/(c['h']+3)
                for i,a in enumerate(np.arange(a0,a1,st/r/2)):
                    if (i+j)%2 or (i+3*j)%6==0 or (i-3*j)%6==0: continue
                    e=min((a-a0)/(a1-a0),(a1-a)/(a1-a0),(z-lo)/(hi-lo),(hi-z)/(hi-lo))*4; s=.40*np.clip(.45+e*.55,.3,1); w=1 if i%4 in((0,1) if j%4<2 else (2,3)) else -1
                    p=up(at(a,f_),f_); t=up(at(a+.01,f_),f_)-p; t/=np.linalg.norm(t); v=up(at(a,f_+.01),f_+.01)-p; v/=np.linalg.norm(v); nrm=np.cross(t,v); p=p+nrm*.03; V=np.array([p-t*s-v*w*s*.58,p+t*s-v*w*s*.58,p+v*w*s*1.15]); g.add(V,[[0,1,2] if w>0 else [0,2,1]],None,I['postdark'],.25)
    return C
def onewave_(plaza=6.4):
    mk=onewave(plaza=plaza)
    def make(S,g,fine):
        mk(S,g,fine); seacones(g,fine,plaza); h=plaza
        # garden on the great cone, with its white domes
        top=24.9
        for k,(x,y,r) in enumerate(((9,-5.5,4.4),(-5.5,-18,4.6),(12.5,-18.5,3.8),(3.5,-26,4.))):
            a=np.arange(14)*TAU/14; q=np.array([(x+r*np.cos(t)*(1+.35*np.cos(3*t+k)),y+r*np.sin(t)*(1+.25*np.cos(3*t+k))) for t in a])*.9+[.6,-1.5]; prism(g,q,top-.3,top+.35,'tideconcrete',top='lawn')
        for x,y,r in((1,-11,1.1),(5,-14,1.3),(8,-13,.9),(10,-15.5,1.),(3,-16,.8)): lathe(g,[(r*np.cos(t),r*np.sin(t)) for t in np.linspace(0,1.5,4)],10,I['cleanwhite'],c=(x,y,top),cap=False)
        # silver roof between the cones, the round skylight court and the plant box
        E=oval(14.5,15.5,22,(-13,-44),2.6); loft(g,[np.c_[E,np.full(22,2.)],np.c_[E,np.full(22,h+11.5)],np.c_[(E-[-13,-44])*.96+[-13,-44],np.full(22,h+13.)],np.c_[(E-[-13,-44])*.80+[-13,-44],np.full(22,h+14.)],np.c_[(E-[-13,-44])*.45+[-13,-44],np.full(22,h+14.6)]],'satinsteel',cap=(0,1),smooth=True)
        E=oval(20,18,20,(2,-44),2.2); prism(g,E,0,13.5,'tideconcrete',top='concrete'); E=oval(11,13,16,(-2,8),2.2); prism(g,E,0,15.5,'satinsteel',top='concrete')
        W=T((15.,26.,12.6),rz=-.45); box(g,(0,0,.5),(9.4,9.4,1.2),0,I['cleanwhite'],.5,T=W); [box(g,(x,0,1.15),(.08,9.4,.1),0,I['postgrey'],.5,T=W) for x in(-3,0,3)]
        box(g,(9,-37,h+12.5),(8.,6.,7.),0,I['slatepanel'],.5,T=T((0,0,0)))
        [lathe(g,[(.45,0),(.45,.05)],8,I['smokeglass'],c=(6.5+2*(i%3),-40.03,h+13+1.3*(i//3)),cap=True) for i in range(0)]
    F,N=both(make); return F,N,[pt('expogill',-29.5,14.,plaza+9.5),pt('expocone',34.,-18.,12.),pt('expowave',-36.5,-22.,plaza+8.9),pt('expogarden',4.,-15.,27.2)]
# ---------------------------------------------------------------- the stage and the white canopy round the basin
def stagedeck(a=24.,b=16.,z=1.5,rise=1.3):
    """floating stage: a low steel oval folded along its length. x is the long way"""
    def make(S,g,fine):
        n=40 if fine else 24; E=oval(a,b,n); k=E[:,1]*.16+0.; top=lambda x,y:z+rise*max(0.,1-(x/a)**2)**.5*max(0.,1-abs(y-.10*b*(1-(x/a)**2))/b)**.8
        prism(g,E*.94,-1.6,.5,'postdark'); loft(g,[np.c_[E*.97,np.full(n,.4)],np.c_[E,np.full(n,z-.25)],np.c_[E,np.full(n,z)]],'slatepanel')
        X=np.linspace(-1,1,33 if fine else 17); 
        for s in(-1,1):
            P=[]
            for x in X:
                w=b*np.sqrt(max(0.,1-x*x)); m=.10*b*(1-x*x); P.append([(x*a,m+(s*w-m)*t,z+rise*np.sqrt(max(0.,1-x*x))*(1-t)**.9) for t in np.linspace(0,1,6)])
            grid(g,np.array(P),I['greydeck'] if s>0 else I['slatepanel'],smooth=False,rnd=.5,flip=s<0)
        tube(g,[(x*a,.10*b*(1-x*x),z+rise*np.sqrt(max(0.,1-x*x))+.05) for x in X],.09,'postgrey',5)
        e=np.r_[E,E[:1]]*.985
        if fine:
            for i in range(0,n,2): rod(g,(*e[i],z-.1),(*e[i],z+.35),.05,'postgrey',4)
        box(g,(-a-.6,.6,z+.3),(3.2,2.2,1.2),0,I['postgrey'],.5)
    F,N=both(make); return F,N,[pt('expostage',0,-b*.6,z+1.2)]
def striped_gangway(l=28.,w=7.4,z0=1.4,z1=3.2):
    """gangway of three white bands between brown ones, going up along y"""
    S=H.Scene(); g=S.g('b'); k=w/7; n=12; Y=np.linspace(0,l,n+1); Z=np.linspace(z0,z1,n+1)
    for i in range(7): x=-w/2+i*k; grid(g,np.array([[(x,y,z),(x+k,y,z)] for y,z in zip(Y,Z)]),I['deckwood' if i%2==0 else 'cleanwhite'],smooth=False,rnd=.5,flip=True)
    for s in(-1,1):
        grid(g,np.array([[(s*w/2,y,z-.7),(s*w/2,y,z)] for y,z in zip(Y,Z)]),I['postgrey'],smooth=False,rnd=.5,flip=s>0)
        for h in(.55,1.05): tube(g,[(s*(w/2-.1),y,z+h) for y,z in zip(Y,Z)],.03,'satinsteel',4)
        [rod(g,(s*(w/2-.1),y,z),(s*(w/2-.1),y,z+1.05),.03,'satinsteel',4) for y,z in zip(Y,Z)]
    for y in np.arange(3,l,7): [lathe(g,[(.35,-3.),(.35,z0)],8,I['tideconcrete'],c=(x,y,0),cap=False) for x in(-w/3,w/3)]
    return S,None,[]
def _mesh(ring,step,holes=()):
    """points inside an outline joined into triangles"""
    from shapely.geometry import Polygon,Point; from scipy.spatial import Delaunay
    P=Polygon(ring,holes); E=[]
    for r in [P.exterior,*P.interiors]: E+=[r.interpolate(t).coords[0] for t in np.arange(0,r.length-.3*step,step)]
    x0,y0,x1,y1=P.bounds; q=P.buffer(-step*.55); G=[(x+(j%2)*step/2,y) for j,y in enumerate(np.arange(y0,y1,step*.87)) for x in np.arange(x0,x1,step) if q.contains(Point(x,y))]
    V=np.array(E+G); D=Delaunay(V).simplices; keep=[]
    for t in D:
        c=V[t].mean(0)
        if P.contains(Point(c)): a,b,d=V[t]; keep.append(list(map(int,t)) if (b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])>0 else list(map(int,t[::-1])))
    return P,V,keep
def ribboncanopy(ring,fold,high=((0,.5),(-30,3.6),(-60,5.8),(-150,6.0),(-190,4.6),(-226,1.1),(-281,.5)),panels=()):
    """the long white roof beside the basin: it rises out of the ground at the north, swells in the middle and runs out in two tails. ring: outline; fold: line of the step between its two bands, the upper band lies left of it; high: height along y; panels: middle, size and heading of solar fields"""
    from shapely.geometry import Point,LineString,Polygon
    from shapely.ops import split
    def make(S,g,fine):
        Y=np.array(high,float)[::-1]; step=3. if fine else 4.5; L=LineString(fold); parts=[q for q in split(Polygon(ring),L).geoms if q.area>20] if fold else [Polygon(ring)]; up=max(parts,key=lambda q:q.representative_point().x*-1) if len(parts)>1 else None
        for q in parts:
            lift=1.1 if q is up else 0.; P,V,F=_mesh(list(q.exterior.coords)[:-1],step); full=Polygon(ring).exterior
            def h(x,y): z=np.interp(y,Y[:,0],Y[:,1]); d=full.distance(Point(x,y)); k=min(1.,z/4.); return z+k*(.75*(1-np.exp(-d/2.2))+lift*np.clip(d/3.,0,1)*np.interp(y,[-112,-96,-40,-20],[0,1,1,0]))
            Z=np.array([h(*v) for v in V]); g.add(np.c_[V,Z],F,[V[f] for f in F],I['shellwhite' if 'shellwhite' in I else 'cleanwhite'],.5,True)
            if True:
                e=np.array(q.exterior.coords); e=np.array([LineString(e).interpolate(t).coords[0] for t in np.arange(0,LineString(e).length,step)]); e=np.r_[e,e[:1]]; ze=np.array([h(*v) for v in e]); t=np.minimum(.75,ze*.5); ccw=q.exterior.is_ccw; grid(g,np.stack([np.c_[e,ze-t],np.c_[e,ze]],1),I['cleanwhite'],smooth=False,rnd=.55,flip=not ccw); g.add(np.c_[V,np.maximum(Z-.9,.02)],[f[::-1] for f in F],[V[f[::-1]] for f in F],I['cleanwhite'],.35)
        P=Polygon(ring); inn=P.buffer(-4.2); 
        for q in getattr(inn,'geoms',[inn]):   # glazed rooms underneath
            if q.area<60: continue
            e=np.array(q.simplify(.8).exterior.coords)
            for a,b in zip(e[:-1],e[1:]):
                za,zb=(np.interp(v[1],Y[:,0],Y[:,1])-.1 for v in(a,b))
                if min(za,zb)<2.6: continue
                l=np.linalg.norm(b-a); t=(b-a)/l; n=np.r_[t[1],-t[0],0]; g.add([(*a,0),(*b,0),(*b,zb+.5),(*a,za+.5)],[[0,1,2,3] if q.exterior.is_ccw else [3,2,1,0]],None,I['smokeglass'],.4); m=max(1,int(l/2.4)); [rod(g,(*(a+(b-a)*k/m),0),(*(a+(b-a)*k/m),za+(zb-za)*k/m+.3),.06,'postgrey',4) for k in range(m)]
        col=LineString(P.buffer(-1.6).exterior.coords if P.buffer(-1.6).geom_type=='Polygon' else max(P.buffer(-1.6).geoms,key=lambda q:q.area).exterior.coords)
        for t in np.arange(0,col.length,7.5):
            x,y=col.interpolate(t).coords[0]; z=np.interp(y,Y[:,0],Y[:,1])
            if z>2.4: rod(g,(x,y,0),(x,y,z+.2),.16,'cleanwhite',8 if fine else 5)
        for x,y,w,l,a in panels:
            z=np.interp(y,Y[:,0],Y[:,1])+2.15; W=T((x,y,z),rz=np.radians(a)); box(g,(0,0,0),(w,l,.08),0,I['solarblue'],.35,T=W); [box(g,(0,v,.05),(w,.06,.04),0,I['satinsteel'],.5,T=W) for v in np.arange(-l/2+1.7,l/2,1.7)]; [box(g,(v,0,.05),(.06,l,.04),0,I['satinsteel'],.5,T=W) for v in np.arange(-w/2+2.,w/2,2.)]; [box(g,(v,u_,-.25),(.1,.1,.5),0,I['postgrey'],.5,T=W) for v in(-w/2+.5,w/2-.5) for u_ in np.arange(-l/2+.5,l/2,3.)]
    F,N=both(make); x,y=min(ring,key=lambda p:abs(p[1]+120)); return F,N,[pt('expocanopy',-97.,-125.,8.2)]
# ---------------------------------------------------------------- the tower made of two cement silos
def silotower(h=67.,r=9.1):
    """two joined silos with a harp of cables, a wall of polished plates, a row of organ pipes and a glass lift. The harp and the pipes look to the front; x runs along the two silos, which stand at x = -10.7 and 10.7"""
    c=10.7
    def make(S,g,fine):
        n=36 if fine else 20
        for x in(-c,c):
            A=np.arange(n)*TAU/n; prof=[(r,0.),(r,h-5.),(r+.35,h-4.8),(r+.35,h-3.2),(r,h-3.)]; R=[np.c_[x+q*np.cos(A),q*np.sin(A),np.full(n,z)] for q,z in prof]; loft(g,R,'wallpale',smooth=True,cap=(0,1))
            for k in range(0,n,2 if fine else 4): a=A[k]; rod(g,(x+(r+.03)*np.cos(a),(r+.03)*np.sin(a),8.),(x+(r+.03)*np.cos(a),(r+.03)*np.sin(a),h-5),.05,'pavewash',3)
        # crown: glazed gallery with a white rim over both silos
        E=np.r_[[(-c-(r+1.2)*np.sin(t),-(r+1.2)*np.cos(t)) for t in np.linspace(0,np.pi,13)],[(c+(r+1.2)*np.sin(t),(r+1.2)*np.cos(t)) for t in np.linspace(0,np.pi,13)]]; prism(g,E*.95,h-3.,h-.2,'smokeglass'); prism(g,E,h-.3,h+.9,'cleanwhite',top='cleanwhite',under='cleanwhite'); prism(g,E*.99,h-3.4,h-2.9,'cleanwhite',under='cleanwhite'); [rod(g,(*q*.955,h-3),(*q*.955,h-.2),.08,'cleanwhite',4) for q in np.array([p+(k-p)*t for p,k in zip(E,np.roll(E,-1,0)) for t in((0,.5) if fine else (0,))])]
        prism(g,oval(7.,5.,16,(2,1)),h+.9,h+3.2,'cleanwhite',top='cleanwhite')
        # the slanting mast on the right and the white beam that swings up to it from the left
        f=np.array([31.,-8.,0.]); t=np.array([14.5,-r-3.5,h+7.]); W=[]
        for k in np.linspace(0,1,9): p=f+(t-f)*k; w=1.9-.75*k; d=1.25-.45*k; W.append([p+[-w,-d,0],p+[w,-d,0],p+[w,d,0],p+[-w,d,0]])
        loft(g,W,'cleanwhite',cap=(0,1)); [grid(g,np.array([[q[0]+[0,-.02,.03],q[1]+[0,-.02,.03]],[q[0]+[0,-.02,-.03],q[1]+[0,-.02,-.03]]]),I['postgrey'],smooth=False,rnd=.5) for q in(np.array(w) for w in W[1:-1])]
        q0=np.array([-c-r-2.,-3.,h-23.]); C=[q0*(1-s)**2+2*s*(1-s)*np.array([-c+6.,-r-7.5,h-2.])+s*s*t for s in np.linspace(0,1,17)]; G=[]
        for i,p in enumerate(C): s=i/16; w=.85; u=np.array([0,0,1.]); G.append([p+[0,-.5,-w],p+[0,.5,-w],p+[0,.5,w],p+[0,-.5,w]])
        loft(g,G,'cleanwhite',cap=(1,1)); tube(g,[p+[0,1.5,-1.2] for p in C[1:-1]],.22,'cleanwhite',6); [rod(g,C[i]+[0,.4,-.5],C[i]+[0,1.5,-1.2],.10,'cleanwhite',4) for i in range(1,16)]; [rod(g,p+[0,1.5,-1.2],(np.clip(p[0],-c-4,c+4),-r+.4,p[2]-2.4),.10,'cleanwhite',4) for p in C[1:13:2]]
        for i in range(2,16):   # the strings
            p=C[i]; b=np.array([-14.+(i-2)*2.1,-7.-8.4*np.sin(np.clip((7.5+(i-2)*2.1)/51.5,0,1)*np.pi)**.8+.3,10.]); rod(g,p+[0,-.3,-.8],b,.045,'satinsteel',3)
        for z in(25.,38.,51.): k=z/(h+7); p=f+(t-f)*k; rod(g,p,(c+r*.9,-r*.45,z-.8),.20,'cleanwhite',6); rod(g,p+[0,0,3.],(c+r*.9,-r*.45,z-.8),.13,'cleanwhite',5)
        # curved wall of plates at the foot, and the pipes that stand on it
        m=25 if fine else 13; s=np.linspace(0,1,m); wall=np.c_[-21.5+51.5*s,-7.2-8.4*np.sin(s*np.pi)**.8-1.2*s]; hz=6.5+4.6*np.sin(np.clip(s*1.35,0,1)*np.pi)**1.0; grid(g,np.stack([np.c_[wall,np.zeros(m)],np.c_[wall,hz]],1),I['satinsteel'],smooth=True,rnd=.5); grid(g,np.stack([np.c_[wall,hz],np.c_[wall+[0,.6],hz]],1),I['satinsteel'],smooth=False,rnd=.5); back=wall*[1,0]+[0,-r*.55]; grid(g,np.stack([np.c_[wall+[0,.6],hz-.05],np.c_[back,hz-.05]],1),I['concrete'],smooth=False,rnd=.5)
        if fine:
            for z in np.arange(1.2,11,1.2): L=[(*p+np.array([0,-.02]),z) for p,q in zip(wall,hz) if z<q]; tube(g,L,.018,'postgrey',3) if len(L)>1 else None
            for p,q in zip(wall[::1],hz[::1]): rod(g,(p[0],p[1]-.02,0),(p[0],p[1]-.02,q),.018,'postgrey',3)
        for i in range(44):
            k=.14+.80*i/43; x,y=np.interp(k,s,wall[:,0]),np.interp(k,s,wall[:,1])+.35; z0=np.interp(k,s,hz); z1=z0+3.2+9.2*(i/43)**1.15; ns=8 if fine else 5; lathe(g,[(.20,0),(.20,z1-z0-1.5)],ns,I['polishsteel'],c=(x,y,z0),cap=False); lathe(g,[(.20,z1-z0-1.5),(.15,z1-z0-1.3),(.15,z1-z0-.5),(.21,z1-z0-.35),(.21,z1-z0)],ns,I['copperpaint' if 'copperpaint' in I else 'ringbronze'],c=(x,y,z0),cap=False)
        prism(g,[(-c-r-2,-r+1.),(c+r+9,-r+1.),(c+r+7,r+3),(-c-r-5,r+3)],0,5.2,'pavewash',top='concrete')
        # glass lift with open landings on the left
        x,y=-c-r-1.9,-2.4; 
        for dx in(-1.5,1.5):
            for dy in(-1.5,1.5): rod(g,(x+dx,y+dy,0),(x+dx,y+dy,h-1.),.13,'satinsteel',5)
        box(g,(x,y,(h-1)/2),(2.7,2.7,h-1),0,I['clearpane'],.4); lathe(g,[(1.9,0),(1.9,2.2),(1.2,3.)],14,I['satinsteel'],c=(x,y,h-1.5))
        for z in np.arange(5.,h-3,3.2):
            box(g,(x-.2,y-2.3,z),(3.6,1.5,.16),0,I['postgrey'],.5)
            if fine: [rod(g,(x-2+q,y-3.05,z),(x-2+q,y-3.05,z+1.1),.03,'satinsteel',4) for q in np.linspace(0,3.6,5)]; rod(g,(x-2.,y-3.05,z+1.1),(x+1.6,y-3.05,z+1.1),.035,'satinsteel',4)
            rod(g,(x-2.,y-3.0,z),(x+1.6,y-3.,z+3.2),.06,'satinsteel',4)
    F,N=both(make); return F,N,[pt('exposky',c,-r-.5,h*.72),pt('expoharp',-2.,-r-7.,h*.80),pt('exporgan',6.,-16.5,16.5)]
# ---------------------------------------------------------------- the international hall
def _round(q,r):
    from shapely.geometry import Polygon
    p=(q if hasattr(q,'buffer') else Polygon(q)); p=p.buffer(0); p=max(p.geoms,key=lambda k:k.area) if hasattr(p,'geoms') else p; b=p.buffer(-r).buffer(r,quad_segs=5); b=max(b.geoms,key=lambda k:k.area) if hasattr(b,'geoms') else b; return b.simplify(.12) if b.area>.6*p.area else p
def _ccw(p): e=np.array(p.exterior.coords)[:-1]; return e if p.exterior.is_ccw else e[::-1]
def intlhall(blocks,bands,domes,shells,street,court=(),h=17.5,glaze=(),sign=None):
    """hall of rounded metal-clad blocks under ribbed white roofs. blocks: [outline, height]; bands: outline, heading of its ribs and the number of ribs for the raised white ribbons; domes: bulging skylights [x,y,length,width,heading]; shells: smooth white humps [outline]; street: [start, end, width, height] of the barrel-roofed arcade. World axes, heights from the floor"""
    from shapely.geometry import Polygon,LineString
    from shapely.ops import unary_union
    def make(S,g,fine):
        a,b=np.array(street[0],float),np.array(street[1],float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); w=street[2]; lane=Polygon([a+n*w/2-d*9,a-n*w/2-d*9,b-n*w/2+d*9,b+n*w/2+d*9]); hump=unary_union([Polygon(q) for q in shells]) if shells else Polygon()
        ribbon=unary_union([Polygon([*q[0][0],*q[0][1][::-1]]).buffer(0) for q in bands]) if bands else Polygon()
        for ring,z in blocks:
            P=Polygon(ring).buffer(0).difference(lane); P=max(P.geoms,key=lambda k:k.area) if hasattr(P,'geoms') else P; P=_round(P,6.); E=_ccw(P); n_=len(E)
            # wall: dark base, pale panels leaning out a little at the top, rounded shoulder
            N=_out(E); lay=[(-.35,0.),(-.35,3.9),(0.,4.1),(.35,z*.55),(.25,z-2.6),(-.35,z-1.2),(-1.5,z-.3),(-2.6,z)]
            R=[np.c_[E+N*o,np.full(n_,t)] for o,t in lay]; loft(g,R[:3],'smokeglass',smooth=False); loft(g,R[2:],'wallpale',smooth=True)
            if fine:
                for t in np.arange(4.1,z-1.,.95): o=np.interp(t,[4.1,z*.55,z-2.6,z-1.2],[0.,.35,.25,-.35])+.02; q=np.r_[E+N*o,(E+N*o)[:1]]; grid(g,np.stack([np.c_[q+np.r_[N,N[:1]]*.10,np.full(n_+1,t)],np.c_[q,np.full(n_+1,t+.16)]],1),I['cleanwhite'],smooth=False,rnd=.5); grid(g,np.stack([np.c_[q,np.full(n_+1,t-.07)],np.c_[q+np.r_[N,N[:1]]*.10,np.full(n_+1,t)]],1),I['postgrey'],smooth=False,rnd=.5)
            per=LineString(np.r_[E,E[:1]])
            for s in np.arange(0,per.length,7. if fine else 14.):
                x,y=per.interpolate(s).coords[0]; rod(g,(x,y,0),(x,y,4.),.16,'cleanwhite',5)
            top=Polygon(E+N*-2.5).buffer(0); F_,V=slab2d(top); g.add(np.c_[V,np.full(len(V),z-.02)],F_,[V[f] for f in F_],I['darkgranite'],.5)
            # white folded ribs lying on the roof
            th=ANG; u=np.array([np.cos(th),np.sin(th)]); v=np.array([-u[1],u[0]]); free=top.difference(ribbon.buffer(.6)).difference(hump.buffer(1.)); c=np.array(top.centroid.coords[0]); ext=max(np.abs((E-c)@v)); 
            for k in np.arange(-ext+1.2,ext,RIB):
                seg=LineString([c+v*k-u*200,c+v*k+u*200]).intersection(free.buffer(-.9))
                for l in getattr(seg,'geoms',[seg]):
                    if l.length<5: continue
                    A=np.array(l.coords); gableribs(g,A[0],A[-1],RIB*.62,z,1.05,fine)
        for ring,z,k in bands: ribbonroof(g,ring,z,k,fine)
        for x,y,l,w_,a_,z in domes: blister(g,x,y,l,w_,a_,z,fine)
        for q in shells: humproof(g,q,h-1.,3.4,fine)
        arcade(g,a,b,w,street[3],fine)
    F,N=both(make); return F,N,[pt('expohall',*(np.array(street[0])+[0,0]),street[3]+1.5),pt('exporibbon',*np.array(np.mean(bands[0][0][0],0)),h+3.2)]
ANG=np.radians(55.5); RIB=3.3
def _out(E): a=np.roll(E,1,0); b=np.roll(E,-1,0); t=b-a; n=np.c_[t[:,1],-t[:,0]]; return n/np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None]
def slab2d(p):
    """triangles of an outline with its holes, and the points they use"""
    if p.geom_type!='Polygon': p=max(p.geoms,key=lambda k:k.area)
    F,V=tri(_ccw(p),[np.array(r.coords)[:-1] for r in p.interiors]); V=np.asarray(V,float)[:,:2]; F=[list(map(int,f)) for f in F]
    return [f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])>0 else f[::-1] for f in F],V
def gableribs(g,a,b,w,z,t,fine):
    """one white folded rib on a flat roof"""
    d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])*w/2; P=lambda q,o,h_:(*(q+n*o),z+h_); pro=[(-1,0),(-1,.28),(-.25,t),(.25,t),(1,.28),(1,0)]; grid(g,np.array([[P(a,o,k) for o,k in pro],[P(b,o,k) for o,k in pro]]),I['cleanwhite'],smooth=False,rnd=.5,flip=False); 
    for q,f in((a,1),(b,0)): V=[P(q,o,k) for o,k in pro]; g.add(V,[list(range(6))[::-1] if f else list(range(6))],None,I['cleanwhite'],.5)
def ribbonroof(g,ring,z,k,fine):
    """raised white ribbon: ribs that follow its two long edges, spread where it widens. ring: [left edge, right edge]"""
    from shapely.geometry import LineString
    A,B=(LineString(q) for q in ring); m=28 if fine else 16; s=np.linspace(0,1,m); P=np.array([A.interpolate(t,normalized=True).coords[0] for t in s]); Q=np.array([B.interpolate(t,normalized=True).coords[0] for t in s]); zz=z+1.0*np.sin(s*np.pi)**.5
    for i in range(k):
        u0,u1=(i+.07)/k,(i+.93)/k; um=(u0+u1)/2; pr=[(u0,-.75),(u0,.10),(um-.16/k,.62),(um+.16/k,.62),(u1,.10),(u1,-.75)]; G=np.stack([np.c_[P*(1-u)+Q*u,zz+o] for u,o in pr],1); grid(g,G,I['cleanwhite'],smooth=False,rnd=.5,flip=_hand(P,Q)); grid(g,G[:,[5,0]],I['satinsteel'],smooth=False,rnd=.3,flip=_hand(P,Q))
    for t in range(2,m-1,4 if fine else 5): q=[(*(P[t]*(1-u)+Q[t]*u),zz[t]+.72) for u in(0,1)]; rod(g,*q,.14,'cleanwhite',5)
def _hand(P,Q): d=P[1]-P[0]; w=Q[0]-P[0]; return bool(d[0]*w[1]-d[1]*w[0]<0)
def blister(g,x,y,l,w,a,z,fine):
    """skylight like a stretched drop under a pale membrane with a net of thin bars"""
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); n=18 if fine else 12; k=5 if fine else 4; R=[]; A=np.arange(n)*TAU/n
    for j in range(k): q=np.sin((1-j/k)*np.pi/2)**.8 if j else 1.; hh=(3.2)*np.sin(j/k*np.pi/2); X=l/2*q*np.cos(A)*(1+.18*np.cos(A)); Y=w/2*q*np.sin(A)*(1-.22*np.cos(A)); R.append(np.c_[x+X*c-Y*s,y+X*s+Y*c,np.full(n,z+hh)])
    R.append(np.repeat([[x,y,z+3.3]],n,0)); loft(g,R,'shellcream' if 'shellcream' in I else 'pavewash',smooth=True)
    if fine: [tube(g,[r[i]+[0,0,.06] for r in R],.05,'postgrey',3) for i in range(0,n,2)]; [tube(g,np.r_[r,r[:1]]+[0,0,.06],.05,'postgrey',3) for r in R[1:-1:2]]
def humproof(g,ring,z,rise,fine):
    """smooth white shell over a rounded room"""
    from shapely.geometry import Polygon
    P=_round(ring,5.); E=_ccw(P); N=_out(E); c=E.mean(0); R=[np.c_[E,np.full(len(E),4.)],np.c_[E,np.full(len(E),z)]]
    for t in(.06,.16,.32,.55,.8): R.append(np.c_[E+(c-E)*t,np.full(len(E),z+rise*np.sin(min(1,t*1.5)*np.pi/2)**.7)])
    R.append(np.repeat([[*c,z+rise]],len(E),0)); loft(g,R[:2],'wallpale',smooth=True); loft(g,R[1:],'cleanwhite',smooth=True)
def arcade(g,a,b,w,h,fine):
    """barrel roof of white slats on arched ribs over the walk between the halls, open at both ends"""
    L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); m=int(L/5.2); k=17 if fine else 9; A=np.linspace(0,np.pi,k)
    pos=lambda s,t,o=0.:np.r_[a+d*s+n*((w/2+o)*np.cos(t)),h-7.+(7.+o)*np.sin(t)]
    half=lambda o:np.array([[pos(s,t,o) for t in A] for s in(0,L)]); grid(g,half(0.),I['milkroof' if 'milkroof' in I else 'cleanwhite'],smooth=True,rnd=.5,flip=True); grid(g,half(-.25),I['satinsteel'],smooth=True,rnd=.3)
    for i in range(m+1): s=L*i/m; tube(g,[pos(s,t,.22) for t in A],.26,'cleanwhite',5 if fine else 4); tube(g,[pos(s,t,-.9) for t in A],.16,'cleanwhite',4) if fine else None
    for t in A[1:-1]: rod(g,pos(0,t,.25),pos(L,t,.25),.13,'cleanwhite',4)
    if fine:
        for t in np.linspace(0,np.pi,2*k-1)[3:-3:2]: rod(g,pos(0,t,.2),pos(L,t,.2),.08,'cleanwhite',4)
    for f in(1,-1):   # inner fronts of the halls below the spring of the roof
        P=[(*(a+n*f*w/2),0),(*(b+n*f*w/2),0),(*(b+n*f*w/2),h-7.),(*(a+n*f*w/2),h-7.)]; face_(g,P,'satinsteel',(*(-n*f),0)); Q=[(*(a+n*f*(w/2-.06)),.1),(*(b+n*f*(w/2-.06)),.1),(*(b+n*f*(w/2-.06)),4.4),(*(a+n*f*(w/2-.06)),4.4)]; face_(g,Q,'smokeglass',(*(-n*f),0)); [rod(g,(*(a+d*s+n*f*(w/2-.4)),0),(*(a+d*s+n*f*(w/2-.4)),h-6.9),.24,'cleanwhite',6) for s in np.arange(0,L+1,L/m*2)]
    for q,e in((a,-1),(b,1)):   # arched mouths with a white rim
        C=[np.r_[q+n*((w/2+.5)*np.cos(t)),max(0.,h-7.+7.5*np.sin(t))] for t in np.linspace(0,np.pi,13)]; C=[np.r_[C[0][:2],0.],*C,np.r_[C[-1][:2],0.]]; tube(g,[c+np.r_[d*e*.3,0] for c in C],.55,'cleanwhite',6)
# ---------------------------------------------------------------- the other buildings round the basin
def aquarium(blocks,slots=()):
    """low dark blocks whose walls lean and end in a pale line, with long orange-framed slots of glass. blocks: [foot outline, height at each corner, lean of each corner (x,y)]"""
    def make(S,g,fine):
        for k,(ring,hh,lean,solar) in enumerate(blocks):
            q=np.array(ring,float); c=q if area(q)>0 else q[::-1]; o=1 if area(q)>0 else -1; hh=np.array(hh,float)[::o]; L=np.array(lean,float)[::o]; T_=c+L; n=len(c)
            for i in range(n):
                j=(i+1)%n; d=c[j]-c[i]; l=np.linalg.norm(d); m=max(1,int(l/(1.5 if fine else 6))); rows=int(hh.mean()/1.25) if fine else 3; V=[]; u=np.linspace(0,1,m+1); W=np.linspace(0,1,rows+1)
                lo=lambda t:np.r_[c[i]+(c[j]-c[i])*t,3.6]; hi=lambda t:np.r_[T_[i]+(T_[j]-T_[i])*t,hh[i]+(hh[j]-hh[i])*t]
                G=np.array([[lo(t)+(hi(t)-lo(t))*w for w in W] for t in u]); grid(g,G,I['slatepanel'],smooth=False,rnd=.35,flip=False)
                nr=np.r_[d[1],-d[0],0]/l
                if fine:
                    rng=np.random.default_rng(k*10+i)
                    for a in range(1,rows,1): p0,p1=G[0,a]+nr*.04,G[-1,a]+nr*.04; rod(g,p0,p1,.035,'postdark',3)
                    for a in range(m):
                        for b in range(rows):
                            if rng.random()<.20: e=.06; Q=[G[a,b],G[a+1,b],G[a+1,b+1],G[a,b+1]]; g.add([v+nr*e for v in Q],[[0,1,2,3]],None,I['darkgranite' if rng.random()<.5 else 'postgrey'],.5)
                for f0,f1,w0,w1 in [v[2:] for v in slots if v[0]==k and v[1]==(i if o==1 else n-1-i-1)%n]:
                    Q=[lo(f)+(hi(f)-lo(f))*w+nr*.10 for f,w in((f0,w0),(f1,w0),(f1,w1),(f0,w1))]; g.add(Q,[[0,1,2,3]],None,I['smokeglass'],.5); [rod(g,Q[a]+nr*.15,Q[(a+1)%4]+nr*.15,.32,'ringorange',4) for a in range(4)]; [rod(g,Q[0]+(Q[1]-Q[0])*t+nr*.05,Q[3]+(Q[2]-Q[3])*t+nr*.05,.07,'postgrey',4) for t in np.arange(0,1,2.4/max(3.,np.linalg.norm(Q[1]-Q[0])))]
                face_(g,[(*c[i],0),(*c[j],0),(*c[j],3.6),(*c[i],3.6)],'smokeglass',nr); [rod(g,(*(c[i]+d*t),0),(*(c[i]+d*t),3.6),.16,'postgrey',4) for t in np.arange(0,1,4./l)]
                rod(g,np.r_[T_[i],hh[i]+.1],np.r_[T_[j],hh[j]+.1],.28,'precast',4)
            z=hh-.5; tr,_=tri(T_); g.add(np.c_[T_,z],[list(map(int,f)) for f in tr],[T_[f] for f in tr],I['concrete'],.5)
            for x,y,w,l,a in solar:
                from scipy.interpolate import griddata
                zz=float(np.average(z,weights=1/np.maximum(1,np.linalg.norm(T_-[x,y],axis=1))))+.9; W=T((x,y,zz),rz=np.radians(a)); box(g,(0,0,0),(w,l,.10),0,I['solarblue'],.35,T=W); [box(g,(v,0,-.5),(.12,l*.9,.9),0,I['postgrey'],.5,T=W) for v in(-w*.3,w*.3)]
    F,N=both(make); q=np.array(blocks[0][0]); return F,N,[pt('expoaqua',*q.mean(0),max(blocks[0][1])+1)]
def whorlhall(ring,curl,h=14.,h2=21.):
    """square hall with a white band that curls over its roof, and a glass net bubble in the other corner. ring: outline of the base; curl: middle line of the band with heights"""
    def make(S,g,fine):
        prism(g,ring,0,h*.55,'wallpale',top='concrete'); q=np.array(ring,float); q=q if area(q)>0 else q[::-1]; 
        for a,b in zip(q,np.roll(q,-1,0)):
            d=b-a; l=np.linalg.norm(d); t=d/l; n=np.r_[t[1],-t[0],0]; face_(g,[np.r_[a+t*1.5,.3]+n*.08,np.r_[b-t*1.5,.3]+n*.08,np.r_[b-t*1.5,4.6]+n*.08,np.r_[a+t*1.5,4.6]+n*.08],'smokeglass',n); [rod(g,np.r_[a+t*s,.3]+n*.12,np.r_[a+t*s,4.6]+n*.12,.06,'satinsteel',4) for s in np.arange(1.5,l-1,2.4)]
        from scipy.interpolate import CubicSpline
        C=np.array(curl,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C[:,:2],axis=0),axis=1))]; f=CubicSpline(u,C); m=44 if fine else 24; P=f(np.linspace(0,u[-1],m)); D=np.gradient(P[:,:2],axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; N_=np.c_[-D[:,1],D[:,0]]
        w=P[:,3:4]; A=P[:,:2]-N_*w/2; B=P[:,:2]+N_*w/2; z=P[:,2]; G=np.stack([np.c_[A,z*0+.0],np.c_[A-N_*.3,z-1.2],np.c_[A,z],np.c_[B,z],np.c_[B+N_*.3,z-1.2],np.c_[B,z*0+.0]],1); grid(g,G,I['cleanwhite'],smooth=False,rnd=.5,flip=False)
        for k in(0,-1): face_(g,G[k],'cleanwhite',np.r_[D[k]*(1 if k else -1),0])
        if fine: [tube(g,np.c_[P[:,:2]+N_*(w*o),z+.04],.04,'postgrey',3) for o in(-.35,-.12,.12,.35)]
        inner=np.array([(-252,-20),(-249,-10),(-240,-6),(-231,-10),(-226,-22),(-222,-40),(-214,-56),(-212,-62),(-224,-58),(-238,-50),(-249,-36)],float); prism(g,inner,0,h*.72,'wallpale',top='darkgranite')
        # the bubble
        c=np.array([-197.,-45.]); a,b=19.,13.; rr=np.radians(-38); k=6 if fine else 4; n=24 if fine else 14; R=[]
        for j in range(k+1): p=j/k*np.pi/2; e=oval(a*np.cos(p)+.02,b*np.cos(p)+.02,n); e=np.c_[e[:,0]*np.cos(rr)-e[:,1]*np.sin(rr),e[:,0]*np.sin(rr)+e[:,1]*np.cos(rr)]+c; R.append(np.c_[e,np.full(n,h*.45+8.2*np.sin(p))])
        loft(g,R,'curtainglass',smooth=True)
        for j in range(k):
            for i in range(0,n,1 if fine else 2): rod(g,R[j][i],R[j+1][(i+1)%n],.07,'satinsteel',3); rod(g,R[j][i],R[j+1][(i-1)%n],.07,'satinsteel',3)
        prism(g,R[0][:,:2],h*.3,h*.47,'satinsteel')
    F,N=both(make); return F,N,[pt('expokorea',-238,-10,h+1.5)]
def sailtower(h=123.):
    """hotel shaped like a sail: a broad curved front of blue glass between two white frames that lean together towards the top. The sail faces the front, x along it"""
    def make(S,g,fine):
        floors=27 if fine else 14; k=17 if fine else 9; W=lambda t:(27.*(1-t)**.62+5.5*t**.5)   # half width
        cx=lambda t:10.*t**1.7; z=np.linspace(0,1,floors+1); X=np.linspace(-1,1,k); bow=lambda x,t:-5.5*(1-x*x)*(1-.45*t)
        y0,y1=-9.,9.; top=h*1.; F_=np.array([[(cx(t)+x*W(t),y0*(1-.35*t)+bow(x,t),9+t*(top-9)) for t in z] for x in X]); B=np.array([[(cx(t)+x*W(t),y1*(1-.45*t),9+t*(top-9)) for t in z] for x in X]); grid(g,F_,I['azureglass'],smooth=True,rnd=.5,flip=False); grid(g,B,I['azureglass'],smooth=True,rnd=.5,flip=True)
        for G,o in((F_,-1),(B,1)):
            for j in range(0,floors+1): tube(g,[p+np.array([0,o*.08,0]) for p in G[:,j]],.16,'cleanwhite',4)
            for i in range(0,k,2 if fine else 4): tube(g,[p+np.array([0,o*.08,0]) for p in G[i]],.10,'satinsteel',4)
        for e,s in((0,-1),(-1,1)):
            m=np.linspace(0,1,4); grid(g,np.array([F_[e]*(1-t)+B[e]*t for t in m]),I['cleanwhite'],smooth=False,rnd=.5,flip=s>0); q=[np.r_[p[0]+s*.5,(p[1]+b[1])/2,p[2]] for p,b in zip(F_[e],B[e])]; R=[[v+np.array([-.9,-(abs(b[1]-p[1])/2+1.1),0]),v+np.array([.9,-(abs(b[1]-p[1])/2+1.1),0]),v+np.array([.9,abs(b[1]-p[1])/2+.8,0]),v+np.array([-.9,abs(b[1]-p[1])/2+.8,0])] for v,p,b in zip(q,F_[e],B[e])]
            tip=R[-1]; R.append([v+np.array([-s*2.,1.,9. if s>0 else 2.]) for v in tip]); loft(g,R,'cleanwhite',cap=(1,1))
            if fine: [rod(g,R[j][0 if s<0 else 1],R[j][3 if s<0 else 2],.1,'postgrey',4) for j in range(1,floors,1)]
    F,N=both(make); return F,N,[pt('expohotel',0,-14,h*.55)]
def hotelbase(ring,h=14.):
    """podium of the hotel: white frames over dark glass, a terrace with planting and a pool on top"""
    def make(S,g,fine):
        q=np.array(ring,float); q=q if area(q)>0 else q[::-1]; prism(g,q,0,h,'smokeglass',top='concrete')
        for a,b in zip(q,np.roll(q,-1,0)):
            d=b-a; l=np.linalg.norm(d); t=d/l; n=np.r_[t[1],-t[0]]; 
            for z in(4.8,9.4,h+.3): p0,p1=a+n*.5,b+n*.5; m=(p0+p1)/2; box(g,(*m,z),(l+1.,1.1,1.0),0,I['cleanwhite'],.5,T=T((*m,z),rz=np.arctan2(t[1],t[0]))@T((-m[0],-m[1],-z)))
            [box(g,(0,0,h/2),(.7,.9,h),0,I['cleanwhite'],.5,T=T((*(a+t*s+n*.45),0),rz=np.arctan2(t[1],t[0]))) for s in np.arange(0,l+.1,l/max(1,round(l/8.)))]
            if fine: [rod(g,np.r_[a+t*s+n*.06,.1],np.r_[a+t*s+n*.06,h],.05,'satinsteel',4) for s in np.arange(1,l,1.6)]
    F,N=both(make); return F,N,[]
def tentrow(path,w=8.,bay=8.,h=4.4):
    """row of white pointed canopies along a walk, each on four thin posts. path in place axes"""
    def make(S,g,fine):
        C,D,N=_along(path,bay); Q=(C[1:]+C[:-1])/2; k=5 if fine else 3; u=np.linspace(-1,1,k*2-1)
        for c,d,n in zip(Q,D[:-1],N[:-1]):
            G=np.array([[np.r_[c+d*x*bay/2*.97+n*y*w/2*(1-.07*(1-x*x)),h-.9+1.9*(1-max(abs(x),abs(y)))**1.35] for y in u] for x in u]); grid(g,G,I['milkroof'],smooth=True,rnd=.5,flip=True)
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): q=c+d*x*bay/2*.94+n*y*w/2*.94; rod(g,(*q,0),(*q,h-.85),.07,'cleanwhite',5 if fine else 3)
    F,N_=both(make); return F,N_,[]
def bigsail(pts,mast=9.):
    """one large white sail stretched between tall leaning masts. pts: corners [x,y,z]"""
    def make(S,g,fine):
        P=np.array(pts,float); c=P.mean(0); c=np.r_[c[:2],max(P[:,2])*.62+2.]; n=len(P); m=6 if fine else 3; V=[]
        for i in range(n):
            a,b=P[i],P[(i+1)%n]; E=np.array([a+(b-a)*t+np.r_[(c-(a+b)/2)[:2]*.42*4*t*(1-t),-.4*4*t*(1-t)] for t in np.linspace(0,1,m+1)]); G=np.array([[e+(c-e)*t+np.r_[0,0,-1.6*t*(1-t)] for t in np.linspace(0,1,m+1)] for e in E]); grid(g,G,I['cleanwhite'],smooth=True,rnd=.5)
        for p in P: o=(p-c)[:2]/np.linalg.norm((p-c)[:2]); rod(g,(*(p[:2]+o*.6),0),p+np.r_[o*.3,.4],.13,'cleanwhite',6); rod(g,p+np.r_[o*.3,.3],(*(p[:2]+o*4.),0),.03,'satinsteel',3)
    F,N=both(make); return F,N,[]
def tentarc(c,r0,r1,a0,a1,n,h=5.2):
    """half ring of white peaked canopies round a small square"""
    def make(S,g,fine):
        A=np.radians(np.linspace(a0,a1,n+1)); k=6 if fine else 4
        for a,b in zip(A[:-1],A[1:]):
            G=np.array([[(c[0]+(r0+(r1-r0)*v)*np.cos(a+(b-a)*u),c[1]+(r0+(r1-r0)*v)*np.sin(a+(b-a)*u),h+1.5*(1-abs(2*u-1))**1.5*(.4+.6*v)+.5*np.sin(v*np.pi)) for v in np.linspace(0,1,k)] for u in np.linspace(0,1,k+1)]); grid(g,G,I['milkroof'],smooth=True,rnd=.5,flip=True); [rod(g,(c[0]+r*np.cos(a),c[1]+r*np.sin(a),0),(c[0]+r*np.cos(a),c[1]+r*np.sin(a),h),.09,'cleanwhite',5) for r in(r0+.5,r1-.5)]
    F,N=both(make); return F,N,[]
def peakfield(ring,peaks,low=3.2,posts=True):
    """one wide white tent drawn up to several points over an outline with pointed corners. peaks: [x, y, height, spread]"""
    def make(S,g,fine):
        P_,V,F=_mesh(ring,1.7 if fine else 3.4); E=np.array(ring,float); from_=np.array([P_.exterior.distance(__import__('shapely.geometry',fromlist=['Point']).Point(*v)) for v in V]); up=lambda v:max([0]+[(h-low)*np.clip(1-np.hypot(v[0]-x,v[1]-y)/r,0,1)**1.7 for x,y,h,r in peaks]); Z=np.array([low+min(1.,d/3.)*.6+min(1.,d/2.)*up(v) for v,d in zip(V,from_)]); g.add(np.c_[V,Z],F,[V[f]*.3 for f in F],I['milkroof'],.5,smooth=True)
        [rod(g,(*q,0),(*q,low),.09,'cleanwhite',5) for q in E]; [rod(g,(x,y,0),(x,y,h+.5),.14,'cleanwhite',6) for x,y,h,_ in peaks]
    F,N_=both(make); return F,N_,[]
# ---------------------------------------------------------------- shores, walks and bridges
def _along(P,step):
    """points every `step` along a line, the direction at each and the side to the right of it"""
    P=np.asarray(P,float); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(1,int(round(u[-1]/step))); t=np.linspace(0,u[-1],n+1); C=np.c_[np.interp(t,u,P[:,0]),np.interp(t,u,P[:,1])]; D=np.gradient(C,axis=0) if n>1 else np.repeat([P[-1]-P[0]],2,0); D/=np.maximum(np.linalg.norm(D,axis=1),1e-6)[:,None]; return C,D,np.c_[D[:,1],-D[:,0]]
def _block(k):
    """one rough quarry stone about a metre across"""
    r=np.random.default_rng(40+k); m=M(); V=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*.5; V=V*r.uniform(.72,1.1,(8,3)); V=np.r_[V,[[0,0,.62],[.62,0,0],[-.6,.05,0],[0,.6,.05],[0,-.62,0]]]*[1,.85,.68]
    from scipy.spatial import ConvexHull
    h=ConvexHull(V); F=[]
    for t,e in zip(h.simplices,h.equations): a,b,c=V[t]; F.append(list(map(int,t)) if np.dot(np.cross(b-a,c-a),e[:3])>0 else list(map(int,t[::-1])))
    m.add(V,F,[V[f][:,:2]*.5 for f in F],I[('stone','greygravel','tidestone','stone')[k%4]],.5); return m
def rockshore(line,top=4.6,out=5.2,wall=1.05,rail=True,seed=1,size=.95):
    """guarded shore: loose quarry stone against the foot of a white sea wall with a rail on it, green with weed near the water. line: top edge of the stones, the sea to its right; top: height of the ground behind"""
    def make(S,g,fine):
        C,D,N=_along(line,1.6 if fine else 4.); n=len(C); z1=top-.9; prof=[(0.,z1),(out*.5,z1*.52),(out,-.3),(out+1.6,-2.2)]; grid(g,np.stack([np.c_[C+N*o,np.full(n,z)] for o,z in prof],1),I['tidestone'],smooth=False,rnd=.4,flip=True)
        grid(g,np.stack([np.c_[C+N*.02,np.full(n,z1-.5)],np.c_[C+N*.02,np.full(n,top+wall*.45)],np.c_[C-N*.33,np.full(n,top+wall*.45)],np.c_[C-N*.33,np.full(n,top-.3)]],1),I['wallpale'],smooth=False,rnd=.55,flip=True)
        if rail:
            for h in(.78,1.05): tube(g,[(*p,top+h) for p in C-N*.16],.03,'satinsteel',4)
            [rod(g,(*p,top+wall*.45),(*p,top+1.05),.05,'wallpale',4) for p in (C-N*.16)[::1 if fine else 2]]
        if fine:
            for k in range(6): S.lib[f'qs{k}']=('m',_block(k))
            r=np.random.default_rng(seed); J=[[] for _ in range(6)]; C,D,N=_along(line,size*.62)
            for c,d,m in zip(C,D,N):
                for o in np.arange(.15,out+.7,size*.60):
                    q=c+m*(o+r.uniform(-.25,.25))+d*r.uniform(-.25,.25); z=np.interp(o,[p[0] for p in prof],[p[1] for p in prof]); e=size*r.uniform(.72,1.35); J[r.integers(6)].append(T((*q,z+.10*e),r.uniform(0,TAU),r.uniform(-.5,.5),r.uniform(-.5,.5),e))
            [S.put(f'qs{k}',j) for k,j in enumerate(J) if j]
        C,D,N=_along(line,2.4); w=[(out*.80,z1*.16+.30),(out*.92,.28),(out+.35,-.25)]; r=np.random.default_rng(seed+9)
        grid(g,np.stack([np.c_[C+N*(o+.1)+r.uniform(-.15,.15,(len(C),1))*N,np.full(len(C),z)+r.uniform(0,.1,len(C))] for o,z in w],1),I['mossrock'],smooth=False,rnd=.5,flip=True)
    F,N_=both(make); q=line[len(line)//2]; return F,N_,[]
def drape(spots,layers=(),walls=(),stools=(),step=2.6):
    """sloping ground by the basin with its paving: spots [x,y,z] give the height; layers: [outline, material, lift]; walls: [line, height, thickness, material]; stools: rows of round seats [line, colour]"""
    from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    A=np.array(spots,float); f0=LinearNDInterpolator(A[:,:2],A[:,2]); f1=NearestNDInterpolator(A[:,:2],A[:,2])
    def h(P): P=np.asarray(P,float); z=f0(P); return np.where(np.isnan(z),f1(P),z)
    def make(S,g,fine):
        for ring,mat,lift in layers: P_,V,F=_mesh(ring,step if fine else step*1.7); Z=h(V)+lift; V3=np.c_[V,Z]; g.add(V3,F,[V[f]*.5 for f in F],I[mat],.55)
        for line,z,t,mat in walls:
            C,D,N=_along(line,2.); Z=h(C); grid(g,np.stack([np.c_[C+N*t/2,Z-.8],np.c_[C+N*t/2,Z+z],np.c_[C-N*t/2,Z+z],np.c_[C-N*t/2,Z-.8]],1),I[mat],smooth=False,rnd=.5,flip=True); [face_(g,[(*(C[k]+N[k]*t/2),Z[k]-.8),(*(C[k]+N[k]*t/2),Z[k]+z),(*(C[k]-N[k]*t/2),Z[k]+z),(*(C[k]-N[k]*t/2),Z[k]-.8)],mat,(*(D[k]*(1 if k else -1)),0)) for k in(0,-1)]
        for line,mat in stools:
            C,D,N=_along(line,1.55); Z=h(C)
            if fine:
                m=M(); lathe(m,[(.30,0),(.32,.36),(.26,.43)],8,I[mat],smooth=True); S.lib['expostool_'+mat]=('m',m); S.put('expostool_'+mat,[T((*p,z+.05)) for p,z in zip(C,Z)])
            else: [lathe(g,[(.30,0),(.32,.42)],4,I[mat],c=(*p,z)) for p,z in zip(C[::1],Z[::1])]
    F,N_=both(make); return F,N_,[]
def expofloor(layers):
    """paving laid edge to edge on level ground. layers: [outline, material, holes]"""
    from shapely import segmentize,constrained_delaunay_triangles; from shapely.geometry import Polygon
    S=H.Scene(); g=S.g('b')
    for ring,mat,holes in layers:
        P_=segmentize(Polygon(ring,holes).buffer(0),9.); V=[]; F=[]
        for t in constrained_delaunay_triangles(P_).geoms: F.append([len(V),len(V)+1,len(V)+2]); V+=list(t.exterior.coords)[:3]
        V,k=np.unique(np.round(np.array(V),2),axis=0,return_inverse=True); k=k.ravel(); F=[[int(k[i]) for i in f] for f in F]; F=[f for f in F if len(set(f))==3]
        V=np.asarray(V,float)[:,:2]; F=[k if np.cross(V[k[1]]-V[k[0]],V[k[2]]-V[k[0]])>0 else k[::-1] for k in F]; g.add(np.c_[V,np.zeros(len(V))],F,[V[k] for k in F],I[mat],.55)
    return S,None,[]
def waterwalk(line,w=1.7,z=.9,posts=5.,marks=(),rings=()):
    """low walk that runs through the shallow water along the shore, a brown rail with thin wires on its sea side. line: its middle, the sea to the right; marks: tall marker poles in the water [x,y]; rings: lifebuoys [x,y]"""
    def make(S,g,fine):
        C,D,N=_along(line,2.); n=len(C); Z=np.full(n,z); grid(g,np.stack([np.c_[C+N*w/2,Z-1.6],np.c_[C+N*w/2,Z],np.c_[C-N*w/2,Z],np.c_[C-N*w/2,Z-1.6]],1),I['tideconcrete'],smooth=False,rnd=.5,flip=True); grid(g,np.stack([np.c_[C+N*(w/2-.25),Z+.03],np.c_[C-N*(w/2-.08),Z+.03]],1),I['deckwood'],smooth=False,rnd=.5,flip=True)
        e=C+N*(w/2-.14); tube(g,[(*p,z+1.05) for p in e],.055,'deckwood',5); [tube(g,[(*p,z+q) for p in e],.012,'cleanwhite',3) for q in((.2,.34,.48,.62,.76,.9) if fine else (.5,))]; P=_along(e,posts*.5)[0]; [box(g,(*p,z+.52),(.09,.09,1.05),0,I['deckwood'],.5) for p in P]
        for x,y in marks: rod(g,(x,y,-2),(x,y,3.6),.06,'cleanwhite',5); lathe(g,[(.10,3.45),(.13,3.5),(.13,3.75),(.02,3.85)],6,I['postred'],c=(x,y,0))
        for x,y in rings:
            k=int(np.argmin(np.linalg.norm(e-[x,y],axis=1))); c=np.r_[e[k]-N[k]*.1,z+.62]; A=np.linspace(0,TAU,15 if fine else 9); tube(g,[c+np.r_[D[k]*.33*np.cos(t),.33*np.sin(t)] for t in A],.075,'ringorange',6 if fine else 4)
    F,N_=both(make); return F,N_,[]
def pilebridge(a,b,w=14.,za=5.,zb=4.8,rows=9,piles=6,strip=None):
    """broad low bridge on rows of round piles: pale paving with a dark deck along one side, thick edge beams and steel rails with bent lamps"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); P=lambda s,o,z:np.r_[a+d*s+n*o,z]; zt=lambda s:za+(zb-za)*s/L+.5*np.sin(np.pi*s/L)
    def make(S,g,fine):
        m=14 if fine else 7; X=np.linspace(0,L,m+1); w2=w/2; k=-w2+w*(strip or .22)
        for o0,o1,mat in((-w2,k,'deckwood'),(k,w2,'plazastone')): grid(g,np.array([[P(s,o0,zt(s)),P(s,o1,zt(s))] for s in X]),I[mat],smooth=False,rnd=.5,flip=False)
        for o in(-w2,w2):
            q=.35*np.sign(o); grid(g,np.array([[P(s,o-q,zt(s)+.22),P(s,o+q*.3,zt(s)+.22),P(s,o+q*.3,zt(s)-.95),P(s,o-q*2.5,zt(s)-.95)] for s in X]),I['wallpale'],smooth=False,rnd=.5,flip=o<0)
            for h in(.55,.8,1.1): tube(g,[P(s,o-q*.3,zt(s)+.22+h) for s in X],.035 if h<1 else .05,'satinsteel',4)
            [rod(g,P(s,o-q*.3,zt(s)+.2),P(s,o-q*.3,zt(s)+1.32),.04,'satinsteel',4) for s in np.arange(0,L+.1,2.2 if fine else 5.)]
            for s in np.arange(6,L-3,16.): h=zt(s); tube(g,[P(s,o-q*.6,h),P(s,o-q*.6,h+5.),P(s,o-q*1.4,h+6.3),P(s,o-q*4.,h+7.1)],.07,'satinsteel',5); box(g,P(s,o-q*4.4,h+7.08),(.5,.5,.10),0,I['postgrey'],.5)
        grid(g,np.array([[P(s,-w2+.9,zt(s)-.95),P(s,w2-.9,zt(s)-.95)] for s in X]),I['tideconcrete'],smooth=False,rnd=.4,flip=True)
        for s in np.linspace(5,L-5,rows):
            h=zt(s); ang=np.arctan2(n[1],n[0]); box(g,(0,0,0),(w-1.2,1.1,.9),0,I['tideconcrete'],.5,T=T(tuple(P(s,0,h-1.4)),rz=ang)); [lathe(g,[(.42,-3.),(.42,h-1.3)],9 if fine else 5,I['tideconcrete'],c=(*(a+d*s+n*o),0),cap=False) for o in np.linspace(-w2+1.4,w2-1.4,piles)]; [lathe(g,[(.47,-.6),(.47,.35)],7,I['mossrock'],c=(*(a+d*s+n*o),0),cap=False) for o in np.linspace(-w2+1.4,w2-1.4,piles)] if fine else None
    F,N_=both(make); return F,N_,[pt('expobridge',*((a+b)/2),max(za,zb)+2.2)]
def lowarch(a,b,w=10.,za=4.8,zb=4.8,rise=1.9,spans=3):
    """concrete bridge with a gently arched deck on wall piers, white parapet beams and a steel rail"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); P=lambda s,o,z:np.r_[a+d*s+n*o,z]; zt=lambda s:za+(zb-za)*s/L+rise*np.sin(np.pi*s/L)
    def make(S,g,fine):
        X=np.linspace(0,L,8*spans+1); zu=lambda s:zt(s)-.75-1.25*abs(np.cos(np.pi*s/L*spans))**3; w2=w/2
        grid(g,np.array([[P(s,-w2,zt(s)),P(s,w2,zt(s))] for s in X]),I['deckwood'],smooth=False,rnd=.5)
        for o in(-w2,w2): q=np.sign(o)*.3; grid(g,np.array([[P(s,o-q,zt(s)+.45),P(s,o+q*.4,zt(s)+.45),P(s,o+q*.4,zt(s)-.35),P(s,o-q*2,zu(s))] for s in X]),I['wallpale'],smooth=False,rnd=.5,flip=o<0); [tube(g,[P(s,o-q*.3,zt(s)+.45+h) for s in X],.04,'satinsteel',4) for h in(.35,.68)]; [rod(g,P(s,o-q*.3,zt(s)+.4),P(s,o-q*.3,zt(s)+1.13),.035,'satinsteel',4) for s in np.arange(0,L,1.9 if fine else 4.)]
        grid(g,np.array([[P(s,-w2+.6,zu(s)),P(s,w2-.6,zu(s))] for s in X]),I['tideconcrete'],smooth=False,rnd=.4,flip=True)
        for j in range(spans+1): s=min(max(L*j/spans,.8),L-.8); box(g,(0,0,0),(w-1.6,1.5,zu(s)+3.1),0,I['tideconcrete'],.5,T=T(tuple(P(s,0,(zu(s)-3.)/2)),rz=np.arctan2(n[1],n[0])))
    F,N_=both(make); return F,N_,[pt('expoarch',*((a+b)/2),zt(L/2)+1.2)]
def roundpier(r=10.,z=2.6,link=(-10.,6.,-31.,18.)):
    """round white landing on piles with a narrow gangway to the shore"""
    def make(S,g,fine):
        n=28 if fine else 16; E=oval(r,r,n); prism(g,E,z-1.,z,'wallpale',top='plazastone',under='tideconcrete'); prism(g,E*.55,z-.02,z+.03,'greydeck',top='greydeck')
        for h in(.55,1.05): tube(g,np.r_[np.c_[E*.97,np.full(n,z+h)],[[*(E[0]*.97),z+h]]],.04,'satinsteel',4)
        [rod(g,(*q*.97,z),(*q*.97,z+1.05),.04,'satinsteel',4) for q in E]; [lathe(g,[(.5,-3),(.5,z-.9)],8,I['tideconcrete'],c=(*q*.7,0),cap=False) for q in E[::max(1,n//8)]]
        x0,y0,x1,y1=link; a,b=np.array([x0,y0]),np.array([x1,y1]); l=np.linalg.norm(b-a); d=(b-a)/l; m=np.array([-d[1],d[0]])*1.3; c=(a+b)/2; box(g,(0,0,0),(l+1,2.6,.5),0,I['wallpale'],.5,T=T((*c,z+.9),rz=np.arctan2(d[1],d[0]),ry=0)); 
        for q in(m,-m): [rod(g,(*(a+q),z+1.15+h),(*(b+q),z+1.15+h),.04,'satinsteel',4) for h in(.5,1.)]; [rod(g,(*(a+d*s+q),z+1.1),(*(a+d*s+q),z+2.15),.035,'satinsteel',4) for s in np.arange(0,l,2.)]
    F,N_=both(make); return F,N_,[]
def roundstation(r=19.,h=17.,wing=((18.,-6.),(34.,-9.),(52.,-16.),(68.,-22.))):
    """railway station at the gate of the grounds: a drum of blue glass under a thin white rim and a low wing behind a curved white net"""
    def make(S,g,fine):
        n=36 if fine else 18; E=oval(r,r,n); k=7 if fine else 4; R=[np.c_[E*(1+.05*j/k),np.full(n,h*j/k)] for j in range(k+1)]; loft(g,R,'azureglass',smooth=True)
        for q in R[1:]: tube(g,np.r_[q,q[:1]],.10,'satinsteel',4)
        for i in range(0,n,1 if fine else 2): tube(g,[q[i] for q in R],.08,'satinsteel',4)
        prism(g,E*1.16,h,h+.9,'cleanwhite',top='milkroof' if 'milkroof' in I else 'cleanwhite',under='cleanwhite'); prism(g,E*.45,h+.9,h+2.4,'satinsteel',top='concrete')
        C,D,N=_along(wing,2.2); m=len(C); z=9.+1.6*np.sin(np.linspace(0,np.pi,m)); w=11.; A=C+N*w*.5; B=C-N*w*.5; grid(g,np.stack([np.c_[A,z*0],np.c_[A+N*.8,z*.6],np.c_[A-N*.4,z],np.c_[B,z+.2],np.c_[B,z*0]],1),I['cleanwhite'],smooth=True,rnd=.5,flip=True)
        for j in(0,-1): face_(g,[(*A[j],0),(*(A[j]-N[j]*.4),z[j]),(*B[j],z[j]+.2),(*B[j],0)],'smokeglass',(*(D[j]*(1 if j else -1)),0))
        if fine:
            G=[[np.r_[A[i]+N[i]*(.10+.8*np.sin(t*np.pi*.62)),z[i]*t] for t in np.linspace(0,1,7)] for i in range(m)]
            for i in range(m-1):
                for t in range(6): rod(g,G[i][t],G[i+1][t+1],.045,'satinsteel',3); rod(g,G[i+1][t],G[i][t+1],.045,'satinsteel',3)
    F,N_=both(make); return F,N_,[pt('expostation',0,-r*1.05,h*.6)]
def platforms(roofs,h=6.2):
    """long flat platform roofs with a slot of daylight, on rows of Y posts. roofs: [start, end, width]"""
    def make(S,g,fine):
        for a,b,w in roofs:
            a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); box(g,(0,0,0),(L,w,1.),0,I['concrete'],.5,T=T((*((a+b)/2),.5),rz=np.arctan2(d[1],d[0])))
            for s in(-1,1): V=[a+n*s*.5,b+n*s*.5,b+n*s*w/2,a+n*s*w/2]; V=V if s<0 else V; q=np.array(V); prism(g,q,h,h+.35,'cleanwhite',top='roofpaint' if 'roofpaint' in I else 'milkroof',under='satinsteel')
            for t in np.arange(5,L-2,11.): c=a+d*t; rod(g,(*c,1.),(*c,h-1.6),.18,'cleanwhite',6); [rod(g,(*c,h-1.6),(*(c+n*s*w*.33),h),.11,'cleanwhite',5) for s in(-1,1)]
    F,N_=both(make); return F,N_,[]
MAKE=dict(expobigo=bigo,expofountain=fountainarcs,expowave=onewave_,expostagedeck=stagedeck,expogangway=striped_gangway,expocanopy=ribboncanopy,exposilos=silotower,expohall=intlhall,expoaqua=aquarium,expowhorl=whorlhall,exposail=sailtower,exposailbase=hotelbase,expotents=tentrow,expobigsail=bigsail,expotentarc=tentarc,expopeaks=peakfield,rockshore=rockshore,expodrape=drape,expofloor=expofloor,waterwalk=waterwalk,pilebridge=pilebridge,lowarch=lowarch,roundpier=roundpier,expostation=roundstation,expoplatforms=platforms)
