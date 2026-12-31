"""Shops and workshops of an old Korean street: sheet and clay-tile roofs, glazed sliding doors, painted boards, awnings, poles and wires.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,wall,hole
from prison import letters
from folk import UPRIGHT,length
E4=np.eye(4)
def fill(g,W,o,lite):
    """what stands in an opening [x0, x1, sill, head, kind, frame]: door (glazed sliding leaves over a boarded foot), win (small panes), shop (one large pane), board (planks), dark"""
    x0,x1,a,b,k,m=o; d=.10; w=x1-x0
    if k=='board':
        quad(g,W,(x0,d,a),(x1,d,a),(x1,d,b),(x0,d,b),m)
        if not lite: n=max(2,int(w/.24)); [bump(g,W,x0+w*i/n+.006,x0+w*(i+1)/n-.006,a,b,.03,m,d) for i in range(n)]; [bump(g,W,x0,x1,z-.05,z+.05,.05,m,d-.03) for z in(a+(b-a)*.2,a+(b-a)*.8)]
        return
    quad(g,W,(x0,d+.02,a),(x1,d+.02,a),(x1,d+.02,b),(x0,d+.02,b),'glass' if k!='dark' else 'dark')
    if k=='dark': return
    f=.07; [bump(g,W,*e,.10,m,d) for e in((x0,x1,b-f,b),(x0,x1,a,a+f),(x0,x0+f,a,b),(x1-f,x1,a,b))]
    if lite: return
    n=max(1,int(round(w/(.85 if k=='door' else 1.0 if k=='win' else 1.9)))); X=np.linspace(x0+f/2,x1-f/2,n+1); [bump(g,W,x-.04,x+.04,a,b,.08,m,d) for x in X[1:-1]]; t=b-(b-a)*(.16 if k!='win' else 0)
    if k!='win': bump(g,W,x0,x1,t-.035,t+.035,.08,m,d)
    foot=a+(b-a)*.30 if k=='door' else a
    for p,q in zip(X[:-1],X[1:]):
        if k=='door': bump(g,W,p+.04,q-.04,a+f,foot,.05,m,d)
        if k in('door','win'): r=(3 if k=='door' else max(2,int(round((b-a)/.42)))); c=max(1,int(round((q-p)/.42))); [bump(g,W,p+.04,q-.04,z-.013,z+.013,.05,m,d,False) for z in np.linspace(foot,t if k=='door' else b,r+1)[1:-1]]; [bump(g,W,x-.013,x+.013,foot,t if k=='door' else b,.05,m,d,False) for x in np.linspace(p,q,c+1)[1:-1]]
def sign(g,W,s,lite):
    """painted board [x0, x1, z0, z1, text, ground, letters, standing out by]; the text runs down a board taller than wide"""
    x0,x1,z0,z1,t,b,f=s[:7]; y=-(s[7] if len(s)>7 else .16); bump(g,W,x0,x1,z0,z1,.10,b,y+.10)
    if lite or not t: return
    tall=(z1-z0)>(x1-x0); L=(z1-z0) if tall else (x1-x0); e=min((x1-x0 if tall else z1-z0)*.72,L/len(t)*.92); p=(L-.12)/len(t); at=(lambda i:((x0+x1)/2,z1-.06-p*(i+.5),0.)) if tall else (lambda i:(x0+.06+p*(i+.5),(z0+z1)/2,0.)); letters(g,W,t,at,e,y-.015,f,.15); [bump(g,W,*q,.03,'white' if b!='white' else f,y) for q in((x0,x1,z0,z0+.035),(x0,x1,z1-.035,z1),(x0,x0+.035,z0,z1),(x1-.035,x1,z0,z1))]
def awning(g,W,x0,x1,z,out,cols,lite,drop=.55):
    """striped cloth awning with a short scalloped edge"""
    n=max(len(cols),int(round((x1-x0)/.32))); X=np.linspace(x0,x1,n+1)
    for i in range(n): a,b=X[i],X[i+1]; m=cols[i%len(cols)]; quad(g,W,(a,-out,z-drop),(b,-out,z-drop),(b,-.02,z),(a,-.02,z),m); quad(g,W,(b,-out,z-drop),(a,-out,z-drop),(a,-.02,z),(b,-.02,z),m); poly(g,W,[(a,z-drop-.12),((a+b)/2,z-drop-.19),(b,z-drop-.12),(b,z-drop),(a,z-drop)],-out-.004,m)
def sheets(g,w,d,z,rise,over,mat,wallmat,lite,tone=.5,gable=.35):
    """two slopes of ribbed sheet or clay tiles, ridge along x, with fascia boards, gutters and gable walls"""
    x=w/2+gable; hy=d/2; k=rise/hy; e=hy+over; ze=z-k*over; zr=z+rise; sl=np.hypot(e,zr-ze); t=.07
    for s in(-1,1):
        P=[(-x,s*e,ze),(x,s*e,ze),(x,0,zr),(-x,0,zr)]; P=P if s<0 else [P[1],P[0],P[3],P[2]]; g.add(np.array(P)+[0,0,t],[[0,1,2,3]],[[(0,0),(2*x,0),(2*x,sl),(0,sl)]],I[mat],tone); g.add(np.array(P)[::-1],[[0,1,2,3]],None,I['timber'],.4)
        g.add(np.array([(-x,s*e,ze),(x,s*e,ze),(x,s*e,ze+t),(-x,s*e,ze+t)])[::(1 if s<0 else -1)],[[0,1,2,3]],None,I['timber'],.6)
        if not lite:
            if mat!='claytile': n=int(2*x/.30); [extrude(g,np.array([(-.022,0),(.022,0),(.012,.035),(-.012,.035)]),sl,I[mat],rnd=tone,T=frame((xx,s*e/2,(ze+zr)/2+t),(1,0,0),(0,-s*e/sl,(zr-ze)/sl),(0,s*(zr-ze)/sl,e/sl))) for xx in np.linspace(-x+.05,x-.05,n)]
        W=UPRIGHT((s*w/2,-hy*s),(s*w/2,hy*s)); poly(g,W,[(0,z),(d,z),(hy,zr)],0,wallmat)
        for q in(-1,1): g.add(np.array([(s*x,q*e,ze),(s*x,0,zr),(s*x,0,zr+t+.05),(s*x,q*e,ze+t+.05)])[::(1 if s*q<0 else -1)],[[0,1,2,3]],None,I['timber'],.5)
    box(g,(0,0,zr+t+.03),(2*x,.26,.09),0,I[mat],tone)
def _shop(lite,w,d,h,roof,rise,over,wallmat,dado,front,right,back,left,signs,sidesigns,awn,parapet,canopy,piers,annex,chimney,barber,step,tone):
    S=H.Scene(); g=S.g('b'); sides=(((-w/2,-d/2),(w/2,-d/2),front),((w/2,-d/2),(w/2,d/2),right),((w/2,d/2),(-w/2,d/2),back),((-w/2,d/2),(-w/2,-d/2),left)); top=h+(parapet or 0)
    box(g,(0,-.1,step/2-.35),(w+.5,d+.7,step+.7),0,I['concrete'],.5)
    for i,(p,q,O) in enumerate(sides):
        W=UPRIGHT(p,q)@T((0,0,step)); L=length(p,q); O=[[a+L/2,b+L/2,*r] for a,b,*r in O]; wall(g,W,0,L,0,top,[hole((o[0]+o[1])/2,max(o[2],.02),o[1]-o[0],o[3],0) for o in O],wallmat,.12)
        for o in O: fill(g,W,[o[0],o[1],max(o[2],.02),*o[3:]],lite)
        if dado:
            z,m=dado; X=[0.,*sorted(v for o in O if o[2]<z for v in o[:2]),L]
            for a,b in zip(X[::2],X[1::2]): b-a>.05 and bump(g,W,a,b,0,z,.035,m)
        for x,m in(piers or ()) if i==0 else (): bump(g,W,x+L/2-.2,x+L/2+.2,0,top,.10,m)
        if parapet: bump(g,W,-.05,L+.05,top-.14,top+.05,.10,'limewash')
        if canopy and i in canopy.get('on',(0,)): bump(g,W,-.05,L+.05,h-.12,h+.14,canopy.get('out',.8),canopy.get('mat','limewash'))
        for s in(signs if i==0 else sidesigns if i==1 else ()): sign(g,W@T((L/2,0,0)),s,lite)
        if i==0: [awning(g,W@T((L/2,0,0)),*a,lite) for a in awn]
    if roof: sheets(g,w,d,h+step,rise,over,roof,wallmat,lite,tone)
    else: g.add(np.array([(-w/2,-d/2,h+.1+step),(w/2,-d/2,h+.1+step),(w/2,d/2,h+.1+step),(-w/2,d/2,h+.1+step)]),[[0,1,2,3]],[[(0,0),(w,0),(w,d),(0,d)]],I['concrete'],.4)
    if annex:
        x0,x1,y0,y1,z,m=annex; [poly(g,UPRIGHT(p,q)@T((0,0,-.2)),[(0,0),(length(p,q),0),(length(p,q),b+.2),(0,a+.2)],0,m) for p,q,a,b in(((x0,y0),(x1,y0),z,z),((x1,y0),(x1,y1),z,z+.35),((x1,y1),(x0,y1),z+.35,z+.35),((x0,y1),(x0,y0),z+.35,z))]; V=np.array([(x0-.2,y0-.25,z-.05),(x1+.2,y0-.25,z-.05),(x1+.2,y1,z+.36),(x0-.2,y1,z+.36)]); g.add(np.r_[V+[0,0,.05],V],[[0,1,2,3],[7,6,5,4],[4,5,1,0],[5,6,2,1],[7,4,0,3]],None,I['slatepaint'],.5); fill(g,UPRIGHT((x0,y0),(x1,y0)),[(x1-x0)*.22,(x1-x0)*.78,.05,1.85,'board',m],lite)
    if chimney:
        x,y,z,t=chimney; r=.42; box(g,(x,y,(h+z)/2+step),(r*2,r*2,z-h),0,I['ocherbrick'],.5); box(g,(x,y,z+step+.06),(r*2.3,r*2.3,.16),0,I['concrete'],.5); lite or not t or letters(g,frame((x,y-r,step),(1,0,0),(0,1,0),(0,0,1)),t,lambda i:(0,z-.5-i*.62,0.),.55,-.03,'white',.15)
    if barber: x,z=barber; lathe(g,[(.10,z-.45),(.10,z+.45)],12,I['white'],c=(x,-d/2-.28,step)); [lathe(g,[(.12,z+s*.45-.05),(.12,z+s*.45+.05)],10,I['steel'],c=(x,-d/2-.28,step)) for s in(-1,1)]; box(g,(x,-d/2-.12,z+step),(.05,.3,.05),0,I['steel'],.5); lite or [box(g,(0,0,0),(.05,.012,.30),0,I['orangered' if i%2 else 'navy'],.5,T=T((x+.104*np.sin(a),-d/2-.28-.104*np.cos(a),step+z-.36+.105*(i%8)),rz=a)@T(ry=.5)) for i in range(24) for a in(i*.785,)]
    return S
def shop(w=8.,d=5.,h=2.7,roof='sheetroof',rise=1.1,over=.55,wall='limewash',dado=None,front=(),right=(),back=(),left=(),signs=(),sidesigns=(),awn=(),parapet=None,canopy=None,piers=None,annex=None,chimney=None,barber=None,step=.12,tone=.5):
    """one-storey shop. openings per side: [x0, x1, sill, head, kind, frame], x from the middle of that side; roof: material of a gable roof, None for a flat one behind a parapet; tone: which colour of that material (0 to 1)"""
    k=(w,d,h,roof,rise,over,wall,dado,front,right,back,left,signs,sidesigns,awn,parapet,canopy,piers,annex,chimney,barber,step,tone); return _shop(True,*k),_shop(False,*k),[]
def frontage(signs=(),awn=(),globes=(),bench=()):
    """boards and awnings put up before a tiled house. globes: [x, y, z] of white lamps; bench: [x, y, turn]"""
    from works import ball
    out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b'); [sign(g,E4@T((0,s[8] if len(s)>8 else 0,0)),s[:8],lite) for s in signs]; [awning(g,E4@T((0,a[5] if len(a)>5 else 0,0)),*a[:5],lite) for a in awn]
        for x,y,z in globes: ball(g,(x,y,z),.17,'white',(1,1,1),8 if lite else 14); box(g,(x,y+.1,z-.35),(.03,.03,.5),0,I['steel'],.5)
        for x,y,a in bench: W=T((x,y,0),rz=np.radians(a)); box(g,(0,0,.40),(1.8,1.1,.09),0,I['timber'],.5,T=W); [box(g,(sx*.78,sy*.43,.19),(.10,.10,.40),0,I['timber'],.4,T=W) for sx in(-1,1) for sy in(-1,1)]
        out.append(S)
    return out[0],out[1],[]
def taegeuk(g,at,k=1.5):
    """the emblem and four trigrams of the national flag on both faces of a cloth. at(u, v, side) -> points, k: length over height"""
    a0=np.arctan2(1,k); R=.25; E=np.array([[np.cos(a0),np.sin(a0)],[-np.sin(a0),np.cos(a0)]]); t=np.linspace(0,np.pi,13)
    def put(q,m):
        q=np.asarray(q,float); q=q if np.cross(q[1]-q[0],q[2]-q[0])>0 else q[::-1]; [g.add(at(.5+q[:,0]/k,.5+q[:,1],s)[::(1 if s>0 else -1)],[list(range(len(q)))],None,I[m],.5) for s in(-1,1)]
    fan=lambda c,r,s,m,o:[put(np.array([(c,0),(c+r*np.cos(a),s*r*np.sin(a)),(c+r*np.cos(b),s*r*np.sin(b))])*(1-o)@E,m) for a,b in zip(t[:-1],t[1:])]
    fan(0,R,-1,'orangered',0); fan(0,R,1,'navy',0); fan(-R/2,R/2,1,'orangered',.001); fan(R/2,R/2,-1,'navy',.001)
    for sx,sy,bars in((-1,-1,(1,1,1)),(1,1,(0,0,0)),(1,-1,(0,1,0)),(-1,1,(1,0,1))):
        u=np.array([sx*k,sy])/np.hypot(k,1); n=np.array([-u[1],u[0]])
        for j,f in enumerate(bars):
            o=u*(.42+j*.065)
            for p,q in(((-.125,.125),) if f else ((-.125,-.01),(.01,.125))): put([o+n*p-u*.022,o+n*q-u*.022,o+n*q+u*.022,o+n*p+u*.022],'dark')
def school(w=11.2,d=8.2,name=''):
    """small brick school front: white frame, a canopy over the doors, brick panels above, a flagpole and a low beam before it"""
    out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b'); n=4; b=w/n; zc,zt=2.75,4.35; bw=I['white']
        for i,(p,q) in enumerate((((-w/2,-d/2),(w/2,-d/2)),((w/2,-d/2),(w/2,d/2)),((w/2,d/2),(-w/2,d/2)),((-w/2,d/2),(-w/2,-d/2)))):
            W=UPRIGHT(p,q); L=length(p,q); m=n if i%2==0 else 3; t=L/m; O=[(t*.18,t*.90,.02,2.15,'door','maroon') if i==0 and k in(0,m-1) else (t*.12,t*.88,1.0,2.35,'win','white') for k in range(m)]; O=[(k*t+o[0],k*t+o[1],*o[2:]) for k,o in enumerate(O)]
            wall(g,W,0,L,-.6,zt,[hole((o[0]+o[1])/2,o[2],o[1]-o[0],o[3],0) for o in O],'brickred',.14)
            for o in O: fill(g,W,o,lite)
            for k in range(m+1): x=np.clip(k*t,.17,L-.17); bump(g,W,x-.17,x+.17,-.6,zt,.12,'white'); bump(g,W,x-.19,x+.19,-.6,.25,.16,'concrete')
            bump(g,W,-.12,L+.12,zt-.12,zt+.16,.16,'white'); bump(g,W,-.12,L+.12,zc-.13,zc+.13,1.15 if i==0 else .16,'white')
        g.add(np.array([(-w/2,-d/2,zt-.1),(w/2,-d/2,zt-.1),(w/2,d/2,zt-.1),(-w/2,d/2,zt-.1)]),[[0,1,2,3]],None,I['concrete'],.5); [box(g,(s*(w/2-.17),-d/2-1.0,1.3),(.30,.30,2.7),0,bw,.5) for s in(-1,1)]; [box(g,(s*(w/2-b+.1),-d/2-1.0,1.3),(.30,.30,2.7),0,bw,.5) for s in(-1,1)]
        from sights import rod
        rod(g,(0,-d/2-1.5,0),(0,-d/2-1.5,8.2),.045,'white',8); box(g,(0,-d/2-1.5,.2),(.5,.5,.4),0,I['concrete'],.5)
        if not lite:
            u,v=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,5)); grid(g,np.stack([.05+u*1.1,-d/2-1.5+.10*np.sin(u*7+v*2)*u,7.95-v*.80-u*.12],-1),I['white'],smooth=True,flip=True); grid(g,np.stack([.05+u*1.1,-d/2-1.49+.10*np.sin(u*7+v*2)*u,7.95-v*.80-u*.12],-1),I['white'],smooth=True); taegeuk(g,lambda u,v,s:np.stack([.05+u*1.1,-d/2-1.495+s*.012+.10*np.sin(u*7+v*2)*u,7.95-v*.80-u*.12],-1))
            for a,c in(((-1.4,.62),(1.4,.62)),((-1.4,.62),(-2.6,.12)),((1.4,.62),(2.6,.12))): p,q=(np.array([e[0]-.4,-d/2-2.6,e[1]]) for e in(a,c)); L=np.linalg.norm(q-p); k=(q-p)/L; box(g,(0,0,0),(L,.32,.07),0,I['sheetroof'],.03,T=frame((p+q)/2,k,(0,1,0),np.cross(k,(0,1,0))))
            [box(g,(x-.4,-d/2-2.6+s*.14,.3),(.06,.06,.60),0,I['sheetroof'],.03) for x in(-1.35,-.45,.45,1.35) for s in(-1,1)]
            from works import ball
            box(g,(-2.4,-d/2-1.6,.25),(.7,.7,.5),0,bw,.5); lathe(g,[(.24,.5),(.20,.9),(.22,1.2),(.12,1.42)],10,bw,c=(-2.4,-d/2-1.6,0)); ball(g,(-2.4,-d/2-1.6,1.56),.13,'white',(1,1,1.15),10); box(g,(-2.4,-d/2-1.8,1.05),(.34,.18,.22),0,bw,.5)
            [box(g,(1.7+i*.13,-d/2-1.55,.24),(.09,.03,.48),0,bw,.5) for i in range(14)]
            if name: W=UPRIGHT((-w/2,-d/2),(w/2,-d/2)); sign(g,W,[b*.93,b*1.07,.75,2.2,name,'white','dark',.22],False)
        out.append(S)
    return out[0],out[1],[]
def slatehouse(w=6.8,d=4.2,h=2.1,porch=1.7,seed=3):
    """plank store under a roof of loose stone slates: a porch on the left, a boarded door, one dark doorway, a rough stone footing"""
    from sights import rod
    out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b'); R=np.random.default_rng(seed); z0=.42; x0=-w/2+porch
        for i in range(0 if lite else 34): a=2*(w+d)*i/34; x,y=(a-w/2,-d/2) if a<w else (w/2,a-w-d/2) if a<w+d else (w/2-(a-w-d),d/2) if a<2*w+d else (-w/2,d/2-(a-2*w-d)); s=R.uniform(.45,.75); box(g,(x,y,.12),(s,s*.9,R.uniform(.55,.7)),.02,I['fieldstone'],R.random(),T=T((0,0,0)))
        box(g,(0,0,.1),(w-.1,d-.1,.60),0,I['mud'],.4); box(g,((x0+w/2)/2,0,z0+h/2),(w/2-x0-.12,d-.12,h),0,I['bogwood'],.3)
        for p,q,O in(((x0,-d/2),(w/2,-d/2),((.62,1.62,'board'),(2.5,3.25,'dark'))),((w/2,-d/2),(w/2,d/2),()),((w/2,d/2),(x0,d/2),()),((x0,d/2),(x0,-d/2),())):
            W=UPRIGHT(p,q)@T((0,0,z0)); L=length(p,q); x=0.
            while x<L-.05:
                b=min(L,x+R.uniform(.20,.30)); hit=[o for o in O if x<o[1] and b>o[0]]
                if not hit: bump(g,W,x+.004,b-.004,0,h+R.uniform(-.03,.02),.03+R.uniform(0,.02),'timber') if not lite else None
                x=b
            if lite: quad(g,W,(0,-.03,0),(L,-.03,0),(L,-.03,h),(0,-.03,h),'timber')
            for a,b,k in O: quad(g,W,(a,-.055 if lite else -.004,.1),(b,-.055 if lite else -.004,.1),(b,-.055 if lite else -.004,1.8),(a,-.055 if lite else -.004,1.8),'dark' if k=='dark' else 'bogwood'); lite or [bump(g,W,*e,.10,'timber') for e in((a-.09,a,.0,1.9),(b,b+.09,.0,1.9),(a-.09,b+.09,1.8,1.92),(a-.09,b+.09,.0,.10))]; k=='board' and not lite and [bump(g,W,a+(b-a)*i/4+.005,a+(b-a)*(i+1)/4-.005,.1,1.8,.05,'timber') for i in range(4)]
        for x in(-w/2+.15,x0,w/2): [rod(g,(x,y,.2),(x,y,z0+h+.05),.09,'timber',7) for y in(-d/2,d/2)]
        for z in(.95,1.25): rod(g,(-w/2+.15,-d/2,z),(x0,-d/2,z),.05,'timber',6)
        ze,zr=z0+h-.10,z0+h+1.05; ox,oy=.75,.80; V=np.array([(-w/2-ox,-d/2-oy,ze),(w/2+ox,-d/2-oy,ze),(w/2+ox,0,zr),(-w/2-ox,0,zr),(w/2+ox,d/2+oy,ze),(-w/2-ox,d/2+oy,ze)]); g.add(V,[[0,1,2,3],[3,2,4,5]],None,I['slate' if lite else 'timber'],.4); g.add(V-[0,0,.06],[[3,2,1,0],[5,4,2,3]],None,I['timber'],.4)
        for s in(-1,1): g.add(np.array([(s*w/2,-d/2,z0+h-.05),(s*w/2,d/2,z0+h-.05),(s*w/2,0,zr-.1)])[::s],[[0,1,2]],None,I['timber'],.4)
        if not lite:
            sl=np.hypot(d/2+oy,zr-ze); a=np.arctan2(zr-ze,d/2+oy)
            for s in(-1,1):
                for r_ in range(6):
                    x=-w/2-ox-R.uniform(0,.2); y=(d/2+oy)*(1-(r_+.25)/6)
                    while x<w/2+ox:
                        b=R.uniform(.42,.85); e=R.uniform(.55,.8); q=np.array([(-b/2,-e/2),(b*.1,-e*R.uniform(.45,.62)),(b/2,-e*R.uniform(.35,.5)),(b*.46,e/2),(-b*.42,e*.48)]); c=(x+b/2,s*y,ze+(zr-ze)*(1-y/(d/2+oy))+.05+.035*R.random()); W=T(c,rz=0 if s<0 else np.pi)@T(rx=a-.09+R.uniform(-.05,.05),rz=R.uniform(-.12,.12)); t=.045; V=np.r_[np.c_[q,np.full(5,t)],np.c_[q,np.zeros(5)]]; g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3,4]]+[[5+i,5+(i+1)%5,(i+1)%5,i] for i in range(5)],None,I['slate'],R.random()); x+=b*.86
            for i in range(9): box(g,(-w/2+R.uniform(0,w),R.uniform(-.3,.3),zr+.12),(R.uniform(.3,.6),R.uniform(.3,.5),.10),.02,I['slate'],R.random())
        out.append(S)
    return out[0],out[1],[]
def millshed(r=3.3,h=2.05,over=.95,seed=5):
    """round shed on timber posts under a thatched cone, rails between the posts, a millstone turning in a trough"""
    from sights import rod
    out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b'); R=np.random.default_rng(seed); n=8; A=np.arange(n)*2*np.pi/n+.2; N=16 if lite else 40; lathe(g,[(r+1.0,-.3),(r+1.0,.02),(r+.9,.14),(0,.14)],N,I['mud']); P=[(r*np.cos(a),r*np.sin(a)) for a in A]
        for x,y in P: rod(g,(x,y,.3),(x,y,h+.1),.13,'timber',5 if lite else 9); lite or box(g,(x,y,.2),(.46,.46,.30),.03,I['fieldstone'],R.random())
        for i in range(n):
            if i==1: continue
            p,q=np.array(P[i]),np.array(P[(i+1)%n]); [rod(g,(*p,z),(*q,z),.07 if z<1.5 else .11,'timber',4 if lite else 7) for z in((.95,h) if i%2 else (.65,1.15,h))]
        if lite: rod(g,(*P[1],h),(*P[2],h),.11,'timber',4)
        e=r+over; k=1.75; prof=[(e-.25,h-.10),(e,h-.02),(e+.03,h+.16)]+[(e*(1-t),h+.22+k*t**.92) for t in np.linspace(.08,.96,7)]+[(.16,h+k+.38),(0,h+k+.45)]; lathe(g,prof,N,I['thatch'],smooth=True); lathe(g,[(0,h+k*.55),(e-.25,h-.10)],N,I['timber'])
        if not lite:
            for i in range(24): a=2*np.pi*i/24; Q=[(q*np.cos(a+s_),q*np.sin(a+s_),z+.015) for (q,z),s_ in zip(prof[2:-1],np.linspace(0,.5,len(prof)-3))]; [rod(g,u,v,.018,'thatch',3) for u,v in zip(Q[:-1],Q[1:])]
            lathe(g,[(1.35,.1),(1.35,.55),(1.15,.55),(1.0,.45),(0,.45)],26,I['granite']);
            m=M(); lathe(m,[(0,-.17),(.58,-.17),(.62,-.10),(.62,.10),(.58,.17),(0,.17)],22,I['granite']); g.merge(m,T((.72,0,1.05),ry=np.pi/2)); rod(g,(0,0,.4),(0,0,1.7),.11,'timber',8); rod(g,(-.2,0,1.05),(2.3,0,1.05),.07,'timber',7)
        out.append(S)
    return out[0],out[1],[]
def zodiac(r=4.3,h=1.18):
    """twelve standing officials with the heads of the zodiac animals in a ring, a drum in the middle, a low round bench about them"""
    from works import ball
    out=[]
    for lite in(True,False):
        S=H.Scene(); g=S.g('b'); N=20 if lite else 56; lathe(g,[(r+.6,-.4),(r+.6,.42),(r+.1,.46),(r+.05,.20),(0,.21)],N,I['granite']); lathe(g,[(.62,.2),(.55,.95),(.52,1.0),(0,1.0)],16,I['blackmetal'])
        if not lite: lathe(g,[(.60,.98),(.60,1.06),(0,1.07)],20,I['granite']); [box(g,(0,0,0),(.13,.02,.26),0,I['gold'],.5,T=T((.60*np.cos(a),.60*np.sin(a),.60),rz=a+np.pi/2)) for a in np.arange(12)*np.pi/6]
        for i in range(12):
            a=2*np.pi*i/12+.13; m=M(); G_='oldgranite'; box(m,(0,0,.10),(.62,.55,.16),.01,I[G_],.4); lathe(m,[(.27,.18),(.24,.42),(.215,.72),(.25,.92),(.23,1.04),(.10,1.12)][::(2 if lite else 1)],5 if lite else 14,I[G_],sy=.78)
            if not lite:
                for s in(-1,1): lathe(m,[(.075,0),(.095,.34),(.085,.42)],8,I[G_],c=(s*.235,-.03,.62)); ball(m,(s*.15,-.20,.72),.085,G_,(1.5,1,1),8)
                box(m,(0,-.20,.45),(.12,.05,.50),.01,I[G_],.3)
            k=((.10,.16,0),(.12,.13,1),(.13,.14,0),(.12,.10,2),(.12,.20,1),(.10,.17,0),(.11,.21,2),(.11,.18,1),(.13,.10,0),(.11,.12,3),(.12,.17,2),(.14,.15,2))[i]; ball(m,(0,-.01,1.24),.135,G_,(k[0]/.12,1.05,1.12),5 if lite else 12)
            if not lite:
                ball(m,(0,-.05-k[1]*.62,1.20),.072,G_,(1,k[1]/.085,.85),8); e=k[2]
                for s in(-1,1): ball(m,(s*.09,.0,1.38),.045,G_,((.9,.5,1.),(.6,.5,2.2),(1.1,.5,1.3),(.4,1.2,1.6))[e],6)
            g.merge(m,T((3.05*np.cos(a),3.05*np.sin(a),.20),rz=a+np.pi/2))
        out.append(S)
    return out[0],out[1],[]
def poles(at,wires=(),h=7.2):
    """concrete power poles with a cross-arm, insulators and slack wires. at: [x, y, z, turn]; wires: pairs of pole numbers"""
    from sights import rod
    S=H.Scene(); g=S.g('b'); E=[]
    for x,y,z,a in at:
        c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); rod(g,(x,y,z-.3),(x,y,z+h),.13,'concrete',10); e=[]
        for q,l in((h-.35,.85),(h-1.0,.6)): rod(g,(x-c*l,y-s*l,z+q),(x+c*l,y+s*l,z+q),.045,'steel',4); [(rod(g,(x+c*l*k,y+s*l*k,z+q),(x+c*l*k,y+s*l*k,z+q+.18),.05,'white',6),e.append((x+c*l*k,y+s*l*k,z+q+.18))) for k in(-.9,.9)]
        lathe(g,[(.17,h-2.5),(.17,h-1.8),(0,h-1.75)],8,I['steel'],c=(x+c*.32,y+s*.32,z)); E.append(e)
    for i,j in wires:
        for p,q in zip(E[i],E[j]): p,q=np.array(p),np.array(q); Q=[p+(q-p)*t-[0,0,.03*np.linalg.norm(q-p)*4*t*(1-t)] for t in np.linspace(0,1,9)]; [rod(g,u,v,.012,'blackmetal',3) for u,v in zip(Q[:-1],Q[1:])]
    return S,None,[]
MAKE=dict(shop=shop,frontage=frontage,school=school,slatehouse=slatehouse,millshed=millshed,zodiac=zodiac,poles=poles)
