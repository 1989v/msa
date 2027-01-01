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
WALL,ROCK,TEAL,PANE,ROOF='plazastone','oldgranite','tealpaint','deepglass','gravel'
E4=np.eye(4); PLAZA,FLOOR,ARC=2.19,5.47,5.15
CZ=(0.,-53.5)      # middle of the round plaza
SLITS=19.6+2.93*np.arange(15)
def front(g,W,x0,x1,z0,z1,mat=WALL,y=0.): quad(g,W,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),mat)
def rocks(g,W,x0,x1,z0,z1,lite,h=.60,l=1.25,p=.20,y=0.,seed=1):
    """courses of blocks with a broken face: each bulges by its own amount and breaks along its own line"""
    front(g,W,x0,x1,z0,z1,'oldgranite',y)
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
    for a,b,z in((14.2,24.5,25.0),(24.5,36.5,19.0),(36.5,61.7,top)): front(g,W,*X(a,b),z1,z); bump(g,W,*X(a,b),z-.20,z,.06,'oldgranite'); lite or [bump(g,W,*X(a,b),q-.02,q+.02,.02,'ledger') for q in((z-.95,) if z>14 else ())]
    front(g,W,*X(14.2,61.7),1.5,z0-.05,'oldgranite'); bump(g,W,*X(14.2,61.7),z0-.17,z0-.03,.10,WALL)
    bump(g,W,*X(14.2,61.7),11.92,12.02,.05,WALL); corbels(g,W,[s*(c+1.465) for c in SLITS[:-1]]+[s*17.3],11.92,lite); bump(g,W,*X(14.2,36.5),top-.03,top+.03,.03,'oldgranite')
    for c in(16.5,19.5,22.5): blind(g,W,s*c,18.85,21.70,lite)
    for c in(16.5,19.5,22.5,25.5,28.5,31.5,34.5): blind(g,W,s*c,13.95,16.36,lite)
    # returns and roofs of the steps
    q=lambda x,y0,y1,z0,z1:quad(g,E4,*(((x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)) if s>0 else ((x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1))),WALL); q(s*36.5,0,11.5,top,19.0); q(s*24.5,0,30.,19.0,25.0)
    for a,b,y0,y1,z in((36.5,71.3,0,11.6,top-.25),(24.5,36.5,0,11.6,18.75)): sheet(g,*X(a,b),y0,y1,z,ROOF)
    for a,b,z in((36.5,61.7,top),(24.5,36.5,19.),(14.2,24.5,25.)): sheet(g,*X(a,b),0,.45,z,'oldgranite'); quad(g,E4,(X(a,b)[1],.45,z-.35),(X(a,b)[0],.45,z-.35),(X(a,b)[0],.45,z),(X(a,b)[1],.45,z),WALL)
def _strip(g,W,x0,x1,lite,zs=18.74,top=24.75,z0=12.,sill=None,pitch=5.85):
    """upper wall of the wings: a band of green glass between stubby piers that hang below the sill"""
    zh=21.9; n=max(1,int(round((x1-x0)/pitch))); e=(x1-x0)/n; front(g,W,x0,x1,z0,zs); front(g,W,x0,x1,zh,top); bump(g,W,x0,x1,top-.20,top,.07,'oldgranite'); front(g,W,x0,x1,zs,zh,PANE,.55); quad(g,W,(x0,.0,zs),(x1,0,zs),(x1,.55,zs),(x0,.55,zs),WALL); quad(g,W,(x0,.55,zh),(x1,.55,zh),(x1,0,zh),(x0,0,zh),WALL)
    lite or bump(g,W,x0,x1,top-.97,top-.93,.02,'ledger')
    for i in range(n+1):
        x=np.clip(x0+e*i,x0+.52,x1-.52); bump(g,W,x-.52,x+.52,zs-.05,zh+.05,.28,WALL,.55); bump(g,W,x-.52,x+.52,zs-.05,zh+.05,.16,WALL,0.); bump(g,W,x-.46,x+.46,zs-.78,zs-.05,.30,'oldgranite')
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
    front(g,W,-hx,hx,zl,top); bump(g,W,-hx,hx,top-.20,top,.07,'oldgranite'); lite or bump(g,W,-hx,hx,top-.97,top-.93,.02,'ledger'); sheet(g,-hx,hx,f,14.,top,ROOF); quad(g,E4,(-o2,f,zl),(-o2,back,zl),(o2,back,zl),(o2,f,zl),'oldgranite')
    sheet(g,-hx,hx,f-1.9,back,FLOOR,'plazastone')
    # curtain wall
    B=frame((0,back,0),(1,0,0),(0,1,0),(0,0,1)); front(g,B,-o,o,FLOOR,zl,'bayglass'); nx,nz=(5,4) if lite else (13,9)
    for x in np.linspace(-o,o,nx+1): bump(g,B,x-.045,x+.045,FLOOR,zl,.12,'slatepaint')
    for z in np.linspace(FLOOR,zl,nz+1)[1:-1]: bump(g,B,-o,o,z-.045,z+.045,.10,'slatepaint')
    D=frame((0,back-2.2,0),(1,0,0),(0,1,0),(0,0,1)); G='goldpaint'; bump(g,D,-7.9,7.9,8.05,8.45,.35,G,.20); front(g,D,-7.9,7.9,FLOOR,8.05,'bayglass',.12); sheet(g,-7.9,7.9,back-2.,back,8.44,G)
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
        a,b,z,y0,y1=10.2,18.65,29.75,2.,19.; V=np.array([(8.0,y0,25.),(b,y0,25.),(b,y0,z),(a,y0,z),(8.0,y1,25.),(b,y1,25.),(b,y1,z),(a,y1,z)])*[s,1,1]; F=[[0,1,2,3],[1,5,6,2],[5,4,7,6],[4,0,3,7]]; F=F if s>0 else [f[::-1] for f in F]; ax=[(0,2),(1,2),(0,2),(1,2)]; g.add(V,F,[[tuple(V[i][list(x)]) for i in f] for f,x in zip(F,ax)],I[WALL],.5); sheet(g,*X(a,b),y0,y1,z-.25,ROOF); bump(g,E4@T((0,y0,0)),*X(a,b),z-.18,z,.05,'oldgranite')
    R_,L_=side((71.3,84.5),(-71.3,84.5)); _strip(g,R_,0,L_,lite,z0=2.,pitch=11.9 if lite else 5.94)
    sheet(g,-71.3,71.3,11.5,84.5,top-.35,ROOF); sheet(g,-24.5,24.5,0,11.6,24.7,ROOF)
    for a,b,c,d in((-71.3,71.3,11.5,12.),(-71.3,71.3,84.,84.5),(-71.3,-70.8,11.5,84.5),(70.8,71.3,11.5,84.5)): sheet(g,a,b,c,d,top,'oldgranite')
    c=(0,48); drum(g,c,12.75,12.65,top-.4,36.6,lite=lite); drum(g,c,12.65,12.10,36.6,37.05,lite=lite); drum(g,c,12.10,10.60,37.05,37.35,'oldgranite',lite=lite); drum(g,c,10.60,10.50,37.35,38.35,lite=lite); drum(g,c,10.5,9.1,38.35,38.55,'oldgranite',lite=lite); drum(g,c,9.1,9.1,38.55,39.25,'dark',lite=lite); drum(g,c,9.1,9.65,39.25,39.28,'darkbronze',lite=lite); drum(g,c,9.65,9.65,39.28,39.62,'darkbronze',lite=lite)
    n=24; A_=np.linspace(0,2*np.pi,(8 if lite else n)+1); P=np.array([[(c[0]+r*np.cos(a),c[1]+r*np.sin(a),z) for r,z in((9.65,39.62),(.6,43.30),(.0,43.4))] for a in A_]); grid(g,P,I['oldcopper'],smooth=False,rnd=.5,flip=False)
    lite or [tube(g,[(c[0]+r*np.cos(a),c[1]+r*np.sin(a),z+.02) for r,z in((9.65,39.62),(.6,43.30))],  .05,'oldcopper',4,.3,cap=False) for a in A_[:-1]]
    for i in range(24):
        a=(i+.5)*2*np.pi/24; W=frame((c[0]+12.66*np.cos(a),c[1]+12.66*np.sin(a),0),(-np.sin(a),np.cos(a),0),(-np.cos(a),-np.sin(a),0),(0,0,1)); front(g,W,-.52,.52,35.5,36.7,'smokeglass',-.03); lite or (bump(g,W,-.62,.62,36.62,36.72,.08,WALL),bump(g,W,-.62,.62,35.42,35.52,.08,WALL),[bump(g,W,x-.03,x+.03,35.5,36.7,.05,'slatepaint') for x in(-.5,0,.5)],front(g,W,-.18,.18,37.25,37.45,'dark',.9) if 0 else None)
    # lower parts on the west, the east door and the long hall at the back
    for x0,x1,y0,y1,z in((-80.6,-71.3,9.5,84.5,13.57),(-89.,-80.6,33.,57.,9.5),(71.3,75.2,33.,67.,11.),(-38.5,1.,84.5,119.,16.5)):
        H.ashlar(g,E4,x0,x1,y0,y1,1.,z,WALL,ROOF)
        for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
            w,l=side(p,q); bump(g,w,0,l,z-.18,z+.12,.06,'oldgranite')
            if l>12 and not lite: [slit(g,w@T((0,-.02,0)),x,ARC,min(z-2.4,11.1),True,d=.02) for x in np.arange(3.,l-2.,2.93)]
def _hall(lite):
    S=H.Scene(); g=S.g('b'); [_shoulder(g,s,lite) for s in(-1,1)]; _entrance(S,g,lite); _canopy(S,g,lite); _back(g,lite)
    import memorial
    tube(g,[(0,-.7,25.3),(0,-.7,33.8)],.075,'steel',8); m=memorial._flag(3.5,not lite,1.); g.merge(m,T((-.05,-.7,32.9),rz=np.pi))
    # steps up to the porch between cheeks that step down with them
    n=21; h=(FLOOR-PLAZA)/n; y0,y1=-12.,-3.4; t=(y1-y0)/n
    if lite: quad(g,E4,(-13.,y0,PLAZA),(13.,y0,PLAZA),(13.,y1,FLOOR),(-13.,y1,FLOOR),'oldgranite')
    else: [H.ashlar(g,E4,-13.,13.,y0+t*i,y0+t*(i+1)+.02,PLAZA-.3,PLAZA+h*(i+1),'oldgranite','plazastone') for i in range(n)]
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
        front(m,W,0,3.,open_,top); quad(m,W,(0,d,open_),(3.,d,open_),(3.,0,open_),(0,0,open_),WALL); quad(m,W,(3.,d,open_),(0,d,open_),(0,d,top-.5),(3.,d,top-.5),WALL); z=open_+.78; bump(m,W,0,3.,z,z+.10,.05,WALL,cap=True); bump(m,W,0,3.,top-.18,top,.07,'oldgranite'); corbels(m,W,[1.5],z,lite); lite or bump(m,W,0,3.,top-.95,top-.91,.02,'ledger')
        quad(m,W,(0,-.0,top),(3.,0,top),(3.,.45,top),(0,.45,top),'oldgranite'); quad(m,W,(3.,.45,top-.35),(0,.45,top-.35),(0,.45,top),(3.,.45,top),WALL)
        front(m,W,0,3.,floor-.30,floor,WALL); rocks(m,W,0,3.,base,floor-.30,lite,h=.62,l=1.5,seed=3+k); tube(m,[(0,-.02,floor-.14),(3.,-.02,floor-.14)],.16,WALL,6 if lite else 9,cap=False)
        if not lite:
            for z in(.35,.62,.88,1.12): tube(m,[(0,.55,floor+z),(3.,.55,floor+z)],.022 if z<1.1 else .032,'steel',5,cap=False)
            bump(m,W,.02,.06,floor,floor+1.12,.04,'steel',.57); bump(m,W,2.94,2.98,floor,floor+1.12,.04,'steel',.57)
    for z,mat,up in((floor,'oldgranite',1),(top-.35,ROOF,1),(open_+.9,WALL,0)): q=[(0,0,z),(3.,0,z),(3.,DEEP,z),(0,DEEP,z)]; quad(m,E4,*(q if up else q[::-1]),mat)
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
            lathe(m,[(.40,floor),(.40,open_)],12 if not lite else 8,I['palegranite'],c=tuple((W@np.array([x,.62,0,1]))[:3]),cap=False,rnd=.5)
            if not lite: [lathe(m,[(.41,z-.02),(.41,z+.02)],12,I['seamgrey'],c=tuple((W@np.array([x,.62,0,1]))[:3]),cap=False) for z in Z[1:-1]]
        front(m,W,0,n,open_,top); quad(m,W,(0,.95,open_),(n,.95,open_),(n,0,open_),(0,0,open_),WALL); z=open_+.78; bump(m,W,0,n,z,z+.10,.05,WALL); bump(m,W,0,n,top-.18,top,.07,'oldgranite'); lite or bump(m,W,0,n,top-.95,top-.91,.02,'ledger'); corbels(m,W,(.75,pw+1.15,n-pw-1.15,n-.75),z,lite,w=.5)
        front(m,W,0,n,floor-.30,floor,WALL); o=1.75; tube(m,[(-.05,-.02,floor-.14),(n+.05,-.02,floor-.14)],.17,WALL,6 if lite else 9,cap=True)
        if k in ways:
            zt=floor-.62; zb=base if not ways[k] else ways[k]; [rocks(m,W,a,b,base,floor-.30,lite,h=.64,l=1.55,seed=k+a) for a,b in((0,n/2-o),(n/2+o,n))]; front(m,W,n/2-o,n/2+o,zt,floor-.30); front(m,W,n/2-o,n/2+o,zb,zt,'darkgranite',3.2); [quad(m,W,*q,'oldgranite') for q in(((n/2-o,0,zb),(n/2-o,3.2,zb),(n/2-o,3.2,zt),(n/2-o,0,zt)),((n/2+o,3.2,zb),(n/2+o,0,zb),(n/2+o,0,zt),(n/2+o,3.2,zt)),((n/2-o,3.2,zt),(n/2+o,3.2,zt),(n/2+o,0,zt),(n/2-o,0,zt)))]
            if not ways[k]: H.ashlar(m,W,n/2-o-.25,n/2+o+.25,-1.25,3.2,base,base+1.42,'oldgranite','oldgranite')
        else: rocks(m,W,0,n,base,floor-.30,lite,h=.56,l=1.3,seed=k+9)
        if not lite:
            for a,b in((pw+1.6,n-pw-1.6),): [tube(m,[tuple((W@np.array([x,.62,floor+z,1]))[:3]) for x in(a,b)],.022 if z<1.1 else .032,'steel',5,cap=False) for z in(.35,.62,.88,1.12)]; [tube(m,[tuple((W@np.array([x,.62,floor+z,1]))[:3]) for z in(0,1.12)],.03,'steel',5) for x in(a,(a+b)/2,b)]
    q=[(0,0),(l,0),(l,DEEP),(0,DEEP)]; quad(m,E4,*[(*p,floor) for p in q],'oldgranite'); quad(m,E4,*[(*p,open_+.05) for p in q][::-1],WALL); quad(m,E4,*[(*p,top) for p in q],ROOF)
    # the round room: four doorways under one ring
    r=3.55; zd=floor+3.35
    for inw,rr in((False,r),(True,r-.28)):
        drum(m,c,rr,rr,zd,open_+.06,'oldgranite',36,lite,inward=inw); h=np.radians(27)
        for k in range(4): drum(m,c,rr,rr,floor,zd,'pavecast',36,lite,k*np.pi/2+h,(k+1)*np.pi/2-h,inward=inw)
    for k in range(4):
        h=np.radians(27)
        for a in(k*np.pi/2+h,k*np.pi/2-h): p=lambda q,z:(c[0]+q*np.cos(a),c[1]+q*np.sin(a),z); Q=[p(r,floor),p(r-.28,floor),p(r-.28,zd),p(r,zd)]; quad(m,E4,*(Q if a>k*np.pi/2 else Q[::-1]),'pavecast'); 
    A=np.linspace(0,2*np.pi,37 if not lite else 13); P=np.array([[(c[0]+q*np.cos(a),c[1]+q*np.sin(a),zd) for q in(r-.28,r)] for a in A]); grid(m,P,I['pavecast'],smooth=False,rnd=.4,flip=False)
    drum(m,c,4.2,4.2,top-.1,top+roofup,'oldgranite',48,lite); disc(m,c,4.2,top+roofup,'oldgranite',48,0,lite)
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
# ---------------------------------------------------------------- plaza, banks, steps
RP=43.6; A0,A1=np.arcsin(3.5/RP),np.arccos(14.2/RP)      # wall of the plaza: from the cross path to the porch stairs
def laid(g,P,mat,uv=None,to=None,smooth=False,rnd=.5):
    """sheet over a grid of points, its face turned up or towards the point `to`"""
    P=np.asarray(P,float); n=np.cross(P[1:,:-1]-P[:-1,:-1],P[:-1,1:]-P[:-1,:-1]); c=P[:-1,:-1]; s=n[...,2].sum() if to is None else (n*(np.asarray(to,float)-c)).sum(); grid(g,P,I[mat],uv=P[...,:2] if uv is None else uv,smooth=smooth,rnd=rnd,flip=s<0)
def line(d,n=26,x0=13.):
    """line on the bank at the distance d from the water: round the plaza, then straight to the gallery"""
    r=60-d; yj=-22.5+d; a=np.linspace(-np.arccos(x0/r),np.arcsin(max(-1.,min(yj/r,.05))),n); P=np.c_[r*np.cos(a),CZ[1]+r*np.sin(a)]; x=np.linspace(P[-1,0],61.7,5)[1:]; return np.r_[P,np.c_[x,np.full(4,CZ[1]+yj)]]
BANK=((0,-1.3),(0,-.35),(.75,-.35),(5,.40),(5,.68),(9,1.30),(9,1.58),(12.4,2.0),(12.4,PLAZA),(16.4,PLAZA))
def _ring(a,z,out=0.): r=RP+.34*(z-PLAZA)/3.3-out; return np.stack([r*np.cos(a),CZ[1]+r*np.sin(a),z],-1)
def _crest(a): return PLAZA+.42+(FLOOR-PLAZA-.42)*np.clip((a-A0)/(A1-A0-.14),0,1)**.95
def _figures(L,Hh,nu,nv,seed):
    """low relief of advancing soldiers: heights over a grid, row upon row"""
    R=np.random.default_rng(seed); U,V=np.meshgrid(np.linspace(0,L,nu),np.linspace(0,Hh,nv),indexing='ij'); Z=np.zeros(U.shape)
    def cap(p,q,r0,r1,h,o):
        p,q=np.array(p),np.array(q); d=q-p; t=np.clip(((U-p[0])*d[0]+(V-p[1])*d[1])/max(d@d,1e-6),0,1); r=r0+(r1-r0)*t; e=np.hypot(U-p[0]-d[0]*t,V-p[1]-d[1]*t)/r; np.maximum(Z,np.where(e<1,o+h*np.sqrt(np.clip(1-e*e,0,1)),0),out=Z)
    for row,(z0,o,n) in enumerate(((.95,.0,int(L/.95)),(.10,.07,int(L/.85)))):
        for k in range(n):
            x=(k+.5+R.uniform(-.2,.2))*L/n; s=R.uniform(.92,1.1); l=R.uniform(.05,.32); hip=np.array([x,z0+.86*s]); ch=hip+[l*.9,.52*s]; hd=ch+[l*.35,.34*s]
            cap(hip,ch,.17,.23,.13,o); cap(hd,hd+[.03,.05],.12,.13,.15,o+.02); cap(hd+[-.15,.07],hd+[.17,.05],.075,.06,.17,o+.02)
            for q in(-1,1): kn=hip+[q*R.uniform(.10,.30)+l*.5,-.42*s]; cap(hip,kn,.12,.09,.11,o); cap(kn,kn+[-R.uniform(.05,.30),-.42*s],.09,.07,.09,o)
            el=ch+[R.uniform(.12,.34),R.uniform(-.28,.05)]; ha=el+[R.uniform(.12,.32),R.uniform(.0,.30)]; cap(ch+[.05,.06],el,.085,.07,.15,o); cap(el,ha,.07,.055,.16,o)
            if R.random()<.75: a=R.uniform(.25,1.0); cap(ha-np.array([np.cos(a),np.sin(a)])*.45,ha+np.array([np.cos(a),np.sin(a)])*.55,.04,.03,.19,o)
    for _ in range(int(L*1.2)): p=(R.uniform(0,L),R.uniform(Hh*.72,Hh)); cap(p,(p[0]+R.uniform(.3,1.),p[1]+R.uniform(-.1,.2)),.16,.08,.05,0)
    return Z*np.clip(np.minimum(np.minimum(U,L-U),np.minimum(V,Hh-V))/.15,0,1)
def _half(lite):
    """everything on one side of the middle line"""
    from cheongnam import tuft
    m=M(); N=9 if lite else 26; C=(*CZ,PLAZA+1.5); seg=lambda a,b,n:np.linspace(a,b,max(2,n//3 if lite else n))
    for (d0,z0),(d1,z1) in zip(BANK[:-1],BANK[1:]):
        A,B=line(d0,N),line(d1,N); P=np.array([np.c_[A,np.full(len(A),z0)],np.c_[B,np.full(len(B),z1)]])
        if d0==d1:
            s=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]; laid(m,P,'oldgranite',uv=np.array([np.c_[s,np.full(len(s),z)] for z in(z0,z1)]),to=(0,-400.,0)); K=line(d0+.34,N); laid(m,np.array([np.c_[A,np.full(len(A),z1+.02)],np.c_[K,np.full(len(K),z1+.02)]]),'plazastone')
        else: laid(m,P,'oldgranite' if d0==0 else 'ashbrick' if d0>12 else 'lawn',smooth=d0>0 and d0<12)
    # cross path to the middle pavilion
    a=np.linspace(np.arcsin(-6.1/RP),A0,6); e=np.c_[RP*np.cos(a),CZ[1]+RP*np.sin(a),np.full(6,PLAZA)]; laid(m,np.array([e,np.c_[np.full(6,72.),e[:,1],e[:,2]]]),'ashbrick')
    # the leaning wall and the turf behind it
    th=seg(A0,A1,73); zt=_crest(th); O=seg(0,1,5); far=[]
    for t in th: c,s=np.cos(t),np.sin(t); k=min(61.7/max(c,1e-6),53.5/max(s,1e-6)); p=(k*c,CZ[1]+k*s); h=4.85 if k*s>53.4 else min(4.1+.75*np.clip((p[1]+14)/14,0,1),PLAZA+.5+.42*(p[1]+50)); far.append((*p,h))
    far=np.array(far); near_=_ring(th,zt,-.30); laid(m,np.array([near_*(1-o)+far*o+np.array([0,0,1])*np.sin(o*np.pi)[...,None]*.0 for o in O]),'lawn',smooth=True)
    s=th*RP; laid(m,np.array([_ring(th,np.full(len(th),PLAZA)),_ring(th,zt)]),'oldgranite',uv=np.array([np.c_[s,np.full(len(s),PLAZA)],np.c_[s,zt]]),to=C); laid(m,np.array([_ring(th,zt+.05,.06),_ring(th,zt+.05,-.34)]),'plazastone'); laid(m,np.array([_ring(th,zt-.12,.06),_ring(th,zt+.05,.06)]),'plazastone',uv=np.array([np.c_[s,zt-.12],np.c_[s,zt+.05]]),to=C)
    e0=_ring(np.array([A0]),np.array([PLAZA]))[0]; quad(m,E4,tuple(e0),(61.7,e0[1],PLAZA),(61.7,e0[1],far[0,2]),(*e0[:2],zt[0]),'oldgranite')
    o0,o1,r1=np.radians(63.6),np.radians(68.4),np.radians(51.)       # service door, panel of figures
    def patch(t0,t1,z0,z1,mat,out,n=6): t=np.linspace(t0,t1,n); laid(m,np.array([_ring(t,np.full(n,z0),out),_ring(t,np.full(n,z1),out)]),mat,uv=np.array([np.c_[t*RP,np.full(n,z)] for z in(z0,z1)]),to=C)
    patch(o0,o1,PLAZA,PLAZA+2.5,'dark',.02); [patch(t0,t1,PLAZA,PLAZA+2.62,'plazastone',.05,3) for t0,t1 in((o0-.006,o0+.002),(o1-.002,o1+.006))]; patch(o0-.006,o1+.006,PLAZA+2.5,PLAZA+2.72,'plazastone',.06)
    if not lite:
        R=np.random.default_rng(5); t=A0+.012
        while t<r1-.012:     # upright slabs of uneven height
            w=min(R.uniform(.72,1.05)/RP,r1-t); top=float(_crest(np.array([t+w/2]))[0])-.14; z=PLAZA
            while z<top-.02:
                h=min(R.uniform(.55,1.5),top-z); h=top-z if top-z-h<.3 else h; q=.014; T_=np.array([t+q/RP,t+w-q/RP]); p=R.uniform(.03,.06); F=[_ring(T_,np.full(2,v),p) for v in(z+q,z+h-q)]; laid(m,np.array(F),'pierstone' if 0 else 'plazastone',uv=np.array([np.c_[T_*RP,np.full(2,v)] for v in(z,z+h)]),to=C,rnd=R.uniform(.2,.8)); laid(m,np.array([_ring(T_,np.full(2,z+h-q),p),_ring(T_,np.full(2,z+h-q),0)]),'plazastone',rnd=.5); z+=h
            t+=w
        L=(o0-.02-r1)*RP; nu,nv=int(L/.075),38; zc=float(_crest(np.array([r1+.1]))[0])-.2; Z=_figures(L,zc-PLAZA-.12,nu,nv,11); T_=np.linspace(r1,o0-.02,nu); ZZ=np.linspace(PLAZA+.12,zc,nv); P=np.stack([_ring(T_,np.full(nu,z),.05+Z[:,j]) for j,z in enumerate(ZZ)],1); laid(m,P,'pavewash' if 0 else 'plazastone',uv=np.stack(np.broadcast_arrays(T_[:,None]*RP,ZZ[None,:]),-1)*.0+.3,to=C,smooth=True)
    # skylights
    for x,y in((18.6,-4.2),(21.6,-4.2),(24.6,-4.2)):
        z=4.80; b=1.15; A=[(x-b,y-b,z),(x+b,y-b,z),(x+b,y+b,z),(x-b,y+b,z)]; top=(x,y,z+1.15); box(m,(x,y,z-.05),(2.6,2.6,.3),0,I['oldgranite'],.5)
        for p,q in zip(A,A[1:]+A[:1]): V=np.array([p,q,top],float)+[0,0,.1]; m.add(V,[[0,1,2]],[[(0,0),(2.3,0),(1.15,1.5)]],I['tealglass'],.5); lite or tube(m,[V[0],V[2]],.05,'tealpaint',5)
    # the great steps with their ramp, planters and stepped side walls
    y0,y1,n=-126.94,-98.7,18; t=(y1-y0)/n; h=PLAZA/n; quad(m,E4,(0,y0,0),(2.55,y0,0),(2.55,y1,PLAZA),(0,y1,PLAZA),'ashbrick')
    if lite: quad(m,E4,(2.55,y0,0),(7.56,y0,0),(7.56,y1,PLAZA),(2.55,y1,PLAZA),'oldgranite')
    else:
        for i in range(n): a=y0+t*i; quad(m,E4,(2.55,a,h*i-.05),(7.56,a,h*i-.05),(7.56,a,h*(i+1)),(2.55,a,h*(i+1)),'oldgranite'); quad(m,E4,(2.55,a,h*(i+1)),(7.56,a,h*(i+1)),(7.56,a+.42,h*(i+1)),(2.55,a+.42,h*(i+1)),'plazastone'); quad(m,E4,(2.55,a+.42,h*(i+1)),(7.56,a+.42,h*(i+1)),(7.56,a+t,h*(i+1)),(2.55,a+t,h*(i+1)),'oldgranite')
        V=np.array([(2.55,y1,PLAZA+.03),(2.55,y0,.03),(2.55,y0,-.2),(2.55,y1,PLAZA-.35)]); m.add(V,[[0,1,2,3],[3,2,1,0]],None,I['oldgranite'],.5); box(m,(2.47,(y0+y1)/2,PLAZA/2+.03),(.20,np.hypot(y1-y0,PLAZA),.05),0,I['oldgranite'],.5,T=T((0,(y0+y1)/2,PLAZA/2),rx=np.arctan2(PLAZA,y1-y0))@T((0,-(y0+y1)/2,-PLAZA/2)))
    e=(y1-y0)/4
    for i in range(4):
        a=y0+e*i; z=PLAZA*(i+.12)/4+.52; H.ashlar(m,E4,7.56,9.8,a,a+e+.02,-.4,z,'plazastone','plazastone'); sheet(m,7.78,9.58,a+.22,a+e-.2,z+.012,'duff')
    sheet(m,9.8,13.,y0,y1,.0,'lawn'); k=6; e=(y1-y0)/k
    for i in range(k):
        a=y0+e*i; zg=PLAZA*(i+.5)/k; z=zg+1.0; H.ashlar(m,E4,12.45,12.85,a,a+e+.01,-1.4,z-.52,'plazastone','plazastone'); H.ashlar(m,E4,12.38,12.92,a-.03,a+e+.03,z-.14,z+.04,'plazastone','plazastone'); sheet(m,9.8,12.45,a,a+e,zg+.1,'lawn'); quad(m,E4,(9.8,a,zg-.6),(12.45,a,zg-.6),(12.45,a,zg+.1),(9.8,a,zg+.1),'plazastone')
        for y in np.linspace(a+.14,a+e-.14,3 if lite else 9): box(m,(12.65,y,z-.33),(.40,.28,.40),0,I['plazastone'],.5)
    H.ashlar(m,E4,9.8,12.9,y0-.12,y0+.3,-1.4,.62,'plazastone','plazastone'); sheet(m,0,13.,y1,-95.,PLAZA,'ashbrick')
    for x in((3.4,6.2,9.0) if not lite else ()): lathe(m,[(.0,PLAZA),(.18,PLAZA+.01),(.26,PLAZA+.18),(.24,PLAZA+.37),(.13,PLAZA+.50),(0,PLAZA+.54)],14,I['plazastone'],c=(x,-97.6,0))
    # bridge over the arm of the pond behind the gallery
    zb,x0,x1=PLAZA,71.,90.; B=[(frame((x0,-56.2,0),(1,0,0),(0,1,0),(0,0,1))),(frame((x1,-50.8,0),(-1,0,0),(0,-1,0),(0,0,1)))]
    for W in B: wall(m,W,0,x1-x0,-1.6,zb-.25,[hole(x,-1.6,5.4,.95,1.5) for x in(5.,13.)],'rawgranite',deep=5.4); bump(m,W,0,x1-x0,zb-.25,zb+.02,.10,'plazastone'); bump(m,W,0,x1-x0,zb+.02,zb+.95,.0,'plazastone'); quad(m,W,(x1-x0,.28,zb),(0,.28,zb),(0,.28,zb+.95),(x1-x0,.28,zb+.95),'plazastone'); bump(m,W@T((0,.14,0)),-.05,x1-x0+.05,zb+.95,zb+1.10,.20,'plazastone'); quad(m,W,(0,-.06,zb+1.1),(x1-x0,-.06,zb+1.1),(x1-x0,.34,zb+1.1),(0,.34,zb+1.1),'plazastone')
    sheet(m,x0,x1,-56.2,-50.8,zb,'ashbrick'); return m
def _clipped(lite,r=1.02,h=.86,n=620):
    """clipped round bush"""
    from cheongnam import tuft
    m=M(); R=np.random.default_rng(3); a=np.linspace(0,np.pi/2,5 if lite else 9); k=12 if lite else 26; A=np.linspace(0,2*np.pi,k+1); P=np.array([[(r*w*np.cos(v)**.8*np.cos(u),r*w*np.cos(v)**.8*np.sin(u),h*w*np.sin(v)) for u in A] for v in a for w in [1+.025*np.sin(3*A[1]+v*7)]]); P[1:-1,:-1]*=1+.035*(R.random((len(a)-2,k,1))-.5); P[:,-1]=P[:,0]; grid(m,P[::-1],I['hedgegreen'],smooth=True,rnd=.5)
    for _ in range(0 if lite else n//3): u,t=R.uniform(0,2*np.pi),np.arcsin(R.uniform(.02,1.)); tuft(m,(r*np.cos(t)**.8*np.cos(u),r*np.cos(t)**.8*np.sin(u),h*np.sin(t)),.055,'boxsprig',R)
    return m
def _stone(lite,first=False):
    """slab of black stone for a country that sent troops: an upright with a gilded wreath, its foot swept forward like a prow"""
    m=M(); w=.40; prof=[(.22,0),(.22,2.75),(-.14,2.75),(-.16,1.35),(-.24,.95),(-.42,.62),(-.72,.42),(-1.15,.34),(-1.75,.46),(-1.60,.30),(-1.05,.12),(-.95,0)]
    W=frame((-w,0,0),(0,1,0),(0,0,1),(1,0,0)); extrude(m,np.array(prof)[::1],2*w,I['blackstone'],T=W@T((0,0,w)),rnd=.5)
    if first:
        q=M(); lathe(q,[(0,-.05),(.72,-.05),(.72,.05),(0,.05)],28 if not lite else 12,I['blackstone']); m.merge(q,frame((0,-.24,1.85),(1,0,0),(0,0,1),(0,-1,0)))
        if not lite:
            for s in(-1,1):
                for a in np.linspace(-1.35,1.0,13): c=np.array([s*.56*np.cos(a),-.31,1.85+.56*np.sin(a)]); tg=np.array([-s*np.sin(a),0,np.cos(a)]); [m.add(np.array([c,c+tg*.10+np.array([s*np.cos(a),0,np.sin(a)])*.055*q,c+tg*.19+np.array([s*np.cos(a),0,np.sin(a)])*.07*q,c+tg*.11]),[[0,1,2,3],[3,2,1,0]],None,I['goldpaint'],.5) for q in(-1,1)]
            [box(m,(0,-.30,1.85+z),(.5-abs(z)*.35,.012,.018),0,I['white'],.5) for z in np.linspace(-.25,.25,8)]
    else:
        a=np.linspace(0,2*np.pi,9 if lite else 25); tube(m,[(.25*np.cos(q),-.235,1.62+.25*np.sin(q)) for q in a],.062,'goldpaint',5 if lite else 8,cap=False)
        if not lite: [box(m,(0,-.155,2.55-.1*i),(.15,.01,.055),0,I['goldleaf'],.5) for i in range(5)]; [box(m,(-.18,-.158,1.15-.05*i),(.26,.01,.014),0,I['white'],.5) for i in range(5)]
    return m
def _pole(lite,h=10.): m=M(); tube(m,[(0,0,0),(0,0,h*.5),(0,0,h)],[.065,.055,.035] if 0 else .05,'steel',5 if lite else 8); lathe(m,[(0,h),(.07,h+.06),(0,h+.14)],6,I['goldpaint'],cap=False); lathe(m,[(.16,0),(.16,.12),(.08,.16)],8,I['steel'],cap=False); return m
EAST=('un','usa','australia','canada','newzealand','turkey','southafrica','belgium','ethiopia','sweden','norway'); WEST=('korea','uk','france','netherlands','greece','philippines','thailand','colombia','luxembourg','denmark','italy')
UNITS=(('unitpurple','yellow',0),('unitrose','white',0),('unitpurple','white',1),('postred','yellow',0),('cleanwhite','navy',0),('cleanwhite','postred',0),('unitrose','yellow',1))
def _ensign(a,b,bar): return lambda u,v:b if np.hypot((u-.5)*1.5,(v-.58)*1.1)<(.20 if not bar else .15)*(1+.22*np.cos(5*np.arctan2(v-.58,(u-.5)*1.5)-np.pi/2)) or (.24<u<.76 and .17<v<.25) else a
def _plaza(lite):
    import wargarden as wg, memorial
    S=H.Scene(); g=S.g('b'); k='_far' if lite else ''; h=_half(lite); g.merge(h); g.merge(h,np.diag([-1.,1,1,1])); put=lambda n,f,X:(S.lib.setdefault(n+k,('m',f())) if n+k not in S.lib else None,S.put(n+k,X))
    # paving of the round plaza: dark setts outside, a pale ring, a dark disc with a medallion
    def band(r0,r1,mat,z=0.,a=(0,2*np.pi)): n=int((24 if lite else 96)*(a[1]-a[0])/(2*np.pi))+2; A=np.linspace(*a,n); laid(g,np.array([[(r*np.cos(t),CZ[1]+r*np.sin(t),PLAZA+z) for t in A] for r in(r0,r1)]),mat,uv=np.array([[(t*(r0+r1)/2,r) for t in A] for r in(r0,r1)]))
    for r0,r1,mat in((.01,1.5,'darkbronze'),(1.5,3.2,'granite'),(3.2,10.6,'darkgranite'),(10.6,11.4,'granite'),(11.4,29.,'plazastone'),(29.,29.8,'granite'),(29.8,41.4,'oldgranite'),(41.4,43.7,'granite')): band(r0,r1,mat)
    for i in range(8): a=(i+.5)*np.pi/4; d=np.array([np.cos(a),np.sin(a)]); q=np.array([-d[1],d[0]])*.6; c=np.array(CZ); P=[c+d*11.4-q,c+d*29-q,c+d*29+q,c+d*11.4+q]; quad(g,E4,*[(*p,PLAZA+.02) for p in P],'granite')
    for i in range(24):
        a=(i+.5)*np.pi/12; w=.095
        for r0,r1,b0,b1 in((32.,33.1,-w,w),(38.,39.1,-w,w)) if i%2 else ((35.,36.1,-w,w),(32.,39.1,w-.03,w)): band(r0,r1,'granite',.02,(a+b0,a+b1))
    for s,names in((1,EAST),(-1,WEST)):
        for i,f in enumerate(names):
            a=np.radians(48.6-4.25*i); r=42.0; p=(s*r*np.cos(a),CZ[1]+r*np.sin(a),PLAZA); rz=(np.pi/2-a)*-1 if s>0 else np.pi/2-a; X=T(p,rz=rz); put('unstone' if i==0 and s>0 else 'troopstone',lambda:_stone(lite,i==0 and s>0),X)
            q=(s*(r+.75)*np.cos(a),CZ[1]+(r+.75)*np.sin(a),PLAZA); put('warpole',lambda:_pole(lite),T(q)); nu,nv=(3,3) if lite else (14,10)
            def fl(f=f): m=M(); memorial._cloth(m,2.2,1.45,not lite,1.) if f=='korea' else wg.cloth(m,wg.FLAGS[f],2.3,1.5,nu,nv,ph=i*.9); return m
            put('troop_'+f,fl,T((q[0]+.06,q[1],q[2]+9.1 if f=='korea' else q[2]+9.85),rz=-.25+.06*(i%3)))
        a=np.radians(np.linspace(50.6,2.5,24)); laid(g,np.array([[(s*r*np.cos(t),CZ[1]+r*np.sin(t),PLAZA+.05) for t in a] for r in(39.9,43.55)]),'darkgranite')
        for i in range(19):
            a=np.radians(-73.5+2.6*i); q=(s*46*np.cos(a),CZ[1]+46*np.sin(a),PLAZA); put('warpole',lambda:_pole(lite),T(q)); u=i*5//3%len(UNITS) if s>0 else (i//2+2)%len(UNITS)
            def un(u=u): m=M(); wg.cloth(m,_ensign(*UNITS[u]),2.3,1.5,*((3,3) if lite else (22,16)),ph=u*1.3); return m
            put(f'unit{u}',un,T((q[0]+.06,q[1],q[2]+9.85),rz=-.3+.05*(i%4)))
        t=(28.24)/4
        for i in range(4): z=PLAZA*(i+.12)/4+.52; put('clipped',lambda:_clipped(lite),T((s*8.68,-126.94+t*i+2.1,z))@np.diag([1.,1.25,1,1])); put('redbed',lambda:_flowers(lite),T((s*8.68,-126.94+t*i+4.9,z)))
        L=line(13.2,40); d=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; X=np.arange(2.,d[-1]-1.,1.55); put('hedgeball',lambda:_clipped(lite,.95,.85,170),[T((s*np.interp(x,d,L[:,0]),np.interp(x,d,L[:,1]),PLAZA),rz=x) for x in X])
    return S
def _flowers(lite):
    from cheongnam import tuft
    m=M(); R=np.random.default_rng(8)
    for _ in range(14 if lite else 130): tuft(m,(R.uniform(-.85,.85),R.uniform(-1.5,1.5),.06+R.uniform(0,.10)),.22 if lite else .09,'redsprig' if R.random()<.55 else 'boxsprig',R)
    return m
def warplaza(): return _plaza(True),_plaza(False),[pt('troopstones',27.3,-22.,PLAZA+1.8,(-.6,-.8,0)),pt('reliefwall',21.5,-15.,PLAZA+1.5,(-.45,-.9,0))]
MAKE=dict(hall625=hall625,namesgallery=gallery,warplaza=warplaza)
