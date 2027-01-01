"""Outdoor works of a Chinatown on a hillside: the square with its inlaid floor and painted stairs, the wall of pictures, the stairs with stone lanterns, lamp posts.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad,cap
from seomun import bx,put_,twin
from square import ridge
from chinatown import A_,E4,BACK,both,eaves,flower,plane,board_ink
from chinastreet import carved,lantern,ring_
def floor_(z): return lambda x,y,h:np.stack(np.broadcast_arrays(A_(x),A_(y),z+A_(h)),-1)
def scroll(g,z,c,r,way,w,mat,turns=1.6,a0=0.,fine=1):
    """one curl of a cloud drawn on the floor"""
    t=np.linspace(0,1,22 if fine else 11); a=a0+way*t*turns*2*np.pi; q=r*(1-.80*t); ridge(g,floor_(z),np.c_[c[0]+q*np.cos(a),c[1]+q*np.sin(a)],w*(1-.35*t),.004,mat,3)
def cloud(g,z,c,s,mat,flip=1,fine=1):
    for dx,dy,r,way,a0 in((0,0,1.,1,-1.2),(-1.25*flip,-.25,.72,-1,-1.9),(1.3*flip,-.3,.66,1,-.6),(.35*flip,-1.05,.5,-1,1.2)): scroll(g,z,(c[0]+dx*s,c[1]+dy*s),r*s,way*flip,.075*s,mat,a0=a0,fine=fine)
    x=np.linspace(-2.1,2.2,18 if fine else 9); ridge(g,floor_(z),np.c_[c[0]+x*s,c[1]+(-1.35+.16*np.sin(x*3))*s],.05*s,.004,mat,3)
def carp(g,z,c,s,a,mat,fine=1):
    """fish in outline with scales"""
    C,S=np.cos(a),np.sin(a); R=lambda P:np.c_[c[0]+s*(P[:,0]*C-P[:,1]*S),c[1]+s*(P[:,0]*S+P[:,1]*C)]; t=np.linspace(0,1,16 if fine else 8); x=-1+2*t; b=.46*np.sin(np.pi*np.clip(t*.93+.07,0,1))**.75; L=lambda P,w=.05:ridge(g,floor_(z),R(A_(P)),w*s,.004,mat,3)
    for q in(-1,1): L(np.c_[x,q*b]); L([(-1,q*.05),(-1.25,q*.30),(-1.52,q*.48),(-1.38,q*.16),(-1.30,0)],.07); L([(-.1,q*.45),(-.35,q*.72),(-.55,q*.62),(-.5,q*.36)],.06)
    L([(.55,-.34),(.44,0),(.55,.34)]); L([(.74,.10),(.80,.14),(.84,.08)],.06)
    if fine: [L([(x_-.07,y_-.09),(x_+.05,y_),(x_-.07,y_+.09)],.022) for i,x_ in enumerate(np.linspace(-.72,.36,8)) for y_ in np.arange(-.36,.37,.18)+(i%2)*.09 if abs(y_)<.42*np.sin(np.pi*((x_+1)/2*.93+.07))**.75]
def treads(g,fine,x0,x1,y0,z0,rise,n,run=.30,mat='granite',paint=None,down=.5):
    """n steps going up towards +y; paint(i) gives [(from, to, material)] across the riser of step i"""
    r=rise/n; k=1 if fine else max(1,n//6)
    for i in range(0,n,k):
        m=min(k,n-i); z=z0+r*(i+m); y=y0+run*i; quad(g,[(x0,y,z0+r*i-.02),(x1,y,z0+r*i-.02),(x1,y,z),(x0,y,z)],mat,rnd=.3+.5*((i*7)%5)/5); quad(g,[(x0,y,z),(x1,y,z),(x1,y+run*m,z),(x0,y+run*m,z)],mat,rnd=.3+.5*((i*3)%5)/5)
        fine and bx(g,((x0+x1)/2,y+.01,z-.022),(x1-x0,.04,.044),mat)
        if paint: [quad(g,[(a,y-.013,z0+r*i+.01),(b,y-.013,z0+r*i+.01),(b,y-.013,z-(.05 if fine else 0)),(a,y-.013,z-(.05 if fine else 0))],c) for a,b,c in paint((i+m/2)/n)]
    for x,s in((x0,-1),(x1,1)): P=[(x,y0,z0-down),(x,y0+run*n,z0-down),(x,y0+run*n,z0+rise),(x,y0,z0+r)]; quad(g,P if s>0 else P[::-1],mat)
def sloped(g,fine,x,Y,Z,h=.95,mat='palestone',pitch=1.5,ball=True):
    """stone railing that follows the stairs on the line x: posts with balls, slabs between them and a hand rail"""
    L=np.r_[0,np.cumsum(np.hypot(np.diff(Y),np.diff(Z)))]; n=max(1,int(round(L[-1]/pitch))); s=np.linspace(0,L[-1],n+1); y,z=np.interp(s,L,Y),np.interp(s,L,Z)
    for i in range(n+1): bx(g,(x,y[i],z[i]+h*.5),(.20,.20,h*1.1),mat); ball and lathe(g,[(.05,0),(.11,.06),(.12,.12),(.08,.20),(0,.23)],8 if fine else 5,I[mat],c=(x,y[i],z[i]+h*1.05),cap=False)
    for i in range(n):
        for a,b,t in((.10,.52,.11),(.78,.92,.15)):
            a_,b_=a*h,b*h; P=lambda q:[(q,y[i],z[i]+a_),(q,y[i+1],z[i+1]+a_),(q,y[i+1],z[i+1]+b_),(q,y[i],z[i]+b_)]; quad(g,P(x+t/2),mat); quad(g,P(x-t/2)[::-1],mat); quad(g,[(x-t/2,y[i],z[i]+b_),(x+t/2,y[i],z[i]+b_),(x+t/2,y[i+1],z[i+1]+b_),(x-t/2,y[i+1],z[i+1]+b_)],mat)
def climb(prof,step=9.5,rise=.165,run=.31):
    """flights and landings along a slope given as [(distance, height)]: [(start, height, rise, steps)] and the line of the stairs"""
    P=A_(prof); n=max(1,int(round((P[-1,0]-P[0,0])/step))); s=np.linspace(P[0,0],P[-1,0],n+1); z=np.maximum.accumulate(np.interp(s,*P.T)); F=[]
    for i in range(n): d=z[i+1]-z[i]; k=int(round(d/rise)); k=min(k,int((s[i+1]-s[i]-.5)/run)); F.append((s[i],z[i],s[i+1],z[i+1],k))
    L=[(s[0],z[0])]; [L.extend([(a+k*run,zb),(b,zb)]) for a,_,b,zb,k in F]; return F,A_(L),run
SKY=('tealglass',)
def picture(u,half,kind):
    """colours across the risers at the height u of a flight, a picture painted on the stairs"""
    c=half*.33; e=half
    if kind==0:
        if u<.34: return [(-e,-c*1.15,'yellow'),(-c*1.15,c*1.15,'chinared'),(c*1.15,e,'yellow')]
        if u<.62: w=c*2.1*(1-.25*((u-.34)/.28)); return [(-e,-w,'mintpaint'),(-w,-w*.72,'chinapost'),(-w*.72,-w*.30,'yellow'),(-w*.30,w*.30,'greendk'),(w*.30,w*.72,'yellow'),(w*.72,w,'chinapost'),(w,e,'mintpaint')]
        if u<.72: w=c*2.5; return [(-e,-w,'skypaint'),(-w,w,'orangetile'),(w,e,'skypaint')]
        return [(-e,-c,'skypaint'),(-c,c*.4,'cleanwhite'),(c*.4,e,'skypaint')]
    h=.5+.28*np.sin(3.1*kind); a=-e+2*e*h
    if u<.30: return [(-e,a,'postgreen'),(a,e,'mintpaint')]
    if u<.58: w=e*(.58-u)/.28; return [(-e,max(-e,a-w),'skypaint'),(max(-e,a-w),min(e,a+w),'greendk'),(min(e,a+w),e,'skypaint')]
    return [(-e,a,'skypaint'),(a,min(e,a+.7),'cleanwhite'),(min(e,a+.7),e,'skypaint')]
def hillstairs(prof,half=1.75,north=11.5,south=3.6,deep=14.):
    """square with an inlaid floor, the painted stairs that climb from it and the broad stone steps before the upper gate. prof: [(distance into the hill, height)] of the ground, from the back of the square"""
    F_,L,run=climb(prof); wide=F_[-1][0]
    def make(g,fine):
        x0,x1=-north,south; quad(g,[(x0,0,.02),(x1,0,.02),(x1,deep,.02),(x0,deep,.02)],'creamstone'); [bx(g,((x0+x1)/2,y,-.24),(x1-x0,.9,.58),'greypaver') for y in(.45,)]; [bx(g,(x,deep/2,-.24),(.5,deep,.56),'greypaver') for x in(x0+.25,x1-.25)]
        if fine: [bx(g,(x,deep/2+.4,.021),(.018,deep-.9,.01),'greypaver') for x in np.arange(x0+1.1,x1-.5,.9)]; [bx(g,((x0+x1)/2,y,.021),(x1-x0-1.,.018,.01),'greypaver') for y in np.arange(1.8,deep,.9)]
        [cloud(g,.03,c,s,'charbrick',f,fine) for c,s,f in(((-8.2,4.6),1.25,1),((-3.2,11.2),1.05,-1),((-8.6,10.4),1.1,-1),((1.2,7.6),.9,1))]; carp(g,.03,(-3.6,4.2),1.75,.35,'charbrick',fine); carp(g,.03,(.9,3.2),1.15,1.9,'charbrick',fine)
        for i,(a,za,b,zb,k) in enumerate(F_):
            w=half if b<wide else 6.6; top=b>=wide
            if k: treads(g,fine,-w,w,a,za,zb-za,k,run,paint=(lambda u,i=i:picture(u,half,i)) if i<4 else None,down=1.4)
            y=a+k*run; bx(g,(0,(y+b)/2,zb-.6),(2*w,b-y,1.2),'granite')
            if top: bx(g,(0,a+.1,za-.6),(2*w+.2,.5,1.3),'granite')
        m=L[:,0]<=wide; Y,Z=L[m,0],L[m,1]
        for s in(-1,1):
            for i,(a,za,b,zb,k) in enumerate(F_):
                if b<wide or not i: P=[(a,za-1.4),(b,zb-1.4),(b,zb+.18),(a+k*run,zb+.18),(a,za+.18)]; [quad(g,([(s*half+o,*p) for p in Q] if s*o>=0 else [(s*half+o,*p) for p in Q][::-1]),'granite') for o in(.0,s*.42) for Q in([P[0],P[1],P[3],P[4]],[P[1],P[2],P[3],P[3]][:3]+[P[3]])]; quad(g,[(s*half+min(0,s*.42),a,za+.18),(s*half+max(0,s*.42),a,za+.18),(s*half+max(0,s*.42),a+k*run,zb+.18),(s*half+min(0,s*.42),a+k*run,zb+.18)],'granite'); quad(g,[(s*half+min(0,s*.42),a+k*run,zb+.18),(s*half+max(0,s*.42),a+k*run,zb+.18),(s*half+max(0,s*.42),b,zb+.18),(s*half+min(0,s*.42),b,zb+.18)],'granite')
            sloped(g,fine,s*(half+.21),Y,Z+.18,.95)
        h=2.75; bx(g,((x0-half-.4)/2,deep+.25,h/2-.5),(-half-.4-x0,.5,h+1.),'redrender'); bx(g,((x0-half-.4)/2,deep+.25,h+.06),(-half-.3-x0,.62,.14),'greypaver'); carved(g,fine,T((0,deep+.25,0)),x0+.2,-half-.6,h+.13,.85); quad(g,[(x0,deep+.4,h),(-half-.4,deep+.4,h),(-half-.4,deep+6.5,h+.4),(x0,deep+6.5,h+.4)],'greypaver')
        bx(g,(x0-.25,deep/2+1.,h*.34-.3),(.5,deep-2.,h*.68+.6),'redrender'); bx(g,(x0-.25,deep/2+1.,h*.68+.05),(.62,deep-2.,.12),'greypaver'); [bx(g,(x0-.25,y,h*.68+.55),(.05,.05,.95),'steel') for y in np.arange(2.2,deep-.2,1.2 if fine else 3.)]; [rod(g,(x0-.25,2.2,h*.68+z),(x0-.25,deep-.1,h*.68+z),.03,'steel',5) for z in(.55,1.02)]
        bx(g,((south+half+.42)/2,deep+.25,h/2-.5),(south-half-.42,.5,h+1.),'slate'); quad(g,[(half+.5,deep-.012,.3),(south-.1,deep-.012,.3),(south-.1,deep-.012,h-.3),(half+.5,deep-.012,h-.3)],'slateblue')
        c=(-half-2.3,deep-.03,1.45); k=26 if fine else 12; t=np.linspace(0,2*np.pi,k+1); [ridge(g,plane(E4,c[1]),np.c_[c[0]+r*np.cos(t),c[2]+r*np.sin(t)],.07,.05,m_,3) for r,m_ in((1.12,'cleanwhite'),(.99,'blue'))]; P=[(c[0]+.95*np.cos(a),c[1],c[2]+.95*np.sin(a)) for a in t[:-1]]; g.add(A_(P),[list(range(k))],None,I['skypaint'],.5); g.add(A_([(c[0]-.8,c[1]-.02,c[2]-.5),(c[0]+.8,c[1]-.02,c[2]-.5),(c[0]+.35,c[1]-.02,c[2]+.1),(c[0],c[1]-.02,c[2]+.45),(c[0]-.3,c[1]-.02,c[2]+.15)]),[[0,1,2,3,4]],None,I['brickred'],.5)
        for x,y in((x0+1.1,.9),(x1-1.1,.9),(-half-.55,deep-1.0),(half+.45,deep-1.0)): planter(g,fine,(x,y,.02),.62 if y<2 else .42)
        for x in(x0+1.9,x1-.55): globelamp(g,fine,(x,1.1,0))
        bx(g,(x0+.75,7.4,.48),(.55,2.6,.07),'amberwood'); bx(g,(x0+.35,7.4,.80),(.07,2.6,.45),'amberwood'); [bx(g,(x0+.7,y,.24),(.5,.08,.46),'blackmetal') for y in(6.4,8.4)]
    F,N=both(make); i=1 if len(F_)>1 else 0; return F,N,[pt('ct_plazafloor',-3.6,4.2,.05,(0,0,1)),pt('ct_paintstair',0,F_[i][0]+1.5,F_[i][1]+1.1),pt('ct_moonwall',-half-2.3,deep-.1,1.45)]
def planter(g,fine,c,r=.6):
    """red octagonal flower tub with a gilt pattern"""
    c=A_(c); lathe(g,[(r*.72,0),(r*.98,r*.55),(r*1.10,r*.80),(r*1.10,r*.95),(r*.92,r*.95),(r*.90,r*.80)],8,I['chinapost'],c=c,smooth=False); fine and lathe(g,[(r*1.0,r*.58),(r*1.06,r*.66),(r*1.02,r*.70)],8,I['goldpaint'],c=c,smooth=False,cap=False); fine and lathe(g,[(r*.80,r*.10),(r*.84,r*.14),(r*.86,r*.20)],8,I['jadepaint'],c=c,smooth=False,cap=False)
    q=np.random.default_rng(int(abs(c[0]*71+c[1]*13))%999)
    for i in range(22 if fine else 8): a,d=q.uniform(0,6.28),r*.85*q.random()**.5; s=r*(.20 if fine else .32)*q.uniform(.7,1.2); lathe(g,[(0,-s*.5),(s,0),(s*.7,s*.6),(0,s*.9)],6 if fine else 5,I[('petal','pink','postgreen','postgreen','purple')[int(q.integers(5))]],c=c+[d*np.cos(a),d*np.sin(a),r*1.0+r*.28*(1-d/r)],cap=False)
def globelamp(g,fine,c,h=4.6,turn=0.):
    """red post with two yellow bracket boards and round lamps"""
    W=T(tuple(c),rz=turn); k=12 if fine else 7; lathe(g,[(.24,0),(.24,.25),(.13,.45),(.11,h-1.1),(.22,h-.95),(.26,h-.72),(.20,h-.50),(.12,h-.42),(.09,h)],k,I['chinared'],c=put_(W,(0,0,0))); fine and [lathe(g,[(.15,z),(.17,z+.03),(.15,z+.06)],k,I['goldpaint'],c=put_(W,(0,0,0)),cap=False) for z in(.5,h-1.2,h-.4)]
    for s in(-1,1): bx(g,(s*.42,0,h-.05),(.50,.06,.80),'boomyellow',W); fine and [ridge(g,plane(W@T((0,y,0)),0) if y<0 else plane(W@BACK@T((0,-y,0)),0),np.c_[(s if y<0 else -s)*.42+.15*np.sin(np.linspace(0,9,20)),h-.36+np.linspace(0,.62,20)],.03,.012,'blackmetal',3) for y in(-.031,.031)]; rod(g,put_(W,(s*.66,0,h)),put_(W,(s*.92,0,h)),.03,'goldpaint'); lathe(g,[(0,-.24),(.15,-.19),(.24,0),(.15,.19),(0,.24)],k,I['discream'],c=put_(W,(s*1.14,0,h)),cap=False)
def lamps(rows=()):
    """red street lamps with two hanging lanterns and a basket of flowers. rows: [x, y, ground, turn]"""
    def make(g,fine):
        q=np.random.default_rng(4); k=10 if fine else 6
        for x,y,z,a in rows:
            W=T((x,y,z),rz=np.radians(a)); h=4.7; lathe(g,[(.17,0),(.17,.5),(.085,.62),(.075,h)],k,I['chinapost'],c=put_(W,(0,0,0))); fine and [lathe(g,[(.10,zz),(.12,zz+.04),(.10,zz+.08)],k,I['goldpaint'],c=put_(W,(0,0,0)),cap=False) for zz in(.62,1.3,2.9,3.1,h-.35)]
            for zz,l in((h-.12,1.7),(h+.16,1.15)): bx(g,(0,0,zz),(l,.07,.08),'chinapost',W)
            fine and [bx(g,(s*.34,0,h+.02),(.05,.06,.26),'chinapost',W) for s in(-1,1)]; bx(g,(0,0,h+.28),(.09,.09,.30),'chinapost',W)
            for s in(-1,1):
                c=put_(W,(s*.74,0,h-.16)); lathe(g,[(.015,0),(.05,-.06),(.24,-.20),(.22,-.24)],6,I['bronze'],c=c,cap=False,smooth=False); lathe(g,[(.16,-.24),(.20,-.62),(.10,-.68),(0,-.70)],6,I['discream'],c=c,cap=False,smooth=False); fine and [rod(g,c+[.17*np.cos(t),.17*np.sin(t),-.22],c+[.21*np.cos(t),.21*np.sin(t),-.63],.012,'bronze',4) for t in np.arange(6)*np.pi/3+.0]
            for i in range(26 if fine else 9): t,d=q.uniform(0,6.28),.46*q.random()**.5; s=(.12 if fine else .20)*q.uniform(.7,1.2); lathe(g,[(0,-s),(s,0),(0,s*.9)],6 if fine else 5,I[('petal','pink','purple','postgreen','postgreen')[int(q.integers(5))]],c=put_(W,(d*np.cos(t),d*np.sin(t),2.45+.30*(1-(d/.5)**2)*q.random()-.18*q.random())),cap=False)
    F,N=both(make); x,y,z,a=rows[0]; return F,N,[pt('ct_lamp',x,y-.2,z+4.4)]
def picturewall(line,z,h=3.0,pitch=4.4):
    """red wall with painted tiles and a roof of orange tiles. line: [(x, y)] with the pictures on the right side going along it, z: ground at each point"""
    P=A_(line); z=A_(z); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(1,int(round(s[-1]/pitch))); t=np.linspace(0,s[-1],n+1); X=np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]; Z=np.interp(t,s,z)
    def make(g,fine):
        r=np.random.default_rng(8)
        for i in range(n):
            a,b=X[i],X[i+1]; d=b-a; L=float(np.hypot(*d)); W=T((*a,min(Z[i],Z[i+1])),rz=np.arctan2(d[1],d[0])); bx(g,(L/2,.16,h/2-.5),(L+.02,.32,h+1.),'chinapost',W); bx(g,(0,-.03,h/2),(.20,.14,h),'chinared',W); bx(g,(L/2,-.03,.16),(L,.12,.34),'chinared',W); bx(g,(L/2,-.02,h-.12),(L,.10,.22),'greendk',W)
            for c0 in(.27,.73):
                for k,zc in enumerate((.98,2.14)):
                    w,hh=L*.40,1.0; x=L*c0; q=lambda u0,u1,v0,v1,m,e:quad(g,put_(W,[(x+w*u0,-e,zc+hh*v0),(x+w*u1,-e,zc+hh*v0),(x+w*u1,-e,zc+hh*v1),(x+w*u0,-e,zc+hh*v1)]),m,rnd=r.random()); q(-.5,.5,-.5,.5,'edgewhite',.006)
                    if not fine: q(-.48,.30,-.46,.46,('slateblue','skypaint','jadepaint','ochrerender')[int(r.integers(4))],.012); continue
                    sky,hill,low=[('skypaint','jadepaint','postgreen'),('discream','slate','brickred'),('mintpaint','greendk','jadepaint'),('ochrerender','brickred','plank'),('skypaint','slate','postgreen')][int(r.integers(5))]; q(-.48,.28,-.46,.46,sky,.010); f=r.uniform(-.3,.1); H_=[(-.48,-.1),(f-.12,.10+.25*r.random()),(f+.05,.02),(f+.2,.18+.2*r.random()),(.28,-.05)]
                    g.add(put_(W,[(x+w*u,-.014,zc+hh*v) for u,v in[(-.48,-.46),(.28,-.46)]+H_[::-1]]),[[0,1,2,3,4,5,6]],None,I[hill],r.random()); q(-.48,.28,-.46,-.16-.1*r.random(),low,.018)
                    for j in range(int(r.integers(1,4))): u=r.uniform(-.38,.18); v=r.uniform(.24,.5); m=('chinared','edgewhite','blue','yellow','blackmetal')[int(r.integers(5))]; g.add(put_(W,[(x+w*(u+a_),-.022,zc+hh*(-.42+v*b_)) for a_,b_ in((-.055,0),(.055,0),(.035,.62),(0,.72),(-.035,.62))]),[[0,1,2,3,4]],None,I[m],.5); flower(g,W,x+w*u,zc+hh*(-.42+v*.86),.045*hh,'discream','discream',-.024,5)
                    [bx(g,(x+w*(.34+.05*j),-.008,zc+hh*.04),(.014,.006,hh*.66),'blackmetal',W) for j in range(3)]
            eaves(g,fine,L/2,h+.02,L+.06,1.25,.42,(0,0),'orangetile',.9,y=.16,W=W,under='greendk',beasts=False,disc='goldpaint',ends=(i==0,i==n-1))
    F,N=both(make); m=n//2; d=X[m+1]-X[m]; d=d/np.hypot(*d); c=(X[m]+X[m+1])/2; return F,N,[pt('ct_picturewall',c[0]+d[1]*.1,c[1]-d[0]*.1,Z[m]+1.6,(d[1],-d[0],0))]
def stonelantern(g,fine,c,h=2.5,kind=0,turn=0.):
    """garden lantern of stone: foot, post, fire box with windows, broad roof and a bud"""
    k=h/2.5; c=A_(c); L=lambda p,n,sm=False,rot=0.:lathe(g,[(r*k,z*k) for r,z in p],n,I['palestone'],c=c,smooth=sm,rot=rot+turn,cap=True); e=12 if fine else 7
    if kind: L([(.42,0),(.42,.10),(.30,.22),(.17,.32),(.15,.60),(.20,.66),(.20,.74),(.14,.80),(.13,1.10),(.30,1.30),(.34,1.40),(.30,1.44)],e,True); L([(.21,1.42),(.23,1.80)],6); L([(.50,1.78),(.56,1.84),(.40,2.00),(.16,2.16),(.08,2.20),(.14,2.30),(.10,2.42),(0,2.5)],6)
    else: L([(.40,0),(.40,.12),(.30,.20)],4,False,np.pi/4); L([(.26,.18),(.19,.50),(.17,.80),(.24,1.10),(.36,1.22),(.36,1.32)],4,False,np.pi/4); L([(.25,1.30),(.25,1.78)],4,False,np.pi/4); L([(.52,1.74),(.58,1.82),(.38,2.0),(.14,2.14)],6); L([(.10,2.10),(.15,2.22),(.08,2.40),(0,2.48)],8,True)
    if fine: [bx(g,(0,-(.20 if kind else .18)*k,(1.60 if kind else 1.56)*k),(.16*k,.03,.20*k),'blackstone',T(tuple(c),rz=turn+a)) for a in(0,np.pi)]
def confucius(h=3.6):
    """standing scholar with a long beard and clasped hands in wide sleeves, white stone"""
    import landmarks as Q; from sdf import S as D
    s=D((-.50,-.42,0),(.50,.42,1.80),.0125); E,L,B=s.E,s.L,s.box; Z=[0,.04,.30,.62,.92,1.16,1.34,1.42,1.47]; Q.loft(s,Z,[.285,.29,.265,.255,.265,.285,.235,.14,.075],[.225,.23,.205,.190,.190,.185,.150,.105,.070],[.0,.0,.0,.0,.0,.0,.01,.01,.0],0,.03); Q.folds(s,.085,.014,.10,.80,1.2,0,.24)
    for q in(-1,1): L((q*.245,.01,1.30),(q*.345,-.06,1.02),.095,.115,.04); L((q*.345,-.06,1.02),(q*.10,-.235,1.06),.110,.085,.04); L((q*.30,-.08,.98),(q*.25,-.10,.58),.100,.060,.04); E((q*.18,-.17,.84),(.075,.060,.22),.04); L((q*.16,-.06,.05),(q*.17,-.24,.03),.055,.045,.02)
    E((0,-.265,1.10),(.065,.040,.075),.02); Q.visage(s,1.585,.102,-.015); E((0,.020,1.660),(.105,.110,.060),.02); E((0,.030,1.730),(.058,.058,.045),.015); [L((u*.030,-.105,1.50),(u*.020,-.150,1.28-.02*abs(u)),.022,.010,.015) for u in(-1,0,1)]; [L((q*.035,-.110,1.545),(q*.062,-.125,1.44),.010,.006,.008) for q in(-1,1)]
    return [Q.solid(s,h,'palestone',t) for t in(2200,13000)]
def lanternsteps(prof,half=1.55,side=1.7,statue=46.,wide=4.6,board='孔子'):
    """old stone steps between paved slopes, pairs of stone lanterns and strings of paper lanterns, and the scholar's statue before the broad steps at the top. prof as in hillstairs"""
    F_,L,run=climb(prof,7.6,.165,.34); body=confucius()
    def make(g,fine):
        zat=lambda y:float(np.interp(y,L[:,0],L[:,1]))
        for i,(a,za,b,zb,k) in enumerate(F_):
            w=half if b<statue+1 else wide
            if k: treads(g,fine,-w,w,a,za,zb-za,k,run,'granite',down=1.2)
            y=a+k*run; bx(g,(0,(y+b)/2,zb-.5),(2*w,b-y,1.),'greypaver'); W=w+side if w<wide else w+.4
            for s in(-1,1):
                if w<wide: bx(g,(s*(w+side/2),(a+b)/2,(za+zb)/2-.55),(side,b-a,abs(zb-za)+.9),'granite') if 0 else quad(g,[(s*w if s>0 else -W,a,za+.06),(W if s>0 else -w,a,za+.06),(W if s>0 else -w,b,zb+.06),(s*w if s>0 else -W,b,zb+.06)],'greypaver'); bx(g,(s*(w+.1),a+.25,za+.30),(.9,.9,.95),'granite'); stonelantern(g,fine,(s*(w+.1),a+.25,za+.77),2.3,(i+(s>0))%2)
                P=[(a,za-1.2),(b,zb-1.2),(b,zb+.42),(a,za+.42)]
                for o in(0,.34): q=[(s*(W+o),*p) for p in P]; quad(g,q if (s>0)==(o>0) else q[::-1],'granite')
                quad(g,[(s*W+min(0,s*.34),a,za+.42),(s*W+max(0,s*.34),a,za+.42),(s*W+max(0,s*.34),b,zb+.42),(s*W+min(0,s*.34),b,zb+.42)],'granite')
        for s in(-1,1):
            p0,p1=A_((s*(half+side+.6),-1.4,4.3)),A_((s*1.9,statue-5,zat(statue-5)+4.2)); t=np.linspace(0,1,15); C=p0+(p1-p0)*t[:,None]-np.c_[0*t,0*t,4*t*(1-t)*.9]; [rod(g,a,b,.012,'blackmetal',4) for a,b in zip(C[:-1],C[1:])]
            for j,t_ in enumerate(np.linspace(.03,.97,26)): c=p0+(p1-p0)*t_-[0,0,4*t_*(1-t_)*.9]; r=.17; lathe(g,[(r*.35,-r*2),(r,-r*1.05),(r*.35,-.02)],9 if fine else 6,I[('redrender','blue','yellow','greenroof','orange')[j%5]],c=c,cap=False)
            lathe(g,[(.13,0),(.13,.7),(.07,.8),(.06,4.4)],9 if fine else 6,I['blackmetal'],c=(s*(half+side+.6),-1.4,-.1)); bx(g,(s*(half+side+.2),-1.4,4.2),(.9,.05,.06),'blackmetal'); lathe(g,[(.03,0),(.24,-.16),(.18,-.20),(.16,-.60),(0,-.62)],6,I['bronze'],c=(s*(half+side-.15),-1.4,4.15),cap=False,smooth=False)
        y=statue-2.6; z=zat(y); bx(g,(0,y,z+.15),(3.9,3.1,.55),'granite'); bx(g,(0,y,z+.34),(3.5,2.7,.22),'granite'); bx(g,(0,y,z+1.15),(1.95,1.6,1.6),'blackstone'); fine and [bx(g,(0,y,z+zz),(1.96,1.61,.012),'slate') for zz in(.9,1.45)]; fine and board_ink(g,T((0,y-.815,z+1.62)),board,.36,.46,'edgewhite'); g.merge(body[fine],T((0,y,z+1.95)))
        e=L[-1]; bx(g,(0,e[0]+.3,e[1]-.4),(2*wide+6.,1.2,1.0),'granite'); [carved(g,fine,T((0,e[0]+.3,0)),a,b,e[1]+.1,.95) for a,b in((-wide-2.9,-2.),(2.,wide+2.9))]
    F,N=both(make); k=F_[1]; y=statue-2.6; return F,N,[pt('ct_stonelantern',-half-.1,k[0]-.1,k[1]+2.3),pt('ct_confucius',0,y-.8,float(np.interp(y,L[:,0],L[:,1]))+4.2),pt('ct_oldsteps',0,F_[2][0]+.6,F_[2][1]+.4)]
MAKE=dict(hillstairs=hillstairs,chinalamps=lamps,picturewall=picturewall,lanternsteps=lanternsteps)
