"""Upo, an old shallow lake in an arm of a river: the water with its carpet of floating plants, banks of reed and sedge, king willows that lean over the water, the earthen dyke, the lookout on the hill, flat boats, the bird hide and the roped path.
The shore lines were read by eye off open satellite pictures, sizes were judged on photographs.
x east, y north, z up, metres; the water lies at zero. Makers return (far, near, parts)."""
import numpy as np, hanok as H, shapely
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from kit import *
from parts import I
from works import pt
from sights import rod
from lakegarden import both,lib,_stone,tube
from reedbay import even,ragged,mesh2,rings,dots,drape,waves,cards,scatter,strip,course
from twinriver import puffs,reach,girths,limbs,tubes,blades,fan
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9); geoms=lambda P:[p for p in getattr(P,'geoms',[P]) if p.geom_type=='Polygon']; A_=lambda q:np.asarray(q,float)
# ------------------------------------------------------------------ the water
def weedlake(waters,land=(),z=0.,cell=52.,under=9.,label=None):
    """waters: [outline, 0 in the open lake, 1 in a sheltered arm or -1 in a stream, height below the lake], land: outlines of banks and islets that stand in them. The distance from the shore goes along with every point, for the plants gather there. The sheet runs on `under` the ground for some metres, so that the shore lies where the ground comes up through it"""
    S=H.Scene(); g=S.g('pond'); L=unary_union([Polygon(q).buffer(0) for q in land]) if len(land) else Polygon()
    for i,(q,arm,*dz) in enumerate(waters):
        W=Polygon(q).buffer(0).difference(L)
        for j,p in enumerate(geoms(Polygon(q).buffer(under).buffer(0))):
            if p.area<30: continue
            w=W.intersection(p); c=cell if p.area>60000 else 24.; R0=[even(r,12.) for r in rings(p)]; R1=[even(r,9.) for v in geoms(w) for r in rings(v) if len(r)>3]+[even(r,16.) for r in rings(w.buffer(-9.)) if len(r)>3]; V,t=mesh2(p,dots(p,c,31+i*7+j,15.),R0+R1); P=shapely.points(V); d=np.where(shapely.distance(w,P)<.01,shapely.distance(w.boundary,P),0.); drape(g,V,t,np.full(len(V),z-sum(dz)),'weedwater',np.c_[np.clip(d,0,120),np.full(len(V),float(arm))])
    return S,None,[pt('weedwater',*label)] if label else []
# ------------------------------------------------------------------ reed, sedge and grass
def fringe(S,p,z,h,every,seed,names=('leafreed0','leafreed1'),out=.9):
    """upright clumps along the rim of a bed"""
    r=np.random.default_rng(seed); X={n:[] for n in names}
    for l in rings(p):
        q=even(l,every); q=q+r.normal(size=q.shape)*.45*every/2.; c=shapely.contains_xy(p.buffer(out),*q.T)
        for (x,y),k in zip(q,c):
            if k and max(abs(x),abs(y))<1097: X[names[int(r.integers(len(names)))]].append(T((x,y,z-.12),rz=np.pi/12*r.integers(24),s=(1,1,h*(.74+.08*r.integers(6)))))
    for n,x in X.items(): x and S.put(n,x)
def sedges(beds,seed=5,every=5.,cell=15.,dense=(),label=None):
    """marsh seen as one growth: low sedge with stands of tall reed in it. beds: [outlines, the first of them outside and the others holes, height of the ground, height of the sedge, height of the reed, outlines of the stands]. Close by, clumps stand up along the rims and in the stands, and all over in the circles of `dense`, where people walk"""
    def make(S,g,fine):
        cards('leafreed0',S,4 if fine else 2,1.9,2.3,31); cards('leafreed1',S,4 if fine else 2,1.9,2.15,32); cards('leafreedr',S,3 if fine else 2,5.2,2.2,33,True); g=S.g('reeds'); near=[]
        if fine: [blades(S,f'sedge{v}',16,.85,.24,.026,60+v,fall=.60) for v in range(3)]
        for i,(R_,z,h0,h1,tall) in enumerate(beds):
            P=Polygon(R_[0],R_[1:]).buffer(0); U=unary_union([Polygon(q).buffer(0) for q in tall]) if len(tall) else Polygon()
            for j,p in enumerate(ragged(P,seed+i*11,6.,1.3)):
                if p.area<40: continue
                U_=U.intersection(p.buffer(-1.6)); R0=[even(q,5.) for q in rings(p)]; lines=R0+[even(q,6.) for q in rings(p.buffer(-1.3).simplify(.1)) if len(q)>3]+[even(q,6.) for w in(0.,-1.5) for q in rings(U_.buffer(w).simplify(.1)) if len(q)>3]
                V,t=mesh2(p,dots(p,cell,seed+i+j,3.),lines); pts=shapely.points(V); e=shapely.distance(p.boundary,pts); a=np.where(shapely.contains(U_,pts),np.clip(shapely.distance(U_.boundary,pts)/1.5,0,1),0.) if not U_.is_empty else np.zeros(len(V)); h=(h0+(h1-h0)*a)*(1+waves(V[:,0],V[:,1],seed+3,(38,15,80),(.14,.10,.12))); top=h*np.clip(.42+e/1.3*.58,.42,1.); drape(g,V,t,z+top,'marshgrass',np.c_[np.clip(e,0,120),a])
                for q in R0:
                    q=np.r_[q,q[:1]]; d=np.gradient(q,axis=0); n=np.c_[d[:,1],-d[:,0]]/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; n*=-1 if shapely.contains_xy(p,*(q+n*.4).T).mean()>.5 else 1; k=cKDTree(V[:,:2]).query(q)[1]; zt=z+top[k]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; W=np.stack([np.c_[q+n*.30,np.full(len(q),z-1.1)],np.c_[q+n*.55,z+(zt-z)*.45],np.c_[q+n*.08,zt],np.c_[q+n*.22,zt+.46]]); u=np.stack([np.c_[L%90,np.full(len(q),v)] for v in(2.,2.5,3.,3.6)]); flip=bool(np.cross(np.r_[d[0],0],[0,0,1.])@np.r_[n[0],0]<0)
                    for m in range(len(q)-1): w=u[:,m:m+2].copy(); w[:,1,0]=w[:,0,0]+L[m+1]-L[m]; grid(g,W[:,m:m+2],I['marshgrass'],w,smooth=True,rnd=.5,flip=not flip)
                fringe(S,p,z,h1/2.15*.72,every if fine else every*2.6,seed+i*5+j)
                if not U_.is_empty: [fringe(S,w,z,h1/2.15*.96,every*.8 if fine else every*3.,seed+i*5+j+50) for w in geoms(U_)]
                if fine:
                    if not U_.is_empty: x,y,r=scatter(U_,22.,seed+i+j); S.put('leafreedr',[T((a_,b_,z-.1),rz=np.pi/12*r.integers(24),s=(1,1,h1/2.15*r.uniform(.92,1.22))) for a_,b_ in zip(x,y)]) if len(x) else None
                    D=unary_union([Point(q[:2]).buffer(q[2]) for q in dense]).intersection(p) if len(dense) else Polygon()
                    if not D.is_empty: x,y,r=scatter(D,1.1,seed+i+j+70); v=r.integers(0,3,len(x)); [S.put(f'sedge{w}',[T((a_,b_,z+h0*.30),rz=r.uniform(0,6.28),s=(1.2,1.2,r.uniform(.8,1.5))) for a_,b_ in zip(x[v==w],y[v==w])]) for w in range(3) if (v==w).any()]
                    x,y,r=scatter(p.difference(p.buffer(-7.)),11.,seed+i+j+9); v=r.integers(0,3,len(x)); [S.put(f'sedge{w}',[T((a_,b_,z+h0*.35),rz=r.uniform(0,6.28),s=(1.1,1.1,r.uniform(.8,1.3))) for a_,b_ in zip(x[v==w],y[v==w])]) for w in range(3) if (v==w).any()]
    return (*both(make),[pt(*l) for l in label] if label else [])
# ------------------------------------------------------------------ king willows
def _tuft(m,c,n,k,r,sort=3):
    """a card of leaves about a point"""
    u=unit(np.cross(n,r.normal(size=3))); w=np.cross(n,u)*k*.5; u=u*k*.5; a=2.*sort; m.add([c-u-w,c+u-w,c+u+w,c-u+w],[[0,1,2,3]],[[(a,0),(a+1,0),(a+1,1),(a,1)]],I['zelkleaf'],float(r.uniform(.05,.95)))
def _grow(A,gap,each,r,step,kill):
    N=[];P=[];own=[]
    for s in A['stems']: k=len(N); [(N.append(A_(q[:3])),P.append(-1 if i==0 else k+i-1),own.append(q[3])) for i,q in enumerate(s)]
    N,P=reach(N,P,puffs(A['lobes'],gap,each,r),step,kill); return N,P,girths(N,P,own)
def willows(at,seed=4,label=None):
    """round willows of the marsh, whose boughs come down to the grass: [x, y, z, height, width]. Three forms, each one mesh"""
    def make(S,g,fine):
        for v in range(3):
            A=dict(stems=_limbs(6+v%2,10.4,7.,np.random.default_rng(seed+v+40),v,3,.24,.95)[0],lobes=fan(7.,10.4,.30,.45,6,(.05*(v-1),.04),seed+5+v,low=-.04,high=.90)['lobes']); r=np.random.default_rng(seed+v); m=M(); N,P,R=_grow(A,1.35 if fine else 2.0,10 if fine else 5,r,.50 if fine else .9,.62 if fine else 1.15); limbs(m,N,P,R,'bogwood',.022 if fine else .06,False); kids=np.bincount(P[P>=0],minlength=len(N)); c0=A_([0,0,2.6])
            for i in range(len(N)):
                if P[i]<0 or R[i]>.06 or (kids[i] and i%2): continue
                for _ in range(4 if fine else 2): o=unit(N[i]-c0); k=r.uniform(.50,.78) if fine else r.uniform(1.15,1.75); c=N[i]+r.normal(size=3)*(.36 if fine else .55)*A_([1,1,.7])+o*.10; c[2]=max(c[2],k*.34); _tuft(m,c,unit(o*.6+r.normal(size=3)*.5+[0,0,.5]),k,r,5)
            S.lib[f'kwillow{v}']=('m',m)
        r=np.random.default_rng(seed); X=[[] for _ in range(3)]
        for x,y,z,h,w in at: X[int(r.integers(3))].append(T((x,y,z-.1),rz=r.uniform(0,6.28),s=(w/10.4,w/10.4,h/7.)))
        for v in range(3): X[v] and S.put(f'kwillow{v}',X[v])
    return (*both(make),[pt('kingwillow',*label)] if label else [])
def _limbs(n,w,h,r,v=0,lows=3,stout=.30,wave=.34):
    """courses of limbs that part at the ground: every `lows`th one leaves nearly level, dips and turns up again, the others climb. Gives the limbs and a puff of leaves at the end of each"""
    st=[]; lobes=[]
    for i in range(n):
        a=2*np.pi*i/n+r.uniform(-.25,.25)+v; low=i%lows==0; L=w/2*(r.uniform(.78,.98) if low else r.uniform(.34,.66)); top=h*(r.uniform(.24,.40) if low else r.uniform(.70,.93)); R_=stout*(1. if low else .83)*r.uniform(.8,1.15); u=A_([np.cos(a),np.sin(a)]); p=A_([-u[1],u[0]]); b=r.normal()*.9; t=A_([0,.06,.18,.34,.52,.72,.88,1.]); rad=.28+L*t**(.85 if low else 1.15); z=-.5+(top+.5)*(t**1.9 if low else t**.72); z=z+(np.sin(t*np.pi)*-.25 if low else 0); q=np.c_[u*rad[:,None]+p*(np.sin(t*4.2+i)*wave*t*3*w/18+b*t**2)[:,None],z]; st.append([(*c,max(R_*(1-t_)**.75,.035)) for c,t_ in zip(q,t)])
        e=q[-2]; lobes.append((*e[:2],e[2]+.25,r.uniform(2.5,3.3),r.uniform(2.5,3.3),r.uniform(1.1,1.7)))
        if not low: lobes.append((*(q[4,:2]*1.25),q[4,2]+.7,2.2,2.2,1.2))
    return st,lobes
def _oldframe(v):
    w,h=((18.,9.6),(15.,10.5))[v]; st,lobes=_limbs((8,7)[v],w,h,np.random.default_rng(60+v),v); lobes.append((0,0,h*.84,w*.22,w*.22,h*.15)); return dict(stems=st,lobes=lobes)
def oldwillows(at,seed=8,label=None):
    """the great willows by the stream: [x, y, z, turn, size, form 0 or 1]. The limbs stay bare near the water and the leaves sit on the last twigs"""
    def make(S,g,fine):
        for v in range(2):
            r=np.random.default_rng(seed+v); m=M(); N,P,R=_grow(_oldframe(v),1.10 if fine else 1.8,12 if fine else 7,r,.34 if fine else .7,.44 if fine else .9); limbs(m,N,P,R,'bogwood',.012 if fine else .04,fine); kids=np.bincount(P[P>=0],minlength=len(N)); c0=A_([0,0,4.])
            for i in range(len(N)):
                if P[i]<0 or R[i]>.035 or (kids[i] and (i%2 if fine else i%3)) or (N[i,2]<2.2 and i%4): continue
                d0=unit(N[i]-N[P[i]]); o=unit(N[i]-c0)
                if fine:
                    for _ in range(5): k=r.uniform(.40,.66); _tuft(m,N[i]+r.normal(size=3)*[.24,.24,.18]+d0*.14+o*.08,unit(o*.35+r.normal(size=3)*.6+[0,0,.45]),k,r,5)
                else:
                    for _ in range(2): k=r.uniform(.8,1.25); c=N[i]+r.normal(size=3)*.4*A_([1,1,.7]); _tuft(m,c,unit(o*.4+r.normal(size=3)*.5+[0,0,.6]),k,r,5)
            for i in range(7): a=r.uniform(0,6.28); q=A_([np.cos(a),np.sin(a)]); tubes(m,np.array([[*q*.2,.35],[*q*.75,.05],[*q*1.5,-.35]]),A_([.20,.13,.06]),6 if fine else 4,'bogwood')
            S.lib[f'oldwillow{v}']=('m',m)
        for v in range(2): X=[T((x,y,z),rz=np.radians(a),s=k) for x,y,z,a,k,f in at if f==v]; X and S.put(f'oldwillow{v}',X)
    return (*both(make),[pt('kingwillow',*label)] if label else [])
def mudbanks(at,seed=3):
    """low banks of dark mud and roots that stay above the water, with straw on them: [x, y, length, width, height, turn]"""
    def make(S,g,fine):
        cards('leafreed0',S,4 if fine else 2,1.9,2.3,31); fine and [blades(S,f'sedge{v}',16,.85,.24,.026,60+v,fall=.60) for v in range(3)]
        for i,(x,y,l,w,h,a) in enumerate(at):
            r=np.random.default_rng(seed+i); K=T((x,y,0),rz=np.radians(a)); nu,nv=(int(l*(3 if fine else 1))+4,13 if fine else 7); u=np.linspace(-1,1,nu); v=np.linspace(-1,1,nv); U,V=np.meshgrid(u,v,indexing='ij'); X=U*l/2; e=np.sqrt(np.clip(1-abs(U)**3.2,0,1)); Y=V*w/2*e*(1+.16*waves(X,X*0,seed+i,(5,2.3),(.6,.4)))+waves(X,X*0,seed+i+9,(11,),(.6,))*w*.12; Z=-.5+(h+.5)*np.clip(1-abs(V)**3.4,0,1)*np.clip(e*1.25,0,1)*(1+.30*waves(X*1.0,Y*1.6,seed+i+3,(3.1,1.2,.55),(.5,.35,.3))); m=M(); grid(m,np.stack([X,Y,Z],-1),I['duff'],uv=np.stack([X,Y*1.3],-1),smooth=True); g.merge(m,K)
            n=int(l*w*(.55 if fine else .12)); q=np.c_[r.uniform(-.82,.82,n),r.uniform(-.5,.5,n)]; P=[(K@A_([a_*l/2,b_*w/2*np.sqrt(1-abs(a_)**3.2),h*.72,1.]))[:3] for a_,b_ in q]
            if fine: [S.put(f'sedge{j}',[T(tuple(c),rz=r.uniform(0,6.28),s=(1,1,r.uniform(.6,1.1))) for c in P[j::4]]) for j in range(3) if len(P[j::4])]
            t=P[3::9] if fine else P[::3]; len(t) and S.put('leafreed0',[T(tuple(c-[0,0,.1]),rz=np.pi/12*r.integers(24),s=(.8,.8,r.uniform(.30,.50))) for c in t])
    return (*both(make),[])
# ------------------------------------------------------------------ the lookout on the hill
def hilldeck(w=9.2,d=4.2,bow=1.9,h=1.25):
    """a tiled terrace above the pines: a bowed front towards the lake, a brick kerb and a rail of five dark boards between square posts. Front -y"""
    t=np.linspace(-1,1,13); front=np.c_[t*w/2,-d/2-bow*(1-t**2)]; ring=np.r_[front,[[w/2,d/2],[-w/2,d/2]]]
    def make(S,g,fine):
        g.add(np.c_[ring,np.full(len(ring),h)],[list(range(len(ring)))],[ring.tolist()],I['greypaver'],.5)
        q=np.r_[ring,ring[:1]]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
        for a,b,l in zip(q[:-1],q[1:],L): W=np.hypot(*(b-a)); g.add([(*a,-1.4),(*b,-1.4),(*b,h),(*a,h)],[[0,1,2,3]],[[(l,0),(l+W,0),(l+W,h+1.4),(l,h+1.4)]],I['pierstone'],.5)
        def kerb(p): 
            for a,b in zip(p[:-1],p[1:]): c=(a+b)/2; box(g,(0,0,0),(np.hypot(*(b-a))+.03,.20,.16),0,I['burntbrick'],.5,T=T((*c,h+.08),rz=np.arctan2(*(b-a)[::-1])))
        rails=[np.r_[[[-w/2,d/2]],front,[[w/2,d/2]]],A_([[-w/2,d/2],[-1.0,d/2]]),A_([[1.0,d/2],[w/2,d/2]])]
        for p in rails:
            kerb(p); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(1,int(round(s[-1]/1.75))); u=np.linspace(0,s[-1],n+1); Q=np.c_[np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])]
            for a in Q: box(g,(*a,h+.66),(.15,.15,1.34),0,I['brownrail'],.35)
            v=np.linspace(0,s[-1],n*(3 if fine else 1)+1); C=np.c_[np.interp(v,s,p[:,0]),np.interp(v,s,p[:,1])]
            for a,b in zip(C[:-1],C[1:]):
                for k in range(5): box(g,(0,0,0),(np.hypot(*(b-a))+.02,.045,.125),0,I['brownrail'],.25+.1*k,T=T((*(a+b)/2,h+.30+.215*k),rz=np.arctan2(*(b-a)[::-1])))
        for i in range(7): box(g,(0,d/2+.17+.30*i,h-.09-.178*i-.6),(1.9,.31,1.2),0,I['pierstone'],.5)   # steps down to the path
    return (*both(make),[pt('marshlookout',0,-d/2-bow,h+.9)])
# ------------------------------------------------------------------ boats, hide, stones, rails
def punts(at,seed=3,label=None):
    """flat boats of planks with square ends, pushed with a pole: [x, y, z, turn of the bow, length]"""
    def make(S,g,fine):
        def one(m,lie):
            n=9; u=np.linspace(-1,1,n); w=.56*(1-.30*np.abs(u)**2.2); b=w*.80; z0=.02+.20*np.abs(u)**2.6; z1=.34+.14*np.abs(u)**2.4; X=u*.5; G=lambda y,z:np.c_[X,y,z]
            for s in(1,-1): grid(m,np.stack([G(s*b,z0),G(s*w,z1)]),I['palewood' if lie else 'agedgrey'],smooth=False,rnd=.4,flip=s>0); grid(m,np.stack([G(s*(b-.03),z0+.03),G(s*(w-.04),z1)]),I['agedwood'],smooth=False,rnd=.3,flip=s<0); grid(m,np.stack([G(s*(w-.05),z1+.005),G(s*(w+.02),z1+.005)]),I['palewood'],smooth=False,rnd=.6,flip=s<0)
            k=5
            for i in range(k): e=(i+.5)/k*2-1; grid(m,np.stack([G(b*(e-.95/k),z0+.045),G(b*(e+.95/k),z0+.045)]),I['palewood'],smooth=False,rnd=.25+.12*i,flip=True)
            grid(m,np.stack([G(-b,z0-.01),G(b,z0-.01)]),I['agedwood'],smooth=False)
            for s in(1,-1): i=0 if s<0 else n-1; m.add([(X[i],-b[i],z0[i]),(X[i],b[i],z0[i]),(X[i],w[i],z1[i]),(X[i],-w[i],z1[i])],[[0,1,2,3] if s>0 else [3,2,1,0]],None,I['palewood'],.5); q=.42*s; wi=np.interp(q,X,w); zi=np.interp(q,X,z1); box(m,(q,0,zi-.02),(.13,wi*1.9,.035),0,I['palewood'],.6)
            for q in(-.18,.16): wi=np.interp(q,X,w); box(m,(q,0,.27),(.05,wi*1.86,.035),0,I['agedwood'],.5)
        lib(S,'punt_',lambda m:one(m,True)); S.put('punt_',[T((x,y,z),rz=np.radians(a),s=(l,1.25,1.15)) for x,y,z,a,l in at])
        if fine: lib(S,'puntpole',lambda m:rod(m,(0,0,0),(1,0,0),.022,'bamboopole',5)); S.put('puntpole',[T((x-l*.3*np.cos(np.radians(a)),y-l*.3*np.sin(np.radians(a)),z+.50),rz=np.radians(a+4),s=(l*.72,1,1)) for x,y,z,a,l in at[::2]])
    return (*both(make),[pt('puntboat',*label)] if label else [])
def birdhide(w=3.0,z=1.15,gang=6.4,foot=.0):
    """a hut of weathered boards on posts from which birds are watched, under a six-sided roof, with a railed gangway behind. Front -y looks over the water"""
    def make(S,g,fine):
        a=np.arange(6)*np.pi/3+np.pi/6; c=np.c_[np.cos(a),np.sin(a)]*w/2/np.cos(np.pi/6)
        for p in c: box(g,(*p,(z+.72)/2),(.16,.16,z+3.84),0,I['agedwood'],.4)
        g.add(np.c_[c,np.full(6,z)],[list(range(6))],[c.tolist()],I['deckwood'],.5); g.add(np.c_[c,np.full(6,z-.16)],[list(range(6))[::-1]],[c.tolist()],I['agedwood'],.3)
        for i in range(6):
            p,q=c[i],c[(i+1)%6]; n=(p+q)/2
            if n[1]>w*.42: continue   # the way in
            L=np.hypot(*(q-p)); K=lambda h:T((*n,h),rz=np.arctan2(*(q-p)[::-1]))
            for k in range(6): box(g,(0,0,0),(L,.035,.155),0,I['agedwood'],.25+.08*k,T=K(z+.10+.17*k))
            box(g,(0,0,0),(L,.05,.10),0,I['deckwood'],.6,T=K(z+1.10)); [box(g,(0,0,0),(L,.035,.15),0,I['agedwood'],.3+.1*k,T=K(z+1.72+.16*k)) for k in range(4)]
        e=w/2/np.cos(np.pi/6)+.66; up=1.30; E=np.c_[np.cos(a),np.sin(a)]*e; zt=z+2.32
        for i in range(6):
            p,q=E[i],E[(i+1)%6]; L=np.hypot(*(q-p)); s=np.hypot(e*np.cos(np.pi/6),up); g.add([(*p,zt),(*q,zt),(0,0,zt+up)],[[0,1,2]],[[(0,0),(L,0),(L/2,s)]],I['umberboard'],.3+.08*i); g.add([(*q,zt-.02),(*p,zt-.02),(0,0,zt+up-.2)],[[0,1,2]],None,I['umber'],.3); box(g,(0,0,0),(L+.05,.05,.16),0,I['umber'],.5,T=T((*(p+q)/2,zt-.03),rz=np.arctan2(*(q-p)[::-1])))
        rod(g,(0,0,zt+up-.1),(0,0,zt+up+.42),.07,'umber',6)
        y0=w/2; y1=y0+gang; s=(foot-z)/gang; A=np.arctan2(foot-z,gang); K=T((0,(y0+y1)/2,(z+foot)/2),rx=A); l=np.hypot(gang,foot-z)
        if fine: [box(g,(0,-l/2+(i+.5)*.15,0),(1.5,.14,.04),0,I['deckwood'],.25+.5*((i*7)%5)/5,T=K) for i in range(int(l/.15))]
        else: box(g,(0,0,0),(1.5,l,.05),0,I['deckwood'],.5,T=K)
        for x in(-.78,.78):
            box(g,(x,0,-.10),(.07,l,.18),0,I['agedwood'],.4,T=K); [box(g,(x,0,u),(.06,l,.07),0,I['agedwood'],.5,T=K) for u in(.98,.66,.34)]
            for i in range(5): y=y0+gang*i/4; zz=z+s*(y-y0); box(g,(x,y,zz+.30),(.11,.11,1.7),0,I['agedwood'],.4)
    return (*both(make),[pt('marshhide',0,-w/2,z+1.5)])
def crossing(a,b,z=.0,step=.78,seed=5,width=1.1,label=None):
    """two rows of rough boulders through the stream to step over"""
    def make(S,g,fine):
        r=np.random.default_rng(seed); [lib(S,f'stepstone{k}',lambda m,k=k:_stone(m,np.random.default_rng(90+k),'karst',14 if fine else 9,8 if fine else 5,pow_=9)) for k in range(4)]; p,q=A_(a),A_(b); L=np.hypot(*(q-p)); d=(q-p)/L; n=A_([-d[1],d[0]])
        for i in range(int(L/step)+1):
            for s in(-1,1): c=p+d*(i*step+r.normal()*.08)+n*(s*width*.36+r.normal()*.10); S.put(f'stepstone{r.integers(4)}',[T((*c,z+.06),rz=r.uniform(-.5,.5)+np.arctan2(*d[::-1])+np.pi/2,rx=r.normal()*.07,s=(r.uniform(.78,1.15),r.uniform(.58,.80),r.uniform(.60,.82)))])
    return (*both(make),[pt('stepstones',*label)] if label else [])
def whiteropes(rows,h=1.05,every=1.35,benches=()):
    """round dark posts along the path with two white ropes drawn tight through them: rows of [x, y, z]; benches: [x, y, z, turn]"""
    def make(S,g,fine):
        nm='ropestake'; lib(S,nm,lambda m:lathe(m,[(.075,-.35),(.075,h-.02),(.06,h),(0,h)],8 if fine else 5,I['brownrail'])); X=[]
        for l in rows:
            l=A_(l); s=np.r_[0,np.cumsum(np.hypot(*np.diff(l[:,:2],axis=0).T))]; n=max(1,int(round(s[-1]/every))); u=np.linspace(0,s[-1],n+1); P=np.stack([np.interp(u,s,l[:,c]) for c in range(3)],1); X+=[T(tuple(p)) for p in P]
            for k in(h-.22,h-.62):
                C=P+[0,0,k]; C=C if fine else C[np.unique(np.r_[np.arange(0,len(C),3),len(C)-1])]; len(C)>1 and tubes(g,C,np.full(len(C),.016 if fine else .024),4 if fine else 3,'edgewhite')
        S.put(nm,X)
        if len(benches):
            def b_(m): [box(m,(0,-.17+.115*i,.44),(1.5,.10,.04),0,I['umberboard'],.3+.1*i) for i in range(4)]; [box(m,(x,0,.22),(.05,.42,.05),0,I['blackmetal'],.3,T=T((0,0,.0))) for x in(-.55,.55)]; [rod(m,(x,-.18*s,.02),(x,.18*s,.42),.022,'blackmetal',4) for x in(-.55,.55) for s in(1,-1)]
            lib(S,'pathbench_',b_); S.put('pathbench_',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in benches])
    return (*both(make),[])
def lakestone(text='우포늪',h=2.05,w=1.75,pad=0.,mat='scoria'):
    """a brown boulder set on end with the name of the lake down its face, a low stone on either side. pad: width of the gravelled ground before it. Front -y"""
    import seomun as sm
    def make(S,g,fine):
        if pad: a=np.linspace(0,2*np.pi,41)[:-1]; q=np.c_[np.cos(a)*pad*.9,np.sin(a)*pad*.36-pad*.30]*(1+.06*np.sin(a*5+1)+.04*np.sin(a*9))[:,None]; g.add(np.c_[q,np.full(40,.07)],[list(range(40))],[q.tolist()],I['gravel'],.5)
        r=np.random.default_rng(12); m=M(); nu,nv=(40,22) if fine else (16,10); a=np.linspace(0,2*np.pi,nu+1); f=np.linspace(0,1,nv); ph=r.uniform(0,6,6); V=[]
        for v in f:
            half=w/2*np.interp(v,[0,.12,.5,.74,.88,.96,1.],[.92,1.,.97,.80,.56,.30,.02]); dp=.44*np.interp(v,[0,.3,.8,1.],[1.1,1.,.62,.03]); cs,sn=np.cos(a),np.sin(a); R=(abs(cs)**2.8+abs(sn)**2.8)**(-1/2.8); wb=1+.05*np.sin(v*6+ph[0]+a*2)+.035*np.sin(v*13+ph[1]-3*a)+.02*np.sin(v*23+5*a+ph[2]); wb=wb+(r.normal(size=nu+1)*.011 if fine else 0); wb[-1]=wb[0]; flat=np.where(sn<-.3,.90,1.); V.append(np.c_[cs*R*half*wb+.10*(v-.5)*(v>.5),sn*R*dp*wb*flat,np.full(nu+1,-.25+v*(h+.25))+.05*np.sin(a*3+ph[3])*v*(1-v)*2])
        grid(m,np.array(V),I[mat],smooth=True,rnd=.45,flip=True); g.merge(m)
        if fine:
            for i,c in enumerate(text): z=h*.60-.47*i; sm.word(g,T((0,0,0)),c,.06,z,.37,'edgewhite',t=.075,deep=.035,y=-.44*np.interp((z+.2)/h,[0,.3,.8,1.],[1.1,1.,.62,.03])*.96)
        if fine: # grass left at the foot of the stones
            blades(S,'stonegrass',14,.34,.16,.014,77,fall=.55); q=np.random.default_rng(78); S.put('stonegrass',[T((float(x),float(y+q.normal()*.10),0),rz=q.uniform(0,6.28),s=(1,1,q.uniform(.6,1.3))) for x,y in [(x_,-.52-.10*np.cos(x_*2)) for x_ in np.r_[np.linspace(-2.9,-.95,13),np.linspace(.95,2.5,10)]]+[(x_,.72) for x_ in np.linspace(-3.,2.6,26)]])
        for x,y,l,d,k,v in((-1.95,.05,1.75,.95,.62,3),(1.75,.10,1.25,.80,.62,4)): q=M(); _stone(q,np.random.default_rng(v),'karst',18 if fine else 10,9 if fine else 6,pow_=7); g.merge(q,T((x,y,k*.36),rz=.1*v,s=(l,d,k*1.25)))
    return (*both(make),[pt('marshstone',0,-.5,h*.55)])
def dyke(line,top=5.7,foot=(.2,.9),crown=5.2,slope=(2.3,2.0),road=3.4):
    """earthen dyke between the lake and the fields: grass on its sides, a pale track on top. The lake lies to the right of the line"""
    S=H.Scene(); g=S.g('b'); C,N,L=course(line,11.); C=C.copy(); C[:,2]=top; h=crown/2; strip(g,C,N,road/2,-road/2,.03,.03,'grovepath',flip=True)
    for s,f,k in((1,foot[1],slope[1]),(-1,foot[0],slope[0])):
        w=(top-f)*k; o=A_([road/2,h,h+w*.30,h+w*.68,h+w])*s; v=A_([.03,-.05,(f-top)*.34,(f-top)*.74,f-top]); W=waves(C[:,0],C[:,1],9,(31,13),(.35,.2)); P=np.stack([np.c_[C[:,:2]+N*(a+W*min(1,i)*.5)[:,None],C[:,2]+b] for i,(a,b) in enumerate(zip(o,v))],1); grid(g,P,I['lawn'],uv=np.stack([np.repeat(np.linspace(0,L,len(C))[:,None] if np.ndim(L)==0 else np.zeros((len(C),1)),5,1),np.repeat(abs(o)[None],len(C),0)],2),smooth=True,flip=s>0)
    i=len(C)//2; return S,None,[pt('lakedyke',*C[i,:2],top+.4)]
def waterbirds(at,seed=6):
    """geese resting and white ibises or egrets wading: [x, y, z, turn, kind 0 goose, 1 white wader]"""
    S=H.Scene()
    def body(m,mat,l,w,h,z): t=np.linspace(-np.pi/2,np.pi/2,7); q=M(); lathe(q,[(np.cos(a)**.8*w,np.sin(a)*l) for a in t],8,I[mat]); m.merge(q,frame((0,0,z),(0,h,0),(0,0,1.),(1.,0,0)))
    def goose(m): body(m,'agedgrey',.32,.13,1.,.10); tube(m,A_([[.22,0,.14],[.33,0,.26],[.36,0,.38]]),.035,'umber',5); box(m,(.40,0,.39),(.13,.06,.06),0,I['umber'],.3); box(m,(-.33,0,.14),(.16,.10,.05),0,I['cleanwhite'],.5)
    def wader(m): body(m,'cleanwhite',.27,.11,1.,.46); tube(m,A_([[.18,0,.50],[.30,0,.62],[.28,0,.76],[.34,0,.84]]),.028,'cleanwhite',5); tube(m,A_([[.35,0,.84],[.47,0,.82],[.54,0,.74]]),.011,'blackmetal',4); [rod(m,(.02,s*.05,.38),(.05,s*.05,-.05),.010,'postred',3) for s in(-1,1)]
    lib(S,'goose_',goose); lib(S,'wader_',wader)
    for k,n in enumerate(('goose_','wader_')): X=[T((x,y,z),rz=np.radians(a)) for x,y,z,a,j in at if j==k]; X and S.put(n,X)
    return H.Scene(),S,[]
def ecohall(w=30.5,h=9.3,pond=()):
    """ecology hall at the foot of the hill: a front of grey panels with an orange box, brown louvres, a pierced metal screen and a wall of glass, a taller plain wing on the right, and a boarded bridge to the door. pond: outline of the small pool before it. Origin at the middle of the front, front -y. Sizes of the parts are read off one photograph"""
    import seomun as sm; sm._V.setdefault('ㅢ',(1,[[(-1.5,.06),(-.06,.06)],[(.55,1),(.55,0)]]))
    def make(S,g,fine):
        W_=T((0,0,0)); bx_=lambda c,s_,mat,r=.5:box(g,c,s_,0,I[mat],r)
        bx_((0,11.4,h/2-.6),(w,22.8,h+1.2),'greyrender'); bx_((w/2+11.7,2.7,5.-.6),(23.4,40.4,11.2),'greybrick')
        x0,x1,y0,y1=w/2-1.1,w/2+24.5,-18.6,24.; xm=(x0+x1)/2; zr=10.0   # the wing under a low pitched roof with deep eaves
        for s_ in(-1,1): xe=x0 if s_<0 else x1; q=[(xe,y0,zr),(xm,y0,zr+2.9),(xm,y1,zr+2.9),(xe,y1,zr)]; g.add(q,[[0,1,2,3] if s_>0 else [3,2,1,0]],[[(0,0),(0,13),(42,13),(42,0)]],I['slate'],.4); g.add([(a,b,c-.25) for a,b,c in q],[[3,2,1,0] if s_>0 else [0,1,2,3]],None,I['umber'],.3); bx_((xe,(y0+y1)/2,zr-.13),(.12,y1-y0,.30),'umber')
        for y in(y0+1.1,y1-1.): g.add([(x0+1.1,y,zr-.1),(x1-1.1,y,zr-.1),(xm,y,zr+2.75)],[[0,1,2]],None,I['greybrick'],.5)
        def glass(a,b,z0,z1,n,m,y=-.06):
            g.add([(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1)],[[0,1,2,3]],[[(0,0),(n,0),(n,m),(0,m)]],I['coatedglass'],.4)
            for i in range(n+1): bx_((a+(b-a)*i/n,y-.05,(z0+z1)/2),(.07,.10,z1-z0),'edgewhite')
            for j in range(m+1): bx_(((a+b)/2,y-.05,z0+(z1-z0)*j/m),(b-a+.07,.10,.07),'edgewhite')
        glass(6.5,14.9,.7,7.9,6,6); bx_((10.7,-.14,8.65),(8.6,.28,1.3),'brownpanel')
        g.add([(6.5,-.13,4.2),(14.9,-.13,4.2),(14.9,-.13,5.35),(6.5,-.13,5.35)],[[0,1,2,3]],None,I['aquaglass'],.5)
        bx_((4.0,-.30,5.6),(4.2,.30,6.9),'sheetgrey')
        if fine:
            for i in range(14): bx_((1.95+.3*i,-.47,5.6),(.05,.03,6.9),'greyrender',.3)
            for j in range(23): bx_((4.0,-.47,2.3+.3*j),(4.2,.03,.05),'greyrender',.3)
        glass(-7.3,-.6,5.0,8.3,5,2)
        for j in range(12 if fine else 6): bx_((-3.95,-.34,4.9+(.34 if fine else .68)*j),(7.1,.12,.16 if fine else .34),'brownrail',.3+.04*(j%4))
        for x in(-7.3,-3.95,-.6): bx_((x,-.24,6.9),(.12,.12,4.4),'brownrail')
        bx_((-11.5,-.55,6.35),(6.8,1.1,3.9),'redwood'); [bx_((-13.9+1.6*i,-1.11,6.5),(.34,.04,2.3),'glass',.2) for i in range(4)]
        if fine: [bx_((-14.9+1.7*i,-1.105,6.35),(.03,.02,3.9),'umber',.3) for i in range(1,4)]
        glass(-14.4,-8.6,.9,3.9,5,2); glass(-7.4,-.2,.1,3.55,6,1,-1.9); bx_((-3.8,-1.0,1.8),(7.2,1.8,3.5),'greyrender'); bx_((-3.9,-1.55,4.25),(9.4,2.7,1.15),'postgreen')
        if fine: sm.word(g,W_,'우포늪 생태관',-10.6,8.38,.62,'navy',t=.15,deep=.08,y=-.98); sm.word(g,W_,'사람과 자연이 함께하는 생명의 터',-3.9,3.98,.48,'cleanwhite',t=.14,deep=.05,y=-2.91)
        def rail(p,q,n,z=0.,hh=1.05,lines=3):
            p,q=A_(p),A_(q); L=np.hypot(*(q-p)); K=np.arctan2(*(q-p)[::-1])
            for i in range(n+1): box(g,(*(p+(q-p)*i/n),z+hh/2),(.13,.13,hh+.05),0,I['brownrail'],.4)
            for k in range(lines): box(g,(0,0,0),(L,.06,.12),0,I['brownrail'],.5,T=T((*(p+q)/2,z+hh-.08-k*.36),rz=K))
        rail((-w/2,-.2),(w/2,-.2),22,h,1.0,3); rail((-w/2,-.2),(-w/2,22.),14,h,1.0,3)
        bx_((-9.3,-2.9,.05),(12.2,4.6,.16),'deckwood'); bx_((-9.3,-5.15,-.45),(12.2,.08,.9),'brownrail'); rail((-15.3,-5.2),(-3.9,-5.2),7); rail((-15.3,-5.2),(-15.3,-.8),3)
        for i in range(4): bx_((-1.2,-5.0-.32*i,-.03-.17*i),(5.0,.34,.15),'deckwood')
        if len(pond):
            q=even(pond,1.5); g.add([(x,y,-.33) for x,y in q]+[(x*.72+q[:,0].mean()*.28,y*.72+q[:,1].mean()*.28,-.33) for x,y in q],[[i,(i+1)%len(q),len(q)+(i+1)%len(q),len(q)+i] for i in range(len(q))]+[[len(q)+i for i in range(len(q))]],[[(0,1),(0,1),(3,1),(3,1)]]*len(q)+[[(3,1)]*len(q)],I['weedwater'],.5); r=np.random.default_rng(9)
            for k in range(3): lib(S,f'poolstone{k}',lambda m,k=k:_stone(m,np.random.default_rng(60+k),'limestone',10 if fine else 6,6 if fine else 4,pow_=6))
            for i in range(0,len(q),2):
                if q[i,1]>-13 or q[i,0]>-2: S.put(f'poolstone{r.integers(3)}',[T((q[i,0],q[i,1],-.30),rz=r.uniform(0,6.28),s=(r.uniform(.5,1.1),r.uniform(.4,.8),r.uniform(.35,.6)))])
        bx_((2.3,-12.6,-.30),(2.3,13.0,.14),'deckwood'); [rail((x,-19.0),(x,-6.3),7,-.25) for x in(1.1,3.5)]
    return (*both(make),[pt('ecohall',-4,-1.5,6.)])
MAKE=dict(weedlake=weedlake,sedges=sedges,kingwillows=willows,oldwillows=oldwillows,mudbanks=mudbanks,hilldeck=hilldeck,punts=punts,birdhide=birdhide,stonecrossing=crossing,whiteropes=whiteropes,lakestone=lakestone,lakedyke=dyke,waterbirds=waterbirds,ecohall=ecohall)
