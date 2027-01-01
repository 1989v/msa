# ---------------------------------------------------------------- the south mouth of the market, seen from the road along the stream
def loft(m,secs,mat,rnd=.5,n=10,p=2.6):
    """smooth body along x. secs: [x, half width, foot, top]; p: how square its cross section is"""
    a=np.linspace(0,2*np.pi,n+1); f=lambda v:np.sign(v)*np.abs(v)**(2/p); s=[secs[0][:1]+[.001,(secs[0][2]+secs[0][3])/2,(secs[0][2]+secs[0][3])/2],*secs,secs[-1][:1]+[.001,(secs[-1][2]+secs[-1][3])/2,(secs[-1][2]+secs[-1][3])/2]]
    grid(m,np.stack([np.c_[np.full(n+1,x),y*f(np.cos(a)),(z0+z1)/2+(z1-z0)/2*f(np.sin(a))] for x,y,z0,z1 in s]),I[mat],smooth=True,rnd=rnd,flip=True)
def wire(g,a,b,d=.4,r=.012,n=9,mat='blackmetal'):
    """cord that hangs d below the straight line from a to b"""
    a,b=A_(a),A_(b); t=np.linspace(0,1,n)[:,None]; P=a+(b-a)*t-UP*d*4*t*(1-t); [rod(g,p,q,r,mat,3) for p,q in zip(P[:-1],P[1:])]
def sheet2(g,P,mat,to,rnd=.5,gap=.012):
    """cloth seen from both sides. P: rows of points, to: the way its face looks"""
    P=A_(P); to=A_(to); face(g,P,mat,to,smooth=True,rnd=rnd); face(g,P-to/np.linalg.norm(to)*gap,mat,-to,smooth=True,rnd=rnd)
def oldwindow(g,W,x,z,w,h,fine,r,blind=.6,trim='sootframe',lights=4):
    """window of a worn office floor: a thin grimy frame, four lights, behind them dull blinds, each let down as far as its user liked or rolled up under the lintel"""
    pane(g,W,x-w/2,x+w/2,z-h/2,z+h/2,'bayglass',y=-.02,rnd=r.random(),cell=(w/lights,h)); k=np.random.default_rng(r.integers(1<<30)); t_=k.random()
    for s in(-1,1): bx(g,(x+s*(w/2+.045),-.05,z),(.09,.11,h+.18),trim,W,t_)
    bx(g,(x,-.05,z+h/2+.045),(w,.11,.09),trim,W,t_); bx(g,(x,-.09,z-h/2-.05),(w+.28,.20,.08),trim,W,t_)
    for i in range(lights if fine else 2):
        m=lights if fine else 2; x0,x1=x-w/2+w*(i+.03)/m,x-w/2+w*(i+.97)/m; q=k.random()/blind
        if q<1: u=h*(.10 if q<.22 else k.uniform(.30,.60) if q<.80 else .94); pane(g,W,x0,x1,z+h/2-u,z+h/2,'rustblind',y=-.026,rnd=.2+.6*k.random()); fine and bx(g,((x0+x1)/2,-.034,z+h/2-u),(x1-x0,.022,.07 if q<.22 else .025),'rustblind',W,.2)
    if fine: [bx(g,(x-w/2+w*i/lights,-.045,z),(.045,.05,h),trim,W,t_) for i in range(1,lights)]; [bx(g,(x-w/2+w*(i+.5)/lights,-.034,z+(h/2-.02)*s),(w/lights,.03,.04),trim,W,t_) for i in range(lights) for s in(-1,1)]
def outunit(g,W,x,z,fine,two=False):
    """outdoor part of an air conditioner on brackets, its pipe led into the wall"""
    h=1.12 if two else .58; w=.84; bx(g,(x,-.36,z+h/2),(w,.32,h),'sootframe',W,.9); [bx(g,(x+s*w*.34,-.27,z-.03),(.04,.50,.05),'zincsteel',W) for s in(-1,1)]
    if fine:
        for c in((.29,.83) if two else (.29,)): disc(g,W,x-.09,-.525,z+c,.235,.02,'blackmetal',12); [bx(g,(x-.09,-.545,z+c+e),(.44*np.sqrt(max(0,1-(e/.23)**2)),.008,.012),'sootframe',W) for e in(-.15,-.05,.05,.15)]; disc(g,W,x-.09,-.55,z+c,.06,.01,'sootframe',8)
        P=put_(W,[(x+w*.36,-.20,z+.10),(x+w*.60,-.10,z+.16),(x+w*.64,-.04,z+h+.25)]); [rod(g,p,q,.022,'mutewhite',4) for p,q in zip(P[:-1],P[1:])]
def oldcanopy(g,W,x0,x1,z,fine,out=1.5,drop=.55,mat='oldawning',seed=0):
    """awning of tired cloth over a shop: it hangs down between its ribs and its flap ends unevenly"""
    r=np.random.default_rng(seed); m=max(1,int(round((x1-x0)/1.25))); nx=m*(4 if fine else 1)+1; ny=5 if fine else 2; X=np.linspace(x0,x1,nx); t=np.linspace(0,1,ny); hang=np.abs(np.sin(np.pi*(X-x0)/(x1-x0)*m))*r.uniform(.6,1.3,nx); V=A_([[(x,-.06-out*v,z-drop*v-.11*h*np.sin(np.pi*(.12+.80*v))) for v in t] for x,h in zip(X,hang)]); V=put_(W,V.reshape(-1,3)).reshape(nx,ny,3); o=put_(W,(0,-1,.0))-put_(W,(0,0,0)); sheet2(g,V,mat,o*.3+UP,.5)
    F=V[:,-1]; E=F-UP*(.17+.07*hang+r.uniform(0,.05,nx))[:,None]+o*.02; sheet2(g,np.stack([F,E],1),mat,o,.35)
    if fine: [rod(g,put_(W,(x,-.06,z-.02)),put_(W,(x,-.06-out,z-drop-.02)),.016,'zincsteel',4) for x in np.linspace(x0,x1,m+1)]; rod(g,put_(W,(x0,-.06-out,z-drop-.02)),put_(W,(x1,-.06-out,z-drop-.02)),.018,'zincsteel',4); [rod(g,put_(W,(x,-.05,z-drop-.55)),put_(W,(x,-.02-out*.8,z-drop*.8-.04)),.014,'zincsteel',4) for x in(x0+.05,x1-.05)]
def shutter(g,W,x0,x1,z,fine):
    """roller shutter let down, its case above it"""
    n=int(z/.17) if fine else 1; [bx(g,((x0+x1)/2,.03,(z-.3)*(i+.5)/n),(x1-x0,.05,(z-.3)/n*(.90 if fine else 1)),'oldshutter',W,.35+.25*((i*7)%3)) for i in range(n)]; bx(g,((x0+x1)/2,-.02,z-.15),(x1-x0,.26,.30),'oldshutter',W,.8)
def roadshops(rows):
    """shops of the old brick houses along the road, pushed out over the pavement. rows: dicts of a and b ends of the front from the left to the right, low height of the rooms, out how far they stand before the wall, seed, words, awn [from, to, cloth] along the front"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); K=Shop(S)
        for b_ in rows:
            p,q=A_(b_['a']),A_(b_['b']); L=float(np.linalg.norm(q-p)); d=b_.get('out',.9); low=b_.get('low',2.75); V=wall_(p,q); W=V@T((0,-d,0)); s=b_['seed']; top=low+1.06; laneshop(g,W,L,low,fine,np.random.default_rng(s),K,d-.06,3.3); signs(g,W,L,low+.54,.96,fine,np.random.default_rng(s+1),b_.get('words',CLOTH),3.3,-.14)
            quad(g,put_(W,[(0,0,top),(L,0,top),(L,d,top+.10),(0,d,top+.10)]),'sheetgrey'); [quad(g,put_(W,[(x,0,0),(x,d,0),(x,d,top+.10),(x,0,top)][::e]),'sootframe') for x,e in((0,-1),(L,1))]
            [oldcanopy(g,W,x0,x1,low-.02,fine,1.35,.45,m,s+i) for i,(x0,x1,m) in enumerate(b_.get('awn',()))]
        K.done(); out.append(S)
    return out[0],out[1],[]
def sunshade(g,x,y,cols,fine,z=2.12,r=1.32,a=0.):
    """market umbrella of eight panels, the cloth slack between its ribs"""
    n=8; t=np.linspace(0,1,5 if fine else 2); R=[(0,.58),(.35,.50),(.72,.28),(1.,0.)] if fine else [(0,.58),(1.,0.)]
    for i in range(n):
        A=a+2*np.pi*(i+t)/n; P=[[(x+r*f*np.cos(v)*(1-.045*np.sin(np.pi*s)*f),y+r*f*np.sin(v)*(1-.045*np.sin(np.pi*s)*f),z+h-.07*np.sin(np.pi*s)*f) for v,s in zip(A,t)] for f,h in R]; c=cols[i%len(cols)]; o=A_([np.cos(A.mean()),np.sin(A.mean()),1.6]); sheet2(g,P,c,o,.5); E=A_(P[-1]); sheet2(g,np.stack([E,E-UP*.13*(1-.5*np.sin(np.pi*t))[:,None]]),c,o*[1,1,0],.4)
        fine and rod(g,(x,y,z+.55),P[-1][0],.008,'zincsteel',3)
    rod(g,(x,y,.0),(x,y,z+.64),.020,'zincsteel',6 if fine else 3); turned(g,[(.26,.0),(.26,.10),(.10,.14),(.04,.16)],10 if fine else 5,'concrete',c=(x,y,0))
def mouth(a,b,w=8.,h=6.3,rise=2.2,text='광장시장에 오신 것을 환영합니다',shades=(),racks=(),words=()):
    """what hangs and stands in the mouth of a roofed street that ends at b: a long sagging banner before the edge of the roof, bulbs and round lit signs under it, and the dark an eye in the sun sees inside. shades: [x, y, panels] umbrellas with a stand of goods under them, racks: [x, y, heading] of clothes, words: [place across the street, height, ground, ink, word] of round signs"""
    a,b=A_([*a,0.]),A_([*b,0.]); L=float(np.linalg.norm(b-a)); u=(b-a)/L; n=A_([-u[1],u[0],0.]); out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); K=Shop(S); F=np.linspace(0,np.pi,17 if fine else 9); hx=w/2+.10; R=np.r_[[b+u*.10-n*hx+UP*.06],[b+u*.10-n*hx*np.cos(f)+UP*(h+rise*np.sin(f)**.88) for f in F],[b+u*.10+n*hx+UP*.06]]; c=b+u*.10+UP*3.4; m=len(R); S.g('clearglass').add(np.r_[R,[c]],[[i,m,(i+1)%m] for i in range(m)],None,I['mouthshade'],.5)
        t0,t1=-4.9,6.35; zt=lambda t:6.46-.20*np.sin(np.pi*(t-t0)/(t1-t0))-.10*np.clip(t,0,9)/6; tail=lambda t:np.clip((t-4.5)/(t1-4.5),0,1)
        cloth=lambda t,v,o=0.:b+u*(.55+.055*np.sin(t*4.3+v*1.6)*(.35+v)+.030*np.sin(t*9.7-v*2.)+.10*v+o)+n*(t+.22*tail(t)*v)+UP*(zt(t)-1.30*v*(1-.16*tail(t))-.62*tail(t)**1.6*v+.018*np.sin(t*6.1))
        T_=np.linspace(t0,t1,64 if fine else 12); V_=np.linspace(0,1,7 if fine else 2); sheet2(g,[[cloth(t,v) for v in V_] for t in T_],'cleanwhite',u,.6)
        for t,z in((t0,6.9),(t1,7.2)): rod(g,cloth(t,0.),b+n*(t+(-.5 if t<0 else .5))+UP*z,.010,'mutewhite',3); rod(g,cloth(t,1.),b-u*.2+n*(t+(-.3 if t<0 else .5))+UP*4.6,.010,'mutewhite',3)
        if fine:
            e=.60; p=.635; l=len(text); red=text.find(' ')
            for i,ch in enumerate(text):
                if ch==' ': continue
                tc=-.10+(i-(l-1)/2)*p
                for s in letter(ch):
                    Q_=(A_(s)-.5)*[e*.92,e]; D=[Q_[0]]
                    for q in Q_[1:]: k=max(1,int(np.ceil(np.linalg.norm(q-D[-1])/.11))); q0=D[-1]; D+=[q0+(q-q0)*j/k for j in range(1,k+1)]
                    for q in ribbon(D,.072*e): quad(g,[cloth(tc+x,.50-z/1.30,.022) for x,z in q],'mutered' if i<red-1 else 'mutenavy')
            [K.put('lamp',T(b+u*.24+n*t+UP*(3.02-.10*(j%3)))) for j,t in enumerate(np.arange(-3.3,3.4,.82))]; wire(g,b+u*.24-n*3.9+UP*3.55,b+u*.24+n*3.9+UP*3.5,.06,.010)
        for t,z,ground,ink,wd in words:
            W=frame(b+u*.34+n*t+UP*z,n,-u,UP); disc(g,W,0,0,0,.36,.14,ground,16 if fine else 8); fine and [flat(g,W,wd,0,0,.30,ink,y=-.072,t=.15,pitch=1.02),rod(g,put_(W,(0,0,.34)),put_(W,(0,.1,1.5)),.014,'blackmetal',4)]
        for j,(x,y,cols) in enumerate(shades):
            sunshade(g,x,y,cols,fine,2.12+.12*(j%2),1.32,.3*j); W=T((x,y,0),rz=-np.radians(0)+np.arctan2(u[1],u[0])+np.pi/2)
            bx(g,(0,.35,.36),(1.75,.80,.72),'lanewood',W)
            if fine: [K.put('w_'+k,W@T((-.62+.42*i,.18,.725),s=(.86,.80,1.))) for i,k in enumerate((('basins','packs','salad','packs'),('packs','sweets','packs','basins'))[j%2])]; [K.put('w_packs',W@T((-.62+.42*i,.52,.84),s=(.86,.70,1.))) for i in range(4)]; carton(g,-1.15,.2,0,.44,.36,.34,.3,W=W); carton(g,-1.12,.24,.34,.38,.32,.26,.7,W=W); carton(g,1.16,.3,0,.40,.38,.30,.5,W=W)
        for x,y,h_ in racks:
            W=T((x,y,0),rz=np.radians(h_)); [rod(g,put_(W,(s*.85,0,0)),put_(W,(s*.85,0,1.72)),.018,'zincsteel',5) for s in(-1,1)]; rod(g,put_(W,(-.85,0,1.70)),put_(W,(.85,0,1.70)),.018,'zincsteel',5); k=np.random.default_rng(5)
            for i in range(11 if fine else 3):
                m_=11 if fine else 3; q=-.74+1.48*(i+.5)/m_; l=k.uniform(.62,.98); v=.20 if fine else .30; c_=('mutered','gatebrown','mutegreen','mutenavy','packcream','mutered','blackmetal','muteblue')[int(k.integers(8))]; P=[[put_(W,(q+d_+.03*np.sin(3*e+i),e*v*(.55+.45*f),1.66-l*f-.10*abs(e)*(1-f))) for e in np.linspace(-1,1,5)] for d_,f in((0,0),(.03,.35),(-.02,1.))]; sheet2(g,P,c_,put_(W,(1,0,0))-put_(W,(0,0,0)),.5)
        K.done(); out.append(S)
    return out[0],out[1],[]
def mouthwires(lines,poles=(),signs_=()):
    """cords from house to house, lines: [from, to, slack, thickness]; poles: [x, y, height, heading of its crossbar]; signs_: [x, y, heading, words] of blue road signs on a post"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for a,b,d,r in lines: wire(g,a,b,d,r,13 if fine else 5)
        for x,y,h,a in poles:
            W=T((x,y,0),rz=np.radians(a)); lathe(g,[(.17,0),(.155,2.),(.11,h)],9 if fine else 5,I['concrete'],c=(x,y,0)); [bx(g,(0,0,z),(1.9,.09,.09),'zincsteel',W) for z in(h-.35,h-1.15)]; turned(g,[(.20,h-2.9),(.24,h-2.85),(.24,h-2.05),(.20,h-2.0),(0,h-1.98)],12 if fine else 6,'sootframe',c=put_(W,(.42,0,0))); fine and [turned(g,[(.05,z+.05),(.07,z+.08),(.05,z+.20),(0,z+.21)],7,'mutewhite',c=put_(W,(u_,0,0))) for z in(h-.35,h-1.15) for u_ in(-.85,-.3,.3,.85)]; bx(g,(0,-.20,1.9),(.34,.16,.5),'sootframe',W)
        for x,y,a,t in signs_: W=T((x,y,0),rz=np.radians(a)); rod(g,(x,y,0),(x,y,3.3),.045,'postgrey',8 if fine else 4); bx(g,(0,-.08,2.95),(.92,.05,.72),'mutewhite',W); bx(g,(0,-.10,2.95),(.84,.05,.64),'signnavy',W); fine and flat(g,W,t,0,2.95,.26,'signwhite',y=-.13,t=.14)
        out.append(S)
    return out[0],out[1],[]
def roadside(E,walk,lanes,fronts,patches=(),trench=(),lids=(),dash=3.,skip=()):
    """road along a stream that runs up to the mouth of a market. E: points of the railing line from the left to the right; walk: depth of the pavement along it; lanes: [outline, material] of the road; fronts: [outline] of the pavement along the shops; patches: [outline, material] of mended places; trench: [from, to, width] of a strip laid later; lids: [x, y] of manholes; skip: [x0, x1] where the shop side has no kerb"""
    S=H.Scene(); g=S.g('b'); E=A_(E); d=np.gradient(E,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; off=lambda k:E+n*k; z=.05
    def band(k0,k1,z,mat,rnd=.5): A,B=off(k0),off(k1); face(g,np.stack([np.c_[A,np.full(len(A),z)],np.c_[B,np.full(len(B),z)]]),mat,UP,rnd=rnd)
    for q,m in lanes: lid(g,q,z,m)
    band(.10,walk-.16,.17,'brickpave'); band(walk-.16,walk,.18,'granite'); A=off(walk); face(g,np.stack([np.c_[A,np.full(len(A),0.)],np.c_[A,np.full(len(A),.18)]]),'granite',(0,1,0))
    band(walk+.42,walk+.57,z+.012,'muteyellow'); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; C=off(walk+.5+3.3); at=lambda s:A_([np.interp(s,l,C[:,k]) for k in(0,1)])
    for s in np.arange(4.,l[-1]-dash,dash+5.): p,q=at(s),at(s+dash); v=(q-p)/dash; v=A_([-v[1],v[0]])*.075; quad(g,[(*(p-v),z+.012),(*(q-v),z+.012),(*(q+v),z+.012),(*(p+v),z+.012)],'mutewhite')
    for q in fronts: body(g,q,-.05,.17,'granite',None); lid(g,q,.17,'slabpave')
    for q,m in patches: lid(g,q,z+.006,m)
    for p,q,w in trench: p,q=A_(p),A_(q); v=(q-p)/np.linalg.norm(q-p); v=A_([-v[1],v[0]])*w/2; quad(g,[(*(p-v),z+.008),(*(q-v),z+.008),(*(q+v),z+.008),(*(p+v),z+.008)],'tarpatch')
    for x,y in lids:
        ring=lambda r:[(x+r*np.cos(a),y+r*np.sin(a)) for a in np.linspace(0,2*np.pi,25)[:-1]]; lid(g,ring(.52),z+.010,'tarpatch'); lid(g,ring(.37),z+.014,'sheetgrey'); lid(g,ring(.335),z+.018,'postdark')
        for r in(.10,.19,.28): P=A_(ring(r)); O=A_(ring(r+.022)); m=len(P); [quad(g,[(*P[i],z+.021),(*O[i],z+.021),(*O[(i+1)%m],z+.021),(*P[(i+1)%m],z+.021)],'zincsteel') for i in range(0,m,1)]
    return S,None,[]
def winterrow(at,seed=4):
    """young zelkovas along a street of shops: [x, y, z, height, width]. Two forms; their twigs stand bare in winter"""
    from twinriver import fan,reach,puffs,girths,limbs,unit
    out=[]
    for fine in(0,1):
        S=H.Scene(); S.g('b')
        for v in range(2):
            A=fan(9.,8.6,.17,1.9,5,(0,0),seed+v,low=.24); r=np.random.default_rng(seed+v); m=M(); N=[];P=[];own=[]
            for s in A['stems']: k=len(N); s=np.array(s,float); [(N.append(q[:3]),P.append(-1 if i==0 else k+i-1),own.append(q[3])) for i,q in enumerate(s)]
            N,P=reach(N,P,puffs(A['lobes'],1.30 if fine else 1.9,9 if fine else 6,r),.55 if fine else .70,.62 if fine else .85); R=girths(N,P,own); limbs(m,N,P,R,'zelkbark',.012 if fine else .030,False); kids=np.bincount(P[P>=0],minlength=len(N)); c0=np.array([0,0,5.2])
            for i in range(len(N)):
                if P[i]<0 or R[i]>.05 or (kids[i] and i%3): continue
                for _ in range(2): k=r.uniform(.66,.98); o=unit(N[i]-c0); z=unit(o*.5+r.normal(size=3)*.55+[0,0,.55]); u=unit(np.cross(z,r.normal(size=3))); w=np.cross(z,u)*k*.5; c=N[i]+r.normal(size=3)*[.36,.36,.22]+o*.12; m.add([c-u*k*.5-w,c+u*k*.5-w,c+u*k*.5+w,c-u*k*.5+w],[[0,1,2,3]],[[(2,0),(3,0),(3,1),(2,1)]],I['zelkleaf'],float(r.uniform(.05,.95)))
            S.lib[f'zrow{v}']=('m',m)
        r=np.random.default_rng(seed); got={0:[],1:[]}; [got[i%2].append(T((x,y,z),rz=r.uniform(0,6.28),s=(w/8.6,w/8.6,h/9.))) for i,(x,y,z,h,w) in enumerate(at)]; [S.put(f'zrow{v}',k) for v,k in got.items() if k]; out.append(S)
    return out[0],out[1],[]
GLOSS=dict(postred=.968,blackmetal=.806,cleanwhite=.19,navy=.903)
def tyre(g,W,u,v,r,t,fine,cast=True):
    """wheel with a round tyre, on cast spokes or on wire"""
    n=12 if fine else 7; m=M(); lathe(m,[(r*.78,-t*.36),(r*.90,-t*.50),(r*.985,-t*.28),(r,0),(r*.985,t*.28),(r*.90,t*.50),(r*.78,t*.36)] if fine else [(r*.72,-t/2),(r,-t/3),(r,t/3),(r*.72,t/2)],n,I['blackmetal'],cap=False,smooth=True,rnd=.2); lathe(m,[(r*.70,-t*.30),(r*.79,-t*.38),(r*.79,t*.38),(r*.70,t*.30),(r*.70,-t*.30)],n,I['zincsteel'],cap=False); lathe(m,[(0,-t*.62),(r*.17,-t*.62),(r*.17,t*.62),(0,t*.62)],8,I['zincsteel'])
    if fine:
        if cast: [bx(m,(0,0,0),(r*1.46,r*.13,t*.34),'zincsteel',T(rz=np.pi*i/3)) for i in range(3)]
        else: [rod(m,(r*.14*np.cos(a),r*.14*np.sin(a),s*t*.4),(r*.74*np.cos(a+.5*s),r*.74*np.sin(a+.5*s),0),.006,'zincsteel',3) for i in range(9) for s in(-1,1) for a in(2*np.pi*i/9,)]
    else: lathe(m,[(0,-t*.2),(r*.74,-t*.2),(r*.74,t*.2),(0,t*.2)],n,I['postgrey'])
    g.merge(m,W@T((u,v,r),rx=np.pi/2))
def guard(m,u,r,w,a0,a1,mat,rnd,fine,z=None):
    """mudguard round a wheel, from a0 to a1 degrees"""
    a=np.radians(np.linspace(a0,a1,8 if fine else 3)); z=r if z is None else z; R=r+.045; q=np.linspace(-1,1,5 if fine else 2); face(m,[[(u+(R-.03*e*e)*np.cos(v),w/2*e,z+(R-.03*e*e)*np.sin(v)) for e in q] for v in a],mat,(0,0,1),smooth=True,rnd=rnd)
def motorcycle(g,W,c,fine):
    """heavy delivery motorcycle: tank, saddle, engine and exhaust, cases at its sides and a box behind"""
    m=M(); k=GLOSS.get(c,.806); tyre(g,W,.68,0,.305,.12,fine); tyre(g,W,-.66,0,.305,.15,fine); P=lambda *v:v
    guard(m,.68,.305,.15,25,155,'autopaint',k,fine); guard(m,-.66,.305,.20,10,150,'blackmetal',.5,fine)
    [rod(m,(.68,s*.10,.305),(.40,s*.10,.98),.026,'satinsteel',6 if fine else 3) for s in(-1,1)]; rod(m,(.30,-.37,1.06),(.30,.37,1.06),.016,'blackmetal',5); [rod(m,(.40,s*.08,.99),(.30,s*.30,1.06),.016,'blackmetal',4) for s in(-1,1)]; [bx(m,(.27,s*.38,1.06),(.05,.13,.05),'blackmetal') for s in(-1,1)]
    loft(m,[[.30,.10,.72,.98],[.42,.17,.66,1.02],[.54,.17,.70,.98],[.62,.11,.76,.92]],'autopaint',k,12 if fine else 6); turned(m,[(0,-.02),(.085,0),(.085,.02),(0,.03)],10,['blackmetal','packcream','packcream'],T_=T((.585,0,.85),ry=np.pi/2)); loft(m,[[-.12,.10,.66,.82],[.02,.155,.64,.94],[.20,.165,.64,.97],[.34,.11,.66,.92]],'autopaint',k,12 if fine else 6); loft(m,[[-.72,.12,.76,.84],[-.50,.16,.72,.86],[-.20,.14,.70,.82],[.0,.09,.72,.84]],'blackmetal',.3,10 if fine else 6)
    bx(m,(.06,0,.43),(.34,.28,.34),'postgrey'); [bx(m,(.10,0,.44+.055*i),(.30,.36,.018),'zincsteel') for i in range(5 if fine else 0)]; bx(m,(-.30,0,.48),(.46,.20,.22),'blackmetal'); [rod(m,p,q,r,'satinsteel',7 if fine else 4) for p,q,r in(((.24,-.14,.34),(.10,-.19,.24),.028),((.10,-.19,.24),(-.42,-.21,.27),.030),((-.42,-.21,.27),(-1.02,-.23,.40),.050))]; rod(m,(-.66,.13,.305),(.0,.13,.36),.028,'zincsteel',4)
    [loft(m,[[-.88,.06,.50,.80],[-.84,.10,.46,.84],[-.46,.10,.46,.84],[-.42,.06,.50,.80]],'autopaint',k,10 if fine else 6) or None for _ in(0,)][:0]
    for s in(-1,1): q=M(); loft(q,[[-.90,.07,.50,.80],[-.86,.11,.46,.84],[-.48,.11,.46,.84],[-.42,.06,.52,.78]],'autopaint',k,10 if fine else 6,4.); m.merge(q,T((0,s*.27,0)))
    bx(m,(-.90,0,.90),(.50,.34,.03),'zincsteel'); q=M(); loft(q,[[-1.16,.19,.94,1.24],[-1.12,.23,.92,1.28],[-.74,.23,.92,1.28],[-.69,.19,.94,1.22]],'blackmetal',.6,12 if fine else 6,5.); m.merge(q); bx(m,(-1.165,0,1.02),(.02,.30,.05),'signred'); bx(m,(-1.03,0,.60),(.02,.24,.16),'mutewhite'); bx(m,(-.98,0,.78),(.05,.22,.07),'signred')
    if fine: [(rod(m,(.28,s*.26,1.07),(.24,s*.34,1.28),.007,'blackmetal',3),bx(m,(.24,s*.36,1.30),(.03,.14,.08),'blackmetal')) for s in(-1,1)]; P_=[[(.56-.16*t-.03*e*e,.20*e*(1-.25*t),1.00+.34*t) for e in np.linspace(-1,1,5)] for t in(0,.5,1)]; sheet2(m,P_,'clearpane',(1,0,.3))
    rod(m,(-.05,.16,.34),(-.14,.34,.02),.014,'zincsteel',4); g.merge(m,W@T(rx=-.10))
def cub(g,W,c,fine):
    """step-through delivery motorcycle: white leg shields, a round lamp, wheels on wire spokes"""
    m=M(); k=GLOSS.get(c,.19); tyre(g,W,.60,0,.29,.075,fine,False); tyre(g,W,-.60,0,.29,.085,fine,False); guard(m,.60,.29,.13,20,165,'autopaint',k,fine); guard(m,-.60,.29,.15,5,150,'autopaint',k,fine)
    [rod(m,(.60,s*.07,.29),(.37,s*.06,.84),.024,'zincsteel',6 if fine else 3) for s in(-1,1)]; loft(m,[[.28,.07,.60,.94],[.36,.12,.62,1.00],[.46,.10,.72,.98]],'autopaint',k,10 if fine else 6); turned(m,[(0,-.02),(.075,0),(.075,.02),(0,.03)],10,['zincsteel','packcream','packcream'],T_=T((.47,0,.90),ry=np.pi/2)); rod(m,(.28,-.33,.99),(.28,.33,.99),.015,'zincsteel',5); [bx(m,(.27,s*.33,.99),(.045,.11,.045),'blackmetal') for s in(-1,1)]
    for s in(-1,1): face(m,[[(.36-.13*t-.05*e,s*(.07+.19*e),.84-.54*t) for e in(0,.5,1.)] for t in(0,.33,.66,1.)],'autopaint',(1,0,0),smooth=True,rnd=k); face(m,[[(.345-.13*t-.05*e,s*(.07+.19*e),.84-.54*t) for e in(0,.5,1.)] for t in(0,.33,.66,1.)],'autopaint',(-1,0,0),smooth=True,rnd=k)
    loft(m,[[-.34,.06,.42,.62],[.0,.055,.36,.48],[.24,.05,.44,.62]],'autopaint',k,8 if fine else 5); loft(m,[[-.62,.08,.56,.72],[-.40,.12,.48,.74],[-.12,.09,.46,.70]],'autopaint',k,10 if fine else 6); loft(m,[[-.58,.11,.74,.82],[-.34,.14,.72,.84],[-.08,.10,.70,.80]],'blackmetal',.3,8 if fine else 5); bx(m,(.04,0,.31),(.28,.20,.17),'zincsteel'); rod(m,(.02,-.13,.24),(-.78,-.15,.27),.032,'satinsteel',6 if fine else 3); bx(m,(-.70,0,.78),(.42,.28,.02),'zincsteel'); bx(m,(-.88,0,.62),(.05,.13,.08),'signred'); bx(m,(-.90,0,.48),(.02,.20,.14),'mutewhite')
    fine and [(rod(m,(.27,s*.24,1.0),(.25,s*.30,1.20),.006,'zincsteel',3),turned(m,[(.05,0),(.05,.015),(0,.02)],9,'zincsteel',T_=T((.245,s*.31,1.23),ry=-np.pi/2))) for s in(-1,1)]; rod(m,(-.08,.12,.28),(-.12,.30,.01),.012,'zincsteel',4); g.merge(m,W@T(rx=-.09))
def trike(g,W,c,fine):
    """three wheeler: painted nose and box, a bent frame, a tall windscreen and a slack hood of clear plastic gone dull"""
    m=M(); k=GLOSS.get(c,.968); tyre(g,W,1.00,0,.235,.11,fine); [tyre(g,W,-.52,s*.44,.235,.12,fine) for s in(-1,1)]; guard(m,1.00,.235,.16,15,165,'blackmetal',.4,fine)
    loft(m,[[.60,.34,.30,.84],[.74,.36,.30,.90],[.90,.27,.42,.88],[1.06,.13,.52,.78]],'autopaint',k,12 if fine else 6,3.4); turned(m,[(0,-.02),(.085,0),(.085,.025),(0,.035)],12,['blackmetal','packcream','packcream'],T_=T((1.035,0,.70),ry=np.pi/2)); [rod(m,(1.0,s*.075,.235),(.90,s*.07,.55),.022,'zincsteel',5) for s in(-1,1)]; bx(m,(.20,0,.30),(.95,.74,.07),'blackmetal'); [loft(m,[[-.90,.30,.34,.62],[-.84,.42,.30,.66],[-.16,.42,.30,.66],[-.08,.36,.32,.60]],'autopaint',k,12 if fine else 6,5.)]
    loft(m,[[-.42,.20,.66,.78],[-.30,.25,.66,.80],[.02,.25,.66,.78],[.10,.18,.66,.74]],'blackmetal',.3,8 if fine else 5); loft(m,[[-.50,.20,.72,1.16],[-.44,.24,.72,1.22],[-.38,.20,.72,1.16]],'blackmetal',.3,8 if fine else 5); rod(m,(.58,-.32,1.02),(.58,.32,1.02),.016,'blackmetal',5); rod(m,(.72,0,.84),(.58,0,1.02),.022,'blackmetal',5); bx(m,(-.99,0,.66),(.34,.56,.30),'packyellow'); bx(m,(-.99,0,.79),(.30,.50,.06),'laneshade'); [bx(m,(-.91,s*.33,.46),(.02,.10,.07),'signred') for s in(-1,1)]
    E=[(.78,.88),(.56,1.52),(.40,1.72),(.14,1.80),(-.46,1.79),(-.70,1.66),(-.80,1.16),(-.82,.64)]
    for s in(-1,1): [rod(m,(p[0],s*.42,p[1]),(q[0],s*.42,q[1]),.018,'blackmetal',5 if fine else 3) for p,q in zip(E[:-1],E[1:])]; rod(m,(.14,s*.42,1.80),(.20,s*.42,.34),.014,'blackmetal',4)
    [rod(m,(x,-.42,z),(x,.42,z),.016,'blackmetal',4) for x,z in((.78,.88),(.40,1.72),(-.46,1.79),(-.80,1.16))]; e=np.linspace(-.41,.41,5 if fine else 2); sheet2(m,[[(.785-.22*t+.03*(1-(y/.41)**2),y,.90+.62*t) for y in e] for t in(0,.5,1.)],'clearpane',(1,0,.35),.9); rod(m,(.80,.05,.95),(.70,-.16,1.26),.008,'blackmetal',3)
    top=E[1:8]; w=np.linspace(0,1,13 if fine else 2); slack=lambda i,y:.030*np.sin(y*17.+i*1.9)+.05*np.cos(y*3.4); sheet2(m,[[(x+(.02*np.sin(y*13+i) if i>3 else 0),y,z+(slack(i,y)-.02 if 0<i<5 else 0)) for y in(-.43+.86*w)] for i,(x,z) in enumerate(top)],'dullvinyl',(-.2,0,1),.5)
    for s in(-1,1):   # side sheets: gathered, tied back behind the door
        X=np.linspace(-.80,.16,17 if fine else 3); rows=[]
        for t in np.linspace(0,1,8 if fine else 2): rows.append([(x+.05*t*np.sin(9*x)+(.06*t if x>0 else 0),s*(.435+.045*np.sin(x*21.+t*2.6)*(.25+t)+.03*t),(1.78 if x>-.5 else 1.78-.46*(-.5-x)/.3)*(1-t)+(.50+.07*np.sin(x*11.))*t) for x in X])
        sheet2(m,rows,'dullvinyl',(0,s,0),.5)
    fine and [(rod(m,(.60,s*.30,1.03),(.66,s*.50,1.22),.008,'blackmetal',3),bx(m,(.66,s*.53,1.25),(.03,.12,.15),'blackmetal')) for s in(-1,1)]; g.merge(m,W)
