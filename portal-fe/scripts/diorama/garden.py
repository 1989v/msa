"""Botanic garden: a great dome of triangular panes and what stands round it - rock gate, palms, arched bridge, slide tower, rows of glasshouses, a small ball-shaped tent.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from sights import rod, branch, UP
from prison import letters
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
def stump(g,C,R,n,mat,groove,seed,r=.5):
    """length of moulded trunk whose broken end is closed by a rough, slightly hollow face"""
    branch(g,C,R,n,mat,groove,seed=seed); C=np.asarray(C,float); d=C[-1]-C[-2]; d/=np.linalg.norm(d); x=np.cross(d,(0,1.,0)); x/=np.linalg.norm(x); y=np.cross(d,x); a=np.arange(n)/n*2*np.pi; q=np.random.default_rng(seed); k=R[-1]*1.02
    V=np.r_[[C[-1]-d*k*.22],C[-1]+(x*np.cos(a)[:,None]+y*np.sin(a)[:,None])*k+d*(q.normal(size=(n,1))*k*.07)]; F=[[0,1+i,1+(i+1)%n] for i in range(n)]; f=np.cross(V[1]-V[0],V[2]-V[0])@d; g.add(V,F if f>0 else [t[::-1] for t in F],None,I[mat],r)
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def tube(g,C,r,mat,n=8,cap=False,rnd=None): a=np.arange(n)/n*2*np.pi; sweep(g,np.c_[np.cos(a)*r,np.sin(a)*r],C,I[mat],smooth=True,cap=cap,rnd=rnd)
def curve(q,n):
    """points evenly spaced on a smooth line through the given ones"""
    from scipy.interpolate import CubicSpline
    q=np.asarray(q,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; f=CubicSpline(s,q); d=f(np.linspace(0,s[-1],n*8)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(d,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); return np.stack([np.interp(t,s,d[:,i]) for i in range(q.shape[1])],1)
def sides(g,P,z0,z1,mat,top=None,rnd=None):
    """upright walls round an outline and, with top, a flat lid"""
    P=np.asarray(P,float); P=P if area(P)>0 else P[::-1]; n=len(P)
    for i in range(n): a,b=P[i],P[(i+1)%n]; l=np.linalg.norm(b-a); g.add([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],[[0,1,2,3]],[[(0,z0),(l,z0),(l,z1),(0,z1)]],I[mat],rnd)
    if top: t,v=tri(P); g.add(np.c_[v,np.full(len(v),z1)],[[int(k) for k in (f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t],None,I[top],rnd)
# ---------------------------------------------------------------- the dome
def outline(ring,top,soft=7):
    """distance from the point under the top to the foot of the dome, for 720 directions"""
    q=np.asarray(ring,float)-top; q=np.vstack([q,q[:1]]); t=np.linspace(0,1,40)[:-1,None]; q=np.vstack([a+(b-a)*t for a,b in zip(q[:-1],q[1:])]); a=np.arctan2(q[:,1],q[:,0])%(2*np.pi); o=np.argsort(a); a,r=a[o],np.hypot(*q[o].T); f=np.arange(720)/720*2*np.pi
    return gaussian_filter1d(np.interp(f,np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi],np.r_[r[-1],r,r[0]]),soft,mode='wrap')
def shell(ring,top,h,p):
    """surface point for a direction and an angle from the top: the profile is fuller or flatter to the north, south and east"""
    R=outline(ring,top); n,s_,e=p
    def at(ph,th):
        c,s=np.cos(ph),np.sin(ph); k=e*c*c+np.where(s>0,n,s_)*s*s; r=np.interp(ph%(2*np.pi),np.arange(721)/720*2*np.pi,np.r_[R,R[:1]])*np.sin(th)**(2/k); return np.stack([top[0]+r*c,top[1]+r*s,h*np.maximum(np.cos(th),0)**(2/k)],-1)
    return at
def net(ring,top,h,p,e):
    """even net of triangles wrapped over the shell from its top. Corners beyond the foot run straight down into the ground"""
    at=shell(ring,top,h,p); PH=np.arange(721)/720*2*np.pi; th=np.linspace(0,np.pi/2,70); S=at(PH[:,None],th[None]); A=np.c_[np.zeros(721),np.cumsum(np.linalg.norm(np.diff(S,axis=1),axis=2),1)]
    n=int(80/e); J=np.array([(i,j) for i in range(-n,n+1) for j in range(-n,n+1)]); uv=np.c_[J[:,0]+.5*J[:,1],J[:,1]*3**.5/2]*e; r=np.hypot(*uv.T); ph=np.arctan2(uv[:,1],uv[:,0])%(2*np.pi); k=(ph/(2*np.pi)*720).round().astype(int); L=A[k,-1]; X=at(ph,np.array([np.interp(a,A[i],th) for a,i in zip(np.minimum(r,L),k)])); X[:,2]-=np.maximum(r-L,0); ok=r<=L; ix={tuple(q):a for a,q in enumerate(J)}; F=[]
    for a,(i,j) in enumerate(J):
        b,c,d=ix.get((i+1,j)),ix.get((i,j+1)),ix.get((i-1,j+1))
        for t,up in(((a,b,c),1),((a,c,d),0)):
            if None not in t and any(ok[list(t)]): F.append((t,up,i,j))
    return X,uv,L-r,F
def glassdome(ring,top=(0.,5.227),h=30.,p=(2.012,1.789,2.046),e=1.56,ridge=(-37.,35.),low=((-31.,-9.),(9.,33.)),gate=None,foot=.55):
    """dome of flat triangular panes in a steel net, some along the ridge and near the foot tilted open to let the heat out"""
    S=H.Scene(); g=S.g('dome'); v_=S.g('vents'); r=np.random.default_rng(5); X,uv,rest,F=net(ring,top,h,p,e); W=[(1.,0.),(0.,1.),(0.,0.)]; mid=np.array([*top,h*.25]); n_=0
    for t,up,i,j in F:
        P=X[list(t)]; n=unit(np.cross(P[1]-P[0],P[2]-P[0])); u=uv[list(t)].mean(0); lo=min(rest[list(t)])
        if n@(P.mean(0)-mid)<0: n=-n; P=P[::-1]
        # a pane is hinged on its level edge: the row beside the ridge opens on both slopes, two rows near the foot at every other pane
        vent=up and ridge[0]<u[1]<ridge[1] and .8<abs(u[0])<2.36 or up and P[:,0].mean()>top[0]+4 and any(a<P[:,1].mean()<b for a,b in low) and 4.6<lo<8.6 and i%2==0
        g.add(P,[[0,1,2]],[W],I['blackmetal' if vent else 'domeglass'],r.random())
        if not vent: continue
        n_+=1; a,b=X[t[0]],X[t[1]]; c=X[t[2]]; m=(a+b)/2; ax=unit(b-a); d=c-m; d=d-ax*(d@ax); ang=r.uniform(.40,.55) if lo>9 else r.uniform(.30,.42); d2=d*np.cos(ang)+n*np.linalg.norm(d)*np.sin(ang); c2=m+ax*((c-m)@ax)+d2; o=n*.05; Q=[a+o,b+o,c2+o]
        v_.add(Q,[[0,1,2]],[W],I['domeglass'],r.random()); v_.add([q-n*.05 for q in Q[::-1]],[[0,1,2]],[W[::-1]],I['domeglass'],r.random()); rod(v_,c+o*.5,c2,.022,'steel',3)
    q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; f=np.arange(120)/120*2*np.pi; R=np.interp(f,np.arange(721)/720*2*np.pi,np.r_[outline(ring,top),outline(ring,top)[:1]]); base=np.c_[top[0]+np.cos(f)*R,top[1]+np.sin(f)*R]; o=np.c_[np.cos(f),np.sin(f)]
    for a,b,z0,z1,m in((.42,.42,-.6,foot,'concrete'),(.42,.0,foot,foot,'concrete')): A,B=np.c_[base+o*a,np.full(120,z0)],np.c_[base+o*b,np.full(120,z1)]; A,B=np.vstack([A,A[:1]]),np.vstack([B,B[:1]]); grid(g,np.stack([A,B],1),I[m],smooth=False,flip=False)
    # the frames stand proud of the glass along the foot, where one walks past them
    print('panes',len(F),'open',n_); return S,None,[pt('yuri',top[0]+22.,top[1]+20.,17.5,(.8,.5,.4)),pt('hwangi',top[0]+1.5,top[1]-3.,h+.6,(0,0,1.))]
def leafbelt(line,w=1.3,h=.75,mat='redblade',seed=3,step=.62):
    """clipped belt of shrubs with stiff coloured leaves. line: x, y and, if wanted, the height of the ground"""
    S=H.Scene(); r=np.random.default_rng(seed)
    for v in range(3):
        m=M()
        for _ in range(46):
            c=np.clip(r.normal(size=3)*[.30,.30,.24],-.5,.5)+[0,0,.55]; a=r.random()*6.28; d=unit([np.cos(a),np.sin(a),r.uniform(.1,1.4)]); s=unit(np.cross(d,r.normal(size=3))); l=r.uniform(.20,.34); k=s*l*.30; m.add([c-d*l*.4,c+k,c+d*l*.7,c-k],[[0,1,2,3]],[[(0,.5),(.5,0),(1,.5),(.5,1)]],I[mat],r.random())
        S.lib[f'belt{mat}{v}']=('m',m)
    P=np.asarray(line,float); P=P if P.shape[1]==3 else np.c_[P,np.zeros(len(P))]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; X=[[] for _ in range(3)]
    for t in np.arange(step/2,s[-1],step):
        q=np.array([np.interp(t,s,P[:,i]) for i in range(3)]); d=unit([np.interp(t+.3,s,P[:,i])-np.interp(t-.3,s,P[:,i]) for i in(0,1)]); n=max(1,int(round(w/.62)))
        for j in range(n): o=np.array([-d[1],d[0]])*((j-(n-1)/2)*.62)+r.normal(size=2)*.07; X[r.integers(3)].append(T((*(q[:2]+o),q[2]-.06),rz=r.random()*6.28,s=(1.,1.,h/.95*r.uniform(.88,1.12))))
    [S.put(f'belt{mat}{v}',x) for v,x in enumerate(X) if x]; return S,None,[]
# ---------------------------------------------------------------- the gate
def rockgate(text='거제정글돔',half=2.45,door=3.1,box_=True):
    """portal of moulded rock shaped like the stumps of old trees, with five snags on its lintel"""
    S=H.Scene(); g=S.g('b')
    for s in(-1,1):
        x=s*half; k=1.12 if s>0 else 1.
        branch(g,[(x+s*.62,-.15,-.5),(x+s*.42,-.10,.5),(x+s*.10,0,1.7),(x-s*.02,.05,2.9),(x+s*.06,.05,4.0),(x+s*.10,.05,4.9)],np.array([1.30,1.02,.80,.74,.82,.86])*k,13,'redcrag',.16,seed=4+(s>0))
        for a,l in((-.5,1.5),(.5,1.3),(1.5,1.2)): d=np.array([np.cos(-np.pi/2+a*s+s*.3),np.sin(-np.pi/2+a*s+s*.3)]); branch(g,[(x+s*.45+d[0]*.3,-.1+d[1]*.3,1.15),(x+s*.5+d[0]*(.75+.15*l),-.1+d[1]*(.75+.15*l),.45),(x+s*.5+d[0]*l,-.1+d[1]*l,-.25)],[.42,.36,.30],7,'redcrag',.12,seed=int(20+a*7+s))
    stump(g,[(-3.35,0,4.35),(-2.0,-.05,4.42),(0,-.05,4.50),(1.9,-.05,4.46),(3.45,0,4.40)],[.74,.80,.82,.80,.78],12,'redcrag',.14,9); stump(g,[(3.45,0,4.40),(1.9,-.05,4.46),(-3.35,0,4.35)],[.70,.70,.72],12,'redcrag',.14,9)
    for i,(x,z,k,t) in enumerate(((-2.55,6.15,.52,-.10),(-1.35,6.45,.48,.05),(-.05,6.30,.50,-.04),(1.25,6.62,.50,.06),(2.55,6.35,.56,.12))): stump(g,[(x,.05,4.7),(x+t*.4,.05,5.3),(x+t,.0,5.9),(x+t*1.5,.05,z)],[k*1.12,k,k*.94,k*.74],9,'redcrag',.20,30+i,.35+.1*i)
    extrude(g,np.array([(-2.75,3.98),(2.75,3.98),(2.85,4.5),(2.7,5.02),(-2.7,5.02),(-2.85,4.5)]),.30,I['bogwood'],T=T((0,-.80,0))); letters(g,E4,text,lambda i:((i-(len(text)-1)/2)*.98,4.50,0),.80,-.99,'limepaint',.17)
    w=1.62; box(g,(0,1.9,door/2+.25),(2*w+.3,3.2,door+.5),0,I['sheetgrey']); box(g,(0,.22,door/2+.02),(2*w,.06,door),0,I['glass'])
    for x in(-w,-w/2,0,w/2,w): box(g,(x,.15,door/2),(.09,.12,door),0,I['steel'])
    for z in(.06,2.35,door): box(g,(0,.15,z),(2*w,.12,.10),0,I['steel'])
    [box(g,(s*.13,.06,1.1),(.035,.05,.9),0,I['zincsteel']) for s in(-1,1)]
    if box_: sides(g,[(3.0,.1),(6.7,.1),(6.7,4.2),(3.0,4.2)],-.2,3.35,'panel','sheetgrey',.5); box(g,(4.85,2.15,3.40),(3.9,4.3,.12),0,I['sheetgrey'])
    return S,None,[pt('gimun',0,-.9,3.7)]
# ---------------------------------------------------------------- palms
def fanleaf(m,c,out,l,r,droop):
    """a palm fan on its stalk: a shallow pleated cone whose cuts between the blades are drawn by the surface (its corners carry the place on the fan from 4 up)"""
    side=unit(np.cross(out,UP)); e=c+out*l*.52+UP*l*(.10-.18*droop); w=side*.016; m.add([c-w,c+w,e+w,e-w],[[0,1,2,3]],[[(.1,.4),(.1,.6),(.3,.6),(.3,.4)]],I['palmblade'],.35); ax=unit(e-c-UP*l*.20*droop); nn=unit(np.cross(side,ax)); t=r.random(); K=np.linspace(-2.05,2.05,8); L=l*.66
    P=[e+(ax*np.cos(k)+side*np.sin(k))*L*1.05+nn*L*(.16 if i%2 else .05)-UP*L*.20*droop*(.4+.6*np.cos(k)**2) for i,k in enumerate(K)]; m.add([e,*P],[[0,i+1,i+2] for i in range(7)],[[(4.,0.),(4+1.05*np.cos(K[i]),1.05*np.sin(K[i])),(4+1.05*np.cos(K[i+1]),1.05*np.sin(K[i+1]))] for i in range(7)],I['palmblade'],t)
def palm_lib(S,seed=2):
    """three windmill palms with a shaggy trunk, two feather palms"""
    r=np.random.default_rng(seed)
    for v,(hh,n) in enumerate(((4.6,24),(5.6,26),(3.7,22))):
        m=M(); lean=r.normal(size=2)*.10; z=np.array([-.3,.3,hh*.3,hh*.62,hh*.88,hh]); C=np.c_[lean[0]*(z/hh)**2,lean[1]*(z/hh)**2,z]; branch(m,C,[.15,.125,.135,.165,.185,.12],7,'bogwood',.13,seed=v)
        for i in range(46): a=i*2.4; k=r.uniform(.30,.97); c=np.array([np.interp(k*hh,z,C[:,j]) for j in range(3)]); d=np.array([np.cos(a),np.sin(a),0]); q=np.cross(d,UP)*.045; b=c+d*.14; m.add([b-q,b+q,b+d*.12+UP*.26],[[0,1,2],[2,1,0]],None,I['bogwood'],r.random())
        top=np.array([*lean,hh])
        for i in range(n):
            a=i*2.4+r.random()*.3; el=np.interp(i/n,[0,.35,.75,1],[1.25,.75,.10,-.55])+r.normal()*.08; fanleaf(m,top,np.array([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)]),r.uniform(1.2,1.55),r,np.clip(1.-el,.2,1.3))
        S.lib[f'palm{v}']=('m',m)
    for v,(hh,k,L) in enumerate(((2.6,.30,3.4),(1.5,.34,2.8))):   # arching feathers on a stout trunk set with cut stalks
        m=M(); branch(m,[(0,0,-.3),(0,0,.5),(.05,0,hh*.6),(.05,0,hh)],[k*1.1,k,k*.95,k*.7],9,'bogwood',.10,seed=8+v)
        for i in range(44): a=i*2.4; z=r.uniform(.15,1.)*hh; d=np.array([np.cos(a),np.sin(a),0]); q=np.cross(d,UP)*.06; b=np.array([.05,0,z])+d*k*.9; m.add([b-q,b+q,b+q*.8+d*.16+UP*.26,b-q*.8+d*.16+UP*.26],[[0,1,2,3],[3,2,1,0]],None,I['oldbark'],r.random())
        for i in range(30):
            a=i*2.4+r.random()*.3; el=np.interp(i/30,[0,.5,1],[1.3,.75,.15]); u=np.array([np.cos(a),np.sin(a),0]); t=np.linspace(0,1,5); l=L*r.uniform(.8,1.1); C=np.array([.05,0,hh])+u*(l*np.cos(el)*t)[:,None]*1.05+UP*(l*(np.sin(el)*t-(.55+.25*np.cos(el))*t*t))[:,None]; w=np.cross(u,UP)*.36*L/3; vv=UP*.20
            for j in range(4):
                for s in(-1,1): m.add([C[j],C[j+1],C[j+1]+w*s+vv,C[j]+w*s+vv][::s],[[0,1,2,3]],[[(t[j],.5),(t[j+1],.5),(t[j+1],.5+s*.5),(t[j],.5+s*.5)][::s]],I['fern'],r.uniform(.4,1.))
        S.lib[f'plume{v}']=('m',m)
    m=M()   # low fan palm without a trunk
    for i in range(34): a=i*2.4+r.random()*.3; el=r.uniform(.25,1.35); fanleaf(m,np.array([np.cos(a)*.25,np.sin(a)*.25,.05]),np.array([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)]),r.uniform(1.3,1.8),r,r.uniform(.1,.6))
    S.lib['fanbush']=('m',m)
    m=M()   # splints: four poles tied to the trunk
    for i in range(4): a=i*np.pi/2+.4; d=np.array([np.cos(a),np.sin(a),0]); rod(m,d*1.15-UP*.2,d*.12+UP*2.05,.035,'panel',4)
    [rod(m,(np.cos(a)*.62,np.sin(a)*.62,.75),(np.cos(a+np.pi/2)*.62,np.sin(a+np.pi/2)*.62,.75),.03,'panel',3) for a in np.arange(4)*np.pi/2+.4]; S.lib['splint']=('m',m)
def palms(at,seed=2):
    """palms by number: [x, y, scale, kind], kind 0 windmill palm, 1 the same with splints, 2 feather palm, 3 low fan palm"""
    S=H.Scene(); palm_lib(S); r=np.random.default_rng(seed)
    for x,y,s,k in at:
        S.put('fanbush' if k==3 else f'plume{r.integers(2)}' if k==2 else f'palm{r.integers(3)}',[T((x,y,0),rz=r.random()*6.28,s=(s,s,s*r.uniform(.88,1.12)))]); k==1 and S.put('splint',[T((x,y,0),rz=r.random()*6.28)])
    return S,None,[]
# ---------------------------------------------------------------- water garden
def archbridge(l=27.5,w=2.3,rise=1.55,low=.55,pier=2.4,rail=1.15):
    """footbridge on two arched steel girders with one post in the middle, its railing of weathered timber. x runs along the bridge"""
    S=H.Scene(); g=S.g('b'); t=np.linspace(-1,1,25); x=t*l/2; z=low+rise*(1-t*t); C=np.c_[x,0*x,z]
    for s in(-1,1):
        o=np.array([0,s*(w/2-.05),0]); sweep(g,np.array([(-.09,-.55),(.09,-.55),(.09,0),(-.09,0)]),C+o,I['maroon'],rnd=.5)
        P=curve(C+[0,s*w/2,0],int(l/1.25)+1); [box(g,(p[0],p[1],p[2]+rail/2),(.10,.09,rail+.1),0,I['oldbark'],T=None) for p in P]
        for h,k in((rail,.055),(rail*.70,.035),(rail*.42,.035),(rail*.14,.035)): sweep(g,np.array([(-.045,-k),(.045,-k),(.045,k),(-.045,k)]),C+[0,s*(w/2),h],I['oldbark'],rnd=.3+.4*h)
        [rod(g,(p[0],p[1],p[2]+.16),(q[0],q[1],q[2]+rail*.70),.028,'oldbark',3) for p,q in zip(P[:-1:2],P[1::2])]
    n=int(l/.30); P=curve(C,n+1); m=(P[1:]+P[:-1])/2; d=P[1:]-P[:-1]
    for i,(p,u) in enumerate(zip(m,d)): L=np.linalg.norm(u); u=u/L; box(g,(0,0,0),(L-.012,w-.12,.05),0,I['timber'],(i*7%10)/10,T=frame(p+UP*.03,u,(0,1,0),np.cross(u,(0,1,0))))
    lathe(g,[(.17,-pier),(.17,low+rise-.5)],10,I['maroon']); box(g,(0,0,low+rise-.62),(.3,w-.2,.22),0,I['maroon']); [box(g,(s*(l/2+.35),0,low-.5),(1.1,w+.5,1.3),0,I['stone']) for s in(-1,1)]
    return S,None,[]
def fence_(g,a,b,z,h=1.0):
    L=np.linalg.norm(b-a); n=max(1,int(round(L/1.5))); [box(g,(*(a+(b-a)*i/n),z+h/2),(.05,.05,h),0,I['blackmetal']) for i in range(n+1)]; [rod(g,(*a,z+k),(*b,z+k),.022,'blackmetal',4) for k in(h,h*.66,h*.34)]
def rubble(line,k=(.35,.75),rows=((.82,-.5),(.42,-.2),(-.02,.02)),seed=6,gap=.92,mat='stone'):
    """rough stones piled on the bank of a pond. line: the shore, the water on its left; rows: [distance towards the water, height] of each course"""
    from scipy.spatial import ConvexHull
    S=H.Scene(); r=np.random.default_rng(seed)
    for v in range(6):
        V=r.normal(size=(15,3)); V=np.sign(V)*np.abs(V/np.linalg.norm(V,axis=1)[:,None])**.62*[.74,.52,.46]*r.uniform(.86,1.08,(15,1)); h=ConvexHull(V); m=M(); [m.add(V,[[int(a) for a in (f if np.dot(np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]),n[:3])>0 else f[::-1])]],None,I[mat],.35+.3*r.random()) for f,n in zip(h.simplices,h.equations)]; S.lib[f'rubble{mat}{v}']=('m',m)
    q=np.asarray(line,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    for j,(o,z) in enumerate(rows):
        t=r.uniform(0,.5)
        while t<s[-1]:
            e=r.uniform(*k)*(1.1-.10*j); c=np.array([np.interp(t,s,q[:,i]) for i in(0,1)]); d=unit([np.interp(t+.3,s,q[:,i])-np.interp(t-.3,s,q[:,i]) for i in(0,1)]); n=np.array([-d[1],d[0]]); c=c+n*(o+r.normal()*.09); S.put(f'rubble{mat}{r.integers(6)}',[T((*c,z+e*.16+r.normal()*.04),rz=np.arctan2(d[1],d[0])+r.normal()*.35,rx=r.normal()*.16,s=(e,e*r.uniform(.85,1.2),e*r.uniform(.85,1.15)))]); t+=e*1.30*gap*r.uniform(.88,1.12)
    return S,None,[]
def basin(ring,open_=(),t=.45,top=.32,deep=1.3,stones=None,rails=(),verge=0.):
    """straight walls of dressed stone round a basin, and a line of low blocks across the water. ring: outline of the water"""
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; n=len(q); r=np.random.default_rng(3)
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; d=b-a; L=np.linalg.norm(d); d=d/L; o=np.array([d[1],-d[0]]); h=.06 if i in open_ else top; z0=-deep
        W=frame((*((a+b)/2+o*(t/2-.1)),0),(*d,0),(*-o,0),(0,0,1)); g.add(*(lambda V,F:(V,F))(np.array([(-L/2,t/2,z0),(L/2,t/2,z0),(L/2,t/2,h-.12),(-L/2,t/2,h-.12)])@W[:3,:3].T+W[:3,3],[[1,0,3,2]]),[[(L,z0),(0,z0),(0,h),(L,h)]],I['fieldstone'],.5); g.add(np.array([(-L/2,-t/2,-.5),(L/2,-t/2,-.5),(L/2,-t/2,h-.12),(-L/2,-t/2,h-.12)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['fieldstone'],.5); m=max(1,int(L/1.2))
        for k in range(m): box(g,((k+.5)/m*L-L/2,0,h-.05),(L/m-.012,t+.12,.14),0,I['granite'],r.random(),T=W)
    if verge:   # turf laid over the cut behind the wall
        from shapely.geometry import Polygon
        a=Polygon(q).buffer(verge,join_style='mitre').difference(Polygon(q).buffer(.15,join_style='mitre')); v,f=tri(np.array(a.exterior.coords)[:-1],[np.array(h.coords)[:-1] for h in a.interiors])[::-1]; v=np.asarray(v)[:,:2]; g.add(np.c_[v,np.full(len(v),.03)],[[int(k) for k in (t if np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]])>0 else t[::-1])] for t in f],None,I['lawn'],.5)
    for p,q in rails: fence_(g,np.array(p,float),np.array(q,float),top)
    if stones:
        a,b=np.array(stones,float); m=int(np.linalg.norm(b-a)/.95)
        for k in range(m): c=a+(b-a)*(k+.5)/m; box(g,(*c,-.55),(.62,.62,.62),0,I['white'],r.random(),T=None)
    return S,None,[]
def waterplants(pads=(),tall=(),jets=(),canna=(),seed=5):
    """water garden: pads [x, y, r] of lilies in round clumps, tall [x, y, r] stands of reed mace, jets [x, y, h], canna [x, y, r] broad-leaved clumps with red heads"""
    S=H.Scene(); r=np.random.default_rng(seed)
    for v in range(4):   # a clump of floating leaves, crowded in the middle and loose at its edge
        m=M()
        for i in range(112):
            q=((i+.5)/112)**.5*(1.02+.12*r.random()); a=i*2.4+r.random()*.5; s=r.uniform(.075,.12); c=np.array([np.cos(a)*q,np.sin(a)*q,.045+.05*(1-q)*r.random()]); b=np.linspace(.25,6.03,8)+r.random()*6.28; m.add(np.r_[[c],np.c_[c[0]+np.cos(b)*s,c[1]+np.sin(b)*s,np.full(8,c[2])+r.normal(size=8)*.004]],[[0,1+j,2+j] for j in range(7)],[[(.5,.5),(.5+.5*np.cos(b[j]),.5+.5*np.sin(b[j])),(.5+.5*np.cos(b[j+1]),.5+.5*np.sin(b[j+1]))] for j in range(7)],I['lotuspad'],r.uniform(0,.44),True)
        S.lib[f'padclump{v}']=('m',m)
    for x,y,k in pads: S.put(f'padclump{r.integers(4)}',[T((x,y,0),rz=r.random()*6.28,s=(k*r.uniform(.85,1.15),k*r.uniform(.8,1.1),1.))])
    for v in range(3):
        m=M()
        for i in range(58):
            a=r.random()*6.28; q=r.random()**.5*.8; c=np.array([np.cos(a)*q,np.sin(a)*q,-.3]); h=r.uniform(.9,1.9); u=np.array([np.cos(a),np.sin(a),0])*r.uniform(.05,.5); w=np.array([-np.sin(a),np.cos(a),0])*.028; b=c+u*.4+UP*h*.62; e=c+u+UP*h; m.add([c-w,c+w,b+w*.9,b-w*.9],[[0,1,2,3]],[[(0,0),(0,1),(.6,1),(.6,0)]],I['palmblade'],r.uniform(.5,1.)); m.add([b-w*.9,b+w*.9,e],[[0,1,2]],[[(.6,0),(.6,1),(1.,.5)]],I['palmblade'],r.uniform(.5,1.))
        S.lib[f'mace{v}']=('m',m); m=M()
        for i in range(17):
            a=r.random()*6.28; q=r.random()**.5; c=np.array([np.cos(a)*q,np.sin(a)*q,-.2]); h=r.uniform(.9,1.5); rod(m,c,c+UP*h,.02,'culm',3)
            for j in range(5): b=j*2.4+a; d=unit([np.cos(b),np.sin(b),.9]); p=c+UP*h*(.2+.15*j); k=unit(np.cross(d,UP))*.10; m.add([p,p+d*.28-k,p+d*.62-UP*.06,p+d*.28+k],[[0,1,2,3]],[[(0,.5),(.5,0),(1,.5),(.5,1)]],I['palmblade'],r.uniform(.6,1.))
            if i%2==0:
                for j in range(6): b=j*2.4+a; d=unit([np.cos(b),np.sin(b),.7]); p=c+UP*(h+.035*j); k=unit(np.cross(d,UP))*.032; m.add([p,p+d*.06-k,p+d*.12+UP*.01,p+d*.06+k],[[0,1,2,3],[3,2,1,0]],None,I['orangered' if v else 'yellow'],r.random())
        S.lib[f'canna{v}']=('m',m)
    for nm,q in(('mace',tall),('canna',canna)): [S.put(f'{nm}{r.integers(3)}',[T((x+np.cos(a)*k*d,y+np.sin(a)*k*d,0),rz=r.random()*6.28,s=r.uniform(.8,1.2))]) for x,y,k in q for a,d in zip(r.uniform(0,6.28,max(1,int(k*k*3.2))),r.random(max(1,int(k*k*3.2)))**.5)]
    g=S.g('jets')
    for x,y,h in jets:
        for i in range(18): a=i*2.4; q=.05+.12*r.random(); k=h*r.uniform(.30,.62); d=np.array([np.cos(a),np.sin(a),0]); w=np.cross(d,UP)*r.uniform(.015,.03); c=np.array([x,y,0]); g.add([c+d*q*.4-w,c+d*q*.4+w,c+d*q*1.6+UP*k],[[0,1,2],[2,1,0]],None,I['foam'],r.random())
        lathe(g,[(.34,.02),(.16,.06),(.08,h*.34),(0,h*.40)],9,I['foam'],c=(x,y,0))
    return S,None,[]
def cones(at):
    """tall white pointed fountains standing on the lawn"""
    S=H.Scene(); g=S.g('b'); [lathe(g,[(k*.24,-.2),(k*.22,h*.25),(k*.14,h*.62),(k*.06,h*.9),(0,h)],12,I['white'],c=(x,y,0)) for x,y,h,k in at]; return S,None,[]
def lampposts(at,kind=(),seed=1):
    """garden lamps: [x, y, height, kind], kind 0 grey post with a flat disc on top, 1 plain tall steel post, 2 ball lamp, 3 floodlight frame"""
    S=H.Scene(); g=S.g('b')
    for x,y,h,k in at:
        lathe(g,[(.13,-.2),(.13,.5),(.075,.6),(.06,h-.45)] if k!=1 else [(.16,-.2),(.16,h)],8,I['zincsteel' if k<2 else 'steel'],c=(x,y,0))
        if k==0: lathe(g,[(.10,h-.95),(.13,h-.85),(.13,h-.5),(.08,h-.42)],8,I['blackmetal'],c=(x,y,0)); lathe(g,[(.10,h-.42),(.46,h-.16),(.48,h-.08),(.30,h),(.02,h+.03)],14,I['white'],c=(x,y,0))
        elif k==2: t=np.linspace(-1.4,1.57,7); lathe(g,[(np.cos(a)*.24,h-.2+np.sin(a)*.24) for a in t],10,I['white'],c=(x,y,0))
        elif k==3: [box(g,(x+i*.55,y,h+j*.42),(.42,.20,.30),0,I['blackmetal']) for i in(-1.5,-.5,.5,1.5) for j in(0,1)]; [box(g,(x,y,h+j*.42-.2),(2.4,.08,.08),0,I['steel']) for j in(0,1)]
    return S,None,[]
def tubs(at,seed=4):
    """large bright planters with a clipped bush or flowers: [x, y, scale]"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for i,(x,y,k) in enumerate(at):
        lathe(g,[(.44*k,0),(.50*k,.10*k),(.58*k,.62*k),(.66*k,.66*k),(.67*k,.80*k),(.60*k,.80*k),(.55*k,.72*k)],16,I['rosepaint'],c=(x,y,.02),smooth=False)
        for _ in range(190): d=unit(r.normal(size=3)); d[2]=abs(d[2]); c=np.array([x,y,.78*k])+d*[.55*k,.55*k,.62*k]*r.uniform(.82,1.); s=unit(np.cross(d,r.normal(size=3)))*.09; u=unit(np.cross(s,d))*.12; g.add([c-u,c+s,c+u,c-s],[[0,1,2,3]],[[(0,.5),(.5,0),(1,.5),(.5,1)]],I['palmblade' if i%3 or _%4 else 'redblade'],r.random())
    return S,None,[]
def frontrail(w=9.6,h=1.1):
    """steel railing at the edge of the water with a white bench before it"""
    S=H.Scene(); g=S.g('b'); [lathe(g,[(.04,-.1),(.04,h)],7,I['zincsteel'],c=(x,0,0)) for x in np.linspace(-w/2,w/2,6)]; [tube(g,np.array([(-w/2,0,z),(w/2,0,z)]),.028,'zincsteel',6) for z in(h,h*.72,h*.46,h*.2)]
    for x in(-1.2,): [box(g,(x,.75+.13*i,.45),(2.2,.10,.04),0,I['white']) for i in range(4)]; [box(g,(x,.68,.62+.12*i),(2.2,.04,.09),0,I['white']) for i in range(3)]; [box(g,(x+s*1.0,.95,.22),(.06,.5,.45),0,I['white']) for s in(-1,1)]
    return S,None,[]
# ---------------------------------------------------------------- slide tower
def octo(r,n=8,rot=None): a=np.arange(n)/n*2*np.pi+(np.pi/n if rot is None else rot); return np.c_[np.cos(a),np.sin(a)]*r
def railed(g,q,z,h=1.15,mat='blackmetal',step=.34,gap=()):
    """railing of upright bars round an outline"""
    for i,(a,b) in enumerate(zip(q,np.roll(q,-1,0))):
        if i in gap: continue
        L=np.linalg.norm(b-a); d=(b-a)/L; W=frame((*(a+b)/2,z),(*d,0),(-d[1],d[0],0),(0,0,1)); [box(g,(0,0,k),(L,.06,.06),0,I[mat],T=W) for k in(h,.12)]; m=max(2,int(L/step)); [box(g,((j/m-.5)*L,0,h/2),(.03,.03,h) if j%m else (.08,.08,h),0,I[mat],T=W) for j in range(m+1)]
def fence(g,q,h,mat,step=2.2):
    """light wire fence: posts, two rails and thin uprights between them"""
    q=np.asarray(q,float)
    for a,b in zip(q[:-1],q[1:]):
        L=np.linalg.norm(b-a); d=(b-a)/L; W=frame((*(a+b)/2,0),(*d,0),(-d[1],d[0],0),(0,0,1)); [box(g,(0,0,k),(L,.05,.06),0,I[mat],T=W) for k in(h-.05,.15,h*.55)]; n=max(1,int(round(L/step))); [box(g,((j/n-.5)*L,0,h/2),(.09,.09,h),0,I[mat],T=W) for j in range(n+1)]; k=int(L/.24); [box(g,((j/k-.5)*L,0,h/2),(.022,.022,h-.2),0,I[mat],T=W) for j in range(k)]
def slide(g,P,r=.56,n=60,seam=1.5,posts=()):
    """closed tube of polished steel with a flange at every joint"""
    C=curve(P,n); tube(g,C,r,'zincsteel',10); [g.add(q,[list(range(10))],None,I['blackmetal'],.3) for e,f in((0,1),(-1,-2)) for u in [unit(C[e]-C[f])] for x in [unit(np.cross(u,UP))] for y in [np.cross(u,x)] for t in [np.arange(10)/10*2*np.pi] for q in [C[e]-u*.12+(x*np.cos(t)[:,None]+y*np.sin(t)[:,None])*r*.98]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; d=np.gradient(C,axis=0); a=np.arange(10)/10*2*np.pi
    for s in np.arange(seam,L[-1],seam): c=np.array([np.interp(s,L,C[:,i]) for i in range(3)]); u=unit([np.interp(s,L,d[:,i]) for i in range(3)]); tube(g,np.array([c-u*.03,c+u*.03]),r*1.045,'steel',10,rnd=.7)
    for s,x,y in posts:   # a post beside the tube with a bracket under it
        c=np.array([np.interp(s*L[-1],L,C[:,i]) for i in range(3)]); p=np.array([c[0]+x,c[1]+y]); lathe(g,[(.17,-.4),(.17,c[2]+.7)],8,I['roofbrown'],c=(*p,0)); rod(g,(*p,c[2]-.15),c-UP*r*.8,.09,'roofbrown',4); rod(g,(*p,c[2]-1.3),c-UP*r,.06,'roofbrown',4)
def slidetower(text='정글타워'):
    """climbing tower: a brown steel frame in eight sides, a hollow trunk of moulded bark in front, two tubes that wind down on the left, a rock porch with a second small tower on the right"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(6); R=4.35; O=octo(R); br='roofbrown'
    for x,y in O: box(g,(x,y,7.1),(.28,.28,15.),0,I[br])
    for z in(3.4,6.6,9.6,12.4,14.2):
        for a,b in zip(O,np.roll(O,-1,0)): rod(g,(*a,z),(*b,z),.12,br,4)
        z>3 and extrude(g,octo(R-.15),.14,I['timber'],T=frame((0,0,z-.1),(1,0,0),(0,0,-1),(0,1,0)))
    for z0,z1 in((6.6,9.6),(9.6,12.4)): railed(g,O*.99,z0,z1-z0-.1,br,.30)
    railed(g,O*1.02,14.2,1.25); Q=octo(2.75,8); [box(g,(x,y,15.7),(.18,.18,3.4),0,I[br]) for x,y in Q]; extrude(g,octo(2.95),.18,I[br],T=frame((0,0,17.2),(1,0,0),(0,0,-1),(0,1,0))); railed(g,Q,17.25,1.25); [rod(g,(*p,15.),(*q,17.1),.05,br,3) for p,q in zip(Q,np.roll(Q,-1,0))]; lathe(g,[(.03,17.2),(.02,19.4)],4,I['blackmetal'],c=(1.6,1.4,0))
    t=np.linspace(0,2*np.pi*2.2,40); [box(g,(np.cos(a)*1.25,np.sin(a)*1.25,.3+a/(4.4*np.pi)*13.6),(1.3,1.3,.08),0,I['steel'],T=None) for a in np.linspace(0,4.4*np.pi,58)]; tube(g,np.c_[np.cos(t)*1.95,np.sin(t)*1.95,1.3+t/(4.4*np.pi)*13.6],.05,br,4); lathe(g,[(.14,0),(.14,14.2)],8,I[br])
    # balcony on the right
    B=[(4.2,-2.4),(6.0,-2.4),(6.0,.2),(4.2,.2)]; extrude(g,np.array(B),.16,I[br],T=frame((0,0,10.0),(1,0,0),(0,0,-1),(0,1,0))); railed(g,np.array(B),10.05,1.35,'rosepaint',.26,gap=(3,)); [rod(g,(4.2,y,8.2),(5.8,y,9.9),.08,br,4) for y in(-2.2,0)]
    # the trunk: bark on the front half, flaring to the foot, torn into spikes above
    A=np.linspace(-1.62,1.62,41); Z=np.r_[-.4,np.linspace(.2,12.2,25),np.linspace(12.8,16.4,8)]; n0=gaussian_filter(r.normal(size=(len(Z),len(A))),(3.2,.9)); n0/=n0.std(); tip=13.2+2.7*np.abs(np.sin(A*4.3+.6))**.7*np.exp(-(A/.95)**2)+.5
    prof=np.interp(Z,[-.4,1.,3.,6.,9.,12.5,16.4],[6.3,5.7,5.15,4.95,4.75,4.55,4.45])[:,None]; half=np.interp(Z,[0,3.,7.,8.6,11.,16.4],[1.,.98,.80,.52,.42,.40])[:,None]; ang=A[None]*half+np.interp(Z,[0,8,12],[0,.04,.10])[:,None]; rad=prof+n0*.16+.25*np.cos(A*9)[None]*.5; P=np.stack([np.sin(ang)*rad,-np.cos(ang)*rad,np.minimum(Z[:,None],tip[None]+0*Z[:,None])],-1)
    hole=lambda x,z:((x+2.7)/1.85)**2+(max(z-4.2,0)/3.1)**2<1 or ((x-1.5)/1.05)**2+(max(z-2.8,0)/2.2)**2<1; tr=S.g('trunk')
    ov=((-2.7,4.2,1.85,3.1),(1.5,2.8,1.05,2.2)); keep=np.array([[not hole(*P[i:i+2,j:j+2].reshape(-1,3).mean(0)[[0,2]]) for j in range(len(A)-1)] for i in range(len(Z)-1)])
    for i in range(len(Z)):   # corners that hang into an opening are drawn back to its rim
        for j in range(len(A)):
            if not keep[max(i-1,0):i+1,max(j-1,0):j+1].any(): continue
            for cx,cz,a,b in ov:
                x,y,z=P[i,j]; u,w=(x-cx)/a,max(z-cz,0)/b; f=np.hypot(u,w)
                if f<1: x=cx+a*u/max(f,.2); z=cz+b*w/max(f,.2) if w>0 else z; P[i,j]=x,-np.sqrt(max(rad[i,j]**2-x*x,.1)),z
    for i in range(len(Z)-1):
        for j in range(len(A)-1):
            q=P[[i,i,i+1,i+1],[j,j+1,j+1,j]]; c=q.mean(0)
            if not keep[i,j] or np.ptp(q[:,2])<.02: continue
            u=[(Z[k],A[l]*4.6) for k,l in((i,j),(i,j+1),(i+1,j+1),(i+1,j))]; tr.add(q,[[0,1,2,3]],[u],I['bogwood' if c[2]+n0[i,j]*1.1<10.9 else 'oldbark'],.7,True); tr.add(q[::-1]*[.955,.955,1],[[0,1,2,3]],[u[::-1]],I['bogwood'],.4,True)
    # tubes
    slide(g,[(-1.6,-1.4,16.0),(-3.6,-2.6,16.2),(-6.6,-3.0,15.6),(-9.0,-1.0,14.2),(-9.4,2.0,12.4),(-7.6,3.4,10.7),(-5.6,1.6,9.2),(-4.9,-1.6,7.9),(-6.0,-4.4,6.9),(-8.6,-5.6,6.0),(-11.5,-6.0,4.9),(-14.6,-6.3,3.3),(-17.4,-6.6,1.7),(-19.6,-6.8,1.0)],n=84,posts=((.16,.9,1.2),(.34,-.4,1.3),(.72,.2,1.3),(.86,.2,1.3)))
    slide(g,[(-3.0,2.0,10.9),(-5.8,2.6,10.6),(-9.4,1.8,9.9),(-12.6,.4,9.0),(-13.6,-2.4,7.9),(-12.2,-5.0,6.7),(-9.0,-7.4,5.2),(-5.4,-9.6,3.6),(-1.4,-12.0,2.1),(2.4,-14.4,1.2),(5.2,-16.0,.95)],n=80,posts=((.30,.8,1.0),(.52,-1.0,.6),(.74,-.3,1.2)))
    # porch of moulded rock with the sign, a second tower behind it
    k=S.g('rock')
    for x,y,R_,z in((5.6,-4.4,.75,3.4),(8.6,-4.8,.55,3.3),(11.2,-4.6,.95,3.6),(13.6,-4.2,.85,3.2),(15.4,-3.2,.7,2.6),(13.4,-1.2,1.1,3.7),(7.0,-3.0,.9,3.5)): stump(k,[(x,y,-.4),(x+.1,y,z*.4),(x-.08,y+.05,z*.75),(x,y,z)],[R_*1.25,R_,R_*.92,R_*1.05],9,'redcrag',.16,int(x*10))
    branch(k,[(4.6,-4.5,3.75),(6.8,-4.7,3.95),(9.2,-4.8,3.95),(11.6,-4.6,3.85),(14.2,-4.0,3.55)],[.62,.72,.72,.80,.62],9,'redcrag',.16,seed=70); box(g,(7.5,-5.55,3.95),(4.9,.22,1.15),0,I['bogwood'],.3); letters(g,E4,text,lambda i:(7.5+(i-(len(text)-1)/2)*1.08,3.95,0),.86,-5.70,'limepaint',.17)
    box(g,(9.6,-1.8,1.8),(9.0,4.6,3.6),0,I['redcrag'],.4); box(g,(8.0,-4.15,1.45),(2.6,.12,2.9),0,I['glass']); extrude(g,np.array([(4.4,-4.6),(14.4,-4.4),(14.4,1.4),(4.4,1.4)]),.2,I['timber'],T=frame((0,0,3.95),(1,0,0),(0,0,-1),(0,1,0))); railed(g,np.array([(4.6,-4.4),(14.2,-4.2),(14.2,1.2),(4.6,1.2)]),4.05,1.1,'steel',.5,gap=(3,))
    q=octo(1.9,8)+[11.6,-1.4]; [box(g,(x,y,5.3),(.14,.14,2.8),0,I[br]) for x,y in q]; extrude(g,q,.14,I[br],T=frame((0,0,5.75),(1,0,0),(0,0,-1),(0,1,0))); railed(g,q,5.8,1.2);
    slide(g,[(12.8,-.6,6.3),(15.2,.2,6.3),(17.6,-.2,5.4),(18.6,-2.2,4.3),(17.4,-4.4,3.3),(18.4,-6.4,2.3),(20.6,-7.6,1.4),(22.6,-8.2,1.0)],.42,46,1.3,((.42,.9,.4),(.70,.8,.4))); [slide(g,[(14.2,-2.4+i,4.4),(16.6,-3.4+i,3.6),(19.0,-4.6+i,2.0),(21.4,-5.4+i,.8)],.34,20,1.3) for i in(0.,1.1)]
    f=S.g('fence'); fence(f,[(-1.,-18.),(9.,-17.2),(19.,-14.)],1.35,'skypaint'); fence(f,[(-26.,-12.),(-16.,-16.4),(-8.,-18.2)],1.2,'yellow'); fence(f,[(-26.,-12.),(-27.,2.),(-20.,9.)],1.2,'rosepaint'); fence(f,[(19.,-14.),(24.,-4.),(22.,7.)],1.35,'limepaint')
    b=S.g('deck');
    for x,y,a in((-20.5,-22.6,.2),(-12.5,-23.6,.05)):
        W=T((x,y,0),rz=a); box(b,(0,0,.42),(4.6,3.2,.14),0,I['maroon'],T=W); [box(b,(u*1.9,v*1.2,.16),(.22,.22,.5),0,I['steel'],T=W) for u in(-1,1) for v in(-1,1)]; [box(b,(u,0,.86),(.12,1.5,.42),0,I['timber'],T=W) for u in(-.6,)]; rod(b,(W@[0,0,.4,1])[:3],(W@[0,0,3.5,1])[:3],.05,'timber',5); V=[(W@[*p,2.9,1])[:3] for p in octo(2.5)]; c=(W@[0,0,3.75,1])[:3]; [(b.add([V[i],V[(i+1)%8],c],[[0,1,2]],None,I['canvas'],.6),b.add([V[(i+1)%8],V[i],c],[[0,1,2]],None,I['limewash'],.3)) for i in range(8)]
    return S,None,[pt('jeonggeul',0,-5.,8.5)]
# ---------------------------------------------------------------- buildings of the garden
def glassrows(ring,turn=0.,bay=6.4,eave=3.6,rise=1.5,arch=False,sill=.5,white=.12):
    """joined glasshouses over any outline. turn: direction of the ridges in degrees; the outline is cut into bays, each with its own roof"""
    from shapely.geometry import Polygon, box as rect; from shapely.affinity import rotate
    S=H.Scene(); g=S.g('b'); P=rotate(Polygon(ring),-turn,origin=(0,0)).buffer(0); W=T(rz=np.radians(turn)); x0,y0,x1,y1=P.bounds; n=max(1,int(round((y1-y0)/bay))); w=(y1-y0)/n; pr=[(0,0),(.5,1),(1,0)] if not arch else [(0,0),(.12,.42),(.30,.82),(.5,1),(.70,.82),(.88,.42),(1,0)]
    def q4(V,mat,uv,k=.5): g.add(np.asarray(V,float)@W[:3,:3].T,[[0,1,2,3]] if len(V)==4 else [list(range(len(V)))],[uv],I[mat],k)
    for i in range(n):
        a,b=y0+i*w,y0+(i+1)*w; c=P.intersection(rect(x0-1,a+.02,x1+1,b-.02)).intersection(rect(x0-1,(a+b)/2-w*.2,x1+1,(a+b)/2+w*.2))
        for p in getattr(c,'geoms',[c]):
            if p.is_empty or p.area<w*1.2: continue
            u0,_,u1,_=p.minimum_rotated_rectangle.bounds; L=u1-u0; k=.35+.3*((i*7)%5)/5
            for (s,h),(s2,h2) in zip(pr[:-1],pr[1:]): sl=np.hypot((s2-s)*w,(h2-h)*rise); q4([(u0,a+s*w,eave+h*rise),(u1,a+s*w,eave+h*rise),(u1,a+s2*w,eave+h2*rise),(u0,a+s2*w,eave+h2*rise)],'whiteglass',[(0,0),(L,0),(L,sl),(0,sl)],k)
            box(g,((u0+u1)/2,a,eave),(L+.1,.26,.20),0,I['white'],T=W); box(g,((u0+u1)/2,b,eave),(L+.1,.26,.20),0,I['white'],T=W); box(g,((u0+u1)/2,(a+b)/2,eave+rise+.04),(L+.1,white,.12),0,I['white'],T=W)
            for u,s in((u0,-1),(u1,1)): V=[(u,a+x*w,eave+h*rise) for x,h in pr]; V=V if s>0 else V[::-1]; q4(V,'whiteglass',[(v[1]-a,v[2]) for v in V],k); q4([(u,a,0),(u,b,0),(u,b,eave),(u,a,eave)][::s],'whiteglass',[(0,0),(w,0),(w,eave),(0,eave)][::s],k); box(g,(u,(a+b)/2,sill/2),(.22,w,sill),0,I['concrete'],T=W); [rod(g,(W@[u,a+x*w,eave+h*rise,1])[:3],(W@[u,a+x2*w,eave+h2*rise,1])[:3],.07,'white',4) for (x,h),(x2,h2) in zip(pr[:-1],pr[1:])]
    q=np.array(P.exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]
    for a,b in zip(q,np.roll(q,-1,0)): L=np.linalg.norm(b-a); L>.5 and (q4([(*a,0),(*b,0),(*b,eave),(*a,eave)],'whiteglass',[(0,0),(L,0),(L,eave),(0,eave)]),box(g,(0,0,sill/2),(L,.24,sill),0,I['concrete'],T=W@frame((*(a+b)/2,0),(*(b-a)/L,0),(-(b-a)[1]/L,(b-a)[0]/L,0),(0,0,1))))
    return S,None,[]
def starball(r=4.4,up=.72,door=True):
    """ball-shaped garden tent of clear panes in a white frame with blue stars, on a ring of white pickets"""
    S=H.Scene(); g=S.g('b'); f=(1+5**.5)/2; V=np.array([(-1,f,0),(1,f,0),(-1,-f,0),(1,-f,0),(0,-1,f),(0,1,f),(0,-1,-f),(0,1,-f),(f,0,-1),(f,0,1),(-f,0,-1),(-f,0,1)],float); V/=np.linalg.norm(V[0]); z=V[0]; x=unit(np.cross(z,(0,0,1.))); y=np.cross(z,x); V=V@np.stack([x,y,z],1); a=[np.arctan2(v[1],v[0]) for v in V if .3<v[2]<.6][0]; a=-np.pi/2-a; V=V@np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]); FC=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; N=3; E=set()
    for a,b,c in FC:
        A,B,C=V[[a,b,c]]; q=lambda i,j:A+(B-A)*i/N+(C-A)*j/N
        for i in range(N):
            for j in range(N-i):
                for t in([(i,j),(i+1,j),(i,j+1)],[(i+1,j),(i+1,j+1),(i,j+1)]):
                    if any(u+v>N for u,v in t): continue
                    Q=np.array([unit(q(*u)) for u in t]); m=Q.mean(0)
                    if m[2]<-.10: continue
                    n=np.cross(Q[1]-Q[0],Q[2]-Q[0]); Q=Q if n@m>0 else Q[::-1]; tip=any(.3<v[2]<.6 and sum(.2<np.linalg.norm(p-v)<.45 for p in Q)==2 and max(np.linalg.norm(p-v) for p in Q)>.5 for v in V); W=Q*r+[0,0,up]; W[:,2]=np.maximum(W[:,2],.62); g.add(W,[[0,1,2]],[[(.5,1.)]*3],I['blue' if tip else 'whiteglass'],.2+.5*((i*7+j*3)%5)/5);
                    for u,v in zip(W,np.roll(W,-1,0)):
                        k=tuple(sorted((tuple(u.round(2)),tuple(v.round(2)))))
                        if k not in E: E.add(k); rod(g,u*1.004,v*1.004,.035,'white',4)
    lathe(g,[(r*1.0,-.1),(r*1.0,.62)],28,I['pane'],cap=False,smooth=False); a=np.arange(28)/28*2*np.pi; [box(g,(0,0,0),(.07,.12,.62),0,I['white'],T=T((np.cos(t)*(r+.06),np.sin(t)*(r+.06),.33),rz=t)) for t in a]; [tube(g,np.c_[np.cos(np.linspace(0,2*np.pi,41))*(r+.07),np.sin(np.linspace(0,2*np.pi,41))*(r+.07),np.full(41,z)],.04,'white',4) for z in(.08,.62)]
    lathe(g,[(.22,r+up-.1),(.22,r+up+.35),(.30,r+up+.36),(.30,r+up+.5),(.05,r+up+.56)],10,I['limewash'],smooth=False)
    if door: box(g,(0,-r+.15,1.15),(1.5,.9,2.3),0,I['white']); box(g,(0,-r-.32,1.12),(1.16,.06,2.0),0,I['pane']); box(g,(0,-r-.36,1.1),(.06,.06,2.),0,I['white'])
    return S,None,[]
def seamhall(w=22.,d=26.,h=5.2,rise=1.5,text='',vents=3):
    """low hall in dark standing-seam metal with ventilators on its ridge. The ridge runs front to back"""
    S=H.Scene(); g=S.g('b'); P=np.array([(-w/2,0),(w/2,0),(w/2,h),(0,h+rise),(-w/2,h)]); extrude(g,P,d,I['seamgrey'],T=None); a=np.arctan2(rise,w/2); L=np.hypot(w/2,rise)
    for s in(-1,1):
        W=frame((s*w/4,0,h+rise/2+.10),(s*np.cos(a),0,-np.sin(a)),(0,1.,0) if s>0 else (0,-1.,0),(s*np.sin(a)*1.,0,np.cos(a))) ; W[:3,1]=np.cross(W[:3,2],W[:3,0]); box(g,(.2,0,0),(L+.5,d+.8,.14),0,I['sheetgrey'],T=W); [box(g,(.2,v,.09),(L+.5,.05,.06),0,I['seamgrey'],T=W) for v in np.arange(-d/2,d/2+.1,.62)]
        [box(g,(s*(w/2+.03),v,h/2),(.05,.05,h),0,I['roofbrown']) for v in np.arange(-d/2,d/2,.55)]; [(box(g,(s*(w/2+.02),v,1.7),(.10,2.6,2.7),0,I['pane']),[box(g,(s*(w/2+.06),v+e,1.7),(.10,.08,2.8),0,I['blackmetal']) for e in(-1.3,0,1.3)]) for v in np.arange(-d/2+3,d/2-1,5.2)]
    [box(g,(u,-d/2-.03,h/2),(.05,.05,h),0,I['roofbrown']) for u in np.arange(-w/2,w/2+.1,.55)]; box(g,(0,-d/2-.05,1.55),(5.2,.12,3.1),0,I['glass']); [box(g,(u,-d/2-.12,1.55),(.09,.1,3.1),0,I['blackmetal']) for u in(-2.6,-1.3,0,1.3,2.6)]; box(g,(0,-d/2-1.1,3.3),(6.4,2.3,.22),0,I['blackmetal'])
    if text: letters(g,E4,text,lambda i:(-w/2+2.4+i*1.0,3.9,0),.80,-d/2-.09,'white',.13)
    for v in np.linspace(-d*.3,d*.3,vents): lathe(g,[(.42,h+rise-.1),(.42,h+rise+.55),(.62,h+rise+.62),(.62,h+rise+.9),(.1,h+rise+1.1)],10,I['zincsteel'],c=(0,v,0),smooth=False)
    return S,None,[]
def planthouse(w=26.,d=8.,h=4.2,units=6):
    """white service building with a row of cooling units on its roof behind louvres"""
    S=H.Scene(); g=S.g('b'); sides(g,[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],-.3,h,'white','sheetgrey',.6); box(g,(0,0,h+.05),(w+.3,d+.3,.18),0,I['limewash']); [box(g,(u,-d/2-.03,2.6),(2.0,.08,.9),0,I['glass']) for u in np.arange(-w/2+3,w/2-1,4.4)]; box(g,(w/2-3,-d/2-.04,1.1),(1.6,.10,2.2),0,I['steel'])
    for i in range(units):
        x=(i-(units-1)/2)*(w*.78/units); e=w*.78/units-.35; box(g,(x,.3,h+1.05),(e,3.2,1.9),0,I['limewash'],.4+.1*(i%3)); [box(g,(x,.3-1.62,h+.45+.24*j),(e-.3,.05,.10),0,I['steel']) for j in range(7)]; lathe(g,[(e*.32,h+2.0),(e*.36,h+2.3)],12,I['white'],c=(x,.3,0),cap=False,smooth=False); lathe(g,[(e*.30,h+2.02),(.02,h+2.08)],12,I['blackmetal'],c=(x,.3,0))
    return S,None,[]
def lofthouse(w=22.,d=13.,base=3.2,h=3.6,rise=3.6):
    """long gabled house of glass between brown steel frames, raised on a storey of posts and dark glass; solar panels lie on the roof"""
    S=H.Scene(); g=S.g('b'); br='roofbrown'; box(g,(0,0,base/2),(w-2.4,d-2.4,base),0,I['glass']); [box(g,(x,s*(d/2-.4),base/2),(.32,.32,base),0,I[br]) for s in(-1,1) for x in np.linspace(-w/2+.3,w/2-.3,6)]; box(g,(0,0,base+.12),(w+1.6,d+1.6,.34),0,I[br]); railed(g,np.array([(-w/2-.7,-d/2-.7),(w/2+.7,-d/2-.7),(w/2+.7,d/2+.7),(-w/2-.7,d/2+.7)]),base+.28,1.1,'steel',.9)
    z=base+.3; P=np.array([(-d/2+.3,z),(d/2-.3,z),(d/2-.3,z+h),(0,z+h+rise),(-d/2+.3,z+h)]); R=frame((0,0,0),(0,1,0),(-1,0,0),(0,0,1)); extrude(g,P,w-1.,I['pane'],T=R)
    for x in(-w/2+.35,w/2-.35):   # the end frame is a broad band of rust-brown steel
        F=[(-d/2,z),(-d/2,z+h),(0,z+h+rise+.25),(d/2,z+h),(d/2,z)]; [sweep(g,np.array([(-.45,-.16),(.45,-.16),(.45,.16),(-.45,.16)]),np.array([(x,*p),(x,*q)]),I['maroon'],up=(1,0,0) if False else unit(np.cross((1.,0,0),(0,*(np.array(q)-p)))),rnd=.6) for p,q in zip(F[:-1],F[1:])]; [box(g,(x+np.sign(x)*.02,y,z+h*.5+ (rise*(1-abs(y)/(d/2)))*.5),(.10,.10,h+rise*(1-abs(y)/(d/2))),0,I['blackmetal']) for y in np.arange(-d/2+1.6,d/2-1,1.6)]; [box(g,(x+np.sign(x)*.02,0,z+k),(.10,d-.6,.10),0,I['blackmetal']) for k in(1.2,2.5,h)]
    [box(g,(x,s*(d/2-.27),z+h/2),(.12,.10,h),0,I['blackmetal']) for s in(-1,1) for x in np.arange(-w/2+1.5,w/2-1,1.55)]; a=np.arctan2(rise,d/2); L=np.hypot(rise,d/2)
    for s in(-1,1): W=frame((0,s*d/4,z+h+rise/2+.14),(1.,0,0),(0,s*np.cos(a),-np.sin(a)),(0,s*np.sin(a),np.cos(a))); W[:3,0]=np.cross(W[:3,1],W[:3,2]); box(g,(0,.15,0),(w-.4,L+.5,.14),0,I['slatepaint'],T=W); [box(g,(x,.15,.09),(.05,L+.4,.05),0,I['zincsteel'],T=W) for x in np.arange(-w/2+1,w/2-.6,1.05)]; [box(g,(0,v,.09),(w-.6,.05,.05),0,I['zincsteel'],T=W) for v in(-L*.3,0,L*.3)]
    return S,None,[]
def zigtent(l=30.,d=11.,n=7,h=3.0,high=5.6):
    """white membrane roof folded into a row of pointed bays, a low white building along its front"""
    S=H.Scene(); g=S.g('b'); w=l/n
    for i in range(n):
        x=-l/2+w*i; a,b,c=(x,-d/2+1.5,h),(x+w,-d/2+1.5,h),(x+w/2,-d/2-.5,high-.9); e,f,k=(x,d/2,h+.5),(x+w,d/2,h+.5),(x+w/2,d/2+1.,high)
        for V in([a,c,k,e],[c,b,f,k]): g.add(V,[[0,1,2,3]],None,I['limewash'],.8,False); g.add([np.array(v)-[0,0,.03] for v in V[::-1]],[[0,1,2,3]],None,I['limewash'],.3)
        [rod(g,(*p[:2],0),p,.06,'white',5) for p in(a,e)]
    box(g,(0,-d/2-1.6,1.45),(l,3.4,2.9),0,I['limewash'],.7); box(g,(0,-d/2-1.6,2.95),(l+.3,3.7,.14),0,I['white']); [box(g,(x,-d/2-3.32,1.7),(1.5,.08,1.0),0,I['glass']) for x in np.arange(-l/2+2,l/2-1,3.6)]
    return S,None,[]
def pavilion(w=3.4,d=3.4,h=2.5,roof='slate',walls=''):
    """small shelter under a four-sided roof, open or with walls"""
    S=H.Scene(); g=S.g('b'); [box(g,(sx*(w/2-.2),sy*(d/2-.2),h/2),(.16,.16,h),0,I['timber']) for sx in(-1,1) for sy in(-1,1)]; V=[(sx*(w/2+.5),sy*(d/2+.5),h) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(0,0,h+1.5)]; g.add(V,[[i,(i+1)%4,4] for i in range(4)]+[[3,2,1,0]],None,I[roof],.5); box(g,(0,0,.4),(w-.4,d-.4,.12),0,I['timber'])
    if walls: box(g,(0,0,h/2),(w-.3,d-.3,h),0,I[walls]); [box(g,(x,s*(d/2-.13),h*.52),(1.3,.06,1.3),0,I['glass']) for s in(-1,1) for x in np.arange(-w/2+1.4,w/2-1,2.1)]
    return S,None,[]
def flowerbeds(beds,seed=7):
    """beds of low bedding plants: [outline, colour]. Each colour lies as a dense carpet"""
    from shapely.geometry import Polygon, Point
    S=H.Scene(); r=np.random.default_rng(seed); g=S.g('b')
    for q,mat in beds:
        P=Polygon(q); x0,y0,x1,y1=P.bounds; sides(g,q,-.05,.10,'stone','duff'); nm=f'bed{mat}'
        if nm not in S.lib:
            m=M()
            for _ in range(20): c=np.append(r.uniform(-.38,.38,2),r.uniform(.12,.34)); n=unit([*r.normal(size=2)*.45,1.]); u=unit(np.cross(n,(1.,.2,0))); v=np.cross(n,u); s=r.uniform(.13,.20); m.add([c-u*s-v*s,c+u*s-v*s,c+u*s+v*s,c-u*s+v*s],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],r.random())
            for _ in range(12): c=np.append(r.uniform(-.38,.38,2),.05); a=r.random()*6.28; d=np.array([np.cos(a),np.sin(a),1.])*.16; k=np.array([-np.sin(a),np.cos(a),0])*.05; m.add([c,c+d-k,c+d*1.6,c+d+k],[[0,1,2,3]],[[(0,.5),(.5,0),(1,.5),(.5,1)]],I['palmblade'],r.random())
            S.lib[nm]=('m',m)
        S.put(nm,[T((x,y,0),rz=r.random()*6.28,s=(1,1,r.uniform(.8,1.3))) for x in np.arange(x0+.3,x1,.62) for y in np.arange(y0+.3,y1,.62) if P.buffer(-.15).contains(Point(x,y))])
    return S,None,[]
MAKE=dict(glassdome=glassdome,leafbelt=leafbelt,rockgate=rockgate,palms=palms,archbridge=archbridge,basin=basin,rubble=rubble,waterplants=waterplants,cones=cones,lampposts=lampposts,frontrail=frontrail,tubs=tubs,slidetower=slidetower,glassrows=glassrows,starball=starball,seamhall=seamhall,planthouse=planthouse,lofthouse=lofthouse,zigtent=zigtent,pavilion=pavilion,flowerbeds=flowerbeds)
