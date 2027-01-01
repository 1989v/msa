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
        n=36; E=oval(15.,11.4,n,p=2.25); K='drumgrey'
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
            t0,t1=E[i],E[i+1]; (r0,s0),(r1,s1)=sec(t0,ns),sec(t1,ns); R0,R1,Q0,Q1=P(t0,r0),P(t1,r1),P(t0,s0),P(t1,s1); k=.13*np.minimum(1,np.linspace(0,3,len(Q0)))[:,None]*np.r_[o_,0]; grid(g,np.stack([R0,R1]),I['hullskin'],smooth=True,rnd=.5+.12*(i%2),flip=True)
            grid(g,np.stack([Q0+k,Q1-k*.3]),I['hullskin'],smooth=True,rnd=.35+.3*((i*7)%5)/5,flip=True)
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
        grid(g,np.stack(R,1),I['hullskin'],smooth=True,rnd=.45,flip=True); grid(g,np.stack([R[-1],R[-1]*[1,1,0]+[0,0,-2.]],1),I['tideconcrete'],smooth=False,rnd=.4)
        # solar panels in nine rows
        for i in range(9):
            y=45.8-4.78*i; x=-.6-1.18*i+.0; zl,zr,zn=onroof(x-3.,y),onroof(x+3.,y),onroof(x,y+1.5); z=(zl+zr)/2+.12; W1=T((x,y,z),rz=-.17)@T(ry=-np.arctan2(zr-zl,6.))@T(rx=np.arctan2(zn-onroof(x,y-1.5),3.)); box(g,(0,0,.28),(9.6,3.5,.07),0,I['solarblue'],.35,T=W1); [box(g,(a_,0,.33),(.05,3.5,.03),0,I['satinsteel'],.5,T=W1) for a_ in np.linspace(-4.8,4.8,9)]; [box(g,(a_,0,.1),(.06,3.2,.3),0,I['postgrey'],.5,T=W1) for a_ in(-4,0,4)]
    return make
def seacones(g,fine,plaza=6.4):
    """the cluster of leaning concrete cones in the sea. base and top outlines, heights from the sea"""
    C=[dict(b=(10.5,-16,22.5,21.5),t=(6.,-15,20.8,20.),h=33.,tilt=(-.05,.07),rows=(10.,25.),a=(-50,75)),
       dict(b=(20.,-46,14.,13.6),t=(15.,-43,11.4,10.2),h=23.5,tilt=(.03,.05),rows=(5.,17.),a=(-60,40)),
       dict(b=(6.,-60,14.2,12.),t=(2.,-57,11.6,9.4),h=21.5,tilt=(.0,.06),rows=(5.,17.),a=(-110,-20)),
       dict(b=(17.5,24,12.5,12.),t=(15.,26,11.,9.2),h=20.5,tilt=(-.03,.02),rows=(4.,14.),a=(-40,60)),
       dict(b=(5.,10,9.5,9.),t=(4.,13,9.2,8.8),h=26.,tilt=(.02,-.10),rows=None,a=(0,0))]
    n=28 if fine else 20; nz=7
    for c in C:
        (bx,by,ba,bb),(tx,ty,ta,tb)=c['b'],c['t']; A=np.arange(n)*TAU/n; f=np.linspace(0,1,nz); q=f**.72; R=[]
        def at(a,f_): q_=f_**.72; return np.array([bx+(tx-bx)*q_+(ba+(ta-ba)*q_)*np.cos(a),by+(ty-by)*q_+(bb+(tb-bb)*q_)*np.sin(a),0.])
        def up(p,f_): z=-3.+(c['h']+3.)*f_; p=p.copy(); p[2]=z+f_**2*((p[0]-tx)*c['tilt'][0]+(p[1]-ty)*c['tilt'][1]); return p
        R=[[up(at(a,f_),f_) for a in A] for f_ in f]; loft(g,R,'conestone',smooth=True,rnd=.5); top=np.array(R[-1]); m=top.mean(0); inn=(top-m)*[.955,.955,1]+m; Q=lambda r:np.r_[r,r[:1]]; grid(g,np.stack([Q(top),Q(inn)],1),I['precast' if False else 'conestone'],smooth=False,rnd=.62); low=inn-[0,0,1.7]; grid(g,np.stack([Q(inn),Q(low)],1),I['conestone'],smooth=False,rnd=.35); face_(g,low,'concrete',(0,0,1),.5)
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
        top=31.4
        for k,(x,y,r) in enumerate(((9,-5.5,4.4),(-5.5,-18,4.6),(12.5,-18.5,3.8),(3.5,-26,4.))):
            a=np.arange(14)*TAU/14; q=np.array([(x+r*np.cos(t)*(1+.35*np.cos(3*t+k)),y+r*np.sin(t)*(1+.25*np.cos(3*t+k))) for t in a])*.9+[.6,-1.5]; prism(g,q,top-.3,top+.35,'tideconcrete',top='lawn')
        for x,y,r in((1,-11,1.1),(5,-14,1.3),(8,-13,.9),(10,-15.5,1.),(3,-16,.8)): lathe(g,[(r*np.cos(t),r*np.sin(t)) for t in np.linspace(0,1.5,4)],10,I['cleanwhite'],c=(x,y,top),cap=False)
        # silver roof between the cones, the round skylight court and the plant box
        E=oval(14.5,15.5,22,(-13,-44),2.6); loft(g,[np.c_[E,np.full(22,2.)],np.c_[E,np.full(22,h+11.5)],np.c_[(E-[-13,-44])*.96+[-13,-44],np.full(22,h+13.)],np.c_[(E-[-13,-44])*.80+[-13,-44],np.full(22,h+14.)],np.c_[(E-[-13,-44])*.45+[-13,-44],np.full(22,h+14.6)]],'satinsteel',cap=(0,1),smooth=True)
        E=oval(20,18,20,(2,-44),2.2); prism(g,E,0,13.5,'tideconcrete',top='concrete'); E=oval(11,13,16,(-2,8),2.2); prism(g,E,0,15.5,'satinsteel',top='concrete')
        W=T((15.,26.,12.6),rz=-.45); box(g,(0,0,.5),(9.4,9.4,1.2),0,I['cleanwhite'],.5,T=W); [box(g,(x,0,1.15),(.08,9.4,.1),0,I['postgrey'],.5,T=W) for x in(-3,0,3)]
        box(g,(9,-37,h+12.5),(8.,6.,7.),0,I['slatepanel'],.5,T=T((0,0,0)))
        [lathe(g,[(.45,0),(.45,.05)],8,I['smokeglass'],c=(6.5+2*(i%3),-40.03,h+13+1.3*(i//3)),cap=True) for i in range(0)]
    F,N=both(make); return F,N,[pt('expogill',-29.5,14.,plaza+9.5),pt('expocone',34.,-18.,12.),pt('expowave',-36.5,-22.,plaza+8.9),pt('expogarden',4.,-15.,33.8)]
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
def intlhall(blocks,bands,domes,shells,street,podiums=(),h=17.5,glaze=(),open_=()):
    """hall of rounded blocks clad in pale metal under rows of leaning white blades. blocks: [outline, height]; bands: outline, height and number of the blades of the raised white ribbons; domes: bulging skylights [x,y,length,width,heading,height of the roof]; shells: smooth white humps [outline]; street: [start, end, width, height of the crown] of the vaulted walk; podiums: lower terraces [outline, height]; glaze: blocks with a front of blue glass; open_: blocks that stand on columns. Heights from the floor"""
    from shapely.geometry import Polygon,LineString
    from shapely.ops import unary_union
    def make(S,g,fine):
        a,b=np.array(street[0],float),np.array(street[1],float); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); w=street[2]; lane=Polygon([a+n*w/2-d*9,a-n*w/2-d*9,b-n*w/2+d*9,b+n*w/2+d*9]); hump=unary_union([Polygon(q) for q in shells]) if shells else Polygon()
        ribbon=unary_union([Polygon([*q[0][0],*q[0][1][::-1]]).buffer(0) for q in bands]) if bands else Polygon()
        for i_,(ring,z) in enumerate(blocks):
            P=Polygon(ring).buffer(0).difference(lane); P=max(P.geoms,key=lambda k:k.area) if hasattr(P,'geoms') else P; P=_round(P,6.); E=_ccw(P); n_=len(E); N=_out(E); z0=4.2 if i_ in open_ else .9
            # a dark recess at the foot, then pale metal in level courses, a rounded shoulder above
            loft(g,[np.c_[E-N*(2.2 if z0>2 else .5),np.full(n_,0.)],np.c_[E-N*(2.2 if z0>2 else .5),np.full(n_,z0)]],'smokeglass',smooth=False); grid(g,np.stack([np.c_[np.r_[E,E[:1]]-np.r_[N,N[:1]]*2.3,np.full(n_+1,z0)],np.c_[np.r_[E,E[:1]],np.full(n_+1,z0)]],1),I['hallpanel'],smooth=False,rnd=.4)
            T_=[z0,*np.arange(z0+2.1,z-3.,2.1),z-2.1]
            for k,(t0,t1) in enumerate(zip(T_[:-1],T_[1:])): loft(g,[np.c_[E,np.full(n_,t0)],np.c_[E,np.full(n_,t1)]],'hallpanel',smooth=True,rnd=.5+(.05 if k%2 else -.05))
            loft(g,[np.c_[E+N*o,np.full(n_,t)] for o,t in((0.,z-2.1),(-.18,z-1.2),(-.6,z-.5),(-1.3,z-.05),(-1.3,z-.45))],'hallpanel',smooth=True,rnd=.55)
            if fine:
                Q=np.r_[E,E[:1]]; M=np.r_[N,N[:1]]
                for t in np.arange(z0+.35,z-2.,.525): grid(g,np.stack([np.c_[Q+M*.005,np.full(n_+1,t-.05)],np.c_[Q+M*.055,np.full(n_+1,t)],np.c_[Q+M*.005,np.full(n_+1,t+.05)]],1),I['hallpanel'],smooth=False,rnd=.5)
            if z0>2:
                per=LineString(np.r_[E,E[:1]]-np.r_[N,N[:1]]*.9)
                for s in np.arange(0,per.length,8.): x,y=per.interpolate(s).coords[0]; rod(g,(x,y,0),(x,y,z0),.32,'cleanwhite',7 if fine else 5)
            # long grilles high on the straight walls and low strips of window; one block has a front of blue glass
            for p,q,m in zip(E,np.roll(E,-1,0),np.c_[np.roll(E,-1,0)-E][:,[1,0]]*[1,-1]):
                l=np.linalg.norm(q-p)
                if l<9 or lane.distance(LineString([p,q]))<1.: continue
                u=(q-p)/l; m=m/np.linalg.norm(m); W=lambda x,zz,o:np.r_[p+u*x+m*o,zz]; blue=i_ in glaze and m@np.array([.80,.60])>.1
                def pane(x0,x1,zl,zh,mat,o,rnd=.5): g.add([W(x0,zl,o),W(x1,zl,o),W(x1,zh,o),W(x0,zh,o)],[[0,1,2,3]],None,I[mat],rnd)
                if blue:
                    pane(.6,l-.6,1.,z-2.4,'azureglass',.12)
                    for zz in np.arange(4.6,z-2.,3.7): c=(W(.5,zz,.2)+W(l-.5,zz,.2))/2; box(g,(0,0,0),(l-1.,.5,.55),0,I['cleanwhite'],.5,T=T(tuple(c),rz=np.arctan2(u[1],u[0])))
                    for x in np.arange(1.,l-.9,2.2 if fine else 6.6): rod(g,W(x,1.,.2),W(x,z-2.4,.2),.05,'satinsteel',4)
                    continue
                k=max(1,int(l//30)); 
                for j in range(k):
                    c=l*(j+.5)/k; r=min(8.,l/k*.34); pane(c-r,c+r,z-6.4,z-3.5,'drumgrey',.07,.35); pane(c-r*.9,c-r*.1,2.2,3.5,'smokeglass',.07); pane(c+r*.1,c+r*.9,2.2,3.5,'smokeglass',.07)
                    if fine: [rod(g,W(x,z-6.4,.14),W(x,z-3.5,.14),.055,'hallpanel',4) for x in np.arange(c-r,c+r+.01,.42)]; [rod(g,W(c-r,zz,.14),W(c+r,zz,.14),.07,'hallpanel',4) for zz in(z-6.4,z-3.5)]
            top=Polygon(E+N*-1.3).buffer(0); F_,V=slab2d(top); g.add(np.c_[V,np.full(len(V),z-.42)],F_,[V[f] for f in F_],I['roofmoss'],.5)
            th=ANG; u=np.array([np.cos(th),np.sin(th)]); v=np.array([-u[1],u[0]]); free=top.difference(ribbon.buffer(.6)).difference(hump.buffer(1.)); c=np.array(top.centroid.coords[0]); ext=max(np.abs((E-c)@v))
            for k in np.arange(-ext+1.2,ext,RIB):
                seg=LineString([c+v*k-u*200,c+v*k+u*200]).intersection(free)
                for l in getattr(seg,'geoms',[seg]):
                    if l.length<4: continue
                    A=np.array(l.coords); gableribs(g,A[0]-u*(.5 if (A[-1]-A[0])@u>0 else -.5),A[-1]+u*(.5 if (A[-1]-A[0])@u>0 else -.5),RIB*.72,z-.1,1.55,fine)
        for ring,z in podiums:
            P=_round(Polygon(ring),5.); E=_ccw(P); N=_out(E); n_=len(E); loft(g,[np.c_[E,np.full(n_,t)] for t in(0.,z+1.1)],'hallpanel',smooth=True); q=np.r_[E,E[:1]]; M=np.r_[N,N[:1]]; grid(g,np.stack([np.c_[q,np.full(n_+1,z+1.1)],np.c_[q-M*.35,np.full(n_+1,z+1.1)],np.c_[q-M*.35,np.full(n_+1,z)]],1),I['cleanwhite'],smooth=False,rnd=.5); F_,V=slab2d(Polygon(E-N*.35)); g.add(np.c_[V,np.full(len(V),z)],F_,[V[f] for f in F_],I['ashstone'],.5)
            loft(g,[np.c_[E+N*.06,np.full(n_,t)] for t in(z*.30,z*.58)],'drumgrey',smooth=True,rnd=.4); [rod(g,(*(e+m*.12),z*.30),(*(e+m*.12),z*.58),.06,'hallpanel',4) for e,m in zip(E,N)]
        for ring,z,k in bands: ribbonroof(g,ring,z,k,fine)
        for x,y,l,w_,a_,z in domes: blister(g,x,y,l*1.06,w_*1.06,a_,z-.3,fine)
        for q in shells: humproof(g,q,h-1.,4.6,fine)
        arcade(S,g,a,b,w,street[3],h-1.6,fine)
    F,N=both(make); return F,N,[pt('expohall',*(np.array(street[0])+[0,0]),street[3]+1.5),pt('exporibbon',*np.array(np.mean(bands[0][0][0],0)),h+3.2)]
ANG=np.radians(55.5); RIB=3.3
def _out(E): a=np.roll(E,1,0); b=np.roll(E,-1,0); t=b-a; n=np.c_[t[:,1],-t[:,0]]; return n/np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None]
def slab2d(p):
    """triangles of an outline with its holes, and the points they use"""
    if p.geom_type!='Polygon': p=max(p.geoms,key=lambda k:k.area)
    F,V=tri(_ccw(p),[np.array(r.coords)[:-1] for r in p.interiors]); V=np.asarray(V,float)[:,:2]; F=[list(map(int,f)) for f in F]
    return [f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])>0 else f[::-1] for f in F],V
def gableribs(g,a,b,w,z,t,fine):
    """one white blade leaning over a flat roof: low along one edge, high and open along the other"""
    d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]])*w/2; P=lambda q,o,h_:(*(q+n*o),z+h_); pro=[(-1,.10),(.72,t),(1,t*.90),(.92,t*.80),(.66,t*.90),(-.98,0)]; A,B=([P(q,o,k) for o,k in pro] for q in(a,b)); grid(g,np.array([A+A[:1],B+B[:1]]),I['shellwhite'],smooth=False,rnd=.5)
    for q,f in((a,1),(b,0)): V=[P(q,o,k) for o,k in((-1,.1),(.72,t),(.72,-.15),(-1,-.15))]; g.add(V,[[0,1,2,3][::1 if f else -1]],None,I['hallpanel'],.5)
    L=np.linalg.norm(b-a)
    if fine: [rod(g,P(a+d*s,.72,0),P(a+d*s,.72,t*.9),.05,'satinsteel',4) for s in np.arange(1.,L,4.2)]
def ribbonroof(g,ring,z,k,fine):
    """raised white ribbon: leaning blades that follow its two long edges with open gaps between them, tied by cross bars and carried on posts. ring: [left edge, right edge]"""
    from shapely.geometry import LineString
    A,B=(LineString(q) for q in ring); m=30 if fine else 18; s=np.linspace(0,1,m); P=np.array([A.interpolate(t,normalized=True).coords[0] for t in s]); Q=np.array([B.interpolate(t,normalized=True).coords[0] for t in s]); zz=z+1.5*np.sin(s*np.pi)**.5; f=_hand(P,Q)
    for i in range(k):
        pr=[(i+.04,.05),(i+.56,1.55),(i+.64,1.42),(i+.14,-.10),(i+.04,.05)]; G=np.stack([np.c_[P*(1-u/k)+Q*u/k,zz+o] for u,o in pr],1); grid(g,G,I['shellwhite'],smooth=False,rnd=.5,flip=f)
        for j,e in((0,1),(-1,0)): g.add(G[j,:4],[[0,1,2,3][::-1 if bool(e)^f else 1]],None,I['hallpanel'],.5)
    for t in range(0,m,2 if fine else 3): q=[(*(P[t]*(1-u)+Q[t]*u),zz[t]-.05) for u in(0,1)]; rod(g,*q,.13,'cleanwhite',5 if fine else 4)
    if fine:
        for t in range(0,m-2,2):
            for i in range(k): u0,u1=(i+.1)/k,(i+.9)/k; rod(g,(*(P[t]*(1-u0)+Q[t]*u0),zz[t]-.05),(*(P[t+2]*(1-u1)+Q[t+2]*u1),zz[t+2]-.05),.06,'cleanwhite',4)
def _hand(P,Q): d=P[1]-P[0]; w=Q[0]-P[0]; return bool(d[0]*w[1]-d[1]*w[0]<0)
def blister(g,x,y,l,w,a,z,fine):
    """skylight swelling out of the roof like a tall bud: a white membrane held by a net of thin bars"""
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); n=20 if fine else 14; k=7 if fine else 5; R=[]; A=np.arange(n)*TAU/n; H_=.44*min(l,w)
    for j in range(k): e=j/k*np.pi/2; q=np.cos(e)**.72; X=l/2*q*np.cos(A)*(1+.16*np.cos(A)); Y=w/2*q*np.sin(A)*(1-.18*np.cos(A)); R.append(np.c_[x+X*c-Y*s,y+X*s+Y*c,np.full(n,z+H_*np.sin(e))])
    R.append(np.repeat([[x+l*.03*c,y+l*.03*s,z+H_*1.01]],n,0)); loft(g,R,'netmembrane',smooth=True)
    [tube(g,[r[i]+[0,0,.05] for r in R],.055 if fine else .07,'zincsteel',3) for i in range(0,n,2)]; [tube(g,np.r_[r,r[:1]]+[0,0,.05],.055 if fine else .07,'zincsteel',3) for r in R[1:-1:1 if fine else 2]]
    if fine: [tube(g,[R[j][(i+o*j)%n]+[0,0,.05] for j in range(k-1)],.045,'zincsteel',3) for i in range(0,n,2) for o in(1,-1)]
    E=np.array([(x+(l*.20+.5*np.cos(t))*c-(w*.20*np.sin(t))*s*1.,y+(l*.20+.5*np.cos(t))*s+(w*.20*np.sin(t))*c,z+H_*.86) for t in np.arange(8)*TAU/8])
def humproof(g,ring,z,rise,fine):
    """smooth white shell over a rounded room"""
    from shapely.geometry import Polygon
    P=_round(ring,5.); E=_ccw(P); N=_out(E); c=E.mean(0); R=[np.c_[E,np.full(len(E),4.)],np.c_[E,np.full(len(E),z)]]
    for t in(.06,.16,.32,.55,.8): R.append(np.c_[E+(c-E)*t,np.full(len(E),z+rise*np.sin(min(1,t*1.5)*np.pi/2)**.7)])
    R.append(np.repeat([[*c,z+rise]],len(E),0)); loft(g,R[:2],'wallpale',smooth=True); loft(g,R[1:],'cleanwhite',smooth=True)
def arcade(S,g,a,b,w,h,z0,fine):
    """wide shallow vault over the walk between the halls: a grey metal skin, a field of white trusses on top of it, and a deep curved fascia at both mouths. z0: springing, h: crown"""
    L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); f=h-z0; R=((w/2)**2+f*f)/(2*f); A0=np.arcsin(w/2/R); k=17 if fine else 11; A=np.linspace(-A0,A0,k); pos=lambda s,t,o=0.:np.r_[a+d*s+n*(R+o)*np.sin(t),h-R+(R+o)*np.cos(t)]
    half=lambda o,s0=0.,s1=L:np.array([[pos(s,t,o) for t in A] for s in(s0,s1)]); grid(g,half(0.),I['satinsteel'],smooth=True,rnd=.5,flip=True); grid(g,half(-1.1),I['hallpanel'],smooth=True,rnd=.3); [tube(g,[pos(s,t,-1.25) for t in A],.16,'cleanwhite',4) for s in np.arange(3,L,6.5 if fine else 13.)]; [tube(g,[pos(s,t,-1.25) for s in(0.,L)],.09,'cleanwhite',4) for t in A[2:-1:3]]
    for s in np.arange(4,L,7.5 if fine else 15.): tube(g,[pos(s,t,.05) for t in A],.09,'hallpanel',4)
    # the white trusses: one length made once and set many times
    m=M(); q=5.2; r=.085 if fine else .11; e=4; H1=1.75
    for x in(-.75,.75): rod(m,(0,x,.25),(q,x,.25),r,'cleanwhite',e)
    rod(m,(0,0,H1),(q,0,H1),r*1.25,'cleanwhite',e); rod(m,(0,-2.1,.25),(0,2.1,.25),r,'cleanwhite',e)
    for x0,x1 in((0,q/4),(q/4,q/2),(q/2,q*3/4),(q*3/4,q)):
        up=round(x0/(q/4))%2==0
        for x in(-.75,.75): rod(m,(x0,x,.25) if up else (x0,0,H1),(x1,0,H1) if up else (x1,x,.25),r*.8,'cleanwhite',e)
    rod(m,(0,-.75,.25),(q,-2.9,.0),r*.7,'cleanwhite',e); name='expotruss'; S.lib[name]=('m',m); J=[]; W=np.linspace(-.80*A0,.80*A0,8)
    for t in W:
        c=pos(0,t,.25)
        for i in range(int((L-6)/q)): F4=np.eye(4); F4[:3,0]=[*d,0]; up=np.r_[n*np.sin(t),np.cos(t)]; F4[:3,2]=up; F4[:3,1]=np.cross(up,F4[:3,0]); F4[:3,3]=c+np.r_[d*(3+i*q),0]; J.append(F4)
    S.put(name,J)
    for s in(1,-1):   # inner fronts of the halls under the vault
        P=[(*(a+n*s*w/2),0),(*(b+n*s*w/2),0),(*(b+n*s*w/2),z0),(*(a+n*s*w/2),z0)]; face_(g,P,'hallpanel',(*(-n*s),0)); face_(g,[(*(np.array(p[:2])-n*s*.06),1. if p[2]<1 else z0*.72) for p in P],'smokeglass',(*(-n*s),0)); D=lambda x,o,zz:np.r_[a+d*x+n*s*(w/2-o),zz]
        for zz in(5.4,10.6): g_=[D(0,0,zz),D(L,0,zz),D(L,3.4,zz),D(0,3.4,zz)]; face_(g,g_,'hallpanel',(0,0,1)); face_(g,[v-[0,0,.5] for v in g_],'hallpanel',(0,0,-1)); face_(g,[D(0,3.4,zz+.6),D(L,3.4,zz+.6),D(L,3.4,zz-.6),D(0,3.4,zz-.6)],'cleanwhite',(*(-n*s),0))
        [rod(g,D(x,3.2,0),D(x,3.2,10.4),.30,'cleanwhite',7 if fine else 5) for x in np.arange(3,L,13.)]
    for q_,e_ in((0.,-1),(L,1)):   # the curved fascia, leaning out over the mouth
        s0,s1=q_-e_*1.5,q_+e_*4.2; out=[pos(s1,t,.55) for t in A]; low=[pos(s1,t,-2.3)*[1,1,1] for t in A]; top=[pos(s0,t,.35) for t in A]; und=[pos(s0,t,-2.0) for t in A]; G=np.array([top,out,low,und]); grid(g,G,I['hallpanel'],smooth=False,rnd=.55,flip=e_<0); tube(g,[v+[0,0,.05] for v in out],.16,'cleanwhite',5); tube(g,low,.12,'satinsteel',4)
        for s in(1,-1): c=np.r_[a+d*(q_+e_*1.2)+n*s*(w/2-.4),0.]; rod(g,c,c+[0,0,z0],.55,'cleanwhite',8 if fine else 6)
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
def sailtower(h=86.):
    """hotel like two blue glass sails set side by side: the tall one with its outer edge in a white lattice, a lower one beside it, a white wall rising between them. The sails face the front, x along them"""
    zs=np.array([0,8.7,16.8,24.2,33.5,46.,57.,67.7,77.,84.8])/84.8*h; XL=lambda z:np.interp(z,zs,[-6.5,-7.8,-9.9,-11.7,-13.,-14.,-14.3,-13.4,-12.4,-10.9]); XR=lambda z:np.interp(z,zs,[12.,12.3,12.5,13.3,13.6,13.7,13.1,11.6,9.,7.]); k_=h/84.8
    LAT=np.array([(-8.,10.),(-11.5,15),(-13.,21),(-15.2,27),(-16.5,36.6),(-17.1,49),(-17.7,63.3),(-16.9,74),(-16.,85.4)])*[1,k_]
    def sail(g,fine,xl,xr,top,y0,y1,z0,step,bulge,mat='azureglass'):
        nu=15 if fine else 9; nv=26 if fine else 13; U=np.linspace(0,1,nu); V=np.linspace(0,1,nv); xa=lambda u,z:xl(z)*(1-u)+xr(z)*u; G=[]
        for y,sg in((y0,-1),(y1,1)):
            f=lambda u,z,y=y,sg=sg:np.r_[xa(u,z),y*(1-.30*(z/h)**2)+sg*bulge*(1-(2*u-1)**2),z]; P=np.array([[f(u,z0+(top(u)-z0)*v) for v in V] for u in U]); grid(g,P,I[mat],smooth=True,rnd=.5,flip=sg>0); G.append(P)
            for z in np.arange(z0+step,h,step*(1 if fine else 2)):
                q=[f(u,z)+[0,sg*.06,0] for u in np.linspace(0,1,nu*2) if top(u)>z]
                if len(q)>2: tube(g,q,.13 if fine else .17,'blindpale' if 'blindpale' in I else 'satinsteel',4)
            if fine: [tube(g,[f(u,z0+(top(u)-z0)*v)+[0,sg*.05,0] for v in V[::3]],.06,'satinsteel',3) for u in np.linspace(0,1,nu*2-1)[1:-1]]
            tube(g,[p+[0,sg*.05,.05] for p in P[:,-1]],.16,'cleanwhite',4)
        A,B=G
        for i,fl in((0,False),(-1,True)): grid(g,np.stack([A[i],B[i]],1),I[mat],smooth=True,rnd=.45,flip=fl)
        grid(g,np.stack([A[:,-1],B[:,-1]],1),I['concrete'],smooth=False,rnd=.5)
    def make(S,g,fine):
        F=3.35*k_; T1=lambda u:np.interp(u,[0,.40,.60,.80,1],[84.8,82.6,78.9,74.5,69.6])*k_; sail(g,fine,XL,XR,T1,-5.,5.5,1.,F,2.6)
        x2=lambda z:np.interp(z,[0,52*k_],[15.5,16.8]); r2=lambda z:np.interp(z/k_,[0,16,33,45,51],[27.5,29.5,30.8,29.9,28.]); sail(g,fine,x2,r2,lambda u:np.interp(u,[0,.55,1],[46.5,48.8,51.])*k_,-3.2,7.,1.,F,1.8)
        # white wall between the sails, spreading out towards its top
        W=np.array([(12.6,0),(17.2,0),(17.,51),(14.9,73),(14.3,80.7),(4.,82.6),(3.,79.5),(7.5,74.),(11.,69.)])*[1,k_]; y0,y1=-3.4,3.6
        for y,o in((y0,1),(y1,-1)): f,A=tri(W); up=lambda t:t if np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]])>0 else t[::-1]; g.add(np.c_[A[:,0],np.full(len(A),y),A[:,1]],[[int(i) for i in up(t)][::o] for t in f],None,I['cleanwhite'],.5)
        q=np.r_[W,W[:1]]; grid(g,np.stack([np.c_[q[:,0],np.full(len(q),y0),q[:,1]],np.c_[q[:,0],np.full(len(q),y1),q[:,1]]],1),I['cleanwhite'],smooth=False,rnd=.55,flip=False)
        # lattice along the outer edge, and the ladder frame on the lower sail
        z=np.arange(LAT[0,1],LAT[-1,1],F); X=np.interp(z,LAT[:,1],LAT[:,0])
        for y in(-3.6,3.8):
            o=np.c_[X,np.full(len(z),y*.8),z]; i=np.c_[XL(z),y*(1-.30*(z/h)**2),z]; tube(g,o,.16,'cleanwhite',5 if fine else 4)
            for j in range(len(z)): rod(g,o[j],i[j],.09,'cleanwhite',4); j+1<len(z) and (fine or j%2==0) and rod(g,o[j] if j%2 else i[j],i[j+1] if j%2 else o[j+1],.08,'cleanwhite',4)
        for zz in z[::1 if fine else 3]: x=np.interp(zz,LAT[:,1],LAT[:,0]); rod(g,(x,-2.9,zz),(x,3.,zz),.09,'cleanwhite',4)
        L=[(12.4,-5.6),(15.6,-5.6)]
        for x,y in L: rod(g,(x+1.6,y,14*k_),(x,y,49*k_),.16,'cleanwhite',5)
        for t in np.linspace(0,1,8): zz=(14+35*t)*k_; rod(g,(12.4+1.6*(1-t),-5.6,zz),(15.6+1.6*(1-t),-5.6,zz),.14,'cleanwhite',4)
    F,N=both(make); return F,N,[pt('expohotel',0,-9,h*.55)]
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
def tentrow(path,w=6.,bay=6.4,h=4.2):
    """row of white pointed canopies along a walk, each bay drawn up to a point between four thin posts, with a hanging hem. path in place axes"""
    def make(S,g,fine):
        C,D,N=_along(path,bay); Q=(C[1:]+C[:-1])/2; k=6 if fine else 4; u=np.linspace(-1,1,k*2-1)
        for c,d,n in zip(Q,D[:-1],N[:-1]):
            at=lambda x,y,z:np.r_[c+d*x*bay/2*.985+n*y*w/2*(1-.09*(1-x*x)),z]; lip=lambda x,y:h-1.-.42*(1-(x if abs(x)<abs(y) else y)**2)*-1.*.55
            G=np.array([[at(x,y,lip(x,y)+2.9*(1-max(abs(x),abs(y)))**1.75+.25*(1-max(abs(x),abs(y)))) for y in u] for x in u]); grid(g,G,I['milkroof'],smooth=True,rnd=.5,flip=True)
            for e in (G[0],G[-1],G[:,0],G[:,-1]): tube(g,e,.045,'cleanwhite',3)
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): q=at(x*.96,y*.96,0.); rod(g,q,q+[0,0,h-.95],.08,'cleanwhite',5 if fine else 3)
            top=at(0,0,h+2.1); rod(g,top-[0,0,.35],top+[0,0,.55],.07,'satinsteel',4)
            if fine: [tube(g,[G[i,i2] for i,i2 in zip(range(k-1,-1 if sx<0 else 2*k-1,sx),range(k-1,-1 if sy<0 else 2*k-1,sy))],.03,'satinsteel',3) for sx in(-1,1) for sy in(-1,1)]
    F,N_=both(make); return F,N_,[]
def expolamps(at,benches=(),h=9.):
    """tall dark street lamps with stepped heads, and plain benches. at, benches: x, y, heading in degrees"""
    def make(S,g,fine):
        m=M(); e=6 if fine else 4; rod(m,(0,0,0),(0,0,h),.085,'postdark',e); rod(m,(0,0,0),(0,0,.9),.15,'postdark',e)
        for z,l,s in((h-.15,1.5,1),(h-1.1,1.1,-1),(h-2.0,.8,1)): rod(m,(0,0,z-.25),(s*l,0,z),.05,'postdark',4); box(m,(s*(l-.05),0,z+.02),(.72,.26,.10),0,I['postdark'],.5); box(m,(s*(l-.05),0,z-.045),(.62,.20,.03),0,I['cleanwhite'],.9)
        S.lib['expolamp']=('m',m); S.put('expolamp',[T((x,y,0),rz=np.radians(a)) for x,y,a in at])
        if benches:
            b=M(); [box(b,(0,y,.45),(2.2,.11,.05),0,I['deckwood'],.5) for y in(-.20,-.06,.08,.22)]; [box(b,(x,0,.21),(.10,.48,.42),0,I['concrete'],.5) for x in(-.8,.8)]; S.lib['expobench']=('m',b); S.put('expobench',[T((x,y,0),rz=np.radians(a)) for x,y,a in benches])
        rod(g,(*at[0][:2],0),(*at[0][:2],.12),.22,'postdark',6)
    F,N=both(make); return F,N,[]
def bigsail(pts,mast=9.):
    """one large white sail stretched between tall leaning masts. pts: corners [x,y,z]"""
    def make(S,g,fine):
        P=np.array(pts,float); c=P.mean(0); c=np.r_[c[:2],max(P[:,2])*.62+2.]; n=len(P); m=6 if fine else 3; V=[]
        for i in range(n):
            a,b=P[i],P[(i+1)%n]; E=np.array([a+(b-a)*t+np.r_[(c-(a+b)/2)[:2]*.42*4*t*(1-t),-.4*4*t*(1-t)] for t in np.linspace(0,1,m+1)]); G=np.array([[e+(c-e)*t+np.r_[0,0,-1.6*t*(1-t)] for t in np.linspace(0,1,m+1)] for e in E]); grid(g,G,I['cleanwhite'],smooth=True,rnd=.5)
        for p in P: o=(p-c)[:2]/np.linalg.norm((p-c)[:2]); rod(g,(*(p[:2]+o*.6),0),p+np.r_[o*.3,.4],.13,'cleanwhite',6); rod(g,p+np.r_[o*.3,.3],(*(p[:2]+o*4.),0),.03,'satinsteel',3)
    F,N=both(make); return F,N,[]
def tentarc(c,r0,r1,a0,a1,n,h=4.6):
    """half ring of white canopies slung from a row of tall leaning masts round a small square"""
    def make(S,g,fine):
        A=np.radians(np.linspace(a0,a1,n+1)); k=7 if fine else 5; at=lambda r,a,z:np.array([c[0]+r*np.cos(a),c[1]+r*np.sin(a),z]); pk=lambda u:np.abs(2*u-1)**2.2
        for a,b in zip(A[:-1],A[1:]): G=np.array([[at(r0+(r1-r0)*(v*(1-.10*(1-pk(u)))+.06*(1-pk(u))),a+(b-a)*u,h+.5*v+pk(u)*(2.6*np.exp(-((v-.62)/.20)**2)+.5)) for v in np.linspace(0,1,k+1)] for u in np.linspace(0,1,2*k-1)]); grid(g,G,I['milkroof'],smooth=True,rnd=.5,flip=True)
        for a in A:
            rod(g,at(r1+.9,a,0),at(r1*.38+r0*.62,a,h+6.2),.17,'cleanwhite',7 if fine else 5); [rod(g,at(r,a,0),at(r,a,h+.6),.09,'cleanwhite',5) for r in(r0+.3,r1-.3)]; p=at(r1*.38+r0*.62,a,h+6.); rod(g,p,at(r0+(r1-r0)*.62,a,h+3.3),.035,'satinsteel',3); rod(g,p,at(r0,a,h+.8),.03,'satinsteel',3); rod(g,p,at(r1+2.2,a,0),.03,'satinsteel',3)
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
    m.add(V,F,[V[f][:,:2]*.5 for f in F],I[('pierstone','stone','pierstone','ashrock','pierstone','ashrock','mossrock','mossrock')[k%8]],.5); return m
def rockshore(line,top=4.6,out=5.2,wall=1.05,rail=True,seed=1,size=.72):
    """guarded shore: loose quarry stone against the foot of a white sea wall with a rail on it, green with weed near the water. line: top edge of the stones, the sea to its right; top: height of the ground behind"""
    def make(S,g,fine):
        C,D,N=_along(line,1.6 if fine else 4.); n=len(C); z1=top-.9; prof=[(0.,z1),(out*.5,z1*.52),(out,-.3),(out+1.6,-2.2)]; grid(g,np.stack([np.c_[C+N*o,np.full(n,z)] for o,z in prof],1),I['pierstone'],smooth=False,rnd=.4,flip=True)
        grid(g,np.stack([np.c_[C+N*.02,np.full(n,z1-.5)],np.c_[C+N*.02,np.full(n,top+wall*.45)],np.c_[C-N*.33,np.full(n,top+wall*.45)],np.c_[C-N*.33,np.full(n,top-.3)]],1),I['wallpale'],smooth=False,rnd=.55,flip=True)
        if rail:
            for h in(.78,1.05): tube(g,[(*p,top+h) for p in C-N*.16],.03,'satinsteel',4)
            [rod(g,(*p,top+wall*.45),(*p,top+1.05),.05,'wallpale',4) for p in (C-N*.16)[::1 if fine else 2]]
        if fine:
            for k in range(8): S.lib[f'qs{k}']=('m',_block(k))
            r=np.random.default_rng(seed); J=[[] for _ in range(8)]; C,D,N=_along(line,size*.72)
            for c,d,m in zip(C,D,N):
                for o in np.arange(.15,out+.7,size*.70):
                    q=c+m*(o+r.uniform(-.25,.25))+d*r.uniform(-.25,.25); z=np.interp(o,[p[0] for p in prof],[p[1] for p in prof]); e=size*r.uniform(.72,1.35); J[6+r.integers(2) if z<.75+r.uniform(-.3,.3) else r.integers(6)].append(T((*q,z+.10*e),r.uniform(0,TAU),r.uniform(-.5,.5),r.uniform(-.5,.5),e))
            [S.put(f'qs{k}',j) for k,j in enumerate(J) if j]
        C,D,N=_along(line,2.4); w=[(out*.74,1.05),(out*.90,.45),(out+.35,-.25)]; r=np.random.default_rng(seed+9)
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
def expofloor(layers,at=None):
    """paving laid edge to edge on level ground. layers: [outline, material, holes]. at: place of the piece; the plain paving is then ruled with dark joints every nine metres and slanting bands that run on from piece to piece"""
    from shapely import segmentize,constrained_delaunay_triangles; from shapely.geometry import Polygon,box as rect; from shapely.ops import unary_union
    S=H.Scene(); g=S.g('b'); L=[]
    for ring,mat,holes in layers:
        P=Polygon(ring,holes).buffer(0)
        if at is None or mat!='ashpaver': L.append((P,mat)); continue
        d=np.array([.6104,.7921]); n=np.array([-d[1],d[0]]); o=np.asarray(at,float); q=lambda u,v:tuple(d*u+n*v-o); u0,v0=o@d,o@n; W=78.; near=lambda a,step:np.arange(np.floor((a-W)/step)*step,a+W,step)
        J=unary_union([Polygon([q(u-.2,v0-W),q(u+.2,v0-W),q(u+.2,v0+W),q(u-.2,v0+W)]) for u in near(u0,9.)]+[Polygon([q(u0-W,v-.2),q(u0+W,v-.2),q(u0+W,v+.2),q(u0-W,v+.2)]) for v in near(v0,9.)])
        slant=lambda a,w:unary_union([Polygon([q(k+a+(v0-W)*.05,v0-W),q(k+a+w+(v0-W)*.05,v0-W),q(k+a+w+(v0+W)*.05,v0+W),q(k+a+(v0+W)*.05,v0+W)]) for k in near(u0,36.)])
        b=slant(0.,5.); c=slant(13.,1.6); dark=unary_union([J,b]); L+=[(P.intersection(dark),'darkpaver'),(P.intersection(c).difference(dark),'ashstone'),(P.difference(dark).difference(c),'ashpaver')]
    for P,mat in L:
        if P.is_empty: continue
        P_=segmentize(P,9.); V=[]; F=[]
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
def pilebridge(a,b,w=14.,za=5.,zb=4.8,rows=16,piles=5,strip=None):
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
            h=zt(s); ang=np.arctan2(n[1],n[0]); box(g,(0,0,0),(w-1.2,.8,.7),0,I['tideconcrete'],.5,T=T(tuple(P(s,0,h-1.3)),rz=ang)); [lathe(g,[(.30,-3.),(.30,h-1.3)],8 if fine else 5,I['ashrock'],c=(*(a+d*s+n*o),0),cap=False) for o in np.linspace(-w2+1.4,w2-1.4,piles)]; [lathe(g,[(.34,-.6),(.34,.55)],7,I['mossrock'],c=(*(a+d*s+n*o),0),cap=False) for o in np.linspace(-w2+1.4,w2-1.4,piles)] if fine else None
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
MAKE=dict(expolamps=expolamps,expobigo=bigo,expofountain=fountainarcs,expowave=onewave_,expostagedeck=stagedeck,expogangway=striped_gangway,expocanopy=ribboncanopy,exposilos=silotower,expohall=intlhall,expoaqua=aquarium,expowhorl=whorlhall,exposail=sailtower,exposailbase=hotelbase,expotents=tentrow,expobigsail=bigsail,expotentarc=tentarc,expopeaks=peakfield,rockshore=rockshore,expodrape=drape,expofloor=expofloor,waterwalk=waterwalk,pilebridge=pilebridge,lowarch=lowarch,roundpier=roundpier,expostation=roundstation,expoplatforms=platforms)
