"""The War Memorial of Korea: the granite hall with its boat-shaped steel canopy, drum and arcade, the two long galleries that end in open pavilions
over the pond, the round plaza with the flags and the slabs of the countries that sent troops, and the great steps.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres. All of them share one origin, the middle of the entrance front; z=0 is the lower forecourt."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly,quad,bump,hole,wall
from steam import tube
from square import deck
from tilemuseum import side,sheet
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
WALL,ROCK,TEAL,PANE,ROOF='granite','rawgranite','tealpaint','tealglass','gravel'
E4=np.eye(4); PLAZA,FLOOR,ARC=2.19,5.47,5.15
CZ=(.5,-53.5)      # middle of the round plaza
SLITS=19.6+2.93*np.arange(15)
def front(g,W,x0,x1,z0,z1,mat=WALL,y=0.): quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat)
def rocks(g,W,x0,x1,z0,z1,lite,h=.60,l=1.25,p=.15,y=0.,seed=1):
    """courses of blocks with a broken face: each bulges by its own amount and breaks along its own line"""
    front(g,W,x0,x1,z0,z1,'oldgranite' if lite else 'darkgranite',y)
    if lite: return
    R=np.random.default_rng(int(seed*97+abs(x0)*13+abs(z0)*7)%99991); n=max(1,int(round((z1-z0)/h))); e=(z1-z0)/n
    for j in range(n):
        a=x0; X=[x0]; step=(x1-x0)/max(1,round((x1-x0)/l))
        if x1-x0>l*1.3: X+=list(np.arange(x0+step*(.5 if j%2 else 1.),x1-step*.3,step))
        X.append(x1)
        for a,b in zip(X[:-1],X[1:]):
            q=.018; u0,u1,v0,v1=a+q,b-q,z0+j*e+q,z0+(j+1)*e-q; m=min(.10,(u1-u0)*.3); d=lambda:p*R.uniform(.35,1.); um=(u0+u1)/2+R.uniform(-.25,.25)*(u1-u0); k=R.uniform(.38,.62)
            O=[(u0,y-.02,v0),(u1,y-.02,v0),(u1,y-.02,v1),(u0,y-.02,v1)]; J=[(u0+m,y-d(),v0+m),(um,y-d(),v0+m*.8),(u1-m,y-d(),v0+m),(u1-m,y-d(),v1-m),(um+R.uniform(-.1,.1),y-d(),v1-m*.8),(u0+m,y-d(),v1-m)]
            V=np.array(O+J); F=[[0,1,6,5,4],[1,2,7,6],[2,3,9,8,7],[3,0,4,9],[4,5,8,9],[5,6,7,8]]; g.add(V@W[:3,:3].T+W[:3,3],F,[[tuple(V[i][[0,2]]) for i in f] for f in F],I[ROCK],R.uniform(.25,.8))
def drum(g,c,r0,r1,z0,z1,mat=WALL,n=48,lite=False,a0=0.,a1=2*np.pi,inward=False):
    """upright or leaning round wall with level courses"""
    n=max(6,int((n//3 if lite else n)*(a1-a0)/(2*np.pi))); A=np.linspace(a0,a1,n+1); P=np.array([[(c[0]+r*np.cos(a),c[1]+r*np.sin(a),z) for r,z in((r0,z0),(r1,z1))] for a in A]); U=np.array([[(a*max(r0,r1),0.),(a*max(r0,r1),np.hypot(z1-z0,r1-r0))] for a in A]); grid(g,P,I[mat],uv=U,smooth=True,rnd=.5,flip=inward)
def disc(g,c,r,z,mat,n=48,r0=0.,lite=False):
    n=n//3 if lite else n; A=np.linspace(0,2*np.pi,n+1); P=np.array([[(c[0]+q*np.cos(a),c[1]+q*np.sin(a),z) for q in(max(r0,.01),r)] for a in A]); grid(g,P,I[mat],uv=P[...,:2],smooth=False,rnd=.5,flip=True)
def corbels(g,W,X,z,lite,p=.08,w=.42,gap=.36):
    """pairs of small blocks hanging from a string course"""
    if lite: return
    for x in X: [bump(g,W,x+s*(gap/2+w/2)-w/2,x+s*(gap/2+w/2)+w/2,z-.20,z,p,WALL) for s in(-1,1)]
# ---------------------------------------------------------------- the hall
def slit(g,W,c,z0,z1,lite,w=.98,d=1.25):
    a,b=c-w/2,c+w/2; front(g,W,a,b,z0,z1,'smokeglass',d); quad(g,W,(a,0,z0),(a,d,z0),(a,d,z1),(a,0,z1),WALL); quad(g,W,(b,d,z0),(b,0,z0),(b,0,z1),(b,d,z1),WALL); quad(g,W,(a,0,z0),(b,0,z0),(b,d,z0),(a,d,z0),WALL); quad(g,W,(a,d,z1),(b,d,z1),(b,0,z1),(a,0,z1),WALL)
def blind(g,W,c,z0,z1,lite,w=1.14):
    """blind window: a sunk panel under a thin lintel, on a thin sill"""
    if lite: return
    d=.10; a,b=c-w/2,c+w/2; front(g,W,a,b,z0,z1,WALL,-.004); [quad(g,W,*q,'ledger') for q in(((a-.02,-.008,z0),(a+.02,-.008,z0),(a+.02,-.008,z1),(a-.02,-.008,z1)),((b-.02,-.008,z0),(b+.02,-.008,z0),(b+.02,-.008,z1),(b-.02,-.008,z1)))]; bump(g,W,a-.10,b+.10,z1-.09,z1+.03,d,WALL); bump(g,W,a-.10,b+.10,z0-.05,z0+.07,d,WALL)
def _shoulder(g,s,lite):
    """one side of the front: arcade with slits, the block beside the entrance and the lower step"""
    W=E4 if s>0 else frame((0,0,0),(1,0,0),(0,1,0),(0,0,1)); X=lambda a,b:tuple(sorted((s*a,s*b))); z0,z1,top=ARC,11.14,13.57
    edges=[14.2]+[v for c in SLITS for v in(c-.49,c+.49)]+[61.7]
    for a,b in zip(edges[::2],edges[1::2]): front(g,W,*X(a,b),z0-.05,z1)
    for c in SLITS: slit(g,W,s*c,z0,z1,lite)
    for a,b,z in((14.2,24.5,25.0),(24.5,36.5,19.0),(36.5,61.7,top)): front(g,W,*X(a,b),z1,z); bump(g,W,*X(a,b),z-.20,z,.06,'plazastone'); lite or [bump(g,W,*X(a,b),q-.02,q+.02,.02,'ledger') for q in((z-.95,) if z>14 else ())]
    front(g,W,*X(14.2,61.7),1.5,z0-.05,'oldgranite'); bump(g,W,*X(14.2,61.7),z0-.17,z0-.03,.10,WALL)
    bump(g,W,*X(14.2,61.7),11.92,12.02,.05,WALL); corbels(g,W,[s*(c+1.465) for c in SLITS[:-1]]+[s*17.3],11.92,lite); bump(g,W,*X(14.2,36.5),top-.03,top+.03,.03,'plazastone')
    for c in(16.5,19.5,22.5): blind(g,W,s*c,18.85,21.70,lite)
    for c in(16.5,19.5,22.5,25.5,28.5,31.5,34.5): blind(g,W,s*c,13.95,16.36,lite)
    # returns and roofs of the steps
    q=lambda x,y0,y1,z0,z1:quad(g,E4,*(((x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)) if s>0 else ((x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1))),WALL); q(s*36.5,0,11.5,top,19.0); q(s*24.5,0,30.,19.0,25.0)
    for a,b,y0,y1,z in((36.5,71.3,0,11.6,top-.25),(24.5,36.5,0,11.6,18.75)): sheet(g,*X(a,b),y0,y1,z,ROOF)
    for a,b,z in((36.5,61.7,top),(24.5,36.5,19.),(14.2,24.5,25.)): sheet(g,*X(a,b),0,.45,z,'plazastone'); quad(g,E4,(X(a,b)[1],.45,z-.35),(X(a,b)[0],.45,z-.35),(X(a,b)[0],.45,z),(X(a,b)[1],.45,z),WALL)
def _strip(g,W,x0,x1,lite,zs=18.74,top=24.75,z0=12.,sill=None,pitch=5.85):
    """upper wall of the wings: a band of green glass between stubby piers that hang below the sill"""
    zh=21.9; n=max(1,int(round((x1-x0)/pitch))); e=(x1-x0)/n; front(g,W,x0,x1,z0,zs); front(g,W,x0,x1,zh,top); bump(g,W,x0,x1,top-.20,top,.07,'plazastone'); front(g,W,x0,x1,zs,zh,PANE,.55); quad(g,W,(x0,.0,zs),(x1,0,zs),(x1,.55,zs),(x0,.55,zs),WALL); quad(g,W,(x0,.55,zh),(x1,.55,zh),(x1,0,zh),(x0,0,zh),WALL)
    lite or bump(g,W,x0,x1,top-.97,top-.93,.02,'ledger')
    for i in range(n+1):
        x=np.clip(x0+e*i,x0+.52,x1-.52); bump(g,W,x-.52,x+.52,zs-.05,zh+.05,.28,WALL,.55); bump(g,W,x-.52,x+.52,zs-.05,zh+.05,.16,WALL,0.); bump(g,W,x-.46,x+.46,zs-.78,zs-.05,.30,'plazastone')
        lite or bump(g,W,x-.62,x+.62,zh-.02,zh+.20,.24,WALL)
    if lite: return
    for i in range(n):
        a,b=x0+e*i+.6,x0+e*(i+1)-.6; bump(g,W,a-.08,b+.08,zs,zs+.10,.07,'slatepaint',.55); bump(g,W,a-.08,b+.08,zh-.10,zh,.07,'slatepaint',.55); [bump(g,W,x-.05,x+.05,zs,zh,.08,'slatepaint',.55) for x in np.linspace(a,b,4)]
def _canopy(S,g,lite,p=12.2,back=11.9):
    """boat-shaped canopy of painted steel: a deep front beam with triple ribs, side beams that run back into the walls, a hull of seamed sheet and a glazed crescent between them"""
    hx,z0,z1,low=10.8,17.70,19.40,15.28; W=frame((0,-p,0),(1,0,0),(0,1,0),(0,0,1)); e=9.3; R=((e*e)+(z0-.05-low)**2)/(2*(z0-.05-low)); arc=lambda x:low+R-np.sqrt(np.maximum(R*R-np.asarray(x,float)**2,0))
    bump(g,W,-hx,hx,z0,z1,.0,TEAL); box(g,(0,-p+.35,(z0+z1)/2),(2*hx,.70,z1-z0),0,I[TEAL],.5); bump(g,W,-hx-.05,hx+.05,z1-.16,z1+.04,.14,TEAL); bump(g,W,-hx-.05,hx+.05,z0-.04,z0+.22,.14,TEAL)
    for s in(-1,1): box(g,(s*(hx-.35),(-p+2.)/2,(z0+z1)/2),(.70,p+2.,z1-z0),0,I[TEAL],.45); box(g,(s*(hx-.32),-p+.22,(z0+z1)/2),(.90,.86,z1-z0+.42),0,I[TEAL],.55); lite or [box(g,(s*(hx+.02),y,(z0+z1)/2),(.06,.16,z1-z0),0,I[TEAL],.4) for y in np.arange(-p+2.,1.,1.9)]
    n=8 if lite else 30; X=np.linspace(-e,e,n+1); Z=arc(X); top=Z+.16; seams=np.linspace(-p+.15,back,3 if lite else 50)
    P=np.array([[(x,y,z) for x,z in zip(X,Z)] for y in(seams[0],seams[-1])]); grid(g,P,I[TEAL],smooth=True,rnd=.35,flip=False); grid(g,P+[0,0,.16],I[TEAL],smooth=True,rnd=.4,flip=True)
    if not lite:
        for y in seams[1:-1]: tube(g,np.c_[X[::2],np.full(len(X[::2]),y),Z[::2]-.012],.030,'seamgrey' if 0 else TEAL,4,.15,cap=False)
        box(g,(0,(back-p)/2,low-.03),(.85,back+p-.6,.10),0,I['slatepaint'],.3)
    # the edge of the hull and the glass over it
    E=np.array([[(x,-p+.02,z-.10) for x,z in zip(X,Z)],[(x,-p+.02,z+.20) for x,z in zip(X,Z)]]); grid(g,E,I[TEAL],smooth=False,rnd=.6,flip=False); grid(g,np.array([E[0],E[0]+[0,.25,.06]]),I[TEAL],smooth=False,rnd=.5,flip=True)
    N=40 if not lite else 10; q=np.linspace(-e+.5,e-.5,N+1); quads=np.array([[(x,-p+.22,a) for x in q] for a in(0,1)]); quads[0,:,2]=arc(q)+.05; quads[1,:,2]=z0+.02; grid(g,quads,I['cleanwhite'],smooth=False,rnd=.5,flip=False)
    posts=np.array([-7.5,-4.55,-1.55,1.55,4.55,7.5])
    for x in posts: bump(g,W,x-.11,x+.11,arc(x)+.0,z0,.10,TEAL,.20)
    bump(g,W,-.42,.42,low-.05,z1+.35,.24,TEAL,.10)
    if lite: return
    for x in np.arange(-8.6,8.7,.75):
        if abs(x)>.5 and np.abs(posts-x).min()>.2: bump(g,W,x-.03,x+.03,float(arc(x))+.1,z0,.05,'slatepaint',.20)
    for x in [*posts,-9.6,9.6]: [bump(g,W,x+d-.05,x+d+.05,z0+.22,z1-.16,.12,TEAL) for d in(-.20,0,.20)]; box(g,(x,-p-.10,z1+.14),(.16,.30,.24),0,I[TEAL],.5); tube(g,[(x,-p-.30,z0-.02),(x,-p-.02,z0-.02)],.15,TEAL,10,.5)
    for s in(-1,1): tube(g,[(s*(hx-.32),-p-.26,z1+.02),(s*(hx-.32),-p-.16,z1+.02)],.17,'dark',10,.3)
def chevrons(g,W,x,z,w=3.15,h=2.05,mat='goldpaint',p=.16):
    """the emblem: four nested chevrons, the lowest the widest, that open upwards"""
    t=.36
    for i,k in enumerate((1.,.78,.54,.28)):
        a=w/2*k; b=a*.62; c=z-h/2+i*.47; P=[(x-a,c+b),(x,c),(x+a,c+b),(x+a-.20*k,c+b+t*.9),(x,c+t),(x-a+.20*k,c+b+t*.9)]; T_=W@T((0,-p/2,0)); [extrude(g,np.array(q),p,I[mat],T=T_,rnd=.5) for q in((P[0],P[1],P[4],P[5]),(P[1],P[2],P[3],P[4]))]
def _entrance(S,g,lite):
    """the porch between two rock-faced piers, the curtain wall at its back, the gilded doors"""
    f=-1.5; W=frame((0,f,0),(1,0,0),(0,1,0),(0,0,1)); hx,o,o2,zw,zl,top=13.45,9.95,11.20,16.82,21.78,25.3; back=12.
    for s in(-1,1):
        X=lambda a,b:tuple(sorted((s*a,s*b))); rocks(g,W,*X(o,hx),FLOOR,zw,lite,seed=s+2); rocks(g,W,*X(o2,hx),zw,zl,lite,seed=s+4); front(g,W,*X(o,hx),1.5,FLOOR,'oldgranite')
        sheet(g,*X(o,o2),f,2.,zw,WALL)
        out=side((s*hx,f),(s*hx,2.)) if s>0 else side((-hx,2.),(-hx,f)); rocks(g,out[0],0,out[1],FLOOR,zl,lite,l=1.16,seed=s+6); front(g,out[0],0,out[1],zl,top)
        inn=side((s*o,back),(s*o,f)) if s>0 else side((-o,f),(-o,back)); inn=inn if inn[0][0,1]*s>0 else (side((s*o,f),(s*o,back)) if s>0 else side((-o,back),(-o,f))); rocks(g,inn[0],0,inn[1],FLOOR,zw,lite,h=.62,l=1.35,seed=s+8)
        u=side((s*o2,2.),(s*o2,f)) if s>0 else side((-o2,f),(-o2,2.)); u=u if u[0][0,1]*s>0 else (side((s*o2,f),(s*o2,2.)) if s>0 else side((-o2,2.),(-o2,f))); front(g,u[0],0,u[1],zw,zl,WALL)
        # dark joint between the porch and the block beside it
        quad(g,E4,*[(x,1.9,z) for x,z in((X(hx,14.2)[0],FLOOR-1),(X(hx,14.2)[1],FLOOR-1),(X(hx,14.2)[1],25.0),(X(hx,14.2)[0],25.0))],'dark'); v=side((s*14.2,2.),(s*14.2,0.)) if s>0 else side((-14.2,0.),(-14.2,2.)); front(g,v[0],0,v[1],FLOOR-1,25.0)
        front(g,E4,*X(o2,hx),zl,zl+.01,WALL,2.)
    front(g,W,-hx,hx,zl,top); bump(g,W,-hx,hx,top-.20,top,.07,'plazastone'); lite or bump(g,W,-hx,hx,top-.97,top-.93,.02,'ledger'); sheet(g,-hx,hx,f,14.,top,ROOF); quad(g,E4,(-o2,f,zl),(-o2,back,zl),(o2,back,zl),(o2,f,zl),'plazastone')
    sheet(g,-hx,hx,f-1.9,back,FLOOR,'granite')
    # curtain wall
    B=frame((0,back,0),(1,0,0),(0,1,0),(0,0,1)); front(g,B,-o,o,FLOOR,zl,'smokeglass'); nx,nz=(5,4) if lite else (13,9)
    for x in np.linspace(-o,o,nx+1): bump(g,B,x-.045,x+.045,FLOOR,zl,.12,'slatepaint')
    for z in np.linspace(FLOOR,zl,nz+1)[1:-1]: bump(g,B,-o,o,z-.045,z+.045,.10,'slatepaint')
    D=frame((0,back-2.2,0),(1,0,0),(0,1,0),(0,0,1)); G='goldpaint'; bump(g,D,-7.9,7.9,8.05,8.45,.35,G,.20); front(g,D,-7.9,7.9,FLOOR,8.05,'smokeglass',.12); sheet(g,-7.9,7.9,back-2.,back,8.44,G)
    for i,x in enumerate(np.linspace(-7.85,7.85,6 if lite else 21)): bump(g,D,x-.05,x+.05,FLOOR,8.05,.14,G,.12)
    if not lite: bump(g,D,-7.9,7.9,FLOOR,FLOOR+.14,.10,G,.12); bump(g,D,-7.9,7.9,6.5,6.6,.05,G,.12)
    chevrons(g,W,0,23.42)
    # band of windows over the beam
    K=frame((0,1.6,0),(1,0,0),(0,1,0),(0,0,1)); front(g,K,-o2,o2,19.3,zl,'smokeglass'); [bump(g,K,x-.35,x+.35,19.4,zl,.12,TEAL) for x in(np.linspace(-9.4,9.4,8) if not lite else ())]
def _back(g,lite):
    """everything behind the front: wings, the blocks beside the drum, the drum, sides and rear"""
    top=24.75; A=E4@T((0,11.5,0))
    for s in(-1,1):
        X=lambda a,b:tuple(sorted((s*a,s*b))); _strip(g,A,*X(36.5,71.3),lite); _strip(g,A,*X(24.5,36.5),lite,zs=20.41,z0=18.5)
        w,l=side((71.3,11.5),(71.3,84.5)) if s>0 else side((-71.3,84.5),(-71.3,11.5)); _strip(g,w,0,l,lite,z0=2.); front(g,w,0,l,1.,2.,'oldgranite')
        # the square blocks, their inner side leaning
        a,b,z,y0,y1=10.2,18.65,29.75,2.,19.; V=np.array([(8.0,y0,25.),(b,y0,25.),(b,y0,z),(a,y0,z),(8.0,y1,25.),(b,y1,25.),(b,y1,z),(a,y1,z)])*[s,1,1]; F=[[0,1,2,3],[1,5,6,2],[5,4,7,6],[4,0,3,7]]; F=F if s>0 else [f[::-1] for f in F]; ax=[(0,2),(1,2),(0,2),(1,2)]; g.add(V,F,[[tuple(V[i][list(x)]) for i in f] for f,x in zip(F,ax)],I[WALL],.5); sheet(g,*X(a,b),y0,y1,z-.25,ROOF); bump(g,E4@T((0,y0,0)),*X(a,b),z-.18,z,.05,'plazastone')
    R_,L_=side((71.3,84.5),(-71.3,84.5)); _strip(g,R_,0,L_,lite,z0=2.,pitch=11.9 if lite else 5.94)
    sheet(g,-71.3,71.3,11.5,84.5,top-.35,ROOF); sheet(g,-24.5,24.5,0,11.6,24.7,ROOF)
    for a,b,c,d in((-71.3,71.3,11.5,12.),(-71.3,71.3,84.,84.5),(-71.3,-70.8,11.5,84.5),(70.8,71.3,11.5,84.5)): sheet(g,a,b,c,d,top,'plazastone')
    c=(0,48); drum(g,c,12.75,12.65,top-.4,36.6,lite=lite); drum(g,c,12.65,12.10,36.6,37.05,lite=lite); drum(g,c,12.10,10.60,37.05,37.35,'plazastone',lite=lite); drum(g,c,10.60,10.50,37.35,38.35,lite=lite); drum(g,c,10.5,9.1,38.35,38.55,'plazastone',lite=lite); drum(g,c,9.1,9.1,38.55,39.25,'dark',lite=lite); drum(g,c,9.1,9.65,39.25,39.28,'darkbronze',lite=lite); drum(g,c,9.65,9.65,39.28,39.62,'darkbronze',lite=lite)
    n=24; A_=np.linspace(0,2*np.pi,(8 if lite else n)+1); P=np.array([[(c[0]+r*np.cos(a),c[1]+r*np.sin(a),z) for r,z in((9.65,39.62),(.6,43.30),(.0,43.4))] for a in A_]); grid(g,P,I['copper'],smooth=False,rnd=.5,flip=False)
    lite or [tube(g,[(c[0]+r*np.cos(a),c[1]+r*np.sin(a),z+.02) for r,z in((9.65,39.62),(.6,43.30))],.05,'copper',4,.3,cap=False) for a in A_[:-1]]
    for i in range(24):
        a=(i+.5)*2*np.pi/24; W=frame((c[0]+12.66*np.cos(a),c[1]+12.66*np.sin(a),0),(-np.sin(a),np.cos(a),0),(-np.cos(a),-np.sin(a),0),(0,0,1)); front(g,W,-.52,.52,35.5,36.7,'smokeglass',-.03); lite or (bump(g,W,-.62,.62,36.62,36.72,.08,WALL),bump(g,W,-.62,.62,35.42,35.52,.08,WALL),[bump(g,W,x-.03,x+.03,35.5,36.7,.05,'slatepaint') for x in(-.5,0,.5)],front(g,W,-.18,.18,37.25,37.45,'dark',.9) if 0 else None)
    # lower parts on the west, the east door and the long hall at the back
    for x0,x1,y0,y1,z in((-80.6,-71.3,9.5,84.5,13.57),(-89.,-80.6,33.,57.,9.5),(71.3,75.2,33.,67.,11.),(-38.5,1.,84.5,119.,16.5)):
        H.ashlar(g,E4,x0,x1,y0,y1,1.,z,WALL,ROOF)
        for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
            w,l=side(p,q); bump(g,w,0,l,z-.18,z+.12,.06,'plazastone')
            if l>12 and not lite: [slit(g,w@T((0,-.02,0)),x,ARC,min(z-2.4,11.1),True,d=.02) for x in np.arange(3.,l-2.,2.93)]
def _hall(lite):
    S=H.Scene(); g=S.g('b'); [_shoulder(g,s,lite) for s in(-1,1)]; _entrance(S,g,lite); _canopy(S,g,lite); _back(g,lite)
    import memorial
    tube(g,[(0,-.7,25.3),(0,-.7,33.8)],.075,'steel',8); m=memorial._flag(3.5,not lite,1.); g.merge(m,T((-.05,-.7,32.9),rz=np.pi))
    # steps up to the porch between cheeks that step down with them
    n=21; h=(FLOOR-PLAZA)/n; y0,y1=-12.,-3.4; t=(y1-y0)/n
    if lite: quad(g,E4,(-13.,y0,PLAZA),(13.,y0,PLAZA),(13.,y1,FLOOR),(-13.,y1,FLOOR),'plazastone')
    else: [H.ashlar(g,E4,-13.,13.,y0+t*i,y0+t*(i+1)+.02,PLAZA-.3,PLAZA+h*(i+1),'plazastone','granite') for i in range(n)]
    for s in(-1,1):
        for i in range(5): a=y0+i*2.12; z=PLAZA+.75+(FLOOR-PLAZA)*(i+.8)/5; H.ashlar(g,E4,*sorted((s*13.,s*14.2)),a,a+2.14,PLAZA-.4,z,WALL,WALL); lite or lathe(g,[(.16,z),(.30,z+.10),(.42,z+.34),(.36,z+.34),(.30,z+.26)],12,I['darkgranite'],c=(s*13.6,a+1.,0))
        H.ashlar(g,E4,*sorted((s*13.,s*14.2)),-1.5,0.,PLAZA-.4,FLOOR+1.,WALL,WALL)
    return S
def hall625(): return _hall(True),_hall(False),[pt('canopy',0,-12.6,18.5),pt('emblem',0,-1.8,23.4),pt('drumhall',0,35.2,37.),pt('slits',34.2,-.4,8.2)]
# ---------------------------------------------------------------- the galleries
DEEP=9.8
def _bay(lite,floor,open_,top,base):
    """three metres of gallery: a pair of square piers on each side, the beams over them and the rock-faced foot"""
    m=M(); w,d=1.10,1.35
    for k in(0,1):
        W=E4 if not k else frame((3.,DEEP,0),(-1,0,0),(0,-1,0),(0,0,1)); H.ashlar(m,W,1.5-w/2,1.5+w/2,.06,d,floor,open_-.55,WALL,WALL); H.ashlar(m,W,1.5-w/2-.05,1.5+w/2+.05,.02,d+.04,floor,floor+.95,WALL,WALL)
        V=np.array([(1.5-w/2,.06,open_-.55),(1.5+w/2,.06,open_-.55),(1.5+w/2+.16,.0,open_),(1.5-w/2-.16,.0,open_),(1.5-w/2,d,open_-.55),(1.5+w/2,d,open_-.55),(1.5+w/2+.16,d,open_),(1.5-w/2-.16,d,open_)]); m.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3],[1,5,6,2],[4,0,3,7],[5,4,7,6]],None,I[WALL],.5)
        front(m,W,0,3.,open_,top); quad(m,W,(0,d,open_),(3.,d,open_),(3.,0,open_),(0,0,open_),WALL); quad(m,W,(3.,d,open_),(0,d,open_),(0,d,top-.5),(3.,d,top-.5),WALL); z=open_+.78; bump(m,W,0,3.,z,z+.10,.05,WALL,cap=True); bump(m,W,0,3.,top-.18,top,.07,'plazastone'); corbels(m,W,[1.5],z,lite); lite or bump(m,W,0,3.,top-.95,top-.91,.02,'ledger')
        quad(m,W,(0,-.0,top),(3.,0,top),(3.,.45,top),(0,.45,top),'plazastone'); quad(m,W,(3.,.45,top-.35),(0,.45,top-.35),(0,.45,top),(3.,.45,top),WALL)
        rocks(m,W,0,3.,base,floor-.30,lite,h=.56,l=1.5,seed=3+k); tube(m,[(0,-.02,floor-.14),(3.,-.02,floor-.14)],.16,WALL,6 if lite else 9,cap=False)
        if not lite:
            for z in(.35,.62,.88,1.12): tube(m,[(0,.55,floor+z),(3.,.55,floor+z)],.022 if z<1.1 else .032,'steel',5,cap=False)
            bump(m,W,.02,.06,floor,floor+1.12,.04,'steel',.57); bump(m,W,2.94,2.98,floor,floor+1.12,.04,'steel',.57)
    for z,mat,up in((floor,'plazastone',1),(top-.35,ROOF,1),(open_+.9,WALL,0)): q=[(0,0,z),(3.,0,z),(3.,DEEP,z),(0,DEEP,z)]; quad(m,E4,*(q if up else q[::-1]),mat)
    if floor>4 or not lite: box(m,(0.,DEEP-2.1,floor+1.75),(1.9,.14,3.0),0,I['blackstone'],.5); box(m,(0.,DEEP-2.1,floor+.12),(2.1,.5,.24),0,I[WALL],.5)
    return m
def _pavilion(lite,l,floor,open_,top,base,ways,lip,roofup=1.0):
    """square pavilion: piers folded at the corners, two round white columns on each side, a round inner room under a drum; ways: sides whose foot is open (0 front, 1 right, 2 back, 3 left)"""
    m=M(); L=(l,DEEP,l,DEEP); C=[(0,0),(l,0),(l,DEEP),(0,DEEP)]; c=(l/2,DEEP/2)
    for k in range(4):
        W,n=side(C[k],C[(k+1)%4]); closed=k in(1,3) and lip is not None and k in lip; pw=1.95
        for a,b in((0,pw),(n-pw,n)):
            H.ashlar(m,W,a+(.14 if a==0 else 0),b-(.14 if b==n else 0),.0,.85,floor,open_,WALL,WALL); H.ashlar(m,W,a+(.10 if a==0 else -.05),b-(.10 if b==n else -.05),-.05,.9,floor,floor+.95,WALL,WALL)
        for x in(pw+1.15,n-pw-1.15):
            Z=np.linspace(floor,open_,6)
            lathe(m,[(.40,floor),(.40,open_)],12 if not lite else 8,I['cleanwhite'],c=tuple((W@np.array([x,.62,0,1]))[:3]),cap=False,rnd=.5)
            if not lite: [lathe(m,[(.41,z-.02),(.41,z+.02)],12,I['seamgrey'],c=tuple((W@np.array([x,.62,0,1]))[:3]),cap=False) for z in Z[1:-1]]
        front(m,W,0,n,open_,top); quad(m,W,(0,.95,open_),(n,.95,open_),(n,0,open_),(0,0,open_),WALL); z=open_+.78; bump(m,W,0,n,z,z+.10,.05,WALL); bump(m,W,0,n,top-.18,top,.07,'plazastone'); lite or bump(m,W,0,n,top-.95,top-.91,.02,'ledger'); corbels(m,W,(.75,pw+1.15,n-pw-1.15,n-.75),z,lite,w=.5)
        o=1.75; tube(m,[(-.05,-.02,floor-.14),(n+.05,-.02,floor-.14)],.17,WALL,6 if lite else 9,cap=True)
        if k in ways:
            zt=floor-.62; zb=base if not ways[k] else ways[k]; [rocks(m,W,a,b,base,floor-.30,lite,h=.56,l=1.2,seed=k+a) for a,b in((0,n/2-o),(n/2+o,n))]; front(m,W,n/2-o,n/2+o,zt,floor-.30); front(m,W,n/2-o,n/2+o,zb,zt,'dark',3.2); [quad(m,W,*q,'oldgranite') for q in(((n/2-o,0,zb),(n/2-o,3.2,zb),(n/2-o,3.2,zt),(n/2-o,0,zt)),((n/2+o,3.2,zb),(n/2+o,0,zb),(n/2+o,0,zt),(n/2+o,3.2,zt)),((n/2-o,3.2,zt),(n/2+o,3.2,zt),(n/2+o,0,zt),(n/2-o,0,zt)))]
            if not ways[k]: H.ashlar(m,W,n/2-o-.1,n/2+o+.1,-1.1,3.2,base,base+.85,'plazastone','plazastone')
        else: rocks(m,W,0,n,base,floor-.30,lite,h=.56,l=1.3,seed=k+9)
        if not lite:
            for a,b in((pw+1.6,n-pw-1.6),): [tube(m,[tuple((W@np.array([x,.62,floor+z,1]))[:3]) for x in(a,b)],.022 if z<1.1 else .032,'steel',5,cap=False) for z in(.35,.62,.88,1.12)]; [tube(m,[tuple((W@np.array([x,.62,floor+z,1]))[:3]) for z in(0,1.12)],.03,'steel',5) for x in(a,(a+b)/2,b)]
    q=[(0,0),(l,0),(l,DEEP),(0,DEEP)]; quad(m,E4,*[(*p,floor) for p in q],'plazastone'); quad(m,E4,*[(*p,open_+.05) for p in q][::-1],WALL); quad(m,E4,*[(*p,top) for p in q],ROOF)
    # the round room: four doorways under one ring
    r=3.55; zd=floor+3.35
    for inw,rr in((False,r),(True,r-.28)):
        drum(m,c,rr,rr,zd,open_+.06,'pavecast',36,lite,inward=inw); h=np.radians(27)
        for k in range(4): drum(m,c,rr,rr,floor,zd,'pavecast',36,lite,k*np.pi/2+h,(k+1)*np.pi/2-h,inward=inw)
    for k in range(4):
        h=np.radians(27)
        for a in(k*np.pi/2+h,k*np.pi/2-h): p=lambda q,z:(c[0]+q*np.cos(a),c[1]+q*np.sin(a),z); Q=[p(r,floor),p(r-.28,floor),p(r-.28,zd),p(r,zd)]; quad(m,E4,*(Q if a>k*np.pi/2 else Q[::-1]),'pavecast'); 
    A=np.linspace(0,2*np.pi,37 if not lite else 13); P=np.array([[(c[0]+q*np.cos(a),c[1]+q*np.sin(a),zd) for q in(r-.28,r)] for a in A]); grid(m,P,I['pavecast'],smooth=False,rnd=.4,flip=False)
    drum(m,c,4.2,4.2,top-.1,top+roofup,'plazastone',48,lite); disc(m,c,4.2,top+roofup,'plazastone',48,0,lite)
    return m
N_,S_=dict(floor=ARC,open_=11.14,top=13.57,base=1.6),dict(floor=2.2,open_=8.7,top=11.3,base=-1.9)
def _gallery(lite,s):
    """from the corner by the hall down to the pavilion in the pond. Frame of a piece: x south along the inner face, y away from the plaza"""
    S=H.Scene(); g=S.g('b'); k='_far' if lite else ''; put=lambda n,f,X:(S.lib.setdefault(n+k,('m',f())),S.put(n+k,X))
    at=(lambda y:frame((61.7,y,0),(0,-1,0),(1,0,0),(0,0,1))) if s>0 else (lambda y,l=3.:frame((-61.7,y-l,0),(0,1,0),(-1,0,0),(0,0,1)))
    put('galleryhigh',lambda:_bay(lite,**N_),[at(-3.*i) for i in range(16)]); put('gallerylow',lambda:_bay(lite,**S_),[at(-59.-3.0167*i) for i in range(12)])
    mid=at(-48.) if s>0 else at(-48.,11.); g.merge(_pavilion(lite,11.,5.15,11.5,14.2,-1.9 if 0 else .4,{0:PLAZA,2:PLAZA},None),mid)
    end=at(-95.2) if s>0 else at(-95.2,DEEP); g.merge(_pavilion(lite,DEEP,base=S_['base'],floor=2.2,open_=8.7,top=11.3,ways={0:0,(1 if s>0 else 3):0,2:0},lip=None),end)
    # the corner room beside the hall
    X=sorted((s*61.7,s*71.5)); H.ashlar(g,E4,X[0],X[1],0.,11.6,1.6,13.57,WALL,ROOF); w,l=side((71.5,0),(71.5,11.6)) if s>0 else side((-71.5,11.6),(-71.5,0)); [slit(g,w@T((0,-.03,0)),x,ARC,11.1,True,d=.02) for x in(2.,4.9,7.8)]
    return S
def gallery(s=1): return _gallery(True,s),_gallery(False,s),[pt('gallery',s*61.4,-24.,8.5,(-s,0,0)),pt('pavilion',s*61.4,-100.1,7.,(-s,0,0))]
MAKE=dict(hall625=hall625,gallery=gallery)
