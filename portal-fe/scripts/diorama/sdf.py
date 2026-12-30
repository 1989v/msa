"""sculpted parts: smooth-union distance fields -> marching cubes. local axes: x right, -y forward, z up. metres."""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(3)
class S:
    def __init__(s,lo,hi,h): s.lo=np.array(lo,float); s.h=h; ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; s.P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32); s.d=np.full(s.P.shape[:3],9.,np.float32)
    def u(s,d,k=.03):
        a=np.clip(.5+.5*(s.d-d)/k,0,1); s.d=s.d*(1-a)+d*a-k*a*(1-a); return s
    def cut(s,d,k=.015): 
        a=np.clip(.5-.5*(s.d+d)/k,0,1); s.d=s.d*(1-a)+(-d)*a+k*a*(1-a); return s
    def ell(s,c,r,rot=None):
        q=s.P-np.array(c,np.float32); 
        if rot is not None:
            ax,an=rot; ca,sa=np.cos(an),np.sin(an); i,j=[(1,2),(2,0),(0,1)][ax]; q=q.copy(); a,b=q[...,i].copy(),q[...,j].copy(); q[...,i]=a*ca+b*sa; q[...,j]=-a*sa+b*ca
        r=np.array(r,np.float32); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)+1e-6; return k0*(k0-1)/k1
    def cap(s,a,b,r0,r1=None):
        a,b=np.array(a,np.float32),np.array(b,np.float32); r1=r0 if r1 is None else r1; pa=s.P-a; ba=b-a; t=np.clip((pa@ba)/(ba@ba),0,1); return np.linalg.norm(pa-t[...,None]*ba,axis=-1)-(r0+(r1-r0)*t)
    def box(s,c,h,r=.01): q=np.abs(s.P-np.array(c,np.float32))-np.array(h,np.float32)+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    def E(s,c,r,k=.03,rot=None): return s.u(s.ell(c,r,rot),k)
    def L(s,a,b,r0,r1=None,k=.03): return s.u(s.cap(a,b,r0,r1),k)
    def two(s,f): f(1); f(-1); return s
    def curl(s,c,r,ax=0,k=.012,w=.3,turn=1.6,sg=1,ph=0):
        t=np.linspace(0,turn*2*np.pi,int(14*turn)); R=r*(1-t/t[-1]*.85); o=[(1,2),(2,0),(0,1)][ax]; P=np.zeros((len(t),3)); P[:,o[0]]=R*np.cos(ph+sg*t); P[:,o[1]]=R*np.sin(ph+sg*t); P+=np.array(c)
        for a,b in zip(P[:-1],P[1:]): s.u(s.cap(a,b,r*w*.55),k)
        return s
    def mesh(s,name,rough=.004,seed=1):
        n=np.random.default_rng(seed).normal(size=s.d.shape).astype(np.float32); d=s.d+rough*(gaussian_filter(n,3)*14*.6+gaussian_filter(n,1.2)*4*.25); d[...,0]=np.maximum(d[...,0],.01)
        v,f,_,_=marching_cubes(d,0); v=v*s.h+s.lo; np.savez(f'sc/{name}.npz',v=v.astype(np.float32),f=f[:,::-1].astype(np.int32)); print(name,len(v),len(f))
def head(s,c,r,curls=True,horn=False,k=.02):
    x,y,z=c; s.E((x,y,z),(r,r*1.02,r*.9),k); s.E((x,y-r*.85,z-r*.28),(r*.66,r*.55,r*.42),k); s.E((x,y-r*1.28,z-r*.08),(r*.30,r*.18,r*.17),k*.6)      # skull, muzzle, nose
    s.two(lambda q:s.E((x+q*r*.45,y-r*.78,z+r*.30),(r*.24,r*.22,r*.20),k*.5)); s.two(lambda q:s.L((x+q*r*.2,y-r*.88,z+r*.56),(x+q*r*.74,y-r*.55,z+r*.62),r*.11,r*.07,k*.5))
    s.cut(s.ell((x,y-r*1.18,z-r*.50),(r*.60,r*.40,r*.085)),.01); s.two(lambda q:s.E((x+q*r*.86,y-r*.05,z+r*.42),(r*.15,r*.30,r*.30),k*.5))
    if curls:
        for i,a in enumerate(np.linspace(-2.6,2.6,9)):
            for zz,rr in((-.55,.34),(.0,.34),(.5,.30)): 
                X=x+np.sin(a)*r*1.02; Y=y+r*.28+np.cos(a)*r*.62; 
                if Y>y-r*.2: s.E((X,Y,z+zz*r),(r*rr,)*3,.008)
    if horn: s.L((x,y,z+r*.8),(x,y+r*.9,z+r*1.45),r*.18,r*.08,k)
def seated(name,H=.60,h=.0072,seed=1,lift=0):
    """crouching beast: heavy round back with combed fur, curled mane, broad muzzle"""
    s=S((-.25,-.42,-.01),(.25,.34,.58),h); r=np.random.default_rng(seed); tz=.02*(seed-2)
    s.E((0,.07,.235),(.165,.24,.185),.05); s.E((0,-.08,.27),(.158,.17,.17),.06); s.two(lambda q:s.E((q*.125,.17,.12),(.080,.125,.115),.02)); s.two(lambda q:s.E((q*.145,.13,.045),(.055,.150,.045),.015))
    s.two(lambda q:s.L((q*.105,-.13,.20),(q*.112,-.175,.05),.062,.056,.025))
    for q in(-1,1):
        for t in(-1,0,1): s.E((q*.112+t*.034,-.232,.032),(.020,.040,.032),.006); s.E((q*.145+t*.026,.0,.030),(.016,.036,.028),.006)
    hx=(seed-2)*.02; hz=.375+tz
    s.E((hx,-.17,hz),(.128,.130,.122),.03); s.E((hx,-.262,hz-.035),(.092,.070,.066),.02); s.E((hx,-.250,hz-.085),(.075,.060,.032),.012)
    s.two(lambda q:s.E((hx+q*.047,-.312,hz-.025),(.044,.030,.036),.010)); s.E((hx,-.332,hz+.004),(.030,.022,.020),.008)
    s.two(lambda q:s.E((hx+q*.056,-.272,hz+.055),(.048,.032,.020),.008,(1,q*.35))); s.two(lambda q:s.E((hx+q*.054,-.283,hz+.026),(.020,.016,.017),.003))
    s.two(lambda q:s.E((hx+q*.122,-.150,hz+.030),(.022,.048,.046),.010))
    s.cut(s.cap((hx-.066,-.325,hz-.062),(hx,-.345,hz-.052),.007),.006); s.cut(s.cap((hx+.066,-.325,hz-.062),(hx,-.345,hz-.052),.007),.006)
    for a in np.linspace(-2.3,2.3,15):   # mane curls round the back of the head
        for v,R in((.075,.024),(.025,.026),(-.028,.027),(-.082,.027)):
            x,y=hx+np.sin(a)*.140,-.115+np.cos(a)*.105
            if y>-.20: s.E((x-np.sin(a)*.010,y-np.cos(a)*.010,hz+v),(R,R,R),.013)
    for q in(-1,1):   # combed fur along the flanks
        for k in range(9):
            y0=-.02+k*.034; P=[(q*.030,y0,.46-.012*k),(q*.115,y0+.018,.385-.010*k),(q*.172,y0+.030,.27),(q*.180,y0+.026,.19)]
            for a,b in zip(P[:-1],P[1:]): s.cut(s.cap(a,b,.0075),.007)
    s.curl((0,.285,.25),.065,0,.010,.36,1.5); s.u(s.box((0,-.02,.0),(.20,.27,.022),.02),.012); s.mesh(name,.003,seed)
def guardian():
    s=S((-.46,-.62,-.01),(.46,.44,.98),.0165)
    s.E((0,.12,.34),(.33,.34,.30),.08); s.E((0,-.10,.40),(.29,.27,.26),.08); head(s,(0,-.20,.62),.255,True,k=.04)
    s.two(lambda q:s.L((q*.22,-.22,.36),(q*.235,-.40,.10),.105,.09,.04)); s.two(lambda q:s.E((q*.235,-.47,.075),(.125,.12,.085),.03))
    for q in(-1,1):
        for t in(-1,0,1): s.E((q*.235+t*.072,-.565,.055),(.036,.05,.055),.012)
    s.two(lambda q:s.E((q*.31,.16,.18),(.12,.24,.19),.03)); s.u(s.box((0,-.08,.02),(.43,.50,.045),.02),.02); s.mesh('guardian',.006,2)
def lying():
    s=S((-.25,-1.45,-.02),(.25,1.35,.62),.022)
    s.E((0,.2,.24),(.185,1.02,.20),.05); s.E((0,.85,.27),(.20,.36,.22),.06); s.E((0,-.62,.27),(.19,.42,.22),.06); head(s,(0,-1.06,.33),.19,True,k=.03)
    s.two(lambda q:s.L((q*.17,-.72,.12),(q*.17,-1.20,.06),.075,.06,.03)); s.two(lambda q:s.E((q*.17,-1.27,.05),(.07,.09,.05),.02)); s.two(lambda q:s.E((q*.18,.86,.13),(.075,.30,.14),.03))
    for y in np.linspace(-.6,1.1,18): s.E((0,y,.445+.03*np.cos(y*3)),(.035,.035,.045),.012)
    s.u(s.box((0,0,.0),(.21,1.3,.045),.02),.02); s.mesh('lying',.006,3)
def corner_beast():
    s=S((-.34,-.92,-.02),(.34,.55,.66),.0165); s.E((0,.0,.24),(.24,.48,.24),.06); head(s,(0,-.50,.34),.21,True,k=.03)
    s.two(lambda q:s.L((q*.2,-.35,.16),(q*.21,-.62,.06),.085,.07,.03)); s.two(lambda q:s.E((q*.21,-.68,.055),(.085,.10,.055),.02)); s.u(s.box((0,-.1,.0),(.3,.62,.05),.02),.02); s.mesh('cbeast',.006,4)
def figure(name,seed,hat):
    s=S((-.13,-.17,-.01),(.13,.15,.44),.0085); r=np.random.default_rng(seed)
    s.E((0,.02,.14),(.075,.075,.13),.02); s.E((0,-.01,.27),(.048,.05,.055),.012); s.E((0,-.055,.26),(.026,.03,.022),.01); s.two(lambda q:s.L((q*.055,0,.20),(q*.06,-.085,.12),.024,.02,.012)); s.two(lambda q:s.L((q*.05,-.02,.07),(q*.07,-.11,.09),.036,.03,.015)); s.two(lambda q:s.L((q*.07,-.11,.09),(q*.065,-.12,.02),.028,.026,.012))
    if hat==0: s.E((0,.0,.32),(.075,.075,.018),.008); s.E((0,0,.35),(.035,.035,.04),.01)
    if hat==1: s.two(lambda q:s.L((q*.03,.0,.31),(q*.05,.01,.365),.018,.01,.008))
    if hat==2: s.L((0,.0,.31),(0,.05,.38),.022,.01,.01)
    s.L((0,.09,.05),(0,.12,.20),.022,.012,.012); s.E((0,0,.0),(.09,.11,.022),.01); s.mesh(name,.003,seed)
def yongdu():
    s=S((-.2,-.44,-.02),(.2,.36,.72),.012); s.E((0,.06,.20),(.13,.24,.20),.05); head(s,(0,-.12,.38),.15,False,True,k=.02); s.L((0,-.22,.33),(0,-.36,.42),.07,.045,.03)
    for i,a in enumerate(np.linspace(.1,1.5,5)): s.L((0,.0,.36),(0,.0+.32*np.cos(a),.36+.32*np.sin(a)),.055,.018,.015)
    s.two(lambda q:s.curl((q*.12,.05,.26),.08,0)); s.mesh('yongdu',.004,5)
def tosu():
    s=S((-.2,-.62,-.24),(.2,.2,.24),.012); s.u(s.box((0,.0,0),(.15,.16,.15),.05),.03); s.E((0,-.22,.0),(.145,.22,.14),.03); s.E((0,-.44,.05),(.10,.12,.075),.03); s.E((0,-.40,-.075),(.09,.12,.035),.015); s.two(lambda q:s.E((q*.09,-.27,.11),(.045,.05,.04),.01)); s.two(lambda q:s.curl((q*.14,-.08,.02),.07,0)); s.d[...,0]=9; s.mesh('tosu',.004,6)
def chwidu():
    """ridge-end dragon: slab in the xz plane, mouth toward -x biting the ridge."""
    s=S((-.78,-.27,-.02),(.62,.27,1.72),.0165)
    s.u(s.box((.10,0,.55),(.40,.15,.55),.06),.05); s.u(s.box((.06,0,1.28),(.33,.13,.30),.08),.06); s.E((-.28,0,.70),(.30,.17,.24),.05); s.E((-.55,0,.80),(.17,.13,.11),.04); s.E((-.46,0,.44),(.22,.13,.085),.03)
    s.cut(s.ell((-.56,0,.60),(.25,.3,.075)),.02)
    for q in(-1,1):
        s.E((-.34,q*.15,.90),(.075,.045,.065),.012); s.L((-.48,q*.13,.98),(-.18,q*.15,1.03),.04,.03,.015); s.curl((.10,q*.155,1.30),.20,1,.014,.36,1.7,1,.6); s.curl((.18,q*.165,.62),.19,1,.014,.36,1.5,-1,1.); s.curl((-.10,q*.17,.32),.13,1,.014,.36,1.3,1,2.)
        for i in range(5): s.L((.0+i*.07,q*.15,1.0-i*.02),(.12+i*.07,q*.16,.86-i*.03),.028,.018,.01)
        for i in range(4): s.L((-.62+i*.09,q*.07,.53),(-.62+i*.09,q*.07,.60),.02,.012,.006)
    s.L((.0,0,1.55),(-.20,0,1.62),.10,.05,.04); s.L((.28,0,1.50),(.36,0,1.66),.05,.03,.02); s.mesh('chwidu',.005,7)
def baluster():
    """lotus-leaf baluster measured off photos 24/25: anvil-shaped leaf cap, beaded barrel, spreading leaf base. relief is carved into the front and back."""
    import skia,cv2; from kit import bez,cat; from tex import poly,petal
    h=.0066; s=S((-.43,-.21,-.01),(.43,.21,.635),h); nx,ny,nz=s.d.shape; Hh=.62
    half=cat([(0,.62),(.27,.62)],bez((.27,.62),(.31,.60),(.35,.605),(.385,.555)),bez((.385,.555),(.41,.50),(.37,.455),(.31,.455)),bez((.31,.455),(.23,.46),(.185,.44),(.172,.395)),bez((.172,.395),(.195,.34),(.195,.29),(.172,.235)),bez((.172,.235),(.19,.19),(.25,.175),(.31,.165)),bez((.31,.165),(.40,.15),(.42,.06),(.375,.01)),[(.30,.0),(0,0)])
    Pp=np.r_[half,(half*[-1,1])[::-1]]; sc=4; W2,H2=nx*sc,nz*sc; img=np.zeros((H2,W2),np.uint8); px=lambda P:np.c_[(P[:,0]-s.lo[0])/h*sc,(P[:,1]-s.lo[2])/h*sc]
    cv2.fillPoly(img,[px(Pp).round().astype(np.int32)],255); di=cv2.distanceTransform(img,cv2.DIST_L2,5)-cv2.distanceTransform(255-img,cv2.DIST_L2,5); d2=-cv2.resize(di,(nx,nz),interpolation=cv2.INTER_AREA).T*h/sc     # (nx,nz) signed, inside negative
    sf=skia.Surface(W2,H2); c=sf.getCanvas(); c.clear(skia.ColorBLACK); c.scale(sc/h,sc/h); c.translate(-s.lo[0],-s.lo[2])
    def st(P,w,g=255): c.drawPath(poly(P,False),skia.Paint(Color=skia.Color(g,g,g),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap))
    def fl(P,g): c.drawPath(poly(P),skia.Paint(Color=skia.Color(g,g,g),AntiAlias=True))
    for top in(1,0):
        z=(lambda v:.62-v) if top else (lambda v:v*1.02)
        for q in(-1,1):
            for k in range(6): a=.030+.026*k; st(bez((q*(.03+.022*k),z(.205)),(q*(.05+.03*k),z(.15)),(q*(.10+.03*k),z(.09-.004*k)),(q*(.17+.032*k),z(.045+.006*k)),n=18),.0105,170)
            st(bez((q*.20,z(.055)),(q*.27,z(.035)),(q*.34,z(.05)),(q*.355,z(.10)),n=18),.013); st(bez((q*.355,z(.10)),(q*.34,z(.145)),(q*.27,z(.14)),(q*.265,z(.10)),n=16),.012); st(bez((q*.265,z(.10)),(q*.28,z(.075)),(q*.315,z(.08)),(q*.315,z(.105)),n=12),.012)
        lobe=[(-.150,z(.004))]+[p for a,b in zip([(-.150,.004),(-.140,.055),(-.095,.095),(-.040,.125)],[(-.140,.055),(-.095,.095),(-.040,.125),(.0,.155)]) for p in [(x,z(v)) for x,v in bez(a,((a[0]+b[0])/2-.022,(a[1]+b[1])/2+.024),b,n=8)]]; lobe=lobe+[(-x,y) for x,y in lobe[::-1]]
        fl(lobe,70); fl([(x*.99,y) for x,y in lobe],215); 
        for q in(-1,0,1): st(bez((q*.012,z(.02)),(q*.05,z(.06)),(q*.066,z(.09)),n=10) if q else [(0,z(.02)),(0,z(.125))],.009,110)
    for k in range(-4,5): x=k*.040; fl([(x-.017,.345),(x-.018,.31),(x,.278),(x+.018,.31),(x+.017,.345)],200)
    rel=cv2.GaussianBlur(sf.makeImageSnapshot().toarray()[...,0],(0,0),2.2).astype(float)/255; rel=cv2.resize(rel,(nx,nz),interpolation=cv2.INTER_AREA).T
    zz=s.P[0,0,:,2]; D=np.interp(zz,[0,.06,.16,.22,.31,.40,.46,.56,.62],[.165,.175,.15,.128,.150,.128,.150,.175,.160]); ay=np.abs(s.P[...,1])-D[None,None,:]; r=.055; a=np.repeat(d2[:,None,:],ny,1)+r; b=ay+r; s.d=(np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-r).astype(np.float32)
    fw=np.clip((np.abs(s.P[...,1])-.07)/.05,0,1); s.d-=(rel[:,None,:]*.013*fw).astype(np.float32)
    for i in range(22):
        a=i/22*2*np.pi; m=(abs(np.cos(a))**3+abs(np.sin(a))**3)**(-1/3)
        for zq in(.400,.222): s.E((np.cos(a)*m*.170,np.sin(a)*m*.128,zq),(.0215,.0215,.0185),.004)
    s.d[...,-1]=9; s.mesh('baluster',.002,8)
if __name__=='__main__':
    baluster()
    for i in range(3): seated(f'seat{i}',seed=i+1,lift=.0+.02*i)
    guardian(); lying(); corner_beast(); [figure(f'jap{i}',i+1,i%4) for i in range(4)]; yongdu(); tosu(); chwidu()
