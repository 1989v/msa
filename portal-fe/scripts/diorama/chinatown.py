"""Chinatown on the hill behind a harbour: painted street gates under swept roofs, the gate of dragon posts, restaurants hung with tiled eaves and lanterns, walls of pictures and the stairs up to the park.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad,cap
from seomun import bx,put_,pane,beam,wall_
from hwaseong import board
from square import dragon,ridge
A_=lambda v:np.asarray(v,float)
E4=np.eye(4); BACK=T(rz=np.pi)
def both(f):
    """run a maker for the far and the near model"""
    out=[]
    for fine in(0,1): S=H.Scene(); f(S.g('b'),fine); out.append(S)
    return out
def plane(W,y=0.):
    """surface for reliefs: points x across and z up on the upright plane y of W, h metres in front of it"""
    return lambda x,z,h:put_(W,np.stack(np.broadcast_arrays(A_(x),y-A_(h),A_(z)),-1).reshape(-1,3)).reshape(*np.broadcast_shapes(np.shape(x),np.shape(z),np.shape(h)),3)
def post_(c,r,z0,W=E4,turn=0.):
    """surface for reliefs round a post: x up the post from its middle z0, z round it"""
    def f(x,z,h): x,z,h=np.broadcast_arrays(A_(x),A_(z),A_(h)); a=z/r+turn; return put_(W,np.stack([c[0]+(r+h)*np.sin(a),c[1]-(r+h)*np.cos(a),z0+x],-1).reshape(-1,3)).reshape(*x.shape,3)
    return f
# ---------------------------------------------------------------- swept roofs
def eaves(g,fine,x,z,w,d,h,up=(.8,.8),tile='orangetile',end=.72,y=0.,W=E4,under='greendk',ends=(1,1),beasts=True,disc='goldpaint',bare=False):
    """roof whose corners sweep up. x, z: middle of the eaves; w, d: eaves; h: rise of the ridge; up: lift of the left and right corners; end: length of the ridge against the eaves; ends: 0 where that end stands against a post; bare: only the slope in front, for a canopy on a wall"""
    step=.26; nu=(max(6,int(w/step))*4+1) if fine else 11; U=np.linspace(-1,1,nu); lift=lambda u:up[0]*np.clip(-u,0,1)**3.2+up[1]*np.clip(u,0,1)**3.2; rib=(.045*np.abs(np.cos(np.pi*np.arange(nu)/4))) if fine else np.zeros(nu); V=np.linspace(0,1,5 if fine else 3)
    sq=lambda u:np.where(u<0,np.where(ends[0],end,1.),np.where(ends[1],end,1.))
    def slope(s,o=0.,ribs=True):
        out=[]
        for v in V: X=U*w/2*(1-v+v*sq(U)); Y=np.full(nu,s*d/2*(1-v))*(1+.06*np.abs(U)**4); Z=z+lift(U)*(1-.55*v)+h*(v-.20*np.sin(np.pi*v))+(rib if ribs else 0)-o; out.append(np.c_[x+X,y+Y,Z])
        return A_(out)
    sides=(-1,) if bare else (-1,1)
    for s in sides:
        P=slope(s); grid(g,put_(W,P.reshape(-1,3)).reshape(P.shape),I[tile],smooth=True,rnd=.5,flip=s<0); Q=slope(s,.11,False)[:,::4 if fine else 1]; grid(g,put_(W,Q.reshape(-1,3)).reshape(Q.shape),I[under],smooth=True,rnd=.4,flip=s>0)
        e=np.stack([slope(s)[0],slope(s,.15,False)[0]]); grid(g,put_(W,e.reshape(-1,3)).reshape(e.shape),I[tile],smooth=False,rnd=.35,flip=s>0)
        if fine:
            E=slope(s,.03,False)[0][2::4]
            for p in E: c=put_(W,p+A_([0,s*.02,0])); n=W[:3,:3]@A_([0,s,0]); u_=W[:3,:3]@A_([1,0,0]); a=np.arange(6)*np.pi/3; g.add(c+np.cos(a)[:,None]*u_*.055+np.sin(a)[:,None]*A_([0,0,.055])+n*.01,[list(range(6)) if s<0 else list(range(6))[::-1]],None,I[disc],.5)
    R=slope(-1,0.,False)[-1][::2 if fine else 2]; Rw=put_(W,R+[0,0,.10]); sec=A_([(-.09,-.12),(.09,-.12),(.11,.10),(0,.17),(-.11,.10)]); sweep(g,sec,Rw,I[tile],rnd=.3)
    for i,s in((0,-1),(1,1)):
        if not ends[i]: continue
        f=slope(-1)[:,0 if s<0 else -1]
        if not bare:
            b=f*[1,-1,1]+[0,2*y,0]; m=(f+b)/2; m[:,2]-=up[i]*.75*(1-V); P=np.stack([f,m,b]); grid(g,put_(W,P.reshape(-1,3)).reshape(P.shape),I[tile],smooth=True,rnd=.45,flip=s<0); Q=P-[0,0,.11]; grid(g,put_(W,Q.reshape(-1,3)).reshape(Q.shape),I[under],smooth=True,rnd=.4,flip=s>0)
        for k in((f,) if bare else (f,b)): sweep(g,sec*.8,put_(W,k+[0,0,.06]),I[tile],rnd=.3); t=k[0]; n=A_([s,0,0]); beam_=[t+[0,0,.05],t+n*.16+[0,0,.20],t+n*.20+[0,0,.42]]; [rod(g,put_(W,p),put_(W,q),r,tile,5) for p,q,r in zip(beam_[:-1],beam_[1:],(.07,.045))]
        if beasts:
            e_=R[0 if s<0 else -1]+[0,0,.20]; c=[e_+[0,0,0],e_+[s*.10,0,.26],e_+[-s*.02,0,.46],e_+[-s*.20,0,.44]]; [rod(g,put_(W,p),put_(W,q),r,tile,6 if fine else 4) for p,q,r in zip(c[:-1],c[1:],(.13,.10,.06))]
            if fine:
                for k in((f,) if bare else (f,b)): [lathe(g,[(.05,0),(.07,.08),(.03,.17),(.05,.21),(0,.26)],6,I[tile],c=put_(W,k[0]*(1-v)+k[-1]*v+[0,0,.10-.10*np.sin(np.pi*v)*h]),cap=False) for v in(.22,.34,.46)]
def tiers(g,fine,x,z,w,d,h,out=.55,W=E4,mat='greendk',trim='green',n=3,y=0.):
    """brackets that step out under a roof, in front and behind"""
    for s,V in((-1,W),(1,W@BACK)):
        xx,yy=(x,y) if s<0 else (-x,-y)
        for k in range(n):
            t=(k+1)/n; yk=yy-d/2-out*t; zk=z+h*(k+.5)/n; L=w+2*out*t*.7; bx(g,(xx,(yk+yy)/2,zk),(L-.10,abs(yk-yy)-.06,h/n*.98),mat,V)
            if not fine: continue
            m=max(2,int(L/.34)); [bx(g,(xx-L/2+(j+.5)*L/m,yk+.02,zk),(.15,.16,h/n*.62),trim if (j+k)%2 else 'blue',V) for j in range(m)]; bx(g,(xx,yk-.02,zk+h/n*.44),(L,.10,h/n*.14),'goldpaint' if k==n-1 else trim,V)
# ---------------------------------------------------------------- painted beams
def flower(g,W,x,z,r,mat,heart,y,n=6):
    a=np.linspace(0,2*np.pi,n*4,endpoint=False); q=(1-.28*np.cos(n*a)**2)*r
    for rr,m,o in((q,mat,0.),(np.full(len(a),r*.36),heart,.012)): g.add(put_(W,np.c_[x+rr*np.cos(a),np.full(len(a),y-.012-o),z+rr*np.sin(a)]),[list(range(len(a)))],None,I[m],.5)
def vine(g,W,x0,x1,z,a,y,stem='green',bloom=('pink','edgewhite'),leaf='green',pitch=1.3):
    """a stem that waves along a beam with leaves and blossoms in its bends"""
    n=max(1,int(round((x1-x0)/pitch))); X=np.linspace(x0,x1,n*12+1); Z=z+a*.62*np.sin((X-x0)/(x1-x0)*n*2*np.pi); S=plane(W,y); ridge(g,S,np.c_[X,Z],.030,.025,stem,3)
    for i in range(n*2):
        x=x0+(x1-x0)*(i+.5)/(2*n); s=1 if i%2 else -1; flower(g,W,x,z+s*a*.18,a*.42,bloom[i//2%len(bloom)],'yellow',y)
        for dx,dz,t in((-.30,-.55,2.2),(.30,-.55,.9),(-.42,.25,2.9),(.42,.25,.2)): c=A_([x+dx*a*1.6,z-s*dz*a]); u=A_([np.cos(t),np.sin(t)*-s]); v=A_([-u[1],u[0]]); P=[c-u*a*.34,c-u*a*.05+v*a*.13,c+u*a*.34,c-u*a*.05-v*a*.13]; P=P if area(P)>0 else P[::-1]; quad(g,put_(W,[(p[0],y-.014,p[1]) for p in P]),leaf)
def curls(g,W,x0,x1,z,a,y,mat,pitch=.8):
    """scrolls that roll in from both ends of a panel"""
    n=max(1,int(round((x1-x0)/pitch))); S=plane(W,y)
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n; s=1 if i%2 else -1; t=np.linspace(0,1,14); u=t*3.4*np.pi; r=a*.66*(1-.82*t); ridge(g,S,np.r_[[[x-pitch*.5*(x1-x0)/n/pitch,z-s*a*.66]],np.c_[x+r*np.sin(u),z-s*r*np.cos(u)]],np.r_[.012,np.full(14,.030)],.028,mat,3)
def diaper(g,W,x0,x1,z,a,y,mats=('red','blue','orange'),pitch=.62):
    """blossoms between slanted bands, the pattern along the lower beams"""
    n=max(1,int(round((x1-x0)/pitch))); p=(x1-x0)/n
    for i in range(n):
        x=x0+p*(i+.5); flower(g,W,x,z,a*.44,mats[i%len(mats)],'yellow',y)
        for s in(-1,1): P=[(x+p*.5-.05,z+s*a*.06),(x+p*.5+.05,z+s*a*.06),(x+p*.5+.05+p*.16,z+s*a*.84),(x+p*.5-.05+p*.16,z+s*a*.84)]; P=P if area(P)>0 else P[::-1]; i<n-1 and quad(g,put_(W,[(q[0],y-.010,q[1]) for q in P]),'edgewhite')
def painted(g,fine,x0,x1,z0,z1,d,ground,edge,kind,ink='goldpaint',W=E4,seed=1,y=0.,faces=(0,1)):
    """beam from x0 to x1 and z0 to z1 with coloured edges and a pattern in relief on both faces"""
    c=(x0+x1)/2; zc=(z0+z1)/2; L=x1-x0; h=z1-z0; e=min(.07,h*.14); bx(g,(c,y,zc),(L,d,h),ground,W)
    for zz in(z0+e/2,z1-e/2): bx(g,(c,y,zz),(L+.05,d+.07,e),edge,W)
    for f in faces:
        V,cx=(W,c) if f==0 else (W@BACK,-c); y_=-d/2-(y if f==0 else -y)*(-1); a=h/2-e*1.2
        if kind=='dragon':
            m=max(1,int(round(L/(h*4.6)))); [dragon(g,lambda x,z,q,o=cx-L/2+L*(i+.5)/m:plane(V,y_)(A_(x)+o,A_(z)+zc,q),L/m/2*.95,a,.07,ink,seed+i,6 if fine else 2,.55 if fine else .22,bool(fine)) for i in range(m)]
        elif not fine: bx(g,(cx,y_,zc),(L*.94,.02,h*.34),ink if kind!='vine' else 'green',V)
        elif kind=='vine': vine(g,V,cx-L/2+.15,cx+L/2-.15,zc,a,y_)
        elif kind=='curls': curls(g,V,cx-L/2+.1,cx+L/2-.1,zc,a,y_,ink)
        elif kind=='diaper': diaper(g,V,cx-L/2+.05,cx+L/2-.05,zc,a,y_)
def plaque(g,fine,x,z,w,h,words,ground,ink,W=E4,d=.34,y=0.,turned=False):
    """name board of a gate, the same on both faces. Characters run from right to left unless turned"""
    words=words[::-1] if turned else words
    for V,s in((W,1),(W@BACK,-1)):
        board(g,V@T((s*x,-d/2-(y if s>0 else -y)*-1,z)),words,w,h,ground,ink,'goldpaint',0.,e=min(w/len(words)*.78,h*.66))
# ---------------------------------------------------------------- street gates
def _foot(g,fine,x,w,d,h,W,mat='chinared',trim='goldpaint'):
    """plinth under a post: a waisted block with painted corners"""
    bx(g,(x,0,h*.11),(w,d,h*.22),mat,W); bx(g,(x,0,h*.5),(w*.84,d*.84,h*.60),mat,W); bx(g,(x,0,h*.90),(w*.98,d*.96,h*.20),mat,W)
    for V,s in((W,1),(W@BACK,-1)):
        q=lambda P:quad(g,put_(V,[(s*x+a*w*.42,-d*.42-.012,b*h) for a,b in P]),trim); q([(-.96,.77),(-.96,.42),(-.30,.77)]+[(-.30,.77)]); q([(.96,.42),(.96,.77),(.30,.77),(.30,.77)])
        if fine: bx(g,(s*x,-d*.49,h*.90),(w*.92,.02,h*.07),trim,V)
def street_gate():
    """gate at the foot of the street: two red posts and two posts wound with dragons carry painted beams, and seven swept roofs rise to the middle"""
    X1,X2=3.4,7.75
    def make(g,fine):
        for s in(-1,1):
            _foot(g,fine,s*X1,1.55,2.1,.92,E4); _foot(g,fine,s*X2,2.15,2.1,.92,E4); bx(g,(s*X1,0,3.85),(.78,.78,5.9),'chinared')
            lathe(g,[(.44,.9),(.44,6.25)],14,I['ochrebronze'],c=(s*X2,0,0),cap=False); [dragon(g,post_((s*X2,0),.44,3.58,turn=t),2.6,1.05,.17,'goldpaint',k,8 if fine else 3,.8 if fine else .35,bool(fine)) for k,t in((3,0.),(4,np.pi))]
            # brackets in the corners under the beams
            for a,b,z in((s*X1,-s,5.38),(s*X1,s,5.0),(s*X2,-s,5.0)):
                P=[(a+b*.39,z),(a+b*1.55,z),(a+b*1.30,z-.28),(a+b*.95,z-.34),(a+b*.70,z-.62),(a+b*.39,z-.78)]; extrude(g,P,.18,I['goldpaint'],rnd=.5)
            painted(g,fine,*sorted((s*(X1+.39),s*(X2-.35))),5.0,5.74,.44,'yellow','green','curls','green',seed=2); painted(g,fine,*sorted((s*(X1+.39),s*(X2-.35))),5.74,6.24,.30,'chinared','chinared','diaper'); painted(g,fine,*sorted((s*(X1+.20),s*(X2+1.0))),6.24,7.02,.62,'ochrebronze','jadepaint','dragon',seed=5)
            for x in(4.0,6.35): bx(g,(s*x,0,7.85),(.46,.46,1.7),'chinared')
            bx(g,(s*5.175,0,7.82),(1.9,.16,1.6),'ochrebronze'); [dragon(g,lambda x,z,h,V=V,k=k:plane(V,-.08)(A_(x)+k*s*5.175,A_(z)+7.82,h),.90,.74,.09,'goldpaint',6,7 if fine else 2,.7 if fine else .25,bool(fine)) for V,k in((E4,1),(BACK,-1))]
            painted(g,fine,*sorted((s*3.7,s*6.68)),8.64,9.12,.60,'ochrebronze','blue','dragon',seed=7); tiers(g,fine,s*5.18,9.12,2.5,.5,.55,.50); eaves(g,fine,s*5.18,9.72,4.9,2.35,.80,(1.0,1.0))
            tiers(g,fine,s*2.95,7.84,1.1,.4,.62,.34); eaves(g,fine,s*2.95,8.50,1.85,1.5,.50,(.0,.0),ends=(0,0),beasts=False)
            o=s*7.45; tiers(g,fine,o,7.02,1.3,.4,.72,.42); eaves(g,fine,s*7.95,7.84,2.75,1.9,.62,(.95,0) if s<0 else (0,.95),ends=(1,0) if s<0 else (0,1))
            extrude(g,[(s*X1-.42,6.72),(s*X1+.42,6.72),(s*X1+.42,6.25),(s*X1,5.72),(s*X1-.42,6.25)],.86,I['blue'],rnd=.5)
        painted(g,fine,-3.02,3.02,5.38,6.10,.50,'ochrebronze','jadepaint','curls','goldpaint'); bx(g,(0,0,6.42),(6.05,.30,.66),'chinared')
        for i in range(4): x=-2.25+1.5*i; bx(g,(x,0,6.42),(1.40,.36,.56),'navy' if i in(0,3) else 'ochrebronze'); [dragon(g,lambda a,b,h,V=V,k=k:plane(V,-.18)(A_(a)+k*x,A_(b)+6.42,h),.66,.25,.05,'goldpaint',i+1,3 if fine else 0,.5 if fine else .2,False) for V,k in((E4,1),(BACK,-1))]
        painted(g,fine,-4.05,4.05,6.74,7.80,.72,'yellow','blue','vine',seed=3); [bx(g,(s*1.84,0,8.42),(.46,.46,1.3),'chinared') for s in(-1,1)]; plaque(g,fine,0,8.42,3.0,1.02,'中華街','blue','edgewhite',turned=False)
        painted(g,fine,-2.22,2.22,9.04,9.52,.62,'ochrebronze','blue','dragon',seed=9); tiers(g,fine,0,9.52,4.0,.5,.62,.60); eaves(g,fine,0,10.20,6.4,2.7,.95,(1.15,1.15)); lathe(g,[(.16,0),(.20,.12),(.10,.22),(.20,.38),(.14,.52),(.06,.58),(.13,.70),(0,.84)],10,I['claytile'],c=(0,0,11.22),cap=False)
        for s in(-1,1): w=[(s*1.9,0,11.28),(s*1.5,0,11.50),(s*1.15,0,11.34),(s*.85,0,11.52),(s*.62,0,11.62)]; [rod(g,p,q,r,'claytile',6) for p,q,r in zip(w[:-1],w[1:],(.06,.10,.11,.09))]
    F,N=both(make); return F,N,[pt('ct_gate',0,-.55,8.4),pt('ct_dragonpost',-7.75,-.6,3.6),pt('ct_eaves',3.0,-1.2,11.2),pt('ct_brackets',-5.2,-.8,9.4)]
def arch(g,fine,x,w,z0,spring,z1,d,band='edgewhite',ground='yellow',ink='jadepaint',foot='blue'):
    """wall between two posts with a round opening: x middle, w width of the wall, spring: height where the arch starts, z1 its top"""
    r=w/2-.10; n=18 if fine else 10; a=np.linspace(np.pi,0,n); k=min(1.,(z1-spring-.20)/r); P=np.r_[[(x-w/2,z1),(x-w/2,z0),(x-r,z0)],np.c_[x+r*np.cos(a),spring+r*k*np.sin(a)],[(x+r,z0),(x+w/2,z0),(x+w/2,z1)]]; extrude(g,P,d,I[ground],rnd=.5)
    for V,s in((E4,1),(BACK,-1)):
        S=plane(V,-d/2); q=np.c_[s*x+(r+.10)*np.cos(a),spring+(r*k+.10)*np.sin(a)]; ridge(g,S,q,.13,.06,band,5); ridge(g,S,q,.05,.085,'red',3) if fine else None
        for t in(-1,1):
            bx(g,(s*x+t*(r+.04),-d/2-.02,spring-.06),(.20,.10,.14),foot,V)
            if fine:
                c=A_([s*x+t*w*.36,z1-(z1-spring)*.27]); u=np.linspace(0,1,13); R=w*.085*(1-.8*u); ridge(g,S,np.c_[c[0]+t*R*np.cos(u*9),c[1]+R*np.sin(u*9)],.032,.03,ink,3); ridge(g,S,[c+[t*w*.085,0],c+[t*w*.07,-w*.16],c+[t*w*.10,-w*.27]],[.03,.045,.01],.03,ink,3); ridge(g,S,[c+[-t*w*.02,w*.05],c+[-t*w*.13,w*.07],c+[-t*w*.22,w*.06]],[.03,.04,.01],.03,ink,3)
def hill_gate():
    """gate of three arches at the head of the stairs, its roofs on dense green brackets"""
    X1,X2=2.05,4.95
    def make(g,fine):
        for s in(-1,1):
            for x,w in((X1,1.25),(X2,1.25)): bx(g,(s*x,0,.50),(w,1.5,1.0),'chinared'); bx(g,(s*x,0,1.03),(w+.10,1.6,.22),'yellow'); bx(g,(s*x,0,1.03),(w+.13,1.63,.08),'chinared'); bx(g,(s*x,0,2.3),(.50,.56,2.4),'chinared'); bx(g,(s*x,0,1.30),(.54,.60,.34),'yellow'); [lathe(g,[(0,-.07),(.30,-.07),(.30,.07),(0,.07)],12,I['chinared'],c=(s*x,t*.86,.42),cap=False) for t in()]
            for x in(X1,X2): [bx(g,(s*x,t*.82,.34),(.16,.26,.62),'chinared') for t in(-1,1)]
            arch(g,fine,s*3.5,2.42,1.14,1.66,3.10,.34); painted(g,fine,*sorted((s*2.28,s*4.72)),3.10,3.52,.42,'red','blue','diaper'); painted(g,fine,*sorted((s*2.20,s*5.15)),3.58,3.92,.52,'yellow','blue','diaper')
            for x,z in((X1,3.66),(X2,3.40)): bx(g,(s*x,0,z),(.44,.66,.44),'yellow'); bx(g,(s*x,0,z),(.34,.69,.34),'green'); [flower(g,V,k*s*x,z,.13,'edgewhite','pink',-.35,5) for V,k in((E4,1),(BACK,-1))] if fine else None
            for x in(2.62,4.38): bx(g,(s*x,0,4.42),(.28,.34,1.0),'chinared')
            bx(g,(s*3.5,0,4.40),(1.48,.18,.94),'yellow')
            for V,k in((E4,1),(BACK,-1)):
                flower(g,V,k*s*3.5,4.40,.19,'pink','orange',-.09,8); S=plane(V,-.09); rim=A_([(-.66,-.40),(.66,-.40),(.66,.40),(-.66,.40),(-.66,-.40)])+[k*s*3.5,4.40]; ridge(g,S,rim,.05,.03,'jadepaint',3)
                if fine: curls(g,V,k*s*3.5-.62,k*s*3.5-.22,4.40,.34,-.09,'jadepaint',.4); curls(g,V,k*s*3.5+.22,k*s*3.5+.62,4.40,.34,-.09,'jadepaint',.4)
            painted(g,fine,*sorted((s*2.42,s*4.58)),4.92,5.16,.46,'blue','red','diaper'); tiers(g,fine,s*3.5,5.16,1.9,.4,.62,.52,mat='greendk',n=4); eaves(g,fine,s*3.5,5.80,3.95,2.15,.66,(.72,.72))
            tiers(g,fine,s*1.95,4.34,.95,.3,.46,.28,n=3); eaves(g,fine,s*1.95,4.82,1.30,1.25,.34,(0,0),ends=(0,0),beasts=False); tiers(g,fine,s*5.02,3.96,.95,.3,.50,.34,n=3); eaves(g,fine,s*5.32,4.50,1.75,1.5,.42,(.66,0) if s<0 else (0,.66),ends=(1,0) if s<0 else (0,1))
        arch(g,fine,0,3.62,1.14,1.66,3.34,.38); painted(g,fine,-1.82,1.82,3.34,3.84,.46,'red','blue','diaper'); painted(g,fine,-2.40,2.40,3.88,4.26,.60,'yellow','blue','diaper'); [bx(g,(s*1.20,0,4.92),(.30,.36,1.32),'chinared') for s in(-1,1)]; plaque(g,fine,0,4.90,1.86,1.06,'善鄰門','yellow','red',turned=True,d=.24)
        painted(g,fine,-1.42,1.42,5.56,5.84,.50,'blue','red','diaper'); tiers(g,fine,0,5.84,2.7,.45,.78,.66,mat='greendk',n=4); eaves(g,fine,0,6.66,5.1,2.6,.80,(.95,.95))
    F,N=both(make); return F,N,[pt('ct_hillgate',0,-.5,4.9),pt('ct_hillarch',0,-.45,3.2),pt('ct_brackets2',0,-1.0,6.2)]
def dragon_gate():
    """gate of two posts wound with golden dragons whose heads reach out to the sides, a painted lintel between them"""
    X=3.5
    def make(g,fine):
        for s in(-1,1):
            x=s*X; bx(g,(x,0,.16),(1.95,1.95,.32),'green'); bx(g,(x,0,.42),(1.85,1.85,.20),'goldpaint'); bx(g,(x,0,1.02),(1.56,1.56,1.05),'green'); bx(g,(x,0,1.66),(1.66,1.66,.22),'goldpaint'); bx(g,(x,0,1.84),(1.80,1.80,.16),'green')
            for V in(T((x,0,0)),T((x,0,0),rz=np.pi),T((x,0,0),rz=np.pi/2),T((x,0,0),rz=-np.pi/2)): bx(g,(0,-.78,1.02),(1.26,.03,.80),'goldpaint',V); dragon(g,lambda a,b,h,V=V:plane(V,-.795)(a,A_(b)+1.02,h),.58,.36,.10,'goldpaint',2,5 if fine else 1,.55 if fine else .22,bool(fine))
            lathe(g,[(.47,1.92),(.45,4.2),(.47,6.15)],14,I['postdark'],c=(x,0,0),cap=False); [dragon(g,post_((x,0),.46,4.02,turn=t),2.10,1.12,.24,'goldpaint',k,9 if fine else 3,.9 if fine else .4,bool(fine)) for k,t in((3,0.),(4,np.pi))]
            lathe(g,[(.50,6.10),(.66,6.20),(.68,6.34),(.60,6.40)],14,I['goldpaint'],c=(x,0,0)); lathe(g,[(.34,6.40),(.36,6.62),(.22,6.84),(.27,7.02),(.20,7.20),(0,7.28)],9,I['goldpaint'],c=(x,0,0),cap=False)
            # head and neck reaching outwards
            c=A_([(x+s*.2,-.1,5.35),(x+s*.75,-.12,5.62),(x+s*1.2,-.1,5.60),(x+s*1.62,-.1,5.66)]); [rod(g,p,q,r,'goldpaint',9) for p,q,r in zip(c[:-1],c[1:],(.30,.24,.20))]
            for z_,l,r in((.10,.62,.13),(-.12,.50,.09)): rod(g,c[-1]+[-s*.1,0,z_*.6],c[-1]+[s*l,0,z_],r,'goldpaint',8)
            lathe(g,[(.0,-.15),(.15,-.05),(.15,.08),(.0,.16)],8,I['goldpaint'],c=c[-1]+[s*.58,0,.16],cap=False); [rod(g,c[-1]+[-s*.02,t*.12,.14],c[-1]+[-s*.50,t*.24,.44],.045,'goldpaint',5) for t in(-1,1)]; [rod(g,c[1]+(c[3]-c[1])*t+[0,0,.18],c[1]+(c[3]-c[1])*t+[-s*.18,0,.38],.05,'goldpaint',4) for t in(.05,.25,.45,.65)]
        L=2*X-.90; bx(g,(0,0,5.02),(L,.55,1.98),'greendk')
        for z0,z1 in((5.50,6.00),(4.04,4.54)): bx(g,(0,0,(z0+z1)/2),(L,.68,z1-z0),'postdark'); [bx(g,(0,0,z),(L,.72,.05),'jadepaint') for z in(z0,z1)]
        for V in(E4,BACK):
            for zc in(5.75,4.29):
                [dragon(g,lambda a,b,h,o=o:plane(V,-.34)(A_(a)+o,A_(b)+zc,h),.78,.19,.06,'goldpaint',k,2 if fine else 0,.5 if fine else .25,bool(fine)) for o,k in((-.80,1),(.80,2))]
                for s in(-1,1): flower(g,V,s*2.72,zc,.17,'goldpaint','postdark',-.35,4); [quad(g,put_(V,[(s*(1.66+.18*j)+a,-.352,zc+b) for a,b in((-.06,0),(0,-.20),(.06,0),(0,.20))]),m) for j,m in enumerate(('jadepaint','blue','edgewhite'))]; [bx(g,(s*2.36,-.345,zc+q),(.34,.012,.035),'edgewhite' if k%2 else 'jadepaint',V) for k,q in enumerate((-.14,-.07,0,.07,.14))]
            P=A_([(-1.62,.0),(-1.42,-.24),(-1.20,-.28),(-1.05,-.38),(1.05,-.38),(1.20,-.28),(1.42,-.24),(1.62,0),(1.42,.24),(1.20,.28),(1.05,.38),(-1.05,.38),(-1.20,.28),(-1.42,.24)]); g.add(put_(V,np.c_[P[:,0],np.full(len(P),-.30),5.02+P[:,1]]),[list(range(len(P)))],None,I['postdark'],.4); board_ink(g,V@T((0,-.31,5.02)),'仁華門',.56,.78,'red')
            for s in(-1,1): dragon(g,lambda a,b,h:plane(V,-.28)(A_(a)+s*2.58,A_(b)+5.02,h),.40,.36,.07,'goldpaint',5,3 if fine else 0,.5 if fine else .25,bool(fine)); lathe(g,[(.05,-.30),(.20,-.12),(.20,.06),(.08,.16)],8,I['orange'],c=put_(V,(s*1.90,-.30,5.0)),sy=.4,cap=False) if fine else None
        for s in(-1,1): extrude(g,[(s*(X-.45),4.04),(s*(X-1.45),4.04),(s*(X-1.30),3.86),(s*(X-.95),3.80),(s*(X-.80),3.60),(s*(X-.45),3.55)],.34,I['jadepaint'],rnd=.5); S=lambda a,b,h,s=s:np.stack(np.broadcast_arrays(A_(a)*s+s*1.72,-.02-A_(h),A_(b)+6.34),-1); dragon(g,S,1.25,.33,.16,'goldpaint',2,0,.7 if fine else .35,bool(fine)); dragon(g,lambda a,b,h,s=s:np.stack(np.broadcast_arrays(A_(a)*s+s*1.72,.02+A_(h),A_(b)+6.34),-1),1.25,.33,.16,'goldpaint',2,0,.7 if fine else .35,bool(fine))
        lathe(g,[(.50,6.0),(.42,6.12),(.22,6.26),(.16,6.36)],12,I['goldpaint'],cap=False); lathe(g,[(.0,6.30),(.20,6.38),(.29,6.58),(.20,6.80),(0,6.88)],12,I['ochrebronze'],cap=False)
    F,N=both(make); return F,N,[pt('ct_dragongate',0,-.5,5.05),pt('ct_dragonhead',4.9,-.3,5.9),pt('ct_pearl',0,-.3,6.6)]
_G=None
def board_ink(g,W,words,e,pitch,mat):
    """characters without a board, from left to right"""
    global _G
    if _G is None: import json,os; _G=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hanja.json')))
    for i,c in enumerate(words):
        for part in _G[c]:
            t,A=tri(A_(part[0]),[A_(q) for q in part[1:]]); V=np.c_[A[:,0]*e+(i-(len(words)-1)/2)*pitch,np.zeros(len(A)),A[:,1]*e]; up=lambda t:t if np.cross(A[t[1]]-A[t[0]],A[t[2]]-A[t[0]])>0 else t[::-1]; g.add(put_(W,V),[[int(k) for k in up(x)] for x in t],None,I[mat],.5)
MAKE=dict(street_gate=street_gate,hill_gate=hill_gate,dragon_gate=dragon_gate)
