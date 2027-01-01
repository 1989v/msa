"""The front of a city beach: a row of hotels and shops with real sills, piers and shop fronts, twin glass towers with a square hole, thatched shades, a stepped promenade edge, and skylines far behind.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod, branch
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
def quad(g,P,mat,uv=None,rnd=.5): g.add(np.asarray(P,float),[[0,1,2,3]],None if uv is None else [uv],I[mat],rnd)
def pane(g,a,b,z0,z1,mat,nu,nv,rnd,o=0.,v0=0.):
    """curtain of glass from a to b: nu panes wide and nv high, o metres in front of the line"""
    a,b=np.asarray(a,float),np.asarray(b,float); t=(b-a)/np.linalg.norm(b-a); n=np.array([t[1],-t[0]])*o; a,b=a+n,b+n; quad(g,[(*a,z0),(*b,z0),(*b,z1),(*a,z1)],mat,[(0,v0),(nu,v0),(nu,v0+nv),(0,v0+nv)],rnd)
def bar(g,a,b,z0,z1,d,mat,fine=1,rnd=.5,ends=False,back=0.):
    """flat band on a wall from a to b that stands d proud of it"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=np.linalg.norm(b-a)
    if L<.02: return
    t=(b-a)/L; n=np.array([t[1],-t[0]]); A,B,a,b=a+n*d,b+n*d,a-n*back,b-n*back; quad(g,[(*A,z0),(*B,z0),(*B,z1),(*A,z1)],mat,rnd=rnd)
    if fine: quad(g,[(*A,z1),(*B,z1),(*b,z1),(*a,z1)],mat,rnd=rnd); quad(g,[(*a,z0),(*b,z0),(*B,z0),(*A,z0)],mat,rnd=rnd)
    if fine or ends: quad(g,[(*a,z0),(*A,z0),(*A,z1),(*a,z1)],mat,rnd=rnd); quad(g,[(*B,z0),(*b,z0),(*b,z1),(*B,z1)],mat,rnd=rnd)
# how a wall is divided: width of a bay, share of a storey that is sill, width of a pier, how far both stand out, panes in a bay and in a storey
KINDS=dict(ribbon=(6.,.44,0.,.16,5,1),grid=(3.3,.30,.42,.22,2,1),punch=(3.1,.50,1.45,.20,1,1),curtain=(3.6,.0,.0,.06,3,2),stripe=(7.,.52,0.,.30,6,1),frame=(5.2,.18,.70,.55,4,1),deep=(3.8,.26,.30,1.05,3,1),blind=(7.,0,0,0,0,0))
def wall(g,a,b,z0,n,fh,kind,mat,glass,fine,rnd,rail=.9,ends=.45):
    """one side of a building from a to b, n storeys of fh above z0"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=float(np.linalg.norm(b-a)); t=(b-a)/L; nn=np.array([t[1],-t[0]]); z1=z0+n*fh; bay,sill,pier,d,pu,pv=KINDS[kind]
    if kind=='blind' or L<1.6:
        quad(g,[(*a,z0),(*b,z0),(*b,z1+rail),(*a,z1+rail)],mat,rnd=rnd)
        if L>5:
            m=max(1,int(L/6.5))
            for i in range(m):
                for k in range(n): c=a+t*(L*(i+.5)/m); p,q=c-t*.62,c+t*.62; z=z0+k*fh; pane(g,p,q,z+fh*.36,z+fh*.78,glass,1,.5,rnd,.03,.4)
        return
    m=max(1,int(round(L/bay))); pane(g,a,b,z0,z1,glass,m*pu,n*pv,rnd)
    if kind=='curtain':
        if fine: [bar(g,a,b,z0+k*fh-.06,z0+k*fh+.06,d,mat,0,rnd) for k in range(1,n)]; [bar(g,a+t*(L*i/m-.04),a+t*(L*i/m+.04),z0,z1,d+.03,mat,1,rnd) for i in range(1,m)]
        bar(g,a,b,z1-.25,z1+rail,d+.06,mat,1,rnd,back=.3); [bar(g,a+t*u,a+t*(u+.3),z0,z1,d+.05,mat,fine,rnd,True) for u in(0,L-.3)]; return
    for k in range(n): bar(g,a,b,z0+k*fh,z0+k*fh+sill*fh,d,mat,fine,rnd,True)
    bar(g,a,b,z1-.12*fh,z1+rail,d,mat,1,rnd,True,back=.3)
    w=max(pier,.0)
    if w: [bar(g,a+t*np.clip(L*i/m-w/2,0,L-w),a+t*(np.clip(L*i/m-w/2,0,L-w)+w),z0,z1,d-.03,mat,fine,rnd,True) for i in range(m+1)]
    elif ends: [bar(g,a+t*u,a+t*(u+ends),z0,z1,d-.02,mat,fine,rnd,True) for u in(0,L-ends)]
SIGNS=('cleanwhite','slatepaint','winepaint','navy','blackmetal','beigepaint','postgreen','mintpaint','slatepaint','cleanwhite','blackmetal','postred')
def shops(g,a,b,z0,h,fine,r,mat='concrete'):
    """ground floor of a row of shops: glass between piers, a blank name board over each and some awnings"""
    a,b=np.asarray(a,float),np.asarray(b,float); L=float(np.linalg.norm(b-a)); t=(b-a)/L; nn=np.array([t[1],-t[0]]); m=max(1,int(round(L/5.6))); pane(g,a,b,z0,z0+h,'smokeglass',m*3,1,.9,-.35)
    for i in range(m+1): u=np.clip(L*i/m-.28,0,L-.56); bar(g,a+t*u,a+t*(u+.56),z0,z0+h,.10,mat,1,.4,True,.35)
    bar(g,a,b,z0+h-.35,z0+h+.12,.14,mat,1,.5,True)
    for i in range(m):
        u0,u1=L*i/m+.34,L*(i+1)/m-.34; s=SIGNS[r.integers(len(SIGNS))]; bar(g,a+t*u0,a+t*u1,z0+h-1.42,z0+h-.42,.42,s,1,r.random(),True,.3)
        if fine:   # strokes that stand for lettering, not to be read
            ink='cleanwhite' if s in('slatepaint','winepaint','navy','blackmetal','postgreen','postred') else 'slatepaint'; n=int(r.integers(3,6)); c=(u0+u1)/2-n*.31; q=nn*.435; zz=z0+h-1.18
            for j in range(n):
                for x0,x1,y0,y1 in np.array([(.06,.46,.44,.52),(.06,.14,.0,.46),(.40,.48,.10,.52),(.06,.48,.0,.08),(.22,.30,.06,.46)])[r.permutation(5)[:3]]: A,B=a+t*(c+j*.62+x0)+q,a+t*(c+j*.62+x1)+q; quad(g,[(*A,zz+y0),(*B,zz+y0),(*B,zz+y1),(*A,zz+y1)],ink)
        if r.random()<.3:
            c=SIGNS[r.integers(len(SIGNS))]; p,q=a+t*u0+nn*.4,a+t*u1+nn*.4; P,Q=p+nn*1.7,q+nn*1.7; z=z0+h-1.5; quad(g,[(*P,z-.75),(*Q,z-.75),(*q,z),(*p,z)],c); quad(g,[(*p,z-.03),(*q,z-.03),(*Q,z-.78),(*P,z-.78)],c); quad(g,[(*P,z-1.0),(*Q,z-1.0),(*Q,z-.75),(*P,z-.75)],c)
def cap(g,q,z,mat,rnd=.5):
    f,_=tri(q); g.add(np.c_[q,np.full(len(q),z)],[list(t) for t in f] if area(q[list(f[0])])>0 else [list(t)[::-1] for t in f],None,I[mat],rnd)
def disc(g,c,z,r,mat='wallwhite',fine=1,spokes=8):
    """open steel ring on spokes, as over the lift houses of tall hotels"""
    a=np.linspace(0,2*np.pi,25 if fine else 17); P=np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.full(len(a),z)]; sweep(g,np.array([(-.22,-.16),(.22,-.16),(.22,.16),(-.22,.16)]),P,I[mat],cap=False); [rod(g,(*c,z),(c[0]+r*np.cos(t),c[1]+r*np.sin(t),z),.09,mat,4) for t in np.arange(spokes)*2*np.pi/spokes]
def rooftop(g,q,z,back,fine,r,top,mat):
    """what stands on a flat roof: stair house, tank, cooling units, and a ring, a blank hoarding or a frame"""
    q=np.asarray(q,float); c=q.mean(0); w=np.sqrt(abs(area(q))); a=np.arctan2(*(q[1]-q[0])[::-1]); bx=np.asarray(back,float)
    p=c+bx*w*.12; s=min(6.,w*.36); h=3.2 if top!='disc' else 5.4; box(g,(0,0,h/2),(s,s*.85,h),0,I[mat],.5,T=T((*p,z),rz=a)); box(g,(0,0,h+.1),(s+.4,s*.85+.4,.2),0,I['concrete'],.5,T=T((*p,z),rz=a))
    if top=='disc': disc(g,p,z+h+1.5,s*.85,fine=fine); [rod(g,(*(p+np.array([np.cos(t),np.sin(t)])*s*.35),z+h),(*(p+np.array([np.cos(t),np.sin(t)])*s*.35),z+h+1.5),.08,'wallwhite',4) for t in np.arange(4)*np.pi/2+.7]
    if top=='board': f=c-bx*w*.10; W=T((*f,z),rz=a); box(g,(0,0,3.4),(w*.72,w*.42,4.6),0,I['wallwhite'],.6,T=W); [box(g,(x*w*.33,y*w*.17,.6),(.25,.25,1.2),0,I['blackmetal'],.4,T=W) for x in(-1,1) for y in(-1,1)]
    if top=='pergola':
        for i in range(len(q)):
            A,B=q[i]+(c-q[i])*.07,q[(i+1)%len(q)]+(c-q[(i+1)%len(q)])*.07; L=np.linalg.norm(B-A); m=max(1,int(L/3.4)); [rod(g,(*(A+(B-A)*k/m),z),(*(A+(B-A)*k/m),z+3.),.13,'wallwhite',4) for k in range(m)]; rod(g,(*A,z+3.),(*B,z+3.),.13,'wallwhite',4)
    if top=='tank' or top!='bare' and r.random()<.35: t=c+bx*w*.05+np.array([np.cos(a),np.sin(a)])*w*.24; lathe(g,[(1.05,0),(1.05,1.9),(.55,2.3),(0,2.35)],10,I['yellow' if r.random()<.5 else 'skypaint'],c=(*t,z+.3)); box(g,(*t,z+.15),(2.2,2.2,.3),0,I['concrete'],.4)
    for _ in range(int(w/4) if fine else 0): u=c+(q[r.integers(len(q))]-c)*r.uniform(.3,.72); box(g,(0,0,.55),(1.0,.45,1.1),0,I['sheetgrey'],r.random(),T=T((*u,z),rz=a))
# walls towards the sea, their glass, how they are divided; walls at the side and how those are divided; roof
STYLES=dict(whitegreen=('wallwhite','greenglass','ribbon','wallwhite','punch','roof_green'),mint=('mintpaint','aquaglass','ribbon','mintpaint','blind','roof_grey'),beige=('beigepaint','smokeglass','punch','beigepaint','punch','roof_grey'),beigegreen=('beigepaint','greenglass','grid','beigepaint','blind','roof_green'),cream=('stucco','smokeglass','punch','stucco','blind','roof_green'),
 brick=('rosebrick','smokeglass','punch','rosebrick','blind','roof_green'),redbrick=('brownbrick','smokeglass','grid','brownbrick','blind','roof_grey'),white=('wallwhite','smokeglass','grid','wallwhite','blind','roof_grey'),blueband=('wallwhite','aquaglass','stripe','wallwhite','ribbon','roof_grey'),greenglass=('zincsteel','greenglass','curtain','wallwhite','blind','roof_grey'),
 dark=('slatepaint','smokeglass','grid','slatepaint','blind','roof_grey'),grey=('sheetgrey','smokeglass','frame','concrete','punch','roof_grey'),teal=('zincsteel','aquaglass','curtain','zincsteel','ribbon','roof_grey'),bluegrid=('wallwhite','aquaglass','grid','wallwhite','punch','roof_grey'),balcony=('wallwhite','greenglass','deep','concrete','punch','roof_grey'),stone=('stonepanel','smokeglass','frame','stonepanel','punch','roof_grey'))
def house(g,ring,z,n,fh,style,face,fine,r,top='',shop=4.4,colour=None):
    """one building of the row on its mapped outline"""
    q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; w,gl,k,ws,ks,rf=STYLES[style]; w,ws=(colour,colour) if colour else (w,ws); fd=np.array([np.cos(np.radians(face)),np.sin(np.radians(face))]); rnd=float(r.uniform(.25,.75)); m=len(q); up=z+shop; quads=[]
    for i in range(m):
        a,b=q[i],q[(i+1)%m]; L=np.linalg.norm(b-a)
        if L<.3: continue
        t=(b-a)/L; nn=np.array([t[1],-t[0]]); front=nn@fd>.30; back=nn@fd<-.6
        if front and L>3: shops(g,a,b,z,shop,fine,r,'concrete')
        else: quad(g,[(*a,z),(*b,z),(*b,up),(*a,up)],ws,rnd=rnd)
        quad(g,[(*a,z-3.),(*b,z-3.),(*b,z),(*a,z)],'concrete',rnd=.4); wall(g,a,b,up,n-1,fh,k if front else ('blind' if back and not fine else ks),w if front else ws,gl if front else 'smokeglass',fine,rnd)
    z1=up+(n-1)*fh; cap(g,q,z1+.02,rf); rooftop(g,q,z1,-fd,fine,r,top,ws); return z1
def seafrontrow(houses,seed=3):
    """hotels and shops in a row. houses: {q: outline, z: ground, n: storeys, fh: height of a storey, s: style, face: direction of the sea in degrees, top: what stands on the roof, sign: height of a blank board on the corner, col: another wall colour}"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for h in houses:
            k=np.random.default_rng(r.integers(1<<30)); z1=house(g,h['q'],h.get('z',0.),h['n'],h.get('fh',3.3),h['s'],h['face'],fine,k,h.get('top',''),h.get('shop',4.4),h.get('col'))
            if h.get('sign'):   # tall board fixed to the corner nearest the sea
                q=np.asarray(h['q'],float); fd=np.array([np.cos(np.radians(h['face'])),np.sin(np.radians(h['face']))]); s=np.array([-fd[1],fd[0]]); c=max(q,key=lambda p:p@fd+.25*(p@s)); H0=h['sign']; W=T((*(c+fd*.75),z1-H0/2-1.),rz=np.radians(h['face'])); box(g,(0,0,0),(1.3,.34,H0),0,I[SIGNS[k.integers(len(SIGNS))]],.6,T=W); [box(g,(-.9,0,v*H0*.4),(.7,.1,.1),0,I['blackmetal'],.4,T=W) for v in(-1,1)]
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- twin towers
def flare(z):
    """how far the white frames stand from the corner: wide at the top, pinched at a third of the height, a little wider at the foot"""
    z=np.asarray(z,float); return .55+np.where(z>27,4.9*(np.clip(z-27,0,None)/33.)**1.65,1.5*(np.clip(27-z,0,None)/15.)**1.6)
def holetower(flip=1,w=24.4,d=22.8,band='winepaint',link=0.):
    """glass tower with a square hole through its front, a rounded corner of white bands, and a corner strip between two curved white frames. flip: -1 for the twin that mirrors it; link: length of the glazed bridge to the other tower at the top"""
    out=[]; P0,G0,G1,Z1=11.6,4.6,52.,60.4; fh=(G1-P0)/10; x0,x1,y0,y1=-w/2,w/2,-d/2,d/2
    for fine in(0,1):
        S=H.Scene(); m=M(); g=m; r=np.random.default_rng(5); hx0,hx1,hz0,hz1=-2.6,4.7,27.6,39.; bx=x0+7.0
        # front of glass, cut round the hole and along the curve of the frame
        Z=np.unique(np.r_[np.linspace(P0,G1,21),hz0,hz1]); X=x1-flare(Z)
        for za,zb,xa,xb in zip(Z[:-1],Z[1:],X[:-1],X[1:]):
            u=lambda x:(x-bx)/1.36; v=lambda z:(z-P0)/fh*2
            for a,b,c,e in(((bx,bx,hx0,hx0),(hx1,hx1,xb,xa)) if hz0-.01<za<hz1-.01 else ((bx,bx,xb,xa),)): quad(g,[(a,y0,za),(e,y0,za),(c,y0,zb),(b,y0,zb)],'aquaglass',[(u(a),v(za)),(u(e),v(za)),(u(c),v(zb)),(u(b),v(zb))],.3)
        F=[(hx0,hz0),(hx1,hz0),(hx1,hz1),(hx0,hz1)]; D=4.2
        for i in range(4): (xa,za),(xb,zb)=F[i],F[(i+1)%4]; quad(g,[(xb,y0,zb),(xa,y0,za),(xa,y0+D,za),(xb,y0+D,zb)][::-1],'wallwhite',rnd=.45)
        quad(g,[(hx0,y0+D,hz0),(hx1,y0+D,hz0),(hx1,y0+D,hz1),(hx0,y0+D,hz1)],'floodwhite',rnd=.35)
        for (xa,za),(xb,zb) in(((hx0-.7,hz0-.7),(hx1+.7,hz0)),((hx0-.7,hz1),(hx1+.7,hz1+.7)),((hx0-.7,hz0),(hx0,hz1)),((hx1,hz0),(hx1+.7,hz1))): box(g,((xa+xb)/2,y0-.12,(za+zb)/2),(xb-xa,.9,zb-za),0,I['wallwhite'],.7)
        lathe(g,[(0,-.95),(.67,-.67),(.95,0),(.67,.67),(0,.95)],10,I['stucco'],c=(hx0+1.3,y0+1.6,hz0+1.0),smooth=True,rnd=.7)
        if fine:
            for k in range(7): q=np.linspace(0,1,13); [rod(g,(hx0+.2+(hx1-hx0-.4)*a,y0+D-.08,hz0+1.4+k*1.35+.55*np.sin(a*9+k*.8)),(hx0+.2+(hx1-hx0-.4)*b,y0+D-.08,hz0+1.4+k*1.35+.55*np.sin(b*9+k*.8)),.07,'wallwhite',3) for a,b in zip(q[:-1],q[1:])]
            [bar(g,(bx,y0),(float(x1-flare(z)),y0),z-.05,z+.05,.07,'zincsteel',0,.5) for z in np.arange(P0,G1,fh/2) if not hz0-.8<z<hz1+.8]; [bar(g,(x-.035,y0),(x+.035,y0),a,b,.09,'zincsteel',0,.5) for x in np.arange(bx+1.36,x1-.8,1.36) for a,b in(((P0,hz0-.7),(hz1+.7,G1)) if hx0-.7<x<hx1+.7 else ((P0,G1),)) if x<x1-flare(np.array([a,b])).max()]
        # corner strip between the two frames, ruled with white lines
        Z=np.linspace(P0,57.5,28); W_=flare(Z); A=np.c_[x1-W_,np.full(28,y0),Z]; B=np.c_[np.full(28,x1),y0+W_,Z]
        for i in range(27):
            quad(g,[A[i],B[i],B[i+1],A[i+1]],'greenglass',[(0,.3),(W_[i],.3),(W_[i+1],1.),(0,1.)],.4)
            if fine or i%2==0: n=np.array([1,-1,0])*.09; quad(g,[A[i]+n-[0,0,.13],B[i]+n-[0,0,.13],B[i]+n+[0,0,.13],A[i]+n+[0,0,.13]],'wallwhite',rnd=.7)
        Z=np.linspace(P0-.6,63.,25); W_=flare(Z); 
        for Q in(np.c_[x1-W_,np.full(25,y0-.25),Z],np.c_[np.full(25,x1+.25),y0+W_,Z]): sweep(g,np.array([(-.34,-.34),(.34,-.34),(.34,.34),(-.34,.34)]),Q[::1 if fine else 3],I['wallwhite'],cap=True)
        # rounded corner: white bands with windows
        a=np.linspace(np.pi,1.5*np.pi,7); R=5.0; C=np.r_[[(x0-.35,y0+8.6)],np.c_[x0-.35+R+R*np.cos(a),y0-.35+R+R*np.sin(a)],[(bx,y0-.35)]]; z0=15.2; n=9; f=(G1-z0)/n
        for p,q in zip(C[:-1],C[1:]):
            pane(g,p,q,z0,G1,'aquaglass',2,n*2,.6); fine and [bar(g,c-e,c+e,z0,G1,.09,'wallwhite',0,.6) for e in[(q-p)/np.linalg.norm(q-p)*.045] for c in((p+q)/2,q-e)]
            for k in range(n+1): bar(g,p,q,z0+k*f-(.9 if k else .5),z0+k*f+(.65 if k<n else 1.1),.20,'wallwhite',fine,.62)
        cap(g,np.r_[C,[(bx,y0+8.6)]],G1+.3,'roof_grey'); quad(g,[(bx,y0-.35,z0-.5),(bx,y0,z0-.5),(bx,y0,G1+1),(bx,y0-.35,G1+1)],'wallwhite'); f_,_=tri(np.r_[C,[(bx,y0+8.6)]]); V=np.c_[np.r_[C,[(bx,y0+8.6)]],np.full(len(C)+1,z0-.5)]; g.add(V,[list(t)[::-1] for t in f_],None,I['concrete'],.3)
        # left side: glass behind the rounded corner, then a plain clad wall with small windows; the other two sides are clad
        pane(g,(x0,y0+16.5),(x0,y0+8.6),P0,G1-1.2,'aquaglass',6,20,.35); L=[((x0,y1),(x0,y0+16.5),Z1),((x1,y1),(x0,y1),Z1)]
        for a_,b_,z in L:
            a_,b_=np.array(a_),np.array(b_); quad(g,[(*a_,P0),(*b_,P0),(*b_,z),(*a_,z)],'wallpale',rnd=.55); Ln=np.linalg.norm(b_-a_); t=(b_-a_)/Ln; c_=max(1,int(Ln/4.6))
            for k in range(11):
                for i in range(c_): u=Ln*(i+.5+(.12 if k%2 else -.12))/c_; pane(g,a_+t*(u-.5),a_+t*(u+.5),P0+k*fh+1.1,P0+k*fh+2.3,'smokeglass',1,.5,.5,.03,.4)
            if fine: [bar(g,a_,b_,P0+k*fh/2-.02,P0+k*fh/2+.02,.012,'seamgrey',0,.4) for k in range(1,24)]
        quad(g,[(x0,y0+16.5,G1-1.2),(x0,y0+8.6,G1-1.2),(x0,y0+8.6,Z1),(x0,y0+16.5,Z1)],'wallpale',rnd=.55); quad(g,[(x1,y0+float(flare(G1)),G1),(x1,y1,G1),(x1,y1,Z1-3),(x1,y0+float(flare(Z1-3)),Z1-3)],'wallpale',rnd=.55); Z=np.linspace(P0,G1,21); Y=y0+flare(Z)
        for za,zb,ya,yb in zip(Z[:-1],Z[1:],Y[:-1],Y[1:]): u=lambda y:(y-y0)/1.36; quad(g,[(x1,ya,za),(x1,y1,za),(x1,y1,zb),(x1,yb,zb)],'aquaglass',[(u(ya),(za-P0)/fh*2),(u(y1),(za-P0)/fh*2),(u(y1),(zb-P0)/fh*2),(u(yb),(zb-P0)/fh*2)],.35)
        if fine:
            [bar(g,(x1,float(y0+flare(z))),(x1,y1),z-.05,z+.05,.07,'zincsteel',0,.5) for z in Z[1:-1]]; [bar(g,(x1,y-.035),(x1,y+.035),P0,G1,.09,'zincsteel',0,.5) for y in np.arange(y0+6.8,y1-.5,1.36)]
            for _ in range(44):   # sashes that stand open
                i,k=int(r.integers(0,12)),int(r.integers(1,19)); x,z=bx+1.36*i+.1,P0+fh/2*k+.12
                if x+1.2<x1-float(flare(z+1.8)) and not(hx0-2.<x<hx1+.8 and hz0-2.6<z<hz1+.8): quad(g,[(x,y0-.22,z),(x+1.16,y0-.22,z),(x+1.16,y0-.05,z+fh/2-.25),(x,y0-.05,z+fh/2-.25)],'smokeglass',[(0.1,.1),(.9,.1),(.9,.9),(.1,.9)],.15)
        # terraces and rails over the glass, the lift house and its ring
        cap(g,np.array([(x0,y0),(x1,y0),(x1,y0+4.2),(x0,y0+4.2)]),G1+.05,'concrete'); bar(g,(bx,y0),(x1-float(flare(G1)),y0),G1-.35,G1+.25,.12,'wallwhite',1,.7)
        for z,s in((G1,4.2),(G1+4.2,5.6)): wall(g,(x0+.6,y0+s),(x1-.6,y0+s),z,1,4.2,'grid','wallpale','smokeglass',fine,.5,.4); cap(g,np.array([(x0+.6,y0+s),(x1-.6,y0+s),(x1-.6,y1),(x0+.6,y1)]),z+4.2,'roof_grey')
        for k in range(6): z=G1+1.3+k*1.45; e=x1-float(flare(z)); rod(g,(bx-1.5,y0,z),(e,y0,z),.13,'wallwhite',4); rod(g,(x0,y0+4,z),(x0,y0+15,z),.13,'wallwhite',4) if k else None; rod(g,(x1,y0+float(flare(z)),z),(x1,y1-4,z),.13,'wallwhite',4)
        [rod(g,(x,y0,G1),(x,y0,G1+8.6),.14,'wallwhite',4) for x in np.linspace(bx-1.5,x1-5.4,4)]; [rod(g,(x0,y,G1),(x0,y,G1+8.6),.14,'wallwhite',4) for y in np.linspace(y0+4,y0+15,4)]
        c=(-2.5*flip,1.6); q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*[5.2,4.6]+c
        for i in range(4): a_,b_=q[i],q[(i+1)%4]; quad(g,[(*a_,Z1),(*b_,Z1),(*b_,66.2),(*a_,66.2)],'wallpale',rnd=.6)
        cap(g,q,66.2,'roof_grey'); disc(g,c,67.4,7.0,fine=fine); [rod(g,(*p,60.6),(*p,67.4),.16,'wallwhite',4) for p in(np.array(c)+np.array([(np.cos(t),np.sin(t)) for t in np.arange(8)*np.pi/4+.39])*6.)]; rod(g,(*c,66),(*c,72.),.05,'wallwhite',4)
        if fine:   # arcs cast in the walls of the lift house
            for R_ in np.arange(2.,8.6,1.05): a=np.linspace(0,np.pi/2,9); A_=np.c_[c[0]-5.2+R_*np.cos(a),0*a+c[1]-4.66,Z1+R_*np.sin(a)*.62]; A_=A_[(A_[:,0]<c[0]+5.15)&(A_[:,2]<66.)]; [rod(g,p,q,.06,'seamgrey',3) for p,q in zip(A_[:-1],A_[1:])]
        # lower floors: round columns in front of set-back shops, a coloured board, a glass canopy on curved ribs
        i0=3.2
        for a_,b_ in(((x0,y0+i0),(x1,y0+i0)),((x0+.0,y1),(x0+.0,y0+i0)),((x1,y0+i0),(x1,y1)),((x1,y1),(x0,y1))):
            front=a_[1]==b_[1] and a_[1]<0
            if front: shops(g,a_,b_,0,G0,fine,r,'wallwhite'); wall(g,a_,b_,G0,2,(P0-G0)/2,'grid','wallwhite','smokeglass',fine,.5,0)
            else: wall(g,a_,b_,0,3,P0/3,'ribbon','wallpale','smokeglass',fine,.5,0)
        quad(g,[(x0,y0,P0-.7),(x1,y0,P0-.7),(x1,y0+i0,P0-.7),(x0,y0+i0,P0-.7)][::-1],'wallwhite',rnd=.4); bar(g,(x0,y0),(x1-1.6,y0),P0-1.2,P0+.05,.30,band,1,.6,True,back=.4)
        for x in np.linspace(x0+1.2,x1-1.2,5): lathe(g,[(.62,0),(.62,P0-.7)],12 if fine else 8,I['wallwhite'],c=(x,y0+1.0,0),cap=False,rnd=.5)
        for k in range(13 if fine else 7):
            x=x0+1.+(w-2.)*k/(12 if fine else 6); a=np.linspace(0,1,6); P=np.c_[np.full(6,x),y0+1.-5.4*a,6.1+1.9*np.sin(a*np.pi/2)]; [rod(g,p,q,.09,'wallwhite',4) for p,q in zip(P[:-1],P[1:])]
        a=np.linspace(0,1,6); P=np.array([[(x,y0+1.-5.4*t,6.2+1.9*np.sin(t*np.pi/2)) for x in(x0+1,x1-1)] for t in a]); grid(g,P,I['whiteglass'],smooth=False,rnd=.5); grid(g,P-[0,0,.04],I['whiteglass'],smooth=False,rnd=.5,flip=True)
        box(g,(0,y0+1.-2.,.06),(w,7.,.12),0,I['greypaver'],.5)
        if link:
            b_=x1+link; y=2.5
            for s in(-1,1): e=[(x1-.2,y+s*2.1),(b_+.2,y+s*2.1)]; pane(g,*(e if s<0 else e[::-1]),54.6,58.2,'greenglass',10,1.,.4); bar(g,*(e if s<0 else e[::-1]),54.2,54.7,.1,'wallwhite',1); bar(g,*(e if s<0 else e[::-1]),58.1,58.5,.1,'wallwhite',1)
            quad(g,[(x1,y-2.1,58.5),(b_,y-2.1,58.5),(b_,y+2.1,58.5),(x1,y+2.1,58.5)],'wallpale'); quad(g,[(x1,y-2.1,54.2),(b_,y-2.1,54.2),(b_,y+2.1,54.2),(x1,y+2.1,54.2)][::-1],'wallpale')
        for v in m.v: v[:,2]=np.where(v[:,2]>P0,P0+(v[:,2]-P0)*1.08,v[:,2])   # the storeys above the shops, set to the height seen in photographs
        S.g('b').merge(m,np.diag([flip,1.,1.,1.])); out.append(S)
    return out[0],out[1],[]
def turretblock(ring,corner,face=196.,h=52.,n=12):
    """glass block with a round corner of stacked drums that widen upwards, a clad side wall, boxes of glass pushed out of its front and a concrete frame on the roof. corner: x, y, radius of the drums"""
    out=[]; q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; fd=np.array([np.cos(np.radians(face)),np.sin(np.radians(face))]); fh=h/n
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(8); m=len(q)
        for i in range(m):
            a,b=q[i],q[(i+1)%m]; L=np.linalg.norm(b-a); t=(b-a)/L; nn=np.array([t[1],-t[0]]); k=nn@fd
            if k>.35:
                pane(g,a,b,0,fh*3,'smokeglass',max(1,round(L/1.5)),6,.4); pane(g,a,b,fh*3,h,'aquaglass',max(1,round(L/1.5)),(n-3)*2,.4); bar(g,a,b,fh*3-.12,fh*3+.12,.15,'zincsteel',1)
                if fine: [bar(g,a,b,z-.05,z+.05,.06,'zincsteel',0) for z in np.arange(fh/2,h,fh/2)]; [bar(g,a+t*(u-.03),a+t*(u+.03),0,h,.08,'zincsteel',0) for u in np.arange(1.5,L-.5,1.5)]
                if L>10:
                    for u,z in((.62,10.2),(.55,8.1),(.70,6.4),(.62,4.6)): c=a+t*L*u+nn*.45; bar(g,c-t*2.2,c+t*2.2,z*fh,z*fh+2.7,.45,'aquaglass',1,.7,True,.5); 
                    for _ in range(34 if fine else 16): u,z=r.uniform(.04,.96)*L,r.integers(2,24)*.52; bar(g,a+t*(u-.55),a+t*(u+.55),z,z+.16,.10,'orangered',0,.7)
            else:
                half=.5 if k>-.35 and L>15 else 0.; c=a+(b-a)*(1-half) if nn@np.array([-fd[1],fd[0]])<0 else a+(b-a)*half; e=[(a,c,0),(c,b,1)] if nn@np.array([-fd[1],fd[0]])<0 else [(c,b,0),(a,c,1)]
                for p,s,gl in(e if half else [(a,b,0)]):
                    l=np.linalg.norm(s-p); v=(s-p)/max(l,.1)
                    if gl: pane(g,p,s,0,h,'aquaglass',max(1,round(l/1.5)),n*2,.4)
                    else:
                        quad(g,[(*p,0),(*s,0),(*s,h+2.6),(*p,h+2.6)],'wallpale',rnd=.45); w=max(1,int(l/6))
                        for j in range(w):
                            for z in range(1,n): u=l*(j+.5)/w; pane(g,p+v*(u-.6),p+v*(u+.6),z*fh+1.1,z*fh+2.5,'smokeglass',1,.5,.5,.03,.4)
            quad(g,[(*a,-3),(*b,-3),(*b,0),(*a,0)],'concrete')
        cap(g,q,h,'roof_grey'); x,y,R=corner
        for z0,z1 in((0,13.6),(14.6,23.4),(24.4,33.2),(34.2,43.),(44.,51.6)):
            a=np.linspace(0,2*np.pi,25 if fine else 17); lo,hi=(R*.93,R*1.06) if z0 else (R*.98,R*.98); P=np.stack([np.c_[x+lo*np.cos(a),y+lo*np.sin(a),np.full(len(a),z0)],np.c_[x+hi*np.cos(a),y+hi*np.sin(a),np.full(len(a),z1)]],1); u=a/(2*np.pi)*26; k=(z1-z0)/fh*2; grid(g,P,I['aquaglass'],uv=np.stack([np.c_[u,0*u],np.c_[u,0*u+k]],1),smooth=True,rnd=.55,flip=False); lathe(g,[(hi+.12,z1-.3),(hi+.12,z1+.1),(0,z1+.1)],len(a)-1,I['zincsteel'],c=(x,y,0),rnd=.5); lathe(g,[(0,z0),(lo+.1,z0),(lo+.1,z0+.3)],len(a)-1,I['zincsteel'],c=(x,y,0),rnd=.4)
        lathe(g,[(R*.72,13),(R*.72,51)],14,I['smokeglass'],c=(x,y,0),cap=False,rnd=.3); i=max(range(m),key=lambda i:np.linalg.norm(q[(i+1)%m]-q[i])*(((q[(i+1)%m]-q[i])[1]*fd[0]-(q[(i+1)%m]-q[i])[0]*fd[1])/np.linalg.norm(q[(i+1)%m]-q[i])>.8)); a,b=q[i],q[(i+1)%m]; L=np.linalg.norm(b-a); t=(b-a)/L; nn=np.array([t[1],-t[0]]); bar(g,a+nn*.6,b+nn*.6,h-1.6,h+1.2,.5,'aquaglass',1,.6,True,.6)
        for u in np.linspace(.03,.97,6): p=a+t*L*u; box(g,(0,2.6,h+2.8),(.7,6.,.7),0,I['concrete'],.6,T=T((*p,0),rz=np.arctan2(t[1],t[0]))); [box(g,(0,v,h+1.3),(.7,.7,2.9),0,I['concrete'],.5,T=T((*p,0),rz=np.arctan2(t[1],t[0]))) for v in(0,5.2)]
        [box(g,(*(q.mean(0)+d_),h+2.2),(7.5,6.,4.4),0,I['wallpale'],.5) for d_ in((3.,2.),)]; lathe(g,[(3.,h),(3.,h+5.2)],14,I['wallpale'],c=(x+1.4,y+1.4,0),rnd=.5); disc(g,(x+1.4,y+1.4),h+5.6,3.4,fine=fine); out.append(S)
    return out[0],out[1],[]
def drumhotel(ring,centre,face=-51.,r0=10.,n=17,low=8,fh=3.55):
    """hotel with a round tower of white and blue bands on a banded base, a drum and a wide saucer at its head"""
    out=[]; q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; x,y=centre
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(4); house(g,q,0.,low,fh,'blueband',face,fine,r); k=36 if fine else 20; a=np.arange(k+1)/k*2*np.pi; c=np.c_[np.cos(a),np.sin(a)]
        z0=(low-1)*fh+4.4; Z=n*fh+.8
        def ring_(R0,R1,za,zb,mat,uv=None,rnd=.6): P=np.stack([np.c_[c*R0+[x,y],np.full(k+1,za)],np.c_[c*R1+[x,y],np.full(k+1,zb)]],1); grid(g,P,I[mat],uv=uv,smooth=True,rnd=rnd)
        u=a/(2*np.pi)*44; ring_(r0,r0,z0,Z,'aquaglass',np.stack([np.c_[u,0*u],np.c_[u,0*u+(n-low)]],1))
        for j in range(n-low+1): z=z0+j*fh; ring_(r0+.32,r0+.32,z-.95,z+.75,'wallwhite'); ring_(r0+.32,r0,z+.75,z+.75,'wallwhite') if fine else None; ring_(r0,r0+.32,z-.95,z-.95,'wallwhite') if fine else None
        lathe(g,[(r0+.9,Z-.2),(r0+.9,Z+.7),(r0+.3,Z+.7),(r0+.3,Z+.1),(0,Z+.1)],k,I['wallwhite'],c=(x,y,0),rnd=.7); lathe(g,[(4.4,Z),(4.4,Z+2.6),(3.4,Z+3.2),(3.4,Z+7.6),(5.6,Z+8.7),(5.6,Z+9.3),(0,Z+9.6)],20,I['wallwhite'],c=(x,y,0),rnd=.65); rod(g,(x,y,Z+9.5),(x,y,Z+13),.06,'wallwhite',4); out.append(S)
    return out[0],out[1],[]
def finblock(ring,face=-20.,n=14,fh=3.5):
    """curved block of blue glass with tall white fins and a fin like a sail over one end"""
    out=[]; q=np.asarray(ring,float); q=q if area(q)>0 else q[::-1]; fd=np.array([np.cos(np.radians(face)),np.sin(np.radians(face))])
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(6); z1=house(g,q,0.,n,fh,'teal',face,fine,r,'pergola'); c=q.mean(0); s=np.array([-fd[1],fd[0]])
        for u in(-1.,0.,1.):
            p=max(q,key=lambda v:(v-c)@(fd*(1. if u==0 else .35)+s*u)); d=(p-c)/np.linalg.norm(p-c); h=z1+(6. if u else 8.); W=frame((*p,0),(*d,0),(-d[1],d[0],0),(0,0,1)); m=M(); extrude(m,np.array([(-.6,4.4),(1.3,4.4),(1.1,h*.75),(.2,h),(-.6,h*.97)]),.45,I['wallwhite'],rnd=.75); g.merge(m,W)
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- the beach
def thatchshade(at,seed=2):
    """broad shades of straw on a pole, standing in the sand: x, y, z"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); r=np.random.default_rng(seed); m=M(); k=16 if fine else 9; a=np.arange(k)/k*2*np.pi; lathe(m,[(.075,-.4),(.06,2.9)],7 if fine else 5,I['agedwood'],cap=False,rnd=.6)
        R=np.random.default_rng(3); rim=np.c_[np.cos(a),np.sin(a)]*(2.15+.18*R.normal(size=(k,1)).clip(-1,1)); mid=rim*.5
        for i in range(k): j=(i+1)%k; m.add([(*rim[i],1.98),(*rim[j],1.98),(*mid[j],2.52),(*mid[i],2.52)],[[0,1,2,3]],None,I['thatch'],.4+.4*R.random()); m.add([(*mid[i],2.52),(*mid[j],2.52),(0,0,3.05)],[[0,1,2]],None,I['thatch'],.4+.4*R.random()); m.add([(*rim[j],1.96),(*rim[i],1.96),(0,0,2.86)],[[0,1,2]],None,I['umber'],.3)
        if fine:
            for t in np.arange(8)*np.pi/4: rod(m,(0,0,2.8),(1.95*np.cos(t),1.95*np.sin(t),1.99),.03,'agedwood',4); rod(m,(0,0,1.7),(1.0*np.cos(t),1.0*np.sin(t),2.38),.022,'agedwood',3)
            for t in R.random(70)*6.28: d=np.array([np.cos(t),np.sin(t)]); p=d*2.05; rod(m,(*p,2.0),(*(p*1.10),1.80-.06*R.random()),.018,'thatch',3)
        S.lib['shade']=('m',m); S.put('shade',[T((x,y,z),rz=r.random()*6.3,rx=r.normal(0,.03),ry=r.normal(0,.03),s=r.uniform(.94,1.08)) for x,y,z in at]); out.append(S)
    return out[0],out[1],[]
def shoresteps(line,top=3.1,n=4,rise=.16,tread=.62,foot=1.4,deck=8.2,discs=(),back=.5):
    """paved promenade with broad stone steps down to the sand along a line; the sand lies on the right of it. discs: x, y, radius of round patterns in the paving"""
    from sights import run
    S=H.Scene(); g=S.g('b'); s,C,d,N=run(line,7.); C=C*[1,1,0]; e=-N
    P=[(-deck,-back,'granite'),(-deck,.0,'granite'),(-deck+.35,.0,'greypaver'),(-3.4,.0,'whitesett'),(-2.7,.0,'greypaver'),(-.62,.0,'granite')]+[p for k in range(n) for p in((k*tread,-k*rise,'concrete'),(k*tread,-(k+1)*rise,'granite'))]+[(n*tread,-n*rise,'concrete'),(n*tread,-foot,'')]
    for (u0,z0,m),(u1,z1,_) in zip(P[:-1],P[1:]): grid(g,np.stack([C+e*u0+[0,0,top+z0],C+e*u1+[0,0,top+z1]],1),I[m],smooth=False,rnd=.6 if z0==z1 else .4,flip=True)
    for x,y,R in discs:
        for k,(r0,r1,m) in enumerate(((0,.18,'granite'),(.18,.42,'whitesett'),(.42,.50,'granite'),(.50,.74,'redpave'),(.74,.82,'granite'),(.82,1.,'whitesett'))): a=np.linspace(0,2*np.pi,33); grid(g,np.stack([np.c_[x+R*r0*np.cos(a),y+R*r0*np.sin(a),0*a+top+.012],np.c_[x+R*r1*np.cos(a),y+R*r1*np.sin(a),0*a+top+.012]],1),I[m],smooth=False,rnd=.5,flip=True)
    return S,None,[]
def planters(at,seed=4):
    """square stone kerbs with earth and clipped bushes, for the pines of a promenade: x, y, z, heading in degrees, side"""
    from sights import tuft
    S=H.Scene(); r=np.random.default_rng(seed)
    for v in range(2):
        m=M(); q=np.random.default_rng(seed+v)
        for a in range(4): box(m,(0,-.46,.17),(1.,.08,.50),0,I['granite'],.55,T=T(rz=a*np.pi/2))
        quad(m,[(-.44,-.44,.36),(.44,-.44,.36),(.44,.44,.36),(-.44,.44,.36)],'duff')
        for _ in range(16): x,y=q.uniform(-.38,.38,2); w=q.uniform(.07,.12); a=np.linspace(0,2*np.pi,7); f=np.linspace(0,np.pi/2,3); P=np.stack([np.stack([x+w*np.cos(a)*np.cos(k),y+w*np.sin(a)*np.cos(k),.36+w*1.1*np.sin(k)+0*a],1) for k in f],1); grid(m,P,I['leaf'],smooth=True,rnd=float(q.random()))
        S.lib[f'planter{v}']=('m',m)
    for i,(x,y,z,k,w) in enumerate(at): S.put(f'planter{i%2}',[T((x,y,z),rz=np.radians(k),s=(w,w,1.))])
    return S,None,[]
def wavecanopy(at):
    """white sheets bent like a wave on pairs of leaning posts: x, y, z, heading in degrees"""
    S=H.Scene(); m=M(); a=np.linspace(0,1,9); X=-2.6+5.2*a; Z=2.55+.42*np.sin(a*2*np.pi*.9+.4); P=np.stack([np.c_[X,np.full(9,y),Z+.10*(y>0)] for y in(-1.5,1.5)],0); grid(m,P,I['wallwhite'],smooth=True,rnd=.7,flip=True); grid(m,P-[0,0,.05],I['wallwhite'],smooth=True,rnd=.6)
    for x in(-1.7,1.7): [rod(m,(x*.86,0,-.2),(x,y,2.55),.05,'wallwhite',5) for y in(-1.1,1.1)]
    S.lib['wave']=('m',m); S.put('wave',[T((x,y,z),rz=np.radians(k)) for x,y,z,k in at]); return S,None,[]
def rockarmour(at,mats=('stone',),seed=3):
    """loose blocks of quarried rock that guard a shore: x, y, z of the middle, size, and how flat they lie"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); r=np.random.default_rng(seed)
        for v in range(6):
            q=np.random.default_rng(seed*7+v); m=M(); k,n=(9,15) if fine else (5,9); N_=q.normal(size=(13,3)); N_/=np.linalg.norm(N_,axis=1)[:,None]; e=q.uniform(.62,1.0,13); t=np.linspace(0,2*np.pi,n); f=np.linspace(-np.pi/2,np.pi/2,k)[:,None]; U=np.stack([np.cos(f)*np.cos(t),np.cos(f)*np.sin(t),np.broadcast_to(np.sin(f),(k,n))],2); R=(np.maximum(np.einsum('ijk,lk->ijl',U,N_)/e,.2)**26).sum(2)**(-1/26); grid(m,U*R[...,None]*.5,I[mats[v%len(mats)]],smooth=False,rnd=float(q.uniform(.2,.8)),flip=True); S.lib[f'rock{v}']=('m',m)
        for i,(x,y,z,w,fl) in enumerate(at): S.put(f'rock{r.integers(6)}',[T((x,y,z),rz=r.random()*6.3,rx=r.normal(0,.35)*(1-fl),ry=r.normal(0,.35)*(1-fl),s=(w*r.uniform(.8,1.3),w*r.uniform(.7,1.1),w*r.uniform(.6,.9)*(1-.45*fl)))])
        out.append(S)
    return out[0],out[1],[]
def harbourquay(rings,wall=2.2,kerb=.22,top='concrete',rail=0):
    """paved edge of a harbour and moles: flat top, a low kerb over the water and a wall that goes down into it. rings: [outline, height of the top, 1 for every side that meets the water]. rail: white posts and rails along the water"""
    S=H.Scene(); g=S.g('b')
    for q,z,wet in rings:
        q=np.asarray(q,float); cap(g,q,z,top,.55); s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]
        for i,w in enumerate(wet):
            a,b=q[i],q[(i+1)%len(q)]; L=np.linalg.norm(b-a)
            if L<.05: continue
            t=(b-a)/L; n=np.array([t[1],-t[0]]); lo=-wall if w else z-1.2; hi=z+kerb if w else z; quad(g,[(*a,lo),(*b,lo),(*b,hi),(*a,hi)],'tideconcrete' if w else 'concrete',[(s[i],lo),(s[i]+L,lo),(s[i]+L,hi),(s[i],hi)],.5)
            if w: c,d=a-n*.4,b-n*.4; quad(g,[(*a,hi),(*b,hi),(*d,hi),(*c,hi)],'granite',rnd=.6); quad(g,[(*d,z-.05),(*c,z-.05),(*c,hi),(*d,hi)],'granite',rnd=.5)
            if w and rail: k=max(1,int(round(L/2.4))); P=[a-n*.2+t*L*j/k for j in range(k+1)]; [rod(g,(*p,hi),(*p,hi+1.05),.05,'cleanwhite',4) for p in P]; [rod(g,(*P[0],hi+h),(*P[-1],hi+h),.035,'cleanwhite',4) for h in(.35,.70,1.05)]
    return S,None,[]
def shorepines(at,seed=3):
    """tall black pines of a promenade: a slim crooked trunk and level limbs, each with its own flat pad of needles, one storey over another. at: [x, y, z of the foot, turn in degrees, height, 1 where poles hold it]"""
    S=H.Scene(); P=np.array
    def needles(m,c,out,k,r,spread):
        d=r.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2]); o=c+d*spread*r.uniform(.45,1.); u=d*.8+out; u/=np.linalg.norm(u); v=np.cross(u,r.normal(size=3)); v/=np.linalg.norm(v); k=k*.95*r.uniform(.75,1.25)
        for w in(v,np.cross(u,v)): w=w*k*.62; e=u*k; m.add([o-e*.5-w,o+e*1.5-w,o+e*1.5+w,o-e*.5+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I['blackpine'],.25+.75*float(r.random()))
    for v in range(4):
        r=np.random.default_rng(seed+v); m=M(); t=np.linspace(0,1,9); lean=r.uniform(-.06,.06,2); C=np.c_[lean[0]*t+.022*np.sin(t*6.5+v*2),lean[1]*t+.020*np.sin(t*5.2+v),t*.95-.01]; C[0,:2]=0; branch(m,C,.0185*(1-t*.78)+.0015,7,'bark'); n=12+v%2
        for i in range(n):
            f=(i+r.uniform(-.2,.2))/(n-1); z=.33+.60*np.clip(f,0,1); a=i*2.4+v+r.uniform(-.35,.35); l=(.25-.17*f)*r.uniform(.72,1.18); o=P([np.interp(z,C[:,2],C[:,k]) for k in range(3)]); d=P([np.cos(a),np.sin(a),0]); e=o+d*l+[0,0,.012]; branch(m,[o,o+d*l*.45+[0,0,.022],e],[.0075,.006,.0035],5,'bark')
            for c,w in((e,.072*(1.15-.35*f)),(o+d*l*.60+P([-d[1],d[0],0])*.05*r.choice([-1,1])+[0,0,.018],.055)):
                for _ in range(int(24*w/.07)): b=r.uniform(0,6.283); k=np.sqrt(r.random()); needles(m,c+[np.cos(b)*k*w,np.sin(b)*k*w,.006+.026*(1-k*k)*r.random()],P([np.cos(b)*.45,np.sin(b)*.45,.7]),.036,r,P([.010,.010,.006]))
        for _ in range(26): b=r.uniform(0,6.283); k=np.sqrt(r.random()); needles(m,C[-1]+[np.cos(b)*k*.062,np.sin(b)*k*.062,.004+.035*(1-k*k)*r.random()],P([np.cos(b)*.4,np.sin(b)*.4,.7]),.036,r,P([.010,.010,.006]))
        S.lib[f'shorepine{v}']=('m',m)
    m=M(); [rod(m,(.82*np.cos(a),.82*np.sin(a),-.1),(.13*np.cos(a),.13*np.sin(a),1.75),.035,'pine',5) for a in(.8,2.37,3.94,5.51)]; [rod(m,(.2*np.cos(a),.2*np.sin(a),1.62),(.2*np.cos(a+1.57),.2*np.sin(a+1.57),1.62),.03,'pine',4) for a in(.8,2.37,3.94,5.51)]; S.lib['stakes']=('m',m)
    for i,(x,y,z,t,h,k) in enumerate(at):
        S.put(f'shorepine{i%4}',[T((x,y,z-.05),rz=np.radians(t),s=(h,h,h))])
        if k: S.put('stakes',[T((x,y,z),rz=np.radians(t))])
    return S,None,[]
def coastroad(line,half=6.2,kerbs=(),walks=(1.6,1.6),zebra=(),lanes=((-3.1,'dash'),(-.12,'yellow'),(.12,'yellow'),(3.1,'dash')),cars=0,posts=0,seed=4):
    """a town road along the shore, drawn sharp: asphalt, painted lanes and crossings, granite kerbs with a paved strip behind them, and what drives on it. line: x, y, z of the crown. kerbs: [side -1 or 1, from, to] in metres along the line; walks: width of the paved strip on the right and left; posts: side that has short posts and stone balls"""
    from seabridge import CARS,car
    S=H.Scene(); g=S.g('b'); C=np.asarray(line,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(C[:,:2],axis=0).T))]; d=np.gradient(C,axis=0); d[:,2]=0; d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0],0*s]; r=np.random.default_rng(seed)
    at=lambda u,o,z=0.:P_(u)+n_(u)*o+[0,0,z]; P_=lambda u:np.array([np.interp(u,s,C[:,k]) for k in range(3)]); n_=lambda u:np.array([np.interp(u,s,N[:,k]) for k in range(3)])
    grid(g,np.stack([C+N*o for o in(-half,-half/2,0,half/2,half)],1),I['tarmac'],smooth=False,rnd=.5)
    def paint(u0,u1,o,w,mat): U=np.r_[u0,s[(s>u0+.5)&(s<u1-.5)],u1]; grid(g,np.array([[at(u,o-w/2,.015),at(u,o+w/2,.015)] for u in U]),I[mat],smooth=False,rnd=.5)
    shut=[(u-5.,u+5.) for u in zebra]
    for o,kind in lanes:
        if kind=='yellow':
            u=0.
            for a,b in [*sorted(shut),(s[-1],0)]: paint(u,min(a,s[-1]),o,.12,'yellow'); u=b
        else: [paint(u,u+3.,o,.14,'cleanwhite') for u in np.arange(2,s[-1]-4,8.) if not any(a-2<u<b for a,b in shut)]
    for u in zebra: [quad(g,[at(u-2.,o,.018),at(u+2.,o,.018),at(u+2.,o+.45,.018),at(u-2.,o+.45,.018)],'cleanwhite') for o in np.arange(-half+.5,half-.6,.95)]
    for k,a,b in kerbs:
        U=np.r_[a,s[(s>a+.5)&(s<b-.5)],b]; w=walks[0 if k<0 else 1]; X=[(half,-.05,'granite'),(half,.16,'granite'),(half+.26,.16,'greypaver'),(half+.26+w,.16,'concrete'),(half+.26+w,-.5,'')]
        for (o0,z0,m),(o1,z1,_) in zip(X[:-1],X[1:]): grid(g,np.array([[at(u,k*o0,z0),at(u,k*o1,z1)] for u in U]),I[m],smooth=False,rnd=.55 if m=='greypaver' else .4,flip=k<0)
        for u in(a,b): q=[at(u,k*half,-.05),at(u,k*(half+.26+w),-.05),at(u,k*(half+.26+w),.16),at(u,k*half,.16)]; quad(g,q if (u==a)==(k>0) else q[::-1],'granite')
        if k==posts:
            for i,u in enumerate(np.arange(a+1.5,b-1.,3.6)): p=at(u,k*(half+.62),.16); S.put('postball' if i%2 else 'postshort',[T(p)])
    if posts: m=M(); lathe(m,[(.15,-.05),(.15,.62),(.165,.64),(.165,.70),(.02,.72)],8,I['tarmac'],smooth=False); S.lib['postshort']=('m',m); m=M(); a=np.linspace(-1.2,1.57,7); lathe(m,[(max(.27*np.cos(x),.01),.24+.25*np.sin(x)) for x in a],10,I['wallpale']); S.lib['postball']=('m',m)
    if cars:
        def lib(k,f): m=M(); f(m); S.lib[k]=('m',m)
        [lib(k,car(m,False)) for k,m in CARS]; lib('van',car('cleanwhite',True)); used=[]
        for _ in range(cars):
            u=r.uniform(6,s[-1]-6); o=float(r.choice([-.74,-.26,.26,.74])*half); k='van' if r.random()<.14 else CARS[r.choice(4,p=[.44,.26,.24,.06])][0]
            if any(p==o and abs(u-q)<9 for p,q in used) or any(a-1<u<b+1 for a,b in shut): continue
            used.append((o,u)); p=at(u,o); e=n_(u); h=np.arctan2(-e[0],e[1]); S.put(k,[T(p,rz=h if o<0 else h+np.pi)])
    return S,None,[]
def harbourlights(at):
    """small round lighthouses at the heads of harbour moles: x, y, z, height, paint"""
    S=H.Scene(); g=S.g('b')
    for x,y,z,h,c in at: lathe(g,[(1.9,-1.2),(1.9,.5),(1.35,.5),(.95,h*.72),(1.5,h*.72+.25),(1.5,h*.72+.4),(.72,h*.72+.4),(.72,h*.72+1.6),(.95,h*.72+1.7),(.1,h*.72+2.4)],12,I[c],c=(x,y,z),rnd=.6); [rod(g,(x+1.42*np.cos(t),y+1.42*np.sin(t),z+h*.72+.4),(x+1.42*np.cos(t),y+1.42*np.sin(t),z+h*.72+1.35),.03,'wallwhite',3) for t in np.arange(10)*np.pi/5]; rod(g,(x,y,z+h*.72+2.3),(x,y,z+h*.72+3.6),.03,'wallwhite',3)
    return S,None,[]
def surf(lines,seed=2):
    """lines of white water that run up the sand: [points along the water's edge, width]"""
    from sights import run
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for k,(line,w,z) in enumerate(lines):
        s,C,d,N=run(line,3.); n=len(s); a=np.convolve(r.normal(size=n+8),np.ones(9)/9,'valid')*2.2; b=np.convolve(r.normal(size=n+16),np.ones(17)/17,'valid')*1.8; c=C*[1,1,0]+N*(a*w*.5)[:,None]; v=np.clip(w*(.75+.6*b),.2,None); u=np.r_[0,np.cumsum(np.full(n-1,3.))]%90; grid(g,np.stack([c-N*v[:,None]/2+[0,0,z],c+N*v[:,None]/2+[0,0,z]],1),I['surffroth'],uv=np.stack([np.c_[u,0*u-1],np.c_[u,0*u+1]],1),smooth=False,rnd=.8)
    return S,None,[]
def skyline(towers):
    """tall buildings far away: [outline, height, glass, taper of the plan at the head, slant of the head]"""
    S=H.Scene(); g=S.g('b')
    for q,h,mat,tap,sl in towers:
        q=np.asarray(q,float); q=q if area(q)>0 else q[::-1]; c=q.mean(0); m=len(q); L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(q,-1,0)-q,axis=1))]; e=(1.,1.) if mat.startswith('facade') else (3.4,3.3); Z=np.linspace(0,1,2 if tap==0 else 6); k=1-tap*Z**2.4; w=(q-c)@np.array([1.,0]); w=(w-w.min())/np.ptp(w)
        for a,b,za,zb in zip(k[:-1],k[1:],Z[:-1],Z[1:]):
            for i in range(m): j=(i+1)%m; ha,hb=[h-sl*(1-w[t]) for t in(i,j)]; quad(g,[(*(c+(q[i]-c)*a),za*ha),(*(c+(q[j]-c)*a),za*hb),(*(c+(q[j]-c)*b),zb*hb),(*(c+(q[i]-c)*b),zb*ha)],mat,[(L[i]/e[0],za*h/e[1]),(L[i+1]/e[0],za*h/e[1]),(L[i+1]/e[0],zb*h/e[1]),(L[i]/e[0],zb*h/e[1])],.4)
        f,_=tri(q); g.add(np.c_[c+(q-c)*k[-1],h-sl*(1-w)],[list(t) for t in f] if area(q[list(f[0])])>0 else [list(t)[::-1] for t in f],None,I['zincsteel'],.5)
    return S,None,[]
MAKE=dict(seafrontrow=seafrontrow,holetower=holetower,turretblock=turretblock,drumhotel=drumhotel,finblock=finblock,thatchshade=thatchshade,shoresteps=shoresteps,planters=planters,wavecanopy=wavecanopy,rockarmour=rockarmour,harbourquay=harbourquay,shorepines=shorepines,coastroad=coastroad,harbourlights=harbourlights,surf=surf,skyline=skyline)
