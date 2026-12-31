"""Halls of many storeys under glazed tiles, and the stone terraces, double stair and low modern wings they stand on.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import copy,numpy as np, hanok as H, parts as P_
from kit import *
from parts import I
from masonry import poly,quad,bump,wall,hole,ring,shape
from rampart import lay,beds,cell
from prison import letters
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4)
UPRIGHT=lambda p,q:frame((*np.asarray(p,float)[:2],0),(*(d:=(np.asarray(q,float)-np.asarray(p,float))[:2]/np.linalg.norm((np.asarray(q,float)-np.asarray(p,float))[:2])),0),(-d[1],d[0],0),(0,0,1))
length=lambda p,q:float(np.linalg.norm(np.asarray(q,float)[:2]-np.asarray(p,float)[:2]))
# ---------------------------------------------------------------- halls of many storeys
GLAZE=dict(tile='tilet',tilec='tilect',roofpat='roofpatt',ridgetile='tilet',clay='tilet')
def glazed(S,key='glaze',swap=GLAZE):
    """the same scene with other materials; shared parts are copied under a name of their own"""
    t=np.arange(len(P_.MATS))
    for a,b in swap.items(): t[I[a]]=I[b]
    for q in S.m.values(): q.mat=[int(t[i]) for i in q.mat]
    for n in [n for n in S.lib if S.lib[n][0]=='m' and set(S.lib[n][1].mat)&{I[a] for a in swap}]:
        q=copy.copy(S.lib[n][1]); q.mat=[int(t[i]) for i in q.mat]; del S.lib[n]; S.lib[f'{n}~{key}']=('m',q)
        if n in S.inst: S.inst[f'{n}~{key}']=S.inst.pop(n)
    return S
def lattice(S,w,h,kind='grid',mat='white'):
    """white window, its foot at z=0: a close grid or upright bars in a frame, before a dark room"""
    n=f'{kind}{w:.2f}x{h:.2f}{mat}'
    if n in S.lib: return n
    m=M(); f=.075; poly(m,E4,[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)],.045,'dark'); st=lambda a,b,c,d,y=.0:quad(m,E4,(a,y,c),(b,y,c),(b,y,d),(a,y,d),mat)
    for a,b,c,d in((-w/2,w/2,0,f),(-w/2,w/2,h-f,h),(-w/2,-w/2+f,f,h-f),(w/2-f,w/2,f,h-f)): bump(m,E4,a,b,c,d,.05,mat,.03)
    k=max(2,int(round((w-2*f)/(.135 if kind=='grid' else .11)))); [st(x-.030,x+.030,f,h-f) for x in np.linspace(-w/2+f,w/2-f,k+1)[1:-1]]
    if kind=='grid': k=max(2,int(round((h-2*f)/.115))); [st(-w/2+f,w/2-f,z-.034,z+.034,-.012) for z in np.linspace(f,h-f,k+1)[1:-1]]
    S.lib[n]=('win',m); return n
def storeys(L,E,**k):
    """tiers of a hall of many storeys: L from the ground up, E the height of every eave; the columns are as long as the eaves ask"""
    T_=[]; z=0.
    for i,(l,e) in enumerate(zip(L,E)):
        q={**dict(steps=1,squat=.65,pitch=.27,drop=.5,podium=False,base=0,col=2.),**k,**{a:b for a,b in l.items() if a!='wall'}}; n=L[i+1] if i<len(L)-1 else None
        q.update(front='O'*q['nx'],back='O'*q['nx'],side='O'*q['ny'],roof=q.get('roof','pal') if n is None else 'moim'); h=H.Hall(**q); inner=(n['d']/2+.3,n['w']/2+.3) if n else None
        h.col=2.+e-H.tier(h,z,n is not None,inner).ye; t=H.tier(h,z,n is not None,inner); t.up,t.lower0=i>0,i==0; t.wall=l.get('wall','grid'); T_.append(t)
        if n: A,B=H.dims(t,0)[2:]; z=float(H.surf(t,A,B,0,inner[0]))-.25
    return T_
def infill(S,t,lite,door=True):
    """what stands between the columns of a storey: red boards round a white lattice, slatted openings, or plain plaster"""
    g=S.g('infill'); z0,z1=t.z0,t.zc0; up=t.up; foot=z0+(.36 if up else .0)
    for k in range(4):
        cu,co=H.dims(t,k)[:2]; W=H.rz(t,k)@T((0,-co,0)); quad(g,W,(cu[0],.05,z0),(cu[-1],.05,z0),(cu[-1],.05,z1),(cu[0],.05,z1),'plaster' if t.wall=='plain' else 'red')
        if t.wall=='plain': bump(g,W,cu[0],cu[-1],foot,foot+.12,.03,'red',.05); continue
        for i,(a,b) in enumerate(zip(cu[:-1],cu[1:])):
            b_=b-a-2*t.cr; w=round(b_*(.80 if t.wall=='grid' else .92),2); c=(a+b)/2; mid=door and not up and k==0 and i==(len(cu)-1)//2; s=foot+(.05 if up else .10 if mid else .32); h=round(z1-.05-s,2)
            if w<.35 or h<.18: continue
            if lite: quad(g,W,(c-w/2,.03,s),(c+w/2,.03,s),(c+w/2,.03,s+h),(c-w/2,.03,s+h),'paper' if t.wall=='grid' else 'plaster'); continue
            if mid: [S.put(lattice(S,round(w/2-.03,2),h),[W@T((c+q*w/4,0,s))]) for q in(-1,1)]; bump(g,W,c-.05,c+.05,s,s+h,.06,'white',.03)
            else: S.put(lattice(S,w,h,t.wall),[W@T((c,0,s))])
            if not up: bump(g,W,a+t.cr*.8,b-t.cr*.8,s-.14,s,.06,'reddk',.05)
def spire(g,z,h=4.4,wires=(),lite=False):
    """iron finial over a pagoda roof: bowl, rings growing smaller, a lightning rod, four stays to the hips"""
    box(g,(0,0,z+.10),(1.0,1.0,.42),0,I['tilet']); lathe(g,[(.62,z+.3),(.66,z+.42),(.40,z+.62),(.26,z+.72)]+[(r,z+.80+(h*.62-.5)*i/6+e) for i in range(7) for r,e in((.09,0),(.27-.022*i,.05),(.27-.022*i,.11),(.09,.17))]+[(.07,z+h*.80),(.13,z+h*.85),(.02,z+h*.94),(.015,z+h*1.12)],6 if lite else 10,I['blackmetal'])
    if not lite:
        from sights import rod
        for p in wires: a=np.array([0,0,z+h*.80]); n=8; Q=[a+(np.asarray(p)-a)*s-[0,0,.9*s*(1-s)] for s in np.linspace(0,1,n)]; [rod(g,u,v,.012,'blackmetal',3) for u,v in zip(Q[:-1],Q[1:])]
def highhall(levels,eaves,top,tip=0.,swap=True,**k):
    """timber hall of several storeys. levels: hall fields of every storey from the ground up plus wall ('grid', 'slat' or 'plain'); eaves: heights of the eaves; top: height of the roof's crown; tip: height of an iron finial"""
    t=storeys(levels,eaves,**k)[-1]; A,B=H.dims(t,0)[2:]; d=float(B); p=max(.2,(top-t.ye-.016*d*d)/d); levels=[*levels[:-1],{**levels[-1],'pitch':p}]; T_=storeys(levels,eaves,**k); N=H.Scene(); F=H.Scene()
    for t in T_:
        H.tiles(N,t); H.eaves(N,t); H.ridges(N,t); H.frame_of(N,t,H.letters(t.h)); infill(N,t,False); box(N.g('inner'),(0,0,t.zb-.05),(t.h.w-.2,t.h.d-.2,.08),0,I['dark'])
        f=H.far(t.h,1); [F.g(n).merge(m,T((0,0,t.z0))) for n,m in f.m.items() if m.v]; infill(F,t,True)
    H.libs(N); t=T_[-1]
    if tip:
        z=float(H.surf(t,*H.dims(t,0)[2:],0,0)); A=H.dims(t,0)[2]; W=[(sx*(A-.9),sy*(A-.9),t.ye+t.L+.55) for sx in(-1,1) for sy in(-1,1)]; spire(N.g('spire'),z,tip,W); spire(F.g('spire'),z,tip,(),True)
    P=[(a,np.array(p)+[0,0,q.z0],m) for q,names in((T_[0],('gongpo','changbang','gidung')),(T_[-1],('sumaksae','chunyeomaru','hapgak'))) for a,p,m in H.parts(q.h) if a in names]
    if tip: P.append(pt('sangnyun',0,-.4,z+tip*.45))
    return (glazed(F),glazed(N),P) if swap else (F,N,P)
# ---------------------------------------------------------------- carved stone
def _band(m,P,w,p,mat):
    """raised rib along the path P [(x, z)], half width w and standing out p at every point"""
    P=np.asarray(P,float); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; n=np.c_[-d[:,1],d[:,0]]; w=np.broadcast_to(w,len(P))[:,None]; p=np.broadcast_to(p,len(P)); o=lambda q,y:np.c_[q[:,0],y,q[:,1]]
    G=np.stack([o(P+n*w,0*p),o(P+n*w*.55,-p),o(P-n*w*.55,-p),o(P-n*w,0*p)],1); e1,e2=G[1,0]-G[0,0],G[0,1]-G[0,0]; grid(m,G,I[mat],smooth=True,rnd=.55,flip=bool(np.cross(e1,G[0,3]-G[0,0])[1]>0))
def vine(mat='granite',l=2.7,h=.74,t=.05):
    """one length of a scrolling vine in relief, centred on the origin in the plane y=0: a wave, a curl in each bow, leaves along the stem"""
    m=M(); x=np.linspace(-l/2,l/2,19); a=h*.20; _band(m,np.c_[x,a*np.sin(2*np.pi*x/l)],.050,t,mat)
    for s,c in((1,(-l*.23,h*.10)),(-1,(l*.27,-h*.10))):
        q=np.linspace(0,1,17); r=h*(.34-.25*q); g=(-.62+2.55*q)*np.pi; _band(m,np.c_[c[0]+np.cos(g)*r*1.25,c[1]*s*s+s*np.sin(g)*r],.060-.018*q,t,mat); e=c[0]+np.cos(g[-1])*r[-1]*1.25; _band(m,np.array([(e-.05,c[1]+s*np.sin(g[-1])*r[-1]),(e,c[1]+s*np.sin(g[-1])*r[-1]),(e+.05,c[1]+s*np.sin(g[-1])*r[-1])]),.05,t*1.2,mat)
    for u,s,b in((-.47,1,.9),(-.45,-1,.8),(-.36,-1,1.),(-.25,-1,1.),(-.08,1,1.1),(-.02,-1,.8),(.04,1,.8),(.09,-1,1.),(.20,1,1.),(.31,1,1.),(.41,-1,.9),(.46,1,1.)):
        x0=u*l; z0=a*np.sin(2*np.pi*u); q=np.linspace(0,1,6); _band(m,np.c_[x0+.19*b*np.sin(q*1.9),z0+s*h*.30*b*q**.8],.070*np.sin(np.pi*(.12+.84*q))+.004,t,mat)
    return m
def stub(mat='granite',n=10):
    """short baluster shaped like two lotus cups, foot to foot"""
    m=M(); lathe(m,[(.215,0),(.245,.05),(.235,.12),(.135,.20),(.105,.29),(.135,.37),(.245,.45),(.265,.52),(.20,.58)],n,I[mat],sy=.62); return m
def newel(h=1.02,w=.36,beast=True,mat='granite'):
    """square post on a wider foot, a small sitting beast or a low point on its head"""
    from works import ball
    m=M(); box(m,(0,0,.08),(w*1.35,w*1.35,.16),0,I[mat],.5); V=np.array([(sx*w*k/2,sy*w*k/2,z) for z,k in((.16,1.06),(h,.90)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]); m.add(V,[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)]+[[4,5,6,7]],None,I[mat],.55)
    if beast: box(m,(0,0,h+.04),(w*1.1,w*1.1,.08),0,I[mat],.5); [ball(m,c,r,mat,k,8) for c,r,k in(((0,.05,h+.24),.16,(.95,1.1,1.1)),((0,-.05,h+.33),.13,(.95,.9,1.1)),((0,-.12,h+.49),.125,(1.,1.,.95)),((0,-.24,h+.46),.06,(1.1,1.,.8)),((-.09,-.18,h+.13),.055,(1,1,1.6)),((.09,-.18,h+.13),.055,(1,1,1.6)))]
    else: q=np.array([(sx*w*.45,sy*w*.45,h) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(0,0,h+.17)]); m.add(q,[[i,(i+1)%4,4] for i in range(4)],None,I[mat],.6)
    return m
def stump(g,x,y,z,w,h,m,top=None):
    """plain four-sided post for the far models"""
    k=w/2; V=np.array([(sx*k+x,sy*k+y,z+q) for q in(0,h) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]); g.add(V,[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)]+[[4,5,6,7]],None,I[m],.5)
def balustrade(S,g,path,ends=(True,True),step=1.95,group=5,lite=False,mat='granite',beast=True,flip=False):
    """round stone rail on lotus stubs between posts with beasts on them. path: [x, y, z], outside on the right hand of its direction"""
    from sights import rod
    path=np.asarray(path,float)
    for n,f in(('lotus',lambda:stub(mat)),('beastpost',lambda:newel(mat=mat))): S.lib.setdefault(n+mat,('m',f()))
    for i,(p,q) in enumerate(zip(path[:-1],path[1:])):
        L=np.linalg.norm(q-p); u=(q-p)/L; k=max(1,int(round(L/(step*group)))); n=k*group if L>step*group*.6 else max(1,int(round(L/step))); X=np.linspace(0,1,n+1); o=np.array([-u[1],u[0],0]); W=lambda c:frame(c,u,o,(0,0,1)); rod(g,p+[0,0,.67],q+[0,0,.67],.095,mat,4 if lite else 8)
        for j,x in enumerate(X):
            post=j%group==0 and (0<j<n or j==0 and (i>0 or ends[0]) or j==n and i==len(path)-2 and ends[1])
            if j==n and i<len(path)-2: continue
            if post and beast: S.put('beastpost'+mat,[W(p+(q-p)*x)]) if not lite else stump(g,*(p+(q-p)*x),.36,1.44,mat)
            elif 0<j<n and not lite: S.put('lotus'+mat,[W(p+(q-p)*x)])
            elif 0<j<n: box(g,(*(p+(q-p)*x)[:2],(p+(q-p)*x)[2]+.29),(.32,.26,.58),0,I[mat],.5)
def course(g,W,x0,x1,z0,z1,p,mat,R,unit=1.9,y=0.):
    """projecting row of dressed blocks"""
    n=max(1,int(round((x1-x0)/unit)))
    for i in range(n): a,b=x0+(x1-x0)*i/n+.004,x0+(x1-x0)*(i+1)/n-.004; m=M(); bump(m,E4,a,b,z0,z1,p,mat,y); u=R.uniform(.2,.95); m.uv=[cell(u)]*len(m.f); m.rnd=[u]*len(m.f); g.merge(m,W)
def hewn(R,s,z):
    """grey granite of a wall of the last century: close in tone, a few darker blocks"""
    u=R.random(); return ('granite',R.uniform(.0,.35)) if u<.13 else ('oldgranite',R.uniform(.02,.98))
def bastion(S,g,p,q,lo,top,seed=1,lite=False,piers=5.2,frieze=True,skip=()):
    """retaining wall of a terrace: rough blocks between flat piers, a course of sawn stone, a vine in relief under the cornice. skip: stretches (from, to) along the wall left without stones"""
    W=UPRIGHT(p,q); L=length(p,q); R=np.random.default_rng(seed); at=lambda s,z,d:W[:3,:3]@np.array([s,-d,z])+W[:3,3]; a,b,c,d,e,f=(top-v for v in(3.95,3.5,2.55,2.05,1.15,.95)); keep=[]; x=0.
    for s0,s1 in sorted(skip)+[(L,L)]: s0>x+.05 and keep.append((x,s0)); x=max(x,s1)
    for x0,x1 in keep:
        if lite:
            for z0,z1,y,m in((lo,a,0,'oldgranite'),(a,b,-.10,'oldgranite'),(b,c,0,'oldgranite'),(c,d,-.14,'oldgranite'),(d,f,.0,'oldgranite'),(f,top,-.20,'oldgranite')): V=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]; quad(g,W,*V,m)
            continue
        lay(g,at,beds(lo,a,.46,R,.22),lambda z:[(x0,x1)],hewn,ln=(.42,1.15),gap=.013,seed=seed,rough=.075,split=.22); lay(g,at,beds(b,c,.475,R,.02),lambda z:[(x0,x1)],hewn,ln=(1.3,2.1),gap=.006,seed=seed+1,rough=.004)
        course(g,W,x0,x1,a,b,.10,'oldgranite',R); course(g,W,x0,x1,c,c+.24,.09,'oldgranite',R); course(g,W,x0,x1,c+.24,d,.17,'oldgranite',R); lay(g,at,[d,f],lambda z:[(x0,x1)],lambda R,s,z:('oldgranite',R.uniform(.3,.7)),ln=(2.6,2.8),gap=.005,seed=seed+2,rough=.003); course(g,W,x0,x1,f,f+.45,.14,'oldgranite',R); course(g,W,x0,x1,f+.45,top,.30,'oldgranite',R,1.6)
        n=max(1,int(round((x1-x0)/piers)))
        for i in range(n+1): x=np.clip(x0+(x1-x0)*i/n,x0+.28,x1-.28); [bump(g,W,x-.28,x+.28,z0,z1,o,'oldgranite') for z0,z1,o in((lo,a,.09),(a,b,.16),(b,c,.07),(c,d,.21))]
        if frieze: S.lib.setdefault('vineoldgranite',('m',vine('oldgranite'))); n=max(1,int(round((x1-x0-.3)/2.75))); w=(x1-x0-.3)/n; S.put('vineoldgranite',[W@T((x0+.15+w*(i+.5),-.004,(e+d)/2+.02))@T(ry=np.pi*(i%2))@np.diag([w/2.75,1,1,1]) for i in range(n)])
def whitewall(S,g,p,q,lo,top,win=(),lite=False,piers=4.4,mat='limewash',seed=1):
    """rendered wall of an upper terrace, 4.2 m high: panels between flat piers, bands of dark windows, a vine under the cornice. win: (from, to) along the wall"""
    W=UPRIGHT(p,q); L=length(p,q); a,b,c,d=top-2.85,top-1.70,top-1.42,top-.52; O=[hole((u+v)/2,a,v-u,b,0) for u,v in win]; wall(g,W,0,L,lo,top,O,mat,.22); R=np.random.default_rng(seed)
    for u,v in win:
        quad(g,W,(u,.2,a),(v,.2,a),(v,.2,b),(u,.2,b),'glass'); n=max(2,int(round((v-u)/1.25)))
        if not lite: [bump(g,W,x-.03,x+.03,a,b,.06,'white',.2) for x in np.linspace(u,v,n+1)]
    if lite: [bump(g,W,0,L,z0,z1,o,m) for z0,z1,o,m in((b+.04,c,.12,mat),(d,top,.22,'granite'))]; return
    X=sorted({0.,L,*(x for w in win for x in(w[0]-.22,w[1]+.22))}); X=[x for i,x in enumerate(X) if i==0 or x-X[i-1]>.3]; Y=[]
    for x0,x1 in zip(X[:-1],X[1:]): n=max(1,int(round((x1-x0)/piers))); Y+=[x0+(x1-x0)*i/n for i in range(n)]
    free=lambda x:all(not(u-.1<x<v+.1) for u,v in win); [bump(g,W,np.clip(x,.2,L-.2)-.2,np.clip(x,.2,L-.2)+.2,lo,b+.04,.09,mat) for x in Y+[L] if free(np.clip(x,.2,L-.2))]
    bump(g,W,0,L,b+.04,b+.16,.10,mat); bump(g,W,0,L,b+.16,c,.18,mat); bump(g,W,0,L,lo,lo+.25,.12,mat); course(g,W,0,L,d,d+.24,.12,'granite',R); course(g,W,0,L,d+.24,top,.26,'granite',R,1.7)
    S.lib.setdefault('vine'+mat,('m',vine(mat))); n=max(1,int(round((L-.3)/2.75))); w=(L-.3)/n; S.put('vine'+mat,[W@T((.15+w*(i+.5),-.004,(c+d)/2))@T(ry=np.pi*(i%2))@np.diag([w/2.75,1,1,1]) for i in range(n)])
# ---------------------------------------------------------------- stairs
def treads(g,x0,x1,y0,z0,n,rise,run,R,lite=False,unit=1.6):
    """flight climbing towards +y from the line y0, a joint every stone and no two above one another"""
    if lite:
        for i in range(n): y,z=y0+run*i,z0+rise*i; V=np.array([(x0,y,z),(x1,y,z),(x1,y,z+rise),(x0,y,z+rise),(x1,y+run,z+rise),(x0,y+run,z+rise)]); g.add(V,[[0,1,2,3]],None,I['oldgranite'],.15); g.add(V,[[3,2,4,5]],None,I['granite'],.4)
        return
    for i in range(n):
        y,z=y0+run*i,z0+rise*i; poly(g,E4,[(x0,z),(x1,z),(x1,z+rise),(x0,z+rise)],y+.012,'slate',.1); k=max(1,int(round((x1-x0)/unit))); s=R.uniform(-.3,.3)*(x1-x0)/k; X=np.r_[x0,x0+(x1-x0)*np.arange(1,k)/k+s,x1]
        for a,b in zip(X[:-1],X[1:]): u=R.uniform(.05,.95); q=cell(u); g.add(np.array([(a+.004,y,z+.022),(b-.004,y,z+.022),(b-.004,y,z+rise),(a+.004,y,z+rise),(b-.004,y+run+.01,z+rise),(a+.004,y+run+.01,z+rise)]),[[0,1,2,3]],[q],I['oldgranite'],u*.6); g.add(np.array([(a+.004,y,z+rise),(b-.004,y,z+rise),(b-.004,y+run+.01,z+rise),(a+.004,y+run+.01,z+rise)]),[[0,1,2,3]],[q],I['granite'],u)
def clad(g,W,P,y=-.012,h=.44,ln=(.75,1.35),mat='oldgranite',seed=1,gap=.007,hole_=None):
    """coursed blocks over a flat outline P [(x, z)] of any shape, cut at its edges; hole_: outline left open"""
    from shapely.geometry import Polygon,box as rect
    R=np.random.default_rng(seed); A=Polygon(P); A=A.difference(Polygon(hole_)) if hole_ is not None else A; x0,z0,x1,z1=A.bounds; n=max(1,int(round((z1-z0)/h)))
    for i in range(n):
        a,b=z0+(z1-z0)*i/n,z0+(z1-z0)*(i+1)/n; x=x0-R.uniform(0,ln[0])
        while x<x1:
            e=x+R.uniform(*ln); q=A.intersection(rect(x+gap,a+gap,e-gap,b-gap)); u=R.uniform(.03,.97); x=e
            for p in getattr(q,'geoms',[q]):
                if p.geom_type=='Polygon' and p.area>.012: m=M(); poly(m,W,np.array(p.exterior.coords)[:-1],y,mat,u); m.uv=[list(cell(u))[:len(f)] for f in m.f]; g.merge(m)
def cheek(g,x,w,P,lo,mat='oldgranite',cap='granite',lift=.14,face=0,seed=1):
    """solid side of a stair under the line P [(y, z)] with a sloping coping, w thick and centred on x; face: the side (-1 or 1) that shows its blocks"""
    P=np.asarray(P,float); W=frame((x,0,0),(0,1,0),(-1,0,0),(0,0,1)); B=np.r_[[(P[0,0],lo)],[(P[-1,0],lo)],P[::-1]+[0,lift-.12]]; extrude(g,B,w,I[mat],T=W); face and clad(g,frame((x+face*w/2,0,0),(0,face,0),(-face,0,0),(0,0,1)),(B*[face,1])[::face],seed=seed)
    for a,b in zip(P[:-1],P[1:]): L=np.linalg.norm(b-a); c,s=(b-a)/L; n=max(1,int(round(L/1.7))) if face else 1; [box(g,(0,0,0),(w+.10,L/n-.008,.14),0,I[cap],.3+.5*((i*7)%5)/5,T=frame((x,*(a+(b-a)*(i+.5)/n+np.array([-s,c])*(lift-.07))),(1,0,0),(0,c,s),(0,-s,c))) for i in range(n)]
def handrail(S,g,x,P,lite=False,posts=(True,True),mat='granite',lift=.14,tall=1.28):
    """sloping round rail over a stair side on leaning lotus stubs, square posts with pointed heads at its ends"""
    from sights import rod
    a,b=(np.array([x,y,z+lift]) for y,z in P); S.lib.setdefault('stairpost'+mat,('m',newel(tall,.40,False,mat))); L=np.linalg.norm(b-a); rod(g,a+[0,0,.70],b+[0,0,.70],.10,mat,4 if lite else 8); k=max(1,int(round(L/1.35)))-1
    for p,o in zip((a,b),posts):
        if o: S.put('stairpost'+mat,[T((p[0],p[1],p[2]-.06))]) if not lite else stump(g,*p,.4,tall,mat)
    if lite: return
    m=stub(mat,8); s=(b-a)[2]/(b-a)[1]
    for i in range(k): c=a+(b-a)*(i+1)/(k+1); W=np.array([[0,1.05,0,c[0]],[1.,0,0,c[1]],[s,0,1.03,c[2]],[0,0,0,1.]]); W[:,0]*=-1; g.merge(m,W)
def vault(g,r,zs,a,b,W,lo,mat='oldgranite',n=12,cut=0.):
    """underside of a round tunnel of radius r along the y axis of W from depth a to b; cut: the ends step back to the mitre of a crossing tunnel of the same size"""
    t=np.linspace(0,np.pi,n+1); X,Z=np.cos(t)*r,zs+np.sin(t)*r; e=np.abs(X) if cut else 0*X; Y0,Y1=np.full(n+1,a),(b-e if cut else np.full(n+1,b)); V=np.r_[np.c_[X,Y0,Z],np.c_[X,Y1,Z]]
    L=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Z)))]; g.add(V@W[:3,:3].T+W[:3,3],[[i,n+1+i,n+2+i,i+1] for i in range(n)],[[(Y0[i],L[i]),(Y1[i],L[i]),(Y1[i+1],L[i+1]),(Y0[i+1],L[i+1])] for i in range(n)],I[mat],.4)
    for s in(1,-1): x=s*r; V=np.array([(x,a,lo),(x,b-(r if cut else 0),lo),(x,b-(r if cut else 0),zs),(x,a,zs)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3] if s<0 else [3,2,1,0]],[[(a,lo),(b,lo),(b,zs),(a,zs)][::(1 if s<0 else -1)]],I['oldgranite'],.4)
def shrub(g,at,r,lite=False,seed=6):
    """clipped round bushes"""
    from works import ball
    from sights import tuft
    R=np.random.default_rng(seed)
    for c in at:
        ball(g,c,r*.90,'leaf2',(1,1,.88),10)
        for _ in range(0 if lite else 320): n=R.normal(size=3); n/=np.linalg.norm(n); n[2]=abs(n[2])*1.1-.25; tuft(g,np.asarray(c)+n*r*.93*[1,1,.9],.13,'leaf2',R)
def twinstair(S,g,lite,face_,deck,half=7.1,foot=-60.2,lo=.68,top=6.1,rows=(19,13),run=.33,gap=2.5,side=.42,arch=(2.1,2.45),apron=(9.8,2.2,4)):
    """two flights side by side that climb to a deck over a vault; a second vault crosses under the deck. face_: line of the wall behind, deck: front line of the deck"""
    R=np.random.default_rng(4); h=(top-lo)/sum(rows); a=foot; b=a+run*(rows[0]-1); m=lo+h*rows[0]; d=deck; c=d-run*(rows[1]-1); r,zs=arch; X=((-half,-gap),(gap,half)); base=lo-1.4
    for x0,x1 in X:
        u,v=x0+side,x1-side; treads(g,u,v,a,lo,rows[0],h,run,R,lite); treads(g,u,v,c,m,rows[1],h,run,R,lite); g.add(np.array([(u,b,m),(v,b,m),(v,c,m),(u,c,m)]),[[0,1,2,3]],None,I['granite'],.5)
        for x in(x0+side/2,x1-side/2):
            cheek(g,x,side,[(a-.05,lo+.10),(b,m+.10),(c,m+.10),(d,top+.02)],base,face=0 if lite else (-1 if x<(x0+x1)/2 else 1),seed=int(x*7)%97); handrail(S,g,x,((a+.15,lo+.18),(b+.12,m+.10)),lite); handrail(S,g,x,((c-.12,m+.10),(d+.05,top+.04)),lite)
            if not lite: from sights import rod; rod(g,(x,b+.12,m+.94),(x,c-.12,m+.94),.08,'granite',6)
    W=UPRIGHT((-gap,d),(gap,d)); wall(g,W,0,2*gap,lo-.3,top-.42,[hole(gap,lo-.3,2*r,zs+r,r)],'oldgranite',.02); g_=[(W,gap,1)]
    for s in(-1,1): q=UPRIGHT((s*half,d if s>0 else face_),(s*half,face_ if s>0 else d)); l=face_-d; wall(g,q,0,l,base,top-.42,[hole(l/2,base+.01,2*r,zs+r,r)],'oldgranite',.02); g_.append((q,l/2,0))
    for q,x,front in g_:
        k=2*gap if front else face_-d; lite or clad(g,q,[(0,lo-.3),(k,lo-.3),(k,top-.42),(0,top-.42)],hole_=shape(hole(x,lo-.4,2*r+.02,zs+r+.01,r+.01)),seed=5); ring(g,q,x,zs,r,r+.42,-90,90,15,['granite'],.05); bump(g,q,0,k,top-.42,top-.16,.10,'granite'); bump(g,q,0,k,top-.16,top,.24,'granite'); bump(g,q,x-.24,x+.24,zs+r-.02,top-.42,.16,'granite')
        if not lite and front: [bump(g,q,x+s*(r+.25)-.25,x+s*(r+.25)+.25,zs-.28,zs+.02,.14,'granite') for s in(-1,1)]
    y=(face_+d)/2; vault(g,r,zs,d,y,E4,lo-.3,cut=1.); [vault(g,r,zs,0,half,frame((s*half,y,0),(0,s,0),(-s,0,0),(0,0,1)),lo-.3,cut=1.) for s in(-1,1)]; vault(g,r,zs,-face_,-y,frame((0,0,0),(-1,0,0),(0,-1,0),(0,0,1)),lo-.3,cut=1.)
    # broad steps, the platform the flights stand on, a trough of clipped shrubs between the steps
    ax,ay,n=apron; y0=foot-ay; tr=.53; [treads(g,*e,y0-tr*(n-1),0,n,lo/n,tr,R,lite) for e in((-ax,-1.95),(1.95,ax))]
    if lite: g.add(np.array([(-ax,y0,lo),(ax,y0,lo),(ax,face_,lo),(-ax,face_,lo)]),[[0,1,2,3]],None,I['granite'],.5)
    else:
        nx,ny=14,max(2,int((face_-y0)/1.0)); X_,Y_=np.linspace(-ax,ax,nx+1),np.linspace(y0,face_,ny+1)
        for j in range(ny):
            for i in range(nx): u=R.uniform(.05,.95); g.add(np.array([(X_[i]+.005,Y_[j]+.005,lo),(X_[i+1]-.005,Y_[j]+.005,lo),(X_[i+1]-.005,Y_[j+1]-.005,lo),(X_[i]+.005,Y_[j+1]-.005,lo)]),[[0,1,2,3]],[cell(u)],I['granite'],u)
        g.add(np.array([(-ax,y0,lo-.006),(ax,y0,lo-.006),(ax,face_,lo-.006),(-ax,face_,lo-.006)]),[[0,1,2,3]],None,I['stone'],.2)
    for s in(-1,1): cheek(g,s*(ax+.21),.42,[(y0-tr*(n-1)-.35,.10),(y0,lo+.10),(face_,lo+.10)],-.6,face=0 if lite else s,seed=11)
    box(g,(0,y0-.35,.27),(3.9,2.5,.60),0,I['oldgranite'],.5); box(g,(0,y0-.35,.575),(3.5,2.1,.03),0,I['soil'],.4); shrub(g,[(sx*.88,y0-.35+sy*.52,.95) for sx in(-1,1) for sy in(-1,1)],.86,lite)
    V=np.array([(-half,d,top),(half,d,top),(half,face_+.1,top),(-half,face_+.1,top)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['slab'],.5); poly(g,UPRIGHT((-r-.6,face_-.06),(r+.6,face_-.06)),[(0,lo-.3),(2*r+1.2,lo-.3),(2*r+1.2,zs+r),(0,zs+r)],0,'oldgranite',.5)
    balustrade(S,g,[(-gap+.1,d+.12,top),(gap-.1,d+.12,top)],(False,False),lite=lite)
    for s in(-1,1): x=s*(half-side/2); balustrade(S,g,[(x,d+.3,top),(x,face_-.1,top)] if s>0 else [(x,face_-.1,top),(x,d+.3,top)],(False,False),lite=lite)
def middlestair(S,g,lite,y1,z0,z1,n,half=2.72,side=.40,run=.33):
    """single flight that ends on the line y1"""
    R=np.random.default_rng(9); h=(z1-z0)/n; y0=y1-run*(n-1); treads(g,-half+side,half-side,y0,z0,n,h,run,R,lite)
    for s in(-1,1): x=s*(half-side/2); cheek(g,x,side,[(y0-.05,z0+.10),(y1+.1,z1+.10)],z0-.2,face=0 if lite else s,seed=3+s); handrail(S,g,x,((y0+.05,z0+.12),(y1,z1+.10)),lite)
# ---------------------------------------------------------------- the terraces
def pinerow(at,**k):
    """garden pines that share one trained form. at: [x, y, height, turn, size]"""
    from dongnim import spreadpine
    S=H.Scene(); S.lib['lowpine']=('works',spreadpine([[0,0,.05,0,1]],**k)[0].m['b']); S.put('lowpine',[T((x,y,z-.05),rz=np.radians(t),s=(q,q,q)) for x,y,z,t,q in at]); x,y,z=at[0][:3]; stump(S.g('b'),x,y,z-.3,.05,.05,'bark'); return S,None,[]
def drape(S,rel,q,mat,cell=2.,up=.06):
    """thin cover over the land whose outline is cut exactly along the ring, with a skirt down into the ground; for lawns and paving that meet at a kerb"""
    from shapely.geometry import Polygon,box as rect
    from shapely.prepared import prep
    from masonry import tri
    A=Polygon(np.clip(np.asarray(q,float),-rel.R+1,rel.R-1)).buffer(0); P=prep(A); m=M(); x0,y0,x1,y1=A.bounds; z=lambda V:np.c_[V,rel.at(V[:,0],V[:,1])+up]
    for i in range(int(np.floor(x0/cell)),int(np.ceil(x1/cell))):
        for j in range(int(np.floor(y0/cell)),int(np.ceil(y1/cell))):
            c=rect(i*cell,j*cell,(i+1)*cell,(j+1)*cell)
            if not P.intersects(c): continue
            if P.contains(c): V=np.array([(i,j),(i+1,j),(i+1,j+1),(i,j+1)],float)*cell; m.add(z(V),[[0,1,2,3]],None,I[mat],.3,True); continue
            k_=A.intersection(c)
            for g in getattr(k_,'geoms',[k_]):
                if g.geom_type!='Polygon' or g.area<1e-3: continue
                V=np.array(g.exterior.coords)[:-1]; V=V if g.exterior.is_ccw else V[::-1]; T_,_=tri(V); m.add(z(V),[[int(k) for k in (t if np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]])>0 else t[::-1])] for t in T_],None,I[mat],.3,True)
    for g in getattr(A,'geoms',[A]):
        V=np.array(g.exterior.segmentize(cell).coords); V=V if g.exterior.is_ccw else V[::-1]; T_=z(V); n=len(V); m.add(np.r_[T_,T_-[0,0,.35]],[[n+k,n+k+1,k+1,k] for k in range(n-1)],None,I[mat],.3)
    S.g('beds').merge(m,np.eye(4))
def _terraces(lite,first,tiers,back,windows):
    """first: (x0, x1, y0, height) of the stone terrace; tiers: [x0, x1, y0, y1, top]; back: where its west and east sides end; windows: per tier (front, east, west) stretches"""
    S=H.Scene(); g=S.g('b'); x0,x1,y0,z1=first; hw=7.1; top=lambda a,b,c,d,z,m='concrete':g.add(np.array([(a,c,z),(b,c,z),(b,d,z),(a,d,z)]),[[0,1,2,3]],[np.array([(a,c),(b,c),(b,d),(a,d)])],I[m],.6)
    bastion(S,g,(x0,y0),(x1,y0),-1.4,z1,3,lite,skip=((-hw-x0+.05,hw-x0-.05),)); bastion(S,g,(x1,y0),(x1,back[1]),-1.4,z1,5,lite); bastion(S,g,(x0,back[0]),(x0,y0),-1.4,z1,7,lite); top(x0,x1,y0,tiers[0][3],z1-.02)
    twinstair(S,g,lite,y0,y0-7.1); e=.34; balustrade(S,g,[(x0+e,back[0]-.3,z1),(x0+e,y0+e,z1),(-hw+.2,y0+e,z1)],(False,True),lite=lite); balustrade(S,g,[(hw-.2,y0+e,z1),(x1-e,y0+e,z1),(x1-e,back[1]-.3,z1)],(True,False),lite=lite); z=z1
    for i,((a,b,c,d,t),(wf,we,ww)) in enumerate(zip(tiers,windows)):
        for p,q,w in(((a,c),(b,c),wf),((b,c),(b,d),we),((b,d),(a,d),()),((a,d),(a,c),ww)): whitewall(S,g,p,q,z,t,w,lite,seed=11+i)
        top(a,b,c,d,t-.02); f=.32; m=2.52; balustrade(S,g,[(m,c+f,t),(b-f,c+f,t),(b-f,d-f,t),(a+f,d-f,t),(a+f,c+f,t),(-m,c+f,t)],(False,False),1.8,lite=lite); middlestair(S,g,lite,c,z,t,int(round((t-z)/.168))); z=t
    return S
def terraces(first=(-20.,21.,-41.9,6.1),tiers=((-16.1,15.9,-28.6,13.6,10.3),(-12.6,12.8,-15.6,10.6,14.5)),back=(.3,-10.),windows=(((),(),()),((),(),()))):
    """a stone terrace and two white ones above it, a pair of flights over a vault before them and one stair up the middle"""
    return _terraces(True,first,tiers,back,windows),_terraces(False,first,tiers,back,windows),[pt('hongye',0,first[2]-7.3,4.75),pt('gyedan',-4.8,first[2]-14,3.4,(0,-.7,.7)),pt('nangan',-12.,first[2],first[3]+.7)]
# ---------------------------------------------------------------- low wings
def panelwall(g,p,q,lo,top,lite,mat='concrete',size=(1.8,.92),win=(),seed=1,pane='glass',cap=True):
    """smooth wall of sawn slabs. win: (from, to, sill, head) along the wall"""
    W=UPRIGHT(p,q); L=length(p,q); R=np.random.default_rng(seed); O=sorted(win); wall(g,W,0,L,lo,top,[],mat,.2) if not O else None
    if O:
        X=[0.]+[(a[1]+b[0])/2 for a,b in zip(O[:-1],O[1:])]+[L]
        for (u,v,s,t),a,b in zip(O,X[:-1],X[1:]): wall(g,W,a,b,lo,top,[hole((u+v)/2,s,v-u,t,0)],mat,.2); quad(g,W,(u,.18,s),(v,.18,s),(v,.18,t),(u,.18,t),pane); n=max(1,int(round((v-u)/1.4))); lite or [bump(g,W,x-.03,x+.03,s,t,.07,'steel',.18) for x in np.linspace(u+.03,v-.03,n+1)]
    if cap: bump(g,W,-.05,L+.05,top-.14,top+.02,.06,'metal')
    if lite: return
    nx,nz=max(1,int(round(L/size[0]))),max(1,int(round((top-lo)/size[1]))); clear=lambda x,z:all(not(u-.02<x<v+.02 and s-.02<z<t+.02) for u,v,s,t in O); line=lambda a,b,c,d:quad(g,W,(a,-.004,c),(b,-.004,c),(b,-.004,d),(a,-.004,d),'stone',.2)
    for i in range(1,nx): x=L*i/nx; [line(x-.007,x+.007,lo+(top-lo)*j/nz,lo+(top-lo)*(j+1)/nz) for j in range(nz) if clear(x,lo+(top-lo)*(j+.5)/nz)]
    for j in range(1,nz): z=lo+(top-lo)*j/nz; [line(L*i/nx,L*(i+1)/nx,z-.007,z+.007) for i in range(nx) if clear(L*(i+.5)/nx,z)]
def volume(g,x0,x1,y0,y1,lo,top,lite,mat='concrete',win=None,roof='concrete',seed=1,edge=.45,**k):
    """flat-roofed block. win: storeys (sill, head) cut as rows of windows on every side, or a dict of openings per side f, r, b, l"""
    for i,(p,q,s) in enumerate((((x0,y0),(x1,y0),'f'),((x1,y0),(x1,y1),'r'),((x1,y1),(x0,y1),'b'),((x0,y1),(x0,y0),'l'))):
        L=length(p,q); O=win.get(s,()) if isinstance(win,dict) else [(1.2+(L-2.4)*(j+.14)/n,1.2+(L-2.4)*(j+.86)/n,*z) for z in (win or ())[:1] for n in(max(1,int((L-2.4)/3.2)),) for j in range(n)]; panelwall(g,p,q,lo,top,lite,mat,win=O,seed=seed+i,cap=edge>0,**k)
        for z in (win or ())[1:] if not isinstance(win,dict) else (): W=UPRIGHT(p,q); n=max(1,int((L-2.4)/3.2)); [(quad(g,W,(a,-.01,z[0]),(b,-.01,z[0]),(b,-.01,z[1]),(a,-.01,z[1]),'glass'),lite or bump(g,W,a-.06,b+.06,z[0]-.08,z[0],.06,'metal')) for j in range(n) for a,b in((1.2+(L-2.4)*(j+.14)/n,1.2+(L-2.4)*(j+.86)/n),)]
    e=.2 if edge else 0; V=np.array([(x0+e,y0+e,top-edge),(x1-e,y0+e,top-edge),(x1-e,y1-e,top-edge),(x0+e,y1-e,top-edge)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I[roof],.55)
    if not edge: return
    u=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; v=[(x0+.2,y0+.2),(x1-.2,y0+.2),(x1-.2,y1-.2),(x0+.2,y1-.2)]
    for i in range(4): j=(i+1)%4; g.add(np.array([(*u[i],top),(*u[j],top),(*v[j],top),(*v[i],top)]),[[0,1,2,3]],None,I['metal'],.5); g.add(np.array([(*v[j],top),(*v[i],top),(*v[i],top-edge),(*v[j],top-edge)])[[1,0,3,2]],[[0,1,2,3]],None,I[mat],.5)
def sawtooth(g,at,l,w,h,turn,lite):
    """row of roof lights: every tooth a steep glazed side and a long sheet slope. at: feet of the teeth"""
    a=np.radians(turn); u=np.array([np.cos(a),np.sin(a),0]); n=np.array([-u[1],u[0],0])
    for (x,y,z),L in zip(at,np.broadcast_to(l,len(at))):
        W=frame((x,y,z),u,n,(0,0,1)); V=np.array([(-L/2,-w/2,0),(L/2,-w/2,0),(L/2,-w*.22,h),(-L/2,-w*.22,h),(L/2,w/2,0),(-L/2,w/2,0)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,4,5],[1,4,2],[5,0,3]],[[(0,0),(L,0),(L,h),(0,h)],[(0,0),(L,0),(L,w*.7),(0,w*.7)],[(0,0),(w,0),(w/2,h)],[(0,0),(w,0),(w/2,h)]],[I['glass'],I['sheetgrey'],I['sheetgrey'],I['sheetgrey']],.5)
        if not lite: k=int(L/1.5); [box(g,(0,0,0),(.06,.05,h*1.06),0,I['white'],.5,T=W@T((-L/2+L*i/k,-w*.36-.02,h/2),rx=-np.arctan2(w*.28,h))) for i in range(k+1)]
def _westwing(lite,x0,x1,y0,y1,top,door,sign):
    """flat-roofed wing behind a stone front, a thin white canopy on two steel columns before its doors"""
    from sights import rod
    S=H.Scene(); g=S.g('b'); L=x1-x0; a,b=door; z=1.05; bastion(S,g,(x0,y0),(x1,y0),-1.2,top,21,lite,skip=((a-x0,b-x0),)); bastion(S,g,(x0,y1),(x0,y0),-1.2,top,23,lite); V=np.array([(x0,y0,top-.02),(x1,y0,top-.02),(x1,y1,top-.02),(x0,y1,top-.02)]); g.add(V,[[0,1,2,3]],[V[:,:2]],I['concrete'],.6)
    W=UPRIGHT((x0,y0),(x1,y0)); p,q=a-x0,b-x0; at=lambda s,z,d:W[:3,:3]@np.array([s,-d,z])+W[:3,3]; R=np.random.default_rng(2)
    # upper courses run on over the doors
    if lite: quad(g,W,(p,0,top-3.0),(q,0,top-3.0),(q,0,top),(p,0,top),'oldgranite')
    else:
        lay(g,at,[top-3.0,top-2.55],lambda z:[(p,q)],hewn,ln=(1.3,2.1),gap=.006,seed=8,rough=.004); course(g,W,p,q,top-2.55,top-2.31,.09,'oldgranite',R); course(g,W,p,q,top-2.31,top-2.05,.17,'oldgranite',R); lay(g,at,[top-2.05,top-.95],lambda z:[(p,q)],lambda R,s,z:('oldgranite',R.uniform(.3,.7)),ln=(2.6,2.8),gap=.005,seed=9,rough=.003); course(g,W,p,q,top-.95,top-.5,.14,'oldgranite',R); course(g,W,p,q,top-.5,top,.30,'oldgranite',R,1.6)
        S.lib.setdefault('vineoldgranite',('m',vine('oldgranite'))); n=max(1,int(round((q-p)/2.75))); w=(q-p)/n; S.put('vineoldgranite',[W@T((p+w*(i+.5),-.004,top-1.58))@T(ry=np.pi*(i%2))@np.diag([w/2.75,1,1,1]) for i in range(n)])
    balustrade(S,g,[(x0+.34,y1-.3,top),(x0+.34,y0+.34,top),(x1,y0+.34,top)],(False,False),lite=lite)
    # doors: two white portals and a dark one between them, set in polished stone
    poly(g,W,[(p,z-.2),(q,z-.2),(q,top-3.0),(p,top-3.0)],.5,'stone',.4); [g.add(at_,[[0,1,2,3]],None,I['granite'],.4) for at_ in(np.array([at(s,za,d) for za,d in((z-.2,0),(z-.2,-.5),(top-3.,-.5),(top-3.,0))])[::o] for s,o in((p,1),(q,-1)))]
    k=(q-p)/3
    for i in range(3):
        c=p+k*(i+.5); w=4.2 if i!=1 else 4.0; h=2.45; m='white' if i!=1 else 'blackmetal'; y=-.35 if i!=1 else .42
        if i!=1: [bump(g,W,*e,.45-y,m,.45) for e in((c-w/2,c+w/2,z+h,z+h+.28),(c-w/2,c-w/2+.26,z,z+h),(c+w/2-.26,c+w/2,z,z+h))]
        quad(g,W,(c-w/2+.2,.40,z),(c+w/2-.2,.40,z),(c+w/2-.2,.40,z+h),(c-w/2+.2,.40,z+h),'glass')
        if not lite: [bump(g,W,x-.045,x+.045,z,z+h,.08,'steel' if i!=1 else m,.40) for x in np.linspace(c-w/2+.25,c+w/2-.25,5)]; [bump(g,W,c-w/2+.25,c+w/2-.25,e,e+.10,.08,'steel' if i!=1 else m,.40) for e in(z,z+h-.10)]; [bump(g,W,x-.015,x+.015,z+.85,z+1.35,.14,'metal',.40) for x in(c-.12,c+.12,c-w/4-.2,c+w/4+.2)]
    # steps, landing and ramp
    n=5; h=(z-.05)/n; u0,u1=a-2.2,b+.2; D=2.9
    if lite: quad(g,E4,(u0,y0-D,0),(u1,y0-D,0),(u1,y0-D,z),(u0,y0-D,z),'granite')
    for i in range(n): e=(n-1-i)*.36; [box(g,((u0+(u1-u0)*(j+.5)/8),y0-D/2-e/2,(.05+h*(i+1)-.6+h*i)/2),((u1-u0)/8-.008,D+e,h*(i+1)+.05-(h*i-.6)),0,I['granite'],R.uniform(.1,.9)) for j in range(1 if lite else 8) if not lite]
    if lite: g.add(np.array([(u0,y0-D,z),(u1,y0-D,z),(u1,y0,z),(u0,y0,z)]),[[0,1,2,3]],None,I['granite'],.5)
    # canopy: a wedge edge all round, a pale soffit with three glazed lights, two columns
    cx0,cx1,cy=a-1.2,x1+.3,y0-14.2; t,s,e=4.62,4.06,1.5; U=[(cx0,cy),(cx1,cy),(cx1,y0-.02),(cx0,y0-.02)]; I_=[(cx0+e,cy+e),(cx1-e,cy+e),(cx1-e,y0-.02),(cx0+e,y0-.02)]
    g.add(np.array([(*p_,t) for p_ in U]),[[0,1,2,3]],[np.array(U)],I['white'],.6); g.add(np.array([(*p_,s) for p_ in I_]),[[3,2,1,0]],[np.array(I_)[::-1]],I['limewash'],.5); lip=t-.34
    for i in(0,1,3): j=(i+1)%4; g.add(np.array([(*U[i],lip),(*U[j],lip),(*U[j],t),(*U[i],t)]),[[0,1,2,3]],None,I['white'],.6); g.add(np.array([(*U[i],lip),(*U[j],lip),(*I_[j],s),(*I_[i],s)]),[[1,0,3,2]],None,I['white'],.45)
    for i in range(3): c=cx0+e+2.2+(cx1-cx0-2*e-4.4)*i/2; V=np.array([(c-1.6,y0-9.,s-.01),(c+1.6,y0-9.,s-.01),(c+1.6,y0-5.6,s-.01),(c-1.6,y0-5.6,s-.01)]); g.add(V,[[3,2,1,0]],None,I['glass'],.5)
    for x in(cx0+3.3,cx1-2.6): lathe(g,[(.33,-.4),(.33,s)],10 if lite else 24,I['steel'],c=(x,y0-11.2,0))
    # name board
    bump(g,W,.55,5.5,.75,2.85,.12,'white')
    if sign and not lite: e=.46; letters(g,W,sign,lambda i:(3.02+(i-(len(sign)-1)/2)*e*1.02,2.0,0.),e*.84,-.16,'steel',.13); [bump(g,W,1.55+i*.108,1.55+i*.108+.075,1.52,1.52+(.13 if i%4 else .17),.02,'steel',-.12) for i in range(27) if i not in(3,12,18,21)]; [bump(g,W,2.35+i*.20,2.35+i*.20+.14,1.22,1.36,.02,'steel',-.12) for i in range(7)]
    if not lite:
        for x in(.9,3.0): lathe(g,[(.30,0),(.42,.28),(.44,.44),(.40,.50),(.34,.50),(.34,.40)],14,I['maroon'],c=(x0+x,y0-1.0,.02))
        for x in np.arange(b+.5,x1-.1,.16): rod(g,(x,y0-2.6,.1+.95*(1-(x-b-.5)/(x1-b))),(x,y0-2.6,1.05+.95*(1-(x-b-.5)/(x1-b))),.018,'steel',4)
        rod(g,(b+.4,y0-2.6,2.0),(x1-.1,y0-2.6,1.1),.03,'steel',6)
    return S
def westwing(x0=-45.6,x1=-20.,y0=.3,y1=67.6,top=6.1,door=(-38.8,-23.6),sign=''):
    k=dict(x0=x0,x1=x1,y0=y0,y1=y1,top=top,door=door,sign=sign); return _westwing(True,**k),_westwing(False,**k),[]
def _blocks(lite,blocks,teeth,words,rails):
    """plain museum wings"""
    from sights import rod
    S=H.Scene(); g=S.g('b')
    for i,b in enumerate(blocks): volume(g,*b['box'],lite,b.get('mat','concrete'),{k:[tuple(w) for w in v] for k,v in b['win'].items()} if isinstance(b.get('win'),dict) else b.get('win'),b.get('roof','concrete'),seed=31+i,edge=b.get('edge',.45))
    for t in teeth: a,b=np.array(t['from'],float),np.array(t['to'],float); sawtooth(g,[a+(b-a)*i/(t['n']-1) for i in range(t['n'])],t['l'],t['w'],t['h'],t['turn'],lite)
    for p,q,z,h in rails:
        a,b=np.array([*p,z+h]),np.array([*q,z+h]); rod(g,a,b,.10,'white',5 if lite else 8); n=max(1,int(np.linalg.norm(b-a)/6)); [rod(g,a+(b-a)*i/n-[0,0,h],a+(b-a)*i/n,.06,'white',5) for i in range(n+1)]
    for w in () if lite else words:
        W=UPRIGHT(w['at'][0],w['at'][1]); L=length(*w['at']); s=w['text']; k=L/len(s); letters(g,W,s,lambda i:(k*(i+.5),w['z'],0.),w['e'],0.,w.get('mat','white'),.17); w.get('foot') and bump(g,W,-.2,L+.2,w['z']-w['e']/2-.10,w['z']-w['e']/2,.3,'metal',.15)
    return S
def wings(blocks,teeth=(),words=(),rails=()):
    """group of flat-roofed blocks with slab walls, saw-tooth roof lights, raised lettering and tube rails"""
    return _blocks(True,blocks,teeth,words,rails),_blocks(False,blocks,teeth,words,rails),[]
MAKE=dict(pinerow=pinerow,highhall=highhall,terraces=terraces,westwing=westwing,wings=wings)
