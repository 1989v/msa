"""The National Museum of Korea at Yongsan: one granite wall almost three hundred metres long with a great opening in it, the glass drum and the open yard behind it,
the glass wings, the stepped way up from the pond, the tea house over the water and the eight-sided pavilion on its island.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres. All of them share one origin, the foot of the wall 23 m from its west end; z=0 is the upper plaza."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
from square import deck
from tilemuseum import side,sheet
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
E4=np.eye(4); WALL,STRIP,PANE,STEEL,DIM,PAVE='museumslab','museumstrip','duskglass','tubegrey','postdark','plazastone'
X0,X1,TOP,T_=-23.,273.5,27.62,2.48           # the wall: its ends, its height and its thickness
OPEN=(7.67,66.18,-.3,21.3)                   # the great opening
WINDOW=(79.9,91.7,2.25,15.2)                 # the window with the slanting sill
DOOR=(261.6,271.8,-.3,13.2)
SLITS=[(c-.55,c+.55,.5,13.2) for c in np.linspace(228.15,244.65,6)]
NOTCH=[(c-.42,c+.42,23.9,TOP) for c in np.linspace(179.7,220.9,17)]
DC,RING,TILT=(77.4,33.3),8.45,.12            # the drum: its middle, the height of the rail round it and how far it leans in for each metre
radius=lambda z:22.3-TILT*(z-RING)
CEIL,ROOF=21.1,26.0
at=lambda r,a,z:(DC[0]+r*np.cos(a),DC[1]+r*np.sin(a),z)
def face(g,W,x0,x1,z0,z1,y=0.,mat=WALL,rnd=.5):
    """slabs of 1.7 by 1.015 m: the courses run on at the same height round every corner"""
    u0=1.7*40*round((x0+x1)/2/68); V=np.array([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],float); uv=[((x-u0)*1.5/1.7,(z-.82)*.62/1.015) for x,_,z in V]; g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[uv],I[mat],rnd)
def slabbed(g,W,x0,x1,z0,z1,y=0.,holes=(),seam=6.25,start=79.88,mat=WALL):
    """a wall of slabs in bays, each bay of its own shade, with rectangular openings left out"""
    X=sorted({x0,x1,*[v for h in holes for v in h[:2] if x0<v<x1],*[v for k in range(-60,60) for v in [start+seam*k] if x0+.3<v<x1-.3]})
    for a,b in zip(X[:-1],X[1:]):
        z=z0; r=(round((a+b)/2/seam*7)*.137)%1.
        for h in sorted((h for h in holes if h[0]<(a+b)/2<h[1]),key=lambda h:h[2]):
            if h[2]>z+1e-3: face(g,W,a,b,z,h[2],y,mat,r)
            z=max(z,h[3])
        if z<z1-1e-3: face(g,W,a,b,z,z1,y,mat,r)
def flank(g,x,y0,y1,z0,z1,out,mat=WALL):
    """upright face in the plane x, looking towards out = 1 (east) or -1 (west)"""
    W,L=side((x,y0),(x,y1)) if out>0 else side((x,y1),(x,y0)); face(g,W,0,L,z0,z1,0.,mat)
def glaze(g,W,x0,x1,z0,z1,cw,ch,lite,y=0.,p=.10,mat=PANE,bold=2,frame_=STEEL,o=0):
    """glass wall: sheets about cw by ch, caps over the joints, every bold-th post deeper"""
    nx,nz=max(1,round((x1-x0)/cw)),max(1,round((z1-z0)/ch)); V=np.array([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],float); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(o,0),(o+nx,0),(o+nx,nz),(o,nz)]],I[mat],.5)
    if lite: return
    for i,x in enumerate(np.linspace(x0,x1,nx+1)): w=.05 if i%bold else .09; x=np.clip(x,x0+w,x1-w); bump(g,W,x-w,x+w,z0,z1,p if i%bold else p*1.9,frame_,y,cap=False)
    for z in np.linspace(z0,z1,nz+1): z=np.clip(z,z0+.04,z1-.04); bump(g,W,x0,x1,z-.035,z+.035,p*.8,frame_,y)
def block(g,x0,x1,y0,y1,z0,z1,mat,top=None):
    """plain box standing on z0: four walls and a lid"""
    for p,q in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): W,L=side(p,q); quad(g,W,(0,0,z0),(L,0,z0),(L,0,z1),(0,0,z1),mat)
    sheet(g,x0,x1,y0,y1,z1,top or mat)
# ---------------------------------------------------------------- the great wall
COURSE=lambda j:-.195+1.015*j
def cuts(a,b,H_):
    """what is left of the stretch from a to b outside the stretches in H_"""
    L=[(a,b)]
    for p,q in H_: L=[s for u,v in L for s in((u,min(v,p)),(max(u,q),v)) if s[1]-s[0]>.02]
    return L
def courses(g,W,x0,x1,z0,z1,holes=(),y=0.,w=.024):
    """level joints that run on through the whole length of the wall"""
    for j in range(28):
        z=COURSE(j)
        if z0+.1<z<z1-.1: [quad(g,W,(a,y-.012,z-w/2),(b,y-.012,z-w/2),(b,y-.012,z+w/2),(a,y-.012,z+w/2),'seamgrey') for a,b in cuts(x0,x1,[h[:2] for h in holes if h[2]<z<h[3]])]
def upright(g,holes,seam=6.25,start=79.88):
    """upright joints: slabs of five widths fill every bay in another order on each course, here and there a narrow one a shade darker"""
    R=np.random.default_rng(8); B=(1.72,1.28,.62,1.53,1.10); ok=lambda x,z:not any(h[0]-.03<x<h[1]+.03 and h[2]-.5<z<h[3]+.5 for h in holes)
    for k in range(-17,32):
        a=start+seam*k
        for j in range(27):
            z0,z1=COURSE(j),min(COURSE(j+1),TOP); x=a; z=(z0+z1)/2
            for i,w in enumerate(R.permutation(B)):
                if X0+.1<x<X1-.1 and ok(x,z): b=.016 if i else .024; quad(g,E4,(x-b/2,-.011,z0),(x+b/2,-.011,z0),(x+b/2,-.011,z1),(x-b/2,-.011,z1),'seamgrey')
                if w<.7 and R.random()<.62 and X0+.1<x and x+w<X1-.1 and ok(x,z) and ok(x+w,z): quad(g,E4,(x+.01,-.006,z0+.013),(x+w-.01,-.006,z0+.013),(x+w-.01,-.006,z1-.013),(x+.01,-.006,z1-.013),STRIP)
                x+=w
def _rough():
    """slab with a split face that stands out of the wall"""
    S_=[]
    for k in range(3):
        R=np.random.default_rng(40+k); m=M(); nx,nz=4,6; x=np.linspace(-.5,.5,nx); z=np.linspace(0,1,nz); d=-.07-.03*R.random((nx,nz)); d[0,:]=d[-1,:]=-.06; d[:,0]=d[:,-1]=-.06
        P=np.array([[(x[i]*.98,d[i,j],z[j]*.985) for j in range(nz)] for i in range(nx)]); grid(m,P,I[WALL],smooth=False,rnd=.5,flip=False)
        for A,B in((P[0],P[0]*[1,0,1]),(P[-1]*[1,0,1],P[-1]),(P[:,-1]*[1,0,1],P[:,-1]),(P[:,0],P[:,0]*[1,0,1])): m.add(np.array([A[0],A[-1],B[-1],B[0]]),[[3,2,1,0]],None,I[STRIP],.5)
        S_.append(m)
    return S_
def _relief(S,g,holes):
    """narrow slabs with a split face that stand out of the lower nine courses, set close together in the lowest two"""
    for k,m in enumerate(_rough()): S.lib[f'splitslab{k}']=('m',m)
    R=np.random.default_rng(6); clear=lambda a,b,z0,z1:not any(h[0]-.12<b and h[1]+.12>a and h[2]-.05<z1 and h[3]+.05>z0 for h in holes)
    for j in range(9):
        z0=COURSE(j); z1=z0+1.015; step=.98 if j<2 else 1.7; x=X0+.5+R.random()*step
        while x<X1-1.:
            w=.40 if j<2 else R.choice([.42,.60,.78],p=[.5,.32,.18])
            if clear(x,x+w,z0,z1) and R.random()<(.96 if j<2 else .80):
                S.put(f'splitslab{R.integers(3)}',T((x+w/2,0,z0+.01),s=(w,R.uniform(.7,1.15),1.0)))
            x+=step*R.uniform(.92,1.08)
def _wall(S,g,lite):
    X=(140.3-4.3,140.3,.4,23.5); HO=[OPEN,WINDOW,DOOR,X,*SLITS,*([] if lite else NOTCH)]; slabbed(g,E4,X0,X1,-.3,TOP,0.,HO)
    back=frame((0,T_,0),(-1,0,0),(0,-1,0),(0,0,1)); flip=lambda h:(-h[1],-h[0],h[2],h[3]); slabbed(g,back,-103.,-X0,-.3,TOP,0.,[flip(h) for h in(OPEN,(83.2,91.7,9.15,15.2))],start=-79.88); slabbed(g,back,-X1,-103.,17.,TOP,0.,[] if lite else [flip(h) for h in NOTCH],start=-79.88)
    courses(g,E4,X0,X1,-.3,TOP,HO,w=.030 if lite else .024); lite or upright(g,HO); courses(g,back,-103.,-X0,-.3,TOP,[flip(h) for h in(OPEN,(83.2,91.7,9.15,15.2))]); courses(g,back,-X1,-103.,17.,TOP)
    flank(g,X0,0,T_,-.3,TOP,-1); flank(g,X1,0,T_,-.3,TOP,1); [courses(g,side(*q)[0],0,T_,-.3,TOP) for q in(((X0,T_),(X0,0)),((X1,0),(X1,T_)))]; lite or [courses(g,side(*q)[0],0,T_,-.3,OPEN[3]) for q in(((OPEN[0],0),(OPEN[0],T_)),((OPEN[1],T_),(OPEN[1],0)))]; sheet(g,X0-.06,X1+.06,-.06,T_+.06,TOP+.06,'sheetgrey'); bump(g,E4,X0-.06,X1+.06,TOP-.07,TOP+.06,.06,'seamgrey'); bump(g,back,-X1-.06,-X0+.06,TOP-.07,TOP+.06,.06,'seamgrey')
    lite or [bump(g,E4,x-.02,x+.02,-.3,TOP-.07,.008,'ledger') for x in(5.0,111.1,186.2,248.8)]
    a,b,_,z=OPEN; flank(g,a,0,T_,-.3,z,1); flank(g,b,0,T_,-.3,z,-1); under(g,a,b,0,T_,z)
    a,b,lo,z=WINDOW; gl=83.2; sl=9.15   # the sill falls to the face of the wall and the left cheek is splayed
    flank(g,b,0,T_,lo,z,-1); under(g,a,b,0,T_,z); tri3=lambda p,q,r:g.add(np.array([p,q,r],float),[[0,1,2]],[[((v[0]-80)*.882,(v[2]-.82)*.611) for v in(p,q,r)]],I[WALL],.35)
    tri3((a,0,lo),(gl,T_,sl),(gl,T_,z)); tri3((a,0,lo),(gl,T_,z),(a,0,z)); tri3((a,0,lo),(b,0,lo),(b,T_,sl)); tri3((a,0,lo),(b,T_,sl),(gl,T_,sl))
    G=frame((0,T_-.15,0),(1,0,0),(0,1,0),(0,0,1)); glaze(g,G,gl,b,sl,z,2.1,3.0,lite,mat='smokeglass',p=.06,frame_=DIM); lite or [tube(g,[(gl,T_-.5,sl+.25),(b,T_-.5,sl+.25)],.03,STEEL,6)]
    a,b,_,z=DOOR; flank(g,a,0,T_,-.3,z,1); flank(g,b,0,T_,-.3,z,-1); under(g,a,b,0,T_,z); G=frame((0,T_+.02,0),(1,0,0),(0,1,0),(0,0,1)); glaze(g,G,a,b,2.9,z,2.05,1.5,lite); quad(g,G,(a,0,-.3),(b,0,-.3),(b,0,2.9),(a,0,2.9),'dark')
    for a,b,lo,z in SLITS:
        quad(g,E4,(a,1.0,lo),(b,1.0,lo),(b,1.0,z),(a,1.0,z),'smokeglass')
        if not lite: flank(g,a,0,1.,lo,z,1); flank(g,b,0,1.,lo,z,-1); under(g,a,b,0,1.,z); sheet(g,a,b,0,1.,lo,'oldgranite')
    for a,b,lo,z in(() if lite else NOTCH):   # open at the top, with a slanting floor
        flank(g,a,0,T_,lo,z,1); flank(g,b,0,T_,lo,z,-1); g.add(np.array([(a,0,lo),(b,0,lo),(b,T_,lo+.9),(a,T_,lo+.9)]),[[0,1,2,3]],None,I['oldgranite'],.4)
    a,b,lo,z=X; p=.95   # upright bay of green glass
    F=frame((0,-p,0),(1,0,0),(0,1,0),(0,0,1)); glaze(g,F,a,b,lo,z,2.1,1.5,lite,p=.05); [glaze(g,side(*q)[0],0,p,lo,z,1.,1.5,lite,p=.04) for q in(((a,0),(a,-p)),((b,-p),(b,0)))]; sheet(g,a,b,-p,0,z,STEEL); lite or [bump(g,F,a-.05,b+.05,v-.16,v+.10,.06,STEEL) for v in(z,lo)]
    if not lite: _relief(S,g,[h for h in HO if h is not WINDOW]+[(79.,92.6,1.6,15.6),(157.,214.,-1,9.6)])
def under(g,x0,x1,y0,y1,z,mat=WALL):
    V=np.array([(x0,y1,z),(x1,y1,z),(x1,y0,z),(x0,y0,z)],float); g.add(V,[[0,1,2,3]],[[((v[0]-68*round(x0/68))*.882,v[1]*.611) for v in V]],I[mat],.5)
def _annexe(g,lite):
    """the shop front under a long dark canopy, closed at its east end by an upright slab of grey stone"""
    quad(g,E4,(158,-.05,0),(204.5,-.05,0),(204.5,-.05,4.5),(158,-.05,4.5),'wineglass'); F=E4; bump(g,F,158,204.5,4.4,7.0,2.6,'darkbronze'); lite or [bump(g,F,x-.06,x+.06,0,4.4,.12,DIM,-.05) for x in np.linspace(158.1,204.4,20)]
    bump(g,F,204.5,212.,-.3,9.3,4.2,'pierstone'); quad(g,frame((0,-4.23,0),(1,0,0),(0,1,0),(0,0,1)),(206.2,0,.1),(210.,0,.1),(210.,0,3.1),(206.2,0,3.1),'smokeglass'); lite or [bump(g,F,158,204.5,v,v+.08,2.64,DIM) for v in(4.36,6.96)]
# ---------------------------------------------------------------- the yard behind it: ceiling, drum, entrance, steps
def hoop(g,r0,r1,z0,z1,mat,k=64,outer=None):
    """ring round the drum: underside, outer face and top"""
    a=np.linspace(0,2*np.pi,k+1); c,s=np.cos(a),np.sin(a); R_=[(r0,z0),(r1,z0),(outer or r1,z1),(r0,z1)]; P=np.array([[(DC[0]+r*c[i],DC[1]+r*s[i],z) for r,z in R_] for i in range(k+1)]); grid(g,P,I[mat],smooth=False,rnd=.5,flip=True)
def _ceiling(S,g,lite):
    """dark ceiling of crossed blades with square lamps, hung between the two halls; light falls in along its front edge"""
    x0,x1,y0,y1=8.8,101.5,4.7,61.6; r=radius(CEIL)+.3
    from shapely.geometry import Polygon,Point; Z_=Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]).difference(Point(*DC).buffer(r-1.2,24)); o=np.array(Z_.exterior.coords)[:-1]; hs=[np.array(h.coords)[:-1] for h in Z_.interiors]; t,v=tri(o,hs); v=np.asarray(v,float)[:,:2]
    dn=lambda f:f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])<0 else f[::-1]; g.add(np.c_[v,np.full(len(v),CEIL+(.0 if lite else .36))],[[int(i) for i in dn(f)] for f in t],None,I['postdark' if lite else 'dark'],.4)
    fr=frame((0,y0,0),(1,0,0),(0,1,0),(0,0,1)); bump(g,fr,x0,x1,CEIL-.15,CEIL+1.1,.05,'sheetgrey'); bk=side((x1,y1),(x0,y1))[0]; bump(g,bk,0,x1-x0,CEIL-.35,ROOF+.3,.05,'sheetgrey'); W,L=side((x0,y0),(x1,y0)); quad(g,W,(0,0,CEIL+1.1),(L,0,CEIL+1.1),(L,0,ROOF),(0,0,ROOF),'sheetgrey')
    [box(g,(x,(T_+y0)/2,22.0),(1.5,y0-T_,1.3),0,I['sheetgrey']) for x in(16.4,29.1,41.8,54.5)]
    if lite: return
    def spans(c,lo,hi,mid):   # a blade is broken where it meets the drum
        d=r*r-(c-mid[0])**2; return [(lo,hi)] if d<=0 else [(lo,mid[1]-d**.5),(mid[1]+d**.5,hi)]
    b=lambda p,q,w,h:box(g,(*((np.add(p,q))/2),CEIL+h/2),(abs(q[0]-p[0])+w,abs(q[1]-p[1])+w,h),0,I['seamgrey'],rnd=.5)
    for x in np.arange(x0+.45,x1,.90): [b((x,p),(x,q),.07,.34) for p,q in spans(x,y0,y1,DC) if q-p>.3]
    for y in np.arange(y0+.30,y1,.60): [b((p,y),(q,y),.05,.30) for p,q in spans(y,x0,x1,DC[::-1]) if q-p>.3]
    for x in np.arange(65.3-3*18,x1-2,3.):
        for y in np.arange(5.55,y1-1,4.75):
            if np.hypot(x-DC[0],y-DC[1])>r+.6: box(g,(x,y,CEIL-.01),(.66,.66,.10),0,I['cleanwhite'],rnd=.5); box(g,(x,y,CEIL-.07),(.26,.26,.04),0,I['postdark'],rnd=.5)
ROWS=(0.,2.75,5.45,RING,11.3,14.8,18.2,CEIL)
def _drum(S,g,lite,n=64):
    """leaning drum of glass: sixty-four sheets round, a double rail at a third of its height, a collar under the ceiling, and a dark dish over the roof"""
    k=32 if lite else n; A=np.linspace(0,2*np.pi,k+1); P=np.array([[at(radius(z),a,z) for z in(0.,CEIL)] for a in A]); grid(g,P,I[PANE],uv=np.array([[(a/2/np.pi*n,0.),(a/2/np.pi*n,7.)] for a in A]),smooth=False,rnd=.5,flip=True)
    rim=lambda r0,r1,z0,z1,mat:hoop(g,r0,r1,z0,z1,mat,k)
    rim(radius(CEIL)-.5,22.25,CEIL-.55,CEIL+.02,'sheetgrey'); rim(20.6,20.9,ROOF-.2,ROOF+.8,'sheetgrey')
    P=np.array([[at(20.6,a,z) for z in(ROOF,32.4)] for a in A]); grid(g,P,I[PANE],uv=np.array([[(a/2/np.pi*n,0.),(a/2/np.pi*n,2.)] for a in A]),smooth=False,rnd=.4,flip=True)
    Q=[(20.4,32.35),(25.15,33.15),(25.35,33.35),(25.3,33.6),(22.,34.1),(12.,34.7),(.01,34.95)]; m=32 if lite else 96; a_=np.linspace(0,2*np.pi,m+1); grid(g,np.array([[at(r,a,z) for r,z in Q] for a in a_]),I['sheetgrey'],smooth=False,rnd=.5,flip=True)
    for a in np.arange(16)/16*2*np.pi+.1: p=at(23.2,a,ROOF-.2); lathe(g,[(.30,0),(.30,7.1)],6 if lite else 10,I['cleanwhite'],c=p,cap=False)
    if lite: return
    L=CEIL-.5; m=M(); le=np.hypot(L,TILT*L); box(m,(-.06,0,le/2),(.24,.085,le),0,I[STEEL],rnd=.5); S.lib['drumpost']=('m',m)
    for a in A[:-1]: c=np.cos(a); s=np.sin(a); up=np.array([-TILT*c,-TILT*s,1.]); up/=np.linalg.norm(up); t=np.array([-s,c,0]); S.put('drumpost',frame(at(radius(0),a,0),np.cross(t,up),t,up))
    for z in ROWS[1:-1]: r=radius(z); rim(r-.06,r+.10,z-.05,z+.05,STEEL)
    for dz,o,h in((.10,.34,.11),(-.16,.20,.09)): r=radius(RING)+o; rim(r-.07,r+.07,RING+dz-h/2,RING+dz+h/2,STEEL)
    for a in A[:-1]: p,q=at(radius(RING)+.02,a,RING+.08),at(radius(RING)+.36,a,RING+.08); tube(g,[p,q],.035,STEEL,5,cap=False)
    for z in(28.1,30.3): rim(20.55,20.70,z-.04,z+.04,STEEL)
    for a in A[:-1:2]: p=np.array(at(20.68,a,ROOF)); box(g,(0,0,3.2),(.10,.07,6.4),0,I[STEEL],rnd=.5,T=T(p,rz=a))
ARC=[(231.7,29.7),(222.,28.5),(212.,27.5),(203.,26.8),(194.,26.2),(185.,25.7),(176.,25.2),(167.,24.7),(158.,24.1),(150.,23.4)]   # the entrance box in degrees and metres round the middle of the drum
def _way(a,z): d=np.interp(a,[q[0] for q in ARC[::-1]],[q[1] for q in ARC[::-1]]); r=np.radians(a); return at(d,r,z)
def _entrance(S,g,lite):
    """low curved box of stone in front of the drum with the doors in its shade"""
    top,head_=4.95,2.55; B=np.linspace(231.7,150.,13 if lite else 31); s=0.; D=(227.5,164.); cut=lambda a:D[1]<a<D[0]
    for a,b in zip(B[:-1],B[1:]):
        p,q=np.array(_way(a,0))[:2],np.array(_way(b,0))[:2]; p,q=q,p; W,L=side(p,q)   # seen from the west
        z0=head_ if cut((a+b)/2) else 0.; face(g,W,0,L,z0,top,0.,WALL,.5); bump(g,W,-.01,L+.01,top-.08,top+.06,.05,'seamgrey')
        if z0: V=np.array([(0,0,z0),(0,2.2,z0),(L,2.2,z0),(L,0,z0)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['sheetgrey'],.5); glaze(g,W,0,L,0.,z0,1.2,z0,lite,2.1,p=.07,mat='smokeglass',bold=1)
    c=np.array([_way(a,0)[:2] for a in B]); i=np.array([at(radius(top)-.2,np.radians(a),0)[:2] for a in B]); [g.add(np.c_[np.array([c[j],c[j+1],i[j+1],i[j]]),np.full(4,top+.02)],[[3,2,1,0]],None,I['gravel'],.5) for j in range(len(B)-1)]
    for a,k in((231.7,1),(227.5,-1),(164.,1),(150.,-1)):   # closed ends of the box and cheeks of the recess
        p,q=np.array(_way(a,0))[:2],np.array(at(radius(0)+.1,np.radians(a),0))[:2]; deep=1. if a in(231.7,150.) else 2.2/np.linalg.norm(q-p); q=p+(q-p)*deep; W,L=side(p,q) if k>0 else side(q,p); face(g,W,0,L,0,top if deep==1. else head_,0.,WALL)
    if lite: return
    from prison import JAMO,syllable
    def strokes(c):   # the last letter of a syllable that the shared table does not know
        s=syllable(c)
        if (ord(c)-0xAC00)%28!=19: return s
        up=syllable(chr(ord(c)-19+1))[:-len(JAMO['ㄱ'])]; return up+[(.18+.68*p,.32*q,.18+.68*r_,.32*w) for p,q,r_,w in JAMO['ㅅ']]
    def sign(text,a,z,e):
        p=np.array(_way(a,0)); d=np.array(_way(a-1.,0))-np.array(_way(a+1.,0)); d=-d[:2]/np.linalg.norm(d[:2]); W=frame((*p[:2],0),(*d,0),(-d[1],d[0],0),(0,0,1)); n=len(text); 
        for i,c in enumerate(text):
            for s in strokes(c): p_,q_=(np.array(s).reshape(2,2)-.5)*e+[(i-(n-1)/2)*e*1.25,z]; l=np.linalg.norm(q_-p_); u=(q_-p_)/l; box(g,(0,0,0),(l+.1*e,.05,.11*e),0,I['postdark'],.5,T=W@frame(((p_+q_)[0]/2,-.05,(p_+q_)[1]/2),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
    sign('전시관',205.,3.95,.62); sign('들어가는곳',219.,3.75,.24); sign('나오는곳',186.,3.75,.24)
def _gallery(g,lite):
    """glazed room with a railed roof in the narrow space between the wall and the drum"""
    x0,x1,y0,y1,h=69.5,93.,T_+.05,13.5,4.25; W,L=side((x0,y1),(x0,y0)); glaze(g,W,0,L,0.,h-.5,1.9,1.9,lite,p=.07); bump(g,W,-.02,L+.02,h-.5,h,.25,'sheetgrey'); sheet(g,x0-.25,x1,y0,y1,h,'plazastone'); lite or rail(g,[(x0-.1,y1,h),(x0-.1,y0+.1,h)],lite)
def _steps(S,g,lite):
    """wide flight up to the terrace at the back, its two hand rails, and the box with the screen beside it"""
    x0,x1,y,n,rise,run=20.6,54.,38.,30,.168,.33; z1=n*rise; yt=y+n*run
    if lite: g.add(np.array([(x0,y,0),(x1,y,0),(x1,yt,z1),(x0,yt,z1)]),[[0,1,2,3]],None,I['oldgranite'],.5)
    else:
        for i in range(n): v=y+i*run; quad(g,E4,(x0,v,i*rise),(x1,v,i*rise),(x1,v,(i+1)*rise),(x0,v,(i+1)*rise),'oldgranite',.35); sheet(g,x0,x1,v,v+run,(i+1)*rise,'oldgranite')
        for x in(x0+4.6,x1-4.2):
            [tube(g,[(x+o,y-.3,.95),(x+o,y,.95),(x+o,yt,z1+.95),(x+o,yt+.6,z1+.95)],.03,STEEL,6) for o in(-.09,.09)]; [tube(g,[(x,y+i*run+.15,(i+1)*rise),(x,y+i*run+.15,(i+1)*rise+.88)],.03,STEEL,5,cap=False) for i in range(0,n,4)]
    sheet(g,x0,70.,yt,64.6,z1,'oldgranite'); bk=side((70.,64.6),(x0-12.,64.6))[0]; face(g,bk,0,70.-x0+12.,-.3,z1+.15,0.,WALL); rail(g,[(x0,64.3,z1),(60.,64.3,z1)],lite); flank(g,x0,y,64.6,-.3,z1,-1)
    a,b,y0,top=8.8,x0,37.6,7.7; quad(g,E4,(a,y0,0),(b,y0,0),(b,y0,2.9),(a,y0,2.9),'smokeglass'); F=frame((0,y0,0),(1,0,0),(0,1,0),(0,0,1)); bump(g,F,a,b,2.9,top,.35,'blackmetal'); quad(g,F,(a+.5,-.37,3.3),(b-.5,-.37,3.3),(b-.5,-.37,7.2),(a+.5,-.37,7.2),'deepglass'); flank(g,b,y0-.35,55.,0,top,1); sheet(g,a,b,y0-.35,64.6,top,'plazastone'); rail(g,[(a,y0,top),(b,y0,top),(b,55.,top)],lite)
    lite or [bump(g,F,x-.05,x+.05,0,2.9,.10,STEEL) for x in np.linspace(a+.1,b-.1,6)]
def rail(g,P,lite,h=1.1,step=1.9):
    """glass balustrade along points, with a steel hand rail"""
    P=np.asarray(P,float)
    for p,q in zip(P[:-1],P[1:]):
        g.add(np.array([(*p[:2],p[2]+.08),(*q[:2],q[2]+.08),(*q[:2],q[2]+h-.06),(*p[:2],p[2]+h-.06)]),[[0,1,2,3],[3,2,1,0]],None,I['clearpane'],.5)
        if lite: continue
        tube(g,[p+[0,0,h],q+[0,0,h]],.035,STEEL,6); L=np.linalg.norm(q-p); [tube(g,[p+(q-p)*t,p+(q-p)*t+[0,0,h]],.025,STEEL,5,cap=False) for t in np.linspace(0,1,max(2,int(L/step)+1))]
def _west(S,g,lite):
    """glass hall on the west side of the yard: full height at the front, cut away below over a stone hall with a balcony and two moving stairs"""
    xe,y0,y1,yb=8.8,6.2,17.8,61.; zc=12.5; zt=CEIL+.2
    F=frame((0,y0,0),(1,0,0),(0,1,0),(0,0,1)); glaze(g,F,X0+.2,xe,0.,zt+2.5,1.95,1.5,lite); W,L=side((xe,y0),(xe,yb)); glaze(g,W,0,y1-y0,0.,zc,1.95,1.5,lite); glaze(g,W,0,L,zc,zt,1.95,1.45,lite,o=20)
    under(g,-3.,xe,y1,yb,zc,'sheetgrey'); W2=side((xe,y1),(-3.,y1))[0]; glaze(g,W2,0,xe+3.,0,zc,1.95,1.5,lite); flank(g,-3.,y1,yb,0.,zc,1); flank(g,xe-1.2,yb-1.4,yb,0,zc,1); block(g,xe-1.8,xe-.3,yb-1.6,yb-.1,0,zc,WALL); bk=side((xe,yb),(X0,yb))[0]; slabbed(g,bk,0,xe-X0,0,ROOF)
    # stone hall with its balcony
    W3,_=side((3.6,20.5),(3.6,46.)); slabbed(g,W3,0,25.5,0,6.2,0.,[(2.5,11.,0.,2.9),(13.5,22.,0.,2.9)]); sheet(g,-3.,3.6,20.5,46.,6.2,'plazastone'); W4=side((-3.,20.5),(3.6,20.5))[0]; face(g,W4,0,6.6,0,6.2); W5=side((3.6,46.),(-3.,46.))[0]; face(g,W5,0,6.6,0,6.2); rail(g,[(-3.,20.6,6.2),(3.5,20.6,6.2),(3.5,46.,6.2)],lite)
    B=frame((-2.97,0,0),(0,1,0),(-1,0,0),(0,0,1)); quad(g,B,(24.,0,6.3),(36.,0,6.3),(36.,0,10.3),(24.,0,10.3),'smokeglass'); quad(g,frame((3.0,0,0),(0,1,0),(-1,0,0),(0,0,1)),(20.6,0,0),(45.9,0,0),(45.9,0,2.95),(20.6,0,2.95),'dark')
    for o in(0.,1.7): _mover(g,(5.1+o,35.2,0.),(5.1+o,47.4,6.2),lite)
    sheet(g,3.6,8.4,47.,yb,6.2,'plazastone'); block(g,3.6,8.4,47.,yb,0.,6.18,WALL)
    # canopy of steel and glass over the door beside the wall
    box(g,(3.5,3.9,6.9),(9.2,4.2,.22),0,I[STEEL]); bump(g,frame((0,1.8,0),(1,0,0),(0,1,0),(0,0,1)),-1.1,8.1,6.55,7.05,.06,STEEL)
def _mover(g,p,q,lite,w=1.15):
    """moving stair: a sloping trough with glass sides"""
    p,q=np.array(p),np.array(q); d=q-p; h=np.array([0,0,1.]); x=np.array([w/2,0,0])
    for s in(-1,1): a=p+x*s; b=q+x*s; g.add(np.array([a-h*.55,b-h*.55,b+h*.25,a+h*.25]),[[0,1,2,3],[3,2,1,0]],None,I['sheetgrey'],.5); g.add(np.array([a+h*.25,b+h*.25,b+h*1.0,a+h*1.0]),[[0,1,2,3],[3,2,1,0]],None,I['clearpane'],.5); lite or tube(g,[a+h*1.02-d*.03,b+h*1.02],.05,'blackmetal',6)
    g.add(np.array([p-x,p+x,q+x,q-x]),[[0,1,2,3]],None,I['stepgrate'],.5); g.add(np.array([p-x-h*.55,p+x-h*.55,q+x-h*.55,q-x-h*.55]),[[3,2,1,0]],None,I['sheetgrey'],.5)
def _yard(lite):
    S=H.Scene(); g=S.g('b'); _wall(S,g,lite); _annexe(g,lite); _ceiling(S,g,lite); _drum(S,g,lite); _entrance(S,g,lite); _gallery(g,lite); _steps(S,g,lite); _west(S,g,lite)
    k=24 if lite else 48; from shapely.geometry import box as rect,Point; R_=rect(X0,4.7,103.,64.6).difference(Point(*DC).buffer(20.8,12)); t,v=tri(np.array(R_.exterior.coords)[:-1],[np.array(h.coords)[:-1] for h in R_.interiors]); v=np.asarray(v,float)[:,:2]; g.add(np.c_[v,np.full(len(v),ROOF)],[[int(i) for i in(f if np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]])>0 else f[::-1])] for f in t],None,I['gravel'],.5)
    bk=side((103.,64.6),(X0,64.6))[0]; quad(g,bk,(0,0,CEIL),(126.,0,CEIL),(126.,0,ROOF+.4),(0,0,ROOF+.4),'sheetgrey'); return S
def shaded(S):
    """stone inside the open yard never sees the sun: its own grey, without the warm tone of the lit wall"""
    for m in S.m.values():
        if not m.v: continue
        V=np.concatenate(m.v)
        for i,f in enumerate(m.f):
            if m.mat[i]==I[WALL] and (lambda c:c[1]>.05 and 7.<c[0]<100. and c[2]<27. and not(c[0]>72. and c[1]<2.6))(V[f].mean(0)): m.mat[i]=I['shadegranite']
    return S
def yard(): return shaded(_yard(True)),shaded(_yard(False)),[pt('greatwall',40.,-.2,24.6),pt('openyard',36.,4.,21.5),pt('glassdrum',61.6,17.2,14.),pt('slantwindow',86.,-.2,13.),pt('grandsteps',37.,42.,2.6)]
# ---------------------------------------------------------------- the wings
def vents(S,P,lite):
    """bent ventilation pipes along a roof edge"""
    if 'swanneck' not in S.lib: m=M(); a=np.linspace(0,np.pi,7); tube(m,[(0,0,0),(0,0,1.5),*[(0,-.55+.55*np.cos(t),1.5+.55*np.sin(t)) for t in a[1:]],(0,-1.1,1.1)],.24,STEEL,8); S.lib['swanneck']=('m',m)
    lite or [S.put('swanneck',T(p)) for p in P]
def troughs(S,P,lite,seed=2,h=.8):
    """low shrubs in a row of troughs at the edge of a roof"""
    from sights import tuft
    if 'roofshrub' not in S.lib:
        R=np.random.default_rng(3); m=M(); [tuft(m,np.clip(R.normal(size=3)*[.42,.30,.30],-.7,.7)+[0,0,.42],.26,'leaf2',R) for _ in range(64)]; S.lib['roofshrub']=('m',m)
    R=np.random.default_rng(seed)
    for p,q in zip(P[:-1],P[1:]):
        p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); [S.put('roofshrub',T(p+(q-p)*t+[R.normal()*.1,R.normal()*.1,0],rz=R.random()*6.28,s=(1.,1.,h*R.uniform(.7,1.5)))) for t in np.arange(.4,L,.95)/L] if not lite else None
def _westwing(lite):
    """long glass wing on a granite foot, a second glass storey set back behind a planted roof, and the stone block over both"""
    S=H.Scene(); g=S.g('b'); xa,xb=-91.,X0; lo,mid,up=8.3,17.,21.6; yb=70.
    F=frame((0,T_,0),(1,0,0),(0,1,0),(0,0,1)); slabbed(g,F,xa,xb,-.3,lo); W,L=side((xa,yb),(xa,T_)); slabbed(g,W,0,L,-5.,lo); W,L=side((xb,yb),(xa,yb)); slabbed(g,W,0,L,-.3,lo); bump(g,F,xa-.05,xb,lo-.05,lo+.12,.08,'seamgrey')
    G=frame((0,T_+.55,0),(1,0,0),(0,1,0),(0,0,1)); glaze(g,G,xa+.5,xb,lo,mid,2.1,1.45,lite,bold=3); W,L=side((xa+.5,yb-.5),(xa+.5,T_+.55)); glaze(g,W,0,L,lo,mid,2.1,1.45,lite,bold=3); W,L=side((xb,yb-.5),(xa+.5,yb-.5)); glaze(g,W,0,L,lo,mid,2.1,1.45,True)
    bump(g,G,xa+.4,xb,mid-.1,mid+.45,.14,'sheetgrey'); W,L=side((xa+.5,yb),(xa+.5,T_+.55)); bump(g,W,0,L,mid-.1,mid+.45,.14,'sheetgrey'); sheet(g,xa+.5,xb,T_+.5,yb,mid+.1,'gravel'); sheet(g,xa,xb,T_,T_+.6,lo+.02,'seamgrey')
    if not lite:   # a row of opening lights under the middle rail
        for x in np.arange(xa+2.6,xb-1.,2.1): bump(g,G,x+.15,x+1.95,lo+4.5,lo+5.6,.05,'glass')
    box(g,((xa+xb)/2+.2,T_+2.1,mid+.35),(xb-xa-2.,.9,.5),0,I['sheetgrey']); troughs(S,[(xa+1.5,T_+2.1,mid+.55),(xb-.8,T_+2.1,mid+.55)],lite,5,1.3); troughs(S,[(xa+1.5,T_+3.1,mid+.2),(xb-.8,T_+3.1,mid+.2)],lite,6,1.7)
    u0,u1,v0,v1=-79.,X0,12.,62.
    for p,q in(((u0,v0),(u1,v0)),((u1,v1),(u0,v1)),((u0,v1),(u0,v0))): W,L=side(p,q); glaze(g,W,0,L,mid,up,2.1,1.5,lite if p!=(u1,v1) else True,bold=3); bump(g,W,0,L,up-.1,up+.5,.14,'sheetgrey')
    sheet(g,u0,u1,v0,v1,up+.2,'gravel'); block(g,-60.,-28.,20.5,50.,up,26.2,'stonepanel','gravel'); block(g,-74.,-66.,26.,40.,up,24.4,'sheetgrey','zincwhite'); vents(S,[(x,v0+1.6,up+.2) for x in np.arange(u0+4,u1-3,3.1)],lite)
    lite or [box(g,(x,y,up+1.),(3.4,2.2,1.6),0,I['zincwhite']) for x in(-50.,-44.,-38.) for y in(55.,58.5)]
    # wedge of grey stone at the west end
    g.add(np.array([(xa-9.,16.,-5.),(xa,16.,-5.),(xa,16.,22.),(xa-9.,16.,16.)]),[[0,1,2,3]],None,I['stonepanel'],.5); g.add(np.array([(xa,58.,-5.),(xa-9.,58.,-5.),(xa-9.,58.,16.),(xa,58.,22.)]),[[0,1,2,3]],None,I['stonepanel'],.5); W,L=side((xa-9.,58.),(xa-9.,16.)); slabbed(g,W,0,L,-5.,16.); g.add(np.array([(xa-9.,16.,16.),(xa,16.,22.),(xa,58.,22.),(xa-9.,58.,16.)]),[[0,1,2,3]],None,I['gravel'],.5); W,L=side((xa,16.),(xa,58.)); quad(g,W,(0,0,mid),(L,0,mid),(L,0,22.),(0,0,22.),'stonepanel'); return S
def westwing(): return _westwing(True),_westwing(False),[pt('glasswing',-52.,2.9,12.8)]
def _easthall(lite):
    """the exhibition halls behind the wall: two long flat roofs with a glazed gable roof between them over the inner street, and the stepped glass boxes at the east end"""
    S=H.Scene(); g=S.g('b'); xa,xb=101.,262.; zt=24.; m0,m1=26.,38.
    for y0,y1 in((T_,m0),(m1,65.)): sheet(g,xa,xb,y0,y1,zt,'gravel')
    for p,q,z0 in(((xb,T_),(xb,65.),9.),((xb,65.),(xa,65.),-.3),((xa,64.6),(xa,T_),20.)): W,L=side(p,q); slabbed(g,W,0,L,z0,zt+.6); bump(g,side(q,p)[0],0,L,zt,zt+.6,.02,'sheetgrey')
    for s,y in((1,m0),(-1,m1)): box(g,((xa+xb)/2,y,zt+.5),(xb-xa-6.,.35,1.2),0,I['sheetgrey'])
    n=36; X=np.linspace(xa+3.,xb-3.,n+1); ym,zr=(m0+m1)/2,zt+4.2
    for y,f in((m0,1),(m1,-1)):
        V=np.array([(X[0],y,zt+1.),(X[-1],y,zt+1.),(X[-1],ym,zr),(X[0],ym,zr)]); g.add(V,[[0,1,2,3]] if f>0 else [[3,2,1,0]],[[(0,0),(n,0),(n,4),(0,4)]] if f>0 else [[(0,4),(n,4),(n,0),(0,0)]],I[PANE],.5)
        if not lite: [H.beam(g,(x,y,zt+1.05),(x,ym,zr+.06),.14,.14,'zincwhite') if hasattr(H,'beam') else tube(g,[(x,y,zt+1.05),(x,ym,zr+.06)],.07,'zincwhite',4) for x in X[::2]]
    for x,f in((X[0],1),(X[-1],-1)): g.add(np.array([(x,m0,zt),(x,m1,zt),(x,ym,zr)]),[[2,1,0]] if f>0 else [[0,1,2]],None,I['sheetgrey'],.5)
    lite or tube(g,[(X[0],ym,zr+.06),(X[-1],ym,zr+.06)],.12,'zincwhite',6)
    R=np.random.default_rng(4)
    for i in range(6 if lite else 14): x=xa+12+R.random()*(xb-xa-30); y=(10. if i%2 else 50.)+R.random()*8; block(g,x,x+R.uniform(3,8),y,y+R.uniform(2.4,4.5),zt,zt+R.uniform(1.,2.2),'zincwhite')
    for x0,x1,y0,y1,z in((102.,169.,65.,84.,13.),(169.5,181.,65.,97.,17.),(181.,215.7,65.,105.,13.),(215.7,245.,65.,83.3,17.)):   # lower rooms at the back
        for p,q in(((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): W,L=side(p,q); slabbed(g,W,0,L,-.3,z+.5); lite or [quad(g,W,(u,-.02,v),(u+1.8,-.02,v),(u+1.8,-.02,v+1.2),(u,-.02,v+1.2),'smokeglass') for u in np.arange(3.,L-4.,5.2) for v in(3.2,8.2)]
        sheet(g,x0,x1,y0,y1,z,'gravel')
    # east end
    lo,ms,t1,t2=6.1,9.6,17.9,21.
    for (p,q),z0,z1,cw in((((271.2,6.2),(271.2,42.)),ms,t1,3.3),(((262.,6.2),(271.2,6.2)),ms,t1,3.),(((266.5,12.5),(266.5,38.)),t1,t2,3.3),(((262.,12.5),(266.5,12.5)),t1,t2,2.2),(((271.2,42.),(262.,42.)),ms,t1,3.)): W,L=side(p,q); glaze(g,W,0,L,z0,z1,cw,1.4,lite,bold=1,p=.08); bump(g,W,-.05,L+.05,z1-.06,z1+.3,.10,'sheetgrey')
    sheet(g,262.,271.2,6.2,42.,t1+.1,'gravel'); sheet(g,262.,266.5,12.5,38.,t2+.1,'gravel'); block(g,256.,262.1,T_+1.,64.,zt-4.,zt+.5,WALL,'gravel'); flank(g,271.2,42.,60.,ms,t1-2.,1); W,L=side((271.2,60.),(262.,60.)); face(g,W,0,L,ms,t1-2.); sheet(g,262.,271.2,42.,60.,t1-2.,'gravel')
    O=[(262.5,T_),(269.4,T_),(269.4,7.4),(293.,7.5),(293.,23.4),(288.7,26.6),(282.7,26.6),(282.7,42.3),(288.8,42.4),(288.8,55.4),(281.5,60.4),(262.,65.)]; deck(g,np.array(O),ms-.1,ms-.05,'gravel')
    for p,q in zip(O[1:-1],O[2:]):
        W,L=side(p,q)
        if L<1.: continue
        face(g,W,0,L,lo,ms); bump(g,W,-.05,L+.05,lo-.12,lo+.04,.16,'sheetgrey'); glaze(g,frame(W[:3,3]+W[:3,1]*.9,W[:3,0],W[:3,1],W[:3,2]),.0,L,-.3,lo,2.6,2.1,lite,p=.07,mat='smokeglass'); V=np.array([(0,0,lo),(0,.9,lo),(L,.9,lo),(L,0,lo)]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['sheetgrey'],.5)
    return S
def easthall(): return _easthall(True),_easthall(False),[]
MAKE=dict(museumyard=yard,museumwest=westwing,museumeast=easthall)
