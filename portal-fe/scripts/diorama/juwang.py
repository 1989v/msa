"""Towers of welded tuff that stand shoulder to shoulder on a wooded slope, and what the yard of the temple below them holds.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import cKDTree
A_=lambda v:np.array(v,float)
def nets(F,lo,c):
    """surface where the field F changes sign (below 0 is solid), as four-cornered faces: one corner for every cell the surface passes through"""
    n=np.array(F.shape); s=F<0; q=np.zeros(n-1,np.int8)
    for a in(0,1):
        for b in(0,1):
            for d in(0,1): q+=s[a:n[0]-1+a,b:n[1]-1+b,d:n[2]-1+d]
    on=(q>0)&(q<8); ix=np.argwhere(on); at=np.full(n-1,-1); at[on]=np.arange(len(ix)); P=np.zeros((len(ix),3)); m=np.zeros(len(ix))
    for ax in range(3):
        o=[k for k in range(3) if k!=ax]
        for a in(0,1):
            for b in(0,1):
                u=ix.copy(); u[:,o[0]]+=a; u[:,o[1]]+=b; v=u.copy(); v[:,ax]+=1; f,g=F[tuple(u.T)],F[tuple(v.T)]; k=(f<0)!=(g<0); t=np.zeros(len(ix)); t[k]=f[k]/(f[k]-g[k]); e=u.astype(float); e[:,ax]+=t; P[k]+=e[k]; m[k]+=1
    P=P/m[:,None]*c+lo; Q=[]
    for ax in range(3):
        b,d=(ax+1)%3,(ax+2)%3; w=[slice(None)]*3; w[ax]=slice(0,-1); x=[slice(None)]*3; x[ax]=slice(1,None); cut=np.argwhere(s[tuple(w)]!=s[tuple(x)]); cut=cut[(cut[:,b]>0)&(cut[:,d]>0)&(cut[:,b]<n[b]-1)&(cut[:,d]<n[d]-1)]; c_=[]
        for i,j in((0,0),(1,0),(1,1),(0,1)): k=cut.copy(); k[:,b]-=i; k[:,d]-=j; c_.append(at[tuple(k.T)])
        f=np.stack(c_,1); inner=s[tuple(cut.T)]; f[~inner]=f[~inner][:,::-1]; Q.append(f)
    return P,np.concatenate(Q)
def within(x,y,q):
    """signed distance to a closed outline, below 0 inside"""
    q=A_(q); d=np.full(x.shape,1e9); c=np.zeros(x.shape,bool)
    for (x0,y0),(x1,y1) in zip(q,np.roll(q,-1,0)):
        u,v=x1-x0,y1-y0; t=np.clip(((x-x0)*u+(y-y0)*v)/max(u*u+v*v,1e-9),0,1); d=np.minimum(d,(x-x0-t*u)**2+(y-y0-t*v)**2)
        if y0!=y1: c^=((y0>y)!=(y1>y))&(x<x0+(y-y0)*u/v)
    return np.sqrt(d)*np.where(c,-1,1)
class Grain:
    """smooth random numbers in space, one field for every name; w: size of a swell along each axis in metres"""
    def __init__(s,seed): s.r=seed; s.m={}
    def __call__(s,n,p,w):
        if n not in s.m: v=gaussian_filter(np.random.default_rng([s.r,n]).normal(size=(48,48,48)),1.5,mode='wrap'); s.m[n]=(v/v.std()).astype(np.float32)
        return map_coordinates(s.m[n],[(p[:,i]/w[i]*2.+11*n)%48 for i in range(3)],order=1,mode='grid-wrap')
def soft(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.maximum(a,b)+h*h*k*.25
def tuffwall(towers,at,turn,ground,hollows=(),warm=(),shrubs=.02,seed=7,cell=1.1,coarse=2.5,mat='weldtuff',grow=1.,marks=()):
    """rock towers of one massif. at, turn: where the outlines were drawn from and which way that looks; a place is given by its distance to the right of that line, its depth along it and its height.
    towers: {line: outline as [right, height] seen from there, front: [[height, depth], ...], back: the same, round: radius of the edges between front and sides, rough: how ribbed and pitted}; ground: [x0, y0, step, nx, ny, heights by x then y]; hollows: [right, depth, height, half width, half depth, half height, how deep] scooped out of the face; warm: [right, height, half width, half height, strength] of the pinkish patches; cell, coarse: size of a face near and far; grow: size of the shrubs; marks: [part, right, depth, height] of the places that carry a name"""
    a=np.radians(turn); e,s=A_([np.cos(a),np.sin(a)]),A_([np.sin(a),-np.cos(a)]); x0,y0,st,nx,ny,v=ground; G=A_(v).reshape(int(nx),int(ny)); low=lambda X,Y:map_coordinates(G,[(X-x0)/st,(Y-y0)/st],order=1,mode='nearest')
    L=[A_(t['line']) for t in towers]; fb=np.concatenate([A_(t[k])[:,1] for t in towers for k in('front','back')]); lo=A_([min(q[:,0].min() for q in L),fb.min(),min(q[:,1].min() for q in L)])-4; hi=A_([max(q[:,0].max() for q in L),fb.max(),max(q[:,1].max() for q in L)])+5; N=Grain(seed); out=[]
    def body(p):
        x,y,z=p.T; D=np.full(len(p),1e3); K=np.zeros(len(p)); J=np.zeros(len(p))
        for n_,(t,q) in enumerate(zip(towers,L)):
            r=t.get('round',9.); m=(x>q[:,0].min()-5)&(x<q[:,0].max()+5)&(z<q[:,1].max()+5)
            if not m.any(): continue
            X,Y,Z=x[m],y[m],z[m]; w=1.6*N(1,np.c_[X,Y,Z],(17,17,30)); f,b=(np.interp(Z,*A_(t[k]).T) for k in('front','back')); d=soft(within(X,Z,q),np.maximum(f+w-Y,Y-b+w),1.5*r); i=np.nonzero(m)[0]; k=d<D[i]; D[i[k]]=d[k]; K[i[k]]=t.get('rough',.5); J[i[k]]=n_*.37
        return D,K,J
    for c in(coarse,cell):
        fine=c==cell; n=np.ceil((hi-lo)/c).astype(int)+1; ax=[lo[i]+np.arange(n[i])*c for i in range(3)]; F=np.full(n,9.,np.float32)
        for i0 in range(0,n[0],24):   # slices, to keep the arrays small
            g=np.stack(np.meshgrid(ax[0][i0:i0+24],ax[1],ax[2],indexing='ij'),-1).reshape(-1,3); X,Y=(at[j]+g[:,0]*s[j]+g[:,1]*e[j] for j in(0,1)); m=g[:,2]>low(X,Y)-7; d=np.full(len(g),9.); d_,k,own=body(g[m]); near=np.abs(d_)<6; q=g[m][near]; k,own=k[near],own[near]; o=np.full(len(q),-.45)
            if not len(q): d[m]=d_; F[i0:i0+24]=d.reshape(-1,n[1],n[2]); continue
            lay=N(2,q,(21,21,24)); rib=N(3,q,(4.6,4.6,40)); o+=(.25+1.25*k)*(np.abs(rib)-.62)+.55*N(4,q,(9,9,17)); j=N(5,q,(12,12,70)); o+=(2.3*np.exp(-(j/.075)**2)*np.clip(.75+lay,0,1)+1.5*np.exp(-(N(6,q,(6.4,6.4,46))/.11)**2)*np.clip(k*1.5-.1+.4*lay,0,1))*(1. if fine else .8)
            h=(q[:,2]+.16*q[:,0]+5.*N(7,q,(19,19,30)))/17.+own; u=h-np.floor(h); o+=np.clip(N(8,q,(11,11,9))-.25,0,1)*(1.7*(u-.5)*np.clip((1-u)*9,0,1))   # a ledge here and there, overhung by what is above it
            if fine:   # broad facets, a few slabs set back from their neighbours, and shallow hollows where stones fell out. Nothing finer than three cells: the mesh would turn it into steps
                c_=N(9,q,(7.5,7.5,13)); e_=N(10,q,(4.2,4.2,8)); o+=(.35+.9*k)*(.85*(np.abs(c_)-.95)+.50*(np.abs(e_)-.85)); u=np.tanh(5.*N(11,q,(10,10,15))); o+=(.2+.25*k)*u; o+=.9*np.clip(N(12,q,(4.,4.,3.4))-.75+.4*N(13,q,(15,15,12)),0,1)+.22*N(14,q,(3.6,3.6,3.6))
            for hx,hy,hz,rx,ry,rz,dp in hollows: o+=dp*np.clip(1-((q[:,0]-hx)/rx)**2-((q[:,1]-hy)/ry)**2-((q[:,2]-hz)/rz)**2,0,1)**.7
            d_[near]+=o; d[m]=d_; F[i0:i0+24]=d.reshape(-1,n[1],n[2])
        P,Q=nets(F,lo,c); W=np.c_[at[0]+P[:,0]*s[0]+P[:,1]*e[0],at[1]+P[:,0]*s[1]+P[:,1]*e[1],P[:,2]]; Q=Q[(P[Q,2]>low(W[Q,0],W[Q,1])-2.2).any(1)]
        nn=np.cross(W[Q[:,2]]-W[Q[:,0]],W[Q[:,3]]-W[Q[:,1]]); ar=np.linalg.norm(nn,axis=1); nn/=ar[:,None]+1e-9
        # small loose lumps are dropped
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; k=connected_components(coo_matrix((np.ones(len(Q)*3),(np.repeat(Q[:,0],3),Q[:,1:].ravel())),shape=(len(W),)*2),False)[1]; big=np.bincount(k[Q[:,0]],minlength=k.max()+1)>200; t=big[k[Q[:,0]]]; Q,nn,ar=Q[t],nn[t],ar[t]
        U,R=np.unique(Q,return_inverse=True); R=R.reshape(-1,4); C=P[Q].mean(1); hot=np.zeros(len(U)); p=P[U]
        for wx,wz,rx,rz,k_ in warm: hot=np.maximum(hot,k_*np.clip(1.25-np.hypot((p[:,0]-wx)/rx,(p[:,2]-wz)/rz),0,1))
        hot=np.clip(hot+.16*N(15,p,(14,14,9)),0,1); S=H.Scene(); g=S.g('b'); uv=np.c_[hot,np.full(len(U),.5)]; k0=len(g.rnd); g.add(W[U],R.tolist(),uv[R],I[mat],.5,True); g.rnd[k0:]=np.clip(.5+.2*N(16,C,(12,12,14)),0,1).tolist()
        r=np.random.default_rng(seed+2); up=nn[:,2]; wgt=np.clip((up-.38)*3,0,1)*np.clip(.5+N(17,C,(13,13,11)),.06,2.)*ar; h=r.choice(len(Q),int(shrubs*ar.sum()),p=wgt/wgt.sum()); wc=W[Q].mean(1)
        from sights import tuft
        for v,mt in enumerate(('pinetuft','pinetuft','pinetuft','azaleasprig')):
            b=M(); [tuft(b,np.clip(r.normal(size=3)*[.5,.5,.3],-.9,.9)+[0,0,.42],.17 if fine else .30,mt,r) for _ in range(44 if fine else 14)]; b.rnd=[.25*v+.25*y for y in b.rnd]; S.lib[f'bush{v}']=('m',b)
        for y in h: S.put(f'bush{r.choice(4,p=[.34,.30,.24,.12])}',[T(wc[y]-[0,0,.15],rz=r.random()*6.28,s=(1,1,r.uniform(.8,1.2)))@np.diag([*[r.uniform(.7,1.7)*grow]*3,1])])
        out.append(S)
    return out[0],out[1],[pt(k,at[0]+u*s[0]+v*e[0],at[1]+u*s[1]+v*e[1],w) for k,u,v,w in marks]
# strokes of the characters on the name boards, in a square of side 1
INK={'普':[[(.28,1),(.37,.89)],[(.72,1),(.63,.89)],[(.08,.87),(.92,.87)],[(.38,.87),(.38,.52)],[(.62,.87),(.62,.52)],[(.17,.79),(.26,.62)],[(.83,.79),(.74,.62)],[(0,.52),(1,.52)],[(.25,.40),(.75,.40),(.75,0),(.25,0),(.25,.40)],[(.25,.2),(.75,.2)]],
 '光':[[(.5,1),(.5,.58)],[(.2,.93),(.31,.68)],[(.8,.93),(.69,.68)],[(.03,.56),(.97,.56)],[(.38,.56),(.33,.25),(.05,0)],[(.62,.56),(.62,.06),(.96,.06),(.96,.20)]],
 '殿':[[(.50,.80),(.08,.80),(.08,.96),(.50,.96),(.50,.80)],[(.08,.80),(.06,.35),(0,0)],[(.14,.60),(.54,.60)],[(.24,.70),(.24,.36)],[(.43,.70),(.43,.36)],[(.10,.36),(.57,.36)],[(.24,.27),(.14,.06)],[(.42,.27),(.52,.06)],[(.56,.56),(.65,.74),(.65,.95),(.86,.95),(.86,.68),(.99,.66)],[(.61,.45),(.92,.45),(.60,0)],[(.66,.34),(.99,0)]],
 '觀':[[(.02,.93),(.52,.93)],[(.15,1),(.15,.85)],[(.38,1),(.38,.85)],[(.04,.79),(.23,.79),(.23,.65),(.04,.65),(.04,.79)],[(.31,.79),(.50,.79),(.50,.65),(.31,.65),(.31,.79)],[(.16,.58),(.02,.38)],[(.11,.47),(.11,0),(.53,0)],[(.11,.47),(.51,.47)],[(.11,.31),(.49,.31)],[(.11,.16),(.49,.16)],[(.31,.58),(.31,0)],[(.63,.35),(.63,.95),(.94,.95),(.94,.35),(.63,.35)],[(.63,.75),(.94,.75)],[(.63,.55),(.94,.55)],[(.71,.35),(.57,0)],[(.83,.35),(.83,.03),(1,.03),(1,.15)]],
 '音':[[(.5,1),(.5,.89)],[(.12,.87),(.88,.87)],[(.31,.82),(.38,.66)],[(.69,.82),(.62,.66)],[(0,.62),(1,.62)],[(.25,.49),(.75,.49),(.75,0),(.25,0),(.25,.49)],[(.25,.25),(.75,.25)]]}
def ink(g,W,c,x,z,e,mat,y,t=.085):
    """one character e high: middle at x, foot at z, on the plane y of W"""
    for s in INK[c]:
        P=(A_(s)-[.5,0])*[e*.92,e]+[x,z]
        for p,q in zip(P[:-1],P[1:]): L=float(np.linalg.norm(q-p)); u=(q-p)/max(L,1e-6); m=(p+q)/2; box(g,(0,0,0),(L+t*e*.6,.016,t*e),0,I[mat],.9,T=W@frame((m[0],y,m[1]),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
def templeyard(boards=(),couplets=(),tubs=(),tables=(),kerbs=(),murals=(),screens=(),shrubs=(),fronts=()):
    """what hangs on the halls of a temple and stands in its yard. boards: [x, y, z, heading, width, height, characters] black name boards in a painted frame; couplets: [x, y, z of the foot, heading, height] black verse boards on the posts; tubs: [x, y, z, size, tall] of brown earthen pots, with water lilies lying on the water or with lotus standing above the rim; tables: [x, y, z, heading] of timber tables with a bench on either side; kerbs: {line: [[x, y, z], ...], size} rows of field stones round a planted bed; murals: [x, y, z of the foot, heading, width, height] of painted panels; screens: [x0, y0, x1, y1, z, height] of upright laths with climbers on them; shrubs: [x, y, z, radius] of clipped or low bushes; fronts: [x, y, z of the wall foot, heading, width, bays, bays with a window] of a priests' house, where every bay holds a dark latticed door between two panels of ochre plaster"""
    out=[]
    for fine in(False,True):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(4); up=lambda x,y,z,t:T((x,y,z),rz=np.radians(t+90))
        for x,y,z,t,w,h,c in boards:
            W=up(x,y,z,t)@T((0,0,0),rx=-.16); box(g,(0,0,0),(w,.07,h),0,I['blackmetal'],.4,T=W)
            for a,b,p,q in((0,h/2,w+.16,.11),(0,-h/2,w+.16,.11),(-w/2,0,.11,h),(w/2,0,.11,h)): box(g,(a,-.03,b),(p,.10,q),0,I['green'],.5,T=W)
            n=len(c); e=min(h*.66,w/n*.74); [ink(g,W,k,(i-(n-1)/2)*w/n*.94,-e/2,e,'edgewhite',-.045) for i,k in enumerate(c)]
        for x,y,z,t,h in couplets:
            W=up(x,y,z,t); box(g,(0,0,h/2),(.24,.035,h),0,I['blackmetal'],.4,T=W)
            if fine:
                for k in range(7):   # brush strokes, too small to be read
                    c=h*(.10+.80*(k+.5)/7); [box(g,(r.uniform(-.03,.03),-.02,c+o),(r.uniform(.08,.14),.008,.014),0,I['edgewhite'],.9,T=W@T((0,0,0))) for o in(-.045,0,.045)]; box(g,(0,-.02,c),(.014,.008,.12),0,I['edgewhite'],.9,T=W)
        for x,y,z,t,w,h in murals: W=up(x,y,z,t); box(g,(0,0,h/2),(w,.05,h),0,I['edgewhite'],.5,T=W); box(g,(0,-.03,h/2),(w-.16,.03,h-.16),0,I['paper'],.5,T=W)
        for x0_,y0_,x1_,y1_,z,h in screens:
            d=A_([x1_-x0_,y1_-y0_]); L=float(np.hypot(*d)); W=T(((x0_+x1_)/2,(y0_+y1_)/2,z),rz=np.arctan2(d[1],d[0])); sp_=.14 if fine else .42; [box(g,(u,0,h/2),(.05 if fine else .20,.02,h),0,I['maroon'],float(r.uniform(.2,.8)),T=W) for u in np.arange(-L/2,L/2,sp_)]; [box(g,(0,.03,h*f),(L,.04,.06),0,I['maroon'],.4,T=W) for f in(.12,.55,.95)]
            from sights import tuft
            for _ in range(int(L*(74 if fine else 12))): u=r.uniform(-L/2,L/2); q=(W@np.r_[u,r.normal()*.14,h*(1.04-.50*r.random()**2*(1+np.sin(u*1.7)))+.42*r.random()**2*(1+np.sin(u*1.1+.6)),1])[:3]; tuft(g,q,.17 if fine else .36,'azaleasprig',r)
        for x,y,z,t,w,n,wins in fronts:
            W=up(x,y,z,t); b=w/n; fr_=lambda u0,u1,z0,z1,k=.07:[box(g,((u0+u1)/2,-.05,q),(u1-u0,.07,k),0,I['maroon'],.4,T=W) for q in(z0,z1)]+[box(g,(q,-.05,(z0+z1)/2),(k,.07,z1-z0),0,I['maroon'],.5,T=W) for q in(u0,u1)]
            box(g,(0,-.07,2.80),(w,.10,.22),0,I['maroon'],.35,T=W); box(g,(0,-.08,.22),(w,.14,.26),0,I['maroon'],.3,T=W)
            for i in range(n):
                u=-w/2+b*(i+.5); e=b*.5-.20
                if i in wins:
                    box(g,(u,-.05,1.32),(2*e,.08,.10),0,I['maroon'],.4,T=W); [box(g,(u+q*(e*.5+.30),-.03,2.03),(e-.62,.04,1.24),0,I['edgewhite'],.5,T=W) for q in(-1,1)]; a,z0,z1=.56,1.42,2.66
                else: a,z0,z1=b*.235,.38,2.66
                box(g,(u,-.025,(z0+z1)/2),(2*a,.03,z1-z0),0,I['dark'],.5,T=W); fr_(u-a,u+a,z0,z1,.09)
                if not fine: continue
                if i not in wins: [fr_(u+q*(a+e)/2-(e-a)/2+.07,u+q*(a+e)/2+(e-a)/2-.07,.46,2.60,.05) for q in(-1,1)]; box(g,(u,-.05,2.12),(2*a,.06,.06),0,I['maroon'],.4,T=W); box(g,(u,-.05,.62),(2*a-.1,.05,.44),0,I['maroon'],.6,T=W); box(g,(u,-.055,1.4),(.07,.06,2.0),0,I['maroon'],.5,T=W)
                for q in np.arange(-a+.10,a-.04,.095): box(g,(u+q,-.045,(z0+z1)/2),(.022,.03,z1-z0),0,I['timber' if i not in wins else 'green'],.35,T=W)
                for q in np.arange(z0+.3,z1-.1,.30): box(g,(u,-.045,q),(2*a,.03,.022),0,I['timber' if i not in wins else 'green'],.35,T=W)
        from cheongnam import shrub
        for i,(x,y,z,e) in enumerate(shrubs): shrub(g,(x,y,z+e*.55),e,not fine,r,'boxsprig' if i%3 else 'azaleasprig')
        n=14 if fine else 8; m=M(); lathe(m,[(.30,0),(.40,.10),(.47,.34),(.46,.52),(.49,.58),(.49,.63),(.43,.63),(.42,.50),(0,.50)],n,I['maroon']); S.lib['tub']=('m',m)
        def pad(d,e,w,tip,c,tone):   # one round leaf: a shallow dish tipped to one side
            i=np.arange(8)*np.pi/4+c; f=np.c_[np.cos(i),np.sin(i)]; V=np.r_[[e],np.c_[e[:2]+f*w,e[2]+w*(.16+tip*np.cos(i-c*1.7))]]; d.add(V,[[0,1+j,1+(j+1)%8] for j in range(8)],[[(.5,.5),tuple(f[j]*.5+.5),tuple(f[(j+1)%8]*.5+.5)] for j in range(8)],I['lotuspad'],tone,True)
        for v in range(6):
            d=M(); q=np.random.default_rng(v+20); tall=v>2
            for k in range((22 if tall else 30) if fine else 7):
                a=q.random()*6.28; b=.40*q.random()**.5; c=q.random()*6.28
                if tall:
                    p=A_([np.cos(a)*b*.8,np.sin(a)*b*.8,.48]); e=A_([np.cos(a)*b*1.25,np.sin(a)*b*1.25,.66+.52*q.random()**1.4]); L=float(np.linalg.norm(e-p)); u=(e-p)/L; h=np.cross(u,[0,1,0]); h/=np.linalg.norm(h)
                    if fine: box(d,(0,0,0),(L,.012,.012),0,I['lotuspad'],.5,T=frame((p+e)/2,u,h,np.cross(u,h)))
                    pad(d,e,q.uniform(.11,.19)*(1 if fine else 1.7),q.uniform(.05,.42),c,float(q.random()))
                else: pad(d,A_([np.cos(a)*b*1.12,np.sin(a)*b*1.12,.545+.13*q.random()**2]),q.uniform(.07,.12)*(1 if fine else 2.),q.uniform(.0,.55),c,float(q.random()))
            S.lib[f'lotus{v}']=('m',d)
        for x,y,z,s,*k in tubs: W=T((x,y,z),rz=r.random()*6.28,s=s); S.put('tub',[W]); S.put(f'lotus{r.integers(3)+3*int(bool(k and k[0]))}',[W])
        b=M(); [box(b,(0,-.33+.165*i,.74),(1.8,.15,.045),0,I['timber'],.5+.05*i) for i in range(5)]; [box(b,(0,s*(.72+.09*k),.44),(1.8,.165,.045),0,I['timber'],.45) for s in(-1,1) for k in(-1,1)]
        for x in(-.66,.66): [box(b,(0,0,0),(.94,.05,.10),0,I['timber'],.4,T=frame((x,s*.42,.37),(0,s*.52,-.854),(1,0,0),(0,.854*1,s*.52))) for s in(-1,1)]; box(b,(x,0,.40),(.05,1.62,.10),0,I['timber'],.4)
        S.lib['table']=('m',b); [S.put('table',[up(x,y,z,t)]) for x,y,z,t in tables]
        for K in kerbs:
            q=A_(K['line']); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; s=K.get('size',.34); a=np.arange(0,L[-1],s*1.02)
            for l in a:
                c=A_([np.interp(l,L,q[:,k]) for k in range(3)]); j=min(np.searchsorted(L,l,'right'),len(q)-1); h=np.arctan2(*(q[j]-q[j-1])[1::-1]); u=np.linspace(0,2*np.pi,7)[:-1]; w,d,e=s*r.uniform(.42,.62),s*r.uniform(.34,.5),s*r.uniform(.5,.95); lay=[(1.,-.25),(1.,.45),(.62,1.)] if fine else [(1.,-.25),(.8,.9)]; V=np.concatenate([np.c_[np.cos(u)*w*k,np.sin(u)*d*k,np.full(6,z*e)]+r.normal(0,.10*s,(6,3))*[1,1,z>0] for k,z in lay]); V=V@T(rz=h+r.normal(0,.2))[:3,:3].T+c; N=len(lay); g.add(V,[[6*n_+i,6*n_+(i+1)%6,6*n_+6+(i+1)%6,6*n_+6+i] for n_ in range(N-1) for i in range(6)]+[[6*(N-1)+i for i in range(6)]],None,I['stone'],float(r.uniform(0,.3)))
        out.append(S)
    return out[0],out[1],[]
MAKE=dict(tuffwall=tuffwall,templeyard=templeyard)
