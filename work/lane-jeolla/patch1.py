import re,json
p='jeondong.py'; t=open(p).read()
def sub(a,b,n=1):
    global t; assert t.count(a)>=1,(t.count(a),a[:90]); t=t.replace(a,b) if n==0 else t.replace(a,b,n)
sub("'brickred','ashbrick','stone','granite','dark','oldcopper','roofbrown','slateblue'","'churchbrick','ashbrick','stone','granite','dark','oldcopper','roofbrown','lilacwood'")
# finial
a=t.index("def fleur("); b=t.index("def dome(")
t=t[:a]+'''LILY=np.array([(.035,.40),(.05,.55),(.12,.565),(.20,.545),(.245,.62),(.205,.71),(.135,.70),(.080,.655),(.062,.71),(.110,.81),(.080,.91),(0,1.0)])
def fleur(g,x,y,z,h,lite,turn=0.):
    """iron finial: a turned foot and a lily of three leaves"""
    lathe(g,[(h*.10,z),(h*.09,z+h*.08),(h*.19,z+h*.17),(h*.20,z+h*.24),(h*.09,z+h*.31),(h*.05,z+h*.38),(h*.09,z+h*.41),(h*.04,z+h*.45)],8,I[D],c=(x,y,0)); P=np.r_[LILY,(LILY*[-1,1])[::-1][1:]]*h
    for r in((0.,) if lite else (0.,np.pi/2)): extrude(g,P,h*.075,I[D],T=T((x,y,z),rz=turn+r)@T((0,h*.0375,0)))
def spire(g,x,y,z,h,lite):
    """post with a turned bud on top"""
    box(g,(x,y,z+h*.25),(h*.16,h*.16,h*.5),0,I[B_]); lathe(g,[(h*.11,z+h*.5),(h*.05,z+h*.55),(h*.11,z+h*.66),(h*.11,z+h*.74),(h*.05,z+h*.82),(h*.055,z+h*.88),(0.,z+h)],6 if lite else 8,I[B_],c=(x,y,0))
'''+t[b:]
a=t.index("def curve("); b=t.index("def sided(")
t=t[:a]+'''def curve(r,z0,h,n=10,tip=.12):
    """outline of a dome drawn up to a point, steep at the foot"""
    u=np.sin(np.linspace(0,np.pi/2,n+1)); return [(max(tip,r*(1-q**2.4)),z0+h*q) for q in u]
'''+t[b:]
sub(",tip=.18,e=.70)",",tip=.18)")
# tower: solid sides down to the ground, corner buttresses that start there
sub("        teeth(g,W,-1.62,1.62,13.28,lite);","        front or poly(g,W,rect(-c,c,0,13.2),0,K); teeth(g,W,-1.62,1.62,13.28,lite);")
sub("for e in(-1,1): pier(g,W,e*2.0,.66,[(9.2,.62),(12.95,.66),(18.05,.38)] if not front else [(6.4,.80),(12.95,.66),(18.05,.38)],6.3 if front else 9.0,lite)",
    "for e in(-1,1): u=front or e==(1 if d==(-1,0) else -1 if d==(1,0) else 0); pier(g,W,e*2.0,.66,[(5.95,.82),(12.95,.67),(18.05,.39)] if u else [(12.95,.62),(18.05,.38)],0. if u else 9.0,lite); u and not front and bump(g,W,e*2.0-.40,e*2.0+.40,0,.86,.90,G)")
sub("[line(g,W,(np.cos(t)*.22,10.62+np.sin(t)*.22),(np.cos(t)*.71,10.62+np.sin(t)*.71),.06,.12,B_)","[line(g,W,(np.cos(t)*.22,10.62+np.sin(t)*.22),(np.cos(t)*.71,10.62+np.sin(t)*.71),.075,.11,'seamgrey')")
sub("ring(g,W,0,10.62,.68,.74,0,360,24,[B_],.04,.12)","ring(g,W,0,10.62,.67,.74,0,360,24,['seamgrey'],.05,.13)")
sub("r,r+.015,0,360,20,['seamgrey'],.0,.205,False) for r in(.40,.55)","r,r+.012,0,360,20,[B_],.0,.205,False) for r in(.40,.55)")
# jambs of the great doorway in grey
sub("    for i in range(7):\n        a,b=shape(o[i]),shape(o[i+1]); d=.125*i;","    [bump(g,W,*sorted((e*2.05,e*2.22)),.0,3.50,.03,K) for e in(-1,1)]\n    for i in range(7):\n        a,b=shape(o[i]),shape(o[i+1]); d=.125*i;")
sub("I['stucco']","I['limestone']",0)
sub("q=(s*5.66,-18.36);","q=(s*5.94,-18.24);")
# roofs: the slopes run up to the point where the ridge ends, and boards close the eaves
sub("seam(g,[(s*e,YB,RIDGE-SL*e),(s*e,YA,RIDGE-SL*e),(0,YA,RIDGE),(0,YB,RIDGE)],lite)","seam(g,[(s*e,YB,RIDGE-SL*e),(s*e,YA,RIDGE-SL*e),(0,YA+.6,RIDGE),(0,YB,RIDGE)],lite); quad(g,W0(s),*[(c(YB),WN+.28,12.36),(c(YA),WN+.28,12.36),(c(YA),e,RIDGE-SL*e-.02),(c(YB),e,RIDGE-SL*e-.02)][::s],B_)")
sub("(0,YA+.62,RIDGE),(0,YA+.60,RIDGE)]),V_,.72,lite)","(0,YA+.61,RIDGE),(0,YA+.60,RIDGE)]),V_,.72,lite); p,q=at(WN+.28,t[i]),at(WN+.28,t[i+1]); u,v=at(WN+.47,t[i]),at(WN+.47,t[i+1]); g.add(np.array([(*p,12.36),(*q,12.36),(*v,ez-.02),(*u,ez-.02)]),[[0,1,2,3]],None,I[B_],.5)")
sub("def flank(g,s,lite):","def W0(s): return np.array([[0,s,0,0],[s,0,0,0],[0,0,1,0],[0,0,0,1.]])   # (along the wall, away from the axis, up)\ndef flank(g,s,lite):")
sub("box(g,(0,(YB+YA)/2-.2,RIDGE+.04),(.24,YA-YB+1.3,.12),0,I[V_])","box(g,(0,(YB+YA)/2-.2,RIDGE+.04),(.24,YA-YB+1.6,.12),0,I[V_])")
# priests' house, rewritten from its own photograph
a=t.index("def priests_house("); b=t.index("def bar(")
t=t[:a]+'''def coarse(g,W,x0,x1,z0,z1,y,k=2.6):
    """rubble masonry; k: how much smaller than life the stones of the picture are laid"""
    P=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]; g.add(np.array([(x,y,z) for x,z in P])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(x*k,z*k) for x,z in P]],I['fieldstone'],.5)
def priests_house(lite=False):
    """two-storey brick house on a stone basement: arched verandas at both ends, a porch with a balcony over it, a sheet roof with dormers"""
    S=H.Scene(); g=S.g('b'); a,b=9.45,6.7; B=R; low=-.6; z1,z2,ze=2.65,6.56,9.95; vd=1.9
    F=[(frame_y((0,-b),(0,-1)),a),(frame_y((a,0),(1,0)),b),(frame_y((0,b),(0,1)),a),(frame_y((-a,0),(-1,0)),b)]; LO=((z1,z2,3.70,5.59),(z2,ze,7.56,9.23))
    def arch(W,o): sp=o['t']-o['r']; ring(g,W,o['x'],sp,o['w']/2,o['w']/2+.17,-90,90,9 if lite else 17,[B],.05); ring(g,W,o['x'],sp,o['w']/2+.19,o['w']/2+.33,-90,90,9 if lite else 21,[B],.09); [bump(g,W,*sorted((o['x']+e*(o['w']/2-.06),o['x']+e*(o['w']/2+.36))),sp-.18+.09*k,sp-.09+.09*k,.09+.05*k,B) for e in(-1,1) for k in(0,1)]
    def head_(o,k): return shape(dict(o,w=o['w']+2*k*.9,t=o['t']+k))[2:]
    def flat_(W,x,s,w,h):
        o=hole(x,s,w,s+h,.17); (poly(g,W,shape(o),.16,'glass') if lite else sash(g,W,o,.16,2,(2,2),Y_,False)); A=head_(o,.02); C=head_(o,.26); [quad(g,W,(A[i][0],-.05,A[i][1]),(C[i][0],-.05,C[i][1]),(C[i+1][0],-.05,C[i+1][1]),(A[i+1][0],-.05,A[i+1][1]),B,.35+.3*(i%2)) for i in range(len(A)-1)]; bump(g,W,x-w/2-.34,x-w/2-.02,s+h-.36,s+h-.26,.05,B); bump(g,W,x+w/2+.02,x+w/2+.34,s+h-.36,s+h-.26,.05,B); return o
    def rail(W,o,z):   # pierced parapet between two granite blocks, on a granite shelf
        x,w=o['x'],o['w']/2; poly(g,W,rect(x-w,x+w,z,o['s']),.10,D); lattice(g,W,x-w-.02,x+w+.02,z,o['s']-.12,.02,B,lite); bump(g,W,x-w-.04,x+w+.04,o['s']-.12,o['s']-.01,.12,B); bump(g,W,x-w-.24,x+w+.24,z-.16,z,.13,G); [bump(g,W,x+e*(w+.08)-.15,x+e*(w+.08)+.15,z,z+.42,.12,G) for e in(-1,1)]
    for i,(W,h) in enumerate(F):
        coarse(g,W,-h,h,low,z1-.14,0.); bump(g,W,-h-.05,h+.05,z1-.14,z1,.09,G) if i%2 else [bump(g,W,*sorted((e*1.8,e*7.2)),z1-.14,z1,.09,G) for e in(-1,1)]
        if i in(0,2):
            for k,(z0,zt,s,top) in enumerate(LO):
                loggia=[rnd(e*7.92,s,1.20,top) for e in(-1,1)]; ws=[flat_(W,x,(3.55,7.27)[k],.98,(1.82,2.02)[k]) for x in(-4.77,-3.24,3.27,4.83)]; mid=[flat_(W,0,(3.55,7.27)[k],.98,(1.82,2.02)[k])] if i else [hole(0,z1+.02,1.34,5.30,.20)] if k==0 else [hole(0,z2+.06,1.32,9.35,.20)]
                wall(g,W,-h,h,z0,zt,loggia+ws+mid,B,.30); [(arch(W,o),rail(W,o,z0)) for o in loggia]; [bump(g,W,e*4.02-1.52,e*4.02+1.52,(3.41,7.13)[k],(3.55,7.27)[k],.12,G) for e in(-1,1)]
            [bump(g,W,*sorted((e*2.0,e*6.40)),z2-.15,z2,.07,G) for e in(-1,1)]
            for u,v in((8.80,9.50),(6.92,7.12),(6.40,6.62),(1.34,1.80)): [bump(g,W,*sorted((e*u,e*v)),(low if v>9 else z1) if u>2 else z2,ze-.10,.11,B) for e in(-1,1)]
            for u,v in((7.12,8.80),(1.80,6.40)): [teeth(g,W,*sorted((e*u,e*v)),ze-.40,lite,.10,.09,.17,B) for e in(-1,1)]
            [bump(g,W,*sorted((e*u,e*v)),ze-.22,ze-.10,.11,B) for e in(-1,1) for u,v in((7.12,8.80),(1.80,6.40))]
            for x in(-6.77,-2.13,2.13,6.77): bump(g,W,x-.06,x+.06,low,ze-.35,.16,B_); bump(g,W,x-.11,x+.11,ze-.35,ze+.02,.22,B_); lite or fleur(g,*(W@np.array([x,-.14,0,1]))[:2],ze+.0,.42,True)
            for x in(-5.0,-3.4,3.4,5.0) if i==0 else(): o=hole(x,.55,.95,1.50,.2); poly(g,W@T((0,-.03,0)),shape(o),-.0,'glass'); q=head_(o,.0); u=head_(o,.24); [quad(g,W,(q[j][0],-.06,q[j][1]),(u[j][0],-.06,u[j][1]),(u[j+1][0],-.06,u[j+1][1]),(q[j+1][0],-.06,q[j+1][1]),B,.35+.3*(j%2)) for j in range(len(q)-1)]; bump(g,W,x-.03,x+.03,.55,1.5,.06,Y_)
        else:
            for k,(z0,zt,s,top) in enumerate(LO):
                O=[rnd(x,s,1.7,top) for x in(-4.75,-1.58,1.58,4.75)]; wall(g,W,-h,h,z0,zt,O,B,.30); [(arch(W,o),rail(W,o,z0)) for o in O]
            [bump(g,W,x-.30,x+.30,low,ze-.10,.11,B) for x in(-6.42,-3.17,0,3.17,6.42)]; teeth(g,W,-h,h,ze-.40,lite,.10,.09,.17,B); bump(g,W,-h,h,ze-.22,ze-.10,.11,B)
    for e in(-1,1):   # inner walls, floors and ceilings of the verandas
        W=face(a-vd,(e,0)); poly(g,W,rect(-b+.3,b-.3,z1,ze),0,B); [poly(g,W,rect(x-.5,x+.5,s,s+2.2),-.02,Y_) for x in(-3.1,0,3.1) for s in(z1,z2)]
        for z,m,up in((z1,'concrete',1),(z2,'concrete',1),(z2-.18,'limewash',0),(ze-.1,'limewash',0)): V=np.array([(e*(a-vd),-b+.3,z),(e*(a-.3),-b+.3,z),(e*(a-.3),b-.3,z),(e*(a-vd),b-.3,z)]); g.add(V[::1 if (e>0)==bool(up) else -1],[[0,1,2,3]],None,I[m],.5)
    # porch with the balcony over it
    W=F[0][0]; p=1.70; P=W@T((0,-p,0)); w=1.80; o=rnd(0,z1+.02,1.76,5.58); q=shape(o); poly(g,P,np.r_[[(-w,z1),(q[0][0],z1)],q[2:][::-1],[(q[1][0],z1),(w,z1),(w,z2),(-w,z2)]],0,B); poly(g,P,rect(-w,w,low,z1),0,B); splay(g,P,q,0,q,.4,B); arch(P,o); [bump(g,P,*sorted((e*1.42,e*1.86)),low,z2-.14,.10,B) for e in(-1,1)]
    for e in(-1,1): E=frame_y((e*w,-b-p/2),(e,0)); k=rnd(0,z1+.9,.72,5.0); wall(g,E,-p/2,p/2,low,z2,[k],B,.3); arch(E,k); bump(g,E,-p/2,p/2,z2-.15,z2,.08,G)
    j=hole(0,z1+.02,1.34,5.30,.20); poly(g,W,shape(j),.12,'glass'); leaves(g,W,0,1.30,z1,4.75,.12,Y_,lite); bump(g,P,-w-.06,w+.06,z2-.15,z2,.10,G); V=[(-w,-b-p,z2),(w,-b-p,z2),(w,-b,z2),(-w,-b,z2)]; g.add(np.array(V),[[0,1,2,3]],None,I['concrete'],.5); g.add(np.array(V)[::-1]-[0,0,.2],[[0,1,2,3]],None,I['limewash'],.5)
    X=1.16; poly(g,P@T((0,.10,0)),rect(-X,X,z2,7.66),.0,B); lattice(g,P,-X,X,z2,7.66,.06,'limewash',lite,6); bump(g,P,-X-.05,X+.05,7.66,7.80,.06,G,.10)
    for e in(-1,1): x=e*1.50; H.ashlar(g,np.eye(4),x-.35,x+.35,-b-p-.08,-b-p+.60,z2,7.78,B,B); H.ashlar(g,np.eye(4),x-.42,x+.42,-b-p-.15,-b-p+.67,7.78,7.92,G,G); E=frame_y((e*w,-b-p/2),(e,0)); u=sorted((-e*p/2*-1,e*(-p/2+.6))); poly(g,E,rect(-p/2,p/2,z2,7.66),.12,B); lattice(g,E,-p/2,p/2,z2,7.66,.08,'limewash',lite,6); bump(g,E,-p/2,p/2,7.66,7.80,.05,G)
    m=hole(0,z2+.06,1.32,9.35,.20); (poly(g,W,shape(m),.16,'glass') if lite else sash(g,W,m,.16,4,(3,1),Y_,False)); A,C=head_(m,.02),head_(m,.27); [quad(g,W,(A[i][0],-.05,A[i][1]),(C[i][0],-.05,C[i][1]),(C[i+1][0],-.05,C[i+1][1]),(A[i+1][0],-.05,A[i+1][1]),B,.35+.3*(i%2)) for i in range(len(A)-1)]
    n=14
    for i in range(n): H.ashlar(g,np.eye(4),-1.0,1.0,-b-p-.33-.29*i,-b-p-.04-.29*i+(.29 if i else 0),low,z1*(1-i/n),G,'slab')
    for e in(-1,1):   # sloping cheek walls of the steps
        x0,x1=sorted((e*1.0,e*1.38)); y0,y1=-b-p,-b-p-.33-.29*(n-1); V=np.array([(x,y,z) for x in(x0,x1) for y,z in((y0,low),(y1,low),(y1,.55),(y0,z1+.80))]); g.add(V,[[0,3,2,1],[4,5,6,7],[1,2,6,5]],[[(0,0),(0,2.8),(3.3,1),(3.3,0)]]*2+[[(0,0),(0,1),(.36,1),(.36,0)]],I[B],.5); c=np.array([(x0-.05,y1-.10,.50),(x1+.05,y1-.10,.50),(x1+.05,y0,z1+.80),(x0-.05,y0,z1+.80)]); g.add(np.r_[c,c+[0,0,.17]],[[4,5,6,7],[0,1,5,4],[1,2,6,5],[3,0,4,7]],None,I['limewash'],.5)
    # hipped roof whose ridge is longer than its corners at 45 degrees would leave
    M_='seamgrey'; o=.32; A,C,r,zr,zt=a+o,b+o,4.17,13.58,ze+.10; Q=[(-A,-C),(A,-C),(A,C),(-A,C)]; Z=[(-r,0),(r,0),(r,0),(-r,0)]; g.add(np.array([(*v,ze-.08) for v in Q[::-1]]),[[0,1,2,3]],None,I[B_],.5)
    for i in range(4):
        u,v,k,l=Q[i],Q[(i+1)%4],Z[(i+1)%4],Z[i]; V=[(*u,zt),(*v,zt),(*k,zr)]+([(*l,zr)] if k!=l else []); L=np.hypot(*np.subtract(v,u)); g.add(np.array(V),[list(range(len(V)))],None,I[M_],.5); d=np.subtract(v,u)/L; W=frame_y(u,(d[1],-d[0])); bump(g,W,-.05,L+.05,ze-.10,zt+.03,.07,B_)
        e0=np.array([*u,zt]); e1=np.array([*l,zr]); tube(g,e0,e1,.08)
        if not lite:
            for x in np.arange(.15,L-.1,.235):   # corrugations
                s0=np.array([*u,zt])+np.array([*d,0])*x; hi=np.array([-d[1],d[0]]); run=C if i%2==0 else A-r; f=min(1,x/((A-r) if i%2==0 else C),(L-x)/((A-r) if i%2==0 else C)); s1=s0+np.array([*(hi*run*f),(zr-zt)*f]); bar(g,s0+[0,0,.004],s1+[0,0,.004])
    box(g,(0,0,zr+.03),(2*r+.2,.22,.13),0,I[B_])
    for W,d,s in((F[0][0],1.7,(zr-zt)/C),(F[2][0],1.7,(zr-zt)/C),(F[1][0],1.55,(zr-zt)/(A-r)),(F[3][0],1.55,(zr-zt)/(A-r))): dormer_(g,W@T((0,d,0)),zt+(d+o)*s,s,lite)
    for e in(-1,1): chimney(g,e*6.65,-3.0,11.0,13.5,.62,.72,B); chimney(g,e*6.90,2.7,11.0,13.4,.62,.72,B)
    for x in(-r,r): spire(g,x,0,zr+.05,.75,lite)
    if not lite: [fleur(g,sx*(A-.1),sy*(C-.1),zt,.36,True) for sx in(-1,1) for sy in(-1,1)]
    return S
def tube(g,a,b,r): d=b-a; L=np.linalg.norm(d); z=d/L; x=np.cross(z,(0,0,1.)); x/=np.linalg.norm(x); m=M(); lathe(m,[(r,0),(r,L)],6,I[B_],cap=False); g.merge(m,frame(a,x,np.cross(z,x),z))
'''+t[b:]
sub("(.09,.05,l),0,I['seamgrey']","(.075,.045,l),0,I['seamgrey']")
sub("lite or fleur(g,*(W@np.array([0,-.2,0,1]))[:2],z+h+.74,.62,lite)","spire(g,*(W@np.array([0,-.2,0,1]))[:2],z+h+.74,.62,lite)")
sub("    w,h=.62,1.25;","    w,h=.62,1.10;")
# the yard
a=t.index("MAKE={'jeondong'")
t=t[:a]+'''YARD=[(-17.,-30.5),(15.5,-30.5),(18.6,-23.2),(14.4,-20.4),(10.7,-13.5),(10.6,-6.),(12.4,8.),(13.6,23.),(9.5,31.5),(-4.,33.),(-17.,33.)]
FALL=((33.,0.),(-21.5,0.),(-30.5,-.40)); LANE=-1.0
def lie(y): return float(np.interp(y,(-30.5,-21.5),(-.40,0.)))
def hoops(g,P,lite,h=.52):
    """low white fence of overlapping hoops between square posts, along [x, y] points"""
    P=np.array(P,float); m='white'
    for a,b in zip(P[:-1],P[1:]):
        L=np.linalg.norm(b-a); d=(b-a)/L; n=max(1,round(L/1.9)); A=np.array([*a,lie(a[1])]); B=np.array([*b,lie(b[1])]); X=(B-A)/np.linalg.norm(B-A); Y=np.array([-d[1],d[0],0]); F=frame(A,X,Y,(0,0,1.)); l=np.linalg.norm(B-A)
        for i in range(n+1): box(g,(l*i/n,0,h*.5),(.09,.09,h+.08),0,I[m],T=F); lite or lathe(g,[(.075,h+.04),(.03,h+.12),(0,h+.17)],4,I[m],c=tuple((F@np.array([l*i/n,0,0,1]))[:3]),rot=np.pi/4)
        for z in((.10,h*.62) if not lite else (.10,h*.45,h*.8)): box(g,(l/2,0,z),(l,.035,.045),0,I[m],T=F)
        if lite: continue
        k=max(2,round(l/.17)); s=l/k; u=np.linspace(0,np.pi,6)
        for i in range(k-1): q=[(s*i+s-np.cos(t)*s,z) for t,z in zip(u,h*.60+np.sin(u)*h*.36)]; q=[(q[0][0],.10)]+q+[(q[-1][0],.10)]; o=[(s*i+s-np.cos(t)*(s-.028),z) for t,z in zip(u,h*.60+np.sin(u)*(h*.36-.028))]; o=[(o[0][0],.10)]+o+[(o[-1][0],.10)]; y=.012*(-1)**i; [quad(g,F,(q[j][0],y,q[j][1]),(o[j][0],y,o[j][1]),(o[j+1][0],y,o[j+1][1]),(q[j+1][0],y,q[j+1][1]),m) for j in range(len(q)-1)]; [quad(g,F,(q[j+1][0],y,q[j+1][1]),(o[j+1][0],y,o[j+1][1]),(o[j][0],y,o[j][1]),(q[j][0],y,q[j][1]),m) for j in range(len(q)-1)]
def lamppost(g,x,y,z,lite,turn=0.):
    """dark iron lamp with two glass balls hung from a scrolled arm"""
    lathe(g,[(.15,z-.3),(.15,z+.25),(.10,z+.35),(.10,z+.9),(.06,z+1.0),(.05,z+3.7),(.09,z+3.75),(.04,z+3.85),(.04,z+4.15),(.07,z+4.22),(0,z+4.36)],8,I[B_],c=(x,y,0)); F=T((x,y,z),rz=turn); box(g,(0,0,3.80),(1.62,.045,.045),0,I[B_],T=F)
    for e in(-1,1):
        c=F@np.array([e*.76,0,0,1]); lathe(g,[(.02,z+3.80),(.03,z+3.66),(.10,z+3.60),(.11,z+3.56)],8,I[B_],c=(c[0],c[1],0)); lathe(g,[(.10,z+3.56),(.17,z+3.47),(.19,z+3.36),(.16,z+3.25),(.08,z+3.18),(0,z+3.17)],8 if lite else 12,I['white'],c=(c[0],c[1],0))
        if not lite: W=F@T((e*.36,0,0)); [ring(g,w,s*e*.0,4.0-.0,.15,.18,-150 if e>0 else -30,100 if e>0 else 220,10,[B_],.02) for w,s in((W,1),(W@T(rz=np.pi),-1))]
def saint(open_=True):
    """robed standing figure, arms stretched out to both sides or hands joined"""
    from sdf import S as D_; from dongnim import person; from landmarks import folds,loft
    s=D_((-1.02,-.32,-.02),(1.02,.32,1.86) if open_ else (.40,.32,1.86),.0125) if open_ else D_((-.42,-.32,-.02),(.42,.32,1.86),.0115)
    if open_: person(s,right=((.52,.01,1.375),(.88,-.03,1.40)),left=((-.52,.01,1.375),(-.88,-.03,1.40)),coat='robe'); s.two(lambda q:s.L((q*.36,.01,1.34),(q*.72,.0,1.325),.085,.115,.04))
    else: person(s,right=((.25,-.03,1.12),(.05,-.20,1.20)),left=((-.25,-.03,1.12),(-.05,-.20,1.20)),coat='robe'); s.E((0,.03,1.60),(.125,.13,.18),.03); s.E((0,.06,1.30),(.20,.12,.26),.05)
    loft(s,[.02,.10,.30,.60],[.27,.262,.235,.20],[.22,.212,.188,.16],k=.04); s.two(lambda q:s.E((q*.075,.035,1.60),(.045,.075,.145),.03)); s.E((0,.075,1.60),(.095,.06,.16),.03)
    folds(s,.085,.016,.05,1.18,.8,.05,.24,1.4,.35); s.u(s.box((0,0,.0),(.29,.25,.035),.01),.004); return s
def yard(lite,W1,W2):
    """paved terrace the church stands on: three steps along the front, a planted bank with a statue on the side of the priests' house, a low white fence under the old zelkova"""
    from masonry import forecourt
    from landmarks import solid
    lay=[(rect_(-5.6,5.6,-30.4,-20.5),'greypaver'),(rect_(6.5,19.,-30.4,-20.5),'greypaver')]+[(rect_(-17,-8.8,y,y+.35),'slate') for y in(-20.6,-4.9,10.9,26.4)]
    S=forecourt(YARD,FALL,lay,'granite',3.1)[0]; g=S.g('b'); x0,x1,y0=-17.,15.5,-30.5
    for i in range(3): H.ashlar(g,np.eye(4),x0,x1,y0-.37*(i+1),y0-.37*i,LANE-.3,-.40-.185*i,G,G)
    H.ashlar(g,np.eye(4),x0,x1,y0,y0+.42,-.9,-.385,G,G)
    q=np.array([(-10.,-31.7),(15.,-31.7),(13.5,-43.5),(-5.5,-43.5)]); g.add(np.array([(*v,LANE+.045) for v in q[::-1]]),[[0,1,2,3]],[[tuple(v) for v in q[::-1]]],I['aggregate'],.5)
    # bank beside the lane: a trough with an open book of black stone, rocks along the foot
    H.ashlar(g,np.eye(4),-18.8,-17.,-31.95,-31.5,LANE-.3,-.10,G,G); H.ashlar(g,np.eye(4),-18.35,-17.35,-31.4,-30.95,-.4,.08,G,G); [H.ashlar(g,np.eye(4),*v,LANE-.3,z,G,G) for v,z in(((-18.95,-18.75,-31.95,33.),LANE+.28),)]
    c=(-17.85,-31.2); F=T((c[0],c[1],.08))@T(rx=np.radians(-14))
    for e in(-1,1):
        u=np.linspace(0,.56,5); y=.05*np.sin(u/.56*np.pi)-.0; z=.72+.05*np.sin(u/.56*np.pi*.9)
        for i in range(4): a=[(e*u[i],-y[i]-.05,0),(e*u[i+1],-y[i+1]-.05,0),(e*u[i+1],-y[i+1]-.05,z[i+1]),(e*u[i],-y[i]-.05,z[i])]; a=a if e>0 else [a[1],a[0],a[3],a[2]]; quad(g,F,*a,'blackmetal'); quad(g,F,*[(p[0],.09,p[2]) for p in (a[1],a[0],a[3],a[2])],'blackmetal'); quad(g,F,a[3],a[2],(a[2][0],.09,a[2][2]),(a[3][0],.09,a[3][2]),'blackmetal')
        if not lite: [box(g,(e*.29,-.112,.62-.085*k),(.34-.05*(k%3),.004,.022),0,I['edgewhite'],T=F) for k in range(6)]
    # statues on their pedestals
    n=1800 if lite else 15000
    for s,x,y,z,w,h,k,m,rz in((W1,-17.7,-27.6,-.15,1.10,2.15,2.05/1.75,'white',-.10),(W2,24.,-15.5,-.15,.95,1.9,1.55/1.75,'white',-.5)):
        a,b=w/2,w/2-.05; V=[(x+i*a,y+j*a*.9,z-.6) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x+i*b,y+j*b*.9,z+h) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; g.add(np.array(V),[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],None,I[G],.5); H.ashlar(g,np.eye(4),x-b*.82,x+b*.82,y-b*.74,y+b*.74,z+h,z+h+.17,G,G)
        g.merge(solid(s,1.,m,n),T((x,y,z+h+.17),s=k,rz=rz))
    hoops(g,[(10.6,-13.4),(14.3,-20.3),(18.5,-23.1)],lite); hoops(g,[(-16.8,-14.),(-16.8,-6.2)],lite); hoops(g,[(-16.8,-.6),(-16.8,30.)],lite)
    for i in range(6): x,y=-16.0,-22.6+1.45*i; z=lie(y); lathe(g,[(.26,z),(.30,z+.06),(.28,z+.12),(.50,z+.52),(.55,z+.56),(.55,z+.66),(.47,z+.66),(.47,z+.58)],8 if lite else 14,I['limestone'],c=(x,y,0),cap=False); lathe(g,[(.47,z+.58),(.40,z+.80),(.22,z+.92),(0,z+.95)],8,I['lawn'],c=(x,y,0))
    for x,y,z in((-18.,-23.5,-.6),(-18.,-9.,-.6),(-18.,8.,-.6),(-18.,24.,-.6),(16.8,-11.5,-.15)): lamppost(g,x,y,z,lite,np.pi/2 if x<0 else .5)
    for x,y in((-5.4,-46.5),(-7.4,-46.2),(4.7,-47.8),(6.7,-47.5)): H.ashlar(g,np.eye(4),x-.28,x+.28,y-.28,y+.28,LANE-.4,LANE+2.1,G,G); H.ashlar(g,np.eye(4),x-.36,x+.36,y-.36,y+.36,LANE+2.1,LANE+2.28,G,G)
    return S
def rect_(a,b,c,d): return [(a,c),(b,c),(b,d),(a,d)]
def yard_(): a,b=saint(),saint(False); return yard(True,a,b),yard(False,a,b),[pt('balustrade5',12.6,-17.2,.45),pt('jesus',-17.7,-28.,3.6)]
MAKE={'jeondong':jeondong_,'priests_house':lambda:(priests_house(True),priests_house(),[pt('veranda',-7.92,-6.8,8.2),pt('balcony',0,-8.6,7.3),pt('dormer',0,-5.2,12.2)]),'jeondong_yard':yard_}
'''
t=t.replace("pt('balustrade5',12.6,-17.2,.45),pt('jesus',-17.7,-28.,3.6)","")
open(p,'w').write(t)
P='../../src/pages/place/tour3d/diorama/'
q=open('parts.py').read(); q=q.replace("'oldcopper']","'oldcopper','churchbrick','lilacwood']"); open('parts.py','w').write(q)
q=open(P+'palette.ts').read(); q=q.replace("oldcopper: 24,","oldcopper: 24, churchbrick: 17,",1).replace("oldcopper: [84, 100, 93],","oldcopper: [76, 86, 84], churchbrick: [130, 82, 70], lilacwood: [138, 144, 158],",1); i=q.index('ocherbrick: 1,'); q=q[:i]+'churchbrick: 1, '+q[i:]; open(P+'palette.ts','w').write(q)
q=open('pack.py').read(); q=q.replace("'rosebrick','ashbrick',","'rosebrick','ashbrick','churchbrick',",1); open('pack.py','w').write(q)
