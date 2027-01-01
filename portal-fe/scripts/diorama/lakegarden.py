"""The lake garden of Suncheon: what stands on and between its six hills. The hills themselves are land pieces of mounds.grounds.
Same axes as works.py: front = -Y, x right, z up, metres. Lines and places are given from the centre of the piece. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from works import pt
from sights import rod
from steam import tube
def both(f):
    """the model seen from afar and the one seen close by"""
    out=[]
    for fine in(False,True): S=H.Scene(); f(S,S.g('b'),fine); out.append(S)
    return out
def lib(S,n,make):
    if n not in S.lib: m=M(); make(m); S.lib[n]=('m',m)
def smooth(line,step):
    """an even run of points through the given ones, whatever they carry besides x and y; and the distance along it"""
    from scipy.interpolate import PchipInterpolator,make_interp_spline
    q=np.array(line,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; t=np.linspace(0,s[-1],max(2,int(round(s[-1]/step)))+1); p=np.c_[make_interp_spline(s,q[:,:2],k=min(3,len(q)-1))(t),PchipInterpolator(s,q[:,2:])(t)]; return p,t
def sideways(p): e=np.gradient(p[:,:2],axis=0); e/=np.hypot(*e.T)[:,None]; return np.c_[e,np.zeros(len(e))],np.c_[-e[:,1],e[:,0],np.zeros(len(e))]
def post(S,a,b,r,mat='ironbrown',n=10):
    """round column from a up to b, one unit column stretched"""
    lib(S,'post'+mat,lambda m:lathe(m,[(1.,0),(1.,1.)],n,I[mat])); S.put('post'+mat,T(a,s=(r,r,b[2]-a[2])))
def beam(S,a,b,w,h,mat='ironbrown'):
    """square member between two points"""
    lib(S,'beam'+mat,lambda m:box(m,(0,0,0),(1,1,1),0,I[mat],.5)); a,b=np.array(a,float),np.array(b,float); z=(b-a)/np.linalg.norm(b-a); y=np.cross(z,(0,0,1.)) if abs(z[2])<.99 else np.array([0,1.,0]); y/=np.linalg.norm(y); x=np.cross(y,z); S.put('beam'+mat,frame((a+b)/2,x*h,y*w,z*np.linalg.norm(b-a)))
# ---------------------------------------------------------------- the bridge over the lake
def wavebridge(line,water=-1.2,bents=(),trestles=(),pads=(),lean=(.16,.40)):
    """footbridge that winds over the water and rises and falls: a blue deck between bands of brown steel, close pickets that lean outward more or less, blue rails threaded through them, and round steel legs.
    line: [x, y, height of the deck, width]; bents: distances of the pairs of legs; trestles: runs [from, to] held by braced legs; pads: [outline, height] landings"""
    def make(S,g,fine):
        p,s=smooth(line,.6 if fine else 1.5); d,n=sideways(p); C=p[:,:3]; w=p[:,3:4]/2; L=s[-1]; u=s-L/2; A,B=C+n*w,C-n*w; up=np.array([0,0,1.])
        grid(g,np.stack([B,A],1),I['tealdeck'],uv=np.stack([np.c_[u,-w[:,0]],np.c_[u,w[:,0]]],1),smooth=True,rnd=.5)
        for e,E in((1,A),(-1,B)):   # the steel band along each side, and the underside
            o=E+n*e*.10; V=[E+up*.10,o+up*.10,o-up*.56,E-up*.56]; [grid(g,np.stack([a,b],1),I['ironbrown'],smooth=True,rnd=.45,flip=e>0) for a,b in zip(V,V[1:])]
        grid(g,np.stack([A-up*.30,B-up*.30],1),I['ironbrown'],smooth=True,rnd=.3)
        at=lambda t:np.array([np.interp(t,s,C[:,k]) for k in range(3)]); side=lambda t:(lambda v:v/np.linalg.norm(v))(np.array([np.interp(t,s,n[:,k]) for k in range(3)])); wide=lambda t:float(np.interp(t,s,w[:,0])); tilt=lambda t,e:lean[0]+(lean[1]-lean[0])*(.5+.5*np.sin(t/9.5+(0 if e>0 else 2.2)))
        k=.36 if fine else .72; lib(S,'picket',lambda m:box(m,(0,0,.48),(.085 if fine else .13,.055,1.95),0,I['ironbrown'],.5)); X=[]
        for t in np.arange(k/2,L,k):
            a,v,q=at(t),side(t),wide(t); f=np.array([v[1],-v[0],0])
            for e in(1,-1): c=tilt(t,e); z=up*np.cos(c)+v*e*np.sin(c); X.append(frame(a+v*e*(q+.13),f,np.cross(z,f),z))
        S.put('picket',X)
        for e in(1,-1):
            for h,o in((.42,0),(.74,0),(1.06,0),(1.34,0)) if fine else ((.42,0),(.90,0),(1.34,0)): c=tilt(s,e)[:,None]; tube(g,C+n*e*(w+.13-.06+np.tan(c)*h)+up*h,.035 if fine else .05,'tubeblue',6 if fine else 4)
        for t in bents:
            a,v,q=at(t),side(t),wide(t); legs=[a+v*e*q*.62-up*.52 for e in(1,-1)]; [post(S,(c[0],c[1],water-1.2),c,.19) for c in legs]; beam(S,a+v*(q+.04)-up*.62,a-v*(q+.04)-up*.62,.26,.24)
        for t0,t1 in trestles:
            T_=[t0,(t0+t1)/2,t1]
            for e in(1,-1):
                P=[at(t)+side(t)*e*wide(t)*.72-up*.50 for t in T_]; [post(S,(c[0],c[1],water-1.2),c,.19) for c in P]; lo=[np.array([c[0],c[1],water+.55]) for c in P]; hi=[c-up*.35 for c in P]
                [beam(S,a,b,.14,.16) for a,b in((lo[0],lo[1]),(lo[1],lo[2]),(hi[0],hi[1]),(hi[1],hi[2]),(lo[1],hi[0]),(lo[1],hi[2]))]
            for t in T_: a,v,q=at(t),side(t),wide(t); beam(S,a+v*(q+.04)-up*.62,a-v*(q+.04)-up*.62,.26,.24)
        for q,z in pads: q=np.array(q,float); q=q if area(q)>0 else q[::-1]; k=len(q); g.add(np.r_[np.c_[q,np.full(k,z)],np.c_[q,np.full(k,z-.7)]],[list(range(k))]+[[i+k,(i+1)%k+k,(i+1)%k,i] for i in range(k)],None,I['concrete'],.5)
    F,N=both(make); p,s=smooth(line,1.); d,n=sideways(p); i=int(np.argmin(abs(s-62))); return F,N,[pt('ecodeck',*(p[i,:3]+[0,0,.1])),pt('ecopicket',*(p[i,:3]+n[i]*(p[i,3]/2+.3)+[0,0,1.2]),n[i])]
# ---------------------------------------------------------------- stones and small works
def _stone(m,r,mat,nu=12,nv=7,flat=.5,cut=12,pow_=14):
    """one worn stone in the unit box, its foot sunk"""
    q=r.normal(size=(cut,3)); q/=np.linalg.norm(q,axis=1)[:,None]; q=np.r_[q,[[0,0,1],[0,0,-1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0]]]; e=np.r_[r.uniform(.84,1.1,cut),.82,.9,1.,1.,.9,.9]; t=np.linspace(0,2*np.pi,nu+1); f=np.linspace(-np.pi/2,np.pi/2,nv)[:,None]; U=np.stack([np.cos(f)*np.cos(t),np.cos(f)*np.sin(t),np.broadcast_to(np.sin(f),(nv,nu+1))],2); R=(np.maximum(np.einsum('ijk,lk->ijl',U,q)/e,0)**pow_).sum(2)**(-1/pow_); R[:,-1]=R[:,0]; grid(m,U*R[...,None]*[.5,.5,.5],I[mat],smooth=True,rnd=float(r.uniform(.2,.8)),flip=True)
def rubbleshore(line,z=-1.2,h=.95,rows=3,seed=5,closed=True,mats=('rosestone','rawgranite','rosestone')):
    """a shore held by stacked field stones, flat ones laid in rows that step back: line [x, y] at its foot, the land on its left"""
    from shapely.geometry import LineString
    def make(S,g,fine):
        r=np.random.default_rng(seed)
        for i,m in enumerate(mats):
            for k in range(3): lib(S,f'rub{i}{k}',lambda b:_stone(b,np.random.default_rng(seed+10*i+k),m,11 if fine else 7,7 if fine else 5,pow_=20))
        q=np.array(line,float); q=np.r_[q,q[:1]] if closed else q; l=LineString(q); X={}
        for j in range(-1,rows):
            s=r.uniform(0,.5); back=.40*(j+1); y=z+h*(j+.45)/rows
            while s<l.length:
                w=r.uniform(.5,1.55)*(1.2 if j<1 else 1.); a=np.array(l.interpolate(s).coords[0]); b=np.array(l.interpolate(min(s+w,l.length)).coords[0]); d=b-a; k=np.linalg.norm(d); s+=w*.93
                if k<.2: continue
                d/=k; n_=np.array([-d[1],d[0]]); c=(a+b)/2+n_*(back+r.uniform(-.24,.24)); t=r.uniform(.72,.98); X.setdefault(f'rub{r.choice(len(mats),p=[.42,.24,.34])}{r.integers(3)}',[]).append(T((*c,y+r.uniform(-.05,.05)),rz=np.arctan2(d[1],d[0])+r.normal(0,.13)+(np.pi if r.random()<.5 else 0),rx=r.normal(0,.16),ry=r.normal(0,.13),s=(w*1.10,t,h/rows*r.uniform(1.0,1.9))))
        for k,v in X.items(): S.put(k,v)
    F,N=both(make); q=np.array(line,float); return F,N,[pt('rubbleedge',*q[len(q)//8],z+h*.7)]
def standing(at,seed=3,part=None,mat='slatestone'):
    """smooth upright stones set on a hill: [x, y, z of the foot, height, width, turn]"""
    def make(S,g,fine):
        r=np.random.default_rng(seed)
        for x,y,z,h,w,t in at:
            n,k=(18,16) if fine else (10,8); a=np.linspace(0,2*np.pi,n+1); f=np.linspace(0,1,k); lean=r.normal(0,.035,2); ph=r.uniform(0,6,4); V=[]
            for v in f:
                top=np.clip((v-.72)/.28,0,1); c=np.sqrt(max(1e-4,1-top**2.4)); q=3.2; cs,sn=np.cos(a),np.sin(a); R=(abs(cs)**q+abs(sn)**q)**(-1/q); wob=1+.07*np.sin(v*5+ph[0]+a)+.045*np.sin(v*9+ph[1]-2*a); wob[-1]=wob[0]; V.append(np.c_[cs*R*w/2*c*wob*(1-.14*v)+lean[0]*v*h,sn*R*w*.27*c*wob*(1-.1*v)+lean[1]*v*h,np.full(n+1,-.25+v*(h+.25))])
            grid(g,np.array(V)@T(rz=np.radians(t))[:3,:3].T+[x,y,z],I[mat],smooth=True,rnd=float(r.uniform(.2,.8)),flip=True)
    F,N=both(make); return F,N,[pt(k,*p) for k,*p in(part or [])]
def lowwalls(lines,w=.5,h=.45,mat='whitewalk',down=.25,step=1.2,round_=False):
    """low walls, seats or edging boards that run over the ground: lines of [x, y, z of the ground]"""
    def make(S,g,fine):
        for l in lines:
            p,s=smooth(l,step if fine else step*2); d,n=sideways(p); C=p[:,:3]; u=s-s[-1]/2; O=[(-w/2,-down),(-w/2,h),(w/2,h),(w/2,-down)]; E=[C+n*a+[0,0,b] for a,b in O]; v=np.cumsum([0,h+down,w,h+down])
            [grid(g,np.stack([E[i],E[i+1]],1),I[mat],uv=np.stack([np.c_[u,np.full(len(u),v[i])],np.c_[u,np.full(len(u),v[i+1])]],1),smooth=True,rnd=.5) for i in range(3)]
            [g.add([E[k][j] for k in range(4)],[[0,1,2,3] if j else [3,2,1,0]],None,I[mat],.5) for j in(0,-1)]
    return (*both(make),[])
def ropes(lines,h=.72,step=2.6,mat='postgreen'):
    """thin posts with a cord between them along the way up a hill; drawn only near by"""
    S=H.Scene(); g=S.g('b'); lib(S,'stake',lambda m:box(m,(0,0,h/2-.1),(.045,.045,h+.2),0,I[mat],.5)); X=[]
    for l in lines:
        p,s=smooth(l,step); X+=[T(q[:3]) for q in p]
        for a,b in zip(p[:-1,:3],p[1:,:3]): t=np.linspace(0,1,5)[:,None]; tube(g,a+(b-a)*t+np.c_[np.zeros((5,2)),h-.03-.16*np.sin(np.pi*t[:,0])],.012,'canvas',3,cap=False)
    S.put('stake',X); return H.Scene(),S,[]
def slabs(floors,down=.9):
    """level floors with an edge that can be seen: [outline, height, material of the top, material of the side]"""
    S=H.Scene(); g=S.g('b')
    for q,z,top,side in floors:
        q=np.array(q,float); q=q if area(q)>0 else q[::-1]; n=len(q); o=np.round(q.mean(0)); t,v=tri(q); g.add(np.c_[q,np.full(n,z)],[[int(i) for i in (f if np.cross(q[f[1]]-q[f[0]],q[f[2]]-q[f[0]])>0 else f[::-1])] for f in t],[(q-o)[list(f if np.cross(q[f[1]]-q[f[0]],q[f[2]]-q[f[0]])>0 else f[::-1])] for f in t],I[top],.5)
        L=np.r_[0,np.cumsum(np.hypot(*(np.roll(q,-1,0)-q).T))]; L=L-L[-1]/2
        for i in range(n): a,b=q[i],q[(i+1)%n]; g.add([(*a,z-down),(*b,z-down),(*b,z),(*a,z)],[[0,1,2,3]],[[(L[i],0),(L[i+1],0),(L[i+1],down),(L[i],down)]],I[side],.5)
    return S,None,[]
# ---------------------------------------------------------------- shade by the lake
def roofshades(at,w=3.6,h=2.9):
    """square white canvas roofs on one post over a table with benches: [x, y, z, turn]"""
    def make(S,g,fine):
        def one(m):
            k=w/2; P=np.array([(-k,-k,h-.55),(k,-k,h-.55),(k,k,h-.55),(-k,k,h-.55),(0,0,h)]); m.add(P,[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],None,I['canvas'],.7); m.add(P[:4]-[0,0,.16],[[3,2,1,0]],None,I['canvas'],.35); [m.add([P[i]-[0,0,.16],P[(i+1)%4]-[0,0,.16],P[(i+1)%4],P[i]],[[0,1,2,3]],None,I['canvas'],.6) for i in range(4)]; lathe(m,[(.05,-.3),(.05,h)],6,I['agedwood'])
            box(m,(0,0,.72),(1.5,.8,.06),0,I['deckwood'],.5); [box(m,(0,s*.72,.42),(1.5,.34,.06),0,I['deckwood'],.4) for s in(-1,1)]
            if fine: [box(m,(x,0,.36),(.08,1.4,.70),0,I['agedwood'],.5) for x in(-.55,.55)]; [rod(m,(0,0,h-.75),tuple(P[i]*[.96,.96,1]-[0,0,.14]),.018,'agedwood',4) for i in range(4)]
        lib(S,'shade',one); S.put('shade',[T((x,y,z),rz=np.radians(t)) for x,y,z,t in at])
    return (*both(make),[])
def gardentents(at,w=5.,h=4.4,low=2.5):
    """white tents drawn up to a point, their edges hanging in curves between four steel posts: [x, y, z, turn]"""
    def make(S,g,fine):
        def one(m):
            n=12 if fine else 6; u=np.linspace(-1,1,n+1); X,Y=np.meshgrid(u,u,indexing='ij'); r=np.maximum(abs(X),abs(Y)); a=np.minimum(abs(X),abs(Y)); z=low+(h-low)*(1-r)**1.9+.38*(a**2)*r; sag=1-.10*(1-a**2)*r**6; P=np.stack([X*w/2*np.where(abs(X)>=abs(Y),sag,1),Y*w/2*np.where(abs(Y)>abs(X),sag,1),z],2); grid(m,P,I['canvas'],smooth=True,rnd=.7)
            [rod(m,(sx*w/2,sy*w/2,-.3),(sx*w/2,sy*w/2,low+.38),.05,'steel',6) for sx in(-1,1) for sy in(-1,1)]; rod(m,(0,0,h-.1),(0,0,h+.35),.035,'steel',5)
            box(m,(0,0,.72),(1.6,.8,.06),0,I['deckwood'],.5); [box(m,(0,s*.75,.42),(1.6,.34,.06),0,I['deckwood'],.4) for s in(-1,1)]; [box(m,(x,0,.3),(.10,1.5,.78),0,I['agedwood'],.5) for x in(-.6,.6)]
        lib(S,'tent',one); S.put('tent',[T((x,y,z),rz=np.radians(t)) for x,y,z,t in at])
    return (*both(make),[])
# ---------------------------------------------------------------- the French garden
def _bal(S,g,W,x0,x1,y,z,h=.92,fine=True,mat='granite',rows='x'):
    """balustrade along x at depth y: a rail on turned balusters between solid piers"""
    b=lambda c,s:box(g,c,s,0,I[mat],.5,T=W); L=x1-x0; n=max(1,int(round(L/2.9))); [b((x,y,z+h/2+.02),(.34,.34,h+.06)) for x in np.linspace(x0,x1,n+1)]; b(((x0+x1)/2,y,z+h-.05),(L,.27,.12)); b(((x0+x1)/2,y,z+.07),(L,.25,.14))
    if fine: lib(S,'baluster',lambda m:lathe(m,[(.045,0),(.095,.17),(.05,.44),(.075,.56)],7,I[mat])); S.put('baluster',[W@T((x,y,z+.14),s=(1,1,(h-.24)/.56)) for i in range(n) for x in np.arange(x0+i*L/n+.32,x0+(i+1)*L/n-.24,.27)])
    else: b(((x0+x1)/2,y,z+h/2),(L,.07,h-.2))
def frenchvilla(w=29.,d=11.3,mid=18.6,h1=4.5,h2=3.1,wall='granite'):
    """stone villa with two storeys in the middle and one in the wings, flat roofs behind balustrades, a recessed portico on square pillars and a terrace in front. The floor is at z=0"""
    def make(S,g,fine):
        b=lambda c,s,m=wall,r=.5:box(g,c,s,0,I[m],r); E=np.eye(4); rec=2.3; my=-d/2
        def window(W,z,ww=1.0,hh=1.75,shut=False):
            q=lambda c,s,m,r=.5:box(g,c,s,0,I[m],r,T=W); q((0,.10,z+hh/2),(ww,.05,hh),'pane',.4); [q((e*(ww/2+.10),-.02,z+hh/2),(.20,.14,hh+.1),'stone') for e in(-1,1)]; q((0,-.04,z+hh+.12),(ww+.56,.20,.24),'stone'); q((0,-.07,z-.09),(ww+.50,.26,.16),'stone')
            if fine: [q((x,.06,z+hh/2),(.06,.06,hh),'cleanwhite') for x in(-ww/2+.03,0,ww/2-.03)]; [q((0,.06,z+k),(ww,.06,.055),'cleanwhite') for k in(.03,hh*.36,hh*.68,hh-.03)]
            if shut: [q((e*(ww/2+.48),-.05,z+hh/2),(.50,.06,hh),'agedwood') for e in(-1,1)]
        for e in(-1,1):   # the wings
            x=e*(mid/2+w/2)/2; ww=(w-mid)/2; b((x,.5,h1/2-.6),(ww,d-1.,h1+1.2)); b((x,.5,h1+.10),(ww+.44,d-.56,.26),'stone'); b((x,.5,h1-.28),(ww+.14,d-.86,.14),'stone'); b((x,.5,h1+.26),(ww-.3,d-1.4,.1),'concrete'); window(T((x,my+1.-.02,0)),.95,1.05,1.9); W=T((0,0,0)); _bal(S,g,E,min(x-ww/2,x+ww/2)+.1,max(x-ww/2,x+ww/2)-.1,my+1.05,h1+.22,fine=fine)
            _bal(S,g,T((e*(w/2-.14),.5,0),rz=np.pi/2),-d/2+.7,d/2-.7,0,h1+.22,fine=fine); _bal(S,g,E,min(x-ww/2,x+ww/2)+.1,max(x-ww/2,x+ww/2)-.1,d/2-.15,h1+.22,fine=fine)
            [window(T((e*w/2,y,0),rz=e*np.pi/2),.95,1.0,1.9) for y in(-2.6,.5,3.6)]
        H2=h1+h2; b((0,rec/2,h1/2-.6),(mid,d-rec,h1+1.2)); b((0,0,h1+h2/2),(mid,d,h2)); b((0,0,h1+.02),(mid+.34,d+.34,.30),'stone'); b((0,0,h1-.24),(mid+.10,d+.10,.24),'stone'); b((0,0,H2+.12),(mid+.56,d+.56,.28),'stone'); b((0,0,H2-.16),(mid+.16,d+.16,.16),'stone'); b((0,0,H2+.28),(mid-.4,d-.4,.1),'concrete')
        _bal(S,g,E,-mid/2+.1,mid/2-.1,my+.1,H2+.26,fine=fine); _bal(S,g,E,-mid/2+.1,mid/2-.1,-my-.1,H2+.26,fine=fine); [_bal(S,g,T((e*(mid/2-.1),0,0),rz=np.pi/2),-d/2+.2,d/2-.2,0,H2+.26,fine=fine) for e in(-1,1)]
        X=[-7.0,-4.5,-2.0,2.0,4.5,7.0]; [window(T((x,my-.02,0)),h1+.72,1.0,1.65) for x in X]; [window(T((x,d/2+.02,0),rz=np.pi),z,1.0,1.7) for x in X for z in(.95,h1+.72)]
        b((0,my+rec/2,h1-.12),(mid-.3,rec,.1),'cleanwall')   # ceiling of the portico
        for x in(-9.0,-3.05,3.05,9.0): b((x,my+.34,h1/2-.35),(.58,.58,h1+.7)); b((x,my+.34,h1-.42),(.78,.78,.16),'stone'); b((x,my+.34,.14),(.76,.76,.30),'stone')
        for x0,x1 in((-8.5,-3.6),(-2.55,2.55),(3.6,8.5)):   # glazed doors at the back of the portico
            y=my+rec-.02; n=int(round((x1-x0)/.95)); k=(x1-x0)/n; b(((x0+x1)/2,y+.02,1.55),(x1-x0,.05,3.1),'pane',.4); [b((x0+i*k,y-.02,1.55),(.10,.08,3.1),'cleanwhite') for i in range(n+1)]; [b(((x0+x1)/2,y-.02,z),(x1-x0,.07,.09),'cleanwhite') for z in((.05,2.35,3.08) if not fine else (.05,.85,1.6,2.35,3.08))]
        t=6.2; b((0,my-t/2,-.45),(w-2.6,t,.9),'pavewash'); b((0,my-t/2,.02),(w-2.4,t+.2,.08),'whitewalk')   # the terrace
        _bal(S,g,E,-(w/2-1.4),w/2-1.4,my-t+.12,.06,fine=fine)
        for e in(-1,1):   # stairs down at both ends of the terrace
            for i in range(6): b((e*(w/2-1.3+.32*i+.16),my-t+1.5,-.08-.15*i-.5),(.34,2.4,1.),'stone')
    F,N=both(make); return F,N,[pt('balustrade',0,-d/2+.1,h1+h2+.9,(0,-1,0)),pt('portico',0,-d/2+.3,h1*.5,(0,-1,0))]
def birdcage(r=2.3,h=3.3,n=8):
    """round garden temple: white columns on a stepped floor carry a ring, and over it an open dome of iron bars"""
    def make(S,g,fine):
        k=24 if fine else 12; lathe(g,[(r+.75,-.3),(r+.75,.14),(r+.42,.14),(r+.42,.28),(0,.28)],k,I['stone']); lathe(g,[(r-.26,h+.02),(r+.26,h+.02),(r+.26,h+.30),(r+.40,h+.34),(r+.40,h+.46),(r-.26,h+.46),(r-.26,h+.02)],k,I['cleanwhite'])
        for a in np.arange(n)*2*np.pi/n+np.pi/n: c=(r*np.cos(a),r*np.sin(a)); m=M(); lathe(m,[(.27,.28),(.27,.42),(.20,.48),(.165,h-.26),(.25,h-.16),(.25,h+.02)],12 if fine else 7,I['cleanwhite']); g.merge(m,T((*c,0)))
        f=np.linspace(0,np.pi/2,8 if fine else 5); [tube(g,np.c_[np.cos(a)*np.cos(f)*(r+.1),np.sin(a)*np.cos(f)*(r+.1),h+.46+np.sin(f)*r*.82],.028,'blackmetal',4) for a in np.arange(12)*np.pi/6]
        for q in(.35,.80,1.18): a=np.linspace(0,2*np.pi,k+1); tube(g,np.c_[np.cos(a)*np.cos(q)*(r+.1),np.sin(a)*np.cos(q)*(r+.1),np.full(k+1,h+.46+np.sin(q)*r*.82)],.022,'blackmetal',4)
    F,N=both(make); return F,N,[pt('birdcage',0,0,h+.46+r*.8)]
def jetbasin(r=1.9):
    """low stone basin with eight sides and one jet of water"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(r+.34,-.2),(r+.34,.42),(r+.40,.44),(r+.40,.54),(r-.04,.54),(r-.04,.05)],8,I['granite'],smooth=False); a=np.arange(8)*np.pi/4; g.add(np.c_[np.cos(a)*r,np.sin(a)*r,np.full(8,.34)],[list(range(8))],None,I['water'],.5); m=M(); lathe(m,[(.03,.3),(.05,1.0),(.10,1.35),(.16,1.15),(.24,.7),(.34,.36)],8,I['spray']); S.g('clear-jet').merge(m); return S,None,[]
def gardensteps(w=9.,n=5,rise=.15,tread=.36,piers=True):
    """a flight of broad stone steps between low walls that end in piers with planters; the upper floor is at z=0, the steps go down toward the front"""
    S=H.Scene(); g=S.g('b'); [box(g,(0,-(i+.5)*tread,-rise*(i+1)-.35),(w,tread+.03,.70),0,I['granite'],.5) for i in range(n)]
    for e in(-1,1):
        L=n*tread+.5; box(g,(e*(w/2+.24),-L/2+.2,-n*rise/2+.05),(.42,L,n*rise+.55),0,I['granite'],.5)
        for y in(.2,-L+.25) if piers else (): box(g,(e*(w/2+.24),y,.10 if y>0 else -n*rise+.30),(.62,.62,1.3),0,I['granite'],.5); z=.75 if y>0 else -n*rise+.95; box(g,(e*(w/2+.24),y,z+.04),(.76,.76,.12),0,I['stone'],.5); m=M(); lathe(m,[(.14,0),(.12,.10),(.32,.38),(.38,.44),(.30,.44)],10,I['stone']); g.merge(m,T((e*(w/2+.24),y,z+.10)))
    return S,None,[]
# ---------------------------------------------------------------- the windmill among the tulips
def tulipmill(r0=3.9,r1=2.2,h=8.2,arm=6.3,spin=.52,wall='umber',cap='umber',sail='millblue'):
    """smock mill clad in dark boards: eight leaning sides, white windows, a boarded gallery on two sides, a boat-shaped cap and four lattice arms"""
    def make(S,g,fine):
        n=8; a=np.arange(n)/n*2*np.pi+np.pi/n; R=lambda z:np.interp(z,[0,1.2,h],[r0,r0*.90,r1]); Z=np.linspace(-.3,h,30 if fine else 12)
        for z0,z1 in zip(Z[:-1],Z[1:]): A,B=[np.c_[np.cos(a)*q,np.sin(a)*q,np.full(n,z)] for q,z in((R(z0)*1.012,z0),(R(z1),z1))]; g.add(np.r_[A,B],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],None,I[wall],.35)
        [rod(g,(np.cos(t)*R(z0),np.sin(t)*R(z0),z0),(np.cos(t)*R(z1),np.sin(t)*R(z1),z1),.07,wall,4) for t in a for z0,z1 in((-.3,1.2),(1.2,h))]
        m=M(); k=14 if fine else 8; f=np.linspace(0,1,6); t=np.linspace(0,2*np.pi,k+1); lathe(g,[(r1*1.02,h-.02),(r1*1.22,h+.06),(r1*1.22,h+.28),(r1*1.05,h+.30)],16,I[cap])
        C=np.array([np.c_[np.cos(t)*r1*1.05*(1-q**2.6)**.5*(.94+.06*q),np.sin(t)*r1*1.22*(1-q**3.4)**.5-.15*q,np.full(k+1,h+.30+q*2.5)] for q in f]); grid(g,C,I[cap],smooth=True,rnd=.5)
        ap=lambda z:R(z)*np.cos(np.pi/n); tilt=lambda z:np.arctan((R(z-.2)-R(z+.2))/.4*np.cos(np.pi/n))
        for i,z,w_,hh in((0,1.5,1.,1.35),(0,5.2,.85,1.1),(2,2.6,.9,1.2),(4,1.5,1.,1.35),(4,5.2,.85,1.1),(6,2.6,.9,1.2),(7,5.0,.8,1.1),(1,5.0,.8,1.1)):
            W=T(rz=i*np.pi/4)@T((0,-ap(z+hh/2)-.02,z+hh/2),rx=-tilt(z+hh/2)); q=lambda c,s,m_,r_=.5:box(g,c,s,0,I[m_],r_,T=W); q((0,.03,0),(w_,.05,hh),'pane',.35); [q((e*w_/2,-.02,0),(.13,.12,hh+.13),'cleanwhite') for e in(-1,1)]; [q((0,-.02,e*hh/2),(w_+.13,.12,.13),'cleanwhite') for e in(-1,1)]; q((0,-.01,0),(.06,.07,hh),'cleanwhite'); q((0,-.01,0),(w_,.07,.06),'cleanwhite')
        box(g,(0,-ap(1.1)-.08,1.0),(1.15,.16,2.3),0,I['blackmetal'],.4)
        for e in(-1,1):   # the galleries left and right
            W=T((e*(ap(4.6)+.55),0,4.5)); q=lambda c,s:box(g,c,s,0,I[cap],.45,T=W); q((0,0,0),(1.5,3.0,.12)); [q((e*.68,y,.5),(.08,.08,1.0)) for y in np.linspace(-1.45,1.45,8 if fine else 4)]; q((e*.68,0,1.02),(.09,3.0,.08)); [q((0,s*1.45,1.02),(1.4,.09,.08)) for s in(-1,1)]; [q((x,s*1.45,.5),(.08,.08,1.)) for s in(-1,1) for x in(-.3,.2)]; [beam(S,(e*(ap(4.6)-.1),y,3.5),(e*(ap(4.6)+1.1),y,4.45),.12,.12,cap) for y in(-1.2,1.2)]
        W0=T((0,-r1*1.22-.55,h+1.15),rx=-.09); m=M(); lathe(m,[(.15,-1.4),(.15,.15),(.34,.16),(.34,.62),(.0,.64)],8,I['blackmetal']); g.merge(m,W0@T(rx=np.pi/2))
        for k_ in range(4):
            W=W0@T((0,-.40,0))@T(ry=k_*np.pi/2+spin); q=lambda c,s,m_=sail:box(g,c,s,0,I[m_],.5,T=W); q((0,0,arm/2+.1),(.17,.14,arm+.2)); [q((x,.02,arm/2+.65),(.06,.05,arm-1.2)) for x in((.36,.72,1.10) if fine else (.55,1.10))]; [q((.55,.02,z),(1.16,.05,.055)) for z in np.arange(1.25,arm+.05,.36 if fine else .72)]
    F,N=both(make); return F,N,[pt('millsail',0,-r1*1.22-1.,h+1.15+arm*.7),pt('millcap',0,0,h+2.8)]
# ---------------------------------------------------------------- the bridge of containers
TILES=('tilebrick','tileorange','tilegold','tilelime','tilegreen','tileaqua','tileblue','tilemauve','creampaint','winepaint','jadepaint','tilesky')
JAMO=dict(g=[(.22,.66,.78,.80),(.64,.20,.78,.66)],n=[(.22,.20,.36,.80),(.36,.20,.80,.34)],d=[(.22,.66,.78,.80),(.22,.20,.36,.66),(.36,.20,.80,.34)],r=[(.22,.68,.78,.80),(.66,.50,.78,.68),(.22,.44,.78,.56),(.22,.20,.34,.44),(.34,.20,.80,.32)],m=[(.22,.68,.78,.80),(.22,.20,.34,.68),(.66,.20,.78,.68),(.34,.20,.66,.32)],b=[(.22,.20,.34,.82),(.66,.20,.78,.82),(.34,.44,.66,.55),(.34,.20,.66,.32)],s=[((.44,.82),(.56,.82),(.30,.20),(.16,.20)),((.46,.60),(.56,.66),(.84,.20),(.70,.20))],j=[(.22,.70,.78,.82),((.44,.70),(.56,.70),(.30,.20),(.16,.20)),((.46,.52),(.56,.58),(.84,.20),(.70,.20))],o=[((.50,.84),(.50,.70),(.35,.50),(.20,.50)),((.20,.50),(.35,.50),(.50,.30),(.50,.16)),((.50,.16),(.50,.30),(.65,.50),(.80,.50)),((.80,.50),(.65,.50),(.50,.70),(.50,.84))])
VOWEL=dict(a=[(.40,.08,.56,.92),(.56,.44,.86,.56)],eo=[(.52,.08,.68,.92),(.22,.44,.52,.56)],i=[(.46,.08,.62,.92)],ya=[(.40,.08,.56,.92),(.56,.58,.86,.69),(.56,.30,.86,.41)])
def dreambridge(l=175.,w=7.29,h=2.6,box_=2.5,deep=.5,low=6.9,at=(-62.5,-37.5,-12.5,12.5,37.5,62.5),ends=(1,1),seed=8):
    """footbridge of two rows of shipping containers on concrete piers, clad all over in coloured tiles of half a metre, most with a letter of the Korean alphabet; between the rows lies an open strip. The floor is at z=0, along x. at: places of the piers along x. ends: whether the near and the far end are open gates, a long bridge is made of several lengths"""
    def make(S,g,fine):
        r=np.random.default_rng(seed); k=.46 if fine else .92; P=np.array([.12,.10,.12,.13,.11,.12,.08,.06,.06,.04,.03,.03]); nx=int(round(l/k)); ink=('cleanwhite','navy','winepaint','tilegold','tilegreen','tileblue')
        def sheet(o,u,v,nu,nv,letters=True):
            """tiles over a plane from corner o along u and v; some with two strokes of a letter"""
            o,u,v=[np.array(q,float) for q in(o,u,v)]; n=np.cross(u,v); n/=np.linalg.norm(n); c=r.choice(len(TILES),size=(nu,nv),p=P/P.sum()); g.add([o-n*.012,o+u*nu-n*.012,o+u*nu+v*nv-n*.012,o+v*nv-n*.012],[[0,1,2,3]],None,I['creampaint'],.6)
            for t in range(len(TILES)):
                I_,J=np.nonzero(c==t)
                if not len(I_): continue
                A=o+u*I_[:,None]+v*J[:,None]; V=np.stack([A+u*.04+v*.04,A+u*.96+v*.04,A+u*.96+v*.96,A+u*.04+v*.96],1).reshape(-1,3); g.add(V,[[4*i,4*i+1,4*i+2,4*i+3] for i in range(len(I_))],None,I[TILES[t]],float(r.uniform(.3,.7)))
            if fine and letters:
                V=[[] for _ in ink]; pad=lambda s,x0,w_:[tuple((x0+x*w_,y) for x,y in(q if isinstance(q[0],tuple) else ((q[0],q[1]),(q[2],q[1]),(q[2],q[3]),(q[0],q[3])))) for q in s]
                for a,f,s_,w_,one in zip(*(lambda q:(o+u*q[0][:,None]+v*q[1][:,None]+n*.010,r.integers(len(ink),size=len(q[0])),r.integers(9,size=len(q[0])),r.integers(4,size=len(q[0])),r.random(len(q[0]))<.45))(np.nonzero(r.random((nu,nv))<.80))):
                    S_=pad(list(JAMO.values())[s_],0,1) if one else pad(list(JAMO.values())[s_],-.02,.66)+pad(list(VOWEL.values())[w_],.44,.52)
                    for q in S_: V[f]+=[a+u*x+v*y for x,y in q]
                for v_,m_ in zip(V,ink):
                    if v_: g.add(np.array(v_),[[4*i,4*i+1,4*i+2,4*i+3] for i in range(len(v_)//4)],None,I[m_],.5)
        nz=int(round((h+.4)/k)); z0=-.4; ny=int(round(box_/k)); kz,ky=(h+.4)/nz,box_/ny; kx=l/nx
        for e in(-1,1):
            yo,yi=e*w/2,e*(w/2-box_); sheet((-l/2,yo,z0) if e<0 else (l/2,yo,z0),(kx if e<0 else -kx,0,0),(0,0,kz),nx,nz); sheet((-l/2,min(yo,yi),h),(kx,0,0),(0,ky,0),nx,ny,False)
            sheet((l/2,yi,z0) if e<0 else (-l/2,yi,z0),(-kx if e<0 else kx,0,0),(0,0,kz),nx,nz)
            for s in(-1,1):
                if not ends[s>0]: continue
                x=s*l/2; [box(g,(x,y,h/2),(.16,.14,h),0,I['cleanwhite'],.5) for y in(yo-e*.07,yi+e*.07)]; box(g,(x,(yo+yi)/2,h-.07),(.16,box_,.14),0,I['cleanwhite'],.5); box(g,(x-s*3.,(yo+yi)/2,h/2),(.05,box_-.1,h),0,I['dark'],.3)
        box(g,(0,0,-.06),(l,w-.1,.12),0,I['deckwood'],.5); box(g,(0,0,-.4-deep/2),(l,w-.9,deep),0,I['concrete'],.45); box(g,(0,0,-.42),(l,w,.10),0,I['concrete'],.5)
        for x in at:
            g.add([(x+a*c,y,z) for z,a,y_ in((-.4-deep-1.5,.75,1.9),(-.4-deep-.55,.95,w/2-.3),(-.4-deep,.95,w/2-.3)) for c,y in((-1,-y_),(1,-y_),(1,y_),(-1,y_))],[[0,3,2,1],*[[4*k+i,4*k+(i+1)%4,4*k+4+(i+1)%4,4*k+4+i] for k in(0,1) for i in range(4)],[8,9,10,11]],None,I['concrete'],.5)
            box(g,(x,0,-.4-deep-1.5-low/2),(1.4,2.6,low),0,I['concrete'],.4)
    F,N=both(make); return F,N,[pt('lettertile',l/2-6,-w/2-.05,h*.6,(0,-1,0)),pt('container',l/2-14,-w/2+1.2,h+.05)] if ends[1] else []
# ---------------------------------------------------------------- hedges, arbours, tents and sheds round the lake
def clipped(lines,w=1.,h=1.6,mats=('sprig','azaleasprig'),seed=4):
    """clipped hedges along lines of [x, y, z of the ground]: square sections set end to end, each with leaves on its faces"""
    from works import along
    def make(S,g,fine):
        r=np.random.default_rng(seed)
        def one(m,mat):
            from sights import tuft
            box(m,(0,0,.48),(1.12,.80,.90),0,I['lawn'],.5); q=np.random.default_rng(seed+7)
            for _ in range(70 if fine else 26):
                k=q.integers(6); a,b=q.uniform(-.5,.5,2); c=(a*1.1,b*.84,.95) if k<3 else (a*1.1,(.43 if k%2 else -.43),.48+b*.92); tuft(m,c,.15 if fine else .23,mat,q)
        for m in mats: lib(S,'clip'+m,lambda b,m=m:one(b,m))
        for l in lines:
            l=np.array(l,float); k=r.random()
            for q,d in along(l,1.08): k=r.random() if r.random()<.22 else k; S.put('clip'+mats[int(k>.68) if len(mats)>1 else 0],[T((*q[:3],),rz=np.arctan2(d[1],d[0])+(np.pi if r.random()<.5 else 0),s=(1.,w/.84,h*r.uniform(.94,1.05)))])
    return (*both(make),[])
def vinering(r=19.,w=3.4,h=2.7,n=36,blooms='bloomp'):
    """round arbour: two rings of steel posts joined by arches, roses grown over the top"""
    from sights import tuft
    def make(S,g,fine):
        q=np.random.default_rng(5); k=96 if fine else 48; t=np.linspace(0,2*np.pi,k+1); 
        for e in(-1,1): tube(g,np.c_[np.cos(t)*(r+e*w/2),np.sin(t)*(r+e*w/2),np.full(k+1,h)],.05,'cleanwhite',5 if fine else 4)
        for a in np.arange(n)*2*np.pi/n: f=np.linspace(0,np.pi,9 if fine else 5); d=np.array([np.cos(a),np.sin(a)]); tube(g,np.c_[[*(d*(r+np.cos(b)*w/2) for b in f)],h+np.sin(f)*.85],.04,'cleanwhite',4); [rod(g,(*(d*(r+e*w/2)),-.2),(*(d*(r+e*w/2)),h),.05,'cleanwhite',5) for e in(-1,1)]
        for _ in range(5200 if fine else 1500): a=q.uniform(0,2*np.pi); b=q.uniform(-.1,np.pi+.1); c=np.array([np.cos(a)*(r+np.cos(b)*w/2),np.sin(a)*(r+np.cos(b)*w/2),h+np.sin(b)*.92+q.normal()*.08-(q.exponential(.5) if abs(np.cos(b))>.8 else 0)]); tuft(g,c,.20 if fine else .36,blooms if q.random()<.34 else 'leaf2',q)
    return (*both(make),[])
def whitepod(l=28.,w=12.,h=6.4):
    """stage shell of white cloth drawn over arched ribs, open toward the front"""
    def make(S,g,fine):
        n=22 if fine else 12; k=9 if fine else 5; u=np.linspace(-1,1,n+1); v=np.linspace(.0,np.pi*.80,k+1); P=np.array([[(x*l/2,w*.52*np.cos(b)*(1-abs(x)**2.4)**.5+.6,max(h*np.sin(b)*(1-abs(x)**2.6)**.5,-.1)) for b in v] for x in u]); grid(g,P,I['canvas'],smooth=True,rnd=.7); grid(g,P*[.992,.98,.985],I['canvas'],smooth=True,rnd=.3,flip=True)
        for x in u[1:-1:2]: tube(g,np.array([(x*l/2,w*.51*np.cos(b)*(1-abs(x)**2.4)**.5+.6,h*.975*np.sin(b)*(1-abs(x)**2.6)**.5) for b in v]),.07,'steel',5)
        g.add([(-l*.42,-w*.36,.35),(l*.42,-w*.36,.35),(l*.36,w*.44,.35),(-l*.36,w*.44,.35)],[[0,1,2,3]],None,I['deckwood'],.5); box(g,(0,-w*.36,.1),(l*.84,.12,.6),0,I['agedwood'],.5)
    return (*both(make),[])
def arcroof(line,w=5.,h=5.2):
    """long white roof that follows a curve, bent over like a barrel, on steel posts"""
    def make(S,g,fine):
        p,s=smooth(line,1.5 if fine else 4.); d,n=sideways(p); f=np.linspace(-1,1,9 if fine else 5); L=s[-1]; taper=np.clip(np.minimum(s,L-s)/10.,.45,1)[:,None]
        P=np.stack([p[:,:3]+n*q*w/2*taper+np.array([0,0,1.])*(h-1.1*q*q) for q in f],1); grid(g,P,I['canvas'],smooth=True,rnd=.7); grid(g,P-[0,0,.14],I['canvas'],smooth=True,rnd=.35,flip=True)
        for t in np.arange(5,L-3,8.):
            c=np.array([np.interp(t,s,p[:,j]) for j in range(3)]); v=np.array([np.interp(t,s,n[:,j]) for j in range(3)]); [rod(g,tuple(c+v*e*w*.34-[0,0,.3]),tuple(c+v*e*w*.34+[0,0,h-.55]),.09,'steel',7) for e in(-1,1)]; rod(g,tuple(c-v*w*.34+[0,0,h-.6]),tuple(c+v*w*.34+[0,0,h-.6]),.06,'steel',5)
    return (*both(make),[])
def solarrows(rows,h=4.2,tilt=.06):
    """long roofs of solar panels over parked cars: [x0, y0, x1, y1, z of the ground, width]"""
    def make(S,g,fine):
        for x0,y0,x1,y1,z,w in rows:
            p,q=np.array([x0,y0,z],float),np.array([x1,y1,z],float); L=np.linalg.norm(q-p); u=(q-p)/L; W=frame((p+q)/2,u,np.array([-u[1],u[0],0]),(0,0,1))@T((0,0,h))@T(rx=tilt); B=lambda c,s,m,r_=.5:box(g,c,s,0,I[m],r_,T=W)
            B((0,0,0),(L,w,.10),'solarblue',.5); B((0,0,-.16),(L,w*.97,.10),'sheetgrey',.4); [B((-L/2+i*L/int(L/2.1),0,.06),(.07 if fine else .11,w,.03),'sheetgrey',.6) for i in range(0,int(L/2.1)+1,1 if fine else 2)]; [B((0,-w/2+j*w/int(w/2.1),.06),(L,.07 if fine else .11,.03),'sheetgrey',.6) for j in range(0,int(w/2.1)+1,1 if fine else 2)]
            n=int(L/8); [(rod(g,tuple((W@[x,y,-.2,1])[:3]),tuple((W@[x,y,-.2,1])[:3]-[0,0,h]),.14,'sheetgrey',6)) for x in np.linspace(-L/2+1.5,L/2-1.5,n+1) for y in(-w*.28,w*.28)]
    return (*both(make),[])
def shrubbed(beds,size=1.25,seed=9,box_=0.):
    """planted beds: [outline, height of the ground, height of the plants, leaf or flower material, second material, its share]. Low bushes stand close together on dark soil inside a stone edge, or with box_ inside a clipped hedge of that height; flowers grow among leaves"""
    from shapely.geometry import Polygon,Point
    from shapely import contains_xy
    def make(S,g,fine):
        r=np.random.default_rng(seed)
        def one(m,mat):
            from sights import tuft
            q=np.random.default_rng(seed+3); n=46 if fine else 17
            for i in range(n): a=q.uniform(0,2*np.pi); f=q.uniform(0,1)**.6; c=(np.cos(a)*.52*(1-f*.45),np.sin(a)*.52*(1-f*.45),.12+.80*f); tuft(m,c,.155 if fine else .27,mat if mat[:5]!='bloom' or q.random()<.84 else 'leaf2',q)
        if box_:
            def edge_(m):
                from sights import tuft
                box(m,(0,0,.46),(1.04,.80,.92),0,I['hedgegreen'],.5); q=np.random.default_rng(seed+5)
                for _ in range(26 if fine else 8): a,b=q.uniform(-.5,.5,2); k=q.integers(4); tuft(m,(a,b*.8,.94) if k<2 else (a,(.41 if k%2 else -.41),.46+b*.9),.13 if fine else .22,'boxsprig',q)
            lib(S,'boxedge',edge_)
        for o,z,h,a,b,share in beds:
            o=np.array(o,float); o=o if area(o)>0 else o[::-1]; n=len(o); t,_=tri(o); g.add(np.c_[o,np.full(n,z+.06)],[[int(i) for i in(f if np.cross(o[f[1]]-o[f[0]],o[f[2]]-o[f[0]])>0 else f[::-1])] for f in t],None,I['duff'],.4); P=Polygon(o).buffer(0)
            for i in range(n):
                p,q=o[i],o[(i+1)%n]; L=np.linalg.norm(q-p)
                if L<.1: continue
                if box_: d_=(q-p)/L; n_=max(1,int(round(L/.9))); S.put('boxedge',[T((*(p+d_*L*(k+.5)/n_+np.array([-d_[1],d_[0]])*.25),z),rz=np.arctan2(d_[1],d_[0]),s=(L/n_,.50,box_*r.uniform(.96,1.04))) for k in range(n_)]); continue
                box(g,((p[0]+q[0])/2,(p[1]+q[1])/2,z+.02),(L+.04,.12,.28),0,I['stone'],.5,T=T((0,0,0))@T(((p[0]+q[0])/2,(p[1]+q[1])/2,0),rz=np.arctan2(*(q-p)[::-1]))@T((-(p[0]+q[0])/2,-(p[1]+q[1])/2,0)))
            for m_ in(a,b): lib(S,'bush'+m_,lambda b_,m_=m_:one(b_,m_))
            x0,y0,x1,y1=P.bounds; X,Y=np.meshgrid(np.arange(x0+.5,x1,size),np.arange(y0+.5,y1,size)); X=X.ravel()+r.uniform(-.28,.28,X.size); Y=Y.ravel()+r.uniform(-.28,.28,Y.size); k=contains_xy(P.buffer(-.45-.35*(box_>0)),X,Y); w=np.sin(X*.7+o[0,0])+np.sin(Y*.6+o[0,1]); mix=(w>np.quantile(w[k],1-share)) if k.any() else k
            for x,y,c in zip(X[k],Y[k],mix[k]): S.put('bush'+(b if c else a),[T((x,y,z),rz=r.random()*6.28,s=(size*.98,size*.98,h*r.uniform(.8,1.2)))])
    return (*both(make),[])
def topiary(blocks,z=0.,seed=6):
    """hedges clipped to shapes seen from above: [outline, colour 'gold' 'red' 'green', height]. Close-cut tops and sides with twigs standing a little out of them"""
    from shapely.geometry import Polygon
    from shapely import contains_xy
    from sights import tuft
    LEAF=dict(gold='goldsprig',red='redsprig',green='hedgesprig'); SOLID=dict(gold='hedgegold',red='hedgered',green='hedgegreen')
    def make(S,g,fine):
        r=np.random.default_rng(seed)
        def leaf(m,c,s,mat,q,out):
            n=q.normal(size=3)*.42+out; n/=np.linalg.norm(n); u=np.cross(n,q.normal(size=3)); u*=s/np.linalg.norm(u); w=np.cross(n,u); c=np.array(c,float); m.add([c-u-w,c+u-w,c+u+w,c-u+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],q.random())
        def top(m,mat):
            q=np.random.default_rng(seed+1)
            for _ in range(30 if fine else 12): leaf(m,(*q.uniform(-.5,.5,2),q.uniform(.0,.06)),.11 if fine else .17,mat,q,(0,0,1.))
        def side(m,mat):
            q=np.random.default_rng(seed+2)
            for _ in range(34 if fine else 12): leaf(m,(q.uniform(-.5,.5),q.uniform(-.06,.01),q.uniform(.05,1.02)),.11 if fine else .17,mat,q,(0,-.85,.45))
        for o,c,h in blocks:
            o=np.array(o,float); o=o if area(o)>0 else o[::-1]; P=Polygon(o).buffer(0); q=P.buffer(-.10); q=np.array((q if q.geom_type=='Polygon' and not q.is_empty else P).simplify(.02).exterior.coords)[:-1]; q=q if area(q)>0 else q[::-1]; n=len(q)
            t,_=tri(q); g.add(np.c_[q,np.full(n,z+h)],[[int(i) for i in(f if np.cross(q[f[1]]-q[f[0]],q[f[2]]-q[f[0]])>0 else f[::-1])] for f in t],None,I[SOLID[c]],.5)
            for i in range(n): a,b=q[i],q[(i+1)%n]; g.add([(*a,z-.1),(*b,z-.1),(*b,z+h),(*a,z+h)],[[0,1,2,3]],None,I[SOLID[c]],.35)
            lib(S,'ttop'+c,lambda m,c=c:top(m,LEAF[c])); lib(S,'tside'+c,lambda m,c=c:side(m,LEAF[c])); k_=.5 if c=='gold' else .95
            x0,y0,x1,y1=P.bounds; X,Y=np.meshgrid(np.arange(x0+k_*.3,x1,k_),np.arange(y0+k_*.3,y1,k_)); k=contains_xy(P.buffer(-.34*k_),X,Y); S.put('ttop'+c,[T((x+r.normal()*.06,y+r.normal()*.06,z+h-.02),rz=r.random()*6.28,s=(k_/.95,k_/.95,1)) for x,y in zip(X[k],Y[k])])
            for i in range(n):
                a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); m_=max(1,int(round(L/1.)))
                if L>.2: S.put('tside'+c,[T((*(a+(b-a)*(k+.5)/m_),z),rz=np.arctan2(*(b-a)[::-1]),s=(L/m_,1,h)) for k in range(m_)])
    return (*both(make),[pt('topiary',*np.mean(blocks[0][0],0),z+blocks[0][2])])
def postring(r=9.5,n=16,h=2.7,d=.24,a0=0.,a1=360.):
    """round timber posts of uneven height standing in a ring among the roses"""
    def make(S,g,fine):
        q=np.random.default_rng(4)
        for a in np.radians(np.linspace(a0,a1,n,endpoint=a1-a0<359)): c=np.array([np.cos(a)*r,np.sin(a)*r]); rod(g,(*c,-.3),(*(c+q.normal(size=2)*.03),h*q.uniform(.86,1.08)),d/2,'agedwood',9 if fine else 6)
    return (*both(make),[])
def rosearch(l=7.,w=3.6,h=3.,blooms='bloomr'):
    """walk-through arbour of steel hoops with climbing roses all over it, along y"""
    from sights import tuft
    def make(S,g,fine):
        q=np.random.default_rng(3); f=np.linspace(0,np.pi,13 if fine else 7)
        for y in np.linspace(-l/2,l/2,6): tube(g,np.c_[np.cos(f)*w/2,np.full(len(f),y),np.sin(f)*h],.035,'cleanwhite',5)
        for _ in range(1500 if fine else 420): a=q.uniform(.02,np.pi-.02); k=1+q.normal()*.045; tuft(g,(np.cos(a)*w/2*k,q.uniform(-l/2,l/2),np.sin(a)*h*k),.16 if fine else .28,blooms if q.random()<.55 else 'leaf2',q)
    return (*both(make),[])
def redwoodrow(at):
    """dawn redwoodrow planted along a walk: [x, y, z of the ground, height]"""
    from fishpond import redwood
    def make(S,g,fine):
        q=np.random.default_rng(12)
        for v in range(2): S.lib[f'redwood{v}']=('works',redwood(not fine,v+2,(.09,.13)[v],11.))
        for x,y,z,h in at: k=h/11; s=k*q.uniform(.94,1.08); S.put(f'redwood{q.integers(2)}',[T((x,y,z),rz=q.uniform(0,6.28),s=(s,s,k))])
    return (*both(make),[])
def boatdock(n=9,step=6.2,low=0.):
    """floating pier with covered pedal boats moored along both sides, along x; z=0 is the water"""
    def make(S,g,fine):
        L=n*step; box(g,(0,0,.22),(L+4,2.2,.34),0,I['deckwood'],.5)
        def boat(m):
            box(m,(0,0,.20),(2.1,4.3,.42),.12 if fine else 0,I['cleanwhite'],.5); box(m,(0,.2,.55),(1.6,2.0,.34),0,I['skypaint'],.5)
            for a in(-1,1):
                for b in(-1,1): rod(m,(a*.85,b*1.3+.1,.3),(a*.85,b*1.3+.1,2.0),.03,'steel',4)
            box(m,(0,.1,2.05),(2.2,3.4,.12),0,I['cleanwhite'],.7)
        lib(S,'boat',boat); r=np.random.default_rng(2)
        for i in range(n*2):
            for e in(-1,1):
                if r.random()<.9: S.put('boat',[T((-L/2+step/4+i*step/2,e*3.5,0),rz=(0 if e>0 else np.pi)+r.normal()*.04)])
    return (*both(make),[])
MAKE=dict(wavebridge=wavebridge,rubbleshore=rubbleshore,standing=standing,lowwalls=lowwalls,ropes=ropes,slabs=slabs,roofshades=roofshades,gardentents=gardentents,frenchvilla=frenchvilla,birdcage=birdcage,jetbasin=jetbasin,gardensteps=gardensteps,tulipmill=tulipmill,dreambridge=dreambridge,clipped=clipped,vinering=vinering,whitepod=whitepod,arcroof=arcroof,solarrows=solarrows,shrubbed=shrubbed,topiary=topiary,postring=postring,rosearch=rosearch,redwoodrow=redwoodrow,boatdock=boatdock)
