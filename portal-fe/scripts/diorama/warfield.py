"""What stands in the grounds of the War Memorial of Korea: the tower of the Korean War with its bronze soldiers, the two brothers on their granite mound,
patrol boat 357 over the pond, and the aircraft, tanks and guns of the open-air display.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres; z=0 is the ground."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump
from steam import tube
from square import deck
from tilemuseum import side,sheet
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
def both(make,parts=()): return lambda **k:(make(True,**k),make(False,**k),list(parts))
# ---------------------------------------------------------------- bronze soldiers
def trooper(s,hip,chest,head,feet,knees,hands,elbows,look=(0,-1.,0),helmet=True,pack=True,k=.03,leg=1.24,arm=1.14):
    """soldier of natural size in a distance field. Points are given in metres; left comes before right"""
    V=lambda p:np.asarray(p,float); hip,chest,head=V(hip),V(chest),V(head); up=chest-hip; up/=np.linalg.norm(up); rt=np.cross(V(look),[0,0,1.]); rt/=np.linalg.norm(rt); fw=np.cross([0,0,1.],rt)*1.; fw=V(look)/np.linalg.norm(look)
    s.L(hip,chest,.150,.175,.05); s.E(chest+up*.02,(.205,.165,.19),.05); s.E(hip+up*.02,(.185,.16,.13),.05); s.L(hip-rt*.15+up*.09,hip+rt*.15+up*.09,.062,.062,.01)
    if pack:
        hem=hip-up*.07; s.E(hem,(.222,.196,.085),.02); s.L(hip-rt*.16+up*.085,hip+rt*.16+up*.085,.100,.100,.01); s.L(chest+up*.155+fw*.02,chest+up*.205+fw*.035,.092,.082,.012)
        for q in(-1,1):
            s.u(s.box(chest+rt*q*.095+fw*.150+up*.015,(.055,.030,.062),.014),.008); s.u(s.box(hip+rt*q*.105+fw*.165+up*.075,(.044,.030,.050),.012),.006); s.L(chest+rt*q*.10+up*.17+fw*.05,hip+rt*q*.12+up*.11+fw*.145,.021,.019,.006); s.L(chest+rt*q*.10+up*.17-fw*.03,chest+rt*q*.10-fw*.20,.021,.021,.006)
        s.L(chest-fw*.20+up*.185-rt*.15,chest-fw*.20+up*.185+rt*.15,.058,.058,.01); s.u(s.box(hip-rt*.21-fw*.02+up*.02,(.045,.07,.07),.02),.008)
    for i,q in enumerate((-1,1)):
        sh=chest+rt*q*.205+up*.13; e,h_=V(elbows[i]),V(hands[i]); s.E(sh,(.088,.088,.085),.04); s.L(sh,e,.080*arm,.070*arm,k); s.L(e,e+(h_-e)*.80,.070*arm,.056*arm,k); s.L(e,h_,.050,.042,.01); s.E(h_,(.050,.056,.056),.015); s.L(e+(h_-e)*.74,e+(h_-e)*.84,.060*arm,.062*arm,.006)
        hp=hip+rt*q*.10-up*.03; kn,ft=V(knees[i]),V(feet[i]); s.L(hp,kn,.118*leg,.082*leg,k); s.E(kn,(.085*leg,.085*leg,.09*leg),.03); s.L(kn,ft+[0,0,.10],.084*leg,.060*leg,k); d=ft-kn; d=np.array([look[0],look[1],0.]); d/=np.linalg.norm(d); s.L(ft+[0,0,.06]-d*.05,ft+[0,0,.045]+d*.17,.060,.048,.02); an=ft+[0,0,.10]; s.L(an+(kn-an)*.20,an+(kn-an)*.42,.076*leg,.086*leg,.012)
    s.L(chest+up*.17,head-[0,0,.07],.064,.058,.02); s.E(head,(.080,.098,.118),.02); f=head+fw*.085; s.E(f+[0,0,-.01],(.018,.022,.026),.012); s.E(f+[0,0,-.07]-fw*.012,(.045,.036,.032),.02)
    if helmet: s.E(head+[0,0,.050],(.128,.142,.108),.006); s.E(head+[0,0,.022]+fw*.02,(.150,.172,.020),.006); [s.L(head+rt*q*.088+[0,0,.02],head-[0,0,.105]+fw*.05,.011,.011,.004) for q in(-1,1)]
    if pack: b=chest-fw*.20-up*.02; s.u(s.box(b,(.13,.13,.17),.05),.02); s.E(hip+rt*.20-fw*.05,(.06,.06,.085),.015); s.L(chest+rt*.16+up*.16+fw*.10,hip-rt*.12+up*.12+fw*.13,.020,.020,.008)
def rifle(s,a,b):
    a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); s.L(a,a+d*.28,.042,.026,.01); s.L(a+d*.25,a+d*.72,.030,.024,.01); s.L(a+d*.70,b,.013,.011,.005); s.L(a+d*.42-np.array([0,0,.02]),a+d*.44-np.array([0,0,.13]),.020,.016,.005)
POSES=dict(
 rush=dict(hip=(0,.06,.86),chest=(0,-.18,1.27),head=(0,-.34,1.60),feet=((-.14,-.62,0),(.16,.72,.06)),knees=((-.14,-.44,.58),(.16,.24,.44)),hands=((-.10,-.58,1.14),(.20,-.28,1.02)),elbows=((-.34,-.34,1.12),(.38,-.02,1.10)),gun=((.24,-.08,.98),(-.22,-.98,1.28))),
 kneel=dict(hip=(0,.10,.56),chest=(0,-.06,1.00),head=(.0,-.18,1.34),feet=((-.14,-.40,0),(.16,.56,.06)),knees=((-.15,-.42,.50),(.16,.08,.08)),hands=((-.06,-.52,1.20),(.10,-.20,1.14)),elbows=((-.24,-.38,.94),(.34,-.06,.98)),gun=((.12,-.06,1.16),(-.08,-1.05,1.28))),
 lead=dict(hip=(0,.02,.92),chest=(0,-.08,1.38),head=(.0,-.13,1.72),feet=((-.20,-.44,0),(.18,.46,.02)),knees=((-.18,-.34,.54),(.18,.16,.48)),hands=((-.52,-.52,1.98),(.34,-.06,.98)),elbows=((-.40,-.24,1.66),(.40,.06,1.20)),gun=((.36,.10,.74),(.34,-.56,1.56))),
 march=dict(hip=(0,.0,.92),chest=(0,-.05,1.38),head=(0,-.09,1.72),feet=((-.12,-.34,0),(.14,.38,.05)),knees=((-.12,-.22,.50),(.14,.10,.48)),hands=((-.10,-.28,1.22),(.14,-.22,1.00)),elbows=((-.32,-.06,1.10),(.34,.05,1.12)),gun=((.26,-.10,.86),(-.26,-.34,1.60))),
 haul=dict(hip=(0,.20,.80),chest=(0,-.16,1.10),head=(0,-.36,1.38),feet=((-.16,-.34,0),(.18,.86,.06)),knees=((-.16,-.22,.52),(.18,.42,.42)),hands=((-.22,-.66,.98),(.22,-.62,.96)),elbows=((-.36,-.40,.92),(.36,-.38,.90)),gun=None))
def _soldier(pose,lite):
    from sdf import S as D
    from landmarks import solid
    p=dict(POSES[pose]); gun=p.pop('gun'); s=D((-.80,-1.15,-.03),(.75,1.0,2.14),.030 if lite else .0135); trooper(s,**p); gun and rifle(s,*gun); return folds(solid(s,1.,'brownbronze',330 if lite else 6200)) if not lite else solid(s,1.,'brownbronze',330)
def folds(m,amp=.0125,size=1.):
    """creases of cloth pressed into the smooth skin of a figure: steep at the joints, none on the face"""
    V=np.concatenate(m.v)/size; F=np.array(m.f); n=np.zeros_like(V); c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(n,F[:,k],c) for k in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    w=np.sin(V[:,2]*46+4*np.sin(V[:,0]*9+V[:,2]*5)+3*np.sin(V[:,1]*11-V[:,2]*4))+.6*np.sin(V[:,2]*27+V[:,0]*31-V[:,1]*23); k=np.clip((1.46-V[:,2])/.12,0,1)*np.clip((V[:,2]-.12)/.1,0,1); m.v=[(V+n*(amp*w*k)[:,None])*size]; return m
ROWS=(('lead',0,-1.5,0,1.08),('rush',-1.1,-1.15,-8,1.),('kneel',1.05,-1.3,10,1.),('march',.35,-.25,4,1.),('rush',1.5,-.15,12,1.),('haul',-1.25,.25,-6,1.),('march',-.35,.85,0,1.),('rush',.85,1.15,6,1.),('kneel',-1.5,1.55,-14,1.),('lead',.15,2.1,-4,1.),('haul',1.45,2.3,8,1.),('march',-.95,2.75,-6,1.),('rush',.3,3.3,2,1.),('haul',-.5,4.2,0,1.),('march',1.0,4.1,10,1.))
def bronzes(S,g,lite,X,mirror=False,size=1.86):
    """a column of soldiers pressing forward over broken ground"""
    k='_far' if lite else ''
    for i,(pose,x,y,a,z) in enumerate(ROWS):
        n='trooper_'+pose+k
        if n not in S.lib: S.lib[n]=('m',_soldier(pose,lite))
        h=.10+.10*((i*7)%4)+(.35 if pose=='lead' else 0); S.put(n,X@T(((-x if mirror else x)*1.78,y*1.62,h),rz=np.radians(a),s=size*z))
    R=np.random.default_rng(6); nx,ny=5 if lite else 11,8 if lite else 20; U=np.linspace(-3.6,3.6,nx); V=np.linspace(-4.2,8.4,ny); A,B=np.meshgrid(U,V,indexing='ij'); e=np.clip(np.minimum(1-abs(A)/3.6,np.minimum(B+4.2,8.4-B)/2.)*3,0,1); Z=.55*e*(.62+.38*R.random(A.shape))-.05; M_=M(); grid(M_,np.stack([A,B,Z],-1),I['brownbronze'],smooth=False,rnd=.5); g.merge(M_,X)
def blade(w0=.27):
    """heights and half-plan of one half of the tower, a bronze sword split down the middle"""
    Z=np.array([0,1.2,4.0,4.9,6.6,8.4,10.9,11.7,12.2,12.8,13.5,17.,21.,24.6,27.4,29.3,30.5,31.]); K=np.array([.62,.58,.58,.76,.93,.96,.945,.90,.825,.815,.88,.895,.85,.74,.58,.41,.22,.04]); return Z,K
PLAN=np.array([(0,-.55),(1.30,-.80),(3.25,-1.15),(3.42,-.75),(3.05,.72),(2.05,1.95),(.75,2.6),(0,2.72)]); PMAT=('rustsheet','ochresheet','verdsheet','verdsheet','verdsheet','verdsheet','verdsheet','rustsheet')
def _tower(lite):
    S=H.Scene(); g=S.g('b'); Z,K=blade(); MAT=dict(rustsheet='brownsteel',ochresheet='ochrebronze',verdsheet='verdigris')
    half=M(); n=len(PLAN); ring=lambda k:np.c_[-.26-PLAN[:,0]*k,PLAN[:,1]*k**.75]
    for i in range(n):
        j=(i+1)%n; A=np.array([[(*ring(k)[q],z) for q in(i,j)] for z,k in zip(Z,K)]); L=np.linalg.norm(PLAN[j]-PLAN[i]); uv=np.array([[(0,z),(L,z)] for z in Z]); [grid(half,A[q],I[mm],uv=uv[q],smooth=False,rnd=.5,flip=True) for q,mm in((slice(0,4),'brownbronze' if PMAT[i]!='ochresheet' else 'ochrebronze'),(slice(3,None),MAT[PMAT[i]]))]
    if not lite:
        for z in(2.4,6.6,9.2,12.3,16.,19.6,23.2,26.6):     # seams of the cast sheets
            k=np.interp(z,Z,K); q=ring(k*1.004); [tube(half,[(*q[i],z),(*q[i+1],z)],.028,MAT[PMAT[i]],4,.2,cap=False) for i in range(1,n-1)]
        for i in(3,4,5,6): tube(half,[(*ring(k*1.003)[i],z) for z,k in zip(Z,K)],.035,'verdigris',4,.2,cap=False)
    g.merge(half); g.merge(half,T(rz=np.pi)); lathe(g,[(4.6,-.3),(4.6,.30),(4.35,.34),(0,.36)],18 if lite else 48,I['plazastone'],smooth=False); lathe(g,[(5.6,-.3),(5.6,.14),(0,.15)],18 if lite else 48,I['granite'],smooth=False)
    if not lite: [tube(g,[(4.9*np.cos(a),4.9*np.sin(a),.1),(4.9*np.cos(a),4.9*np.sin(a),1.)],.03,'postdark',5) for a in np.linspace(0,2*np.pi,25)[:-1]]; [tube(g,[(4.9*np.cos(a),4.9*np.sin(a),z) for a in np.linspace(0,2*np.pi,49)],.024,'postdark',5,cap=False) for z in(.55,1.)]
    for s in(-1,1):
        # soldiers on their stone wedge, the leaning rim of the broken bowl behind them, a low wall in front
        X=T((s*9.3,-1.4,.95),rz=np.radians(s*14)); deck(g,[(s*4.9+s*x,y) for x,y in((0,-7.4),(7.6,-8.3),(8.4,6.),(1.2,7.4))],-.3,.95,'plazastone'); bronzes(S,g,lite,X,mirror=s>0)
        A=np.linspace(-.62,.62,5 if lite else 17); r=lambda R_,z:np.array([(s*(4.+R_*np.cos(a)),R_*np.sin(a)*1.15,z) for a in A]); P=np.array([r(12.2,-.1),r(15.2,2.35),r(15.5,2.35),r(15.2,-.1)]); grid(g,P,I['plazastone'],smooth=False,rnd=.5,flip=s<0); 
        for e in(0,-1): V=P[:,e]; g.add(V,[[0,1,2,3],[3,2,1,0]],None,I['plazastone'],.5)
        x0,x1=sorted((s*9.5,s*19.)); H.ashlar(g,E4,x0,x1,-11.2,-10.3,-.3,1.35,'plazastone','granite')
        for x in(s*7.,s*22.): lathe(g,[(.42,.0),(.50,.06),(.95,.62),(1.02,.66),(.90,.66),(.0,.60)],10 if lite else 22,I['postdark'],c=(x,-14.5,0)); _bloom(g,(x,-14.5,.62),.85,lite)
    # the slab with the history of the war, and the name of the place cut in a leaning block
    box(g,(-14.2,-11.24,.75),(4.6,.07,.95),0,I['blackstone'],.5); W=frame((15.6,-14.2,0),(1,0,0),(0,.94,.34),(0,-.34,.94)); H.ashlar(g,E4,12.8,18.4,-14.5,-12.6,-.3,.40,'granite','granite'); box(g,(2*0,.55,1.15),(4.4,.75,1.5),0,I['palestone'],.5,T=W)
    if not lite:
        from prison import letters
        letters(g,W,'전쟁기념관',lambda i:(-1.56+.78*i,1.18,0),.66,.165,'blackstone',.13)
    return S
def _bloom(g,c,r,lite):
    from cheongnam import tuft
    R=np.random.default_rng(4)
    for _ in range(8 if lite else 46): a,q=R.uniform(0,6.28),r*R.uniform(0,1)**.5; tuft(g,(c[0]+q*np.cos(a),c[1]+q*np.sin(a),c[2]+R.uniform(.02,.16)),.34 if lite else .15,'redsprig' if R.random()<.5 else 'boxsprig',R)
# ---------------------------------------------------------------- the brothers
def _brothers(lite):
    """an officer of the South stoops to hold his younger brother, a soldier of the North, on a split mound laid of granite pieces"""
    from sdf import S as D
    from landmarks import solid
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(12); rs,h0=12.6,4.55; rz=lambda q:h0-rs+np.sqrt(rs*rs-q*q)+.0; rb=9.
    q=np.linspace(0,rb,9); lathe(g,[(v,rz(v)*.985-.05) for v in q[::-1]],20 if lite else 40,I['oldgranite'],cap=False)
    if not lite:
        v=rb
        while v>.5:     # broken granite, course upon course
            dv=R.uniform(.42,.62); n=max(5,int(2*np.pi*v/R.uniform(.95,1.25))); off=R.uniform(0,1)
            for i in range(n):
                a0,a1=(i+off+.02)*2*np.pi/n,(i+off+.98)*2*np.pi/n; am=(a0+a1)/2
                if abs(np.sin(am))<.05 and v>3.: continue        # the crack that runs east and west
                u=max(v-dv+.03,.05); p=R.uniform(.02,.13); P=lambda r,a,o:(r*np.cos(a),r*np.sin(a),rz(r)+o); V=np.array([P(v,a0,0),P(v,a1,0),P(u,a1,0),P(u,a0,0),P(v-.04,a0+.01,p),P(v-.04,a1-.01,p*R.uniform(.6,1.)),P(u+.04,a1-.01,p),P(u+.04,a0+.01,p*R.uniform(.6,1.))]); g.add(V,[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],None,I[('oldgranite','slatestone','slatestone','darkgranite','oldgranite')[int(R.integers(5))]],R.random())
            v-=dv
    for s in(-1,1): P=np.array([[(s*x,y,rz(x)+.06+.02) for x in np.linspace(3.,8.95,6)] for y in(-.34,.34)]); grid(g,P,I['dark'],smooth=False,rnd=.5,flip=s<0); box(g,(s*8.75,0,1.1),(.9,1.5,2.1),0,I['dark'],.5); [box(g,(s*8.8,y*.9,1.15),(1.1,.28,2.4),0,I['plazastone'],.5) for y in(-1,1)]
    lathe(g,[(rb+.15,-.3),(rb+.15,rz(rb)+.05),(rb-.5,rz(rb)+.05)],24 if lite else 56,I['oldgranite'],cap=False,smooth=False); lathe(g,[(rb+1.4,-.3),(rb+1.4,.14),(rb-.1,.16)],24 if lite else 56,I['plazastone'],cap=False,smooth=False); lathe(g,[(1.9,h0-.5),(1.9,h0+.22),(0,h0+.24)],14 if lite else 30,I['plazastone'],smooth=False)
    s=D((-.95,-.72,-.03),(1.02,.72,2.02),.030 if lite else .0145)
    # the elder brother faces +x, his knees bent, both arms round the other's back
    trooper(s,hip=(-.17,0,.93),chest=(-.04,.0,1.38),head=(.14,-.05,1.665),feet=((-.34,.20,0),(-.50,-.19,0)),knees=((-.10,.14,.50),(-.25,-.13,.50)),hands=((.38,.10,1.31),(.40,-.12,1.15)),elbows=((.14,.31,1.33),(.16,-.33,1.21)),look=(1.,-.06,0),pack=False,leg=1.34)
    trooper(s,hip=(.25,0,.80),chest=(.20,.0,1.21),head=(.155,.07,1.475),feet=((.52,-.17,0),(.62,.20,.02)),knees=((.25,-.15,.45),(.34,.16,.43)),hands=((-.26,-.12,1.16),(-.24,.12,1.06)),elbows=((.0,-.33,1.10),(.02,.32,1.02)),look=(-1.,.10,0),helmet=False,pack=False,leg=1.34)
    s.E((.18,.07,1.555),(.098,.098,.062),.008); s.E((.10,.07,1.535),(.10,.085,.014),.008); rifle(s,(-.36,.10,.86),(-.30,.24,1.96)); s.L((-.28,.18,1.62),(.10,-.15,1.42),.016,.016,.006); s.u(s.box((-.44,-.10,.90),(.055,.085,.10),.03),.012)
    for z,x in((.78,.34),(.66,.40)): s.L((x-.12,-.16,z),(x+.10,-.13,z+.03),.020,.020,.015)
    b=solid(s,1.,'verdigris' if 0 else 'bronze',1500 if lite else 15000); g.merge(b if lite else folds(b,.010),T((0,0,h0+.2),s=3.5)); return S
def _pylon(lite):
    """black slab narrowing to its foot, with the emblem and the name"""
    S=H.Scene(); g=S.g('b'); extrude(g,np.array([(0,4.35),(-.98,4.02),(-.66,.50),(-.40,.22),(.40,.22),(.66,.50),(.98,4.02)]),.42,I['blackstone'],rnd=.5); box(g,(0,0,.1),(2.2,1.3,.3),0,I['granite'],.5)
    for s in(-1,1):
        W=frame((0,s*.212,0),(-s*1.,0,0),(0,-s*1.,0),(0,0,1.)) if s>0 else frame((0,-.212,0),(1.,0,0),(0,1.,0),(0,0,1.))
        for i in range(4): w=.34-.055*abs(1-i); z=3.50-.115*i; quad(g,W,*[(x,-.008,y) for x,y in((-w,z+.10*w/.34),(0,z-.10),(0,z-.18),(-w,z+.02*w/.34))],'orangered'); quad(g,W,*[(x,-.008,y) for x,y in((0,z-.10),(w,z+.10*w/.34),(w,z+.02*w/.34),(0,z-.18))],'orangered')
        if not lite:
            from prison import letters
            letters(g,W,'전쟁기념관',lambda i:(-.52+.26*i,2.72,0),.25,-.012,'cleanwhite',.12)
    return S
# ---------------------------------------------------------------- patrol boat 357
def _boat(lite):
    """high-speed patrol boat on red posts over the water. bow to -y; z=0 is the water"""
    S=H.Scene(); g=S.g('b'); HG,DK,RD='jetbelly','slatepaint','oxidesteel'; zk=1.15; Y=np.array([18.5,12.,4.,-4.,-9.,-12.5,-15.,-17.2,-19.,-20.6]); hw=np.array([3.05,3.3,3.45,3.4,3.1,2.6,2.05,1.35,.68,.05]); wl=np.array([2.8,3.0,3.05,2.75,2.1,1.4,.66,.07,.05,.02]); dk=np.array([4.55,4.55,4.6,4.75,5.0,5.25,5.5,5.75,5.98,6.2]); kl=np.array([1.75,1.6,1.55,1.55,1.6,1.75,2.15,3.05,4.35,6.0]); wz=np.array([2.45,2.4,2.4,2.45,2.5,2.6,2.75,3.08,4.37,6.01])
    for s in(-1,1):
        q=lambda X,Z:np.c_[s*X,Y,Z]; K=q(hw*0,kl); C=q(wl*.72,kl+(wz-kl)*.62); W_=q(wl,wz); D_=q(hw,dk)
        for a,b,mat in((K,C,RD),(C,W_,RD),(W_,D_,HG)): grid(g,np.array([a,b]),I[mat],uv=np.array([np.c_[Y,a[:,2]],np.c_[Y,b[:,2]]]),smooth=False,rnd=.5,flip=s<0)
        T_=np.array([D_,D_+[0,0,.10],D_-[s*.12,0,-.10]]); grid(g,T_[:2],I[HG],smooth=False,rnd=.4,flip=s<0); tube(g,D_[::1]+[0,0,.02],.07,HG,5,.3,cap=False)
    grid(g,np.array([np.c_[-hw,Y,dk],np.c_[hw,Y,dk]]),I[DK],smooth=False,rnd=.5,flip=True); V=np.array([(0,18.5,1.35),(1.98,18.5,1.9),(2.75,18.5,2.35),(3.05,18.5,4.35),(-3.05,18.5,4.35),(-2.75,18.5,2.35),(-1.98,18.5,1.9)]); g.add(V,[[0,1,2,3,4,5,6]],None,I[HG],.5)
    zd=lambda y:float(np.interp(-y,-Y,dk))
    def house(y0,y1,w0,w1,h,mat=HG,lean=(.5,.15),z=None):      # y0 forward
        z=zd((y0+y1)/2)-.05 if z is None else z; a,b=lean; V=np.array([(-w0,y0,z),(w0,y0,z),(w0,y1,z),(-w0,y1,z),(-w1,y0+a,z+h),(w1,y0+a,z+h),(w1,y1-b,z+h),(-w1,y1-b,z+h)]); g.add(V,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I[mat],.5); return z+h,V
    z1,_=house(-6.2,9.,2.7,2.4,2.3); z2,V=house(-4.6,3.4,2.3,1.95,2.45,lean=(.8,.3),z=z1)
    for s in(-1,1): F=lambda y,t:(s*(2.3-.35*t+.02),y,z1+2.45*t); [quad(g,E4,*([F(y,.45),F(y+.85,.45),F(y+.85,.82),F(y,.82)][::-s]),'smokeglass') for y in(-3.5,-2.4,-1.3,-.2,.9)]; [quad(g,E4,*([(s*2.62,y,z1-1.5),(s*2.62,y+.45,z1-1.5),(s*2.56,y+.45,z1-1.05),(s*2.56,y,z1-1.05)][::-s]),'smokeglass') for y in(-3.,-.8,1.4,5.,6.8)]
    f=lambda x,t:(x,-4.6+.8*t-.02,z1+2.45*t); [quad(g,E4,f(x,.45),f(x+.72,.45),f(x+.70,.82),f(x+.02,.82),'smokeglass') for x in(-1.86,-.92,.02,.96)]
    box(g,(0,-.4,z2+.5),(2.6,3.,1.0),0,I[HG],.5); box(g,(0,-.4,z2+1.06),(2.9,3.3,.12),0,I[DK],.5)
    # mast with its radars
    zm=z2+1.1; legs=[(-.8,.5),(.8,.5),(0,-.7)]; [tube(g,[(x,y+.4,zm),(x*.3,y*.3+.4,zm+5.)],.09,HG,6) for x,y in legs]; tube(g,[(0,.4,zm+4.8),(0,.4,zm+8.4)],.07,HG,6); box(g,(0,-.1,zm+3.1),(1.7,1.3,.12),0,I[HG],.5); box(g,(0,-.4,zm+3.75),(3.0,.35,.40),.3,I['cleanwhite'],.5); box(g,(0,.4,zm+5.5),(2.4,.25,.28),-.5,I[HG],.5); lathe(g,[(.0,zm+4.95),(.42,zm+5.05),(.5,zm+5.3),(.3,zm+5.6),(0,zm+5.68)],10,I['cleanwhite'],c=(.9,.4,0))
    if not lite:
        for z in np.arange(.7,4.8,.8): t=z/5.; [tube(g,[(a[0]*(1-.7*t),a[1]*(1-.7*t)+.4,zm+z),(b[0]*(1-.7*t),b[1]*(1-.7*t)+.4,zm+z)],.045,HG,4) for a,b in zip(legs,legs[1:]+legs[:1])]
        for x in(-1.6,1.6): tube(g,[(x*.6,.4,zm+5.9),(x,.4,zm+5.9)],.05,HG,5); tube(g,[(x,.4,zm+5.9),(x,.4,zm+7.6)],.028,HG,4)
        tube(g,[(-1.9,2.4,z2),(-2.2,2.6,z2+5.2)],.03,'cleanwhite',4); tube(g,[(1.9,2.4,z2),(2.2,2.6,z2+5.2)],.03,'cleanwhite',4)
    # gun houses: a rounded shield with its barrel
    def turret(y,r,l,z,back=False,n=1):
        d=1 if back else -1; lathe(g,[(r*1.05,z),(r*1.05,z+.25)],12 if lite else 24,I[HG],c=(0,y,0)); P=[(r,z+.25),(r*.99,z+r*.75),(r*.86,z+r*1.25),(r*.52,z+r*1.58),(0,z+r*1.66)]; lathe(g,P,12 if lite else 24,I[HG],c=(0,y,0),cap=False)
        for o in((0,) if n==1 else (-.16,.16)): tube(g,[(o,y+d*r*.6,z+r*.95),(o,y+d*(r+l*.35),z+r*.95+l*.06)],.13,HG,8); tube(g,[(o,y+d*(r+l*.3),z+r*.95+l*.05),(o,y+d*(r+l),z+r*.95+l*.17)],.055,'postdark',7)
        box(g,(0,y+d*r*.93,z+r*.98),(r*.5,.30,r*.8),0,I['postdark'],.5)
    turret(-9.6,1.62,3.4,zd(-9.6)); turret(6.3,1.1,2.0,z1,True,2); turret(13.6,1.2,2.4,zd(13.6),True)
    for s in(-1,1): box(g,(s*1.5,10.6,zd(10.6)+.55),(.9,1.8,1.1),0,I[HG],.5); lathe(g,[(.30,0),(.30,1.15)],10,I['cleanwhite'],c=(s*2.6,7.6,zd(7.)))
    # number, ties, rails, posts
    from steelmuseum import GLYPH
    for s in(-1,1):
        for i,c in enumerate('357'):
            yb=-13.2-i*.95 if s<0 else -15.7+i*.95
            seg={'3':[((0,1.2),(.6,1.2)),((.6,1.2),(.6,0)),((.15,.6),(.6,.6)),((0,0),(.6,0))],'5':[((.6,1.2),(0,1.2)),((0,1.2),(0,.6)),((0,.6),(.6,.6)),((.6,.6),(.6,0)),((.6,0),(0,0))],'7':[((0,1.2),(.6,1.2)),((.6,1.2),(.25,0))]}[c]
            for (a,b),(c1,d1) in seg:
                def on(u,v): y=yb+(-u if s<0 else u); z=4.0+v*.92; w0,w1,d0,k0=(float(np.interp(-y,-Y,q)) for q in(wl,hw,dk,wz)); return (s*(w0+(w1-w0)*(z-k0)/(d0-k0)+.03),y,z)
                tube(g,[on(a,b),on(c1,d1)],.075,'cleanwhite',5 if not lite else 3,.5)
        if not lite:
            E=[(s*(float(np.interp(-y,-Y,hw))-.12),y,zd(y)) for y in np.linspace(18.,-18.6,23)]; [tube(g,[p,(p[0],p[1],p[2]+1.)],.022,HG,4) for p in E]; [tube(g,[(p[0],p[1],p[2]+z) for p in E],.014,HG,4,cap=False) for z in(.5,1.)]
    for y in np.linspace(-14.,16.5,11):
        for s in(-1,1): k0=float(np.interp(-y,-Y,kl)); x=min(1.45,float(np.interp(-y,-Y,wl))*.55); tube(g,[(s*x,y,-1.3),(s*x,y,k0+.45)],.15,RD,6 if lite else 10)
        box(g,(0,y,float(np.interp(-y,-Y,kl))-.05),(.5,.5,.5),0,I[RD],.5); tube(g,[(0,y,-1.3),(0,y,float(np.interp(-y,-Y,kl)))],.20,RD,6 if lite else 10)
    # gangway from the land in the north
    box(g,(0,20.6,4.2),(1.7,4.4,.14),0,I['plazastone'],.5); [tube(g,[(s*.85,y,4.2),(s*.85,y,5.3)],.03,'steel',5) for s in(-1,1) for y in(18.6,20.6,22.6)]; [tube(g,[(s*.85,18.6,5.3),(s*.85,22.7,5.3)],.03,'steel',5) for s in(-1,1)]; [tube(g,[(s*.7,22.3,-1.),(s*.7,22.3,4.2)],.12,'steel',6) for s in(-1,1)]; return S
# ---------------------------------------------------------------- aircraft
def loft(m,sec,mat,n=20):
    """skin over elliptical sections (y, half width, half height, middle z). mat(y,angle): 0 right, 90 top"""
    a=np.linspace(0,2*np.pi,n+1); V=np.array([(w*np.cos(t),y,z+h*np.sin(t)) for y,w,h,z in sec for t in a[:-1]]); F=[];K=[];UV=[]
    for i in range(len(sec)-1):
        for j in range(n): j1=(j+1)%n; F.append([i*n+j,i*n+j1,(i+1)*n+j1,(i+1)*n+j][::-1]); y=(sec[i][0]+sec[i+1][0])/2; K.append(I[mat(y,np.degrees(a[j]+np.pi/n))]); UV.append([(a[j]*sec[i][1],sec[i+1][0]),(a[j+1]*sec[i][1],sec[i+1][0]),(a[j+1]*sec[i][1],sec[i][0]),(a[j]*sec[i][1],sec[i][0])])
    m.add(V,F,UV,K,.5,True); return m
def fine(sec,k): s=np.array(sec,float); from_=s[:,0]; y=np.unique(np.r_[from_,np.linspace(from_[0],from_[-1],k)]); from_i=lambda c:__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(from_,s[:,c])(y); return [tuple(v) for v in np.c_[y,from_i(1),from_i(2),from_i(3)]]
def plank(m,a,b,mat,under=None,sides=(-1,1),tip=None):
    """wing between the root a and the tip b, each (x, y of the leading edge, z, chord, thickness)"""
    under=under or mat; f=((0,0),(.12,.42),(.38,.5),(.72,.26),(1,0),(.72,-.2),(.38,-.36),(.12,-.32))
    for s in sides:
        P=np.array([[(s*x,y+c*u,z+t*v) for u,v in f] for x,y,z,c,t in(a,b)]); n=len(f)
        for j in range(n): j1=(j+1)%n; q=[P[0,j],P[0,j1],P[1,j1],P[1,j]]; q=q if s<0 else q[::-1]; m.add(np.array(q),[[0,1,2,3]],[[(p[0],p[1]) for p in q]],I[mat if j<4 else under],.5,False)
        m.add(P[1],[list(range(n))[::s] if s>0 else list(range(n))[::-1],list(range(n))[::-s] if s>0 else list(range(n))],None,I[tip or mat],.5)
def fin(m,a,b,mat):
    """upright tail: root and tip (y of the leading edge, z, chord, thickness)"""
    f=((0,0),(.3,.5),(1,0),(.3,-.5)); P=np.array([[(t*v,y+c*u,z) for u,v in f] for y,z,c,t in(a,b)])
    for j in range(4): j1=(j+1)%4; q=[P[0,j],P[0,j1],P[1,j1],P[1,j]]; m.add(np.array(q),[[0,1,2,3],[3,2,1,0]],[[(p[1],p[2]) for p in q]]*1+[[(p[1],p[2]) for p in q[::-1]]],I[mat],.5)
    m.add(P[1],[[0,1,2,3],[3,2,1,0]],None,I[mat],.5)
def wheelset(m,x,y,z,r,w=.3,twin=False,mat='steel'):
    tube(m,[(x,y,r),(x,y+.05,z)],max(.05,r*.16),mat,7)
    for o in((-w*.8,w*.8) if twin else (0,)):
        q=M(); lathe(q,[(r*.55,-w/2),(r*.94,-w/2),(r,-w*.25),(r,w*.25),(r*.94,w/2),(r*.55,w/2)],14,I['blackmetal'],cap=True); m.merge(q,frame((x+o,y,r),(0,0,1),(0,1,0),(1,0,0)))
def screw(m,c,r,blades=3,mat='postdark',hub='steel'):
    q=M(); lathe(q,[(.0,-.55),(.16,-.38),(.24,0),(.24,.25)],9,I[hub],cap=False); m.merge(q,frame(c,(1,0,0),(0,0,-1),(0,1,0)))
    for i in range(blades): a=.5+i*2*np.pi/blades; u=np.array([np.cos(a),0,np.sin(a)]); v=np.array([-u[2],.35*0,u[0]]); c_=np.array(c,float); w=(.10,.17,.16,.07); L=(.15,.4,.8,1.); P=[[c_+u*r*l-v*k+[0,-.06,0],c_+u*r*l+v*k+[0,.06,0]] for l,k in zip(L,w)]; P=np.array(P); grid(m,P,I[mat],smooth=False,rnd=.5); grid(m,P,I[mat],smooth=False,rnd=.5,flip=True)
def nacelle(m,x,y,z,r,l,mat,lite): q=fine([(y,r*.72,r*.72,z),(y+.2,r*.95,r*.95,z),(y+l*.3,r,r,z),(y+l*.7,r*.72,r*.8,z),(y+l,.08,.12,z)],6 if lite else 12); loft(m,[(a,b,c,d) for a,b,c,d in q],lambda *_:mat,8 if lite else 16); m.v[-1][:,0]+=x; d=M(); lathe(d,[(0,0),(r*.72,0)],12,I['dark'],cap=False); m.merge(d,frame((x,y+.02,z),(1,0,0),(0,0,-1.),(0,1,0))) if 0 else box(m,(x,y+.12,z),(r*.9,.1,r*.9),0,I['dark'],.5)
def roundel(m,c,n,r):
    """star in a disc with its bars, on a skin that faces n"""
    c,n=np.asarray(c,float),np.asarray(n,float); n/=np.linalg.norm(n); u=np.array([0,1.,0]); u=u-n*(u@n); u/=np.linalg.norm(u); v=np.cross(n,u); P=lambda a,b,e:c+u*a+v*b+n*e; q=lambda L,e,mat:m.add(np.array([P(a,b,e) for a,b in L]),[list(range(len(L)))],None,I[mat],.5)
    a=np.linspace(0,2*np.pi,17)[:-1]; q([(-r*2,-r*.3),(r*2,-r*.3),(r*2,r*.3),(-r*2,r*.3)],.012,'cleanwhite'); q([(r*np.cos(t),r*np.sin(t)) for t in a],.02,'navy')
    for k in range(5): t=np.pi/2+k*2*np.pi/5; q([(0,0),(r*.42*np.cos(t-np.pi/5),r*.42*np.sin(t-np.pi/5)),(r*.96*np.cos(t),r*.96*np.sin(t)),(r*.42*np.cos(t+np.pi/5),r*.42*np.sin(t+np.pi/5))],.028,'cleanwhite')
def cabin(m,Y,side_x,z,w=.34,h=.42,mat='smokeglass'): [box(m,(s*side_x(y),y,z),(.05,w,h),0,I[mat],.5) for s in(-1,1) for y in Y]
def _commando(lite):
    """twin-engined transport of 1940 on its tail wheel"""
    S=H.Scene(); g=S.g('b'); m=M(); G='tubegrey'; n=12 if lite else 26; sec=fine([(0,.1,.1,-.1),(.5,.75,.8,0),(1.6,1.2,1.35,.15),(3.4,1.5,1.72,.25),(6.5,1.62,1.85,.25),(12.,1.6,1.8,.25),(16.5,1.2,1.35,.45),(20.5,.55,.7,.75),(23.2,.06,.15,.95)],12 if lite else 28); loft(m,sec,lambda y,a:'smokeglass' if 1.0<y<2.5 and 38<a<142 and not 86<a<94 else G,n)
    plank(m,(1.2,6.4,-1.1,5.,.85),(5.6,6.5,-.95,4.8,.75),G); plank(m,(5.6,6.5,-.95,4.8,.75),(16.5,8.3,.35,1.7,.22),G); plank(m,(.3,19.6,.9,2.9,.34),(6.7,20.5,.9,1.4,.14),G); fin(m,(17.6,1.2,4.6,.38),(20.4,5.9,1.9,.16),G)
    for s in(-1,1): nacelle(m,s*4.0,3.2,-.55,1.05,6.4,G,lite); screw(m,(s*4.,2.9,-.55),2.05,4); roundel(m,(s*1.49,14.3,.35),(s,0,.05),.55)
    cabin(m,np.arange(5.,14.,1.45),lambda y:1.63,.75); box(m,(-1.62,12.4,-.1),(.06,1.5,1.9),0,I['tubegrey'],.5); A=T((0,-9.3,3.62),rx=-.165); g.merge(m,A); w=M(); [wheelset(w,s*4.,-2.9,3.2,.72,.42) for s in(-1,1)]; wheelset(w,0,10.9,1.1,.30,.2); g.merge(w); return S
def _skymaster(lite):
    """four-engined airliner in white over grey with a blue band"""
    S=H.Scene(); g=S.g('b'); m=M(); n=12 if lite else 28; band=lambda y,a:'smokeglass' if 1.3<y<2.6 and 40<a<140 and not 87<a<93 else 'navy' if (8<a<24 or 156<a<172) and y>1.6 else 'cleanwhite' if 8<a<172 else 'tubegrey'
    loft(m,fine([(0,.08,.08,-.35),(.5,.62,.62,-.25),(1.6,1.1,1.15,-.05),(3.4,1.48,1.55,0),(7.,1.6,1.68,0),(18.,1.6,1.68,0),(23.,1.05,1.15,.3),(27.2,.3,.4,.75),(28.4,.05,.1,.85)],12 if lite else 30),band,n); G='tubegrey'
    plank(m,(1.2,8.6,-.95,5.6,.95),(17.9,11.,.65,1.8,.22),G); plank(m,(.2,24.,.8,3.1,.34),(6.,25.,.85,1.5,.14),G); fin(m,(21.8,1.2,5.,.38),(25.,6.3,2.1,.16),'cleanwhite')
    for s in(-1,1): [(nacelle(m,s*x,y,z,.78,5.,G,lite),screw(m,(s*x,y-.3,z),2.,3)) for x,y,z in((4.6,5.6,-.55),(9.,6.4,-.1))]; roundel(m,(s*1.6,16.4,-.35),(s,0,-.1),.5)
    cabin(m,np.arange(5.4,17.5,1.25),lambda y:1.60,.42,.5) ; A=T((0,-13.,2.95)); g.merge(m,A); w=M(); wheelset(w,0,-9.8,1.6,.5,.3); [wheelset(w,s*4.6,-1.6,2.3,.62,.34,True) for s in(-1,1)]; g.merge(w); return S
def _provider(lite):
    """high-winged assault transport in forest colours, its tail swept up over the loading ramp"""
    S=H.Scene(); g=S.g('b'); m=M(); C='camopaint'; n=12 if lite else 26; loft(m,fine([(0,.1,.1,-.1),(.45,.75,.7,0),(1.5,1.3,1.35,.15),(3.3,1.62,1.75,.3),(7.,1.72,1.85,.3),(13.,1.7,1.8,.35),(17.5,1.15,1.1,1.05),(21.,.55,.55,1.55),(23.1,.1,.12,1.75)],12 if lite else 28),lambda y,a:'smokeglass' if 1.1<y<2.7 and 36<a<144 and not 87<a<93 else C,n)
    plank(m,(.0,7.2,2.1,4.3,.75),(5.2,7.2,2.15,4.3,.7),C); plank(m,(5.2,7.2,2.15,4.3,.7),(16.7,8.3,2.75,1.9,.2),C); plank(m,(.2,19.9,1.9,2.9,.32),(6.1,20.9,1.9,1.5,.14),C); fin(m,(16.6,1.9,6.2,.42),(20.6,8.6,2.4,.16),C)
    for s in(-1,1): nacelle(m,s*4.5,4.3,1.75,.88,6.,C,lite); screw(m,(s*4.5,4.,1.75),2.3,3); roundel(m,(s*1.72,13.,.5),(s,0,0),.5); box(m,(s*1.75,8.5,-1.3),(.7,3.2,.9),0,I[C],.5)
    cabin(m,np.arange(5.,12.,1.5),lambda y:1.73,.38,.4); g.merge(m,T((0,-10.,2.35))); w=M(); wheelset(w,0,-7.6,1.,.42,.28,True); [wheelset(w,s*1.9,-1.2,1.2,.55,.4) for s in(-1,1)]; g.merge(w); return S
def _stratofortress(lite):
    """eight-engined bomber, forest colours above and black below, its wings drooping outwards"""
    S=H.Scene(); g=S.g('b'); m=M(); C,B='camopaint','blackmetal'; n=14 if lite else 28; loft(m,fine([(0,.15,.15,-.55),(.8,.85,.85,-.4),(2.6,1.35,1.55,-.05),(5.,1.5,1.9,.05),(9.,1.52,1.9,0),(30.,1.5,1.85,0),(38.,1.15,1.45,.3),(44.,.62,.85,.65),(47.4,.25,.35,.8)],14 if lite else 34),lambda y,a:'smokeglass' if 1.9<y<3.4 and 42<a<138 and not 87<a<93 else C if -6<(a if a<270 else a-360)<186 else B,n)
    plank(m,(0.,13.4,1.75,9.6,1.15),(9.,19.4,1.45,7.1,.8),C,B); plank(m,(9.,19.4,1.45,7.1,.8),(28.2,32.4,.1,3.3,.28),C,B); plank(m,(.2,39.8,.95,5.4,.42),(7.9,45.4,1.05,2.2,.16),C,B); fin(m,(35.6,1.6,7.9,.55),(41.6,10.6,3.6,.2),C)
    for s in(-1,1):
        for x in(10.4,18.6):
            y=13.4+6.*(x/9.) if x<9 else 19.4+13.*(x-9)/19.2; z=1.45-1.35*(x-9)/19.2; 
            for o in(-.62,.62): nacelle(m,s*x+o,y-4.4,z-1.55,.60,4.9,B,lite)
            fin_=M(); fin(fin_,(y-3.4,z-1.4,5.2,.22),(y-.6,z-.15,3.4,.16),B); m.merge(fin_,T((s*x,0,0)))
        q=fine([(27.2,.05,.05,-.35),(28.6,.48,.48,-.4),(31.,.5,.5,-.4),(34.6,.05,.05,-.3)],8); loft(m,q,lambda *_:C,10); m.v[-1][:,0]+=s*24.6; roundel(m,(s*1.52,31.,.25),(s,0,0),.75)
    g.merge(m,T((0,-24.,3.15))); w=M(); [wheelset(w,s*1.3,y,1.8,.62,.42,True) for s in(-1,1) for y in(-13.,4.)]; [wheelset(w,s*23.9,8.,2.6,.34,.2) for s in(-1,1)]; g.merge(w); return S
def _tweet(lite):
    """small jet trainer with two seats side by side, white with red nose and wing tips"""
    S=H.Scene(); g=S.g('b'); m=M(); n=12 if lite else 24; loft(m,fine([(0,.08,.08,0),(.5,.45,.36,.02),(1.5,.72,.58,.1),(3.2,.82,.70,.15),(5.,.72,.6,.2),(7.2,.32,.36,.35),(8.7,.05,.1,.45)],10 if lite else 22),lambda y,a:'orangered' if y<1.05 or (y<3.2 and (a>335 or a<8 or 172<a<205)) else 'cleanwhite',n); loft(m,fine([(1.5,.1,.05,.58),(2.1,.55,.46,.62),(3.2,.62,.56,.66),(4.3,.3,.25,.62),(4.8,.05,.05,.55)],12),lambda *_:'smokeglass',n)
    plank(m,(.5,2.9,-.12,2.1,.28),(4.55,3.35,.10,1.35,.14),'cleanwhite'); plank(m,(4.55,3.35,.1,1.35,.14),(5.1,3.4,.13,1.3,.12),'orangered'); plank(m,(.05,7.1,1.25,1.3,.14),(2.1,7.35,1.25,.85,.08),'cleanwhite',tip='orangered'); fin(m,(6.5,.5,2.1,.2),(7.6,2.15,.95,.1),'cleanwhite')
    for s in(-1,1): q=fine([(2.9,.20,.24,-.02),(3.6,.27,.3,.0),(5.6,.18,.2,.08)],6); loft(m,q,lambda *_:'cleanwhite',10); m.v[-1][:,0]+=s*.86; t=fine([(2.9,.02,.02,.14),(3.5,.19,.19,.14),(4.9,.19,.19,.14),(5.7,.02,.02,.14)],7); loft(m,t,lambda *_:'postdark',9); m.v[-1][:,0]+=s*5.2
    g.merge(m,T((0,-4.3,1.15))); w=M(); wheelset(w,0,-3.,.8,.2,.13); [wheelset(w,s*2.1,-.2,1.05,.28,.16) for s in(-1,1)]; g.merge(w); return S
def _freedom(lite):
    """slim supersonic fighter in pale grey with a black nose"""
    S=H.Scene(); g=S.g('b'); m=M(); G='jetbelly'; n=12 if lite else 26; loft(m,fine([(0,.02,.02,-.05),(1.,.24,.22,-.02),(2.6,.42,.44,.04),(4.6,.50,.60,.10),(7.,.58,.62,.10),(9.5,.66,.60,.08),(12.4,.58,.46,.06),(14.1,.46,.32,.05)],14 if lite else 30),lambda y,a:'blackmetal' if y<1.5 else G,n); tube(m,[(0,-.9,-.05),(0,.05,-.05)],.02,'orangered',5); loft(m,fine([(3.,.05,.05,.42),(3.7,.27,.30,.50),(4.9,.28,.34,.55),(6.4,.05,.1,.56)],12),lambda *_:'smokeglass',n)
    plank(m,(.45,6.6,-.05,3.6,.16),(3.55,9.1,-.05,1.,.05),G); plank(m,(.45,11.9,-.12,1.9,.10),(2.1,13.2,-.16,.75,.04),G); fin(m,(9.9,.45,3.3,.2),(12.5,2.95,1.1,.06),G)
    for s in(-1,1): loft(m,fine([(5.3,.17,.33,.0),(6.3,.24,.38,.0),(9.,.16,.32,0),(11.,.03,.1,0)],8),lambda *_:G,12); m.v[-1][:,0]+=s*.58; box(m,(s*.60,5.3,0),(.26,.06,.54),0,I['dark'],.5); t=fine([(6.9,.03,.03,-.05),(8.,.22,.22,-.05),(10.5,.22,.22,-.05),(12.2,.03,.03,-.05)],8); loft(m,t,lambda *_:G,10); m.v[-1][:,0]+=s*3.68; roundel(m,(s*.60,10.6,.16),(s,0,.1),.22); q=M(); lathe(q,[(.18,0),(.23,.5)],12,I['postdark']); m.merge(q,frame((s*.24,14.45,.05),(1,0,0),(0,0,1.),(0,-1.,0)))
    g.merge(m,T((0,-7.2,1.55))); w=M(); wheelset(w,0,-3.6,1.2,.24,.16); [wheelset(w,s*1.5,1.6,1.4,.32,.2) for s in(-1,1)]; g.merge(w); return S
# ---------------------------------------------------------------- tanks and guns
def _armour(lite,l=6.4,w=3.5,tr=1.15,gun=4.4,box_=False,mat='olivedrab',calibre=.085):
    """tracked vehicle, front to -y: box_ for a carrier without a turret"""
    S=H.Scene(); g=S.g('b'); a=l/2; ty=.46; h0,h1=.62,1.28; tw=.56
    prof=[(-a+.55,h0-.12),(-a+.05,h0+.20),(-a+1.15,h1),(a-.15,h1),(a,h0+.30),(a-.55,h0-.12)] if not box_ else [(-a+.35,h0-.12),(-a+.05,h0+.25),(-a+1.35,h1+.72),(a-.05,h1+.80),(a,h0+.1),(a-.3,h0-.12)]
    extrude(g,np.array(prof),w-2*tw,I[mat],T=frame((0,0,0),(0,1,0),(-1,0,0),(0,0,1)),rnd=.5)
    for s in(-1,1):
        x=s*(w/2-tw/2); deckz=h1-.05 if not box_ else h1+.05; box(g,(x,.1,deckz),(tw+.12,l-.35,.10),0,I[mat],.5); box_ and box(g,(s*(w/2-tw*.55),.45,h1+.42),(tw*.95,l-1.5,.78),0,I[mat],.45)
        t=np.linspace(0,np.pi,5 if lite else 9); R_=.42; loop=np.r_[np.c_[-a+.50-R_*np.sin(t),.62-.0+R_*np.cos(t)*1.],np.c_[np.linspace(-a+1.1,a-1.1,4),np.full(4,.02)],np.c_[a-.50+R_*np.sin(t),.62-R_*np.cos(t)]]; loop[loop[:,1]<.03,1]=.02; P=np.array([np.c_[np.full(len(loop)+1,x+q),np.r_[loop,loop[:1]]] for q in(-tw/2,tw/2)]); grid(g,P,I['postdark'],smooth=False,rnd=.4,flip=True); grid(g,P*[1,1,1]+[0,0,0],I['postdark'],smooth=False,rnd=.4)
        for y in np.linspace(-a+1.25,a-1.25,6): q=M(); lathe(q,[(.0,0),(.14,.02),(.27,.0),(.28,-.03)],8 if lite else 14,I[mat],cap=False); lathe(q,[(.28,-.03),(.36,-.04),(.37,-.09),(.37,-.3)],8 if lite else 14,I['blackmetal'],cap=False); g.merge(q,frame((x+s*(tw/2+.03),y,.40),(0,0,1),(0,s*1.,0),(s*1.,0,0)))
        for y in(-a+.50,a-.50): q=M(); lathe(q,[(.0,0),(.12,.03),(.30,.0),(.33,-.05),(.33,-tw*.9)],8 if lite else 14,I[mat],cap=False); g.merge(q,frame((x+s*(tw/2+.01),y,.62),(0,0,1),(0,s*1.,0),(s*1.,0,0)))
        if not lite: n=int(l/.28); [box(g,(x,y,1.045),(tw,.09,.03),0,I['blackmetal'],.3) for y in np.linspace(-a+.45,a-.45,n)]; [box(g,(x+s*.02,y,h1+.17),(tw*.8,.9,.30),0,I[mat],.55) for y in(.9,2.1) if not box_]
    if not box_:
        z=h1+.02; c=(0,-.15); lathe(g,[(tr*.92,z),(tr*.92,z+.12)],14,I[mat],c=(*c,0)); m=M(); n=10 if lite else 22; loft(m,[(y,x_,h_,z_) for y,x_,h_,z_ in((-tr*1.28,.30,.24,z+.44),(-tr*1.18,.62,.42,z+.40),(-tr*.75,tr*.90,.56,z+.34),(-tr*.1,tr*1.0,.62,z+.30),(tr*.6,tr*.94,.58,z+.32),(tr*1.0,tr*.74,.46,z+.38),(tr*1.05,tr*.70,.30,z+.52),(tr*1.75,tr*.62,.26,z+.54),(tr*1.8,.1,.1,z+.54))],lambda *_:mat,n); g.merge(m,T((0,-.15,0)))
        tube(g,[(0,-tr*1.25-.1,z+.47),(0,-tr*1.25-.55,z+.47)],.20,mat,10); tube(g,[(0,-tr*1.25-.5,z+.47),(0,-tr*1.25-gun,z+.52)],calibre,mat,8 if lite else 12); tube(g,[(0,-tr*1.25-gun*.72,z+.50),(0,-tr*1.25-gun*.84,z+.505)],calibre*1.6,mat,10); tube(g,[(0,-tr*1.25-gun-.22,z+.52),(0,-tr*1.25-gun+.05,z+.52)],calibre*1.5,'postdark',10)
        for x in(-.45,.42): lathe(g,[(.30,z+.86),(.30,z+1.04),(.24,z+1.10),(0,z+1.12)],12,I[mat],c=(x,.1,0))
        tube(g,[(.42,-.1,z+1.28),(.42,-1.2,z+1.34)],.032,'postdark',6); box(g,(.42,.05,z+1.22),(.14,.5,.16),0,I['postdark'],.5); lite or tube(g,[(-.7,.9,z+.8),(-.8,1.1,z+3.2)],.012,'postdark',4)
    else: lathe(g,[(.36,h1+.78),(.36,h1+1.0),(.28,h1+1.08),(0,h1+1.1)],12,I[mat],c=(0,-.7,0)); tube(g,[(0,-.9,h1+1.2),(0,-2.,h1+1.25)],.035,'postdark',6)
    return S
def _howitzer(lite,gun=4.2,cal=.10,wheel_=.62,shield=True,mat='olivedrab'):
    """towed gun on two wheels, its trails spread behind. barrel to -y"""
    S=H.Scene(); g=S.g('b'); z=wheel_+.28
    for s in(-1,1): q=M(); lathe(q,[(wheel_*.5,-.16),(wheel_*.95,-.16),(wheel_,-.08),(wheel_,.08),(wheel_*.95,.16),(wheel_*.5,.16)],10 if lite else 18,I['blackmetal']); lathe(q,[(0,.17),(wheel_*.5,.15)],10,I[mat],cap=False); g.merge(q,frame((s*.95,0,wheel_),(0,0,1),(0,s*1.,0),(s*1.,0,0))); box(g,(0,0,0),(.17,3.6,.22),0,I[mat],.5,T=frame((s*1.02,1.95,.38),(np.cos(.32),s*-np.sin(.32)*-1 if 0 else -s*np.sin(.32),0),(s*np.sin(.32),np.cos(.32),-.10),(0,.10,1.))); box(g,(s*1.62,3.72,.16),(.5,.10,.42),0,I[mat],.5)
    tube(g,[(-.95,0,wheel_),(.95,0,wheel_)],.10,mat,8); box(g,(0,.05,z),(.62,.9,.34),0,I[mat],.5); d=np.array([0,-np.cos(.16),np.sin(.16)]); c=np.array([0,.9,z+.28]); tube(g,[c,c+d*(gun*.45)],cal*1.55,mat,8 if lite else 12); tube(g,[c+d*(gun*.4),c+d*gun],cal,mat,8 if lite else 12); tube(g,[c+d*(gun-.28),c+d*(gun+.02)],cal*1.7,'postdark',10); box(g,c-d*.1,(.36,.42,.36),0,I[mat],.5); tube(g,[c+d*.2-[0,0,.20],c+d*(gun*.52)-[0,0,.20]],cal*.9,mat,8)
    if shield:
        for s in(-1,1): V=np.array([(s*.16,-.42,wheel_*.5),(s*1.05,-.25,wheel_*.55),(s*1.0,-.12,z+.85),(s*.16,-.28,z+.95)]); g.add(V,[[0,1,2,3],[3,2,1,0]],None,I[mat],.5)
    return S
KINDS=dict(tank=lambda lite:_armour(lite),heavy=lambda lite:_armour(lite,7.0,3.7,1.3,5.2,calibre=.10),light=lambda lite:_armour(lite,5.4,2.9,.98,3.2,calibre=.06),carrier=lambda lite:_armour(lite,5.2,2.8,box_=True),howitzer=lambda lite:_howitzer(lite),fieldgun=lambda lite:_howitzer(lite,5.6,.08,.55),mortar=lambda lite:_howitzer(lite,2.6,.14,.50,False))
def hedge(g,L,lite,w=.95,h=.78):
    """clipped hedge along a line of (x, y, z)"""
    L=np.array(L,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))]; n=max(2,int(d[-1]/(4. if lite else .7))); u=np.unique(np.r_[np.linspace(0,d[-1],n+1),d]); P=np.c_[[np.interp(u,d,L[:,k]) for k in range(3)]].T; t_=np.gradient(P[:,:2],axis=0); t_/=np.linalg.norm(t_,axis=1)[:,None]; nr=np.c_[-t_[:,1],t_[:,0]]; R=np.random.default_rng(int(abs(L[0,0]*7+L[0,1]*3)))
    f=((-.5,-.1),(-.52,.45),(-.47,.86),(-.30,1.),(.30,1.),(.47,.86),(.52,.45),(.5,-.1)); A=np.array([np.c_[P[:,:2]+nr*(w*a*(1+.07*(R.random(len(P))-.5)))[:,None],P[:,2]+h*b*(1+.06*(R.random(len(P))-.5))] for a,b in f]); grid(g,A,I['hedgegreen'],smooth=True,rnd=.5)
    for e,o in((0,1),(-1,-1)): g.add(A[:,e],[list(range(8))[::o],list(range(8))[::-o]],None,I['hedgegreen'],.5)
def armourpark(at,hedges=()):
    """tanks and guns in rows. at: [kind, x, y, z, turn]"""
    out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b'); k='_far' if lite else ''
        [hedge(g,l,lite) for l in hedges]
        for kind,x,y,z,a in at:
            n='park_'+kind+k
            if n not in S.lib: S.lib[n]=('m',KINDS[kind](lite).m['b'])
            S.put(n,T((x,y,z),rz=np.radians(a))); box(g,(x+2.6*np.cos(np.radians(a+205)),y+2.6*np.sin(np.radians(a+205))-2.6,z+.75),(.9,.05,.5),0,I['navy'],.5); box(g,(x+2.6*np.cos(np.radians(a+205)),y+2.6*np.sin(np.radians(a+205))-2.57,z+.35),(.06,.05,.7),0,I['postdark'],.5)
        out.append(S)
    return out[0],out[1],[]
MAKE=dict(splitsword=both(_tower,[pt('swordtower',-2.2,-3.6,18.),pt('bronzetroops',-9.5,-5.2,3.2)]),brothers=both(_brothers,[pt('brothers',.2,-1.9,8.6)]),warpylon=both(_pylon),boat357=both(_boat,[pt('boat357',-2.9,-11.5,4.6,(-1.,0,0))]),commando=both(_commando),skymaster=both(_skymaster),provider=both(_provider),stratofortress=both(_stratofortress),tweet=both(_tweet),freedomjet=both(_freedom),armourpark=armourpark)
