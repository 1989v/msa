"""A village of herbal medicine on a mountainside: the railed terraces under its throne-like hall, the stones behind it, the red hexagon footbridge and the figures in its gardens. Local axes: x right, -y forward, z up."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod,UP
from works import beam,octo
from market import face,slab
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))

def _turn(g,k):
    """turns over the faces from number k on"""
    for i in range(k,len(g.f)): g.f[i]=g.f[i][::-1]; g.uv[i]=np.array(g.uv[i])[::-1]
def _cut(g,P,t,mat,T=None):
    """slab with the outline P in x and z, t thick, every face looking out"""
    extrude(g,P,t,mat,T=T); _turn(g,len(g.f)-len(P))
def _ball(g,c,r,mat,k=(1,1,1),n=10):
    u=np.linspace(0,np.pi,n//2+1); v=np.linspace(0,2*np.pi,n+1); U,V=np.meshgrid(u,v,indexing='ij'); grid(g,np.stack([c[0]+r*k[0]*np.sin(U)*np.cos(V),c[1]+r*k[1]*np.sin(U)*np.sin(V),c[2]+r*k[2]*np.cos(U)],-1),I[mat],smooth=True,flip=False)
def _disc(g,r,z0,z1,mat,n=44,c=(0,0),hole=0.,rnd=None):
    """flat round slab, or a ring of it, with a true round edge"""
    t=np.linspace(0,2*np.pi,n+1); P=np.c_[np.cos(t),np.sin(t)]; k=lambda q,z:np.c_[P*q+c,np.full(n+1,z)]; face(g,np.stack([k(r,z0),k(r,z1)]),mat,np.c_[P[:-1],np.zeros(n)],rnd=rnd); face(g,np.stack([k(r,z1),k(max(hole,.001),z1)]),mat,UP,rnd=rnd)
    if hole: face(g,np.stack([k(hole,z0),k(hole,z1)]),mat,-np.c_[P[:-1],np.zeros(n)])
def _rail(g,p,q,fine,posts=(1,1),h=1.):
    """white stone railing: a sill, slabs with an oblong opening, cloud struts and an eight-sided bar between two posts with bud heads"""
    p,q=np.asarray(p,float),np.asarray(q,float); L=np.linalg.norm(q-p); x=(q-p)/L; y=np.cross(UP,x); y/=np.linalg.norm(y); W=frame(p,x,y,UP if abs(x[2])<.02 else np.cross(x,y)); m=I['stone']
    if L>.5:
        box(g,(L/2,0,.09*h),(L,.30,.18*h),0,m,T=W); n=max(1,int(round((L-.3)/1.25))); s=(L-.3)/n; octo(g,(W@[.1,0,.87*h,1])[:3],(W@[L-.1,0,.87*h,1])[:3],.085,'stone',8 if fine else 4)
        for i in range(n):
            c=.15+(i+.5)*s
            if fine:
                a=np.linspace(-np.pi/2,np.pi/2,6); o=np.c_[(s*.30+.09*np.cos(a)),.19+.10*np.sin(a)]; w=s/2-.02
                for e in(-1,1): _cut(g,np.r_[[(0,0),(e*w,0),(e*w,.38),(0,.38),(0,.29)],(o*[e,1])[::-1],[(0,.09)]],.13,m,T=W@T((c,0,.17*h)))
            else: box(g,(c,0,.36*h),(s-.04,.13,.38),0,m,T=W)
        M_=M(); prof=[(.10,.54),(.15,.62),(.07,.68),(.14,.78)] if fine else [(.10,.54),(.13,.78)]
        for i in range(1,2*n): lathe(M_,[(r*(1 if i%2 else .85),z*h) for r,z in prof],8 if fine else 4,m,c=(.15+i*s/2,0,0))
        g.merge(M_,W)
    for k,e in zip(posts,(p,q)):
        if not k: continue
        box(g,(*e[:2],e[2]+.56*h),(.32,.32,1.12*h),0,m,T=None); lathe(g,[(a,z*h) for a,z in ([(.13,1.10),(.21,1.18),(.21,1.27),(.10,1.33),(.17,1.45),(.15,1.60),(.03,1.76)] if fine else [(.20,1.12),(.20,1.27),(.10,1.33),(.16,1.48),(.02,1.76)])],8 if fine else 5,m,c=e)
def railed_terrace(tiers=((18.6,16.4,10.4,1.7,15.4),(15.2,12.9,9.8,1.3,7.2)),top=(13.0,9.4,9.3,1.0,6.4),x0=0.):
    """two stone terraces with white railings and broad stairs, and the low base a hall stands on. tiers from below: [half width, front, back, height, width of the stairs]; top: the same for the base without a railing"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('terrace'); z=0.; E_=np.eye(4)
        for i,(w,f,b,h,sw) in enumerate((*tiers,top)):
            rail_=i<len(tiers); H.ashlar(g,E_,-w+.1,w-.1,-f+.1,b-.1,z-(2.4 if i==0 else .3),z+h-.26,'granite','slab'); H.ashlar(g,E_,-w,w,-f,b,z+h-.26,z+h,'granite','slab'); n=max(2,int(round(h/.19))); d=.34
            for k in range(n): zz=h*(1-(k+1)/(n+1)); box(g,(0,-f-d*(k+.5),z+zz/2-.15),(sw,d+.02,zz+.3),0,I['stone'])
            r=d*n; y=-f+.18
            if not rail_: z+=h; continue
            for s in(-1,1):   # cheek stones: a post at the head, a long curve and a drum at the foot
                q=np.r_[[(0,-.3),(0,h+.92)],bez((0,h+.92),(r*.45,h+.80),(r*.55,h*.55+.55),(r*.92,.66),n=8)[1:] if h>1.4 else [(r*.5,h*.6+.62),(r*.92,.60)],[(r+.02,.74),(r+.22,.76),(r+.38,.60),(r+.40,.34),(r+.30,-.3)]]; _cut(g,q,.34,I['granite'],T=T((0,0,z))@frame((s*(sw/2+.17),-f,0),(0,-1,0),(1,0,0),(0,0,1)))
                if fine: lathe(m:=M(),[(.13,-.03),(.13,.20)],10,I['slab']); [g.merge(m,frame((s*(sw/2+.17)+e*.16,-f-r-.20,z+.52),(0,1,0),(0,0,1),(1,0,0))) for e in(-1,1)]
                c=(s*(w-.18),y,z+h); _rail(g,(s*(sw/2+.17),y,z+h),c,fine); _rail(g,c,(s*(w-.18),b-.2,z+h),fine,(0,1))
            z+=h
        out.append(S)
    return out[0],out[1],[pt('woldae',tiers[0][0]*.6,-tiers[0][1],tiers[0][3]*.6),pt('dongjaseokju',tiers[0][0]*.7,-tiers[0][1]+.2,tiers[0][3]+.7)]
def dry_walls(line,rows=((0.,0.),(.35,3.2),(2.6,3.4),(2.95,6.2)),back=(14.,8.),stones='fieldstone',seed=2):
    """a cut slope held by dry stone walls in steps with planted ledges. line: [x, y, z of the foot, share of the height], the open side on the right; rows: [set back, height] of the profile; back: where the bank meets the hillside"""
    S=H.Scene(); g=S.g('b'); P=np.array(line,float); d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; R=[(-.25,-1.6),*rows,back]
    V=[np.c_[P[:,:2]+n*o,P[:,2]+h*np.where(h>0,P[:,3],1)] for o,h in R]
    for i in range(len(V)-1):
        wall=abs(R[i+1][1]-R[i][1])>1.; steep=wall and i<len(V)-2; mat=stones if steep else 'lawn'; Q=np.stack([V[i],V[i+1]]); uv=np.stack([np.c_[L,Q[0][:,2]],np.c_[L,Q[1][:,2]]]) if steep else None; face(g,Q,mat,UP+np.r_[-n.mean(0),0]*3,uv=uv)
        if steep: [box(g,(0,0,0),(np.linalg.norm(b-a)+.02,.55,.20),0,I['stone'],T=frame((a+b)/2+[0,0,.02],(b-a)/np.linalg.norm(b-a),np.cross(UP,(b-a)/np.linalg.norm(b-a)),UP)) for a,b in zip(V[i+1][:-1],V[i+1][1:])]
    return S,None,[]
SHELL=((0,-2.30,2.36),(.18,-2.38,2.42),(.36,-2.36,2.36),(.52,-2.24,2.10),(.66,-2.02,1.60),(.78,-1.66,1.12),(.88,-1.16,.66),(.95,-.70,.34),(1.,-.30,.02))
def turtle_stone(h=6.,k=1.,lean=.16,seed=4):
    """a tall standing stone, blunt at the top, its face cut into the plates of a tortoise shell round a square seal. SHELL: [share of the height, left edge, right edge]"""
    from shapely.geometry import Polygon
    t_,a_,b_=np.array(SHELL).T; r=np.random.default_rng(seed); ph=r.uniform(0,6,6); edge=lambda z:(np.interp(z/h,t_,a_)*k,np.interp(z/h,t_,b_)*k); W=np.eye(4); W[1,2]=lean
    def front(x,z):
        a,b=edge(z); s=np.clip((2*x-a-b)/(b-a),-1,1); u=np.clip(z/h,0,1); return -(.72*(1-np.abs(s)**5)**.5*(1-u**9)**.5*k+.05*np.sin(x*1.7+z*.9+ph[0])+.035*np.sin(x*2.9-z*1.6+ph[1]))
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('far'); m,n=(34,30) if fine else (16,14); Z=h*(1-(1-np.linspace(0,1,n))**1.25); s=np.sin(np.linspace(-1,1,m)*np.pi/2); F=np.array([[(lambda a,b:((a+b)/2+(b-a)/2*u))(*edge(z)) for u in s] for z in Z]); G=np.stack([F,front(F,Z[:,None]),np.repeat(Z[:,None],m,1)],2); G[0,:,2]=-1.2; B=G.copy(); B[...,1]=.62*k-B[...,1]*.45+.10*np.sin(F*2.3+Z[:,None]*1.9+ph[2]); q=lambda P:P@W[:3,:3].T
        face(g,q(G),'stone',(0,-1,.1),smooth=True,rnd=.12); face(g,q(B),'stone',(0,1,.1),smooth=True,rnd=.12); [face(g,q(np.stack([G[:,i],B[:,i]],1)),'stone',(e,0,0),smooth=True,rnd=.12) for i,e in((0,-1),(-1,1))]; face(g,q(np.stack([G[-1],B[-1]])),'stone',UP,smooth=True,rnd=.12)
        c0=np.array([.05,h*.56]); e=.31 if fine else .50; zs=np.linspace(.12,h*.985,30); rim=Polygon(np.r_[[(edge(z)[0],z) for z in zs],[(edge(z)[1],z) for z in zs[::-1]]]).buffer(-.10); hexa=lambda c,f:c+np.c_[np.cos(np.arange(6)*np.pi/3+np.pi/6),np.sin(np.arange(6)*np.pi/3+np.pi/6)]*e*f*(1+.10*min(np.linalg.norm(c-c0),3.))
        def plate(P,up,mat='stone',rn=.5):
            C=P.mean(0); I_=C+(P-C)*(1-.035/max(.1,np.abs(P-C).max())); o=np.array([(x,front(x,z)+.01,z) for x,z in P]); i=np.array([(x,front(x,z)-up,z) for x,z in I_]); V=q(np.r_[o,i]); N_=len(P); g.add(V,[[j,(j+1)%N_,N_+(j+1)%N_,N_+j] for j in range(N_)]+[[N_+j for j in range(N_)]],None,I[mat],rn)
        for i in range(-8,9):
            for j in range(-10,10):
                c=c0+np.array([(i+(j%2)/2)*3**.5,j*1.5])*e*1.12; v=c-c0; l=np.linalg.norm(v); c=c0+v*(1+.055*l); P=Polygon(hexa(c,.90)).intersection(rim)
                if l<.78 or P.is_empty or P.geom_type!='Polygon' or P.area<.05: continue
                P=np.array(P.simplify(.02).exterior.coords)[:-1]; P=P if area(P)>0 else P[::-1]; c=P.mean(0)
                plate(P,.045,rn=float(r.uniform(.1,.3)))
                if fine: plate(c+(P-c)*.66,.075,rn=float(r.uniform(.3,.5)))
        f=np.linspace(0,2*np.pi,17)[:-1]; plate(c0+np.c_[np.cos(f),np.sin(f)*.86]*.66,.05,rn=.35); sq=np.array([(-1,-1),(1,-1),(1,1),(-1,1)]); plate(c0+sq*.34,.085,rn=.15)
        if fine: [plate(c0+np.array([x,z])*.15+sq*[.062,.05],.105,rn=.6) for x in(-1.4,-.47,.47,1.4) for z in(-1.4,-.47,.47,1.4)]
        out.append(S)
    return out[0],out[1],[]
def mirror_stone(r=1.15,h=2.7):
    """a rough boulder with a round polished mirror of stone set in its face, ringed with two bands of signs"""
    from works import boulders
    F,N,_=boulders([[0,.75,-.1,3.0,1.6,h,8]],seed=6)
    for S,fine in((F,0),(N,1)):
        g=S.g('b'); W=frame((0,-.02,r+.35),(1,0,0),(0,0,1),(0,-1,0)); m=M(); lathe(m,[(r,-.35),(r,.0),(r*.97,.05),(r*.88,.05),(r*.86,.02),(r*.62,.02),(r*.60,.05),(r*.46,.05),(r*.44,.02)],28,I['granite'],smooth=False)
        if fine:
            for n,a,b in((24,.75,.14),(12,.53,.09)): [box(m,(0,0,0),(b*.5*r,b*r,.03),0,I['stone'],T=T((np.cos(q)*a*r,np.sin(q)*a*r,.03 if n==24 else .06),rz=q)) for q in np.arange(n)*2*np.pi/n]
        g.merge(m,W); box(g,(0,-.10,.12),(r*1.9,.9,.5),0,I['stone'])
    return F,N,[]
def _hexring(g,W,P,b,d,mat):
    """closed ring of square bars in the plane across the way W runs"""
    P=np.asarray(P,float)
    for p,q in zip(P,np.roll(P,-1,0)): l=np.linalg.norm(q-p); u=(q-p)/l; box(g,(0,0,0),(b,l+d*.5,d),0,I[mat],T=W@frame((0,*((p+q)/2)),(1,0,0),(0,*u),(0,-u[1],u[0])))
HEXAGON=((-.36,3.04),(.36,3.04),(1.56,2.22),(1.84,1.80),(1.84,.62),(1.06,-.28),(-1.06,-.28),(-1.84,.62),(-1.84,1.80),(-1.56,2.22))
def hexagon_bridge(a,b,sag=4.5,n=70,w=1.72,anchor=13.):
    """footbridge hung between two points in space inside a tube of red hexagon frames, without a pier: a blue grating with a pale strip along its middle, cables outside the frames, a pair of red posts with a hexagon on top at each end"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.hypot(*(b-a)[:2]); d=(b-a)*[1,1,0]/L; N=np.array([-d[1],d[0],0.]); c=lambda u:a+(b-a)*u-[0,0,sag*4*u*(1-u)]; out=[]; red='orangered'
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); m=n if fine else n//2; u=np.linspace(0,1,m+1); C=np.array([c(t) for t in u]); NN=np.broadcast_to(N,C.shape); slab(g,C-[0,0,.02],NN,w,.10,'steel'); face(g,np.stack([C+N*w/2,C-N*w/2],1),'blue',UP); face(g,np.stack([C+N*.26+[0,0,.012],C-N*.26+[0,0,.012]],1),'steel')
        U=np.linspace(.5/n,1-.5/n,n)
        for i,t in enumerate(U):
            if not fine and i%2: continue
            W=frame(c(t),d,N,UP); _hexring(g,W,HEXAGON,.20,.24,red)
            for s in(-1,1): box(g,(0,s*.92,1.18),(.11,.12,2.80),0,I[red],T=W)
        off=lambda y,z:C+N*y+[0,0,z]
        for s in(-1,1):
            for y,z,r,mt in((.36,3.0,.09,red),(1.02,-.24,.10,red),(1.98,1.25,.045,'steel'),(1.02,2.80,.05,'steel'),(.84,1.10,.035,'steel'),*(((.84,.80,.016,'steel'),(.84,.52,.016,'steel'),(.84,.24,.016,'steel')) if fine else ())): Q=off(s*y,z); [rod(g,p,q,r,mt,5 if fine and r>.03 else 3) for p,q in zip(Q[:-1],Q[1:])]
        for e,p in((-1,C[0]),(1,C[-1])):
            for s in(-1,1):
                W=frame(p+d*e*.8+N*s*2.5,-N,d,UP); prof=[(-.38,-1.),(.38,-1.),(.38,1.9),(.62,2.7),(.42,3.7),(-.42,3.7),(-.62,2.7),(-.38,1.9)]; _cut(g,prof,.62,I[red],T=W); box(g,(0,0,3.74),(1.0,.74,.10),0,I[red],T=W); [box(g,(0,0,z),(.9,.70,.06),0,I[red],T=W) for z in(.9,1.9)]
                q=np.arange(7)*np.pi/3+np.pi/6; R=[(W@[np.cos(k)*.42,0,4.28+np.sin(k)*.55,1])[:3] for k in q]; [rod(g,x,y,.055,red,4) for x,y in zip(R[:-1],R[1:])]
                top=(W@[0,0,3.3,1])[:3]; rod(g,top,p+d*e*anchor+N*s*3.4+[0,0,-.3],.05,'steel',5); rod(g,top,C[1 if e<0 else -2]+N*s*.80+[0,0,2.86],.045,'steel',5); rod(g,(W@[0,0,1.2,1])[:3],p+d*e*anchor*.8+N*s*3.4+[0,0,-.3],.04,'steel',5); box(g,(0,0,0),(1.3,1.3,1.2),0,I['concrete'],T=frame(p+d*e*anchor+N*s*3.4-[0,0,.3],-N,d,UP))
        out.append(S)
    return out[0],out[1],[]
def _tiled(g,x,y,z,w,d,h=.55,rib=.22,W=np.eye(4)):
    """little four-sided tiled roof on a wall pier"""
    e=np.array([(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0)]); r=max(0.,(w-d)/2)+.06; t=np.array([(-r,0,h),(r,0,h)]); A=W@T((x,y,z)); f=lambda P:np.asarray(P)@A[:3,:3].T+A[:3,3]; box(g,(0,0,-.07),(w*.86,d*.86,.14),0,I['white'],T=A)
    for i,j,p,q in((0,1,0,1),(1,2,1,1),(2,3,1,0),(3,0,0,0)):
        g.add(f([e[i],e[j],t[q],t[p]] if p!=q else [e[i],e[j],t[p]]),[[0,1,2,3] if p!=q else [0,1,2]],None,I['tile']); L=np.linalg.norm(e[j]-e[i]); 
        for s in np.arange(rib/2,L,rib): k=s/L; a=e[i]*(1-k)+e[j]*k; m=(t[p]+t[q])/2 if p==q else t[p]*(1-k)+t[q]*k; octo(g,*f([a+[0,0,.03],a+(m-a)*(min(1,2.1*min(k,1-k)) if p==q else 1)+[0,0,.03]]),.05,'tile',4)
    g.add(f([e[3],e[2],e[1],e[0]]),[[0,1,2,3]],None,I['tile']); beam(g,*f([t[0]-[.1,0,-.05],t[1]+[.1,0,.05]]),.16,.16,'tile'); [beam(g,*f([e[i]+[0,0,.05],t[k]+[0,0,.05]]),.12,.12,'tile') for i,k in((0,0),(1,1),(2,1),(3,0))]
MU=((.18,.95,.82,.95),(.82,.95,.82,.58),(.82,.58,.18,.58),(.18,.58,.18,.95),(0,.36,1,.36),(.5,.36,.5,0)); NEUNG=((.2,1,.8,1),(.8,1,.8,.82),(.8,.82,.2,.82),(.2,.82,.2,.64),(.2,.64,.8,.64),(0,.46,1,.46),(.35,.32,.65,.32),(.65,.32,.78,.16),(.78,.16,.65,0),(.65,0,.35,0),(.35,0,.22,.16),(.22,.16,.35,.32)); GYO=((.2,.95,.8,.95),(.8,.95,.74,.52),(0,.12,1,.12),(.34,.44,.34,.12),(.66,.44,.66,.12))   # strokes of the three syllables in a unit square
def painted_gate():
    """gate at the head of the footbridge: red posts under stacked painted beams, coloured boards stepping in to a name board, and a row of piers with pictures on both sides"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b')
        for s in(-1,1):
            H.ashlar(g,np.eye(4),s*2.1-.42,s*2.1+.42,-.42,.42,-.6,1.0,'granite','granite'); box(g,(s*2.1,0,3.0),(.62,.60,4.0),0,I['orangered'])
            for x,w,z0,z1,m,t in((1.52,.60,1.55,4.75,'sheetroof',.30),(1.14,.46,1.85,4.3,'white',.34),(.86,.34,2.0,3.9,'blackmetal',.38)): box(g,(s*x,0,(z0+z1)/2),(w,t,z1-z0),0,I[m])
        box(g,(0,0,3.0),(1.25,.30,1.35),0,I['yellow']); box(g,(0,0,3.0),(2.0,.44,.56),0,I['stucco'])
        for turn in(0,np.pi):
            for i,glyph in enumerate((MU,NEUNG,GYO)):
                for x0,z0,x1,z1 in glyph: p,q=np.array([x0,z0]),np.array([x1,z1]); l=np.linalg.norm(q-p)*.40; u=(q-p)/np.linalg.norm(q-p); c=((p+q)/2-.5)*.40; fine and box(g,(0,0,0),(l+.05,.04,.05),0,I['blackmetal'],T=T(rz=turn)@frame(((i-1)*.60+c[0],-.235,3.+c[1]),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
        box(g,(0,0,5.42),(5.5,.70,.86),0,I['red'])
        for z,w,h,dd in((6.22,7.2,.74,.86),(7.02,4.7,.48,.76),(7.72,3.3,.54,.70)):
            box(g,(0,0,z),(w,dd,h),0,I['patina']); [box(g,(0,0,z+s*h*.46),(w+.05,dd+.05,.06),0,I['edgewhite']) for s in(-1,1)]
            for e in(-1,1):   # scrolls of cloud between red lozenges
                W=T(rz=0 if e<0 else np.pi); y_=-dd/2-.015; n=max(3,int(w/.62)); [box(g,(0,0,0),(h*.40,h*.40,.03),0,I['orangered'],T=W@frame((s*(w/2-.34),y_,z),(.7071,0,.7071),(-.7071,0,.7071),(0,-1,0))) for s in(-1,1)]
                for k in range(n): m=M(); u=(k+.5)/n*(w-1.3)-(w-1.3)/2; lathe(m,[(h*.27,0),(h*.27,.02)],10,I['edgewhite']); lathe(m,[(h*.18,.02),(h*.18,.03)],10,I['green' if k%2 else 'patina']); lathe(m,[(h*.08,.03),(h*.08,.04)],8,I['orangered' if k%3==1 else 'edgewhite']); g.merge(m,W@frame((u,y_+.012,z+h*.10*(-1)**k),(1,0,0),(0,0,1),(0,-1,0)))
        [box(g,(s*1.15,0,6.72),(.34,.5,.30),0,I['red']) for s in(-1,1)]; box(g,(0,0,7.36),(.6,.45,.24),0,I['red'])
        for e in(-1,1):
            W=T(rz=0 if e<0 else np.pi); m=M(); lathe(m,[(.26,0),(.26,.02)],16,I['white']); lathe(m,[(.11,.02),(.11,.03)],12,I['orangered'],c=(0,.10,0)); lathe(m,[(.11,.02),(.11,.03)],12,I['blue'],c=(0,-.10,0)); g.merge(m,W@frame((0,-.355,5.42),(1,0,0),(0,0,1),(0,-1,0))); [box(g,(s*(.95+.55*k),-.36,5.42+.10*(-1)**k),(.40,.03,.12),0,I['white'],T=W) for s in(-1,1) for k in range(3)]
        for s in(-1,1):
            for k,(x,y,w,h,c) in enumerate(((3.55,.15,1.15,3.3,'navy'),(5.1,.45,1.05,2.75,'orangered'),(6.45,.95,.92,2.35,'yellow'),(7.6,1.6,.80,2.0,'white'))):
                A=T((s*x,y,0),rz=s*(.10+.14*k)); box(g,(0,0,.1),(w+.3,1.0,.5),0,I['granite'],T=A); box(g,(0,0,.35+h*.16),(w,.72,h*.32),0,I['mosaic'],T=A); box(g,(0,0,.35+h*.66),(w,.72,h*.68),0,I[c],T=A); box(g,(0,0,h+.42),(w+.16,.88,.16),0,I['white'],T=A); _tiled(g,0,0,h+.58,w+.75,1.45,.48,.24 if fine else .5,A)
                for e in(-1,1):   # hills under a red sun
                    D=A@T(rz=0 if e<0 else np.pi); y_=-.372; q=np.array([(-.42,0),(-.12,.5),(.02,.28),(.2,.62),(.42,0)])*[w,h*.42]+[0,h*.34+.36]; g.add(np.c_[q[:,0],np.full(5,y_),q[:,1]]@D[:3,:3].T+D[:3,3],[[0,4,3],[0,3,2],[0,2,1]],None,I['patina' if c!='white' else 'leaf'],.5); m=M(); lathe(m,[(w*.12,0),(w*.12,.01)],10,I['orangered' if c!='orangered' else 'white']); g.merge(m,D@frame((w*.22,y_,h*.80+.2),(1,0,0),(0,0,1),(0,-1,0)))
        out.append(S)
    return out[0],out[1],[]
def gilded_pavilion(h=7.2,w=5.2,col=2.5,over=1.25,mat='goldleaf'):
    """gilded square pavilion held up on a single round column"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); a=w/2; m=I[mat]; lathe(g,[(.52,-2.),(.50,h-1.4)],14,I['concrete'],cap=False); lathe(g,[(.60,h-1.5),(1.1,h-.7),(1.9,h-.36)],14,m); box(g,(0,0,h-.18),(w,w,.36),0,m); box(g,(0,0,h+.03),(w-.3,w-.3,.06),0,I['pine'])
        for k in range(4):
            W=T(rz=k*np.pi/2); [box(g,(x,-a+.35,h-.45),(.16,.9,.22),0,m,T=W) for x in np.linspace(-a+.2,a-.2,7)]; c=a-.62; lathe(q:=M(),[(.17,h),(.15,h+col)],10,m,c=(-c,-c,0),cap=False); g.merge(q,W); box(g,(0,-c,h+col-.12),(2*c,.20,.30),0,m,T=W); box(g,(0,-c,h+col+.16),(2*c+.5,.26,.14),0,m,T=W)
            for z in(.26,.62,.98): box(g,(0,-a+.12,h+z),(w-.1,.09,.08),0,m,T=W)
            for x in np.linspace(-a+.12,a-.12,13 if fine else 7): box(g,(x,-a+.12,h+.5),(.08,.08,1.0),0,m,T=W)
            if fine: [_cut(g,np.array([(-.5,0),(.5,0),(.36,.34),(-.36,.34)]),.10,m,T=W@T((x,-c,h+col+.24))) for x in(-1.1,0,1.1)]
            # roof: a hollow slope with lifted corners and round ribs down it
            n,l=9,7; u=np.linspace(-1,1,n); v=np.linspace(0,1,l); e=c+over; rise=2.05; G=np.array([[(e*x*(1-t),-e*(1-t)*(1+.05*abs(x)**3),h+col+.10+rise*t**1.35+.34*abs(x)**3*(1-t)**2) for x in u] for t in v]); face(g,G@W[:3,:3].T,mat,W[:3,:3]@[0,-.4,1]); face(g,(G-[0,0,.13])@W[:3,:3].T,mat,-UP)
            Q=lambda x,t:W[:3,:3]@np.array([x,-e*(1-t)*(1+.05*min(1,abs(x)/(e*(1-t)+1e-6))**3),h+col+.14+rise*t**1.35+.34*min(1,abs(x)/(e*(1-t)+1e-6))**3*(1-t)**2])
            for x in np.arange(-e+.18,e,.30 if fine else .6):
                t1=1-abs(x)/e; t=np.linspace(0,max(.02,t1-.02),5 if fine else 3); P=[Q(x,s) for s in t]; [rod(g,p,q,.055,mat,4) for p,q in zip(P[:-1],P[1:])]
            t=np.linspace(0,.98,6); P=[W[:3,:3]@np.array([-e*(1-s),-e*(1-s)*1.05,h+col+.24+rise*s**1.35+.34*(1-s)**2]) for s in t]; [rod(g,p,q,.10,mat,5) for p,q in zip(P[:-1],P[1:])]
        z=h+col+.1+rise; lathe(g,[(.34,-.1),(.40,.08),(.16,.22),(.34,.42),(.30,.62),(.10,.78),(.14,.90),(.02,1.25)],10,m,c=(0,0,z)); out.append(S)
    return out[0],out[1],[]
class _Field:
    """distance field put together from soft balls"""
    def __init__(s,lo,hi,h): s.lo=np.array(lo,float); n=[int(np.ceil((b-a)/h))+1 for a,b in zip(lo,hi)]; s.h=np.array([h]*3); s.X=np.meshgrid(*[a+h*np.arange(k) for a,k in zip(lo,n)],indexing='ij'); s.d=np.full(n,9.)
    def ell(s,c,r,rz=0.,ry=0.):
        r=np.broadcast_to(np.array(r,float),3); P=[a-b for a,b in zip(s.X,c)]; ca,sa=np.cos(rz),np.sin(rz); x,y=P[0]*ca+P[1]*sa,-P[0]*sa+P[1]*ca; cb,sb=np.cos(ry),np.sin(ry); y,z=y*cb+P[2]*sb,-y*sb+P[2]*cb; return (np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)-1)*r.min()
    def add(s,e,k): h_=np.clip(.5+.5*(s.d-e)/k,0,1); s.d=s.d*(1-h_)+e*h_-k*h_*(1-h_)
    def cut(s,e,k): e=-e; h_=np.clip(.5-.5*(s.d-e)/k,0,1); s.d=s.d*(1-h_)+e*h_+k*h_*(1-h_)
def _plates(f,seeds,mask,depth,width):
    """cut the joints between plates into a distance field: the plates are the cells nearest to each seed"""
    P=np.stack(f.X,-1)[mask]; D=np.sort(np.linalg.norm(P[:,None]-np.asarray(seeds,float)[None],axis=2),axis=1); f.d[mask]+=depth*np.exp(-((D[:,1]-D[:,0])/width)**2)
def golden_turtle(k=1.,pool=12.6):
    """golden turtle on a round blue floor: heavy raised head with a beak, creased neck, plated shell, and eggs breaking open before it"""
    from landmarks import solid
    f=_Field((-5.8,-8.6,-.4),(5.8,6.6,6.4),.105); X,Y,Z=f.X; f.d=f.ell((0,1.1,.9),(3.9,4.9,2.0)); f.cut(f.ell((0,1.1,-1.3),(6.4,7,1.4)),.3)
    near=lambda s:np.abs(f.d)<s; r=np.random.default_rng(3)
    row=[(0,y,2.8) for y in(-2.5,-.8,.9,2.6,4.2)]+[(s*2.0,y,2.2) for s in(-1,1) for y in(-1.7,.2,2.1,3.9)]+[(3.75*np.cos(a),1.1+4.75*np.sin(a),1.0) for a in np.arange(20)*np.pi/10]
    _plates(f,row,near(.6)&(Z>.75),.17,.13)
    for y,z,q in((-3.0,1.35,(1.85,1.8,1.35)),(-4.2,2.2,(1.62,1.45,1.45)),(-5.05,3.2,(1.46,1.28,1.45))): f.add(f.ell((0,y,z),q,0,-.6),.55)
    s_=-.70*(Y+3.4)+.71*(Z-1.5); w=near(.7)&(Y<-3.5)&(s_>-.2)&(s_<2.75); f.d[w]+=(.05*np.sin(s_*15.)+.028*np.sin(np.arctan2(X,.7*(Y+4.6)+.7*(Z-2.6))*17+np.floor(s_*2.4)*1.5))[w]*np.clip((2.75-s_[w])/.5,0,1)
    f.add(f.ell((0,-6.0,4.45),(1.42,1.75,1.24),0,-.12),.40); f.add(f.ell((0,-7.05,4.02),(1.14,1.05,.92)),.5); f.add(f.ell((0,-7.80,4.12),(.50,.42,.50)),.35)
    for s in(-1,1): f.add(f.ell((s*1.02,-6.75,4.92),(.42,.52,.42)),.14); f.cut(f.ell((s*.20,-8.22,4.38),.09),.05)
    n_=r.normal(size=(34,3)); n_/=np.linalg.norm(n_,axis=1)[:,None]; _plates(f,n_*[1.42,1.75,1.24]+[0,-6.,4.45],near(.5)&(Y<-5.1)&(Y>-7.1)&(Z>4.1),.085,.09)
    m_=near(.5)&(Y<-6.1); f.d[m_]+=.13*np.exp(-((Z[m_]-(3.84-.10*(Y[m_]+7.6)))/.065)**2)
    for s in(-1,1):
        f.add(f.ell((s*3.5,-2.9,.62),(2.5,1.05,.50),s*.62),.4); f.add(f.ell((s*2.7,4.9,.45),(1.6,.85,.36),-s*.75),.3)
    q=np.c_[r.uniform(-5.6,5.6,90),r.uniform(-5.2,-1.2,90),r.uniform(.3,1.1,90)]; _plates(f,q,near(.4)&(np.abs(X)>2.0)&(Y<-1.4)&(Z<1.3),.07,.08); f.add(f.ell((0,6.1,.45),(.35,.6,.25)),.25); out=[]
    for fine,tris in((False,2600),(True,16000)):
        S=H.Scene(); g=S.g('far'); m=solid(f,None,'goldleaf',tris); _turn(m,0); g.merge(m,np.diag([k,k,k,1.])); _disc(g,pool,-.5,.06,'sheetroof',rnd=.035); _disc(g,pool+.35,-.8,.10,'granite',hole=pool)
        for s in(-1,1): _ball(g,(s*1.28*k,-6.92*k,4.97*k),.26*k,'blackmetal',(.62,1,1),10)
        for x,y,q in((3.7,-6.9,1.25),(6.4,-5.0,1.5),(-4.6,-6.6,1.2)):
            n=18 if fine else 10; _ball(g,(x,y,q*.96),q,'white',(.95,.95,1.04),n)
            a=np.array([.10,-.80,.62]); a/=np.linalg.norm(a); b=np.cross(UP,a); b/=np.linalg.norm(b); W=frame((x,y,q*.96),b,np.cross(a,b),a)
            t=np.arange(14)*np.pi/7; u=np.where(np.arange(14)%2,.44,.62)*(1+.12*np.sin(t*3)); R=np.c_[np.cos(t)*np.sin(u),np.sin(t)*np.sin(u),np.cos(u)]*q*1.035; g.add((np.r_[R,[(0,0,q*1.03)]])@W[:3,:3].T+W[:3,3],[[c,(c+1)%14,14] for c in range(14)],None,I['dark'],.5)   # broken opening
            at=lambda px,py,z:(W@[px*q,py*q,z*q,1])[:3]; _ball(g,at(0,.18,1.06),q*.30,'goldleaf',(1,1.05,.85),12 if fine else 8); _ball(g,at(0,-.06,1.26),q*.19,'goldleaf',(1,1.1,.9),10 if fine else 6)
            for e in(-1,1): [rod(g,A_,B_,q*.095,'goldleaf',6) for A_,B_ in((at(e*.18,.05,1.08),at(e*.46,-.10,1.0)),(at(e*.46,-.10,1.0),at(e*.62,-.42,.80)))]
            if fine:
                for v in range(7):
                    p=t[v*2+1]; L=[]
                    for c in range(4): z_=.60+c*.17; p+=r.uniform(-.22,.22); L.append((W@[*(np.array([np.cos(p)*np.sin(z_),np.sin(p)*np.sin(z_),np.cos(z_)])*q*1.0),1])[:3])
                    [rod(g,A_,B_,.018,'dark',3) for A_,B_ in zip(L[:-1],L[1:])]
        out.append(S)
    return out[0],out[1],[]
def zodiac_ring(r=9.8,n=12):
    """round paved court with twelve seated animal figures of stone about a small tree"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,0),(N,1)):
        g=S.g('b'); _disc(g,r,-.8,.05,'granite'); _disc(g,r*.93,.05,.07,'court'); _disc(g,r*.42,.07,.09,'blockpaver'); _disc(g,r*.27,.09,.11,'granite'); _disc(g,r*.16,.11,.13,'blacksand')
        for i in range(n):
            q=i*2*np.pi/n+.2; W=T((np.cos(q)*r*.60,np.sin(q)*r*.60,.09),rz=q+np.pi/2); box(g,(0,0,.28),(.86,.86,.56),0,I['blacksand'],T=W); m=M(); e=1+.10*np.sin(i*2.4); k=10 if fine else 6
            _ball(m,(0,.06,.92),.38,'blacksand',(.95,.9,1.15),k); _ball(m,(0,-.06,1.50*e),.23,'blacksand',(1,1.1,1),k); _ball(m,(0,-.27,1.44*e),.12,'blacksand',(.9,1.3,.8),k); [_ball(m,(s*.14,0,1.70*e),.07,'blacksand',(.7,.6,1.2+.8*(i%3)),6) for s in(-1,1)]; [box(m,(s*.17,-.28,.72),(.14,.18,.42),0,I['blacksand']) for s in(-1,1)]; g.merge(m,W)
    return F,N,[]
def star_court(r=12.6,posts=9,a0=-.4,a1=3.3):
    """round court paved in five colours round a dark disc, an arc of red posts with a beam behind it"""
    F,N=H.Scene(),H.Scene()
    for S,fine in((F,0),(N,1)):
        g=S.g('b'); _disc(g,r,-.8,.05,'granite'); C=('yellow','sheetroof','orangered','white','darktile'); R=r*.80; f=np.arange(10)*np.pi/5
        P=np.c_[np.cos(f),np.sin(f)]*np.where(np.arange(10)%2,R*.52,R)[:,None]
        for i in range(5): j=2*i; q=np.array([P[(j-1)%10],P[j],P[(j+1)%10],(0,0)]); g.add(np.c_[q,np.full(4,.062)],[[0,1,2,3]],None,I[C[i]],.4)
        for i in range(5): j=2*i+1; q=np.array([P[j],P[(j+1)%10],np.array([np.cos(f[j]),np.sin(f[j])])*R,P[(j-1)%10]]); g.add(np.c_[q,np.full(4,.058)],[[0,2,1],[0,3,2]],None,I['paletile'],.5)
        _disc(g,R*.34,.05,.075,'darktile',28); _disc(g,R*.22,.075,.085,'steel',24); q=np.linspace(a0,a1,posts); X=np.c_[np.cos(q),np.sin(q)]*(r-.7)
        for x,y in X: lathe(g,[(.30,0),(.30,.5)],8,I['granite'],c=(x,y,0)); lathe(g,[(.20,.5),(.18,4.2)],8 if fine else 5,I['orangered'],c=(x,y,0)); box(g,(x,y,4.28),(.6,.6,.2),0,I['orangered'])
        [beam(g,(*p,4.46),(*o,4.46),.26,.26,'white') for p,o in zip(X[:-1],X[1:])]
    return F,N,[]
def bear_head(k=1.):
    """hollow blue bear's head with an open mouth, stars painted on its brow"""
    from landmarks import solid
    f=_Field((-4.4,-5.4,-.6),(4.4,3.8,7.2),.14); f.d=f.ell((0,0,2.9),(3.7,3.2,3.3)); f.add(f.ell((0,-2.7,2.2),(1.9,1.7,1.35)),.7); f.add(f.ell((0,-2.4,.75),(1.7,1.6,.6)),.4); f.add(f.ell((0,-4.1,2.9),(.62,.42,.38)),.12); f.add(f.ell((0,.4,.4),(3.9,3.3,1.2)),.6)
    for s in(-1,1): f.add(f.ell((s*2.7,.1,5.5),(.95,.55,.95)),.25); f.cut(f.ell((s*2.7,-.55,5.5),(.55,.35,.55)),.1); f.add(f.ell((s*1.25,-2.75,4.0),(.55,.4,.35)),.2)
    f.cut(f.ell((0,-3.5,1.55),(1.35,2.4,.62)),.12); out=[]
    for fine,tris in((False,1300),(True,5000)):
        S=H.Scene(); g=S.g('far'); m=solid(f,None,'navy',tris); _turn(m,0); g.merge(m,np.diag([k,k,k,1.])); [_ball(g,(s*1.18*k,-3.18*k,3.86*k),.20*k,'white',n=8) for s in(-1,1)]; [_ball(g,(s*1.18*k,-3.34*k,3.86*k),.10*k,'blackmetal',n=8) for s in(-1,1)]
        for x in(-.95,-.55,.55,.95): lathe(g,[(.02,1.35),(.13,2.05)],6,I['white'],c=(x*k,(-3.7+.9*(abs(x)>.8)*.5)*k,0))
        for x,z,c,r_ in((1.6,5.0,'orangered',.55),(-.9,5.5,'yellow',.36),(-2.2,3.5,'white',.30)):
            y=-3.2*np.sqrt(max(.05,1-(x/3.7)**2-((z-2.9)/3.3)**2))-.06; n_=np.array([x/3.7**2,y/3.2**2,(z-2.9)/3.3**2]); n_/=np.linalg.norm(n_); a=np.cross(UP,n_); a/=np.linalg.norm(a); W=frame(np.array([x,y,z])*k,a,np.cross(n_,a),n_); t=np.arange(12)*np.pi/6; q=np.c_[np.cos(t),np.sin(t)]*(np.where(np.arange(12)%2,r_*.42,r_)[:,None]); m=M(); m.add(np.r_[np.c_[q,np.zeros(12)],[(0,0,.08)]],[[i,(i+1)%12,12] for i in range(12)],None,I[c],.5); g.merge(m,W)
        out.append(S)
    return out[0],out[1],[]
def arch_walk(l=34.,w=2.6,rise=6.2,tower=(3.6,-7.,4.4)):
    """footbridge carried by two white tubes that lean together over it, ending at a lift tower of green glass. tower: [distance from the end, foot, top]"""
    S=H.Scene(); g=S.g('b'); a=l/2; X=np.linspace(-a,a,25); C=np.c_[X,X*0,X*0]; slab(g,C,np.tile([0,1.,0],(25,1)),w,.22,'pine','white'); P=lambda x,s:np.c_[x,s*(w/2+.9-1.3*(1-(x/a)**2)),rise*(1-(x/a)**2)-.4]
    for s in(-1,1):
        A=P(X,s); [rod(g,p,q,.17,'white',7) for p,q in zip(A[:-1],A[1:])]; E=C+[0,s*(w/2-.05),0]; [rod(g,p,q,.05,'white',4) for p,q in zip(A[2:-2:2],E[2:-2:2])]
        for h in(.45,.8,1.1): [rod(g,p,q,.03,'white',4) for p,q in zip(E[:-1:4]+[0,0,h],E[4::4]+[0,0,h])]
        [rod(g,p,p+[0,0,1.1],.035,'white',4) for p in E[::2]]
    [rod(g,p,q,.08,'white',5) for p,q in zip(P(X,-1)[5:20:2],P(X,1)[5:20:2])]; box(g,(-a-.8,0,-1.7),(2.6,w+3.,3.),0,I['concrete'])
    d,z0,z1=tower; x0=a+d; box(g,(a+d/2-.5,0,-.12),(d-.6,w,.24),0,I['white']); box(g,(x0,0,(z0+z1)/2),(3.0,3.0,z1-z0),0,I['curtainglass']); [box(g,(x0+x*1.55,y*1.55,(z0+z1)/2),(.18,.18,z1-z0+.2),0,I['greendk']) for x in(-1,1) for y in(-1,1)]
    for z in np.arange(z0+.2,z1+.1,1.9): [box(g,(x0,y*1.55,z),(3.1,.14,.16),0,I['greendk']) for y in(-1,1)]; [box(g,(x0+x*1.55,0,z),(.14,3.1,.16),0,I['greendk']) for x in(-1,1)]
    box(g,(x0,0,z1+.12),(3.6,3.6,.24),0,I['greendk']); return S,None,[]
def rattan_walk(path=((-33,0,0),(33,0,0)),w=3.4,h=2.7,step=3.):
    """long arbour under climbing plants, following a path of points on the ground"""
    S=H.Scene(); g=S.g('b'); p=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]; n=int(L[-1]/step)*3; q=np.linspace(0,L[-1],n+1); C=np.stack([np.interp(q,L,p[:,i]) for i in range(3)],1); d=np.gradient(C[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0],d[:,0]*0]; off=lambda y,z:C+N*y+[0,0,z]
    for i in range(0,n+1,3): [rod(g,C[i]+N[i]*s*w/2-[0,0,.3],C[i]+N[i]*s*w/2+[0,0,h],.09,'pine',5) for s in(-1,1)]; beam(g,C[i]-N[i]*(w/2+.4)+[0,0,h],C[i]+N[i]*(w/2+.4)+[0,0,h],.12,.16,'pine')
    for y in(-w/2,0,w/2): Q=off(y,h+.14); [beam(g,a,b,.10,.12,'pine') for a,b in zip(Q[:-3:3],Q[3::3])]
    return S,None,[]
def flower_rows(rows,w=1.7,h=.8,mats=('bloomp','bloomr')):
    """long low mounds in flower. rows: [x, y, z, x, y, z] of each"""
    from sights import tuft
    S=H.Scene(); r=np.random.default_rng(9)
    for k in dict.fromkeys(mats):
        m=M(); [tuft(m,(*(r.uniform(-.62,.62,2)*[1,w/1.3]),h*r.uniform(.15,.62)),.30,'leaf2',r) for _ in range(26)]; [tuft(m,(*(r.uniform(-.62,.62,2)*[1,w/1.3]),h*r.uniform(.62,1.)),.30,k,r) for _ in range(44)]; S.lib['row_'+k]=('m',m)
    for i,q in enumerate(rows):
        a,b=np.array(q[:3],float),np.array(q[3:],float); l=np.linalg.norm(b-a); d=(b-a)/l; an=np.arctan2(d[1],d[0]); S.put('row_'+mats[i%len(mats)],[T(a+(b-a)*(u+.5)/int(l/1.15),rz=an+np.pi*(r.random()<.5),s=float(r.uniform(.9,1.1))) for u in range(int(l/1.15))])
    return S,None,[]
def steel_board(w=3.6,h=2.6):
    """dark steel notice board in three leaves"""
    S=H.Scene(); g=S.g('b')
    for i in range(3 if w>2 else 1): k=w/(3 if w>2 else 1); x=(i+.5)*k-w/2; box(g,(x,0,h/2-.1),(k-.05,.16,h+.2),0,I['blackmetal']); [box(g,(x,-.09,z),(k*.5,.02,.10),0,I['steel']) for z in np.arange(h*.35,h*.9,.42)]
    return S,None,[]
def gilt_finials(at,tips=()):
    """gilded ornaments on a roof. at: [x, y, z] of the flame-shaped ones that end the ridge, tips: [x, y, z, turn] of the caps on its corners"""
    S=H.Scene(); g=S.g('b'); q=I['goldleaf']
    for x,y,z in at:
        s=1 if x>0 else -1; lathe(g,[(.30,-.3),(.34,.05),(.20,.20)],10,q,c=(x,y,z)); _cut(g,np.array([(-.34,.15),(.30,.15),(.46,.55),(.40,.92),(.62,1.20),(.34,1.16),(.22,1.62),(.02,1.24),(-.16,1.40),(-.14,.98),(-.38,.80),(-.26,.48)])*[s,1] if s>0 else (np.array([(-.34,.15),(.30,.15),(.46,.55),(.40,.92),(.62,1.20),(.34,1.16),(.22,1.62),(.02,1.24),(-.16,1.40),(-.14,.98),(-.38,.80),(-.26,.48)])*[-1,1])[::-1],.26,q,T=T((x,y,z)))
    for x,y,z,a in tips: rod(g,(x-np.cos(a)*.45,y-np.sin(a)*.45,z-.08),(x+np.cos(a)*.12,y+np.sin(a)*.12,z+.06),.13,'goldleaf',7)
    return S,None,[]
def thatch_walk(path,w=2.6,h=2.35,step=3.2,deck=.35):
    """boarded walk along a road under a long roof of straw, with a rail of round poles on both sides. path: points on the ground"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); p=np.asarray(path,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]; n=max(2,int(L[-1]/step)); q=np.linspace(0,L[-1],n+1); C=np.stack([np.interp(q,L,p[:,i]) for i in range(3)],1); d=np.gradient(C[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0],d[:,0]*0]; off=lambda y,z:C+N*y+[0,0,z]; slab(g,off(0,deck),N,w,.14,'pine','pine')
        for i in range(0,n+1): [rod(g,C[i]+N[i]*s*w/2-[0,0,.5],C[i]+N[i]*s*w/2+[0,0,h+deck],.075,'timber',5 if fine else 3) for s in(-1,1)]
        for s in(-1,1): [rod(g,a,b,.045,'timber',4 if fine else 3) for z in((.45,.80,1.12) if fine else (1.12,)) for a,b in zip(off(s*w/2,deck+z)[:-1],off(s*w/2,deck+z)[1:])]
        e=w/2+.55; G=np.stack([off(y,deck+h+z) for y,z in((-e,-.22),(-e,.02),(-e*.5,.38),(0,.62),(e*.5,.38),(e,.02),(e,-.22))]); face(g,G,'thatch',UP,smooth=True); face(g,np.stack([G[0],G[-1]]),'thatch',-UP); [g.add(G[:,i],[[*range(7)][::k]],None,I['thatch'],.5) for i,k in((0,1),(-1,-1))]; out.append(S)
    return out[0],out[1],[]
def hedge_rows(paths,w=.85,h=1.7,mat='lawn'):
    """clipped hedges along lines on the ground. paths: lists of [x, y, z]"""
    S=H.Scene(); g=S.g('b')
    for q in paths:
        P=np.array(q,float); d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0],d[:,0]*0]; G=np.stack([P+N*y+[0,0,z] for y,z in((-w/2,-.4),(-w*.46,h*.93),(-w*.30,h),(w*.30,h),(w*.46,h*.93),(w/2,-.4))]); face(g,G,mat,UP); [g.add(G[:,i],[[*range(6)][::k]],None,I[mat],.5) for i,k in((0,1),(-1,-1))]
    return S,None,[]
def tiled_windmill(r=4.6,h=9.5):
    """round white building tapering to a tiled cap, with four lattice sails"""
    S=H.Scene(); g=S.g('b'); lathe(g,[(r,-1.5),(r*.97,.2),(r*.72,h)],16,I['white']); lathe(g,[(r*.88,h-.1),(r*.80,h+.3),(r*.45,h+2.),(.05,h+3.2)],16,I['orangered'])
    for z,k in((1.2,.93),(4.2,.86),(7.,.79)): [box(g,(0,0,0),(.25,1.0,1.3),0,I['glass'],T=T((np.cos(a)*r*k,np.sin(a)*r*k,z+.6),rz=a)) for a in np.arange(8)*np.pi/4]
    c=np.array([0,-r*.72-.9,h-.4]); rod(g,c+[0,1.6,0],c,.22,'timber',6)
    for a in np.arange(4)*np.pi/2+.4: u=np.array([np.cos(a),0,np.sin(a)]); v=np.array([-np.sin(a),0,np.cos(a)]); rod(g,c,c+u*5.6,.09,'timber',4); [rod(g,c+u*l,c+u*l+v*1.3,.04,'timber',3) for l in np.arange(1.2,5.7,.75)]; rod(g,c+u*1.2+v*1.3,c+u*5.6+v*1.3,.05,'timber',3)
    return S,None,[]
def tiled_parapet(line,h=.70,t=.46,stones='fieldstone'):
    """low wall of rough stones under a ridge of tiles along the edge of a raised court. line: [x, y, z of the foot]"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); P=np.array(line,float); d=np.gradient(P[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0],d[:,0]*0]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; off=lambda y,z:P+N*y+[0,0,z]
        for s in(-1,1):
            Q=np.stack([off(s*t/2,-.3),off(s*t/2,h)]); face(g,Q,stones,s*N[:-1],uv=np.stack([np.c_[L,Q[0][:,2]],np.c_[L,Q[1][:,2]]])); face(g,np.stack([off(s*(t/2+.24),h-.02),off(0,h+.30)]),'tile',UP+s*N[:-1]); face(g,np.stack([off(s*(t/2+.24),h-.02),off(0,h-.02)]),'plaster',-UP)
            for a,b,l0,l1,m in zip(P[:-1],P[1:],L[:-1],L[1:],N):
                for k in np.arange(.15,l1-l0,.30 if fine else .9): c=a+(b-a)*k/(l1-l0); octo(g,c+m*s*(t/2+.27)+[0,0,h+.01],c+m*s*.04+[0,0,h+.33],.07 if fine else .10,'tile',5 if fine else 4)
        [beam(g,a,b,.20,.20,'tile') for a,b in zip(off(0,h+.36)[:-1],off(0,h+.36)[1:])]; out.append(S)
    return out[0],out[1],[]
def theme_hall(w=54.,d=29.,h=12.,back=5.,south=42.):
    """glass and stone exhibition hall two storeys high towards the square and one towards the garden. Its north part has a row of tall round columns and yellow panels, its south part is the base of a tiled hall with red posts. x runs along the square front, y = 0 is that front"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); b=lambda x0,x1,y0,y1,z0,z1,m:box(g,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),0,I[m]); w1=w/2; x1=w1; x0=-w1   # north part
        b(x0,x1,.9,d,-1.5,h-.9,'slate'); b(x0-.8,x1+.8,-1.6,d+.8,h-.9,h-.25,'white'); b(x0-.4,x1+.4,-1.2,d+.4,h-.25,h,'panel')
        n=14; xs=np.linspace(x0+1.6,x1-1.6,n)
        for i,x in enumerate(xs): lathe(g,[(.62,-1.),(.62,.35),(.50,.45),(.46,h-1.9),(.62,h-1.6),(.74,h-1.35),(.74,h-.9)],14 if fine else 8,I['marble'],c=(x,-.55,0),cap=False)
        for i,(p,q) in enumerate(zip(xs[:-1],xs[1:])):
            c=(p+q)/2; L=q-p-1.2; pan='yellow' if i%3==1 else 'curtainglass'; b(c-L/2,c+L/2,.72,.95,5.0,h-1.3,pan); b(c-L/2,c+L/2,.70,.95,.2,4.4,'glass'); fine and [b(c+u*L/3-.04,c+u*L/3+.04,.62,.75,.2,h-1.3,'steel') for u in(-.5,.5)]; b(c-L/2-.3,c+L/2+.3,.55,.95,4.4,5.0,'white')
        b(x0+16.5,x0+28.5,-5.2,.8,4.3,5.0,'white'); [lathe(g,[(.34,-1.),(.34,4.3)],12,I['concrete'],c=(x0+x,-4.6,0)) for x in(17.4,27.6)]; b(x0+17,x0+28,-5.6,.5,-.8,.06,'slab'); b(x0+18,x0+27,-.3,-.1,3.2,4.0,'dark'); [b(x0+x-.05,x0+x+.05,-.3,-.18,.1,3.2,'steel') for x in(18,20.2,22.5,24.8,27)]
        for p,q,y0,y1 in((-19,-7,6,16),(-1,11,6,16)): b(p-.4,q+.4,y0-.4,y1+.4,h,h+.55,'white'); [b(p+(q-p)*i/6+.08,p+(q-p)*(i+1)/6-.08,y0+(y1-y0)*j/3+.08,y0+(y1-y0)*(j+1)/3-.08,h+.5,h+.66,'slateblue') for i in range(6) for j in range(3)]
        [b(x,x+2.2,19,21.4,h,h+1.4,'panel') for x in(13,17,21)]; b(16,22,2,8,h,h+2.6,'white')
        for x in np.arange(x0+2,x1-1,4.4): b(x,x+3.2,d-.02,d+.06,h-back+1.2,h-1.8,'glass')
        # south part: two storeys of red posts and painted beams under the terrace of the tiled hall
        a0,a1=x0-south,x0; t=h-1.; b(a0,a1,1.0,d-1.,-1.5,t-.5,'slate'); b(a0-.3,a1,-.6,d-.6,t-.5,t,'granite'); b(a0,a1,-.35,1.0,-1.4,.15,'granite'); m=11; xs=np.linspace(a0+1.,a1-1.,m)
        for x in xs: lathe(g,[(.46,0.),(.42,.55),(.30,.6),(.29,t-1.6)],12 if fine else 7,I['red'],c=(x,.35,0),cap=False); lathe(g,[(.52,-.4),(.50,.5),(.40,.62)],12 if fine else 7,I['granite'],c=(x,.35,0))
        for z,hh,mt in((t-1.0,.5,'green'),(t-1.5,.4,'dori1'),(t*.48,.5,'green'),(t*.48+.42,.22,'red')): b(a0+.6,a1-.6,.12,.62,z-hh/2,z+hh/2,mt)
        for p,q in zip(xs[:-1],xs[1:]):
            for z0,z1 in((.3,t*.48-.3),(t*.48+.6,t-1.8)): b(p+.35,q-.35,.86,1.02,z0,z1,'chang1'); b(p+.35,q-.35,.80,1.02,z0-.1,z0+.05,'red')
            fine and [b((p+q)/2+u-.2,(p+q)/2+u+.2,.0,.7,t-.72,t-.5,'arm_s') for u in(-1.1,0,1.1)]
        for s,x in((-1,a0-.15),): b(x-.1,x+.15,-.5,d-.6,t,t+.9,'white')
        E=[(a0,-.45,t),(a1,-.45,t)]; [_rail(g,(p,-.45,t),(q,-.45,t),fine,(1,1),.9) for p,q in zip(np.linspace(a0,a1,7)[:-1],np.linspace(a0,a1,7)[1:])]
        out.append(S)
    return out[0],out[1],[]
MAKE=dict(railed_terrace=railed_terrace,dry_walls=dry_walls,turtle_stone=turtle_stone,mirror_stone=mirror_stone,hexagon_bridge=hexagon_bridge,painted_gate=painted_gate,gilded_pavilion=gilded_pavilion,golden_turtle=golden_turtle,zodiac_ring=zodiac_ring,star_court=star_court,bear_head=bear_head,arch_walk=arch_walk,rattan_walk=rattan_walk,flower_rows=flower_rows,gilt_finials=gilt_finials,steel_board=steel_board,tiled_parapet=tiled_parapet,thatch_walk=thatch_walk,hedge_rows=hedge_rows,tiled_windmill=tiled_windmill,theme_hall=theme_hall)
