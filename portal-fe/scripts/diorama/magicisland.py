"""The storybook castle on the island of Seokchon Lake, seen from outside: gate blocks with battlements, a keep with a half-timbered top, round towers under blue cones.
Plan from the map, heights and radii read off photographs taken from two sides and from above.
Makers follow landmarks.py: local axes front = -Y (the side of the bridge), x right, z up, metres, returning (far, near, parts); z = 0 is the ground the castle stands on."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt,poly,quad,bump,wall,hole,ogive,head,frame_y
from steam import tube
CL,ST,BR,RF,HP,TB='castlelime','pinkashlar','motleybrick','fleckshingle','fleckhip','taupetimber'
DK,GD,GL,LD='dark','goldleaf','glass','ashpaver'
TAU=2*np.pi
Fr=lambda y:T((0,y,0))                                     # a wall that looks to the bridge: x as in the plan
Bk=lambda y:frame((0,y,0),(-1,0,0),(0,-1,0),(0,0,1))       # a wall that looks away from it: x runs the other way
Rt=lambda x:frame((x,0,0),(0,1,0),(-1,0,0),(0,0,1))        # looks to +x, x of the wall = y of the plan
Lf=lambda x:frame((x,0,0),(0,-1,0),(1,0,0),(0,0,1))        # looks to -x, x of the wall = -y of the plan
on=lambda c,r,a:frame_y((c[0]+np.cos(a)*r,c[1]+np.sin(a)*r),(np.cos(a),np.sin(a)))   # upright tangent frame on a round tower
rect=lambda x0,x1,z0,z1:[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def turn(g,c,prof,mat,n=20,a0=0.,a1=TAU,soft=False,flat=False,rnd=.5):
    """turned surface about the upright through c: prof = [(radius, z)] from the bottom up the outside. soft: rounded along the profile too; flat: a many-sided tower"""
    a=np.linspace(a0,a1,n+1); P=np.array([np.c_[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,np.full(n+1,z)] for r,z in prof]); k=.62*max(r for r,_ in prof); s=np.r_[0,np.cumsum([np.hypot(b[0]-a_[0],b[1]-a_[1]) for a_,b in zip(prof,prof[1:])])]; U=np.stack([np.broadcast_to(a*k,(len(prof),n+1)),np.broadcast_to((s+prof[0][1])[:,None],(len(prof),n+1))],2)
    m=(lambda i:mat) if isinstance(mat,str) else (lambda i:mat[i])
    if soft: grid(g,P,I[m(0)],uv=U,smooth=not flat,rnd=rnd,flip=True)
    else: [grid(g,P[i:i+2],I[m(i)],uv=U[i:i+2],smooth=not flat,rnd=rnd,flip=True) for i in range(len(prof)-1)]
def deck(g,q,z,mat=LD):
    q=np.asarray(q,float); t,_=tri(q); g.add(np.c_[q,np.full(len(q),z)],[[int(i) for i in (x if np.cross(q[x[1]]-q[x[0]],q[x[2]]-q[x[0]])>0 else x[::-1])] for x in t],None,I[mat],.5)
def disc(g,c,r,z,mat=LD,n=16): deck(g,np.c_[c[0]+np.cos(np.arange(n)/n*TAU)*r,c[1]+np.sin(np.arange(n)/n*TAU)*r],z,mat)
def sides(q):
    """walls of a plan ring that runs anticlockwise: frame, length and how far a band that stands 1 m out reaches past each end"""
    q=np.asarray(q,float); n=len(q); d=np.roll(q,-1,0)-q; L=np.hypot(*d.T); d/=L[:,None]; e=[np.tan(np.arctan2(np.cross(d[i-1],d[i]),d[i-1]@d[i])/2) for i in range(n)]; return [(frame((*q[i],0),(*d[i],0),(-d[i][1],d[i][0],0),(0,0,1)),L[i],(e[i],e[(i+1)%n])) for i in range(n)]
def rim(g,W,a,b,p,mat,y=0.,shut=False):
    """moulding between the inner outline a and the outer one b, standing p out of the plane y"""
    a,b=np.asarray(a,float),np.asarray(b,float); n=len(a); at=lambda q,d:(q[0],y-d,q[1])
    for i in range(n if shut else n-1):
        j=(i+1)%n; quad(g,W,at(a[i],p),at(b[i],p),at(b[j],p),at(a[j],p),mat); quad(g,W,at(b[i],p),at(b[i],0),at(b[j],0),at(b[j],p),mat); quad(g,W,at(a[i],0),at(a[i],p),at(a[j],p),at(a[j],0),mat)
def arched(x,w,z0,spring,rise,pointed=True,n=7):
    """outline of an arched opening from the lower right round to the lower left"""
    q=(ogive(w,spring,rise,n) if pointed else head(w,spring,rise,2*n)); return np.r_[[(w/2,z0)],q,[(-w/2,z0)]]+[x,0]
def light(g,W,x,w,z0,spring,rise,fine,t=.14,p=.09,pointed=True,pane=GL,mat=CL,lead=0,n=6,y=0.):
    """window drawn on a wall: dark pane, moulding round it, leaded panes"""
    a=arched(x,w,z0,spring,rise,pointed,n); poly(g,W,a,y-.03,pane)
    if not fine: return
    b=arched(x,w+2*t,z0,spring,rise+t*(1.25 if pointed else 1.),pointed,n); rim(g,W,a,b,p,mat,y); bump(g,W,x-w/2-t*1.3,x+w/2+t*1.3,z0-.13,z0,p+.05,mat,y)
    for i in range(1,lead): bump(g,W,x-w/2+w*i/lead-.018,x-w/2+w*i/lead+.018,z0,spring+rise*.45,.055,TB,y,cap=False)
    if lead: [bump(g,W,x-w/2,x+w/2,z-.016,z+.016,.05,TB,y,cap=False) for z in np.arange(z0+.4,spring+.05,.42)]
def slit(g,W,x,z0,z1,fine,w=.20,t=.09,y=0.):
    poly(g,W,rect(x-w/2,x+w/2,z0,z1),y-.03,DK)
    if fine: rim(g,W,rect(x-w/2,x+w/2,z0,z1),rect(x-w/2-t,x+w/2+t,z0-t,z1+t),.06,CL,y,True)
def patch(g,W,x0,x1,z0,z1,teeth=(1,1),mat=ST,p=.045,e=.20,h=.31):
    """field of bare stone in the render, its ends toothed course by course"""
    n=max(1,int(round((z1-z0)/h))); z=np.linspace(z0,z1,n+1); R=[(x1-(e if teeth[1] and i%2 else 0),v) for i in range(n) for v in z[i:i+2]]; L=[(x0+(e if teeth[0] and i%2 else 0),v) for i in range(n) for v in z[i:i+2]]; poly(g,W,R+L[::-1],-p,mat)
def merlon(h=1.1,w=1.,d=.44):
    """block of a battlement with a weathered top: unit width, its outer face at y=0"""
    m=M(); q=[(0,0),(0,h-.24),(d*.48,h),(d,h-.10),(d,0)]
    for a,b in zip(q,q[1:]): L=np.hypot(b[0]-a[0],b[1]-a[1]); m.add(np.array([(-w/2,*a),(w/2,*a),(w/2,*b),(-w/2,*b)]),[[0,1,2,3]],[[(0,0),(w,0),(w,L),(0,L)]],I[CL],.5)
    for s in(-1,1): m.add(np.array([(s*w/2,y,z) for y,z in q]),[[0,4,3,2,1] if s<0 else [0,1,2,3,4]][:1] if s<0 else [[4,3,2,1,0][::-1]],None,I[CL],.5)
    return m
def battle(S,g,W,L,zf,e=(0.,0.),out=.40,h=1.05,pitch=1.10,w=.70,drop=.95,d=.44,corner=(1,1),fine=True):
    """battlement along a wall: a band that stands out on stepped corbels, and the blocks on it. zf: foot of the gaps"""
    a,b=-e[0]*out,L+e[1]*out; y0,y1=-out,d-out; lo=zf-drop; q=lambda *v:quad(g,W,*v,CL)
    q((a,y0,lo),(b,y0,lo),(b,y0,zf),(a,y0,zf)); q((a,0,lo),(b,0,lo),(b,y0,lo),(a,y0,lo)); q((a,y0,zf),(b,y0,zf),(b,y1,zf),(a,y1,zf)); q((b,y1,zf-1.),(a,y1,zf-1.),(a,y1,zf),(b,y1,zf))
    c0,c1=(.95*k for k in corner); u,v=a+c0,b-c1; X=[((a+u)/2,c0)]*bool(corner[0])+[((v+b)/2,c1)]*bool(corner[1]); k=max(0,int(round((v-u-(pitch-w))/pitch)))
    gap=(v-u-k*w)/(k+1); X+=[(u+gap+(w+gap)*i+w/2,w) for i in range(k)]
    for x,t in X:
        S.put('isle_merlon',W@T((x,y0,zf))@np.diag([t,1,h/1.1,1]))
        bump(g,W,x-t*.5,x+t*.5,lo-.34,lo,out*.80,CL); fine and bump(g,W,x-t*.30,x+t*.30,lo-.66,lo-.34,out*.48,CL)
def crown(S,g,c,r,zf,k,out=.35,h=1.05,drop=1.05,n=24,fine=True,ph=0.,a=(0.,TAU),lean=0.):
    """battlement round a tower"""
    R=r+out; turn(g,c,[(r,zf-drop-.16),(R-lean,zf-drop+.05),(R,zf),(R-.42,zf),(R-.42,zf-.95)],CL,n,*a)
    for i in range(k):
        t=a[0]+(a[1]-a[0])*(i+.5)/k+ph; e=(a[1]-a[0])/k*R*.57; S.put('isle_merlon',on(c,R+.02,t)@T((0,.03,zf))@np.diag([e,1,h/1.1,1]))
        if fine: W=on(c,r,t); bump(g,W,-e*.36,e*.36,zf-drop-.44,zf-drop-.06,out*.74,CL); bump(g,W,-e*.22,e*.22,zf-drop-.74,zf-drop-.44,out*.44,CL)
def cone(g,c,r,ze,zt,mat=RF,n=20,bell=.5,neck=None,tip=.14,flat=False,ph=0.,soffit=CL):
    """conical roof with flared eaves over a moulded neck. bell: radius where the flare has ended, as a share of the eaves"""
    h=zt-ze; f=lambda s:r*(bell+(1-bell)*(1-min(1.,s/.20))**2.1); L=[(r,ze),(r,ze+.05)]+[(f(s)*(1-.0*s),ze+.05+h*s) for s in(.05,.11,.20)]; L[-1]=(r*bell,ze+.05+h*.20); L+=[(r*bell+(tip-r*bell)*s,ze+.05+h*(.20+.80*s)) for s in(.33,.66,1.)]
    turn(g,c,L,mat,n,ph,ph+TAU,soft=not flat,flat=flat); k=neck or r*.6; turn(g,c,[(k,ze-.46),(k+.05,ze-.40),(r*.5+k*.5,ze-.16),(r*.93,ze-.10),(r*.94,ze-.01),(r,ze)],soffit,n,ph,ph+TAU,flat=flat)
def finialmesh(fine):
    """gilded spear for the tip of a cone, 1 unit = its real size for a cone of middling girth: foot at z=0, 5.4 m tall, with wrought scrolls"""
    m=M(); turn(m,(0,0),[(.19,-.10),(.20,.06),(.13,.10),(.145,.22),(.16,.34),(.085,.95),(.10,1.02),(.05,1.10),(.032,1.5),(.022,5.0)],GD,8 if fine else 5); turn(m,(0,0),[(.02,4.9),(.075,5.02),(.05,5.16),(.0,5.42)],GD,6 if fine else 4)
    if fine:
        for z,s in((1.75,1.),(2.55,.72),(3.35,.5)):
            for a in range(4):
                t=np.linspace(0,1,7); r_=.05+s*.42*np.sin(t*np.pi*.62); y=z+s*(.62*t-.16*np.sin(t*np.pi*2)); P=np.c_[np.cos(a*np.pi/2+.4)*r_,np.sin(a*np.pi/2+.4)*r_,y]; W=.014; n_=np.array([-np.sin(a*np.pi/2+.4),np.cos(a*np.pi/2+.4),0])*W
                for p,q in zip(P,P[1:]): m.add(np.array([p-n_,q-n_,q+n_,p+n_]),[[0,1,2,3],[3,2,1,0]],None,I[GD],.5); d=np.array([0,0,W*1.6]); m.add(np.array([p-d,p+d,q+d,q-d]),[[0,1,2,3],[3,2,1,0]],None,I[GD],.5)
    return m
def lampmesh():
    """flood lamp of black iron on a short pole, as they stand on the terraces"""
    m=M(); turn(m,(0,0),[(.09,0),(.09,.08),(.028,.12),(.028,1.25)],'blackmetal',5); turn(m,(0,0),[(.07,1.25),(.20,1.58),(.20,1.66),(.0,1.72)],'blackmetal',4,np.pi/4,np.pi/4+TAU,flat=True); return m
def rails(m,g,path,z,h=.95,pitch=.34):
    """balustrade along a plan path: rail, foot and turned posts"""
    path=np.asarray(path,float)
    for a,b in zip(path,path[1:]):
        L=np.hypot(*(b-a)); W=frame((*a,z),(*(b-a)/L,0),(-(b-a)[1]/L,(b-a)[0]/L,0),(0,0,1)); box(g,(L/2,0,h-.07),(L+.14,.26,.14),0,I[CL],.5,T=W); box(g,(L/2,0,.06),(L+.10,.24,.12),0,I[CL],.5,T=W); k=max(1,int(L/pitch)); [m.append(W@T((L*(i+.5)/k,0,.12))@np.diag([1,1,(h-.26)/.7,1])) for i in range(k)]
def balustermesh():
    m=M(); turn(m,(0,0),[(.085,0),(.05,.10),(.09,.27),(.045,.52),(.08,.70)],CL,6,soft=True); return m
def shield(g,W,x,z,w,h,p,mat,sign=None,edge=None):
    """heater shield whose middle is at x,z"""
    t=np.linspace(0,1,6); R=[(w/2*(1-s**2.4*.98),h/2-h*(.35+.65*s)) for s in t]; q=np.array([(-w/2,h/2)]+[(-a,b) for a,b in R]+[(a,b) for a,b in R[::-1]]+[(w/2,h/2)])+[x,z]
    if edge: extrude(g,(q-[x,z])*1.14+[x,z],p*.8,I[edge],T=W@T((0,-p*.4,0)))
    extrude(g,q,p,I[mat],T=W@T((0,-p/2,0)))
    if sign=='cross': [bump(g,W,x-a,x+a,z+.04-b,z+.04+b,p+.02,'white') for a,b in((w*.30,h*.07),(w*.085,h*.25))]
    if sign=='lilies': [extrude(g,np.array([(0,-.16),(.10,0),(0,.17),(-.10,0)])*w+[x+u*w,z+v*h],.02,I[GD],T=W@T((0,-p-.01,0))) for u,v in((-.24,.20),(.24,.20),(0,-.16))]
    if sign=='eagle': extrude(g,np.array([(0,-.34),(.10,-.20),(.30,-.16),(.36,.16),(.12,.10),(0,.30),(-.12,.10),(-.36,.16),(-.30,-.16),(-.10,-.20)])*w+[x,z+.03],.02,I[DK],T=W@T((0,-p-.01,0)))
def grille(g,W,x,w,z0,top,fine,y=0.,step=.42,tip=True):
    """portcullis of flat oak bars. top(x): height of the arch above each bar"""
    n=int(w/step); X=x-w/2+(np.arange(n)+.5)*w/n
    for v in X: bump(g,W,v-.075,v+.075,z0-(.0 if tip else 0),top(v-x),.10,'timber',y,cap=False); tip and poly(g,W,[(v-.075,z0),(v,z0-.32),(v+.075,z0)][::1],y-.06,'timber')
    for z in np.arange(z0+.12,max(top(v-x) for v in X),.34):
        s=[v for v in np.linspace(-w/2,w/2,25) if top(v)>z+.05]
        if s: bump(g,W,x+min(s),x+max(s),z,z+.14,.13,'timber',y,cap=False)
def curvedstair(S,g,path,w,steps,foot,fine,low=None,cap=ST):
    """stair that climbs round a bend between parapets. path: (x,y,z) of its middle line; low(t): underside of the side walls at the share t of its length, None = down to the ground"""
    P=np.asarray(path,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; from scipy.interpolate import PchipInterpolator as PI_; n=44 if fine else 22; u=np.linspace(0,s[-1],n); C=np.c_[PI_(s,P[:,0])(u),PI_(s,P[:,1])(u),PI_(s,P[:,2])(u)]; d=np.gradient(C[:,:2],axis=0); d/=np.hypot(*d.T)[:,None]; N=np.c_[-d[:,1],d[:,0]]; t=u/s[-1]; lo=np.array([foot if low is None else max(foot,low(k)) for k in t]); h=1.02
    def strip(a,b,za,zb,mat,flip=False): X=np.stack([np.c_[C[:,:2]+N*a,za],np.c_[C[:,:2]+N*b,zb]],1); grid(g,X,I[mat],uv=np.stack([np.stack([u,za*0.+(0 if a!=b else za)],1),np.stack([u,(np.abs(b-a)+0*zb) if a!=b else zb],1)],1),smooth=True,rnd=.5,flip=flip)
    z=C[:,2]
    for e in(-1,1):
        o,i=e*(w/2+.28),e*w/2; strip(o,o,lo,z+h,CL,e<0); strip(i,i,z-.05,z+h,CL,e>0); k=e*.05; strip(o+k,i-k,z+h+.12,z+h+.12,cap,e>0); strip(o+k,o+k,z+h-.02,z+h+.12,cap,e<0); strip(i-k,i-k,z+h-.02,z+h+.12,cap,e>0)
        strip(o+e*.10,o+e*.10,z-.30,z-.08,CL,e<0); strip(o+e*.10,o,z-.08,z-.08,CL,e>0); strip(o+e*.10,o,z-.30,z-.30,CL,e<0)
        if fine:
            for v in np.arange(1.,s[-1]-.6,1.25): q=np.array([np.interp(v,u,C[:,j]) for j in range(3)]); m_=np.array([np.interp(v,u,N[:,j]) for j in(0,1)]); m_/=np.hypot(*m_); W=frame_y(q[:2]+m_*o,m_*e); poly(g,W,rect(-.09,.09,q[2]+.36,q[2]+.84),-.03,DK)
    strip(w/2+.28,-w/2-.28,lo,lo,CL,False)
    k=steps if fine else 1
    if fine:
        L=np.linspace(0,1,steps+1)
        for a,b in zip(L,L[1:]):
            A,B=[np.array([np.interp(v*s[-1],u,X) for X in(*C.T,*N.T)]) for v in(a,b)]; q=[(A[:2]+A[3:]*w/2),(A[:2]-A[3:]*w/2),(B[:2]-B[3:]*w/2),(B[:2]+B[3:]*w/2)]; zt=B[2]; g.add(np.array([(*q[0],A[2]),(*q[1],A[2]),(*q[1],zt),(*q[0],zt),(*q[2],zt),(*q[3],zt)]),[[0,1,2,3],[3,2,4,5]],None,I['granite'],.5)
    else: strip(w/2,-w/2,z,z,'granite',False)
def castle():
    def make(fine):
        S=H.Scene(); g=S.g('b'); N=24 if fine else 12; S.lib['isle_merlon']=('m',merlon()); S.lib['isle_finial' if fine else 'isle_finial_far']=('m',finialmesh(fine)); FN='isle_finial' if fine else 'isle_finial_far'; bal=[]; lo=-1.7
        if fine: S.lib['isle_lamp']=('m',lampmesh()); S.lib['isle_baluster']=('m',balustermesh())
        spear=lambda c,z,s=1.,t=1.:S.put(FN,T((*c,z))@np.diag([s,s,t,1.]))
        box_=lambda q,z0,z1,mat=CL,top=LD:([quad(g,W,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),mat) for W,L,_ in sides(q)],deck(g,q,z1,top))
        R4=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        # ---- the gate that looks to the bridge: a pointed recess the height of the block, a smaller pointed door within it
        xc=-.55; F=Fr(-12.2); q=R4(-5.9,4.9,-12.2,-7.); wall(g,F,-5.9,4.9,lo,12.,[hole(xc,lo,4.9,10.75,4.5,True)],CL,.75); A=sides(q)
        for i in(1,3): W,L,_=A[i]; quad(g,W,(0,0,lo),(L,0,lo),(L,0,12.),(0,0,12.),CL)
        deck(g,q,11.9); [battle(S,g,A[i][0],A[i][1],12.3,A[i][2] if i==0 else (A[i][2][0],0.) if i==1 else (0.,A[i][2][1]),fine=fine,corner=(1,1) if i==0 else (1,0) if i==1 else (0,1)) for i in(0,1,3)]
        K=Fr(-11.45); wall(g,K,-3.3,2.2,lo,11.2,[hole(xc,lo,4.3,5.5,2.4,True)],ST,.6); rim(g,F,arched(xc,4.9,6.25,6.25,4.5)[1:-1],arched(xc,5.9,6.25,6.25,5.0)[1:-1],.18,CL); rim(g,K,arched(xc,4.3,lo,3.1,2.4),arched(xc,5.1,lo,3.1,2.85),.24,CL)
        bump(g,K,xc-.55,xc+.55,5.7,10.9,.16,CL); slit(g,K,xc,7.6,9.0,fine,y=-.16); bump(g,F,xc-.45,xc+.45,10.55,11.3,.52,CL); bump(g,K,xc-.42,xc+.42,5.35,6.2,.50,CL)
        for a,b in((-5.9,-3.45),(2.35,4.9)): bump(g,F,a-.02,b,6.05,6.20,.14,CL); bump(g,F,a-.02,b,6.20,6.42,.24,CL); bump(g,F,a-.02,b,lo,-.6,.14,CL)
        for s,W in((1,Rt(4.9)),(-1,Lf(-5.9))): a,b=(-12.2,-7.) if s>0 else (7.,12.2); bump(g,W,a,b,6.05,6.42,.20,CL)
        patch(g,F,-5.5,-4.15,-.4,5.4,(1,1)); patch(g,F,3.05,4.5,-.4,5.4,(1,1)); o=ogive(5.9,6.25,5.0,8)+[xc,0]; o=o[(o[:,1]>6.7)&(o[:,1]<10.9)]; r_=o[o[:,0]>xc]; l_=o[o[:,0]<xc]
        poly(g,F,np.r_[r_,[(3.1,10.9),(3.1,6.75),(np.interp(6.75,[6.25,r_[0,1]],[xc+2.95,r_[0,0]]),6.75)]],-.045,ST); poly(g,F,np.r_[l_,[(np.interp(6.75,[6.25,l_[-1,1]],[xc-2.95,l_[-1,0]]),6.75),(-4.2,6.75),(-4.2,10.9)]],-.045,ST)
        for x in(-3.72,2.62):
            bump(g,F,x-.36,x+.36,lo,.85,.40,CL); fine and turn(g,(x,-12.42),[(.20,.85),(.20,1.02),(.13,1.10),(.13,5.5),(.20,5.66),(.24,6.05)],CL,10)
        for x in(-4.72,3.62):   # hangings either side of the arch
            b=np.array([(-.72,10.85),(-.72,7.5),(0,6.95),(.72,7.5),(.72,10.85)])+[x,0]; poly(g,F,b,-.12,'white'); poly(g,F,(b-[x,8.9])*[.84,.93]+[x,8.9],-.14,'skycloth'); fine and (shield(g,F@T((0,-.14,0)),x,9.3,.66,.86,.03,'inkfront' if 'inkfront' in I else DK,None,'white'),[poly(g,F,np.array([(-.10,-.16),(.10,-.16),(.10,.16),(-.10,.16)])@np.array([(.707,.707),(-.707,.707)])+[x+u,v],-.16,'white') for v in(8.25,10.35) for u in(-.34,0.,.34)])
        crest(g,F,-.5,12.35,fine); figure(g,(-.5,-12.42),13.62,fine)
        top=lambda v:3.1+np.interp(abs(v),*zip(*sorted((abs(a),b-3.1) for a,b in ogive(4.3,3.1,2.4,8) if a>=0)))
        # ---- passage through the castle
        x0,x1=xc-2.15,xc+2.15; ys=np.linspace(-10.9,12.0,9); [(quad(g,Lf(x1),(-b,0,lo),(-a,0,lo),(-a,0,4.9),(-b,0,4.9),'umber'),quad(g,Rt(x0),(a,0,lo),(b,0,lo),(b,0,4.9),(a,0,4.9),'umber'),g.add([(x0,a,4.9),(x0,b,4.9),(x1,b,4.9),(x1,a,4.9)],[[0,1,2,3]],None,I['timber'],.5)) for a,b in zip(ys,ys[1:])]
        poly(g,Fr(-10.9),[(x0,4.9),(x1,4.9),(x1,6.),(x0,6.)],0.,DK); poly(g,Bk(12.0),rect(-x1,-x0,4.9,6.),0.,DK); deck(g,R4(x0,x1,-10.9,11.9),lo+1.0+.02,'jetgrey'); fine and grille(g,Fr(-11.0),xc,4.2,3.6,top,fine)
        # ---- body between the gates, and the terrace that carries the keep
        q=R4(-7.,6.9,-7.,4.6); A=sides(q)
        for W,L,_ in(A[1],A[3]): quad(g,W,(0,0,lo),(L,0,lo),(L,0,11.9),(0,0,11.9),CL)
        for W,a,b in((Fr(-7.),x0,x1),(Bk(4.6),-x1,-x0)): e0,e1=(-7.,6.9) if W[1,3]<0 else (-6.9,7.); quad(g,W,(e0,0,lo),(a,0,lo),(a,0,11.9),(e0,0,11.9),CL); quad(g,W,(b,0,lo),(e1,0,lo),(e1,0,11.9),(b,0,11.9),CL); quad(g,W,(a,0,4.9),(b,0,4.9),(b,0,11.9),(a,0,11.9),CL)   # open where the passage runs through
        deck(g,q,11.9); battle(S,g,Fr(-7.)@T((4.9,0,0)),2.,12.15,(0,1.),corner=(0,1),fine=fine); battle(S,g,Rt(6.9)@T((-7.,0,0)),11.6,12.15,(1.,0),corner=(1,0),fine=fine); battle(S,g,Lf(-7.)@T((-4.6,0,0)),11.6,12.15,(0,0),corner=(0,0),fine=fine)
        W=Fr(-7.); bump(g,W,4.9,7.05,6.1,6.45,.16,CL); bump(g,Rt(6.9),-7.1,4.6,6.9,7.1,.10,CL)
        for x in(5.5,6.35): slit(g,W,x,8.9,10.6,fine); poly(g,W,[(x,7.2),(x+.17,7.55),(x,7.9),(x-.17,7.55)],-.03,ST)
        [slit(g,Rt(6.9),y,8.9,10.5,fine) for y in(-5.9,-1.2,1.4)]
        # ---- lower wing on the west with its three slender towers
        x0,x1=6.9,10.3; q=R4(x0,x1,-7.,6.9); A=sides(q); zt=6.95; W=Fr(-7.); quad(g,W,(x0,0,lo),(x1,0,lo),(x1,0,zt),(x0,0,zt),CL); quad(g,A[2][0],(0,0,lo),(x1-5.,0,lo),(x1-5.,0,zt),(0,0,zt),CL); wall(g,Rt(x1),-7.,6.9,lo,zt,[hole(1.2,lo,3.6,5.0,1.8)],CL,1.1); quad(g,Rt(x1-1.1),(-.7,0,lo),(3.1,0,lo),(3.1,0,5.1),(-.7,0,5.1),DK)
        deck(g,R4(5.,x1,-7.,6.9),6.6); battle(S,g,W@T((x0,0,0)),x1-x0,7.05,(0,1),corner=(0,1),fine=fine); battle(S,g,A[1][0],A[1][1],7.05,(1,1),fine=fine); battle(S,g,A[2][0],3.3,7.05,(1,0),corner=(1,0),fine=fine)
        rim(g,Rt(x1),arched(1.2,3.6,lo,3.2,1.8,False),arched(1.2,4.3,lo,3.2,2.15,False),.12,CL); patch(g,Rt(x1),3.9,6.6,-.9,4.1); patch(g,Rt(x1),-6.5,-1.7,-.9,4.1); bump(g,Rt(x1),-7.,6.9,lo,-.8,.16,CL); [slit(g,Rt(x1),y,4.5,5.3,fine,.16) for y in(-4.6,-3.2,4.6,5.5)]
        a=arched(8.55,2.5,2.45,2.95,1.25,False,8); poly(g,W,a,-.03,CL); rim(g,W,a,arched(8.55,3.0,2.45,2.95,1.5,False,8),.13,ST); [light(g,W,8.55+d,.62,.55,1.9,.38,fine,.10,.08) for d in(-.42,.42)]; fine and [rim(g,W,np.c_[np.cos(t)*.24,np.sin(t)*.24]+[8.55+u,v],np.c_[np.cos(t)*.34,np.sin(t)*.34]+[8.55+u,v],.07,CL,0.,True) for t in[np.arange(9)/9*TAU] for u,v in((0,3.62),(-.55,3.15),(.55,3.15))]
        c=(8.0,5.2); turn(g,c,[(.5,2.9),(1.25,3.9),(1.25,4.05),(1.75,4.55),(1.75,4.7),(2.1,5.2),(2.1,5.9)],CL,N); crown(S,g,c,2.05,6.95,13,fine=fine,n=N); disc(g,c,2.0,6.62); patch(g,Bk(6.9),-9.9,-5.9,-1.,2.7); patch(g,Bk(6.9),-9.9,-8.9,2.7,4.8)
        for (x,y),tip,ze,r,foot,bay in(((8.5,-3.3),17.2,13.4,1.3,6.6,(8.95,10.25)),((8.3,1.6),17.0,13.4,1.25,6.6,(9.05,10.35)),((8.0,5.2),15.4,12.6,1.2,6.6,None)):
            c=(x,y); s=r*.66; cone(g,c,r,ze,tip,RF,N-4,.55,s,.12); spear(c,tip-.1,.85,.8); turn(g,c,[(s+.16,foot),(s+.16,foot+.9),(s+.02,foot+1.15),(s+.02,ze-.44)],CL,N-4)
            [slit(g,on(c,s+.02,a),0,ze-2.5,ze-1.05,fine,.16,.07) for a in np.radians((-90,-30,30,90,150,210))[::1 if fine else 2]]
            if bay:
                z0,z1=bay; turn(g,c,[(s,z0-1.1),(s+.10,z0-1.0),(s+.42,z0-.25),(s+.42,z0-.12),(s+.52,z0-.05),(s+.52,z0+.10),(s+.40,z0+.12),(s+.40,z1-.16),(s+.54,z1-.12),(s+.54,z1+.04),(s+.26,z1+.04),(s+.26,z1-.6)],CL,N-4)
                if fine: [bump(g,on(c,s+.40,a),-.07,.07,z0+.12,z1-.16,.10,CL) for a in np.arange(20)/20*TAU]
        # ---- the gate that looks away from the bridge
        q=R4(-7.7,5.,4.6,12.6); A=sides(q); B=Bk(12.6); wall(g,B,-5.,7.7,lo,6.9,[hole(.5,lo,3.8,5.55,1.9)],CL,.6); [quad(g,A[i][0],(0,0,lo),(A[i][1],0,lo),(A[i][1],0,6.9),(0,0,6.9),CL) for i in(1,3)]; deck(g,q,6.6)
        W=A[1][0]; battle(S,g,W,A[1][1],7.05,(0,1),corner=(0,1),fine=fine); battle(S,g,A[3][0],A[3][1],7.05,(1,0),corner=(1,0),fine=fine); battle(S,g,B@T((-5.,0,0)),2.7,7.05,(1,0),corner=(1,1),fine=fine); battle(S,g,B@T((3.5,0,0)),4.2,7.05,(0,1),corner=(1,1),fine=fine)
        q=lambda a,b,z0,z1,y=0.:([quad(g,B,(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1),CL),quad(g,B,(b,y+.44,z0),(a,y+.44,z0),(a,y+.44,z1),(b,y+.44,z1),CL),quad(g,B,(a,y,z1),(b,y,z1),(b,y+.44,z1),(a,y+.44,z1),CL),quad(g,B,(b,y,z0),(b,y+.44,z0),(b,y+.44,z1),(b,y,z1),CL),quad(g,B,(a,y+.44,z0),(a,y,z0),(a,y,z1),(a,y+.44,z1),CL)])
        q(-2.3,3.5,6.9,7.75); [q(a,b,7.75,z) for a,b,z in((-2.3,-1.75,8.35),(-1.25,-.65,8.85),(.02,1.02,9.55),(1.65,2.25,8.95),(2.85,3.5,8.4))]
        for k,t in enumerate((.30,.55,.80)): rim(g,B,arched(.5,3.8+2*(t-.25),lo,3.65,1.9+t-.25,False),arched(.5,3.8+2*t,lo,3.65,1.9+t,False),.30-.09*k,CL)
        patch(g,B,-4.6,-2.35,-.9,5.0); patch(g,B,3.45,7.3,-.9,5.0); patch(g,Rt(5.),7.3,12.2,-.9,5.0); patch(g,Lf(-7.7),-12.2,-7.,-.9,5.0); grille(g,B@T((0,.3,0)),.5,3.7,3.95,lambda v:3.65+np.sqrt(max(0.,1.9**2-v*v)),fine)
        for u,z,w,h,m,sg in((.55,6.95,.95,1.45,'tubeblue','lilies'),(1.85,6.45,.72,.9,'crimson' if 'crimson' in I else 'red','cross'),(3.05,5.85,.70,.9,'goldpaint','eagle'),(-.8,6.42,.62,.75,'white',None),(-1.95,5.75,.62,.75,'white',None)): shield(g,B,u,z,w,h,.09,m,sg if fine else None)
        # ---- house under the steep blue hip, with a stone chimney up the middle of its front
        q=R4(-4.6,4.1,3.2,8.2); [quad(g,W,(0,0,6.5),(L,0,6.5),(L,0,12.6),(0,0,12.6),ST) for W,L,_ in sides(q)[1:]]; B=Bk(8.2)
        V=[(-4.95,4.45,8.65,12.45),(-4.95,4.45,8.65,12.60),(-3.75,3.15,7.35,14.0),(-2.35,1.75,6.15,18.0)]; rf=lambda a,b,m:None
        for a,b in zip(V,V[1:]):
            p=lambda v:[(v[0],4.4),(v[1],4.4),(v[1],v[2]),(v[0],v[2])]; P_,Q_=p(a),p(b)
            for i in(1,2,3): j=(i+1)%4; c_=np.array([(*P_[i],a[3]),(*P_[j],a[3]),(*Q_[j],b[3]),(*Q_[i],b[3])]); L=np.hypot(*np.subtract(P_[j],P_[i])); M_=np.hypot(*np.subtract(Q_[j],Q_[i])); s=np.hypot(b[3]-a[3],(a[2]-b[2]) if i==2 else 1.2); o=(L-M_)/2 if i==2 else 0; z_=a[3]; g.add(c_,[[0,1,2,3]],[[(0,z_),(L,z_),(L-o,z_+s),(o,z_+s)]],I[HP],.5)
        g.add([(-4.95,4.4,12.45),(-4.95,8.65,12.45),(4.45,8.65,12.45),(4.45,4.4,12.45)],[[0,1,2,3]],None,I[TB],.5); deck(g,R4(-2.35,1.75,4.4,6.15),18.0)
        if fine: m=S.g('b'); [(box(m,((a[0]+b[0])/2,(a[1]+b[1])/2,18.0+z),(abs(a[0]-b[0])+.04,abs(a[1]-b[1])+.04,.04),0,I['blackmetal'])) for a,b in(((-2.3,6.1),(1.7,6.1)),((-2.3,4.6),(-2.3,6.1)),((1.7,4.6),(1.7,6.1))) for z in(.25,.85)]; [box(m,(x,6.1,18.45),(.035,.035,.9),0,I['blackmetal']) for x in np.linspace(-2.3,1.7,20)]
        for x in(-2.9,2.5): u=-x*1.14; poly(g,B,rect(u-.50,u+.50,6.6,9.25),-.04,'redbrown' if 'redbrown' in I else 'maroon'); fine and ([poly(g,B,rect(u+a-.17,u+a+.17,z,z+.46),-.06,GL) for a in(-.22,.22) for z in(6.9,7.45,8.0,8.55)],rim(g,B,rect(u-.50,u+.50,6.6,9.25),rect(u-.66,u+.66,6.5,9.45),.09,CL,0.,True))
        ch=[(2.30,6.5),(2.30,8.6),(2.16,8.75),(2.16,9.9),(1.75,10.5),(1.25,10.9),(1.16,11.5),(.84,12.3),(.84,13.7),(.58,14.3),(.58,19.3)]; c=(-.6,8.75)
        for (a,z0),(b,z1) in zip(ch,ch[1:]):
            da,db=[.62 if r>1 else .50 if r>.6 else .40 for r in(a,b)]; p=lambda r,d,z:np.array([(c[0]-r,c[1]-.4-(.0),z),(c[0]+r,c[1]-.4,z),(c[0]+r,c[1]-.4+2*d,z),(c[0]-r,c[1]-.4+2*d,z)]); P_,Q_=p(a,da,z0),p(b,db,z1)
            for i in range(4): j=(i+1)%4; L=np.linalg.norm(P_[j]-P_[i]); M_=np.linalg.norm(Q_[j]-Q_[i]); g.add([P_[i],P_[j],Q_[j],Q_[i]],[[0,1,2,3]],[[(0,z0),(L,z0),((L+M_)/2,z1),((L-M_)/2,z1)]],I[ST],.5)
        for z0,z1,o in((19.2,19.45,.10),(19.45,19.95,.02),(19.95,20.15,.10)): box(g,(c[0],c[1],(z0+z1)/2),(1.16+2*o,.8+2*o,z1-z0),0,I[CL])
        for s_ in(-1,1): W=Bk(8.2); u=-c[0]+s_*2.0; t=np.arange(13)/13*TAU; rim(g,W,np.c_[np.cos(t)*.20,np.sin(t)*.20]+[u,11.35],np.c_[np.cos(t)*.52,np.sin(t)*.52]+[u,11.35],.40,'rawgranite',0.,True); poly(g,W,np.c_[np.cos(t)*.22,np.sin(t)*.22]+[u,11.35],-.25,'rawgranite'); bump(g,W,u-.20,u+.20,10.45,10.95,.30,'rawgranite')
        # ---- the four round towers about the back gate
        for c,tip,ze,foot in(((4.7,6.2),19.9,14.2,lo),((-5.9,6.1),19.9,13.9,lo)):
            turn(g,c,[(2.1,foot),(2.1,9.55)],CL,N); turn(g,c,[(2.1,9.3),(2.22,9.36),(2.22,9.5),(2.1,9.56)],CL,N); crown(S,g,c,2.1,11.0,13,.36,1.0,1.05,N,fine); disc(g,c,2.1,10.5); turn(g,c,[(1.0,10.4),(1.0,10.9),(.87,11.1),(.87,ze-.4)],CL,N-4); cone(g,c,1.95,ze,tip,RF,N,.53,.87,.13); spear(c,tip-.1,1.,1.1)
        c=(-5.4,10.7); e=np.pi/8; turn(g,c,[(1.62,6.5),(1.62,7.95)],ST,8,e,e+TAU,flat=True); turn(g,c,[(1.62,7.95),(1.74,8.05),(1.74,8.35),(1.40,8.75),(1.40,9.3),(1.52,9.4),(1.52,9.55),(1.08,9.85),(1.08,12.0)],CL,8,e,e+TAU,flat=True); cone(g,c,1.62,12.3,16.,RF,8,.52,1.08,.12,True,e); spear(c,15.9,.9,.9); [slit(g,on(c,1.08*np.cos(e),a),0,10.15,11.5,fine,.24,.07) for a in np.arange(8)*np.pi/4]
        q=R4(-13.1,-7.,.1,4.4); [quad(g,W,(0,0,lo),(L,0,lo),(L,0,6.95),(0,0,6.95),ST if i else CL) for i,(W,L,_) in enumerate(sides(q))]; deck(g,q,6.6); A=sides(q); battle(S,g,A[0][0],6.1,7.05,(1,0),corner=(1,0),fine=fine); battle(S,g,A[2][0],6.1,7.05,(0,1),corner=(0,1),fine=fine); battle(S,g,A[3][0],4.3,7.05,(1,1),fine=fine)
        c=(-12.5,2.8); e=0.; turn(g,c,[(1.55,lo),(1.55,4.1)],ST,N); turn(g,c,[(1.55,4.1),(1.68,4.2),(1.68,4.4),(1.5,4.55),(1.5,6.0)],CL,N); crown(S,g,c,1.5,7.2,11,.34,.95,1.0,N,fine); disc(g,c,1.5,6.8); turn(g,c,[(1.0,6.7),(1.0,8.1),(1.1,8.2),(1.1,8.45),(.9,8.5)],CL,6,e,e+TAU,flat=True)
        [poly(g,on(c,1.5,a),[(0,4.85),(.16,5.25),(0,5.65),(-.16,5.25)],-.04,ST) for a in np.arange(8)*np.pi/4]; [box(g,(c[0]+np.cos(a)*.9,c[1]+np.sin(a)*.9,9.65),(.20,.20,2.5),0,I[TB],T=None) for a in np.arange(6)*np.pi/3]; turn(g,c,[(.95,10.35),(.95,10.85)],TB,6,e,e+TAU,flat=True); turn(g,c,[(.55,8.4),(.55,10.9)],DK,6); cone(g,c,1.95,11.2,14.8,RF,6,.46,.95,.12,True,e,TB); spear(c,14.7,.95,1.15)
        # ---- tower of the broad cone with the winged horse
        c=(-7.8,-4.7); cone(g,c,2.5,15.,20.1,RF,N,.80,2.1,.26); turn(g,c,[(2.05,10.9),(2.05,13.1),(2.12,13.15),(2.12,13.4)],CL,N); turn(g,c,[(2.03,13.4),(2.03,14.35)],ST,N); turn(g,c,[(2.03,14.3),(2.15,14.4),(2.15,14.6)],CL,N); turn(g,c,[(1.7,10.7),(2.05,11.05),(2.42,11.5),(2.42,12.75),(2.30,12.85),(2.30,13.0),(2.05,13.1)],CL,N)
        for a in np.radians((-150,-110,-70,-30,10,170,130)): W=on(c,2.05,a); [bump(g,W,-x,x,13.9-z,13.9+z,.05,CL) for x,z in((.22,.07),(.07,.22))]
        e=np.pi/8; turn(g,c,[(2.05,lo),(2.05,11.0)],ST,8,e,e+TAU,flat=True); W=on(c,2.05*np.cos(e),-np.pi/2); light(g,W,0,1.0,8.55,9.8,1.0,fine,.26,.20,pane=DK); a=np.radians(np.linspace(-150,-30,9 if fine else 5)); o=(c[0],c[1]-1.75); turn(g,o,[(.25,6.3),(.55,6.75),(.55,6.9),(1.15,7.35),(1.15,7.55),(.2,7.56)],CL,10,-np.pi*.93,-np.pi*.07)
        rails(bal,g,np.c_[o[0]+np.cos(a)*1.02,o[1]+np.sin(a)*1.02],7.55) if fine else turn(g,o,[(1.02,7.55),(1.02,8.45)],CL,8,-np.pi*.9,-np.pi*.1); light(g,W,0,.34,3.2,4.9,.5,fine,.20,.10); [(bump(g,on(c,2.05*np.cos(e),-np.pi/2+s*np.pi/4),-.8,.8,5.9,6.2,.1,CL)) for s in(-1,0,1)]
        cx,cy=c; fine and horse(g,(cx,cy),21.55); turn(g,c,[(.30,19.95),(.34,20.15),(.20,20.25),(.26,20.5),(.10,21.3),(.06,21.6),(.035,22.),(.03,28.0),(.10,28.1),(.0,28.45)],GD,8 if fine else 5)
        q=R4(-7.6,-5.9,-8.4,-6.9); [quad(g,W,(0,0,lo),(L,0,lo),(L,0,7.4),(0,0,7.4),ST if i==0 else CL) for i,(W,L,_) in enumerate(sides(q))]; deck(g,q,7.2); battle(S,g,sides(q)[0][0],1.7,7.5,(1,0),corner=(1,0),h=.95,fine=fine); battle(S,g,sides(q)[3][0],1.5,7.5,(0,1),corner=(0,1),h=.95,fine=fine)
        # ---- look-out with the round blue roof over an open gallery
        c=(4.8,-5.6); turn(g,c,[(1.38,11.8),(1.38,15.0)],ST,N); turn(g,c,[(1.38,15.0),(1.52,15.1),(1.52,15.32),(1.40,15.42),(1.40,15.9),(1.55,16.0),(2.42,17.1),(2.48,17.3)],CL,N); crown(S,g,c,2.12,18.2,12,.36,.85,.95,N,fine,lean=-.06); disc(g,c,2.1,17.6)
        for a in np.arange(12)/12*TAU+.1:
            W=on(c,1.5,a)
            if fine: V=np.array([(0,16.0),(-.92,17.1),(-.92,17.28),(.05,17.28)]); m=M(); extrude(m,V,.13,I[CL]); g.merge(m,W@frame((0,0,0),(0,1,0),(-1,0,0),(0,0,1)))
            box(g,(c[0]+np.cos(a)*1.72,c[1]+np.sin(a)*1.72,19.0),(.17,.17,2.6),0,I[TB])
        turn(g,c,[(.95,17.5),(.95,20.1)],DK,10); turn(g,c,[(1.66,19.55),(1.80,19.55),(1.80,20.0),(2.25,20.2),(2.42,20.25),(2.42,20.38)],[TB,TB,CL,CL,CL],N); turn(g,c,[(2.42,20.38),(2.0,20.62),(1.3,20.86),(.85,20.98)],RF,N,soft=True); turn(g,c,[(.80,20.9),(.80,21.1),(.66,21.15),(.66,21.95),(.78,22.0)],CL,N-6); [bump(g,on(c,.66,a),-.06,.06,21.15,21.95,.08,CL) for a in np.arange(10)/10*TAU]; [poly(g,on(c,.66,a+.31),rect(-.11,.11,21.2,21.9),-.05,DK) for a in np.arange(10)/10*TAU]
        cone(g,c,1.28,22.4,26.2,RF,N-4,.44,.74,.12); spear(c,26.05,1.,1.05); W=on(c,1.38,-np.pi/2-.2); light(g,W,0,.34,13.3,14.0,.3,fine,.10,.06,False); [slit(g,on(c,1.38,a),0,12.4,13.3,fine) for a in(-2.6,-.4,.9)]
        keep(S,g,spear,fine,N)
        # ---- outer stairs
        curvedstair(S,g,[(9.0,-16.8,-.9),(11.3,-14.9,.1),(13.6,-13.5,1.0),(16.3,-12.9,2.0),(18.8,-11.5,3.1),(20.4,-9.3,4.1),(20.9,-6.8,5.1),(20.4,-4.2,6.0),(19.,-2.1,6.6),(16.3,-.6,6.62),(13.5,-.15,6.62),(10.3,-.1,6.62)],2.3,42,lo,fine,lambda t:lo if t<.50 else lo+(5.35-lo)*np.sqrt(1-(1-min(1.,(t-.50)/.30))**2.2))
        curvedstair(S,g,[(-14.9,-1.5,-1.),(-15.1,.4,.5),(-15.1,2.0,1.7),(-14.5,4.1,3.3),(-13.3,5.5,4.5),(-11.5,6.1,5.6),(-9.6,6.0,6.4),(-7.7,5.7,6.6)],1.7,34,lo,fine)
        for c,z in(((10.75,-1.55),6.62),((10.75,1.35),6.62)): turn(g,c,[(.05,z-1.9),(.20,z-1.7),(.10,z-1.5),(.30,z-1.2),(.42,z-.9),(.42,z+1.2),(.54,z+1.28),(.54,z+1.5),(.30,z+1.62),(.0,z+1.72)],CL,8)   # posts where it meets the wing, with a drop below
        if fine:
            S.put('isle_baluster',np.array(bal)); L=[(-4.9,-11.5,11.9),(-3.,-11.5,11.9),(1.9,-11.5,11.9),(3.9,-11.5,11.9),(6.3,-6.3,11.9),(6.4,-.6,11.9),(6.4,3.6,11.9),(9.6,-6.,6.6),(9.7,-.6,6.6),(9.6,3.4,6.6),(5.,9.1,6.6),(4.2,11.7,6.6),(2.4,11.7,6.6),(-2.7,11.7,6.6),(-3.9,11.7,6.6),(-6.9,11.7,6.6),(-6.9,8.9,6.6),(-10.2,3.7,6.6),(-10.2,.8,6.6),(.6,8.9,20.15),(-.6,8.75,20.15)][:-2]; S.put('isle_lamp',np.array([T(p,rz=i*1.3) for i,p in enumerate(L)]))
        S.fine=fine; return S
    P=[pt('islecastle',0.,-12.4,10.2),pt('islekeep',1.,-3.2,22.9),pt('islecone',-7.8,-6.6,17.)]
    return make(False),make(True),P
def horse(g,c,z):
    """weather vane: a winged horse at the gallop over an arrow"""
    a=np.radians(25); W=frame((*c,z),(np.cos(a),np.sin(a),0),(-np.sin(a),np.cos(a),0),(0,0,1)); m=M(); k=lambda P,r,n=6:tube(m,P,r,GD,n)
    k([(-.80,0,.62),(-.66,0,.66),(-.35,0,.60),(0,0,.56),(.35,0,.62),(.58,0,.66),(.72,0,.62)],[.05,.19,.25,.22,.25,.22,.06],8); k([(-.58,0,.72),(-.82,0,1.02),(-.96,0,1.30)],[.20,.14,.10]); k([(-.92,0,1.34),(-1.10,0,1.24),(-1.30,0,1.08)],[.12,.10,.06]); k([(-.90,0,1.40),(-.88,0,1.54)],[.05,.01],4)
    for y,P in((.13,[(-.60,.48),(-1.00,.42),(-1.06,.12),(-1.22,.10)]),(-.13,[(-.56,.46),(-.90,.22),(-.72,-.06),(-.84,-.10)]),(.13,[(.56,.48),(.86,.24),(1.10,.26),(1.34,.10)]),(-.13,[(.52,.46),(.70,.12),(.98,.02),(1.14,-.14)])): k([(x,y,v) for x,v in P],[.13,.075,.05,.055],5)
    k([(.70,0,.72),(.96,0,.88),(1.20,0,.72),(1.38,0,.48)],[.05,.09,.08,.01],5); k([(-.86,0,1.32),(-.66,0,1.12),(-.50,0,.90)],[.03,.10,.02],4)
    for s in(-1,1):
        root=np.array([-.25,s*.16,.78])
        for i,(x,v,r) in enumerate(((.05,1.0,.06),(.30,.94,.055),(.52,.80,.05),(.68,.60,.045),(.76,.38,.04))): k([root+[i*.06,0,0],root+[x*.55,s*.30,v*.62],root+[x,s*.42,v]],[r,r*1.5,.01],4)
    k([(-1.75,0,-.16),(1.60,0,-.16)],[.028,.028],4); m.add(np.array([(-2.05,0,-.16),(-1.72,0,-.03),(-1.72,0,-.29)]),[[0,1,2],[2,1,0]],None,I[GD],.5); m.add(np.array([(1.50,0,-.16),(1.78,0,.0),(1.78,0,-.32)]),[[0,1,2],[2,1,0]],None,I[GD],.5); g.merge(m,W)
def crest(g,W,x,z,fine):
    """carved coat of arms on the parapet above the gate"""
    bump(g,W,x-.62,x+.62,z-1.0,z+1.15,.50,CL); bump(g,W,x-.74,x+.74,z+1.0,z+1.27,.66,CL)
    if not fine: shield(g,W@T((0,-.5,0)),x,z,1.0,1.4,.12,ST); return
    Q=W@T((0,-.50,0)); shield(g,Q,x,z-.08,1.16,1.62,.10,CL,None,ST); t=np.arange(13)/13*TAU; rim(g,Q,np.c_[np.cos(t)*.27,np.sin(t)*.34]+[x,z-.05],np.c_[np.cos(t)*.37,np.sin(t)*.45]+[x,z-.05],.20,CL,0.,True)
    b=lambda u,v,r,d:tube(g,[(Q@np.array([x+u,y,z+v,1]))[:3] for y in(0.,-d*.7,-d)],[r,r*.8,r*.15],CL,7,cap=False); b(0,-.05,.25,.34); [b(u,v,.13,.24) for u,v in((-.44,.52),(.44,.52),(-.47,-.42),(.47,-.42),(0,-.72),(-.22,.70),(.22,.70),(0,.60))]
def figure(g,c,z,fine):
    """small gilded figure on the crest: a long robe and a crown"""
    h=.74; turn(g,c,[(.27,z),(.25,z+.25*h),(.16,z+1.0*h),(.20,z+1.35*h),(.17,z+1.50*h),(.06,z+1.58*h),(.11,z+1.70*h),(.10,z+1.86*h),(.0,z+2.0*h)],GD,10 if fine else 6,soft=True)
    if fine: [tube(g,[(c[0]+s*.17,c[1],z+1.42*h),(c[0]+s*.26,c[1]-.06,z+1.10*h),(c[0]+s*.08,c[1]-.22,z+1.02*h)],[.06,.05,.04],GD,5) for s in(-1,1)]; turn(g,c,[(.11,z+1.84*h),(.14,z+2.0*h),(.0,z+2.02*h)],GD,6)
def timber(g,W,x0,x1,z0,z1,n,fine,band=.0,y=0.):
    """half-timbered wall: lime panels between taupe posts, a band of crossed braces along the foot"""
    quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),CL); b=lambda *a:bump(g,W,*a,.06,TB,y,cap=False); s=(x1-x0)/n
    [b(x0+s*i-.07+(.07 if i==0 else -.07 if i==n else 0),x0+s*i+.07+(.07 if i==0 else -.07 if i==n else 0),z0,z1) for i in range(n+1)]; [b(x0,x1,z-.07,z+.07) for z in([z0+.07,z1-.07]+([z0+band] if band else [(z0+z1)/2]))]
    if band and fine:
        for i in range(n):
            a,c,l,h=x0+s*i+.05,x0+s*(i+1)-.05,z0+.14,z0+band-.07; d=.055
            for p,q in(((a,l),(c,h)),((a,h),(c,l))): u=np.array([-(q[1]-p[1]),q[0]-p[0]]); u=u/np.hypot(*u)*d; poly(g,W,[np.array(p)-u,np.array(q)-u,np.array(q)+u,np.array(p)+u],y-.05,TB)
def hipped(g,x0,x1,y0,y1,z,ridge,top,over,mat=RF,flare=.28):
    """steep hipped roof with flared eaves. ridge: ((x,y),(x,y)) its ends"""
    e=lambda o,h:[(x0-o,y0-o,h),(x1+o,y0-o,h),(x1+o,y1+o,h),(x0-o,y1+o,h)]; k=flare; A=np.array(e(over,z)); A2=np.array(e(over,z+.08)); (a,b),(c,d)=ridge; R=np.array([(a,b,top),(c,b,top),(c,d,top),(a,d,top)],float); m=A2+(R-A2)*[k+.12,k+.12,k*.62]
    for P,Q in((A,A2),(A2,m),(m,R)):
        for i in range(4):
            j=(i+1)%4; L=np.linalg.norm(P[j]-P[i]); K=np.linalg.norm(Q[j]-Q[i]); s=np.linalg.norm((Q[i]+Q[j]-P[i]-P[j])/2); V=[P[i],P[j],Q[j],Q[i]]; f=[[0,1,2,3]] if K>1e-6 else [[0,1,2]]; u=[(0,P[i][2]),(L,P[i][2]),((L+K)/2,P[i][2]+s),((L-K)/2,P[i][2]+s)]; g.add(V,f,[u[:len(f[0])]],I[mat],.5)
    g.add(A[::-1],[[0,1,2,3]],None,I[TB],.5)
def keep(S,g,spear,fine,N):
    """the tall middle: a stone shaft with a battlement, a narrower shaft above it, and a half-timbered top under a cluster of roofs, turrets and chimneys"""
    z0=11.8; q=[(-3.7,-3.),(2.6,-3.),(4.2,-1.6),(4.,4.),(2.8,5.2),(-2.6,5.2),(-4.,3.8),(-5.3,-1.2)]; A=sides(q); F=Fr(-3.)
    for i,(W,L,_) in enumerate(A):
        if i: quad(g,W,(0,0,z0),(L,0,z0),(L,0,20.7),(0,0,20.7),CL)
        bump(g,W,0,L,18.85,19.1,.10,CL); bump(g,W,0,L,z0,12.9,.10,CL)
    xc=-.55; wall(g,F,-3.7,2.6,z0,20.7,[hole(xc,13.0,2.75,17.55,2.15,True)],CL,.45); a=arched(xc,2.75,13.,15.4,2.15); R_=Fr(-2.55); poly(g,R_,a,0.,CL); rim(g,F,a,arched(xc,3.35,13.,15.4,2.55),.16,CL); rim(g,F,arched(xc,3.35,13.,15.4,2.55),arched(xc,3.75,13.,15.4,2.85),.07,CL)
    [light(g,R_,xc+d,.78,13.1,14.75 if d else 14.95,.39,fine,.07,.08,False,lead=3) for d in(-.87,0.,.87)]
    patch(g,F,-3.5,-2.55,17.0,18.6); patch(g,F,-3.5,-2.3,14.9,15.9); patch(g,F,-3.5,-2.3,13.0,14.0); patch(g,F,1.35,2.5,14.9,15.9); patch(g,F,1.35,2.5,13.0,14.0); patch(g,F,1.5,2.5,17.,18.6)
    if fine:
        k_=arched(xc,3.95,13.6,15.4,3.0)[1:-1]; l_=np.r_[0,np.cumsum(np.hypot(*np.diff(k_,axis=0).T))]
        for d in np.arange(.3,l_[-1],.72): x_,z_=np.interp(d,l_,k_[:,0]),np.interp(d,l_,k_[:,1]); tube(g,[(x_,-3.0,z_),(x_,-3.16,z_),(x_,-3.24,z_)],[.15,.13,.03],CL,5,cap=False)
        bump(g,F,xc-.16,xc+.16,18.15,18.75,.18,CL); bump(g,F,xc-.34,xc+.34,18.34,18.52,.14,CL)
    W=A[7][0]; L=A[7][1]; patch(g,W,.3,1.0,16.2,18.4); patch(g,W,.3,1.3,13.1,15.); slit(g,W,L*.55,16.7,17.9,fine); W=A[1][0]; slit(g,W,A[1][1]/2,16.7,17.9,fine)
    B=A[4][0]; L=A[4][1]; patch(g,B,.3,1.6,15.2,18.5); patch(g,B,3.9,5.1,15.2,18.5); W=A[2][0]; patch(g,W,.5,1.6,16.9,18.5); patch(g,W,4.2,5.3,16.9,18.5); patch(g,W,.5,1.6,13.4,15.2); [slit(g,W,x,14.6,16.,fine) for x in(2.9,)]
    for i,(W,L,e) in enumerate(A): battle(S,g,W,L,20.75,e,.40,1.0,fine=fine)
    deck(g,q,20.45)
    # narrower shaft: a main room, a lower wing with its own battlement on the left, a stair turret at the right front corner
    z1,z2=20.4,23.9; q=[(-2.4,-1.9),(3.,-1.9),(3.,3.2),(-3.2,3.2),(-3.2,.9),(-2.4,.9)]; A=sides(q); F=Fr(-1.9); wall(g,F,-2.4,3.,z1,z2,[hole(-.45,z1,2.0,22.95,1.35,True)],CL,.5); poly(g,Fr(-1.45),arched(-.45,2.,z1,21.6,1.35),0.,DK)
    [quad(g,W,(0,0,z1),(L,0,z1),(L,0,26.2),(0,0,26.2),CL) for W,L,_ in A[1:]]; rim(g,F,arched(-.45,2.,21.5,21.6,1.35)[1:-1],arched(-.45,2.5,21.5,21.6,1.7)[1:-1],.12,CL); bump(g,F,-2.4,-1.6,21.45,21.65,.10,CL); bump(g,F,.75,2.,21.45,21.65,.10,CL); bump(g,F,-.62,-.28,23.1,23.5,.22,CL)
    if fine:   # wrought tracery in the arch
        for s in(-1,1):
            t=np.linspace(0,1,9); P=np.c_[-.45+s*(.06+.62*np.sin(t*np.pi)),20.9+1.7*t]
            for a,b in zip(P,P[1:]): u=np.array([-(b-a)[1],(b-a)[0]]); u=u/np.hypot(*u)*.045; poly(g,Fr(-1.6),[a-u,b-u,b+u,a+u],0.,'blackmetal')
        bump(g,Fr(-1.55),-.50,-.40,20.5,22.8,.06,'blackmetal'); bump(g,Fr(-1.55),-1.05,.15,21.7,21.8,.06,'blackmetal')
    w=[(-4.3,-.6),(-2.4,-.6),(-2.4,2.9),(-4.3,2.9)]; V=sides(w); [quad(g,W,(0,0,z1),(L,0,z1),(L,0,23.5),(0,0,23.5),CL) for W,L,_ in V]; deck(g,w,23.3); [battle(S,g,V[i][0],V[i][1],23.75,V[i][2] if i==3 else (1,0) if i==0 else (0,1),.30,.92,1.0,.66,.8,corner=(1,1) if i==3 else (1,0) if i==0 else (0,1),fine=fine) for i in(0,2,3)]; bump(g,V[0][0],0,1.9,21.9,22.1,.1,CL); bump(g,V[3][0],0,3.5,21.9,22.1,.1,CL)
    c=(2.5,-1.4); e=np.pi/8; turn(g,c,[(1.12,z1),(1.12,21.3),(1.02,21.45),(1.02,23.7),(1.16,23.85),(1.16,24.05)],CL,8,e,e+TAU,flat=True); turn(g,c,[(.98,24.05),(.98,26.0)],CL,8,e,e+TAU,flat=True)
    for a in np.arange(8)*np.pi/4: W=on(c,.98*np.cos(e),a+e*0); [bump(g,W,x-.06,x+.06,24.05,26.,.05,TB,cap=False) for x in(-.33,.33)]; poly(g,W,rect(-.22,.22,24.7,25.5),-.03,TB) if fine and int(round(a/np.pi*4))%2==0 else None
    # half-timbered storey
    timber(g,Fr(-2.05),-2.45,1.6,23.9,27.2 if 0 else 25.95,6,fine,.72); timber(g,Fr(-2.06),-2.45,.05,25.95,27.25,3,fine); W=Rt(3.05); timber(g,W,-.9,.35,23.9,25.95,2,fine); g.add([(-2.45,-2.05,23.9),(1.6,-2.05,23.9),(1.6,-1.9,23.9),(-2.45,-1.9,23.9)],[[3,2,1,0]],None,I[TB],.5); bump(g,Fr(-2.06),-.98,-.28,24.95,25.75,.05,GL)
    # oriel on the right flank under two small hips
    x1=3.9; O=[(3.,.35),(x1,.35),(x1,2.7),(3.,2.7)]; [timber(g,W,0,L,24.,27.9,k,fine,.0) for (W,L,_),k in zip(sides(O)[:3],(2,4,2))]; g.add([(3.,.35,24.),(3.,2.7,24.),(x1,2.7,24.),(x1,.35,24.)],[[0,1,2,3]],None,I[TB],.5); hipped(g,2.2,x1,.35,2.7,27.9,((2.6,1.5),(2.7,1.55)),30.3,.42)
    sc=(3.3,2.0); turn(g,sc,[(.36,28.6),(.36,29.5)],CL,6,flat=True); cone(g,sc,.62,29.6,31.4,RF,6,.6,.34,.04,True,0.,TB)
    # roofs: the tall one, the square spire at the right front corner with its broad skirt, a dormer
    hipped(g,-2.5,1.2,-2.05,3.0,27.25,((-.8,.3),(-.3,1.7)),31.3,.42); hipped(g,-.2,3.5,-2.2,.6,25.95,((2.1,-1.5),(2.3,-1.3)),28.4,.5,flare=.3)
    sq=(2.45,-1.5); p4=np.pi/4; turn(g,sq,[(1.50,26.5),(1.05,27.4),(.11,31.0)],RF,4,p4,p4+TAU,flat=True,soft=True); turn(g,sq,[(2.0,26.15),(1.50,26.5)],RF,4,p4,p4+TAU,flat=True); spear(sq,30.9,.8,.75)
    d=Fr(-2.0); box(g,(-.55,-1.55,28.75),(1.05,1.1,1.15),0,I[TB]); poly(g,d@T((0,-.14,0)),rect(-.80,-.30,28.45,29.05),0.,CL); turn(g,(-.55,-1.5),[(.98,29.3),(.98,29.38),(.04,31.1)],RF,4,p4,p4+TAU,flat=True)
    # gable on the back, its chevron, window and mouldings
    B=Bk(3.2); G=np.array([(-1.55,26.1),(1.9,26.1),(1.15,27.5),(.1,28.9),(-.95,27.5)]); poly(g,B,G,-.02,CL);
    for a,b in(((1.25,27.45),(.1,29.0)),((.1,29.0),(-1.05,27.45))): a,b=np.array(a),np.array(b); u=np.array([-(b-a)[1],(b-a)[0]]); u=u/np.hypot(*u)*.13; Q_=[a-u,a+u,b+u,b-u]; v=[(x,y_,z) for y_ in(-.42,1.6) for x,z in Q_]; V=np.array(v)@B[:3,:3].T+B[:3,3]; g.add(V,[[0,1,2,3],[3,2,1,0],[1,5,6,2],[2,6,5,1],[0,3,7,4],[4,7,3,0]],None,I[RF],.5)
    [poly(g,B,[(.1+s*.02,27.55),(.1+s*.55,26.75),(.1+s*.40,26.72),(.1,27.3)],-.06,ST) for s in(-1,1)]; light(g,B,.1,.36,25.75,26.5,.02,fine,.08,.06,False); bump(g,B,-.6,3.2,25.0,25.16,.10,CL); bump(g,B,-.6,3.2,23.5,23.66,.10,CL); slit(g,B,.1,21.9,22.8,fine,.18); fine and [bump(g,B,1.25+.17*i-.03,1.25+.17*i+.03,22.2,22.8,.05,DK) for i in range(5)]
    for i in range(3):                                           # lattice panel at the left rear corner
        for s in(-1,1): x=2.2+.42*(i-1); poly(g,B,[(x-.18,23.0),(x-.10,23.0),(x+.18,23.0+2.5),(x+.10,25.5)][::1] if s>0 else [(x+.10,23.0),(x+.18,23.0),(x-.10,25.5),(x-.18,25.5)],-.05,TB)
    bump(g,B,1.5,2.95,22.92,23.04,.07,TB); bump(g,B,1.5,2.95,25.48,25.60,.07,TB); rim(g,B,arched(.6,2.7,20.5,21.1,.62,False),arched(.6,3.3,20.5,21.1,.92,False),.12,CL)
    # the highest turret: corbelled out of the back wall, white below and timbered above
    c=(1.4,3.2); e=0.; f=lambda p,m:turn(g,c,p,m,6,e,e+TAU,flat=True); turn(g,c,[(.15,21.8),(.42,22.2),(.42,22.35),(.72,22.7),(.72,22.85),(.98,23.3),(.98,23.5)],CL,6,e,e+TAU,flat=True); f([(.92,23.5),(.92,25.0),(.98,25.05),(.98,25.2),(.92,25.25),(.92,27.6),(.84,27.9),(.84,29.7)],CL); f([(.90,29.7),(.90,30.0),(.82,30.05),(.82,30.7),(.90,30.75),(.90,30.95)],TB); f([(.80,30.95),(.80,35.0)],CL); f([(.88,32.9),(.92,33.0),(.92,33.15),(.82,33.3)],TB)
    for k in range(6):
        a=k*np.pi/3; box(g,(c[0]+np.cos(a)*.80,c[1]+np.sin(a)*.80,33.0),(.13,.13,4.1),0,I[TB],T=None); W=on(c,.80*np.cos(np.pi/6),a+np.pi/6); [bump(g,W,-.40,.40,z-.06,z+.06,.05,TB,cap=False) for z in(31.05,34.15,35.0)]; fine and poly(g,W,rect(-.24,.24,34.25,34.9),-.03,TB); k%2==0 and light(g,on(c,.92*np.cos(np.pi/6),a+np.pi/6),0,.24,27.0 if 0 else 26.0,26.9,.4,fine,.07,.05,pane=DK)
    cone(g,c,1.62,35.3,39.0,RF,6,.40,.82,.10,True,e,TB); spear(c,38.9,1.05,1.1)
    # turret with a balcony, the turret that hangs on the front roof, chimneys
    c=(-3.3,2.1); f=lambda p,m,n=8:turn(g,c,p,m,n,np.pi/8,np.pi/8+TAU,flat=True); f([(.30,24.4),(.55,24.9),(.55,25.1),(.72,25.35),(.72,25.6),(.58,25.7),(.58,28.9)],CL); f([(.58,28.8),(.96,29.3),(.98,29.35),(.98,30.0),(.86,30.0),(.86,29.6)],TB); f([(.56,29.5),(.56,31.3)],CL); [box(g,(c[0]+np.cos(a)*.57,c[1]+np.sin(a)*.57,z),(.09,.09,h),0,I[TB]) for a in np.arange(8)*np.pi/4+np.pi/8 for z,h in((27.3,3.2),(30.4,1.7))]; cone(g,c,.98,31.6,34.1,RF,8,.50,.56,.09,True,np.pi/8); spear(c,34.,.75,.8)
    fine and [poly(g,on(c,.98*np.cos(np.pi/8),a),[(x,29.45),(x+.09,29.62),(x,29.79),(x-.09,29.62)],-.02,CL) for a in np.arange(8)*np.pi/4 for x in(-.2,0.,.2)]
    c=(1.5,-1.35); turn(g,c,[(.10,27.0),(.50,27.5),(.50,27.6),(.58,27.7),(.58,29.6),(.68,29.7),(.68,29.85),(.56,29.9),(.56,30.9)],CL,8,e,e+TAU,flat=True); [box(g,(c[0]+np.cos(a)*.56,c[1]+np.sin(a)*.56,z),(.10,.10,h),0,I[TB]) for a in np.arange(8)*np.pi/4 for z,h in((28.65,1.9),(30.4,1.0))]; cone(g,c,.96,31.1,34.5,RF,8,.50,.56,.09,True,0.,TB); spear(c,34.4,.75,.8)
    turn(g,(-.05,-.1),[(.34,30.0),(.34,33.1),(.42,33.15),(.42,33.35),(.30,33.4),(.30,34.1),(.38,34.2),(.34,34.7)],[BR,CL,CL,CL,CL,CL,CL],8)
    c=(-1.25,3.35); H_=lambda w,d,z0,z1,m:box(g,(c[0],c[1],(z0+z1)/2),(w,d,z1-z0),0,I[m]); H_(1.16,.80,26.9,32.1,BR); H_(1.42,1.06,31.0,31.14,CL); H_(1.5,1.14,32.1,32.3,CL); H_(1.24,.9,32.3,32.5,CL); [box(g,(c[0]+s*.29,c[1],33.35),(.50,.56,1.8),0,I[CL]) for s in(-1,1)]; H_(1.24,.78,34.2,34.4,CL); [turn(g,(c[0]+s*.29,c[1]),[(.14,34.4),(.10,34.95),(.13,35.05)],CL,6) for s in(-1,1)]
MAKE=dict(islecastle=castle)
