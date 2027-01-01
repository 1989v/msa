"""A city square with its monuments: two bronze figures worked as distance fields, the instruments and drums before them,
granite pedestals, rows of water jets, a runnel, and a concert hall of tall columns under a double eave.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from kit import *
from parts import I
from sdf import S as Field
from masonry import poly,quad,bump
from sights import rod
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
clamp=lambda v,a=0.,b=1.:np.clip(v,a,b)
ease=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
# ---------------------------------------------------------------- figures as distance fields
class Body:
    """elliptical body along z: half widths A and depths B about the line X,Y. `at` gives points of its skin, `field` its distance"""
    def __init__(s,Z,A,B,X=0.,Y=0.): f=lambda v:PchipInterpolator(Z,np.broadcast_to(np.asarray(v,float),len(Z))); s.z0,s.z1=Z[0],Z[-1]; s.A,s.B,s.X,s.Y=f(A),f(B),f(X),f(Y)
    def polar(s,P):
        z=np.clip(P[0,0,:,2],s.z0,s.z1); a,b,x,y=(v.astype(np.float32) for v in(s.A(z),s.B(z),s.X(z),s.Y(z))); u,v=(P[...,0]-x)/a,(P[...,1]-y)/b; return np.hypot(u,v),np.arctan2(u,-v),np.minimum(a,b)
    def field(s,P,q=None): r,t,m=q or s.polar(P); z=P[...,2]; return np.maximum((r-1)*m,np.maximum(s.z0-z,z-s.z1))
    def at(s,t,z,off=0.): t,z=np.broadcast_arrays(np.asarray(t,float),np.asarray(z,float)); a,b=s.A(z)+off,s.B(z)+off; return np.stack([s.X(z)+a*np.sin(t),s.Y(z)-b*np.cos(t),z],-1)
    def turn(s,x,z): return np.arcsin(np.clip((x-s.X(z))/s.A(z),-1,1))      # angle of the front point over x
def chain(s,P,r,k=.02,twist=0.):
    """cord through the points P; twist: length of one turn of the strands"""
    P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    if twist: n=max(2,int(L[-1]/twist)); u=np.linspace(0,L[-1],n+1); Q=np.stack([np.interp(u,L,P[:,i]) for i in range(3)],-1); P=Q
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        if twist: d=b-a; c=(a+b)/2; l=np.linalg.norm(d); near(s,c,l+r*3,lambda f:f.ell_axis(c,d/l,l*.62,r),k*.5)
        else: near(s,(a+b)/2,np.linalg.norm(b-a)/2+r*3,lambda f,a=a,b=b:f.cap(a,b,r),k)
def near(s,c,R,f,k=.02,cut=False):
    """union (or cut) worked only in the block of the field round c"""
    c=np.asarray(c,float); lo=np.clip(np.floor((c-R-s.lo)/s.h).astype(int),0,None); hi=np.ceil((c+R-s.lo)/s.h).astype(int)+1; w=tuple(slice(a,b) for a,b in zip(lo,hi)); 
    if s.P[w].size==0: return s
    q=Part(s.P[w],s.d[w]); d=f(q); (q.cut if cut else q.u)(d,k); s.d[w]=q.d; return s
class Part(Field):
    def __init__(s,P,d): s.P,s.d=P,d
    def ell_axis(s,c,ax,l,r):
        p=s.P-np.asarray(c,np.float32); t=p@np.asarray(ax,np.float32); w=np.sqrt(np.maximum((p*p).sum(-1)-t*t,0)); k0=np.hypot(t/l,w/r); k1=np.hypot(t/l**2,w/r**2)+1e-6; return k0*(k0-1)/k1
def dab(s,c,r,k=.02,rot=None,cut=False): return near(s,c,max(r)*1.15+k+.03,lambda f:f.ell(c,r,rot),k,cut)
def limb(s,a,b,r0,r1=None,k=.03,cut=False): r1=r0 if r1 is None else r1; a,b=np.asarray(a,float),np.asarray(b,float); return near(s,(a+b)/2,np.linalg.norm(b-a)/2+max(r0,r1)+k+.03,lambda f:f.cap(a,b,r0,r1),k,cut)
def slabs(s,c,h,r=.02,k=.02,cut=False): return near(s,c,np.linalg.norm(h)+k+.03,lambda f:f.box(c,h,r),k,cut)
def scales(u,v,w,h):
    """lapped scales with rounded lower lips: 1 at the lip, falling towards the root under the row above. u along the row, v upwards"""
    out=np.zeros(np.broadcast(u,v).shape,np.float32); row=np.floor(v/h)
    for n in(row,row+1):     # the upper row lies over the lower one
        x=(u/w+.5*(n%2))%1-.5; e=v/h-n+.5-(.5-np.sqrt(np.clip(.27-x*x,0,None)))*0-(1-np.sqrt(np.clip(1-3.6*x*x,0,1)))*.75; out=np.where(e>=0,1-.75*np.clip(e/1.5,0,1),out)
    return out.astype(np.float32)
def pleats(t,at,wide,deep):
    """soft folds that hang from one line: ridges at the angles `at`"""
    out=np.zeros_like(t)
    for a,w,d in zip(at,wide,deep): e=(t-a+np.pi)%(2*np.pi)-np.pi; out+=d*np.exp(-(e/w)**2)
    return out
def head(s,c,r,beard=1.,smile=0.,tilt=0.):
    """face of a grown man, r = half the width of the skull; c between the eyes"""
    x,y,z=c; k=r*.2; E=lambda p,q,k=k,cut=False:dab(s,(x+p[0]*r,y+p[1]*r,z+p[2]*r),tuple(v*r for v in q),k*r if k<1 and k!=r*.2 else k,cut=cut)
    E((0,.95,.25),(1.0,1.12,1.18)); E((0,.62,-.50),(.80,.76,.78)); E((0,.30,-1.05),(.46+.14*smile,.40+.04*smile,.34)); smile and E((0,.56,-.74),(.84,.64,.54),.12)              # skull, cheeks, chin
    for q in(-1,1): E((q*(.50-.02*smile),.20+.05*smile,-.40-.04*smile),(.34+.05*smile,.28+.05*smile,.30+.04*smile),k+smile*.10); E((q*1.0,.95,-.10),(.10,.28,.44),.04); E((q*.99,.93,-.52),(.09,.15,.18),.04)
    E((0,.02+.05*smile,.30+.06*smile),(.62,.26-.03*smile,.16),.12); [limb(s,(x+q*a*r,y+b*r,z+(c_+.08*smile)*r),(x+q*d*r,y+e*r,z+(f+.10*smile)*r),g*r*(1-.35*smile),o*r*(1-.35*smile),(.05+.05*smile)*r) for q in(-1,1) for a,b,c_,d,e,f,g,o in((.14,-.15,.20,.42,-.08,.29+.03*smile,.055,.055),(.42,-.08,.29+.03*smile,.78,.16,.18,.055,.030))]
    [E((q*.38,-.04,.0),(.28,.17,.12),.06,True) for q in(-1,1)]; [E((q*.38,.13,-.01),(.22,.20,.10+.03*smile),.02) for q in(-1,1)]; [limb(s,(x+q*.20*r,y-.085*r,z-.045*r),(x+q*.56*r,y-.045*r,z-.045*r),.024*r,.020*r,.02*r,True) for q in(-1,1)]; [near(s,(x+q*.38*r,y-.04*r,z+(.055+.02*u)*r),.35*r,lambda f:np.maximum(np.abs(f.ell((x+q*.38*r,y+.13*r,z-.01*r),(.23*r,.215*r,.12*r)))-.018*r,(z+.045*r-f.P[...,2])),.01*r) for q in(-1,1) for u in(0,)]
    [near(s,(x+q*.385*r,y-.10*r,z-.005*r),.32*r,lambda f:f.ell((x+q*.385*r,y-.10*r,z-.005*r),(.17*r,.06*r,.040*r)),.01*r,True) for q in(-1,1)]
    limb(s,(x,y-.12*r,z+.12*r),(x,y-(.36-.06*smile)*r,z-(.36-.03*smile)*r),(.085+.02*smile)*r,(.13+.03*smile)*r,(.08+.06*smile)*r); [E((q*(.13+.05*smile),-.26+.05*smile,-.42),(.10+.02*smile,.12,.08+.015*smile),.04) for q in(-1,1)]
    E((0,-.13,-.72),(.27,.12,.055),.04); E((0,-.10,-.83),(.22,.12,.06),.04); limb(s,(x-.24*r,y-.20*r,z-.775*r),(x+.24*r,y-.20*r,z-.775*r),.022*r,.022*r,.02*r,True)
    for q in(-1,1): limb(s,(x+q*.05*r,y-.22*r,z-.60*r),(x+q*.44*r,y-.02*r,z-(.84-.06*smile)*r),.065*r,.035*r,.03*r)
    if smile: [(E((q*.40,-.10,-.010),(.215,.20,.075),.012,True),E((q*.40,.17,-.012),(.20,.185,.12),.004),E((q*.39,-.012,-.012),(.055,.03,.055),.004)) for q in(-1,1)]
    if beard: E((0,.10,-1.22),(.36,.24,.24),.05); limb(s,(x,y+.06*r,z-1.34*r),(x,y-.04*r,z-(1.3+.75*beard)*r),.24*r,.05*r,.08*r); [limb(s,(x+u*r,y-.18*r,z-1.15*r),(x+u*.45*r,y-.14*r,z-(1.25+.65*beard)*r),.018*r,.012*r,.02*r,True) for u in(-.18,-.06,.07,.19)]
def fist(s,c,axis,r,side=1.,k=.02,to=(0,-1.,0)):
    """hand closed round a shaft that runs along `axis`; `to`: where the knuckles point"""
    c=np.asarray(c,float); a=np.asarray(axis,float)/np.linalg.norm(axis); n=np.asarray(to,float); n-=a*(n@a); n/=np.linalg.norm(n); b=np.cross(a,n)*side
    limb(s,c-b*r*.55-a*r*.7,c-b*r*.55+a*r*.7,r*.85,None,k)
    for i in range(4):
        o=c+a*r*(.95-.62*i); P=[o-b*r*.75+n*r*.35,o+n*r*1.05-b*r*.1,o+b*r*.72+n*r*.55,o+b*r*.78-n*r*.2]; [limb(s,p,q,r*.32,r*.29,r*.10) for p,q in zip(P[:-1],P[1:])]
    limb(s,c-b*r*.7+a*r*1.0,c+n*r*.6+a*r*1.45+b*r*.2,r*.34,r*.27,r*.12)
def admiral(h=.0185):
    """standing commander in scale armour, 6.5 m with the bronze plate he stands on: sword in the right hand, left fist on the hip.
    Heights and widths were read off a level telephoto of the front and one of the back."""
    s=Field((-2.24,-1.46,-.02),(1.72,1.34,6.56),h); P=s.P; x,y,z=P[...,0],P[...,1],P[...,2]; pc=PchipInterpolator
    # robe under the armour: a few broad folds that open from the waist and swing to the left foot
    robe=Body([.34,.60,1.0,1.53,2.27,2.87,3.42],[1.27,1.25,1.13,.99,.87,.78,.70],[1.02,.99,.88,.77,.68,.60,.52],[0,0,-.07,-.13,-.13,-.13,-.13],[.02,.02,.02,.02,.02,.02,.02]); q=robe.polar(P); t=q[1]
    hem=ease((3.1-z)/2.6); u=t-.34*hem*np.cos(t*.5); f=pleats(u,[-1.55,-1.05,-.62,-.16,.30,.80,1.35,1.9,2.45,2.95,-2.75,-2.15],[.20,.17,.15,.17,.17,.20,.22,.20,.20,.20,.22,.24],[.9,.6,1.,.8,1.,.9,1.,.8,1.,.8,1.,.8])+.35*pleats(u,[-.86,-.40,.08,.56],[.055]*4,[.8,1,1,1])
    d=robe.field(P,q)-(hem*(.21*f-.10)).astype(np.float32); wave=np.maximum(.49-.22*np.sin(t)*(np.abs(t)<1.6)-.22*np.sign(t)*(np.abs(t)>=1.6)*np.clip((np.pi-np.abs(t))/1.54,0,1)+.035*np.sin(t*7),.35); s.u(np.maximum(d,(wave-z)*.8),.01)
    # skirts of scales with a corded edge, open in front
    T_=lambda v,w:robe.turn(v,w)
    K=[(-np.pi,1.72),(-2.62,1.42),(-2.1,1.18),(-1.57,1.24),(T_(-1.04,1.34),1.31),(T_(-.80,1.52),1.50),(T_(-.52,1.97),1.97),(T_(-.35,2.6),2.60),(T_(-.27,3.05),3.05),(T_(-.23,3.38),3.42),(T_(-.20,3.05),3.05),(T_(-.13,2.42),2.42),(T_(.08,1.82),1.82),(T_(.42,1.36),1.36),(T_(.68,1.19),1.19),(1.45,1.30),(2.05,1.20),(2.6,1.40),(np.pi,1.72)]
    zb=pc(*zip(*K)); tc=np.clip(t,-np.pi,np.pi); zt=zb(tc).astype(np.float32); skirt=Body([1.0,1.53,2.27,2.87,3.46],[1.17,1.05,.92,.83,.75],[.93,.83,.73,.65,.57],[-.09,-.13,-.13,-.13,-.13],.02); qs=skirt.polar(P); low=(z>1.05)&(z<3.6)&(qs[0]<1.5)
    d=skirt.field(P,qs)+.020-.042*scales(t*.95,z,.128,.102); s.u(np.where(low,np.maximum(np.maximum(d,(zt-z)*.62),z-3.34),9.).astype(np.float32),.012)
    tt=np.linspace(-np.pi,np.pi,1500); chain(s,skirt.at(tt,zb(tt),.03),.044,.010,.072); chain(s,skirt.at(tt,zb(tt)+.095,.022),.018,.010)
    top=pc([-np.pi,-1.5,T_(-.86,2.7),T_(-.66,2.7),T_(-.50,3.0),T_(-.25,3.3),T_(-.02,3.06),T_(.10,2.84),T_(.40,2.69),1.5,np.pi],[2.66,2.66,2.64,2.70,3.02,3.42,3.06,2.82,2.69,2.68,2.66]); z2=top(tc).astype(np.float32)
    d=skirt.field(P,qs)-.050-.042*scales(t*.98+.05,z,.128,.102); s.u(np.where(low,np.maximum(np.maximum(d,(z2-z)*.75),z-3.26),9.).astype(np.float32),.015); chain(s,skirt.at(tt,top(tt),.085),.040,.010,.072)
    # chest in scale armour, belt and waist cloth
    torso=Body([3.15,3.5,3.76,4.1,4.4,4.65,4.85,4.98],[.77,.73,.70,.73,.76,.72,.50,.30],[.57,.53,.52,.55,.55,.46,.33,.25],[-.13,-.15,-.16,-.15,-.14,-.14,-.15,-.16],[.02,.02,.02,.02,.04,.05,.04,.03]); qt=torso.polar(P); td=torso.field(P,qt); g=scales(qt[1]*.72,z,.125,.100)
    s.u(td+.012-.030*g*ease((z-3.96)/.04)*ease((4.70-z)/.05),.03); band=lambda z0,z1,o,k=.012:s.u(np.maximum(td-o,np.maximum(z0-z,z-z1)),k)
    band(3.83,3.93,.045); band(3.765,3.795,.030); band(3.50,3.76,.020)
    over=np.minimum(td,skirt.field(P,qs)-.03); front=y-.1
    hip=lambda v,w,o:np.where((w>3.40)[:,None],torso.at(v,w,o),skirt.at(v,w,o)); rise=pc([-np.pi,-2.2,-1.5,-.9,-.13,.7,1.5,2.2,np.pi],[3.27,3.24,3.14,3.28,3.62,3.36,3.20,3.24,3.27])
    s.u(np.maximum(over-.040,np.maximum(rise(tc).astype(np.float32)+.02-z,z-3.62)),.02)      # cloth parted over the plate in front, wound round behind
    ts=np.linspace(-np.pi,np.pi,70); [chain(s,hip(ts,np.minimum(rise(ts)+o*(1-.55*np.exp(-((ts+.13)/.5)**2)),3.64),.095+.014*np.sin(ts*3+j*2)),r_,.03) for j,(o,r_) in enumerate(((.045,.062),(.150,.052),(.245,.058),(.335,.045)))]
    a=np.abs(x+.25)-(.47-.20*np.clip(z-3.25,0,None)); b=3.11-z; rim=np.hypot(np.maximum(a+.12,0),np.maximum(b+.12,0))+np.minimum(np.maximum(a,b)+.12,0)-.12
    hang=rise(tc).astype(np.float32)+.03; [s.u(np.maximum(np.maximum(over-o,e),np.maximum(z-hang,front)),.008) for o,e in((.095,rim),(.125,np.abs(rim+.034)-.022))]
    c=torso.at(-.13,4.24,.015); near(s,c,.2,lambda f:np.maximum(np.abs(np.hypot(f.P[...,0]-c[0],f.P[...,2]-c[2])-.082)-.014,np.abs(f.P[...,1]-c[1])-.05),.01); dab(s,c,(.050,.040,.050),.01)
    for i,(r0,z0) in enumerate(((.60,4.70),(.53,4.79),(.45,4.87))): th=np.linspace(0,2*np.pi,40); chain(s,np.stack([-.15+r0*np.sin(th),.04-r0*.80*np.cos(th),z0-.14*np.cos(th)],-1),.078-.012*i,.05)
    # shoulder guards that slope from the neck over the upper arm, with a corded edge
    def guard(q,a,b,r0,r1,E):
        a,b=np.array(a,float),np.array(b,float); X=q*x; e=s.cap(a*[q,1,1],b*[q,1,1],r0,r1); ed=pc(*zip(*E)); lo_=ed(np.clip(X,E[0][0],E[-1][0])).astype(np.float32)-.06*np.abs(y-.1); w=(X-a[0])*.45+z*.9
        s.u(np.where(X>.1,np.maximum(e+.012-.040*scales(y*1.0+.4*X,w,.135,.108),(lo_-z)*.7),9.).astype(np.float32),.015); Q=[]; ax=(b-a)/np.linalg.norm(b-a)
        for m in np.linspace(-2.05,2.05,90):      # lower edge: walk each half-circle round the arm down to the edge line
            v=np.linspace(1.75,-1.2,120); C=b if abs(m)<1.2 else a+(b-a)*np.clip(1-(abs(m)-1.2)/.85,0,1); r=r1 if abs(m)<1.2 else r0+(r1-r0)*np.clip(1-(abs(m)-1.2)/.85,0,1); k=np.clip(m,-1.2,1.2)*np.pi/2/1.2
            p=np.stack([C[0]+r*np.cos(v)*np.cos(k),C[1]+r*np.cos(v)*np.sin(k),C[2]+r*np.sin(v)],-1); g_=p[:,2]-(ed(np.clip(p[:,0],E[0][0],E[-1][0]))-.06*np.abs(p[:,1]-.1)); i=np.argmax(g_<0) if (g_<0).any() else -1; Q.append(p[i]*[q,1,1])
        chain(s,Q,.040,.010,.072)
    cuff=lambda a,b,r0,r1,n,dep:[near(s,np.array(a)+(np.array(b)-np.array(a))*(i+.5)/n,r0*1.5,lambda f,i=i:np.abs(f.cap(a,b,r0,r1))+9*np.clip(np.abs(((f.P-np.array(a,np.float32))@(np.array(b)-np.array(a)).astype(np.float32))/np.sum((np.array(b)-np.array(a))**2)-(i+.5)/n+.05*np.sin(5*f.P[...,1]))-.03,0,None)-dep,.05) for i in range(n)]
    limb(s,(.72,.06,4.42),(1.24,.20,4.00),.31,.30,.06); limb(s,(1.24,.20,4.00),(.93,-.20,3.38),.295,.175,.07); cuff((1.24,.20,4.00),(.93,-.20,3.38),.295,.175,3,.028); limb(s,(.95,-.20,3.40),(.84,-.36,3.26),.15,.13,.04); fist(s,(.80,-.44,3.22),(.25,-.1,1.),.13,-1,.02,(-.55,-.9,0))
    guard(1,(.36,.05,4.52),(1.14,.15,4.27),.40,.40,[(.1,4.96),(.37,4.84),(.70,4.30),(1.1,4.12),(1.6,4.08)])
    limb(s,(-.80,.05,4.30),(-1.05,.0,3.56),.31,.30,.08); limb(s,(-1.05,.0,3.56),(-1.56,-.36,3.70),.29,.16,.08); cuff((-1.05,.0,3.56),(-1.56,-.36,3.70),.29,.16,3,.026); guard(-1,(.52,.05,4.46),(.96,.03,4.12),.38,.37,[(.1,4.96),(.50,4.86),(.84,4.42),(1.10,4.02),(1.5,3.84)])
    # sword: wrapped grip, guard, scabbard standing on the plate, cord
    A,B_=np.array([-2.03,-.52,5.35]),np.array([-1.29,-.62,.40]); ax=(B_-A)/np.linalg.norm(B_-A); on=lambda u,o=(0,0,0):A+(B_-A)*u+np.array([-.05*np.sin(np.pi*u),0,0])+np.array(o)
    [limb(s,on(a),on(b),.100 if b<=.26 else .132-.030*b,None,.01) for a,b in zip(np.linspace(0,1,17)[:-1],np.linspace(0,1,17)[1:])]; near(s,on(.005),.3,lambda f:f.ell_axis(on(.005),ax,.07,.135),.02)
    for i in range(12): p=on(.026+i*.0185); near(s,p,.2,lambda f:f.ell_axis(p,ax,.030,.122),.008)
    for u,l,r in((.258,.042,.275),(.372,.055,.146),(.50,.030,.138),(.968,.12,.118)): near(s,on(u),r+.08,lambda f:f.ell_axis(on(u),ax,l,r),.012)
    fist(s,on(.312),ax,.145,1,.02,(.0,-1,0)); limb(s,(-1.54,-.35,3.70),on(.315,(.08,.05,0)),.155,.13,.05)
    chain(s,[on(.385,(.11,-.02,0)),on(.43,(.19,-.04,0)),on(.50,(.17,-.06,0)),on(.57,(.23,-.05,0)),on(.64,(.24,-.04,0)),on(.70,(.17,-.05,0)),on(.73,(.09,-.06,0))],.026,.012)
    # boots and the plate
    limb(s,(-.70,-.66,.70),(-1.02,-.92,.58),.24,.19,.06); limb(s,(-1.00,-.90,.54),(-1.27,-1.12,.53),.18,.075,.05); limb(s,(-.80,-.74,.415),(-1.27,-1.12,.42),.13,.07,.02); limb(s,(.74,-.58,.62),(1.02,-.80,.52),.20,.16,.05); limb(s,(1.0,-.78,.50),(1.24,-.98,.48),.15,.065,.04); limb(s,(.84,-.66,.41),(1.24,-.98,.41),.11,.06,.02)
    slabs(s,(0,-.06,.18),(1.45,1.24,.19),.05,.02)
    # head: tall helmet with a brim, a spire that ends in three prongs, and wide neck guards of scales
    hx=-.16; face=Field((hx-.40,-.86,4.52),(hx+.40,.24,5.70),h*.46); head(face,(hx,-.355,5.35),.255,.95); s.u(np.maximum(s.ell((hx,.02,5.53),(.325,.38,.44)),5.52-z),.012)
    near(s,(hx,0,5.55),.6,lambda f:np.maximum(np.hypot((f.P[...,0]-hx)/.350,f.P[...,1]/.415)*.38-.38,np.abs(f.P[...,2]-5.55)-.032),.012); near(s,(hx,-.30,5.56),.45,lambda f:np.maximum(np.maximum(np.abs(np.hypot((f.P[...,0]-hx)/.34,(f.P[...,1]+.02)/.52)-.98)*.4-.020,f.P[...,1]+.16),np.abs(f.P[...,2]-5.53-.12*(f.P[...,1]+.40))-.032),.012)
    hood=Body([4.62,4.86,5.22,5.58],[.73,.61,.44,.335],[.70,.60,.48,.40],hx,[.10,.07,.04,.02]); qg=hood.polar(P); gap=.255+.27*(5.5-z); shell=np.maximum(np.abs(hood.field(P,qg)+.03)-.040,-np.where(y<0,(np.abs(x-hx)-gap)*.8,.5)); edge=4.70+.10*(np.abs(qg[1])<1.7)+.025*np.cos(qg[1]*9)
    s.u(np.where((z>edge)&(z<5.60),shell+.010-.032*scales(qg[1]*.52,z,.115,.092),9).astype(np.float32),.012)
    for q_ in(-1,1): v=np.linspace(4.80,5.52,14); X=hx+q_*(.255+.27*(5.5-v)); c=np.clip((X-hood.X(v))/hood.A(v),-1,1); chain(s,np.stack([X,hood.Y(v)-hood.B(v)*np.sqrt(np.clip(1-c*c,.02,1)),v],-1),.026,.012)
    th=np.r_[np.linspace(1.75,2*np.pi-1.75,80)]; chain(s,hood.at(th,4.70+.025*np.cos(th*9),-.0),.034,.012)
    limb(s,(hx,0,5.94),(hx,0,6.01),.060,.045,.02); near(s,(hx,0,6.12),.25,lambda f:f.ell((hx,0,6.12),(.070,.070,.125)),.01); chain(s,[(hx-.105,0,6.49),(hx-.092,0,6.40),(hx-.05,0,6.32),(hx,0,6.29),(hx+.05,0,6.32),(hx+.092,0,6.40),(hx+.105,0,6.49)],.022,.01); limb(s,(hx,0,6.22),(hx,0,6.50),.026,.018,.01)
    # cloak hung from the neck: it widens downwards and turns up at the foot
    cz=np.clip((4.8-z)/2.9,0,1); cx=-.05; w=.33+.50*cz; bk=np.interp(cz,[0,.25,.45,.7,1],[.52,.70,.83,.88,.98]); wv=.060*np.cos((x-cx)*9.5+2.2*cz)+.025*np.cos((x-cx)*21-1.5*cz); yb=bk+wv-.55*np.abs(x-cx)**2*(.8-.4*cz); s.u((np.maximum(np.maximum(np.abs(y-yb)-.050,np.abs(x-cx)-w),np.maximum(1.92+.10*(x-cx)-z,z-4.80))*.8).astype(np.float32),.03)
    e=np.abs((z-2.28)+.24*(x-cx+.2))-(.21-.20*np.clip((x-cx+w)/(2*w),0,1)); s.u((np.maximum(np.maximum(np.abs(y-yb-.075)-.045,np.abs(x-cx)-w*.98),e)*.8).astype(np.float32),.02)
    e=np.maximum(np.abs(x+.10-.18*(4.6-z))-.20,np.abs(z-4.50)-.30); s.u((np.maximum(np.abs(y-yb-.085)-.050,e)*.8).astype(np.float32),.03); chain(s,[(-.30,.66,4.24),(-.02,.72,4.32),(.16,.66,4.46)],.055,.04)
    s.d[...,0]=np.maximum(s.d[...,0],.01); return s,face
def cast(s,mat,tris):
    """field -> simplified smooth mesh"""
    import fast_simplification as fs; from skimage.measure import marching_cubes
    v,f,_,_=marching_cubes(s.d,0); v=(v*s.h+s.lo).astype(np.float32); f=f[:,::-1].astype(np.int32)
    if len(f)>tris: v,f=fs.simplify(v,f,1-tris/len(f))
    m=M(); m.add(v,[list(map(int,a)) for a in f],None,I[mat],.5,True); return m
# ---------------------------------------------------------------- dressed stone and lettering
def stones(g,surf,us,zs,mat='granite',gap=.012,deep=.022,n=(1,1),R=None,shift=0.):
    """dressed blocks on a surface surf(u,z)->points: every block a panel with bevelled edges and dark joints. us: list of joints in u for each course (or one list), zs: course heights"""
    R=R or np.random.default_rng(5)
    for i,(z0,z1) in enumerate(zip(zs[:-1],zs[1:])):
        U=us[i%len(us)] if np.ndim(us[0]) else us
        for a,b in zip(U[:-1],U[1:]):
            u=np.linspace(a,b,n[0]+1); v=np.linspace(z0,z1,n[1]+1); P=surf(*np.meshgrid(u,v,indexing='ij')); du=P[-1].mean(0)-P[0].mean(0); dv=P[:,-1].mean(0)-P[:,0].mean(0); W_,H_=np.linalg.norm(du),np.linalg.norm(dv); N=np.cross(du,dv); N/=np.linalg.norm(N)
            eu,ev=min(.3,gap/W_)*(b-a),min(.3,gap/H_)*(z1-z0); q=lambda p,o:P_(surf,p,o,N); r=R.uniform(.25,.75)
            f=lambda e,o:surf(*np.meshgrid(np.linspace(a+eu*e,b-eu*e,n[0]+1),np.linspace(z0+ev*e,z1-ev*e,n[1]+1),indexing='ij'))-N*o
            top=f(2,0.); low=f(0,deep); grid(g,top,I[mat],rnd=r,smooth=False); A,B=top.shape[:2]
            ring=lambda G:np.r_[G[:,0],G[-1,1:],G[-2::-1,-1],G[0,-2:0:-1]] if B>1 else G; o_,i_=ring(low),ring(top); k=len(o_)
            for j in range(k): j2=(j+1)%k; quad(g,E4,o_[j],o_[j2],i_[j2],i_[j],mat,r)
def ribbon(g,W,P,w,t,mat,y=0.):
    """raised brush stroke along P [(x,z)], widths w (start, end), standing t out of the plane y"""
    P=np.asarray(P,float); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; ws=np.linspace(w[0],w[1],len(P))[:,None]/2; L,R=P+n*ws,P-n*ws; O=np.r_[R,L[::-1]]
    v=lambda p,o:(p[0],y-o,p[1])
    for i in range(len(P)-1): quad(g,W,v(R[i],t),v(R[i+1],t),v(L[i+1],t),v(L[i],t),mat)
    for i in range(len(O)): j=(i+1)%len(O); quad(g,W,v(O[i],0),v(O[j],0),v(O[j],t),v(O[i],t),mat)
def deck(g,P,z0,z1,mat,side=None,T=None):
    """level slab over the outline P [(x,y)]: top face and sides"""
    P=np.asarray(P,float); P=P if area(P)>0 else P[::-1]; W=np.eye(4) if T is None else T; tr,_=tri(P); up=lambda q:q if np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]])>0 else q[::-1]; r=float(kr.random())*.3+.35
    V=np.c_[P,np.full(len(P),z1)]; g.add(V@W[:3,:3].T+W[:3,3],[[int(i) for i in up(q)] for q in tr],[[tuple(P[int(i)]) for i in up(q)] for q in tr],I[mat],r)
    for a,b in zip(P,np.roll(P,-1,0)): quad(g,W,(*a,z0),(*b,z0),(*b,z1),(*a,z1),side or mat,r)
kr=np.random.default_rng(8)
# brush strokes of the inscriptions in a unit square, each a polyline
INK={'忠':[[(.22,.92),(.24,.62)],[(.22,.90),(.78,.92),(.74,.63)],[(.24,.65),(.74,.66)],[(.50,1.04),(.49,.44)],[(.12,.30),(.05,.08)],[(.27,.36),(.30,.08),(.48,.0),(.72,.04),(.74,.16)],[(.46,.38),(.56,.24)],[(.76,.36),(.93,.16)]],
 '武':[[(.24,.92),(.50,.94)],[(.06,.74),(.82,.80)],[(.36,.66),(.35,.10)],[(.36,.42),(.54,.44)],[(.16,.50),(.17,.10)],[(.04,.05),(.56,.16)],[(.60,1.02),(.66,.42),(.80,.12),(.98,.0),(.96,.18)],[(.76,.98),(.88,.88)]],
 '公':[[(.36,.94),(.26,.72),(.04,.50)],[(.60,.96),(.74,.72),(.98,.52)],[(.48,.56),(.34,.30),(.16,.10),(.76,.18)],[(.64,.36),(.86,.04)]],
 '李':[[(.10,.80),(.90,.82)],[(.50,1.02),(.50,.50)],[(.46,.78),(.28,.60),(.04,.50)],[(.54,.78),(.72,.62),(.98,.52)],[(.26,.46),(.72,.48),(.54,.34)],[(.53,.36),(.54,.04),(.40,.06)],[(.06,.24),(.94,.27)]],
 '舜':[[(.70,1.02),(.24,.94)],[(.22,.86),(.30,.74)],[(.46,.88),(.50,.76)],[(.78,.90),(.66,.74)],[(.10,.68),(.06,.52)],[(.10,.68),(.92,.69),(.86,.54)],[(.26,.58),(.18,.36),(.04,.22)],[(.24,.52),(.44,.52),(.32,.22),(.08,.0)],[(.22,.40),(.32,.32)],[(.54,.52),(.92,.53)],[(.52,.26),(.98,.28)],[(.76,.60),(.76,.0)],[(.58,.48),(.58,.28)]],
 '臣':[[(.14,.96),(.16,.02)],[(.14,.94),(.88,.96)],[(.52,.94),(.52,.70)],[(.18,.70),(.82,.72),(.80,.32)],[(.18,.33),(.82,.34)],[(.52,.32),(.52,.06)],[(.16,.05),(.94,.06)]],
 '將':[[(.32,1.0),(.32,.0)],[(.08,.92),(.10,.62),(.32,.64)],[(.02,.42),(.32,.44)],[(.18,.42),(.04,.06)],[(.64,1.02),(.44,.72)],[(.60,.92),(.92,.92),(.72,.68),(.42,.54)],[(.60,.82),(.66,.76)],[(.56,.70),(.62,.64)],[(.38,.42),(.98,.44)],[(.80,.56),(.80,.02),(.66,.06)],[(.52,.32),(.62,.20)]],
 '軍':[[(.12,.92),(.08,.74)],[(.12,.91),(.92,.92),(.84,.76)],[(.24,.76),(.76,.77)],[(.24,.62),(.26,.34)],[(.24,.62),(.78,.63),(.74,.35)],[(.26,.48),(.74,.49)],[(.26,.35),(.74,.36)],[(.04,.20),(.98,.22)],[(.50,.88),(.50,-.04)]],
 '像':[[(.26,1.0),(.04,.54)],[(.18,.74),(.18,.0)],[(.54,1.02),(.34,.76)],[(.50,.92),(.76,.92),(.66,.80)],[(.40,.78),(.42,.58)],[(.40,.78),(.90,.79),(.86,.59)],[(.42,.60),(.86,.60)],[(.64,.78),(.60,.58),(.34,.42)],[(.52,.50),(.68,.30),(.66,.04),(.52,.02)],[(.62,.40),(.32,.22)],[(.66,.26),(.30,.04)],[(.92,.52),(.72,.38)],[(.70,.36),(.98,.06)]],
 '세':[[(.26,.90),(.20,.50),(.02,.12)],[(.24,.56),(.44,.18)],[(.44,.56),(.62,.56)],[(.62,.94),(.62,.04)],[(.88,1.0),(.88,.0)]],'종':[[(.16,.94),(.84,.94)],[(.50,.93),(.36,.74),(.12,.62)],[(.52,.86),(.88,.62)],[(.50,.60),(.50,.46)],[(.02,.44),(.98,.44)],[(.50,.34),(.28,.28),(.22,.16),(.30,.05),(.50,.0),(.70,.05),(.78,.16),(.72,.28),(.50,.34)]],
 '대':[[(.06,.84),(.50,.84)],[(.08,.84),(.08,.20),(.54,.24)],[(.68,.98),(.68,.02)],[(.92,1.0),(.92,.0)],[(.68,.52),(.92,.52)]],'왕':[[(.34,.96),(.16,.90),(.10,.77),(.18,.64),(.36,.60),(.52,.66),(.58,.78),(.50,.91),(.34,.96)],[(.34,.58),(.34,.44)],[(.02,.42),(.66,.46)],[(.80,1.0),(.80,.34)],[(.80,.68),(.98,.68)],[(.50,.32),(.28,.27),(.22,.15),(.30,.05),(.50,.0),(.70,.05),(.78,.15),(.72,.27),(.50,.32)]]}
def write(g,W,text,x,z,e,mat,w=.12,t=.05,y=0.,down=False,pitch=1.4):
    """letters e high from the brush strokes above; down: one under another from the top"""
    for i,c in enumerate(text):
        o=np.array([x-e/2,z-e-i*e*pitch]) if down else np.array([x+i*e*pitch-e/2,z])
        for s in INK[c]: ribbon(g,W,o+np.array(s)*e,(w*e*1.15,w*e*.75) if len(s)<8 else (w*e*.9,)*2,t,mat,y)
# ---------------------------------------------------------------- the admiral's pedestal
def turtleship(g,W,mat='blackmetal'):
    """iron-backed warship: bluff bow with a dragon's head, planked sides with gun ports, a ridged roof set with spikes, eight oars a side. Bow at -Y, 2.9 m long, keel at z=0"""
    m=M(); ys=np.array([-1.32,-.9,-.3,.4,1.0,1.36]); wb=np.array([.40,.47,.50,.50,.46,.38]); wt=np.array([.60,.68,.72,.72,.68,.58]); rise=np.array([.10,.03,0,0,.05,.16])
    lo=np.stack([np.c_[-wb,ys,.10+rise],np.c_[-wt,ys*1.03,.46+rise*.6]],1); hi=np.stack([np.c_[wt,ys*1.03,.46+rise*.6],np.c_[wb,ys,.10+rise]],1); grid(m,lo,I[mat],smooth=False,flip=True); grid(m,hi,I[mat],smooth=False,flip=True)
    for y_,s in((0,-1),(-1,1)): a,b=wb[y_],wt[y_]; r=rise[y_]; P=[(-a,ys[y_],.10+r),(a,ys[y_],.10+r),(b,ys[y_]*1.03,.46+r*.6),(-b,ys[y_]*1.03,.46+r*.6)]; quad(m,E4,*(P if s<0 else P[::-1]),mat)
    quad(m,E4,*[(x,y,.105) for x,y in((-.5,1.36),(.5,1.36),(.5,-1.32),(-.5,-1.32))],mat)
    box(m,(0,0,.50),(1.62,2.86,.075),0,I[mat],.4); box(m,(0,0,.72),(1.42,2.70,.40),0,I[mat],.5); box(m,(0,0,.93),(1.52,2.80,.05),0,I[mat],.4)
    for s in(-1,1):       # planks, posts and gun ports
        for z in(.62,.74,.86): box(m,(s*.715,0,z),(.02,2.72,.014),0,I[mat],.2)
        for y in np.linspace(-1.3,1.3,10): box(m,(s*.722,y,.72),(.035,.05,.40),0,I[mat],.4)
        for y in np.linspace(-1.155,1.155,9): bump(m,frame((s*.71,y,.70),(0,s,0),(-s,0,0),(0,0,1)),-.07,.07,-.055,.055,.03,mat); limb_=[(s*.73,y,.72),(s*.80,y,.72)]; rod(m,*limb_,.028,mat,6)
        for y in np.linspace(-1.05,1.05,8): a=np.array([s*.70,y,.46]); b=np.array([s*1.28,y+.30,-.06]); rod(m,a,b,.018,mat,5); c=b-(b-a)*.25; sweep(m,[(-.045,-.008),(.045,-.008),(.045,.008),(-.045,.008)],[c,b],I[mat])
    for e,s in((-1.36,-1),(1.36,1)):
        for x in(-.46,0,.46): bump(m,frame((x,e,.72),(-s,0,0),(0,-s,0),(0,0,1)),-.11,.11,-.08,.08,.025,mat)
        for x in np.linspace(-.70,.70,5): box(m,(x,e,.72),(.05,.03,.40),0,I[mat],.4)
    a=np.linspace(-1,1,11); yy=np.linspace(-1.36,1.36,12); R=np.array([[(.74*u*(1-.10*abs(v/1.36)**3),v,.95+.27*np.sqrt(1-abs(u)**2.2)*(1-.12*abs(v/1.36)**4)) for v in yy] for u in a]); grid(m,R,I[mat],smooth=False,flip=False)
    for v,s in((-1.36,-1),(1.36,1)): E=[(p[0],p[2]) for p in R[:,0 if s<0 else -1]]; poly(m,frame((0,v,0),(1,0,0) if s<0 else (-1,0,0),(0,1,0) if s<0 else (0,-1,0),(0,0,1)),[(x*(1 if s<0 else -1),z) for x,z in E],0,mat)
    for v in np.linspace(-1.25,1.25,13):
        for u in np.linspace(-.86,.86,7): x=.74*u; z=.95+.27*np.sqrt(1-abs(u)**2.2); lathe(m,[(.014,-.02),(.0,.115)],4,I[mat],c=(x,v,z),cap=False)
    # dragon's head on a raised neck, the stern post, two mast stumps, the anchor and its rope
    s=Field((-.26,-1.80,.86),(.26,-1.08,1.80),.0165); E=lambda c,r,k=.02,cut=False:dab(s,c,r,k,cut=cut)
    for i,(a_,b_) in enumerate(zip([(0,-1.18,.92),(0,-1.30,1.12),(0,-1.34,1.30)],[(0,-1.30,1.12),(0,-1.34,1.30),(0,-1.36,1.46)])): limb(s,a_,b_,.125-.012*i,.115-.012*i,.02)
    for i in range(7): t=i/6; near(s,(0,-1.27-.10*t,.98+.44*t),.2,lambda f:f.ell_axis((0,-1.25-.11*t,.98+.44*t),(0,-.25,.97),.016,.135-.02*t),.012)
    E((0,-1.40,1.54),(.115,.15,.105)); E((0,-1.56,1.56),(.080,.12,.055)); E((0,-1.52,1.45),(.070,.11,.030)); E((0,-1.62,1.505),(.055,.10,.022),.01,True); E((0,-1.66,1.60),(.050,.035,.032))
    for q in(-1,1): E((q*.065,-1.47,1.61),(.038,.045,.034),.01); limb(s,(q*.055,-1.40,1.62),(q*.10,-1.20,1.76),.026,.010,.02); limb(s,(q*.09,-1.38,1.50),(q*.19,-1.25,1.58),.035,.010,.02); limb(s,(q*.05,-1.64,1.55),(q*.12,-1.74,1.62),.010,.005,.01)
    for i in range(5): E((0,-1.28+.02*i,1.60-.13*i),(.016,.05,.055),.01)
    d=cast(s,mat,3600); m.merge(d); rod(m,(0,1.30,1.0),(0,1.44,1.62),.022,mat,5); box(m,(0,1.44,1.50),(.012,.26,.16),0,I[mat],.5)
    for y in(-.45,.55): rod(m,(0,y,1.15),(0,y,1.46),.035,mat,6)
    rod(m,(-.66,-1.45,1.02),(-.18,-1.45,.72),.020,mat,5); rod(m,(-.52,-1.47,1.10),(-.66,-1.45,1.02),.018,mat,5); rod(m,(-.74,-1.47,.92),(-.66,-1.45,1.02),.018,mat,5); [rod(m,(-.30+.05*k,-1.46,.80-.03*(k%2)),(-.25+.05*k,-1.46,.80-.03*((k+1)%2)),.012,mat,4) for k in range(5)]
    [box(m,(0,y,.05),(1.5,.30,.13),0,I[mat],.3) for y in(-.85,.85)]; g.merge(m,W)
def drum(g,W,mat='blackmetal',L=1.55,r=.62):
    """barrel drum lying on its side on a low cradle, its skins nailed round the rim; axis along X"""
    m=M(); B=frame((0,0,0),(0,1,0),(0,0,1),(1,0,0)); q=M(); a=np.linspace(-1,1,9); lathe(q,[(0,-L/2)]+[(r*(1-.17*v*v),v*L/2) for v in a]+[(0,L/2)],24,I[mat],cap=False)
    for s in(-1,1):
        lathe(q,[(r*.845,s*(L/2-.10)),(r*.885,s*(L/2-.08)),(r*.875,s*(L/2-.02))][::s],24,I[mat],cap=False)
        for k in range(28): t=k/28*2*np.pi; box(q,(0,0,0),(.035,.035,.035),0,I[mat],.7,T=T((np.cos(t)*r*.87,np.sin(t)*r*.87,s*(L/2-.05)),rz=t))
    m.merge(q,T((0,0,r+.16))@B)
    for s in(-1,1): extrude(m,[(-.62,0),(.62,0),(.55,.34),(.30,.20),(0,.15),(-.30,.20),(-.55,.34)],.12,I[mat],T=T((s*.42-.06,0,0),rz=np.pi/2)@T(rx=np.pi/2)); 
    box(m,(0,-.55,.07),(1.1,.10,.12),0,I[mat],.4); box(m,(0,.55,.07),(1.1,.10,.12),0,I[mat],.4); g.merge(m,W)
def surge(n=(46,96),seed=0,W=2.7,H_=6.2):
    """heights of a stone relief of a sea fight: rolling crests below, hulls with masts and figures among them, cloud above. (nx,nz) field over W by H_ metres"""
    R=np.random.default_rng(seed); x=np.linspace(0,W,n[0])[:,None]; z=np.linspace(0,H_,n[1])[None]; h=np.zeros(n)
    for k in range(8):        # lapped rows of cresting waves, each crest curled over to one side
        z0=.10+k*.40; L=.62+.10*(k%2); p=.31*(k%2)+.13*R.random(); u=((x+p)/L)%1.; c=z0+.34*np.where(u<.62,(u/.62)**1.5,((1-u)/.38)**.8); e=c-z; top=np.where((e>0)&(e<.62),.05+.10*np.exp(-(e/.055)**2)+.045*np.exp(-((e-.16)/.035)**2)+.035*np.exp(-((e-.28)/.035)**2),0); q=np.hypot((u-.60)*L,z-c+.075); top=np.where((q<.085)&(q>.03),np.maximum(top,.15),top); h=np.where((e>0)&(e<.62),top,h)
    B=lambda cx,cz,rx,rz,t,ang=0.:(lambda u,v:np.clip(1-(u/rx)**2-(v/rz)**2,0,1)**.5*t)((x-cx)*np.cos(ang)+(z-cz)*np.sin(ang),-(x-cx)*np.sin(ang)+(z-cz)*np.cos(ang))
    for cx,cz,a in((.95,2.25,.10),(1.75,3.45,-.08),(.85,4.45,.06)):       # hulls, decks, masts and crews
        for q in(B(cx,cz,.85,.20,.20,a),B(cx,cz+.24,.70,.12,.17,a),B(cx+.1,cz+.75,.035,.55,.14,a)): h=np.maximum(h,q)
        for i in range(5): u=cx-.55+i*.27; v=cz+.42+.05*R.random(); h=np.maximum(h,B(u,v,.075,.20,.19)); h=np.maximum(h,B(u,v+.24,.055,.065,.19)); h=np.maximum(h,B(u+.10,v+.10,.13,.022,.17,R.uniform(.2,1.1)))
    for k in range(26): h=np.maximum(h,B(R.uniform(.2,W-.2),R.uniform(4.7,H_-.1),R.uniform(.12,.30),R.uniform(.06,.12),.13))
    edge=np.minimum(np.minimum(x,W-x)/.10,np.minimum(z,H_-z)/.10).clip(0,1); return gaussian_filter(h,(.45,.45))*edge*.85
def jet(h,seed=0):
    """one spout of a plaza fountain: an uneven rope of water that swells and breaks into drops, in a thin veil of spray"""
    R=np.random.default_rng(seed); m=M(); F=I['foam']; z=np.linspace(0,1,9); r=(.012+.030*z**1.5)*R.uniform(.6,1.35,9); r[-1]=.004; o=np.cumsum(R.normal(0,.006,(9,2)),0); a=np.linspace(0,2*np.pi,6); grid(m,np.stack([np.stack([o[i,0]+r[i]*np.cos(a),o[i,1]+r[i]*np.sin(a),0*a+z[i]*h],-1) for i in range(9)]),F,smooth=True,flip=True)
    for k in range(20): a=R.uniform(0,6.3); t_=R.uniform(0,1.); d=.03+.17*t_; s=R.uniform(.007,.017); lathe(m,[(0,-s*1.8),(s,0),(0,s*1.4)],3,F,cap=False,c=(np.cos(a)*d,np.sin(a)*d,h*(1.06-.75*t_**1.6)))
    u,v=np.linspace(-1,1,5),np.linspace(0,1,4)
    for a in(.3,1.9): c,s=np.cos(a),np.sin(a); grid(m,np.stack([np.stack([c*u*.20,s*u*.20,0*u+k*h*1.02],-1) for k in v]),I['spray'],uv=np.stack([np.broadcast_to(u,(4,5)),np.broadcast_to(v[:,None],(4,5))],2),rnd=R.random())
    return m
def plinth(g,lite=False,top=11.,foot=.45,mat='oldgranite'):
    """tall granite shaft with chamfered corners that sweeps forward at its foot onto a round-fronted block"""
    hw=lambda z:1.875+.16*(top-z)/(top-foot); hd=lambda z:1.62+.10*(top-z)/(top-foot); zb,zs,out,nose=2.95,5.35,1.45,2.95; c=.30
    yf=lambda z:-hd(z)-out*np.clip((zs-z)/(zs-zb),0,1)**2.1
    def shaft(u,z):      # u runs counter-clockwise from the front left corner: 0-1 front, 1-2 its chamfer, 2-3 right, 3-4, 4-5 back, 5-6, 6-7 left, 7-8
        w=hw(z); d=hd(z); f=yf(z); K=[(-w+c,f),(w-c,f),(w,f+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,f+c),(-w+c,f)]; i=np.clip(np.floor(u-1e-9),0,7).astype(int); t=u-i; X=np.stack([np.broadcast_to(a,z.shape) for a,_ in K]); Y=np.stack([np.broadcast_to(b,z.shape) for _,b in K]); g_=lambda A:np.take_along_axis(A,i[None],0)[0]*(1-t)+np.take_along_axis(A,i[None]+1,0)[0]*t; return np.stack([g_(X),g_(Y),z],-1)
    def nose_(u,z): t=(u-.5)*np.pi; w=hw(z)+.02; return np.stack([w*np.sign(np.sin(t))*np.abs(np.sin(t))**.72,-1.75-nose*np.abs(np.cos(t))**.80,z],-1)
    n=5 if lite else 14; lay=lambda *f:sorted({0,1,2,3,4,5,6,7,8,*f}); A,B=lay(.30,.70,2.5,4.32,4.68,6.5),lay(.5,2.3,2.72,4.5,6.28,6.7)
    if lite: z=np.array([foot,1.7,zb,3.5,4.3,zs,8.2,top]); P=shaft(*np.meshgrid(np.arange(9.),z,indexing='ij')); grid(g,P,I[mat],smooth=False); P=nose_(*np.meshgrid(np.linspace(0,1,11),np.array([foot,zb]),indexing='ij')); grid(g,P,I[mat],smooth=False)
    else:
        zz=np.r_[np.linspace(foot,zb,4),np.linspace(zb,zs,5)[1:],np.linspace(zs,top,9)[1:]]; stones(g,shaft,[A,B],zz[2:],mat,n=(1,3)) ; stones(g,shaft,[[v for v in A if 2<=v<=7],[v for v in B if 2<=v<=7]],zz[:3],mat)
        J=lambda k,o:list(np.unique(np.clip((np.arange(k+1)+o)/k,0,1))); stones(g,nose_,[J(7,0),J(7,.5)],zz[:4],mat,n=(3,1)); P=shaft(*np.meshgrid(np.arange(9.),np.linspace(foot,top,24),indexing='ij')); N=P-np.array([0,.0,0]); N[...,:2]*=.985; grid(g,N,I['stone'],smooth=False)
    t=np.linspace(0,1,17); r=nose_(t,np.full(17,zb)); fr=[(p[0],p[1]) for p in r]+[(hw(zb),0.),(-hw(zb),0.)]; deck(g,fr,zb-.03,zb,mat)
    e=shaft(np.arange(8.),np.full(8,top)); deck(g,[(p[0],p[1]) for p in e],top-.03,top,mat); return hw,hd,yf,zb
def yi(lite=False):
    """the admiral on his pedestal, with the turtle ship at his feet, two drums, and the stepped platform"""
    S=H.Scene(); g=S.g('p'); top=11.; foot=.45; hw,hd,yf,zb=plinth(g,lite,top,foot)
    a=np.linspace(0,2*np.pi,33)[:-1]; sq=lambda r,p=3.2:np.c_[r*np.sign(np.cos(a))*np.abs(np.cos(a))**(2/p),r*np.sign(np.sin(a))*np.abs(np.sin(a))**(2/p)-.9]
    for r,z0,z1 in((5.15,-.6,.225),(4.80,0.,foot)): deck(g,sq(r),z0,z1,'oldgranite')
    if lite: s,_=admiral(.045); f=S.g('figure'); f.merge(cast(s,'darkbronze',9000),T((0,0,top))); turtleship(f,T((0,-3.0,zb+.02)),'darkbronze'); [box(f,(q*3.05,-3.0,foot+.75),(1.5,1.1,1.1),0,I['darkbronze'],.5) for q in(-1,1)]; return S
    s,fc=admiral(); f=S.g('figure'); f.merge(cast(s,'darkbronze',72000),T((0,0,top))); f.merge(cast(fc,'darkbronze',8000),T((0,0,top)))
    b=S.g('blackmetal'); turtleship(b,T((0,-3.0,zb+.02)),'darkbronze'); [drum(b,T((q*3.05,-3.0,foot)),'darkbronze') for q in(-1,1)]
    B=S.g('gilt'); write(B,E4,'忠武公李舜臣將軍像',0,top-1.45,.40,'goldleaf',.13,.06,-hd(top-3)-.015,True,1.36)
    for q in(-1,1):          # relief on the two flanks
        n=(54,112); h=surge(n,3+q); y=np.linspace(1.25,-1.45,n[0]); z=np.linspace(2.6,8.8,n[1]); Y,Z=np.meshgrid(y,z,indexing='ij'); X=q*(hw(Z)-.03+h*1.15); P=np.stack([X,Y*q*-1 if q>0 else Y,Z],-1); grid(g,P,I['oldgranite'],smooth=True)
    for z,w,h_ in((5.05,1.55,1.15),(3.35,.90,.70)): q=T((0,hd(z),z))@T(rz=np.pi); bump(b,q,-w/2,w/2,0,h_,.05,'blackmetal'); [bump(b,q,-w/2+.10,w/2-.10,h_-.12-.11*k,h_-.075-.11*k,.062,'blackmetal',cap=False) for k in range(int((h_-.15)/.11))]
    return S
def spouts(front=9,side=24,half=6.6,step=1.25,bench=9.):
    """fountain in the paving: a row of jets across the head at y=0 and one down each side towards -Y, with low dark benches outside them at +-bench"""
    S=H.Scene(); J=S.lib; g=S.g('bench'); [J.__setitem__(f'jet{k}',jet(hh,k)) for k,hh in enumerate((.75,1.0,1.3))]; R=np.random.default_rng(2); put=lambda x,y,s=1.:S.put(f'jet{R.integers(3)}',[T((x,y,0),rz=R.uniform(0,6),s=s*R.uniform(.8,1.2))])
    for i in range(front): put((i-(front-1)/2)*1.18,0,1.25)
    for q in(-1,1):
        for i in range(side): put(q*half,-1.2-i*step)
        for i in range(int(side*step/1.9)): box(g,(q*bench,-2.-i*1.9,.20),(.55,1.25,.52),0,I['blackmetal'],.4+.02*(i%5))
    return S,None,[pt('jets',0,-.3,1.0)]
def yi_(): return yi(True),yi(),[pt('admiral',-.1,-1.,15.4),pt('turtleship',0,-4.6,4.2),pt('hanja',0,-1.75,7.4),pt('wardrum',3.05,-3.7,1.1)]
# ---------------------------------------------------------------- the king on his throne
# dragon reliefs: ridges drawn in the plane of a panel and laid on any surface
DRG=np.array([(.10,.05),(.33,.08),(.50,.32),(.35,.60),(.02,.58),(-.24,.72),(-.57,.62),(-.67,.32),(-.45,.13),(-.42,-.09),(-.66,-.22),(-.76,-.50),(-.50,-.68),(-.25,-.48),(-.10,-.25),(.15,-.22),(.27,-.45),(.10,-.72),(.35,-.85),(.60,-.65),(.56,-.32),(.74,-.06),(.80,.24),(.68,.50),(.76,.74)])
def ridge(m,W,P,w,h,mat,n=5):
    """raised cord along the points P of the plane, w wide and h high at each point, laid on the surface W(x, z, height)"""
    P=np.asarray(P,float); w,h=np.broadcast_to(np.asarray(w,float),len(P)),np.broadcast_to(np.asarray(h,float),len(P)); e=np.gradient(P,axis=0); e/=np.hypot(*e.T)[:,None]+1e-9; s=np.linspace(-1,1,n); o=np.c_[-e[:,1],e[:,0]]; X=P[:,None]+o[:,None]*(s[None,:,None]*w[:,None,None])
    Q=W(X[...,0],X[...,1],h[:,None]*(1-s**2)**.6-.012*(np.abs(s)>.99)); far=np.linalg.norm(np.diff(Q,axis=1),axis=-1).max(-1)>2.6*w*2/(n-1)+.03+1.3*h; bad=np.isnan(Q).any((1,2))|far; cut=np.r_[-1,np.nonzero(bad)[0],len(P)]
    if bad.any(): [ridge(m,W,P[i+1:j],w[i+1:j],h[i+1:j],mat,n) for i,j in zip(cut[:-1],cut[1:]) if j-i>2]; return
    a=np.cross(Q[1,0]-Q[0,0],Q[0,-1]-Q[0,0]); up=W(X[0,2,0],X[0,2,1],1.)-W(X[0,2,0],X[0,2,1],0.); grid(m,Q,I[mat],smooth=True,flip=bool(a@up>0)!=GRIDUP)
def _gridup(): m=M(); grid(m,np.array([[(0,0,0),(0,1,0)],[(1,0,0),(1,1,0)]],float),0); v=np.concatenate(m.v); f=m.f[0]; return bool(np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])[2]>0)
GRIDUP=_gridup()
def dragon(m,W,a,b,deep,mat,seed=1,clouds=12,fine=1.,fins=True):
    """a dragon winding among curled clouds, in relief over 2a by 2b metres; fine: how closely the cords are divided"""
    R=np.random.default_rng(seed); g=-1 if seed%2 else 1; k=np.sqrt(a*b); S_=np.array([a*g,b]); n=int(128*fine); f=np.linspace(0,1,n); s_=f*(len(DRG)-1); Q=np.stack([PchipInterpolator(range(len(DRG)),gaussian_filter(DRG[:,i],.45,mode='nearest'))(s_) for i in(0,1)],-1)*S_; w=np.interp(f,[0,.05,.28,.7,1],[.050,.062,.074,.056,.014])*k
    line=lambda P,w_,h_,n=3:ridge(m,W,P,np.asarray(w_)*k,np.asarray(h_)*deep,mat,n); line(Q,w/k*(1-.05*(np.arange(n)%3)),np.interp(f,[0,.8,1],[1,.85,.4])*np.array([1.,.86,.56])[np.arange(n)%3],5); e=np.gradient(Q,axis=0); e/=np.hypot(*e.T)[:,None]; o=np.c_[-e[:,1],e[:,0]]*g
    if fins: [line([Q[i]+o[i]*w[i]*.7,Q[i]+o[i]*(w[i]+.045*k)-e[i]*.03*k],[.022,.004],[.6,.25],3) for i in range(6,n-6,max(2,int(n/34)))]
    c=Q[0]; H_=lambda *p:[c+np.array([x*g,z])*k for x,z in p]
    line(H_((.10,.0),(.0,.02),(-.10,.0)),[.07,.12,.07],[.8,1.25,1.0],5); line(H_((-.04,-.02),(-.16,-.02),(-.25,.0),(-.28,.0)),[.075,.055,.062,.02],[1.1,1.1,1.15,.5],5); line(H_((-.05,-.09),(-.16,-.12),(-.22,-.10)),[.04,.032,.012],[.8,.8,.5],3); line(H_((-.05,.05),(-.09,.055)),[.028,.028],[1.5,1.4],3)
    line(H_((.02,.09),(.12,.19),(.24,.22),(.30,.30)),[.022,.02,.016,.006],[.9,.9,.8,.5]); line(H_((-.03,.11),(.02,.22),(.11,.29)),[.022,.018,.006],[.9,.9,.5]); line(H_((-.24,.02),(-.34,.10),(-.32,.20),(-.24,.22)),[.012,.012,.010,.004],[.8,.7,.6,.4]); line(H_((-.20,-.10),(-.28,-.18),(-.24,-.26)),[.012,.010,.004],[.7,.6,.4]); [line(H_((.06,-.02-.05*i),(.18,-.08-.07*i),(.28,-.06-.085*i)),[.026,.02,.004],[.8,.7,.3]) for i in range(3)]
    for t,z in((.17,1),(.37,-1),(.60,1),(.78,-1)):      # legs with spread claws
        i=int(t*n); p1=Q[i]+(o[i]*z*.15+e[i]*.07)*k; p2=p1+(o[i]*z*.11-e[i]*.10)*k; line([Q[i],p1,p2],[.050,.045,.030],[.9,.95,.9],5); f0=np.arctan2(*(p2-p1)[::-1]); [line([p2,p2+np.array([np.cos(f0+d),np.sin(f0+d)])*.055*k,p2+np.array([np.cos(f0+d*1.35),np.sin(f0+d*1.35)])*.10*k],[.018,.016,.004],[.9,.85,.3]) for d in(-1.2,-.4,.4,1.2)]
    C=[]; full=lambda p:min([np.min(np.hypot(*(Q-p).T)-w),np.hypot(*(p-c+[.12*g*k,0]))-.17*k,(a-abs(p[0])),(b-abs(p[1]))]+[np.hypot(*(p-q))-r for q,r in C])
    for r1,r0,num in((.135,.085,clouds),(.085,.048,clouds)):      # curled clouds and small flames in the gaps
        for _ in range(500):
            if num<=0: break
            p=R.uniform(-.95,.95,2)*[a,b]; r=full(p)
            if r<r0*k: continue
            r=min(r,r1*k); C.append((p,r)); num-=1; d=R.choice([-1,1])
            if r0>.06: t=np.linspace(0,1,max(8,int(13*fine))); u=-np.pi/2+d*t*3.2*np.pi; q=p+np.c_[np.cos(u),np.sin(u)]*(r*.92*(1-.84*t))[:,None]; q=np.r_[[p+[-d*r*1.5,-r*.86]],q]; line(q,np.r_[.004,np.full(len(t),.020)],np.r_[.2,np.interp(t,[0,1],[.6,.85])])
            else: u=R.uniform(-.5,.5)+(0 if d>0 else np.pi); e1=np.array([np.cos(u),np.sin(u)]); e2=np.array([-e1[1],e1[0]]); line([p-e1*r*1.1,p-e1*r*.4+e2*r*.45,p+e1*r*.3+e2*r*.1,p+e1*r*1.1+e2*r*.5],[.004,.022,.020,.004],[.3,.75,.7,.3])
    return m
def relief(w,z,mat,deep=.05,seed=1,rim=.07,cut=.16,clouds=10,fine=.7):
    """framed panel w by z metres with a dragon among clouds, corners cut; front = -Y, origin at its lower middle"""
    m=M(); X,Z=w/2,z/2; c=cut*min(w,z); r=rim; V4=lambda e,o:(e[0],o,e[1]+Z); quad(m,E4,V4((-X+r,-Z+r),.03),V4((X-r,-Z+r),.03),V4((X-r,Z-r),.03),V4((-X+r,Z-r),.03),mat)
    dragon(m,lambda x,y,h:np.stack(np.broadcast_arrays(np.asarray(x,float),.03-np.asarray(h,float),np.asarray(y,float)+Z),-1),X-r-.02,Z-r-.02,deep,mat,seed,clouds,fine)
    out=np.array([(-X,-Z),(X,-Z),(X,Z),(-X,Z)])
    for i in range(4): p,q=out[i],out[(i+1)%4]; ip=p*np.array([(X-r)/X,(Z-r)/Z]); iq=q*np.array([(X-r)/X,(Z-r)/Z]); quad(m,E4,V4(p,0),V4(q,0),V4(q*.985,-.028),V4(p*.985,-.028),mat); quad(m,E4,V4(p*.985,-.028),V4(q*.985,-.028),V4(iq,-.028),V4(ip,-.028),mat); quad(m,E4,V4(ip,-.028),V4(iq,-.028),V4(iq,.03),V4(ip,.03),mat)
    for sx in(-1,1):
        for sz in(-1,1): P=[(sx*(X-r),sz*(Z-r)),(sx*(X-r-c),sz*(Z-r)),(sx*(X-r),sz*(Z-r-c))]; poly(m,E4,[(p[0],p[1]+Z) for p in P],-.018,mat)
    return m
def skin(s,c,n,reach=.9):
    """the surface of a field seen from the side n of the point c: W(x, z, height) -> points, x and z metres across and up from c"""
    from scipy.ndimage import map_coordinates as mc
    c,n=np.asarray(c,float),np.asarray(n,float)/np.linalg.norm(n); r=np.cross((0,0,1.),n); r/=np.linalg.norm(r); u=np.cross(n,r); T_=np.linspace(reach,-reach,90)
    def W(x,z,h):
        x,z,h=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float),np.asarray(h,float)); b=c+x[...,None]*r+z[...,None]*u; P=b[...,None,:]+T_[:,None]*n; D=mc(s.d,np.moveaxis((P-s.lo)/s.h,-1,0),order=1,mode='nearest'); i=np.clip((D<0).argmax(-1),1,None); d1=np.take_along_axis(D,i[...,None],-1)[...,0]; d0=np.take_along_axis(D,i[...,None]-1,-1)[...,0]; t=T_[i-1]+(T_[i]-T_[i-1])*np.clip(d0/(d0-d1+1e-9),0,1); t=np.where((D<0).any(-1)&(D[...,0]>0),t,np.nan); return b+n*(t+h)[...,None]
    return W
def king(h=.021):
    """seated king, 6.3 m with the seat: right hand raised, an open book on the left forearm. Heights and widths were read off a level telephoto of the front"""
    from scipy.ndimage import map_coordinates as mc
    s=Field((-2.06,-2.20,.74),(1.98,1.10,5.10),h); P=s.P; x,y,z=P[...,0],P[...,1],P[...,2]; V3=lambda *v:np.array(v,np.float32)
    # robe over the knees: one broad cone of cloth with the two legs showing through it
    robe=Body([.84,1.4,2.0,2.45,2.72,2.92,3.10],[1.66,1.50,1.37,1.22,1.02,.84,.70],[.98,.95,.92,.86,.72,.58,.48],0,[-.98,-.86,-.70,-.50,-.28,.0,.20]); q=robe.polar(P); t=q[1]; hem=ease((2.75-z)/1.8); u=t+.10*hem*np.sin(t*2)
    f=pleats(u,[-1.50,-1.22,-.98,-.70,-.34,.0,.36,.74,1.02,1.26,1.52],[.075,.085,.09,.12,.15,.13,.15,.12,.09,.085,.075],[.9,.7,1.,.8,.55,.75,.5,.85,1.,.7,.9]); s.u((robe.field(P,q)-hem*(.13*f-.05)).astype(np.float32),.02)
    for g_ in(-1,1): s.u(s.cap((g_*.40,.35,2.62),(g_*.80,-.98,2.38),.40,.38),.26); s.u(s.cap((g_*.80,-.98,2.38),(g_*1.0,-1.36,1.10),.38,.46),.26)
    for a_,b_,w,dp in(((-.05,-.10,3.0),(-.74,-1.30,2.80),.07,.035),((.10,-.10,3.0),(.70,-1.32,2.80),.07,.030),((-.45,.0,3.0),(-1.22,-.80,2.62),.07,.035),((.45,.0,3.0),(1.22,-.80,2.62),.07,.03),((-.60,-1.46,2.40),(-.22,-1.80,1.1),.075,.045),((.58,-1.46,2.40),(.26,-1.80,1.1),.075,.040)): s.d=s.d-(dp*np.exp(-(np.maximum(s.cap(a_,b_,0.),0)/w)**2)).astype(np.float32)
    foot=.90+.035*np.cos(t*10)+.10*np.exp(-((np.abs(x)-1.08)/.26)**2)*(y<-1.2); s.d=np.maximum(s.d,(foot-z)*.9).astype(np.float32)
    for g_ in(-1,1):      # cloth that spills over the edge of the seat at both sides
        v=np.clip((2.32-z)/1.45,0,1); X=(x*g_-(1.62-.03*v)); fold=.085*np.cos(X*24+1.2)*ease(v*1.6)+.03*np.cos(X*47); yy=-.50-.16*v+fold; e=np.maximum(np.abs(X)-.31+.05*v,.88+.05*np.cos(X*16)-z); s.u((np.maximum(np.maximum(np.abs(y-yy)-.11,e),z-2.26+.9*np.clip(X+.05,0,None)**1.5)*.7).astype(np.float32),.16); s.u(s.cap((g_*.95,-.05,2.40),(g_*1.62,-.42,2.10),.36,.15),.2)
        limb(s,(g_*1.02,-1.45,1.0),(g_*1.09,-1.93,.95),.24,.215,.05); dab(s,(g_*1.10,-1.98,.92),(.235,.17,.15),.05); slabs(s,(g_*1.08,-1.84,.80),(.25,.33,.045),.03,.02)
    # body: long robe with a round collar, belt with plaques
    torso=Body([2.75,3.10,3.27,3.60,4.0,4.35,4.58,4.76,4.90,5.02],[.90,.83,.79,.87,.97,1.02,.95,.72,.44,.32],[.62,.57,.54,.60,.64,.60,.52,.42,.33,.28],0,[.30,.30,.30,.28,.26,.24,.24,.24,.22,.20]); q=torso.polar(P); td=torso.field(P,q); tt=q[1]
    sag=.040*np.exp(-((z-3.46-.12*np.cos(tt*2))/.05)**2)+.030*np.exp(-((z-3.64-.20*np.cos(tt*2+.4))/.05)**2); s.u((td-sag*ease((np.abs(tt)-.35)/.2)).astype(np.float32),.06)
    s.u(np.maximum(td-.055,np.abs(z-3.27)-.095).astype(np.float32),.012)
    for i in range(9): a=(i-4)*.30; c=torso.at(a,3.27,.06); near(s,c,.25,lambda f:np.maximum(np.maximum(np.abs(f.P[...,0]-c[0])-(.15 if i==4 else .085),np.abs(f.P[...,2]-c[2])-.070),np.abs(f.P[...,1]-c[1])-.045) if i%2==0 else f.ell(c,(.055,.04,.055)),.008)
    arm=lambda *A:[s.u(s.cap(a,b,ra,rb),.10) for a,b,ra,rb in A]
    arm(((-.74,.24,4.34),(-1.16,-.10,3.76),.43,.45),((-1.16,-.10,3.76),(-1.47,-.92,4.02),.43,.34),((-1.10,-.12,3.60),(-1.32,-.70,3.62),.40,.30)); arm(((.74,.24,4.34),(1.22,.06,3.66),.43,.45),((1.22,.06,3.66),(1.28,-.40,3.36),.41,.33))
    T0,T1,B0,B1=(np.array(v,float) for v in((1.24,.10,3.60),(1.16,-1.30,3.20),(1.50,.10,3.02),(1.56,-1.10,2.72))); hull=np.minimum.reduce([s.cap(T0+(B0-T0)*t,T1+(B1-T1)*t,.30-.08*t,.25-.09*t) for t in np.linspace(0,1,6)]); wv=(P-T0.astype(np.float32))@V3(.05,-.35,-.94); hull+=(.022*np.cos(wv*13+y*2.2+x*1.5)*ease((-.05-y)/.3)).astype(np.float32); nm=np.array([-.10,-.95,.30]); nm/=np.linalg.norm(nm); pl=((P-V3(1.36,-.86,2.98))@nm.astype(np.float32)).astype(np.float32); s.u(np.maximum(hull,pl),.05); s.cut(np.maximum(hull+.065,-pl-.42),.015); s.u(np.maximum(np.maximum(hull-.012,hull*-1-.055),np.abs(pl+.045)-.035),.01)
    limb(s,(1.27,-.40,3.27),(1.24,-1.02,3.17),.15,.115,.03); dab(s,(1.22,-1.16,3.20),(.15,.14,.075),.04,None); [limb(s,(1.32-.02*i,-1.10-.105*i+.05,3.25-.012*i),(1.02-.03*i,-1.10-.115*i,3.20-.02*i),.046,.034,.02) for i in range(4)]; limb(s,(1.30,-1.22,3.24),(1.36,-1.50,3.36),.050,.038,.02); limb(s,(1.36,-1.50,3.36),(1.32,-1.58,3.48),.038,.030,.015)
    for c,ax,off,w,dp,m in((V3(-1.18,-.10,3.72),V3(.45,.10,.62),(-.22,.06,.36),.070,.042,ease((-.62-x)/.15)),(V3(1.22,.06,3.66),V3(-.50,.12,.68),(-.20,.08,.38),.070,.042,ease((x-.70)/.15)),(V3(-1.34,-.55,3.85),V3(-.22,-.80,.36),(-.12,.16),.060,.035,ease((-.9-x)/.1)*ease((-.2-y)/.1))):
        n=ax/np.linalg.norm(ax); v=(P-c)@n; bend=v+.15*np.sin(3.1*y+1.7*z); s.d-=(sum(dp*(1-.25*i)*np.exp(-((bend-o)/w)**2) for i,o in enumerate(off))*m*ease((5.0-z)/.4)*ease((z-2.62)/.15)).astype(np.float32)
    # mouth of the raised sleeve, hollow, with a turned edge
    e=np.array([-1.47,-.92,4.02]); n=np.array([-.20,-.72,.55]); n/=np.linalg.norm(n); s.cut(s.cap(e+n*.12,e+n*.70,.25,.36),.05); limb(s,e-n*.1,(-1.51,-1.08,4.32),.17,.135,.02); a1=np.cross(n,[0,0,1.]); a1/=np.linalg.norm(a1); a2=np.cross(a1,n)
    for i,(r0,z0) in enumerate(((.42,4.90),(.37,4.98))): a=np.linspace(0,2*np.pi,30); chain(s,np.stack([r0*np.sin(a),.20-r0*.86*np.cos(a),z0-.17*np.cos(a)],-1),.036,.03)
    s.d[...,0]=np.maximum(s.d[...,0],.01); return s
def crowned(h=.009):
    """the king's head: calm full face, trimmed beard, stepped cap with two upright wings behind"""
    s=Field((-.50,-.52,4.50),(.50,.66,6.24),h); z=s.P[...,2]; x=s.P[...,0]; y=s.P[...,1]
    limb(s,(0,.18,4.70),(0,.12,5.05),.24,.23,.05); head(s,(0,-.235,5.36),.325,.0,1.)
    for q in(-1,1): dab(s,(q*.322,.09,5.265),(.045,.085,.105),.015); dab(s,(q*.322,.065,5.160),(.034,.045,.052),.02); dab(s,(q*.366,.065,5.275),(.022,.040,.062),.008,cut=True); dab(s,(q*.345,.055,5.262),(.016,.022,.030),.006)
    dab(s,(0,-.20,4.985),(.135,.085,.085),.03); [limb(s,(u,-.262-.035*(1-abs(u)/.13),4.99-.25*abs(u)),(u*.42+.010*np.sin(u*90),-.300-.02*(1-abs(u)/.13)+.05*abs(u),4.70+.75*abs(u)+.012*np.sin(u*200)),.021,.008,.003) for u in(-.118,-.088,-.060,-.030,0.,.030,.060,.088,.118)]
    cap=Body([5.52,5.60,5.70,5.79,5.855],[.352,.355,.338,.275,.13],[.40,.402,.385,.32,.17],0,[.13,.13,.13,.14,.16]); s.u(cap.field(s.P),.008); s.u(np.maximum(cap.field(s.P)-.016,np.abs(z-5.545)-.022),.006)
    up=Body([5.58,5.72,5.86,5.96,6.03],[.335,.318,.265,.205,.10],[.25,.245,.21,.16,.07],0,[.26,.27,.28,.29,.30]); s.u(up.field(s.P),.010); [limb(s,(q*.026,.055,5.835),(q*.022,.17,6.02),.015,.015,.006) for q in(-1,1)]; [limb(s,(0,-.075,5.835),(q*.085,-.02,5.90),.014,.008,.008) for q in(-1,1)]
    for q in(-1,1): e=np.hypot((x-q*.128)/.092,(z-5.90)/.262); s.u((np.maximum((e-1)*.09,np.abs(y-.50-.10*(z-5.9)-.25*(x-q*.128)**2)-.016)).astype(np.float32),.008); s.u(np.maximum(np.abs((e-1)*.09+.010)-.010,np.abs(y-.50-.10*(z-5.9))-.024).astype(np.float32),.005)
    s.d[...,0]=np.maximum(s.d[...,0],.01); return s
def openhand(h=.0105):
    """raised right hand, palm turned inward, the fingers easily bent"""
    s=Field((-1.86,-1.62,4.10),(-1.24,-1.02,5.06),h); c=np.array([-1.53,-1.20,4.52]); up=np.array([.0,-.16,.98]); up/=np.linalg.norm(up); w=np.array([.62,.78,.05]); w-=up*(w@up); w/=np.linalg.norm(w); n=np.cross(w,up); K=lambda a,b,d:c+w*a+up*b+n*d
    limb(s,(-1.51,-1.10,4.20),K(0,-.10,0),.105,.095,.03); near(s,c,.3,lambda f:np.linalg.norm(np.maximum(np.abs(np.stack([(f.P-c.astype(np.float32))@v.astype(np.float32) for v in(w,up,n)],-1))-np.array([.085,.105,.025],np.float32),0),axis=-1)-.040,.03)
    for i,(o,l) in enumerate(((.100,.92),(.036,1.06),(-.030,1.0),(-.093,.80))): a=K(o,.10,0); b=K(o*1.16,.10+.135*l,.028+.012*i); d=K(o*1.20,.10+.215*l,.088+.022*i); e=K(o*1.18,.10+.255*l,.158+.025*i); limb(s,a,b,.040,.036,.018); limb(s,b,d,.036,.032,.008); limb(s,d,e,.031,.024,.008)
    a=K(.09,-.07,.03); b=K(.150,.03,.105); d=K(.150,.13,.165); limb(s,a,b,.052,.040,.03); limb(s,b,d,.038,.027,.01); return s
def book(g,mat,W=E4):
    """open book, 2.2 m across: a thick stack of leaves on the near side, a lighter one that curls over beyond the spine"""
    v=np.linspace(-1,1,9); y=lambda k:-1.02+k*.50; tilt=lambda k:-.07*k
    def leaves(X,Z,thick,n=6):
        X,Z=np.array(X,float),np.array(Z,float); d=np.gradient(np.c_[X,Z],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]; th=np.asarray(thick)[:,None]
        S_=lambda f:np.stack([np.c_[(np.c_[X,Z]+N*th*f)[:,0],np.full(len(X),y(k)),(np.c_[X,Z]+N*th*f)[:,1]+tilt(k)] for k in(-1,1)],1); lo,hi=S_(0.),S_(1.); grid(g,lo,I[mat],smooth=False,flip=True); grid(g,hi,I[mat],smooth=True)
        for k in(0,1):       # fore edges ruled with the leaves
            for i in range(n): a,b=S_(i/n)[:,k],S_((i+.72)/n)[:,k]; o=np.array([0,-.012 if k==0 else .012,0]); grid(g,np.stack([a+o,b+o],1),I[mat],smooth=False,flip=k==1); c,d_=S_((i+.72)/n)[:,k],S_((i+1)/n)[:,k]; grid(g,np.stack([c,d_],1),I[mat],smooth=False,flip=k==1)
        for i,s_ in((0,-1),(-1,1)): a,b=lo[i],hi[i]; quad(g,W,*((a[1],a[0],b[0],b[1]) if s_<0 else (a[0],a[1],b[1],b[0])),mat)
        return hi
    u=np.linspace(0,1,9); L=leaves(.36+1.22*u,2.98+.60*u+.10*np.sin(u*np.pi),.17-.06*u**3); R=leaves(1.60+.86*u,3.60+.20*np.sin(u*np.pi*.78)-.14*u**2,.085-.045*u); leaves(1.60+.80*u,3.70+.25*np.sin(u*np.pi*.72)-.05*u**2,.014-.004*u,1)
    for Q in(L,):            # columns of characters on the open page
        for i in range(1,8): p,q=Q[i,0],Q[i,1]; [box(g,(0,0,0),(.075,.055,.012),0,I[mat],.2,T=frame(p+(q-p)*(j+.7)/11+[0,0,.004],(1,0,.5),(0,1,0),(-.5,0,1))) for j in range(10)]
    return g
KZ=4.35
def throne(S,mat):
    """dragon throne: panelled box seat with a foot stage before it, high arms and a crested back; the panels are shared by instances"""
    g=S.g('throne'); X,y0,y1=2.40,-.45,1.95; sx,sy=1.68,-2.18; L=S.lib
    L['drgsq']=relief(.74,.66,mat,seed=3,clouds=7); L['drgsm']=relief(.70,.44,mat,seed=5,clouds=6,fine=.6); L['drgtall']=relief(.66,1.36,mat,seed=7,clouds=9); L['drgwide']=relief(2.10,1.36,mat,seed=9,clouds=16,fine=.9); L['drgarm']=relief(1.90,.98,mat,seed=11,clouds=14,fine=.8); L['drgback']=relief(1.08,1.10,mat,seed=14,clouds=10,fine=.8)
    bx=lambda x0,x1,a,b,z0,z1:box(g,((x0+x1)/2,(a+b)/2,(z0+z1)/2),(x1-x0,b-a,z1-z0),0,I[mat],.5)
    bx(-X,X,y0,y1,0,2.10); bx(-X-.05,X+.05,y0-.05,y1+.05,2.10,2.24); bx(-X-.03,X+.03,y0-.03,y1+.03,.52,.60); bx(-X-.04,X+.04,y0-.04,y1+.04,0,.05); bx(-sx,sx,sy,y0,0,.74); bx(-sx-.04,sx+.04,sy-.04,y0,.74,.82); bx(-sx-.03,sx+.03,sy-.03,y0,0,.05)
    F=lambda x,z:T((x,0,z)); face_=lambda k,x,y,z,rz:S.put(k,[T((x,y,z),rz=rz)])
    [face_('drgsq',(i-1.5)*.83,sy-.005,.06,0) for i in range(4)]; [face_('drgsq',q*(sx+.005),sy+.44+i*.84,.06,q*np.pi/2) for q in(-1,1) for i in range(2)]
    for q in(-1,1):
        face_('drgtall',q*2.03,y0-.005,.66,0); face_('drgsm',q*2.03,y0-.005,.06,0); face_('drgwide',q*(X+.005),.75,.66,q*np.pi/2); [face_('drgsm',q*(X+.005),y0+.40+i*.80,.06,q*np.pi/2) for i in range(3)]
        bx(*sorted((q*X,q*(X-.13))),y0,y1,2.24,3.26); face_('drgarm',q*(X+.005),.77,2.25,q*np.pi/2); face_('drgarm',q*(X-.135),.77,2.25,-q*np.pi/2); bx(*sorted((q*(X+.02),q*(X-.24))),y0-.03,y0+.22,2.24,3.30)
        m=M(); sweep(m,[(-.10,-.06),(.10,-.06),(.12,.03),(.0,.09),(-.12,.03)],[(q*(X-.08),1.9,3.36),(q*(X-.08),.6,3.33),(q*(X-.06),-.2,3.36),(q*(X-.01),-.62,3.45)],I[mat]); g.merge(m)
        s=Field((-.30,-.52,-.22),(.30,.26,.34),.021); E=lambda c,r,k=.02,cut=False:dab(s,c,r,k,cut=cut); limb(s,(0,.2,-.02),(0,-.08,.06),.10,.11,.03); E((0,-.14,.10),(.125,.15,.115)); E((0,-.32,.10),(.085,.13,.06)); E((0,-.27,.0),(.075,.12,.035)); E((0,-.38,.045),(.06,.09,.02),.01,True); E((0,-.42,.14),(.055,.04,.035)); [E((k*.07,-.20,.18),(.04,.05,.04),.01) for k in(-1,1)]; [limb(s,(k*.05,-.10,.18),(k*.12,.18,.28),.030,.012,.02) for k in(-1,1)]; [E((k*.14,.0,.06),(.05,.10,.09),.02) for k in(-1,1)]
        h=cast(s,mat,1500); g.merge(h,T((q*(X+.02),-.62,3.42),rz=q*.9)); g.merge(h,T((q*1.52,1.70,4.08),rz=q*1.35,s=.95))
    # back: panels behind the king and outside, under a stepped crest
    crest=[(-X,2.24),(X,2.24),(X,3.30),(2.12,3.36),(1.92,3.74),(1.62,3.92),(1.30,3.96),(1.02,4.26),(-1.02,4.26),(-1.30,3.96),(-1.62,3.92),(-1.92,3.74),(-2.12,3.36),(-X,3.30)]; extrude(g,crest,.20,I[mat],T=T((0,1.72,0)))
    rim=np.array([(-X,3.30)]+crest[3:][:1]*0+[(-2.12,3.36),(-1.92,3.74),(-1.62,3.92),(-1.30,3.96),(-1.02,4.26),(1.02,4.26),(1.30,3.96),(1.62,3.92),(1.92,3.74),(2.12,3.36),(X,3.30)]); sweep(g,[(-.14,-.05),(.14,-.05),(.14,.05),(-.14,.05)],np.c_[rim[:,0],np.full(len(rim),1.82),rim[:,1]],I[mat])
    for i in range(4): x=(i-1.5)*1.17; face_('drgback',x,1.605,2.32,0); face_('drgback',x,1.955,2.34,np.pi); face_('drgback',x,1.955,.76,np.pi); face_('drgsm',x,1.955,.06,np.pi)
def podium(S,lite=False,mat='oldgranite'):
    """truncated pyramid of dressed granite with the king's name before it, the old letters along both flanks, and a glazed way down at the back"""
    g=S.g('podium'); b,tp,h=(6.35,5.9),(4.85,4.4),3.42; c=.55
    def surf(u,z):
        k=np.clip(z/h,0,1); X=b[0]+(tp[0]-b[0])*k; Y=b[1]+(tp[1]-b[1])*k; K=[(-X+c,-Y),(X-c,-Y),(X,-Y+c),(X,Y-c),(X-c,Y),(-X+c,Y),(-X,Y-c),(-X,-Y+c),(-X+c,-Y)]; i=np.clip(np.floor(u-1e-9),0,7).astype(int); t=u-i; A=np.stack([np.broadcast_to(a,z.shape) for a,_ in K]); B=np.stack([np.broadcast_to(v,z.shape) for _,v in K]); g_=lambda Q:np.take_along_axis(Q,i[None],0)[0]*(1-t)+np.take_along_axis(Q,i[None]+1,0)[0]*t; return np.stack([g_(A),g_(B),z],-1)
    zz=[-.5,.10,.90,1.75,2.60,h]
    if lite: grid(g,surf(*np.meshgrid(np.arange(9.),np.array([-.5,0,h]),indexing='ij')),I[mat],smooth=False)
    else:
        J=lambda n,o:sorted({0,1,2,3,4,5,6,7,8,*[e+(i+o)/n for e in(0,2,4,6) for i in range(n) if 0<(i+o)/n<1]}); stones(g,surf,[J(7,0),J(7,.5)],zz,mat); P=surf(*np.meshgrid(np.arange(9.),np.array([0,h]),indexing='ij')); P[...,:2]*=.985; grid(g,P,I['stone'],smooth=False)
    e=surf(np.arange(8.),np.full(8,h)); deck(g,[(p[0],p[1]) for p in e],h-.03,h,mat); n=S.g('podium')
    for a,z0,z1 in((3.75,h,h+.45),(3.62,h+.45,KZ)):
        if lite: box(n,(0,-.1,(z0+z1)/2),(a*2,a*1.72,z1-z0),0,I[mat],.5)
        else: blk_=lambda x0,x1,y0,y1:deck(n,[(x0+.006,y0+.006),(x1-.006,y0+.006),(x1-.006,y1-.006),(x0+.006,y1-.006)],z0,z1-.004,mat); E_=a*.86; [blk_(-a+i*2*a/6,-a+(i+1)*2*a/6,-E_-.1+j*2*E_/5,-E_-.1+(j+1)*2*E_/5) for i in range(6) for j in range(5)]
    sl=np.arctan2(b[1]-tp[1],h); return surf,sl
OLD=['ㄱ','ㅋ','ㆁ','ㄷ','ㅌ','ㄴ','ㅂ','ㅍ','ㅁ','ㅈ','ㅊ','ㅅ','ㆆ','ㅎ','ㅇ','ㄹ','ㅿ','ㆍ','ㅡ','ㅣ','ㅗ','ㅏ','ㅜ','ㅓ','ㅛ','ㅑ','ㅠ','ㅕ']
_o=lambda cx,cy,r:[(cx+r*np.sin(a),cy+r*np.cos(a)) for a in np.linspace(0,2*np.pi,13)]
INK.update({'ㄱ':[[(.1,.85),(.85,.85),(.85,.1)]],'ㅋ':[[(.1,.85),(.85,.85),(.85,.1)],[(.1,.5),(.85,.5)]],'ㆁ':[_o(.5,.40,.36),[(.5,1.02),(.5,.76)]],'ㄷ':[[(.88,.85),(.12,.85),(.12,.15),(.88,.15)]],'ㅌ':[[(.88,.85),(.12,.85),(.12,.15),(.88,.15)],[(.12,.5),(.85,.5)]],'ㄴ':[[(.15,.9),(.15,.15),(.88,.15)]],'ㅂ':[[(.15,.9),(.15,.1),(.85,.1),(.85,.9)],[(.15,.5),(.85,.5)]],'ㅍ':[[(.08,.85),(.92,.85)],[(.08,.15),(.92,.15)],[(.32,.85),(.32,.15)],[(.68,.85),(.68,.15)]],'ㅁ':[[(.15,.85),(.85,.85),(.85,.15),(.15,.15),(.15,.85)]],'ㅈ':[[(.1,.88),(.9,.88)],[(.5,.88),(.1,.1)],[(.5,.88),(.9,.1)]],'ㅊ':[[(.1,.76),(.9,.76)],[(.5,.76),(.1,.05)],[(.5,.76),(.9,.05)],[(.5,1.02),(.5,.86)]],'ㅅ':[[(.5,.92),(.1,.1)],[(.5,.92),(.9,.1)]],'ㆆ':[_o(.5,.36,.33),[(.1,.86),(.9,.86)]],'ㅎ':[_o(.5,.32,.30),[(.1,.74),(.9,.74)],[(.5,1.02),(.5,.86)]],'ㅇ':[_o(.5,.5,.40)],'ㄹ':[[(.12,.88),(.88,.88),(.88,.52),(.12,.52),(.12,.12),(.88,.12)]],'ㅿ':[[(.5,.9),(.1,.12),(.9,.12),(.5,.9)]],'ㆍ':[_o(.5,.5,.10)],'ㅡ':[[(.05,.5),(.95,.5)]],'ㅣ':[[(.5,1.),(.5,.0)]],'ㅗ':[[(.05,.3),(.95,.3)],[(.5,.85),(.5,.3)]],'ㅏ':[[(.4,1.),(.4,.0)],[(.4,.5),(.85,.5)]],'ㅜ':[[(.05,.7),(.95,.7)],[(.5,.7),(.5,.15)]],'ㅓ':[[(.6,1.),(.6,.0)],[(.15,.5),(.6,.5)]],'ㅛ':[[(.05,.3),(.95,.3)],[(.33,.85),(.33,.3)],[(.67,.85),(.67,.3)]],'ㅑ':[[(.4,1.),(.4,.0)],[(.4,.66),(.85,.66)],[(.4,.34),(.85,.34)]],'ㅠ':[[(.05,.7),(.95,.7)],[(.33,.7),(.33,.15)],[(.67,.7),(.67,.15)]],'ㅕ':[[(.6,1.),(.6,.0)],[(.15,.66),(.6,.66)],[(.15,.34),(.6,.34)]]})
def sejong(lite=False,mat='warmbronze'):
    """the king on his throne, on a battered granite podium"""
    S=H.Scene(); surf,sl=podium(S,lite); H_=T((0,0,KZ)); hd=T((0,0,5.70-5.545*1.33),s=(1.15,1.08,1.33))
    if lite:
        g=S.g('king'); g.merge(cast(king(.045),mat,2600),H_); g.merge(cast(crowned(.026),mat,700),H_@hd); m=M(); box(m,(0,.75,1.12),(4.8,2.4,2.24),0,I[mat],.5); [box(m,(q*2.33,.75,2.8),(.14,2.4,1.1),0,I[mat],.5) for q in(-1,1)]; box(m,(0,1.82,3.2),(3.6,.2,1.9),0,I[mat],.5); box(m,(0,-1.3,.41),(3.4,1.75,.82),0,I[mat],.5); book(m,mat); g.merge(m,H_); return S
    g=S.g('king'); K=king(); g.merge(cast(K,mat,50000),H_); m=M(); dragon(m,skin(K,(0,-.40,4.0),(0,-1,.10)),.62,.58,.017,mat,4,22,1.5); [dragon(m,skin(K,(q*1.02,-.02,4.36),(q*.62,-.62,.48)),.42,.40,.016,mat,5 if q>0 else 6,10,.9) for q in(-1,1)]; g.merge(m,H_); g.merge(cast(crowned(),mat,14000),H_@hd); g.merge(cast(openhand(),mat,4000),H_); book(S.g('book'),mat); S.m['book'].v=[v+[0,0,KZ] for v in S.m['book'].v]
    N=H.Scene(); throne(N,mat); S.g('throne').merge(N.m['throne'],H_); S.lib.update(N.lib); [S.put(k,[H_@w for q in v for w in q]) for k,v in N.inst.items()]
    L=S.g('letters'); D=T((0,-surf(np.array([.5]),np.array([1.35]))[0,1]*-1,1.35))@T(rx=-sl); write(L,D,'세종대왕',-1.95,-.40,.86,'blackmetal',.13,.05,0.,False,1.5)
    for q in(-1,1):          # the twenty-eight letters, in one line on each flank
        u=2.5 if q>0 else 6.5; p=surf(np.array([u]),np.array([1.95]))[0]; sx=np.arctan2(1.5,3.42); D=T(p)@T(rz=q*np.pi/2)@T(rx=-sx); n=len(OLD); [write(L,D,c,((i-(n-1)/2)*.335),-.12,.21,'blackmetal',.14,.025) for i,c in enumerate(OLD)]
    # glazed way down behind, its frame, and six columns carved with bands
    k=S.g('entry'); y0,y1=4.7,8.2; [quad(k,E4,(q*1.9,y0 if q>0 else y1,0),(q*1.9,y1 if q>0 else y0,0),(q*1.9,y1 if q>0 else y0,2.9),(q*1.9,y0 if q>0 else y1,2.9),'pane') for q in(-1,1)]; quad(k,E4,(1.9,y1,0),(-1.9,y1,0),(-1.9,y1,2.9),(1.9,y1,2.9),'pane'); deck(k,[(-2.05,y0-1.),(2.05,y0-1.),(2.05,y1+.15),(-2.05,y1+.15)],2.9,3.06,'steel'); [box(k,(x,y,1.45),(.07,.07,2.9),0,I['steel'],.5) for x in(-1.9,-.65,.65,1.9) for y in(y1,)]; [box(k,(q*1.9,y,1.45),(.07,.07,2.9),0,I['steel'],.5) for q in(-1,1) for y in(5.9,7.05)]; box(k,(0,y1,2.2),(3.8,.06,.07),0,I['steel'],.5)
    if not lite:
        post_(S,[(q*6.3,8.3+i*4.1,i*.9+q) for q in(-1,1) for i in range(3)])
    return S
def sejong_(**k): return sejong(True,**k),sejong(**k),[pt('sejong',0,-.6,KZ+4.),pt('dragonrobe',-.05,-.5,KZ+4.0),pt('book',.95,-1.5,KZ+3.4),pt('throne',2.03,-.5,KZ+1.4),pt('hangeul28',5.6,0,1.95,(1,0,0))]
def post_(S,at,h=3.2,r=.31):
    """round granite posts, each with a band of bronze relief: a coiled dragon among clouds on two sides"""
    for v in(0,1):
        g=M(); deck(g,[(-.75,-.75),(.75,-.75),(.75,.75),(-.75,.75)],-.3,.10,'oldgranite'); lathe(g,[(r,.1),(r,1.52),(r*.97,1.54)],14,I['oldgranite'],cap=False); lathe(g,[(r*.97,2.62),(r,2.64),(r,h-.03),(r-.03,h)],14,I['oldgranite']); q=r+.012; lathe(g,[(q,1.53),(q,2.63)],22,I['warmbronze'],cap=False); [lathe(g,[(q,z0),(q+.035,z0+.01),(q+.035,z0+.05),(q,z0+.06)],22,I['warmbronze'],cap=False) for z0 in(1.53,2.57)]; [dragon(g,lambda x,z,h,f=f:np.stack(np.broadcast_arrays((q+np.asarray(h))*np.sin(np.asarray(x)/q+f),-(q+np.asarray(h))*np.cos(np.asarray(x)/q+f),np.asarray(z)+2.08),-1),.46,.46,.045,'warmbronze',11+v+i,8,.7) for i,f in enumerate((0,np.pi))]; S.lib[f'post{v}']=g; S.put(f'post{v}',[T((x,y,0),rz=a) for x,y,a in at[v::2]])
# ---------------------------------------------------------------- instruments before the king
def hoop(g,c,ax,R,w,t,mat,n=36,a0=0.,a1=2*np.pi):
    """flat ring of radius R about the axis ax: w wide along the axis, t thick"""
    ax=np.asarray(ax,float)/np.linalg.norm(ax); u=np.cross(ax,(0,0,1.) if abs(ax[2])<.9 else (1.,0,0)); u/=np.linalg.norm(u); v=np.cross(ax,u); a=np.linspace(a0,a1,n+1); d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v; c=np.asarray(c,float)
    S_=[c+d*(R-t/2)-ax*w/2,c+d*(R+t/2)-ax*w/2,c+d*(R+t/2)+ax*w/2,c+d*(R-t/2)+ax*w/2]
    for i in range(4): grid(g,np.stack([S_[i],S_[(i+1)%4]],1),I[mat],smooth=False,flip=False)
def instruments(mat='warmbronze',at=((0,-3.9),(0,0),(-.2,4.2))):
    """armillary sphere, rain gauge and hemispherical sundial of bronze, each on a dark slab; `at`: their places in that order"""
    S=H.Scene(); g=S.g('b'); base='seamgrey'
    def slab_(c,a,b,h=.34): deck(g,[(c[0]-a+.10,c[1]-b+.10),(c[0]+a-.10,c[1]-b+.10),(c[0]+a-.10,c[1]+b-.10),(c[0]-a+.10,c[1]+b-.10)],-.2,.06,base); deck(g,[(c[0]-a,c[1]-b),(c[0]+a,c[1]-b),(c[0]+a,c[1]+b),(c[0]-a,c[1]+b)],.06,h,base)
    def legs(c,R,z0,z1,k=4,ph=.785,bow=.16):
        for i in range(k):       # dragon legs: an outward curve, a claw below and a head under the ring
            a=ph+i*2*np.pi/k; e=np.array([np.cos(a),np.sin(a),0]); t=np.linspace(0,1,9); P=np.array([*c,0])+e*(R+bow*np.sin(t*np.pi*1.15)-.06*t)[:,None]+np.array([0,0,1.])*(z1+(z0-z1)*t)[:,None]; m=M(); [limb__(m,p,q,.105-.035*u,.105-.035*(u+.12),mat) for p,q,u in zip(P[:-1],P[1:],t)]; g.merge(m)
            lathe(g,[(.0,-.15),(.13,-.10),(.17,.02),(.13,.13),(.0,.17)],8,I[mat],c=tuple(P[0]+e*.05)); lathe(g,[(.17,0),(.16,.07),(.07,.15)],8,I[mat],c=tuple(P[-1])); [lathe(g,[(.0,-.05),(.055,0),(.0,.05)],5,I[mat],c=tuple(P[j]+e*.10)) for j in(2,4,6)]
    def limb__(m,p,q,r0,r1,mat): d=q-p; L=np.linalg.norm(d); d/=L; u=np.cross(d,(0,1.,0) if abs(d[1])<.8 else (1.,0,0)); u/=np.linalg.norm(u); w=M(); lathe(w,[(r0,0),(r1,L*1.04)],7,I[mat],cap=False); m.merge(w,frame(p,u,np.cross(d,u),d))
    c=at[0]; slab_(c,1.75,1.55); z=1.92; o=(*c,z); legs(c,1.16,.36,z-.05); hoop(g,o,(0,0,1),1.24,.16,.20,mat); hoop(g,o,(0,0,1),1.05,.10,.03,mat)      # horizon ring and the nest of hoops inside it
    P=np.array([0,np.cos(np.radians(37.6)),np.sin(np.radians(37.6))])
    for ax,R,w,t in(((1,0,0),1.09,.11,.045),((0,1,0),1.09,.09,.04),(P,1.02,.09,.04),((0,.76,-.64),1.05,.05,.04),((.0,-P[2],P[1]),.92,.07,.035),((.7,-P[2]*.7,P[1]*.7),.92,.07,.035),((np.sin(.41),P[1]*np.cos(.41),P[2]*np.cos(.41)),.95,.10,.035),((.9,.2,.3),.80,.06,.03),((-.6,.62,.5),.80,.06,.03)): hoop(g,o,ax,R,w,t,mat)
    rod(g,np.array(o)-P*1.04,np.array(o)+P*1.04,.030,mat,6); box(g,o,(.10,.10,1.4),0,I[mat],.5,T=T(o)@T(rx=.6)@T((-o[0],-o[1],-o[2]))); lathe(g,[(.20,.34),(.24,.42),(.12,.55),(.09,.72),(.14,.80),(.05,.86)],10,I[mat],c=(*c,0))
    c=at[1]; slab_(c,1.45,1.45); deck(g,[(c[0]-.62,c[1]-.62),(c[0]+.62,c[1]-.62),(c[0]+.62,c[1]+.62),(c[0]-.62,c[1]+.62)],.34,1.72,'granite'); lathe(g,[(.20,1.72),(.20,1.93),(.215,1.94),(.215,1.98),(.20,1.99),(.20,2.18),(.215,2.19),(.215,2.23),(.20,2.24),(.20,2.46),(.215,2.47),(.215,2.52),(.165,2.52),(.165,2.1),(0,2.1)],16,I[mat],c=(*c,0),cap=False)
    c=at[2]; slab_(c,1.75,1.75); legs(c,1.10,.52,1.30,bow=.10); [box(g,(0,0,0),(2.9,.20,.18),0,I[mat],.5,T=T((*c,.43),rz=a)) for a in(np.pi/4,-np.pi/4)]; a=np.linspace(0,np.pi/2,9); R=1.12
    lathe(g,[(R*np.sin(u),1.42-R*.80*np.cos(u)) for u in a]+[(R+.16,1.42),(R+.16,1.52),(R-.08,1.52)]+[((R-.08)*np.sin(u),1.52-(R-.08)*.80*np.cos(u)) for u in a[::-1]],28,I[mat],c=(*c,0),cap=False)
    for i in range(7): t=np.linspace(-1.05,1.05,9)*(1-.0*i); y=-.62+.20*i; r_=(R-.10); q=[(c[0]+u*np.sqrt(max(r_**2-y*y,0))*.9,c[1]+y,1.535-.80*np.sqrt(max(r_**2-(u*np.sqrt(max(r_**2-y*y,0))*.9)**2-y*y,0))) for u in t]; [rod(g,p,s_,.010,mat,4) for p,s_ in zip(q[:-1],q[1:])]
    rod(g,(c[0],c[1]-.80,1.14),(c[0],c[1]+.02,1.42),.05,mat,6); lathe(g,[(.13,0),(.06,.16),(.0,.40)],7,I[mat],c=(0,0,0)) if False else None; m=M(); lathe(m,[(.11,0),(.13,.05),(.05,.20),(.0,.42)],7,I[mat]); g.merge(m,T((c[0],c[1]-.10,1.36),rx=-1.0)); return S
def instruments_(**k): S=instruments(**k); a=k.get('at',((0,-3.9),(0,0),(-.2,4.2))); return S,None,[pt('armillary',a[0][0],a[0][1]-1.2,2.0),pt('raingauge',a[1][0],a[1][1]-.3,2.3),pt('sundial',a[2][0],a[2][1]-1.2,1.4)]
# ---------------------------------------------------------------- plaza furniture
def copies(name,m,W):
    """the two ends as plain meshes, which give the group its outline, and the rest as copies"""
    S=H.Scene(); g=S.g(name); [g.merge(m,w) for w in(W[0],W[-1])]; S.lib[name]=m; S.put(name,W[1:-1]); return S
def blades(n=23,step=2.2,h=6.25,run=7.,mat='seamgrey',rise=0.):
    """row of dark granite blades along +Y: each rises plumb, curves over at its foot and runs out low along +X; the top of the foot slopes to one side. rise: how much the ground climbs per metre along the row"""
    m=M(); r,z1=2.3,.56; u=np.linspace(0,np.pi/2,11); top=z1+r*1.15; inn=np.array([(.30,h),(.33,h*.72)]+[(.36+r-r*np.cos(a),z1+r*1.15*(1-np.sin(a))) for a in u]+[(run*.7,.55),(run,.52)])
    out=np.array([(0,h),(0,h*.72)]+[(0,top*(1-i/5)) for i in range(6)]+[((.36+r)*i/5,0) for i in range(1,6)]+[(run*.7,0),(run,0)]); f=np.linspace(0,1,11); w=np.r_[.17,.19,np.interp(f,[0,.35,1],[.21,.33,.50]),.52,.52]; k=np.r_[0,0,np.interp(f,[0,.45,1],[0,.02,.16]),.20,.22]; P=lambda q,s:np.c_[q[:,0],s*w,q[:,1]]; L,C,Q=P(inn,-1),np.c_[inn[:,0],w*.45,inn[:,1]],P(inn,1); L[:,2]-=k; Q[:,2]-=k*.25
    for s,e in((-1,L),(1,Q)): grid(m,np.stack([P(out,s),e],1),I[mat],smooth=True,flip=s<0)
    grid(m,np.stack([L,C],1),I[mat],smooth=True,flip=True); grid(m,np.stack([C,Q],1),I[mat],smooth=True,flip=True); grid(m,np.stack([P(out,-1),P(out,1)],1)[:8],I[mat],smooth=False,flip=False); quad(m,E4,(0,-.17,h),(.30,-.17,h),(.30,.17,h),(0,.17,h),mat); poly(m,E4,None,None,None) if False else m.add(np.array([(run,-.52,0),(run,.52,0),Q[-1],C[-1],L[-1]]),[[0,1,2,3,4]],None,I[mat],.5)
    ring=lambda i:np.array([P(out,-1)[i],L[i],C[i],Q[i],P(out,1)[i]])
    for i,t in((0,.45),(0,.98),(1,.7),(3,.5),(6,.0),(9,.0),(12,.0),(12,.99),(13,.5)): a=ring(i)*(1-t)+ring(i+1)*t; c=a.mean(0); d=(ring(i+1)-ring(i)).mean(0); d/=np.linalg.norm(d); a=c+(a-c)*1.012; grid(m,np.stack([a-d*.008,a+d*.008]),I['blackmetal'],smooth=False); grid(m,np.stack([a-d*.008,a+d*.008]),I['blackmetal'],smooth=False,flip=True)
    box(m,(.40,0,2.95),(.05,.24,.17),0,I['goldleaf'],.5,T=T((0,0,0))); return copies('blade',m,[T((0,(i-(n-1)/2)*step,(i-(n-1)/2)*step*rise)) for i in range(n)])
def shelter(L=20.,w=3.6,h=3.1):
    """long white bus shelter: a thin roof on slender posts, glass screens and benches; it runs along Y"""
    S=H.Scene(); g=S.g('b'); deck(g,[(-w/2,-L/2),(w/2,-L/2),(w/2,L/2),(-w/2,L/2)],h,h+.22,'white'); deck(g,[(-w/2+.15,-L/2+.15),(w/2-.15,-L/2+.15),(w/2-.15,L/2-.15),(-w/2+.15,L/2-.15)],h-.05,h,'steel'); quad(g,E4,(-w/2,L/2,h),(w/2,L/2,h),(w/2,-L/2,h),(-w/2,-L/2,h),'white')
    n=int(L//4)
    for i in range(n+1): y=-L/2+.6+i*(L-1.2)/n; [box(g,(x,y,h/2),(.10,.10,h),0,I['steel'],.5) for x in(-w/2+.35,w/2-.55)]
    for i in range(n):
        y0=-L/2+.7+i*(L-1.2)/n; y1=y0+(L-1.2)/n-.2
        if i%2==0: [quad(g,E4,*(P if f else P[::-1]),'pane') for f in(0,1) for P in([(-w/2+.35,y0,.15),(-w/2+.35,y1,.15),(-w/2+.35,y1,2.5),(-w/2+.35,y0,2.5)],)]; box(g,(-w/2+.75,(y0+y1)/2,.44),(.42,(y1-y0)*.8,.07),0,I['timber'],.5); [box(g,(-w/2+.75,(y0+y1)/2+q*(y1-y0)*.3,.2),(.30,.07,.42),0,I['steel'],.5) for q in(-1,1)]
    return S
def canopy(w=18.6,d=20.,h=4.3):
    """flat steel roof over the excavated footings of an old office gate: warm soffit, dark columns, glass rail round a sunken pit"""
    S=H.Scene(); g=S.g('b'); q=lambda a,b:[(-a,-b),(a,-b),(a,b),(-a,b)]; a,b=w/2,d/2; deck(g,q(a,b),h,h+.55,'sheetgrey'); deck(g,q(a-.5,b-.5),h+.55,h+.62,'stepgrate'); quad(g,E4,(-a+.1,b-.1,h-.01),(a-.1,b-.1,h-.01),(a-.1,-b+.1,h-.01),(-a+.1,-b+.1,h-.01),'timber')
    for x in np.linspace(-a+.6,a-.6,13): box(g,(x,0,h-.10),(.10,d-.6,.18),0,I['timber'],.5)
    for x in(-a+2.4,-a+2.4+(w-4.8)/3,a-2.4-(w-4.8)/3,a-2.4):
        for y in(-b+2.,b-2.): lathe(g,[(.24,0),(.24,h)],12,I['blackmetal'],c=(x,y,0),cap=False)
    c=[(-a+1.2,-b+1.2),(a-1.2,-b+1.2),(a-1.2,b-1.2),(-a+1.2,b-1.2)]; e=q(a+.6,b+.6)
    for i in range(4):
        p0,p1,o0,o1=c[i],c[(i+1)%4],e[i],e[(i+1)%4]; quad(g,E4,(*o0,.45),(*o1,.45),(*p1,.45),(*p0,.45),'slab'); quad(g,E4,(*o0,-.4),(*o1,-.4),(*o1,.45),(*o0,.45),'granite'); quad(g,E4,(*p1,.12),(*p0,.12),(*p0,.45),(*p1,.45),'granite'); [quad(g,E4,*(P if f else P[::-1]),'pane') for f in(0,1) for P in([(*p0,.47),(*p1,.47),(*p1,1.55),(*p0,1.55)],)]; rod(g,(*p0,1.57),(*p1,1.57),.025,'steel',5)
    quad(g,E4,(*c[0],.12),(*c[1],.12),(*c[2],.12),(*c[3],.12),'soil'); R=np.random.default_rng(4)
    for line in(((-6,-6),(6,-6)),((-6,-6),(-6,6)),((6,-6),(6,5)),((-6,1),(1,1)),((1,-6),(1,6)),((-6,6.4),(5,6.4))):
        p,q_=np.array(line,float); n=int(np.linalg.norm(q_-p)/.75)
        for i in range(n+1):
            if R.random()<.8: x=p+(q_-p)*i/n+R.normal(0,.10,2); s=R.uniform(.22,.42); box(g,(x[0],x[1],.12+s*.18),(s*1.6,s*1.3,s*.6),.08,I['granite'],R.random(),T=T((x[0],x[1],0),rz=R.uniform(0,3))@T((-x[0],-x[1],0)))
    return S
def runnel(at,w=1.05,curb=.34,h=.42,round_=True):
    """long shallow channel between stone curbs with bronze year lines across its bed; at: points (x, y, z) from its spring downstream"""
    S=H.Scene(); g=S.g('b'); P=np.array(at,float); d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; off=lambda s,z:np.c_[P[:,:2]+n*s,P[:,2]+z]
    a,b=w/2,w/2+curb; sec=[(-b,-.3),(-b,h-.02),(-b+.02,h),(-a-.02,h),(-a,h-.02),(-a,.06)]; [grid(g,np.stack([off(q*s,z) for s,z in sec],1),I['granite'],smooth=False,flip=q<0) for q in(1,-1)]; grid(g,np.stack([off(-a,.06),off(a,.06)],1),I['blackmetal'],smooth=False); grid(g,np.stack([off(-a,.10),off(a,.10)],1),I['water'],smooth=False)
    for e in(0,-1): [quad(g,E4,*(c if f else c[::-1]),'granite') for q in(-1,1) for c in([off(q*b,-.3)[e],off(q*a,-.3)[e],off(q*a,h)[e],off(q*b,h)[e]],) for f in(0,1)]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
    for s in np.arange(2.,L[-1],3.6): i=min(int(np.searchsorted(L,s))-1,len(P)-2); t=(s-L[i])/(L[i+1]-L[i]); c=P[i]*(1-t)+P[i+1]*t; m=np.r_[n[i]*a,0]; e=np.r_[d[i]*.025,0]; c=c+[0,0,.115]; quad(g,E4,c-m-e,c-m+e,c+m+e,c+m-e,'goldleaf')
    if round_: c=P[0]-np.r_[d[0]*1.9,0]; lathe(g,[(2.3,-.3),(2.3,.05),(1.35,.02)],28,I['blackmetal'],c=tuple(c),cap=False); lathe(g,[(1.02,-.2),(1.12,.14),(1.10,.30),(1.02,.34),(.0,.34)],28,I['granite'],c=tuple(c)); lathe(g,[(.94,.345),(0,.352)],28,I['timber'],c=tuple(c))
    return S
def spray(r=9.6,seed=5):
    """plaza fountain that writes old letters: a dark ring with pale discs, and jets along a square, an arch of two slants, a bar and a stem"""
    S=H.Scene(); g=S.g('b'); a=np.linspace(0,2*np.pi,65); c,s=np.cos(a),np.sin(a); ring=lambda q,z:np.c_[c*q,s*q,np.full(65,z)]; grid(g,np.stack([ring(r-.45,.075),ring(r+.45,.075)],1),I['blackmetal'],smooth=False); grid(g,np.stack([ring(0.01,.07),ring(r-.45,.07)],1),I['stepgrate'],smooth=False)
    for k in range(48): t=k/48*2*np.pi; lathe(g,[(.17,.08),(0,.083)],8,I['white'],c=(np.cos(t)*r,np.sin(t)*r,0))
    R=np.random.default_rng(seed); [S.lib.__setitem__(f'jet{k}',jet(hh,k)) for k,hh in enumerate((.75,1.0,1.3))]; q=r*.62; G=lambda p,e,n:[(p[0]+(e[0]-p[0])*i/n,p[1]+(e[1]-p[1])*i/n) for i in range(n)]
    for x,y in G((-q,-q),(q,-q),12)+G((q,-q),(q,q),12)+G((q,q),(-q,q),12)+G((-q,q),(-q,-q),12)+G((0,q),(-q,-q),13)[1:]+G((0,q),(q,-q),13)[1:]+G((-q,0),(q,0),12)[1:]+G((0,q),(0,-q),12)[1:]: S.put(f'jet{R.integers(3)}',[T((x,y,.06),rz=R.uniform(0,6),s=R.uniform(.55,.9))])
    return S
def watertunnel(L=30.,w=4.2,h=3.3,step=.72):
    """walk under thin arcs of water thrown from both sides so that they cross overhead; it runs along Y, with a dark wet pavement below"""
    S=H.Scene(); g=S.g('b'); deck(g,[(-w/2-.5,-L/2-1),(w/2+.5,-L/2-1),(w/2+.5,L/2+1),(-w/2-.5,L/2+1)],-.1,.07,'darkgranite'); u=np.linspace(0,1,19); R=np.random.default_rng(1); n=int((L-4)/step)
    for k in(-1,1):
        P=np.c_[-w/2+w*u,k*(-1.9+3.8*u),.08+h*4*u*(1-u)]; m=M(); [rod(m,p,q,.014-.004*t,'foam',3) for p,q,t in zip(P[:-1],P[1:],u)]; [lathe(m,[(0,-.035),(.022,0),(0,.03)],4,I['foam'],cap=False,c=tuple(p+R.normal(0,.03,3))) for p in P[2::3]]; S.lib[f'arc{k}']=m; S.put(f'arc{k}',[T((0,-L/2+2+i*step,0),s=(1,1,R.uniform(.94,1.05))) for i in range(n+1)])
    return S
def pots(at):
    """round concrete planters, wide at the rim; at: points (x, y, z)"""
    m=M(); lathe(m,[(.56,0),(.62,.03),(.86,.62),(.96,.94),(.96,1.0),(.88,1.0),(.86,.90)],20,I['sheetgrey'],cap=False); a=np.linspace(0,2*np.pi,20,endpoint=False); m.add(np.c_[.87*np.cos(a),.87*np.sin(a),np.full(20,.91)],[list(range(20))],None,I['soil'],.5); return copies('pot',m,[T(tuple(p)) for p in at])
def roadmarks(solid=(),dashed=(),yellow=(),zebra=(),w=.15):
    """painted lines on a carriageway. solid, dashed, yellow (a double line): polylines of [x, y, height]; zebra: [start, end, width, heights] of each crossing, bars across the way one walks; heights: of the ground at the right and the left of the start, then of the end"""
    S=H.Scene(); g=S.g('b'); up=np.array([0,0,.035])
    def strip(P,o,w_,mat,on=None):
        P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; at=lambda t:np.array([np.interp(t,d,P[:,k]) for k in range(3)]); L=[(a,min(a+on[0],d[-1])) for a in np.arange(0,d[-1]-1,on[1])] if on else list(zip(d[:-1],d[1:]))
        for a,b in L: p,q=at(a),at(b); u=(q-p)/(np.linalg.norm(q-p)+1e-9); n=np.array([-u[1],u[0],0]); quad(g,E4,*(v+up for v in(p-n*(o+w_/2)*-1-n*w_,q-n*(o+w_/2)*-1-n*w_,q+n*(o+w_/2),p+n*(o+w_/2))),mat)
    [strip(P,0,w,'white') for P in solid]; [strip(P,0,w,'white',(3.,8.)) for P in dashed]; [strip(P,o,.12,'yellow') for P in yellow for o in(-.16,.16)]
    for p,q,b,(z0,z1,z2,z3) in zebra:
        p,q=np.array([*p,0],float),np.array([*q,0],float); lie=lambda x,y:np.array([0,0,(z0*(1-x/L)+z2*x/L)*(.5-y/b)+(z1*(1-x/L)+z3*x/L)*(.5+y/b)]); L=np.linalg.norm((q-p)[:2]); u=(q-p)/L; n=np.array([-u[1],u[0],0]); rows=[(-b/2,-.12),(.12,b/2)] if b>7 else [(-b/2,b/2)]
        for t in np.arange(.4,L-.5,.95): [quad(g,E4,*(p+u*x+n*y+lie(x,y)+up for x,y in((t,a),(t+.48,a),(t+.48,c),(t,c))),'white') for a,c in rows]
    return S
# ---------------------------------------------------------------- concert hall
def around(r,d,z): x0,x1,y0,y1=r; return np.array([(x0-d,y0-d,z),(x1+d,y0-d,z),(x1+d,y1+d,z),(x0-d,y1+d,z)],float)
def skirt4(g,r,prof,mat,sides=(0,1,2,3),rnd=.5):
    """bands round the rectangle r=(x0,x1,y0,y1): prof lists (offset, z) from below upwards; sides 0 south, 1 east, 2 north, 3 west"""
    for (d0,z0),(d1,z1) in zip(prof[:-1],prof[1:]):
        A,B=around(r,d0,z0),around(r,d1,z1)
        for i in sides: j=(i+1)%4; quad(g,E4,A[i],A[j],B[j],B[i],mat,rnd)
def eaves(S,g,r,z,out,rise,lite,sides=(0,1,2,3),beams=1.7,tile='seamgrey',lip=.55,back=.26):
    """great flat eave: beams that reach out from the wall to a dark soffit, and a tiled fascia that leans back; z: its lower lip"""
    skirt4(g,r,[(0,z-.15),(out,z)],'seamgrey',sides); n=2 if lite else 13; zz=np.linspace(z,z+rise,n+1); k=lambda v:out-back*(v-z)
    if lite: skirt4(g,r,[(k(v),v) for v in zz],tile,sides)
    else:
        skirt4(g,r,[(k(z),z),(k(z)+.02,z+.16)],'seamgrey',sides)
        for i,(a,b) in enumerate(zip(zz[:-1],zz[1:])): skirt4(g,r,[(k(a)+.05,a+.02),(k(b)-.01,b+.02)],tile,sides,.35+.3*((i*7)%5)/4); skirt4(g,r,[(k(a)-.02,a+.02),(k(a)+.05,a+.02)],tile,sides,.3)
    T_=around(r,k(z+rise),z+rise+.02); quad(g,E4,*T_,'sheetgrey'); return k(z+rise)
def screen(n=1.2):
    """one square of the lattice behind the columns: slanting frets that lock into one another"""
    m=M(); q=.055
    for a,b in(((0,0),(.5,.5)),((.5,.5),(1,1)),((0,.5),(.25,.75)),((.25,.75),(0,1)),((.5,0),(.75,.25)),((.75,.25),(1,0)),((.25,.25),(.5,0)),((.75,.75),(1,.5)),((.0,.5),(.25,.25)),((.5,1),(.75,.75)),((.25,.75),(.5,1)),((.75,.25),(1,.5)),((0,0),(0,1)),((0,0),(1,0))):
        a,b=np.array(a)*n,np.array(b)*n; d=b-a; L=np.hypot(*d); d/=L; bump(m,frame((a[0],0,a[1]),(d[0],0,d[1]),(0,1,0),(-d[1],0,d[0])),0,L,-q/2,q/2,.05,'oldbark',cap=False)
    return m
def hallpost(h=16.9,a=.66,mat='oldgranite'):
    """square granite column with cut corners; above a pale band it opens into a cross-shaped head"""
    m=M(); O=lambda s,c,z:np.array([(-s+c,-s,z),(s-c,-s,z),(s,-s+c,z),(s,s-c,z),(s-c,s,z),(-s+c,s,z),(-s,s-c,z),(-s,-s+c,z)]); rows=[(a*1.06,.16,0,mat),(a,.16,h*.97,mat),(a*.98,.16,h*.97,'white'),(a*.98,.16,h*1.0,'white'),(a*1.0,.16,h*1.0,mat),(a*1.10,.24,h+.7,mat),(a*1.50,.62,h+1.45,mat),(a*1.95,1.05,h+2.0,mat),(a*1.95,1.05,h+2.35,mat)]
    for (s0,c0,z0,_),(s1,c1,z1,mt) in zip(rows[:-1],rows[1:]): A,B=O(s0,c0,z0),O(s1,c1,z1); [quad(m,E4,A[i],A[(i+1)%8],B[(i+1)%8],B[i],mt) for i in range(8)]
    return m
def ashlarwall(g,p,q,z0,z1,holes=(),step=(1.75,.92),mat='oldgranite',R=None):
    """stone-faced wall from p to q (plan), facing right of p->q ... outward normal = (dy,-dx); holes: (s0,s1,z0,z1) glazed slots"""
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.hypot(*d); d/=L; surf=lambda u,z:np.stack([p[0]+d[0]*u,p[1]+d[1]*u,z],-1); nz=max(1,round((z1-z0)/step[1])); nu=max(1,round(L/step[0])); a=[i*L/nu for i in range(nu+1)]; b=[0.]+[(i+.5)*L/nu for i in range(nu)]+[L]; stones(g,surf,[a,b],list(np.linspace(z0,z1,nz+1)),mat,.010,.014,R=R)
    n=np.array([d[1],-d[0]]); quad(g,E4,(*(p-n*.02),z0),(*(q-n*.02),z0),(*(q-n*.02),z1),(*(p-n*.02),z1),'stone'); W=frame((p[0],p[1],0),(d[0],d[1],0),(-n[0],-n[1],0),(0,0,1))
    for a0,a1,h0,h1 in holes: bump(g,W,a0-.10,a1+.10,h0-.10,h1+.10,.05,mat); quad(g,W,(a0,-.055,h0),(a1,-.055,h0),(a1,-.055,h1),(a0,-.055,h1),'glass')
def flyer(g,W,s=1.,mat='oldgranite'):
    """shallow carving of a flying figure with streaming scarves"""
    C=lambda P,w0,w1:ribbon(g,W,np.stack([PchipInterpolator(range(len(P)),np.array(P)[:,i])(np.linspace(0,len(P)-1,14)) for i in(0,1)],-1)*s,(w0*s,w1*s),.05*s,mat)
    for P,a,b in(([(-.3,.9),(-.9,1.6),(-.6,2.6),(.4,2.9),(1.2,2.2)],.16,.05),([(.0,.7),(.8,1.2),(1.5,.9),(2.0,1.5)],.16,.05),([(-1.8,-.6),(-1.0,-.2),(-.2,.1),(.5,.4)],.60,.34),([(-2.4,-1.3),(-1.7,-1.0),(-1.0,-.5)],.10,.45),([(.4,.4),(.9,.1),(1.3,.4)],.22,.12),([(-1.9,-.1),(-2.5,.5),(-2.2,1.2)],.14,.04),([(.3,.2),(.2,-.6),(.9,-1.1),(1.8,-.7)],.14,.04),([(-1.0,-.8),(-.5,-1.5),(.4,-1.7)],.14,.04)): C(P,a,b)
    a=np.linspace(0,2*np.pi,13); poly(g,W,np.c_[.62+.24*np.cos(a),.74+.27*np.sin(a)][:-1]*s,-.06*s,mat)
def concerthall(lite=False):
    """performing arts centre of three linked halls. Local axes are the compass (x east, y north); the origin is the middle of the great hall's east front at street level.
    Great hall: granite corner blocks, tall columns before latticed walls, a leaning cornice, then a wide tiled eave carried on beams. Broad steps climb between it and the south hall"""
    S=H.Scene(); g=S.g('hall'); X0,X1,Y0,Y1=-75.,0.,-36.4,36.4; R=np.random.default_rng(3); zc=19.25; st=(3.4,1.9) if lite else (1.75,.92); lat='bogwood'
    wall=(lambda p,q,a,b,holes=():(quad(g,E4,(*p,a),(*q,a),(*q,b),(*p,b),'oldgranite'))) if lite else (lambda p,q,a,b,holes=():ashlarwall(g,p,q,a,b,holes,st,R=R))
    # corner blocks, cut away at the foot
    for sy in(-1,1):
        ya,yb=sorted((sy*26.4,sy*36.4)); wall((0,ya),(0,yb),3.6,zc); lo=np.array([(-1.6,ya+.0),(-1.6,yb-.0)]); 
        if sy>0: wall((0,Y1),(-15.5,Y1),3.6,zc); wall((-15.5,Y1),(-15.5,Y1-3.2),0,zc)
        else: wall((-15.5,Y0),(0,Y0),3.6,zc); wall((-15.5,Y0+3.2),(-15.5,Y0),0,zc)
        yo=sy*36.4; yi_n=sy*26.4; e=sy*34.8; B=[(0,yi_n),(0,yo),(-15.5,yo)]; C=[(-1.6,yi_n),(-1.6,e),(-15.5,e)]
        for i in range(2): q=[(*C[i],1.9),(*C[i+1],1.9),(*B[i+1],3.6),(*B[i],3.6)]; quad(g,E4,*(q if sy>0 else [q[1],q[0],q[3],q[2]]),'oldgranite'); q=[(*C[i],-.6),(*C[i+1],-.6),(*C[i+1],1.9),(*C[i],1.9)]; quad(g,E4,*(q if sy>0 else [q[1],q[0],q[3],q[2]]),'seamgrey')
        q=[(0,yi_n,zc),(0,yi_n,3.6),(-1.6,yi_n,1.9),(-1.6,yi_n,-.6),(-3.2,yi_n,-.6),(-3.2,yi_n,zc)]; P=[(-p[0]*sy,p[2]) for p in q]; poly(g,frame((0,yi_n,0),(-sy,0,0),(0,sy,0),(0,0,1)),P,0,'oldgranite')
        if not lite: flyer(g,frame((0,sy*31.4,12.2),(0,1,0),(-1,0,0),(0,0,1)),1.25); flyer(g,frame((-7.7,sy*36.4,12.2),(-sy,0,0),(0,-sy,0),(0,0,1)),1.25) if sy>0 else None
    # columns before the lattice: six on the east, three on the north and south
    if not lite: S.lib['hallpost']=hallpost(); S.lib['screen']=screen(1.2)
    def bay(W,L,n,z0=0.):
        """latticed wall of length L in frame W with n columns before it"""
        d=3.0; quad(g,W,(0,d+.12,z0),(L,d+.12,z0),(L,d+.12,zc),(0,d+.12,zc),'glass'); quad(g,W,(0,0,zc),(L,0,zc),(L,d,zc),(0,d,zc),'concrete')
        for i in range(n):
            x=(i+1)*L/(n+1)
            if lite: bump(g,W,x-.66,x+.66,z0,zc,1.32,'oldgranite',1.3)
            else: S.put('hallpost',[W@T((x,.66,0))])
        for z,h in((3.5,.5),(8.7,1.15)): bump(g,W,0,L,z,z+h,.16,'blackmetal',d)
        if lite: quad(g,W,(0,d,4),(L,d,4),(L,d,zc),(0,d,zc),lat); return
        k=int(L//1.2); S.put('screen',[W@T(((L-k*1.2)/2+i*1.2,d,z)) for i in range(k) for z in [4.1+1.2*j for j in range(4) if 4.1+1.2*j<8.7]+[9.9+1.2*j for j in range(8) if 9.9+1.2*j<zc]])
        for i in range(int(L/1.9)+1): x=i*L/int(L/1.9); bump(g,W,x-.05,x+.05,z0,3.5,.10,'blackmetal',d+.05)
    bay(frame((0,-26.4,0),(0,1,0),(-1,0,0),(0,0,1)),52.8,6); bay(frame((-15.5,Y1,0),(-1,0,0),(0,-1,0),(0,0,1)),25.,3); bay(frame((-40.5,Y0,0),(1,0,0),(0,1,0),(0,0,1)),25.,3,0)
    slots=lambda L,xs,zs,w=.28,h=1.15,n=3:[(x+i*.55,x+i*.55+w,z,z+h) for x in xs for z in zs for i in range(n) if x+i*.55+w<L]
    wall((-40.5,Y1),(X0,Y1),0,zc,slots(34.5,(3.,8.,16.,22.,28.),(5.6,10.4,14.4))); wall((X0,Y0),(-40.5,Y0),0,zc,slots(34.5,(4.,12.,20.,28.),(10.4,14.4))); wall((-40.5,Y1-3.2),(-40.5,Y1),0,zc); wall((-40.5,Y0),(-40.5,Y0+3.2),0,zc); quad(g,E4,(X0,Y1,0),(X0,Y0,0),(X0,Y0,30),(X0,Y1,30),'oldgranite')
    r=(X0,X1,Y0,Y1); sd=(0,1,2); skirt4(g,r,[(0,zc),(1.35,zc+.05),(2.35,zc+2.35),(1.9,zc+2.35),(1.9,zc+2.15),(-.4,zc+2.15)],'concrete',sd); skirt4(g,r,[(-.4,zc+2.1),(-.4,zc+4.9)],'glass',sd); top=eaves(S,g,r,zc+4.75,10.3,5.3,lite,sd)
    if not lite:          # beams under the eave
        b=M(); q=[(.0,-.75),(.0,.0),(5.6,.0),(5.6,-.22)]; [quad(b,E4,*( [(s*.17,-x,z) for x,z in(q if s>0 else q[::-1])]),'concrete') for s in(-1,1)]; quad(b,E4,(-.17,0,-.75),(.17,0,-.75),(.17,-5.6,-.22),(-.17,-5.6,-.22),'concrete'); quad(b,E4,(-.17,-5.6,-.22),(.17,-5.6,-.22),(.17,-5.6,0),(-.17,-5.6,0),'concrete'); S.lib['outrig']=b; z=zc+4.68
        S.put('outrig',[T((.0-.4,Y0+1.+i*1.77,z),rz=np.pi/2) for i in range(int(70.8/1.77)+1)]+[T((-1.-i*1.77,Y1-.4,z),rz=np.pi) for i in range(int(72/1.77))]+[T((-1.-i*1.77,Y0+.4,z)) for i in range(int(72/1.77))]); [S.put('outrig',[T((-.4,s*36.,z),rz=np.pi/2+s*np.pi/4,s=(1.6,1.45,1.15))]) for s in(-1,1)]
        for i in range(1,42): y=Y0+i*72.8/42; box(g,(-.36,y,zc+3.5),(.12,.12,2.7),0,I['blackmetal'],.5)
    box(g,(-50,0,33.4),(36,46,7.4),0,I['concrete'],.45); box(g,(-49,0,38.4),(22,30,3.2),0,I['concrete'],.6)
    for k in range(0 if lite else 9): box(g,(-31.9,-20+k*5,33.6),(.25,1.2,6.2),0,I['sheetgrey'],.5)
    # rear wing, chamber hall and the south hall: plainer walls under smaller eaves of the same shape
    def block(x0,x1,y0,y1,h,out,rise,sides,holes=None,z0=0.):
        E_=[((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]
        for i in(0,1,2,3): L=np.hypot(E_[i][1][0]-E_[i][0][0],E_[i][1][1]-E_[i][0][1]); wall(*E_[i],z0,h,slots(L,np.arange(2.5,L-2.5,4.6),holes) if holes and i in sides else ())
        q=(x0,x1,y0,y1); skirt4(g,q,[(0,h),(.9,h+.05),(1.5,h+1.35),(.0,h+1.35),(-.3,h+1.35),(-.3,h+2.6)],'concrete',sides); eaves(S,g,q,h+2.6,out,rise,lite,sides)
    block(-123,X0,-44.,29.,14.5,3.6,3.4,(0,2,3),(3.2,7.4,11.)); block(-72.,-38.,-101.,-37.2,13.6,3.4,3.0,(0,1,3),(9.6,)); block(-28.,.6,-100.,-71.,12.2,4.6,3.2,(0,1,2),None)
    if not lite: bay_=lambda W,L,n,h:[S.put('hallpost',[W@T(((i+1)*L/(n+1),-.9,0),s=(.72,.72,h/19.3))]) for i in range(n)]; bay_(frame((.6,-96.,0),(0,1,0),(-1,0,0),(0,0,1)),21.,4,12.2); [quad(g,frame((.62,-96+i*4.2+.9,0),(0,1,0),(-1,0,0),(0,0,1)),(0,0,.3),(2.4,0,.3),(2.4,0,10.6),(0,0,10.6),'glass') for i in range(5)]
    quad(g,E4,(-38,-101,.02),(-28,-101,.02),(-28,-71,12.),(-38,-71,12.),'oldgranite') if False else box(g,(-33,-86,6.),(10,29.6,12.),0,I['oldgranite'],.5)
    # broad steps between the halls, in two flights with a landing, rails and cheek walls
    y0,y1=-71.,-36.4; n=12 if lite else 44; run=26.; hh=7.4; xs=lambda i:.6-run*i/n-(2.2 if i>n//2 else 0.)
    for i in range(n): a,b=xs(i),xs(i+1); z=hh*(i+1)/n; quad(g,E4,(a,y0,z-hh/n),(a,y1,z-hh/n),(a,y1,z),(a,y0,z),'oldgranite',.4+.2*(i%2)); quad(g,E4,(a,y0,z),(a,y1,z),(b,y1,z),(b,y0,z),'oldgranite',.55)
    quad(g,E4,(xs(n),y0,hh),(xs(n),y1,hh),(-38.,y1,hh),(-38.,y0,hh),'oldgranite')
    for y in(y0+.35,y1-.0): deck(g,[(.9,y-.35),(.9,y+.35),(-3,y+.35),(-3,y-.35)],-.5,1.3,'oldgranite')
    if not lite:
        for f in(.33,.67): y=y0+(y1-y0)*f; [rod(g,(xs(i),y,hh*i/n+.95),(xs(j),y,hh*j/n+.95),.035,'steel',5) for i,j in((0,n//2),(n//2+1,n))]; [rod(g,(xs(i),y,hh*i/n),(xs(i),y,hh*i/n+.95),.03,'steel',5) for i in range(0,n+1,5)]
        for x in(-9.,-5.5,-2.): rod(g,(x,Y0-1.6,0),(x,Y0-1.6,9.),.05,'steel',6)
    return S
def concerthall_(**k): return concerthall(True,**k),concerthall(**k),[pt('hallposts',.5,-3.8,12.,(1,0,0)),pt('halleave',9.,0,26.,(1,0,0)),pt('lattice',-2.8,3.8,12.,(1,0,0)),pt('widesteps',-8.,-54.,2.4,(1,0,0))]
# ---------------------------------------------------------------- towers along the avenue
def bay_(kind,b,n,fh,lite,c):
    """one bay of a tower front, b wide and n storeys high: x along the wall from 0, outward -y, z up from the first typical floor. c: colours"""
    m=M(); wall,glaz=c['wall'],c['glass']; H_=n*fh; q=lambda x0,x1,z0,z1,y,mat,r=.5:quad(m,E4,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat,r)
    if kind=='fins':         # two ribs of ribbed concrete to a bay, dark glass between them, an open slot under the crown
        w=b*.40; q(w,b,0,H_,0,glaz)
        if lite: q(0,w,0,H_+4.6,-.5,wall); q(w,b,H_,H_+4.6,-.05,wall); return m
        for x in(0,w*.56): bump(m,E4,x+.04,x+w*.44,0,H_+5.0,.95,wall)
        bump(m,E4,0,w,0,H_+4.4,.55,wall); [q(w,b,i*fh,i*fh+.55,-.03,'blackmetal') for i in range(1,n)]; [bump(m,E4,w+(b-w)*t-.05,w+(b-w)*t+.05,0,H_,.12,'blackmetal',cap=False) for t in(.33,.66)]; bump(m,E4,w,b,H_+1.5,H_+4.4,.35,wall); bump(m,E4,w,b,H_-.5,H_,.30,wall); q(w,b,H_,H_+1.5,.0,'sheetgrey')
    elif kind=='grid':       # square windows set into a precast wall
        w,h=b*.50,fh*.56; x0=(b-w)/2
        if lite: q(0,b,0,H_,0,wall); [q(x0,x0+w,i*fh+fh*.24,i*fh+fh*.24+h,-.03,glaz) for i in range(n)]; return m
        for i in range(n):
            z=i*fh; a,e=z+fh*.24,z+fh*.24+h; t=.5+.05*(i%3); q(0,x0,z,z+fh,0,wall,t); q(x0+w,b,z,z+fh,0,wall,t); q(x0,x0+w,z,a,0,wall,t); q(x0,x0+w,e,z+fh,0,wall,t); y=.42; q(x0,x0+w,a,e,y,glaz,.3+.1*(i*7%5)); [quad(m,E4,*p,wall,.3) for p in([(x0,0,a),(x0+w,0,a),(x0+w,y,a),(x0,y,a)],[(x0,y,e),(x0+w,y,e),(x0+w,0,e),(x0,0,e)],[(x0,0,a),(x0,y,a),(x0,y,e),(x0,0,e)],[(x0+w,y,a),(x0+w,0,a),(x0+w,0,e),(x0+w,y,e)])]; q(x0,x0+w,a+h*.60,a+h*.68,y-.06,'white'); q(x0+w*.62,x0+w*.70,a,a+h*.62,y-.06,'white'); q(0,b,z-.06,z+.06,-.03,'stone')
        q(-.04,.04,0,H_,-.03,'stone')
    elif kind=='decks':      # floor slabs that jut out, with fins and deep windows between them
        q(0,b,0,H_,.0,glaz)
        for i in range(n):
            z=i*fh
            if lite: q(0,b,z,z+fh*.40,-.4,wall); continue
            bump(m,E4,0,b,z,z+fh*.34,.42,wall,cap=True); bump(m,E4,0,b,z+fh*.93,z+fh,.75,wall)
        if not lite: bump(m,E4,0,b*.10,0,H_,.62,wall); [bump(m,E4,b*t-.04,b*t+.04,0,H_,.10,'white',cap=False) for t in(.32,.55,.78)]
    elif kind=='veil':       # glass wall behind thin upright blades, a pale line at every second floor
        q(0,b,0,H_,0,glaz)
        for i in range(0,n+1):
            z=i*fh; r=.16 if i%2 else .30
            if lite: q(0,b,z-r,z+r,-.05,wall)
            else: bump(m,E4,0,b,z-r,z+r,.22 if i%2 else .40,wall)
        if not lite: [bump(m,E4,b*t-.05,b*t+.05,0,H_,.34,wall,cap=False) for t in(.04,.29,.54,.79)]
    elif kind=='piers':      # pilasters the whole height, paired windows between, spandrels a little behind them
        q(0,b,0,H_,0,glaz)
        if lite: q(0,b*.34,0,H_+1.6,-.3,wall); [q(b*.34,b,i*fh,i*fh+fh*.36,-.1,wall) for i in range(n+1)]; return m
        bump(m,E4,0,b*.34,0,H_+1.8,.50,wall); [bump(m,E4,b*.34,b,i*fh-.02,i*fh+fh*.36,.18,wall) for i in range(n+1)]; bump(m,E4,b*.64,b*.70,0,H_,.12,wall,cap=False)
    return m
def tower(w,d,n,kind='grid',fh=3.7,bay=4.,base=5.,wall='granite',glass='pane',corner=0.,foot='glass',roof=(.5,.4,5.),lite=False,sides=(0,1,2,3),wings=(),lined=.5):
    """city tower of n storeys over a taller ground floor on a w x d rectangle. kind: see bay_; corner: width of a glazed strip at each corner; roof: share of width and depth, height of the plant room; wings: lower blocks (x0,x1,y0,y1,height)"""
    S=H.Scene(); g=S.g('b'); c=dict(wall=wall,glass=glass); H_=base+n*fh; F_=[(-w/2,-d/2,1,0,w),(w/2,-d/2,0,1,d),(w/2,d/2,-1,0,w),(-w/2,d/2,0,-1,d)]; top=H_+(4.6 if kind=='fins' else 0)
    for i,(x,y,dx,dy,L) in enumerate(F_):
        W=frame((x,y,0),(dx,dy,0),(-dy,dx,0),(0,0,1)); u=L-2*corner; k=max(1,round(u/bay)); b=u/k; nm=f'bay{i%2}'
        if lite: m=bay_(kind,b,n,fh,True,c); [g.merge(m,W@T((corner+j*b,0,base))) for j in range(k)]
        else:
            if nm not in S.lib: S.lib[nm]=bay_(kind,b,n,fh,False,c)
            S.put(nm,[W@T((corner+j*b,0,base)) for j in range(k)])
        if corner:
            for a in(0,L-corner): quad(g,W,(a,.05,base),(a+corner,.05,base),(a+corner,.05,H_),(a,.05,H_),'pane'); [] if lite else [bump(g,W,a,a+corner,base+j*fh-.22,base+j*fh+.22,.08,'steel',.05) for j in range(n+1)]+[bump(g,W,a+corner*t-.05,a+corner*t+.05,base,H_,.10,'steel',.05,cap=False) for t in(.33,.66)]
        quad(g,W,(0,.35,-1.5),(L,.35,-1.5),(L,.35,base),(0,.35,base),foot); bump(g,W,0,L,base-.7,base,.30,wall,.35)
        if not lite: [bump(g,W,corner*0+j*L/max(2,round(L/bay/1.5))-.35,corner*0+j*L/max(2,round(L/bay/1.5))+.35,-1.5,base-.7,.10,wall,.35) for j in range(max(2,round(L/bay/1.5))+1)]
        if kind!='fins': bump(g,W,-.0,L,H_,H_+1.3,.12,wall)
    deck(g,[(-w/2+.05,-d/2+.05),(w/2-.05,-d/2+.05),(w/2-.05,d/2-.05),(-w/2+.05,d/2-.05)],top-.6 if kind=='fins' else H_,(top-.6 if kind=='fins' else H_)+.02,'concrete')
    if roof: box(g,(0,0,top+roof[2]/2-.5),(w*roof[0],d*roof[1],roof[2]+1),0,I['concrete'],lined); [] if lite else [box(g,(w*a,d*b,top+1.2),(2.6,2.,2.4),0,I['zincsteel'],.5) for a,b in((-.36,.3),(-.36,.14),(.36,-.3),(.34,.2))]
    for x0,x1,y0,y1,h in wings: r=(x0,x1,y0,y1); k=max(1,int(h//4)); [skirt4(g,r,[(0,-1.5 if i==0 else i*h/k),(0,i*h/k+h/k*.40)],wall) or skirt4(g,r,[(-.25,i*h/k+h/k*.38),(-.25,(i+1)*h/k)],glass) for i in range(k)]; skirt4(g,r,[(.1,h-.3),(.1,h+.8),(-.3,h+.8)],wall); quad(g,E4,*around(r,0,h),'concrete')
    return S
def tower_(**k): return tower(lite=True,**k),tower(**k),[]
plain=lambda f:lambda **k:(f(**k),None,[])
MAKE=dict(admiralstand=yi_,kingstand=sejong_,instruments=instruments_,bladerow=lambda **k:(blades(**k),None,[pt('blades',.3,0,3.4,(1,0,0))]),busshelter=plain(shelter),pitcanopy=lambda **k:(canopy(**k),None,[pt('pitcanopy',0,-9.6,4.5)]),runnel=lambda **k:(runnel(**k),None,[pt('runnel',*np.array(k['at'][len(k['at'])//2],float)+[0,0,.5])]),letterjets=lambda **k:(spray(**k),None,[pt('letterjets',0,-5.9,1.)]),watertunnel=lambda **k:(watertunnel(**k),None,[pt('watertunnel',0,0,3.4)]),planterpots=plain(pots),roadmarks=plain(roadmarks),spouts=spouts,avenuetower=tower_,concerthall=concerthall_)
def ready(f):
    """copies are stored with the kind of their source, as the packer reads them"""
    def g(**k):
        r=f(**k); [S.lib.__setitem__(n,('works',m)) for S in r[:2] if S is not None for n,m in list(S.lib.items()) if not isinstance(m,tuple)]; return r
    return g
MAKE={k:ready(f) for k,f in MAKE.items()}
