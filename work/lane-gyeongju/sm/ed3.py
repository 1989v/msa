s=open('seomun.py').read(); assert 'def autobody' not in s
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
# ---- roofs: sails that give light, white posts and gutters
i=s.index('def vault('); j=s.index('def sidecanopy('); k=s.index('# ---------------------------------------------------------------- shops')
s=s[:i]+s[i:j].replace("'milkroof'","'arcsail'").replace("'ivorypaint'","'arcwhite'").replace("'cleanwhite'","'arcwhite'")+s[j:k].replace("'milkroof'","'nightsail'").replace("'postgrey'","'arcsteel'")+s[k:]
sub("boards=.5,spans=()):","boards=.75,spans=()):")
sub("if r.random()<boards: W=frame(c-n*s*.62+UP*(4.1+r.uniform(0,.5)),n,u*-1.,UP); k=np.random.default_rng(r.integers(1<<30)); e_=int(k.integers(1<<30)); hh=float(k.uniform(1.3,2.3)); [board(g,W@T(rz=q),0,0,.72,hh,np.random.default_rng(e_),True,up=True,deep=.08) for q in(0,np.pi)]",
"""if r.random()<boards:
                W=frame(c-n*s*.62+UP*(4.1+r.uniform(0,.5)),n,u*-1.,UP); k=np.random.default_rng(r.integers(1<<30)); e_=int(k.integers(1<<30)); hh=float(k.uniform(1.3,2.3))
                if k.random()<.22:   # a lit disc on a bracket in place of an upright board
                    for q in(0,np.pi): m_=M(); lathe(m_,[(0,0),(.52,0),(.52,.07),(0,.07)],16,I['lilacwood' if e_%2 else 'postred']); lathe(m_,[(0,.071),(.44,.071),(.44,.085),(0,.085)],16,I['rosepaint' if e_%2 else 'cleanwhite']); g.merge(m_,W@T((0,0,.5),rz=q)@T(rx=np.pi/2)); word_(g,W@T(rz=q),('떡','약','실','옷')[e_%4],0,.28,.5,'cleanwhite' if e_%2 else 'postred',y=-.10)
                else: [board(g,W@T(rz=q),0,0,.72,hh,np.random.default_rng(e_),True,up=True,deep=.08) for q in(0,np.pi)]""")
sub("c=G(L*t)+UP*(h-2.7); W=frame(c,n*-1,u,UP); bx(g,(0,0,0),(w*.92,.03,.86),'arcwhite',W)","c=G(L*t)+UP*(h-2.7); W=frame(c,n*-1,u,UP); bx(g,(0,0,0),(w*.92,.03,.98),'skycloth',W)")
i=s.index("            for f in(1,-1): V=W@T(rz=0 if f>0"); j=s.index("            [rod(g,c+n*s*w*.46+UP*.4")
s=s[:i]+"            for f in(1,-1): V=W@T(rz=0 if f>0 else np.pi); bx(g,(0,-.02,0),(w*.60,.02,.96),'arcwhite',V); [bx(g,(w*.40+.16*q,-.02,0),(.09,.02,.9),'skypaint',V) for q in(0,1,2)]; lathe_=M(); lathe(lathe_,[(0,0),(.30,0),(.30,.02),(0,.02)],12,I['ringorange']); g.merge(lathe_,V@T((-w*.36,-.03,0),rx=np.pi/2)); word_(g,V,'불조심',0,-.02,.42,'postred',y=-.035,wide=1.25); word_(g,V,'시장 안전',0,-.40,.24,'navy',y=-.035,wide=1.3)\n"+s[j:]
# flat letters, one sheet to a stroke
sub("# ---------------------------------------------------------------- the white roofs over the streets","""def word_(g,W,text,x,z,e,ink,y=0.,wide=1.12,t=.13):
    \"\"\"letters e high painted on the plane y of W, the middle of the row at x and its foot at z\"\"\"
    for i,c in enumerate(text):
        if c==' ': continue
        for s_ in glyph(c):
            P=(A_(s_)-[.5,0])*[e*.92,e]+[x+(i-(len(text)-1)/2)*e*wide,z]
            for p,v in zip(P[:-1],P[1:]): u=(v-p)/max(float(np.linalg.norm(v-p)),1e-6)*t*e/2; k=A_([-u[1],u[0]]); quad(g,put_(W,[(a,y,b) for a,b in(p-u-k,v+u-k,v+u+k,p-u+k)]),ink)
# ---------------------------------------------------------------- the white roofs over the streets""")
# ---- shops: lit walls behind the goods, navy awnings, large boards over the ground storey
sub("m=('postred','boomyellow','tarpblue','postgreen','rosecloth','cleanwhite','tarpblue','discream')[int(k.integers(8))]","m=('postred','boomyellow','awnnavy','postgreen','rosecloth','cleanwhite','awnnavy','discream')[int(k.integers(8))]")
sub("        elif fine:\n            bx(g,(x,-.03,low-.62)","        elif fine:\n            pane(g,W,x-w/2+.16,x+w/2-.16,.1,low-.4,'arcwall',y=.005); bx(g,(x,-.03,low-.62)")
sub("def shop(g,q,h,n,wall,top,fine,r,fronts=(),z=0.,low=3.2,over=None):","LITWALL=dict(creampaint='arcwall',ivorypaint='arcwall',wallwhite='arcwhite',wallpale='arcwhite',stonepanel='arcwhite')\ndef shop(g,q,h,n,wall,top,fine,r,fronts=(),z=0.,low=3.2,over=None,under=0.,tiled=()):")
sub('a roof as seen from the air. top:','a roof as seen from the air. under: height up to which the sides with shops stand beneath a white roof; tiled: sides clad in pale tiles, with wide windows and one long board. top:')
sub("""W=wall_(a,b,z); f=i in fronts; side(g,a,b,z+(low if f else -.4),z+h,wall,rnd=.35+.4*((i*7+int(h*10))%5)/5)
        if f: front(g,W,L,low,fine,r)
        if n>1 and L>3: windows""","""W=wall_(a,b,z); f=i in fronts; rw=.35+.4*((i*7+int(h*10))%5)/5; hu=min(h,under) if f and under else 0.
        if hu>low: side(g,a,b,z+low,z+hu,LITWALL.get(wall,wall),rnd=rw)
        side(g,a,b,z+(max(low,hu) if f else -.4),z+h,wall,rnd=rw) if h>hu else None
        if f: front(g,W,L,low,fine,r)
        if i in tiled: tilefront(g,W,L,low,h,n,fine,r,i+int(h*10)); continue
        if f and hu>low+2.6 and L>4:   # large boards between the windows
            m=int(L/3.9); k=np.random.default_rng(r.integers(1<<30)); [board(g,W,L/2+(e-(m-1)/2)*3.9,low+2.15,3.3,k.uniform(1.3,2.0),np.random.default_rng(k.integers(1<<30)),fine,y=-.10,deep=.12) for e in range(m) if k.random()<.42]
        if n>1 and L>3: windows""")
sub("""def shops(rows,seed=5):
    \"\"\"blocks of shops, see shop. rows: [outline, height, storeys, wall, top, sides with shops]\"\"\"""","""def tilefront(g,W,L,low,h,n,fine,r,seed):
    \"\"\"front on a main road: pale tiles in courses, wide windows, one long yellow or dark board, a striped awning with warm lamps under it\"\"\"
    fh=(h-low-.5)/max(1,n-1); m=max(1,int(round(L/4.6))); gp=L/m
    if fine: [bx(g,(L/2,-.004,z),(L,.014,.022),'sheetgrey',W) for z in np.arange(low+.9,h,.62)]; [bx(g,(x,-.004,(low+.8+h)/2),(.022,.014,h-low-.8),'sheetgrey',W) for x in np.arange(.9,L,.93)]
    for s in range(n-1):
        zc=low+.95+fh*(s+.52)
        for i in range(m):
            x=gp*(i+.5); w=gp-1.2; bx(g,(x,-.05,zc),(w+.16,.10,1.62),'postgrey',W); pane(g,W,x-w/2,x+w/2,zc-.72,zc+.72,'bayglass',y=-.11,rnd=r.random(),cell=(w/3,1.44)); fine and [bx(g,(x+w*(e-1)/3-w/6,-.13,zc),(.05,.04,1.44),'sheetgrey',W) for e in(1,2)]; fine and (i+s)%2 and bx(g,(x+w*.3,-.30,zc-1.05),(.85,.36,.58),'cleanwhite',W)
    c,ink=(('yellow','blackmetal'),('blackmetal','cleanwhite'),('cleanwhite','navy'),('boomyellow','maroon'))[seed%4]; t=('카스테라 어묵','떡 만두','이불 커튼','약초 인삼','양말 모자')[seed%5]; bx(g,(L/2,-.22,low+.42),(L*.96,.42,1.15),c,W,.6); fine and word_(g,W,t,L/2,low+.08,.72,ink,y=-.445,wide=1.2)
    a=('discream','postred','discream','awnnavy')[seed%4]; k=max(2,int(L/.55)) if fine else 1
    for i in range(k): x0,x1=L*.02+L*.96*i/k,L*.02+L*.96*(i+1)/k; twin(g,put_(W,[(x0,-.4,low-.20),(x1,-.4,low-.20),(x1,-2.1,low-.78),(x0,-2.1,low-.78)]),a if i%2 or not fine else ('honeypanel' if a=='discream' else a),.6)
    fine and [lathe(g,[(0,-.10),(.10,0),(0,.10)],7,I['ledline'],c=put_(W,(x,-1.5,low-.95)),cap=False) for x in np.arange(.8,L-.4,1.5)]
def shops(rows,seed=5,under=0.,tiled=()):
    \"\"\"blocks of shops, see shop. rows: [outline, height, storeys, wall, top, sides with shops]; tiled: [row, side] of fronts on a main road\"\"\"""")
sub("for q,h,n,wall,top,f in rows: shop(g,q,h,n,wall,top,fine,np.random.default_rng(r.integers(1<<30)),f)","for j,(q,h,n,wall,top,f) in enumerate(rows): shop(g,q,h,n,wall,top,fine,np.random.default_rng(r.integers(1<<30)),f,under=under,tiled=[b for a,b in tiled if a==j])")
# ---- stalls
sub("def awning(fine,mat='tarpblue'):","def awning(fine,mat='awnnavy'):")
sub("    if k=='c':\n        P=CLOTH[v%4];","    if k in'cC':\n        P=CLOTH[v%4 if k=='c' else (0,2,0,1)[v%4]];")
sub("""    elif k=='b':
        bx(m,(0,.25,.18)""","""        if k=='C':   # rail after rail up to the eave, close together
            for p in m.v: p[:,2]*=np.where(p[:,2]>.9,1.135,1.); p[:,0]*=1.055
            if fine: [bx(m,(x,-.875,.70),(.24,.012,.17),'cleanwhite') for x in(-.95,-.3,.35,1.)]
    elif k=='K':   # the stand that closes a corner: a low table of folded clothes with price cards, a bright waistcoat above it
        bx(m,(0,-.30,.30),(1.25,.9,.52),'navy'); P=CLOTH[0]
        for i in range(5 if fine else 2): n=5 if fine else 2; h=r.uniform(.10,.24); bx(m,(-.55+1.1*(i+.5)/n,-.30,.56+h/2),(1.1/n*.9,.7,h),P[int(r.integers(7))],rnd=r.random())
        R((0,.22,0),(0,.22,2.74)); [hung(m,x,.10,z,.42,h,c,0,r) for x,z,h,c in((-.24,2.68,.80,'blackmetal'),(.24,2.68,.80,'slateviolet'),(-.22,1.80,.80,'navy'),(.22,1.80,.80,'blackmetal'),(0,2.66,.74,'limepaint'))]
        if fine: [bx(m,(x,-.76,.64),(.24,.012,.17),'cleanwhite') for x in(-.42,-.06,.34)]
    elif k=='b':
        bx(m,(0,.25,.18)""")
# ---- the lot
i=s.index('def netlot('); j=s.index('# ---------------------------------------------------------------- the rebuilt block'); N=s[i:j]
def nub(a,b):
    global N
    assert N.count(a)==1,a; N=N.replace(a,b)
nub("h=8.6,low=2.9,shelf=1.35","h=9.35,low=2.78,shelf=1.5"); nub("with a shelf over the stands","with an eave of ribbed sheet over the stands that turns the corners, lit by tubes")
nub("bx(g,(L/2,-shelf/2,low+.05),(L,shelf,.10),'wallpale',W); bx(g,(L/2,-shelf,low+.02),(L,.12,.22),'sheetgrey',W);","E=[(0,0,low+.42),(L,0,low+.42),(L+shelf,-shelf,low+.05),(-shelf,-shelf,low+.05)]; twin(g,put_(W,E),'arcwhite',.5); beam(g,put_(W,E[3]),put_(W,E[2]),.07,.16,'sheetgrey'); beam(g,put_(W,(-shelf*.5,-shelf*.5,low-.06)),put_(W,(L+shelf*.5,-shelf*.5,low-.06)),.07,.05,'arcsteel');")
nub("if fine and i%2==0: bx(g,(x,-shelf*.55,low-.03),(1.1,.10,.05),'ledline',W); rod(g,put_(W,(x,-.02,low+.9)),put_(W,(x,-shelf+.05,low+.1)),.02,'postgrey',3)","if fine: bx(g,(x,-shelf*.5,low-.10),(1.25,.09,.045),'ledline',W); [beam(g,put_(W,(x+e,-.02,low+.40)),put_(W,(x+e,-shelf,low+.03)),.05,.05,'arcwhite') for e in(0,.62,1.24) if x+e<L]; i%2 or rod(g,put_(W,(x,-.02,low+1.2)),put_(W,(x,-shelf+.05,low+.12)),.02,'postgrey',3)")
nub("quad(g,(V-W[:3,1]*-.03)","quad(g,(V-W[:3,1]*-.06)"); s=s[:i]+N+s[j:]
# ---- cars
sub("""        for k,mt in CARS: c=M(); car(mt,False)(c); S.lib[k]=('m',c)
""","""        for e,(k,_) in enumerate(CARS): c=M(); autobody(c,'s' if e==2 else 'c',(0,1,2,5)[e],fine); S.lib[k]=('m',c)
"""); sub("        from seabridge import CARS,car\n        r=np.random.default_rng(6)","        from seabridge import CARS\n        r=np.random.default_rng(6)")
i=s.index('def roadcars('); j=s.index('def streetfloor('); s=s[:i]+'''def autobody(m,kind,k,fine=1):
    """car standing on z=0 with its nose at +x, its body and cabin rounded in both directions. kind: c saloon, s high estate car, t cab-over truck with an open bed. k: number of its colour (0 white, 1 silver, 2 grey, 3 black, 4 navy, 5 red, 6 blue, 7 beige)"""
    c=I['autopaint']; r=(k+.5)/8; kb=dict(rnd=r); F=lambda Q,f=False:grid(m,A_(Q,),c,smooth=True,rnd=r,flip=f)
    def wheel(x,w,R=.33):
        for s in(-1,1): W=T((x,s*w,R),rx=np.pi/2 if s<0 else -np.pi/2); t=M(); n=14 if fine else 8; lathe(t,[(R*1.16,-.01),(0,-.01)],n,I['blackmetal'],cap=False); lathe(t,[(R*.98,-.02),(R,.02),(R*.94,.045),(R*.70,.05)],n,I['jetgrey'],cap=False); lathe(t,[(R*.70,.05),(R*.62,.03),(R*.22,.055),(0,.055)],n if not fine else 10,I['zincsteel'],smooth=False,cap=False); m.merge(t,W)
    if kind=='t':
        w=.84; P=[(.92,.50),(2.34,.50),(2.47,.62),(2.50,.98),(2.38,1.30),(2.16,1.86),(2.02,1.96),(1.06,1.96),(.92,1.86)]
        Q=[]
        for y,k_ in((-w,.90),(-w,1.),(w,1.),(w,.90)): pass
        X=A_(P); mid=A_([1.66,1.2]); ring=[np.c_[mid[0]+(X[:,0]-mid[0])*q,np.full(len(X),y),mid[1]+(X[:,1]-mid[1])*q] for y,q in((-w,.90),(-w+.03,.97),(-w+.10,1.),(w-.10,1.),(w-.03,.97),(w,.90))]; G=A_([[v for v in R]+[R[0]] for R in ring]); grid(m,G,c,smooth=True,rnd=r,flip=True)
        for R,f in((ring[0],1),(ring[-1],-1)): m.add(R,[list(range(len(R)))[::f]],None,c,r)
        gl=lambda V:twin(m,V,'bayglass',.5); gl([(2.395,-.70,1.30),(2.395,.70,1.30),(2.185,.64,1.84),(2.185,-.64,1.84)]); [gl([(1.12,s*.852,1.24),(2.18,s*.852,1.24),(2.02,s*.80,1.80),(1.12,s*.80,1.80)]) for s in(-1,1)]; gl([(.905,-.6,1.3),(.905,.6,1.3),(.905,.6,1.75),(.905,-.6,1.75)])
        bx(m,(2.46,0,.72),(.10,1.2,.16),'blackmetal'); [bx(m,(2.43,s*.66,.78),(.12,.24,.20),'cleanwhite') for s in(-1,1)]; bx(m,(2.40,0,.52),(.20,1.66,.18),'sheetgrey')
        bx(m,(-.05,0,.52),(4.5,.9,.16),'blackmetal'); bx(m,(-.72,0,.80),(3.15,1.70,.07),'sheetgrey'); [(bx(m,(-.72,s*.84,1.02),(3.15,.05,.38),'blue',rnd=.2),m.mat.__setitem__(slice(-6,None),[c]*6),m.rnd.__setitem__(slice(-6,None),[r]*6)) for s in(-1,1)]
        for x in(-2.27,.82): bx(m,(x,0,1.02+(.34 if x>0 else 0)),(.05,1.70,.38+(.68 if x>0 else 0)),'blue'); m.mat[-6:]=[c]*6; m.rnd[-6:]=[r]*6
        [bx(m,(-2.31,s*.62,.68),(.05,.34,.13),'postred') for s in(-1,1)]; bx(m,(-2.31,0,.66),(.03,.44,.14),'cleanwhite'); [bx(m,(2.16,s*1.02,1.38),(.10,.14,.30),'blackmetal') for s in(-1,1)]
        rr=np.random.default_rng(3); [bx(m,(x,y,.84+h/2),(.62,.72,h),q,rnd=rr.random()) for x in(-1.85,-1.15,-.45,.25) for y,h,q in((-.38,rr.uniform(.25,.62),('ochrepanel','honeypanel','cleanwhite')[int(rr.integers(3))]),(.38,rr.uniform(.25,.62),('ochrepanel','navy','discream')[int(rr.integers(3))]))]
        wheel(1.72,.70,.34); wheel(-1.35,.70,.34); return m
    e,w=(2.34,.915) if kind=='c' else (2.30,.94); up=0. if kind=='c' else .20
    st=[(-1.,.66,.84,.46),(-.975,.80,.95,.32),(-.90,.95,1.01,.24),(-.62,1.,.99,.19),(-.15,1.,.96,.18),(.30,1.,.93,.18),(.56,.99,.90,.19),(.80,.94,.80,.21),(.93,.84,.69,.26),(.985,.66,.60,.36),(1.,.50,.54,.42)]
    if kind=='s': st=[(x,q,z+up*(1. if x<.35 else .9),b+.05) for x,q,z,b in st]
    sec=lambda q,z,b:[(-q*.90,b),(-q*.985,b+(z-b)*.30),(-q,b+(z-b)*.62),(-q*.975,z-.10),(-q*.90,z-.025),(-q*.55,z+.012),(0,z+.022)]; Q=[]
    for x,q,z,b in st: h=sec(q*w,z,b); h=h+[(-y,zz) for y,zz in h[::-1][1:]]; Q.append([(x*e,y,zz) for y,zz in h])
    F(Q); m.add(A_(Q[0]),[list(range(len(Q[0])))],None,c,r); m.add(A_(Q[-1]),[list(range(len(Q[-1])))[::-1]],None,c,r); bx(m,(0,0,.24+up*.2),(e*1.86,w*1.72,.16),'blackmetal')
    belt=.965+up; top=(1.44 if kind=='c' else 1.68); x0,x1,x2,x3=((-.70,-.36,.10,.50) if kind=='c' else (-.93,-.78,.10,.46)); x0,x1,x2,x3=[v*e for v in(x0,x1,x2,x3)]; yb,yt=w*.84,w*.655
    arch=lambda x,y,z:[(x,-y,z-.075),(x,-y*.90,z-.022),(x,-y*.45,z+.006),(x,0,z+.014),(x,y*.45,z+.006),(x,y*.90,z-.022),(x,y,z-.075)]
    R=[arch(x1,yt,top-.03),arch(x1*.55+x2*.45,yt*1.01,top+.005),arch(x2,yt*.99,top-.02)]; F(R)
    fa=[(x3,-yb*.96,belt-.045),(x3+.10,-yb*.5,belt-.03),(x3+.13,0,belt-.025),(x3+.10,yb*.5,belt-.03),(x3,yb*.96,belt-.045)]; fb=[(x2+.02,-yt*.95,top-.06),(x2+.04,-yt*.5,top-.022),(x2+.05,0,top-.012),(x2+.04,yt*.5,top-.022),(x2+.02,yt*.95,top-.06)]; grid(m,A_([fb,fa]),I['bayglass'],smooth=True,rnd=.5)
    ra=[(x0,-yb*.93,belt+.03),(x0-.08,-yb*.5,belt+.04),(x0-.10,0,belt+.045),(x0-.08,yb*.5,belt+.04),(x0,yb*.93,belt+.03)]; rb=[(x1-.02,-yt*.95,top-.07),(x1-.03,-yt*.5,top-.034),(x1-.035,0,top-.024),(x1-.03,yt*.5,top-.034),(x1-.02,yt*.95,top-.07)]; grid(m,A_([ra,rb]),I['bayglass'],smooth=True,rnd=.5)
    for s in(-1,1):
        V=[(x0+.16,s*yb,belt-.01),(x3-.10,s*yb,belt-.03),(x2+.02,s*(yt+.012),top-.085),(x1+.05,s*(yt+.012),top-.085)]; m.add(A_(V),[[0,1,2,3][::-s]],None,I['bayglass'],.5)
        for a,b,q in((V[1],V[2],.045),(V[0],V[3],.085 if kind=='c' else .07),(((x0+x3)/2+.12,s*(yb+.004),belt-.01),((x1+x2)/2+.10,s*(yt+.016),top-.09),.032)): n0=len(m.mat); beam(m,a,b,q*1.7,q*.9,'cleanwhite'); m.mat[n0:]=[c]*(len(m.mat)-n0); m.rnd[n0:]=[r]*(len(m.rnd)-n0)
        n0=len(m.mat); bx(m,(x3-.22,s*(w+.07),belt+.02),(.12,.20,.13),'cleanwhite'); m.mat[n0:]=[c]*(len(m.mat)-n0); m.rnd[n0:]=[r]*(len(m.rnd)-n0)
        bx(m,(e*.905,s*w*.66,.68+up*.8),(.20,.34,.12),'cleanwhite',T((0,0,0)),.9); bx(m,(-e*.955,s*w*.62,.84+up*.9),(.13,.44,.13),'postred',rnd=.7)
        if fine: [bx(m,(x,s*(w*.992),.80+up),(.16,.03,.03),'zincsteel') for x in(-.34*e,.10*e)]; [bx(m,(x,s*(w*.996),.62+up*.6),(.012,.012,.56),'blackmetal') for x in(-.10*e,.33*e)]
    bx(m,(e*.985,0,.50+up*.6),(.06,.84,.16),'blackmetal'); bx(m,(-e*.995,0,.62+up*.5),(.05,.44,.11),'cleanwhite'); bx(m,(-e*.985,0,.86+up*.9),(.05,.84,.035),'postred'); wheel(-.60*e,w*.93,.325+up*.15); wheel(.63*e,w*.93,.325+up*.15); return m
def roadcars(at):
    """cars on a road, each at [x, y, height, heading in degrees, kind]: c saloon, v high estate car, t small truck with an open bed"""
    S=H.Scene(); S.g('b'); A={}; tint=dict(c=(0,0,1,3,2,0,5,4),v=(0,2,3,1),t=(6,6,0))
    for i,(x,y,z,a,k) in enumerate(at): A.setdefault((k,tint[k][(i*5+i//3)%len(tint[k])]),[]).append(T((x,y,z),rz=np.radians(a)))
    for (k,n),v in A.items(): m=M(); autobody(m,dict(c='c',v='s',t='t')[k],n); S.lib[f'rc-{k}{n}']=('m',m); S.put(f'rc-{k}{n}',v)
    return S,None,[]
def roadposts(lamps=(),arms=()):
    """along a road: lamp posts with one arm, [x, y, height of the ground, heading of the arm in degrees], and a post whose long arm holds a board of lights over the lanes"""
    S=H.Scene(); g=S.g('b'); m=M(); Q=[(0,0,0),(0,0,7.2),(.25,0,8.1),(.9,0,8.55),(2.1,0,8.7)]; [rod(m,a,b,q,'sheetgrey',7) for a,b,q in zip(Q[:-1],Q[1:],(.09,.07,.06,.05))]; lathe(m,[(.16,0),(.16,.5),(.09,.6)],8,I['sheetgrey'],cap=False); bx(m,(2.35,0,8.68),(.75,.26,.10),'sheetgrey'); bx(m,(2.38,0,8.62),(.55,.18,.03),'ledline'); S.lib['roadlamp']=('m',m); lamps and S.put('roadlamp',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in lamps])
    for x,y,z,a,l in arms:
        W=T((x,y,z),rz=np.radians(a)); P=lambda *p:put_(W,p); rod(g,P(0,0,-.1),P(0,0,7.6),.17,'sheetgrey',10); rod(g,P(0,0,6.6),P(l,0,6.9),.10,'sheetgrey',8); rod(g,P(0,0,7.5),P(l*.45,0,6.8),.05,'sheetgrey',6)
        for q in(0,np.pi): V=W@T((l*.60,0,0),rz=q); bx(g,(0,-.16,6.1),(l*.66,.18,.92),'blackmetal',V); word_(g,V,'안전운행',0,5.76,.62,'limepaint',y=-.26,wide=1.5,t=.15)
    return S,None,[]
'''+s[j:]
sub("roadcars=roadcars,","roadcars=roadcars,roadposts=roadposts,"); sub("I['tarpblue']","I['awnnavy']",2)
open('seomun.py','w').write(s)
