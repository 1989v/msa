"""설악산 소공원: 나무 아치다리, 권금성 케이블카 정거장과 줄과 객차, 반달가슴곰상, 산문 현판"""
import numpy as np, functools
import hanok as H
from kit import *
from parts import I
from garden import tube
from masonry import pt
A_=lambda v:np.asarray(v,float)
def both(make):
    O=[]
    for f in(False,True): S=H.Scene(); make(S,S.g('b'),f); O.append(S)
    return O
def bar(g,a,b,w,mat,h=None,rnd=.5):
    """square beam from a to b"""
    a,b=A_(a),A_(b); d=b-a; L=np.linalg.norm(d); rz=np.arctan2(d[1],d[0]); ry=-np.arctan2(d[2],np.hypot(d[0],d[1])); q=M(); box(q,(0,0,0),(L,w,h or w),0,I[mat],rnd); g.merge(q,T(tuple((a+b)/2),rz=rz)@T((0,0,0),ry=ry))
# ------------------------------------------------------------------ timber arch bridge
def woodarch(l=31.,w=3.4,rise=1.25,drop=0.,deep=1.5):
    """footbridge on two glued timber arches clad in upright boards, with a railing of squared posts; along y. drop: how much lower the far end lies"""
    def make(S,g,fine):
        n=25 if fine else 11; Y=np.linspace(-l/2,l/2,n); z=lambda y:rise*(1-(2*np.asarray(y)/l)**2)-drop*(np.asarray(y)/l+.5); P=np.c_[Y*0,Y,z(Y)]; r=np.random.default_rng(3)
        grid(g,np.stack([P+[-w/2,0,0],P+[w/2,0,0]],0),I['brownpanel'],uv=np.stack([np.c_[Y*0,Y],np.c_[Y*0+w,Y]],0),smooth=True); grid(g,np.stack([P+[-w/2,0,-.72],P+[w/2,0,-.72]],0),I['ironbrown'],smooth=True,flip=True)
        m=max(8,int(l/(.24 if fine else 1.6)))
        for s in(-1,1):
            e=np.linspace(-l/2,l/2,m+1)
            for i,(a,b) in enumerate(zip(e[:-1],e[1:])): c=(a+b)/2; box(g,(s*(w/2+.03),c,z(c)-.40),(.07,(b-a)*(.93 if fine else 1.),.80),0,I['redwood'],rnd=float(r.uniform(.2,.9)))
            sweep(g,[(-.09,-.06),(.09,-.06),(.09,.06),(-.09,.06)],P+[s*(w/2+.02),0,.05],I['brownpanel'])
            k=int(round(l/2.05)); y=np.linspace(-l/2+.12,l/2-.12,k+1)
            for q in y:
                box(g,(s*w/2,q,z(q)+.62),(.15,.15,1.25),0,I['ironbrown'],.5)
                if fine: box(g,(s*w/2,q,z(q)+1.28),(.21,.21,.07),0,I['ironbrown'],.6); lathe(g,[(.0,1.32),(.09,1.33),(.10,1.40),(.0,1.49)][::-1],8,I['ironbrown'],c=(s*w/2,q,float(z(q))))
            for h,t in((1.07,.10),(.80,.06),(.24,.07)): sweep(g,[(-t/2,-t/2),(t/2,-t/2),(t/2,t/2),(-t/2,t/2)],P+[s*w/2,0,h],I['ironbrown'])
            if fine:
                for a,b in zip(y[:-1],y[1:]): [box(g,(s*w/2,q,z(q)+.52),(.045,.06,.54),0,I['ironbrown'],.45) for q in np.linspace(a,b,7)[1:-1]]
        for s in(-1,1):   # dry-laid abutments the arch springs from
            y=s*(l/2+.9); z0=float(z(s*l/2)); box(g,(0,y,z0-deep/2-.06),(w+1.6,2.4,deep),0,I['fieldstone'],.5); [box(g,(x*(w/2+.28),s*(l/2+.35),z0+.62),(.55,.55,1.5),0,I['fieldstone'],.6) for x in(-1,1)]
    F,N=both(make); return F,N,[pt('archdeck',w/2+.1,0,rise-.4,(1,0,0))]
def footspan(l=58.,w=4.2,drop=0.,deep=5.,bays=3):
    """plain concrete footbridge on wall piers with a white pipe railing; along y"""
    def make(S,g,fine):
        t=np.arctan2(-drop,l); z=lambda y:-drop*(y/l+.5); Lr=lambda x,y,h,a,b,c,m,v=.5: box(g,(x,y,z(y)+h),(a,b,c),0,I[m],v)
        n=max(2,int(l/6)); Q=lambda x,h,a,b,m: sweep(g,[(-a/2,-b/2),(a/2,-b/2),(a/2,b/2),(-a/2,b/2)],[(x,y,z(y)+h) for y in np.linspace(-l/2,l/2,n+1)],I[m])
        Q(0,-.16,w,.32,'concrete'); [Q(s*w*.27,-.75,.62,.90,'concrete') for s in(-1,1)]; [Q(s*(w/2-.11),.10,.26,.24,'concrete') for s in(-1,1)]
        for s in(-1,1):   # ends of the deck
            y=s*l/2; Lr(0,y,-.16,w,.04,.32,'concrete')
        for y in np.linspace(-l/2,l/2,bays+1): end=abs(abs(y)-l/2)<.1; box(g,(0,y,z(y)-1.15-deep/2),(w+(.5 if end else -.5),1.5 if end else .75,deep),0,I['concrete'],.4); box(g,(0,y,z(y)-1.12),(w+.1,1.1,.22),0,I['concrete'],.6)
        m=int(round(l/(2. if fine else 4.))); Y=np.linspace(-l/2+.1,l/2-.1,m+1)
        for s in(-1,1):
            for y in Y: Lr(s*(w/2-.11),y,.72,.10,.10,1.06,'cleanwhite')
            for h,q in((1.24,.09),(.86,.055),(.54,.055)): sweep(g,[(-q/2,-q/2),(q/2,-q/2),(q/2,q/2),(-q/2,q/2)],[(s*(w/2-.11),y,z(y)+h) for y in(Y[0],Y[-1])],I['cleanwhite'])
    F,N=both(make); return F,N,[]
# ------------------------------------------------------------------ cable car
def cabin(g,T_,lod):
    """one cabin under its carriage: origin where it hangs on the cable"""
    m=M(); L,W,Hh=5.2,2.9,2.35; top=-4.05
    P=lambda l,w,z:[(-l/2+.45,-w/2,z),(l/2-.45,-w/2,z),(l/2,-w/2+.45,z),(l/2,w/2-.45,z),(l/2-.45,w/2,z),(-l/2+.45,w/2,z),(-l/2,w/2-.45,z),(-l/2,-w/2+.45,z)]
    R=[(L-.55,W-.5,top,'white'),(L-.5,W-.45,top-.16,'duskglass'),(L+.10,W+.10,top-1.25,'white'),(L+.22,W+.22,top-1.52,'white'),(L-.2,W-.2,top-Hh,'tanstone')]
    for (a,b,z,_),(c,d,y,mt) in zip(R[:-1],R[1:]):
        mt_={-.16:'white'}.get(round(y-top,2),mt); p,q=P(a,b,z),P(c,d,y); mt_='duskglass' if abs(y-(top-1.25))<1e-6 else 'white' if y>top-1.6 else 'tansett'; grid(m,A_([[*q,q[0]],[*p,p[0]]]),I[mt_],smooth=False)
    m.add(A_(P(L-.55,W-.5,top)),[list(range(8))],None,I['white'],.5); m.add(A_(P(L-.2,W-.2,top-Hh)),[list(range(8))[::-1]],None,I['steel'],.5)
    if lod:
        for k in range(8): a,b=A_(P(L-.5,W-.45,top-.16)[k]),A_(P(L+.10,W+.10,top-1.25)[k]); bar(m,a,b,.10,'white')
        for x in(-1.3,0,1.3):
            for s in(-1,1): bar(m,(x,s*(W-.45)/2,top-.16),(x,s*(W+.10)/2,top-1.25),.07,'white')
        box(m,(0,0,top-Hh-.06),(L-1,W-1,.14),0,I['steel'])
    bar(m,(0,0,-.1),(0,.28,top+.05),.24,'white',.20); box(m,(0,0,.12),(3.4,.16,.20),0,I['steel']); [lathe(m,[(0,-.05),(.17,-.05),(.17,.05),(0,.05)],8 if lod else 5,I['blackmetal'],c=(x,0,.0)) for x in np.linspace(-1.5,1.5,8 if lod else 4)]
    g.merge(m,T_)
def span(a,b,sag,n):
    t=np.linspace(0,1,n)[:,None]; return A_(a)+(A_(b)-A_(a))*t-np.c_[np.zeros((n,2)),4*sag*t[:,0]*(1-t[:,0])]
def ropeline(a=(0.,0.,0.),b=(-206.,-1023.,478.),gap=8.,sag=26.,at=(.30,.70)):
    """two pairs of track ropes from station to station, hauling ropes under them, one cabin on either side. World axes, origin at the lower wheel"""
    a,b=A_(a),A_(b); d=(b-a)[:2]/np.hypot(*(b-a)[:2]); n=np.array([-d[1],d[0],0])
    def make(S,g,fine):
        k=40 if fine else 22; rz=np.arctan2(d[1],d[0])
        for s,w in zip((-1,1),at):
            for o in(-.35,.35): tube(g,span(a+n*(s*gap/2+o),b+n*(s*gap/2+o),sag,k),.045 if fine else .07,'blackmetal',4 if fine else 3)
            tube(g,span(a+n*(s*gap/2)-[0,0,.9],b+n*(s*gap/2)-[0,0,.9],sag*1.12,k),.025 if fine else .045,'blackmetal',3)
            p=span(a,b,sag,401)[int(w*400)]+n*s*gap/2; cabin(g,T(tuple(p),rz=rz),fine)
    F,N=both(make); p=span(a,b,sag,401)[int(at[0]*400)]-n*gap/2; return F,N,[pt('ropecabin',*(p+[0,0,-4.8]),(1,0,0))]
def station():
    """lower station: a hall of green glass and timber slats on the north side and a wide white canopy on steel struts that opens to the south, where the cars swing in. Front -y"""
    def make(S,g,fine):
        r=np.random.default_rng(2); W,D=25.,13.; y0=1.5; h=9.2
        box(g,(0,y0+D/2,h/2-.3),(W,D,h+.6),0,I['edgewhite'],.5); box(g,(0,y0+D/2,h+.10),(W+.4,D+.4,.35),0,I['concrete'])
        for x,w_,d_ in((-7,5,4),(1,7,5),(8.5,4,3.6)): box(g,(x,y0+D*.62,h+1.1),(w_,d_,1.8),0,I['steel'],.5)
        # glass front with its frame
        box(g,(0,y0-.06,4.1),(W-1.2,.10,6.2),0,I['mintglass'],.5); k=int(W/1.55)
        for i in range(k+1): box(g,(-W/2+.6+i*(W-1.2)/k,y0-.14,4.1),(.09,.12,6.2),0,I['white'],.5)
        for z in(1.05,2.6,4.15,5.7,7.2): box(g,(0,y0-.14,z),(W-1.2,.12,.09),0,I['white'],.5)
        for s in(-1,1):
            for j in range(3 if fine else 2): box(g,(s*(W/2+.03),y0+2.2+j*(4. if fine else 7),4.6),(.08,2.3,2.0),0,I['mintglass'],.5)
        # slats of red cedar above the glass
        m=60 if fine else 16
        for i in range(m): box(g,(-W/2+(i+.5)*W/m,y0-.42,8.5),(W/m*(.45 if fine else .96),.10,2.5),.10,I['redwood'],rnd=float(r.uniform(.3,.8)))
        # canopy: a slab that climbs outwards, ribs under it
        C=lambda x,y:(x,y,11.1+(-y-0)*.155); P=A_([[C(x,y) for x in(-9.5,9.5)] for y in(4.5,-16.5)]); grid(g,P,I['white'],smooth=False,flip=True); grid(g,P-[0,0,.42],I['tansett'],smooth=False); [grid(g,np.stack([e,e-[0,0,.42]]),I['white'],smooth=False) for e in(P[1],P[0][::-1],P[:,0],P[::-1,1])]
        for x in np.linspace(-9,9,7 if fine else 4): bar(g,C(x,4.3),C(x,-16.3),.18,'ironbrown',.34); 
        for y in np.linspace(3.,-16,8 if fine else 4): a,b=A_(C(-9.3,y))-[0,0,.55],A_(C(9.3,y))-[0,0,.55]; bar(g,a,b,.16,'ironbrown',.26)
        for x in(-8.4,8.4):
            for y,t in((-5.,-14.),(-5.,-8.),(1.,-1.)): bar(g,(x,y*.35+.6,2.6),A_(C(x,t))-[0,0,.7],.34,'steel')
            bar(g,(x,-1.2,-.5),(x,-1.2,11.),.42,'steel')
        # landing stage for the cars
        box(g,(0,-3.1,2.35),(21.,8.8,.35),0,I['concrete'],.5); [box(g,(x,y,.9),(.5,.5,2.9),0,I['concrete'],.5) for x in(-9.6,-3.2,3.2,9.6) for y in(-6.6,-1.)]
        for z in(.55,1.05): [bar(g,(x0,-7.4,2.5+z),(x1,-7.4,2.5+z),.06,'white') for x0,x1 in((-10.4,-6.6),(-1.6,1.6),(6.6,10.4))]
        if fine: [box(g,(x,-7.4,3.05),(.06,.06,1.1),0,I['white']) for x in(*np.linspace(-10.4,-6.6,5),*np.linspace(-1.6,1.6,4),*np.linspace(6.6,10.4,5))]
        for s in(-1,1): lathe(g,[(0,9.2),(1.9,9.2),(2.0,9.35),(1.9,9.5),(0,9.5)],20 if fine else 10,I['steel'],c=(s*4,-1.5,0))
        for i in range(12 if fine else 5): n_=12 if fine else 5; box(g,(-11.9,-7+i*7./n_,2.45*(1-(i+.5)/n_)*1.),(2.,7./n_,.16+.0*i),0,I['concrete'],.5)
        if fine:
            from seomun import word
            word(g,T((0,y0-.52,10.15)),'설악케이블카',0,-.55,1.1,'deepgreen' if 'deepgreen' in I else 'navy',t=.16,deep=.05)
    F,N=both(make); return F,N,[pt('ropestage',0,-7.4,2.5)]
# ------------------------------------------------------------------ bear
@functools.lru_cache(None)
def bearclay():
    from bigbuddha import Clay
    c=Clay((-1.1,-1.2,-.05),(1.1,1.15,2.75),.022)
    c.E((0,.16,.98),(.52,.50,.80),.12,rx=-.16).E((0,.34,.52),(.60,.58,.50),.14)                       # trunk, haunches
    c.E((0,-.02,1.52),(.44,.38,.42),.14).L((0,-.10,1.78),(0,-.20,2.06),.33,.27,.12)                    # shoulders, neck
    c.E((0,-.28,2.20),(.30,.31,.27),.06).L((0,-.50,2.12),(0,-.72,2.06),.17,.125,.07).E((0,-.80,2.10),(.065,.05,.05),.03)   # head, muzzle, nose
    for s in(-1,1): c.E((s*.245,-.17,2.43),(.115,.06,.115),.03).cutE((s*.245,-.235,2.43),(.07,.05,.07),.02); c.cutE((s*.115,-.555,2.235),(.028,.03,.024),.015)
    for s in(-1,1): c.E((s*.43,.12,.40),(.24,.46,.36),.10).L((s*.47,-.20,.16),(s*.50,-.62,.10),.17,.13,.07)                       # thigh, hind foot
    c.L((-.36,-.12,1.44),(-.42,-.36,.86),.20,.155,.09).L((-.42,-.36,.86),(-.38,-.46,.22),.155,.12,.06).E((-.38,-.54,.13),(.15,.21,.11),.05)   # standing fore leg
    c.L((.36,-.12,1.46),(.40,-.46,1.08),.20,.15,.09).L((.40,-.46,1.08),(.34,-.70,.80),.145,.115,.06).E((.33,-.78,.74),(.13,.17,.10),.05)       # raised fore leg
    for k,(x,y,z) in enumerate([(-.38,-.72,.09),(.33,-.93,.70),(-.50,-.74,.07),(.50,-.74,.07)]): [c.L((x+d,y+.03,z+.02),(x+d*1.1,y-.05,z-.03),.022,.010,.015) for d in(-.08,-.027,.027,.08)]
    for p,q in(((-.24,-.33,1.80),(0,-.415,1.56)),((.24,-.33,1.80),(0,-.415,1.56))): c.L(p,q,.05,.045,.03)                                       # the half moon on its chest
    return c
def bear():
    """the half-moon bear of the park on a granite block with the park's name. Front -y"""
    def make(S,g,fine):
        import fast_simplification, works
        c=bearclay(); q=c.mesh(14000 if fine else 1500); V,F=q[0],q[1]; V=A_(V)+c.lo; m=M(); ch=(np.abs(V[:,0])<.34)&(V[:,1]<-.25)&(V[:,2]>1.5)&(V[:,2]<1.86); m.add(V,F.tolist(),None,I['blackmetal'],.45,True); g.merge(m,T((0,.05,2.12),s=(1.08,1.08,1.08)))
        r=np.random.default_rng(5); n,k=(22,9) if fine else (12,5); t=np.linspace(0,2*np.pi,n+1); z=np.linspace(0,1,k); R=np.stack([(1+.10*np.sin(t*3+j)+.07*np.sin(t*7+2*j))*(1.0-.22*z[j]**2) for j in range(k)]); R[:,-1]=R[:,0]; P=np.stack([np.cos(t)[None]*R*.98,np.sin(t)[None]*R*.98,np.broadcast_to(1.60+z[:,None]*.60,R.shape)],2); grid(g,P,I['slabdark'] if 'slabdark' in I else I['stone'],smooth=False); g.add(P[-1,:-1],[list(range(n))],None,I['stone'],.3)
        box(g,(0,0,.80),(2.5,2.1,1.55),0,I['palegranite'] if 'palegranite' in I else I['stone'],.5); box(g,(0,0,1.60),(2.66,2.26,.14),0,I['stone'],.6); box(g,(0,0,.06),(3.0,2.6,.22),0,I['stone'],.4)
        if fine:
            from seomun import word
            word(g,T((0,-1.055,0)),'설악산국립공원',0,.86,.27,'blackmetal',t=.13,deep=.012)
    F,N=both(make); return F,N,[pt('moonbear',0,-.35,3.9)]
def gateboard(w=5.3,h=.78,text='曹溪禪風始源道場雪嶽山門'):
    """name board of the gate, gold on black, read from the right"""
    def make(S,g,fine):
        from chinatown import board_ink
        box(g,(0,0,0),(w,.08,h),0,I['blackmetal'],.4)
        for s in(-1,1): box(g,(0,-.03,s*(h/2+.05)),(w+.24,.14,.13),0,I['dancheong'] if 'dancheong' in I else I['reddk'],.5); box(g,(s*(w/2+.06),-.03,0),(.13,.14,h+.2),0,I['dancheong'] if 'dancheong' in I else I['reddk'],.5)
        if fine: board_ink(g,T((0,-.046,0)),text[::-1],h*.50,(w-.7)/len(text),'goldleaf')
    F,N=both(make); return F,N,[]
MAKE=dict(sorakarch=woodarch,sorakspan=footspan,sorakline=ropeline,sorakstation=station,sorakbear=bear,sorakboard=gateboard)
