def _tram(lite,l=13.7,w=2.4,no='381'):
    """electric tram of the 1930s on a length of track: a pale blue skirt cut away over the trucks, cream window storey with round-headed panes at the ends, ends bent in facets, round dark roof with a bow collector, lifeguard trays"""
    from dongnim import letters as _l
    S=H.Scene(); g=S.g('b'); a=l/2; b=w/2; Z1,Z2=1.86,3.08; LO,UP,RUST='trampaint','creampaint','corten'
    E=[(a-.62,-b),(a-.10,-.80),(a,-.43),(a,.43),(a-.10,.80),(a-.62,b)]; P=np.array(E+[(-x,-y) for x,y in E]); n=len(P); o,t=2.02,2.84; ang=np.linspace(0,np.pi/2,3 if lite else 6)
    bend=[(a-.62+.62*np.sin(q)**1.25,-b+.72*(1-np.cos(q))) for q in ang]; nose=np.array(bend+[(x,-y) for x,y in bend[::-1]])
    for s_ in(1,-1):       # apron under the end windows, with a ledge that stands out above the buffer beam
        out=nose-[a-1.3,0]; out/=np.linalg.norm(out,axis=1)[:,None]; R_=[(.46,.05),(.84,.07),(.90,.07),(.96,.0),(Z1,0.)]; grid(g,np.array([np.c_[(nose+out*d)*s_,np.full(len(nose),z)] for z,d in R_]),I[LO],smooth=not lite,flip=True)
    for i,(p,q) in enumerate(zip(P,np.roll(P,-1,0))):
        W,L=side(p,q); long=L>3
        if long:
            C=[(.84,1.06,.34)]+[(c+d*.27,.44,.05) for c in(2.06,3.26) for d in(-1,1)]+[(4.36+d*.19,.30,.04) for d in(-1,1)]+[(c+d*.27,.44,.05) for c in(5.46,6.68,7.90,9.12,10.34) for d in(-1,1)]+[(L-.84,1.06,.34)]
            K=[(0,.46),(1.45,.46),(1.95,.93),(3.78,.93),(3.84,.46),(4.88,.46),(4.94,.80),(L-4.3,.80),(L-4.0,.93),(L-1.95,.93),(L-1.45,.46),(L,.46),(L,Z1),(0,Z1)]; poly(g,W,K,0.,LO); poly(g,W,[(1.95,.5),(3.78,.5),(3.78,.95),(1.95,.95)],.34,'blackmetal')
        else: C=[(L/2,L-.13 if L>.8 else L-.17,.05 if L>.8 or i%6 in(1,3) else (L-.17)/2)]
        bump(g,W,-.01,L+.01,Z1-.03,Z1+.04,.045,UP); bump(g,W,-.01,L+.01,Z1+.10,Z1+.13,.02,UP); O=[hole(c,o,v,t,r) for c,v,r in C]; wall(g,W,0,L,Z1,Z2,O,UP,deep=.07)
        quad(g,W,(.02,.075,Z1),(L-.02,.075,Z1),(L-.02,.075,Z2),(.02,.075,Z2),'smokeglass',.4)
        for c,v,r in C:
            x0,x1=c-v/2,c+v/2; bump(g,W,x0,x1,2.50,2.56,.035,UP,.075)
            if not lite: [bump(g,W,x-.018,x+.018,o,t-r*.6,.025,UP,.075) for x in(x0+.018,x1-.018)]; bump(g,W,x0,x1,o,o+.035,.03,UP,.075)
        if long:
            if not lite:
                bump(g,W,3.86,4.86,.50,Z1-.04,.018,LO); [bump(g,W,x-.015,x+.015,.50,t,.03,LO if x in(3.88,4.84) else UP) for x in(3.88,4.84)]; [bump(g,W,x-.19,x+.19,z0,z1,.032,LO) for x in(4.13,4.59) for z0,z1 in((.66,1.10),(1.20,1.70))]
                for u,v in((.25,3.66),(5.06,L-.25)): rod(g,W[:3,:3]@np.array([u,-.05,2.27])+W[:3,3],W[:3,:3]@np.array([v,-.05,2.27])+W[:3,3],.011,'cleanwall',4)
                latin(g,W,no,5.55,6.02,1.34,.21,'white',-.006,.16); bump(g,W,2.80,3.34,1.42,1.66,.02,'cleanwhite'); letters(g,W,'출구',lambda i:(2.96+.22*i,1.54,0.),.15,-.026,'postred',.15)
            box(g,(4.36,-.16,.40),(.92,.34,.05),0,I['blackmetal'],T=W)
        elif L>.8 and not lite:
            latin(g,W,no,L/2-.27,L/2+.25,1.50,.20,'white',-.012,.17); m=M(); lathe(m,[(.17,0),(.175,.05),(.16,.13),(.12,.14)],12,I['blackmetal']); lathe(m,[(.12,.145),(.07,.165),(.0,.17)],12,I['cleanwall'],cap=False); g.merge(m,W@frame((L/2,0,1.20),(1,0,0),(0,0,1),(0,-1,0)))
            bump(g,W,L/2-.37,L/2+.37,2.86,3.07,.05,UP); bump(g,W,L/2-.32,L/2+.32,2.885,3.045,.056,'cleanwhite'); letters(g,W,'서대문',lambda i:(L/2-.19+.19*i,2.965,0.),.145,-.06,'navy',.15)
            m=M(); lathe(m,[(.07,0),(.075,.012),(.0,.014)],8,I['cleanwhite']); g.merge(m,W@frame((L/2-.62,.03,1.34),(1,0,0),(0,0,1),(0,-1,0)))
        bump(g,W,-.01,L+.01,Z2-.05,Z2+.03,.05,UP)
    ring=np.r_[P,P[:1]]; R_=[(1.,Z2+.02),(1.05,Z2+.03),(1.05,Z2+.07),(.98,Z2+.15),(.82,Z2+.26),(.55,Z2+.36),(.25,Z2+.41),(.0,Z2+.42)]; grid(g,np.array([np.c_[np.sign(ring[:,0])*(np.abs(ring[:,0])-b*(1-k)*1.15),ring[:,1]*k,np.full(len(ring),z)] for k,z in R_]),I['leadroof'],smooth=True)
    deck(g,P*[.985,.94],.90,.96,'blackmetal')
    for s_ in(-1,1):       # trucks: side frames bent down over the axle boxes, springs, rusted all over
        x=s_*(a-.62-2.86); F=[(-1.05,.50),(-.95,.62),(-.30,.62),(-.22,.52),(.22,.52),(.30,.62),(.95,.62),(1.05,.50)]
        for v in(-1,1):
            y=v*.90; [rod(g,(x+p[0],y,p[1]),(x+q[0],y,q[1]),.045,RUST,4 if lite else 6) for p,q in zip(F[:-1],F[1:])]; rod(g,(x-.95,y,.30),(x+.95,y,.30),.032,RUST,4)
            for u in(-.66,.66): box(g,(x+u,y+v*.03,.43),(.24,.16,.27),0,I[RUST]); lite or [lathe(g,[(.05,.62),(.055,.66),(.04,.70),(.055,.74),(.04,.78),(.05,.84)],7,I[RUST],c=(x+u+d,y,0)) for d in(-.20,.20)]
            lite or box(g,(x,y+v*.05,.40),(.30,.06,.20),0,I[RUST])
            for u in(-.66,.66): m=M(); lathe(m,[(0,-.05),(.33,-.05),(.33,.05),(.0,.05)],14,I['blackmetal']); lathe(m,[(.09,.052),(.10,.09),(0,.10)],8,I[RUST]); g.merge(m,frame((x+u,v*.70,.36),(1,0,0),(0,0,1),(0,-1,0)) if v<0 else frame((x+u,v*.70,.36),(-1,0,0),(0,0,1),(0,1,0)))
        [rod(g,(x+u,-.72,.36),(x+u,.72,.36),.05,RUST,5) for u in(-.66,.66)]; box(g,(x,0,.60),(.5,1.7,.14),0,I['blackmetal'])
        e=lambda k:s_*(a+k); box(g,(e(-.35),0,.42),(.5,1.5,.10),0,I['blackmetal']); Q=[(-.35,-.72,.45),(.12,-.70,.20),(.26,-.50,.15),(.26,.50,.15),(.12,.70,.20),(-.35,.72,.45)]; [rod(g,(e(p[0]),p[1],p[2]),(e(q[0]),q[1],q[2]),.022,'blackmetal',5) for p,q in zip(Q[:-1],Q[1:])]; lite or [rod(g,(e(.26),v,.15),(e(-.35),v,.40),.012,'blackmetal',3) for v in np.linspace(-.42,.42,7)]
    zr=Z2+.42; [box(g,(-.2,v,zr+.06),(4.6,.16,.035),0,I['agedwood']) for v in(-.22,0,.22)]; [box(g,(x,0,zr+.02),(.08,.62,.06),0,I['blackmetal']) for x in np.linspace(-2.3,1.9,6)]
    c0=np.array([-1.3,0,zr+.16]); box(g,(-1.3,0,zr+.10),(.7,.8,.07),0,I['blackmetal']); J=[(-1.3,.36,zr+.16),(-2.05,.52,zr+.80),(-2.75,.86,zr+1.34)]
    for v in(-1,1): Q=[np.array(p)*[1,v,1] for p in J]; [rod(g,p,q,.022,'blackmetal',5) for p,q in zip(Q[:-1],Q[1:])]; rod(g,Q[2],Q[2]+[-.16,-v*.14,.06],.024,'blackmetal',5); rod(g,(-1.05,v*.30,zr+.14),(-1.72,v*.42,zr+.52),.014,'blackmetal',4)
    rod(g,(-2.05,-.52,zr+.80),(-2.05,.52,zr+.80),.018,'blackmetal',4); rod(g,(-2.91,-.72,zr+1.40),(-2.91,.72,zr+1.40),.045,'blackmetal',6); rod(g,(-2.75,-.86,zr+1.34),(-2.75,.86,zr+1.34),.018,'blackmetal',4)
    deck(g,[(-a-2.4,-4.3),(a+2.4,-4.3),(a+2.4,2.0),(-a-2.4,2.0)],-.7,.0,'asphalt'); [deck(g,[(-a-2.4,v-.11),(a+2.4,v-.11),(a+2.4,v+.11),(-a-2.4,v+.11)],-.6,.14,'granite') for v in(-4.41,2.11)]
    for v in(-.70,.70): box(g,(0,v,.02),(l+4.4,.065,.05),0,I['rustiron']); box(g,(0,v*.90,.004),(l+4.4,.05,.01),0,I['dark'])
    return S
def _farewell(lite):
    """painted figures on the platform: a mother with her baby tied on her back holds a school bag up to the tram window, a girl waves beside her"""
    from sdf import S as D
    from landmarks import solid
    S=H.Scene(); g=S.g('b'); h=.016
    def part(lo,hi,f,mat,tris,W): s=D(lo,hi,h); f(s); g.merge(solid(s,1.,mat,tris//7 if lite else tris),W)
    def skirt(s,z0,z1,r0,r1,flat,cy=0.): z=s.P[...,2]; a=np.arctan2(s.P[...,0],s.P[...,1]-cy); k=np.clip((z-z0)/(z1-z0),0,1); r=r0+(r1-r0)*k**.7; d=(np.hypot(s.P[...,0]/1.,(s.P[...,1]-cy)/flat)-r)*flat-.010*np.cos(a*10)*(1-k); s.u(np.maximum(d,np.maximum(z0-z,z-z1)).astype(np.float32),.02)
    F=lambda x,y,t,k=1.:T((x,y,.03),rz=np.radians(t),s=k); A=F(-1.15,-2.15,163); B=F(.55,-2.35,172); box_=((-.62,-.55,-.02),(.62,.55,2.2))
    # mother, front to -y: right arm straight up with the bag, left arm behind under the baby
    part(*box_,lambda s:(skirt(s,.46,1.06,.30,.165,.86,.03)),'darkgranite',2400,A)
    part(*box_,lambda s:(s.E((0,.0,1.20),(.185,.130,.21),.03),s.L((-.16,0,1.34),(-.30,-.16,1.52),.082,.072),s.L((-.30,-.16,1.52),(-.38,-.34,1.78),.074,.066),s.L((.17,.02,1.32),(.27,.10,1.10),.080,.070),s.L((.27,.10,1.10),(.12,.24,.98),.066,.055),s.L((-.05,-.11,1.38),(.06,-.13,1.12),.022,.018)),'cleanwhite',3000,A)
    part(*box_,lambda s:(s.E((0,.20,1.10),(.215,.175,.20),.03),s.E((0,.04,1.05),(.20,.155,.10),.03)),'seamgrey',1800,A)
    part(*box_,lambda s:(s.L((0,0,1.40),(0,-.02,1.50),.055,.050),s.E((0,-.03,1.605),(.082,.095,.112),.02),s.E((0,-.125,1.595),(.016,.020,.022),.01),s.L((-.38,-.34,1.78),(-.40,-.39,1.86),.036,.040),s.E((.02,.26,1.415),(.078,.082,.088),.01),s.two(lambda q:s.L((q*.09,.0,.50),(q*.10,.0,.20),.056,.046))),'creampaint',3200,A)
    part(*box_,lambda s:(s.E((0,.018,1.640),(.090,.090,.098),.01),s.E((0,.105,1.555),(.048,.045,.050),.02),s.E((.02,.290,1.440),(.084,.078,.080),.01)),'blackstone',1500,A)
    part(*box_,lambda s:s.two(lambda q:(s.L((q*.10,.0,.20),(q*.10,.0,.10),.056,.058),s.L((q*.10,.05,.045),(q*.11,-.14,.04),.056,.046))),'cleanwhite',900,A)
    box(g,(-.43,-.43,1.98),(.13,.34,.23),0,I['orangered'],T=A@T((0,0,0))); box(g,(-.43,-.43,2.03),(.145,.35,.05),0,I['brickred'],T=A)
    b2=((-.55,-.45,-.02),(.55,.45,1.75)); k=.86
    part(*b2,lambda s:(skirt(s,.44,.92,.235,.135,.80),s.E((0,0,1.02),(.150,.105,.19),.03),s.L((-.13,0,1.14),(-.29,-.08,1.26),.064,.056),s.L((-.29,-.08,1.26),(-.33,-.14,1.38),.054,.050),s.L((.13,0,1.13),(.20,-.02,.94),.062,.054)),'boomyellow',2600,B)
    part(*b2,lambda s:(s.L((0,0,1.18),(0,-.01,1.28),.046,.044),s.E((0,-.02,1.385),(.076,.088,.100),.02),s.E((0,-.108,1.375),(.013,.016,.018),.01),s.L((-.33,-.14,1.38),(-.35,-.17,1.52),.036,.030),s.E((-.355,-.18,1.58),(.040,.022,.060),.01),s.L((.20,-.02,.94),(.16,-.16,.84),.040,.034),s.two(lambda q:s.L((q*.075,0,.48),(q*.08,.0,.08),.050,.036))),'creampaint',2600,B)
    part(*b2,lambda s:(s.E((0,.014,1.420),(.085,.086,.090),.01),s.E((0,.06,1.345),(.080,.050,.070),.01),s.E((.14,-.20,.80),(.085,.085,.085),.005),s.two(lambda q:s.L((q*.08,.035,.035),(q*.09,-.12,.032),.046,.040))),'blackstone',1400,B)
    for W in(A,B): box(g,(0,0,-.02),(.62,.50,.05),0,I['darkgranite'],T=W)
    return S
