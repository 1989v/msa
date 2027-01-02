"""Old workshop quarter of a city, turned into streets of cafes and shops: a row of brick storehouses along a road, a brick box with arched windows, a yard between two brick wings, a railway station on concrete frames, a corner house with a roof terrace, a pavilion of metal mesh with a star on top, and the paint and wires of the lanes between them.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts). The row, the box and the yard are laid out on the street grid of the quarter."""
import numpy as np, hanok as H, seomun as Q
from shapely.geometry import Point, Polygon, box as area_
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
from sayuwon import A_,ccw,side,lid,facet,railing
from seomun import bx,put_,pane,beam,wall_,twin,parapet,UP
from gwangjang import flat,solid,strip
Q.LATIN.update({'o':[[(.5+.46*np.cos(a),.36+.36*np.sin(a)) for a in np.linspace(0,2*np.pi,13)]],'n':[[(.1,.72),(.1,0)],[(.1,.5),(.3,.72),(.62,.72),(.88,.5),(.88,0)]],'i':[[(.5,.72),(.5,0)],[(.5,1.10),(.5,1.03)]]}); Q.LATIN.setdefault('3',[[(.08,1),(.9,1),(.45,.6),(.75,.55),(.92,.3),(.75,.05),(.4,0),(.08,.16)]])
rect=lambda x0,x1,z0,z1:[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def sheet(g,W,P,mat,y=0.,rnd=.5):
    """flat shape on the plane y of W, its outline in metres along x and z"""
    facet(g,put_(W,(0,y,0)),W[:3,0],W[:3,2],P,mat,uv=lambda p:(p[0],p[1]),rnd=rnd)
def face(g,W,P,mat,holes=(),deep=.24,inner=None,y=0.,rnd=.5):
    """wall with openings cut through it and the thickness of the wall shown in them"""
    facet(g,put_(W,(0,y,0)),W[:3,0],W[:3,2],P,mat,holes,uv=lambda p:(p[0],p[1]),rnd=rnd)
    for h in holes:
        q=ccw(h)
        for a,b in zip(q,np.roll(q,-1,0)): L=float(np.linalg.norm(b-a)); quad(g,put_(W,[(a[0],y,a[1]),(b[0],y,b[1]),(b[0],y+deep,b[1]),(a[0],y+deep,a[1])]),inner or mat,[(0,0),(L,0),(L,deep),(0,deep)],rnd)
def sash(g,W,x0,x1,z0,z1,nx,nz,fine,mat='bayglass',bar='blackmetal',y=.16,t=.04,edge=.07,rnd=.5):
    """window of small panes: glass set back in the wall, bars in front of it"""
    quad(g,put_(W,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]),mat,[(.06,.06),(.94,.06),(.94,.94),(.06,.94)] if fine else [(0,0),(nx,0),(nx,nz),(0,nz)],rnd)
    for x in(x0+edge/2,x1-edge/2): bx(g,(x,y-.03,(z0+z1)/2),(edge,.08,z1-z0),bar,W)
    for z in(z0+edge/2,z1-edge/2): bx(g,((x0+x1)/2,y-.03,z),(x1-x0,.08,edge),bar,W)
    if fine: [bx(g,(x0+(x1-x0)*i/nx,y-.02,(z0+z1)/2),(t,.05,z1-z0),bar,W) for i in range(1,nx)]; [bx(g,((x0+x1)/2,y-.02,z0+(z1-z0)*i/nz),(x1-x0,.05,t),bar,W) for i in range(1,nz)]
def hazard(g,W,x0,x1,z0,z1,y=-.012,w=.36,lean=1.,mats=('hazardbrick','sootbrick')):
    """slanting yellow and black bands painted on brick"""
    R=area_(x0,z0,x1,z1); D=abs(lean)*(x1-x0); z=z0-D-w; i=0
    while z<z1+D:
        a,b=(0,lean*(x1-x0)); S_=Polygon([(x0,z+a),(x1,z+b),(x1,z+b+w),(x0,z+a+w)]).intersection(R)
        if S_.area>1e-3: sheet(g,W,A_(S_.exterior.coords)[:-1],mats[i%2],y)
        z+=w; i+=1
def bar(g,W,p,q,w,d,mat,y=0.):
    """straight piece w wide and d deep on the plane y of W, from p to q along x and z"""
    p,q=A_(p),A_(q); u=(q-p)/max(float(np.linalg.norm(q-p)),1e-6); m=(p+q)/2; bx(g,(0,0,0),(float(np.linalg.norm(q-p))+w*.5,d,w),mat,W@frame((m[0],y-d/2,m[1]),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
def pipes(g,W,P,r=.06,mat='ivorypaint',fine=1): P=[put_(W,p) for p in P]; [rod(g,a,b,r,mat,8 if fine else 4) for a,b in zip(P[:-1],P[1:])]
def ribs(g,a,b,z0,z1,tone):
    """wall clad in ribbed sheets; tone is a number in the table of sheet colours"""
    a,b=A_(a),A_(b); L=float(np.linalg.norm(b-a)); quad(g,[(*a,z0),(*b,z0),(*b,z1),(*a,z1)],'sheetroof',[(0,z0),(L,z0),(L,z1),(0,z1)],(tone+.5)/16)
def slopes(g,a,b,c,d,z,rise,mat,over=(.5,.3),thick=.16,edge='sootmetal',rnd=.5,ridge=True):
    """two slopes over four corners; the ridge runs from the middle of a-b to the middle of c-d. a and b are the corners of the front. mat: a paint, or the number of a tone of ribbed sheets"""
    if isinstance(mat,int): mat,rnd='sheetroof',(mat+.5)/16
    a,b,c,d=map(A_,(a,b,c,d)); x=(c-b)/np.linalg.norm(c-b); y=(b-a)/np.linalg.norm(b-a); f,s=over; k=rise/(np.linalg.norm(b-a)/2)*s; a,b,c,d=a-x*f-y*s,b-x*f+y*s,c+x*f+y*s,d+x*f-y*s; e,h=(a+b)/2,(c+d)/2; L=float(np.linalg.norm(d-a)); w=float(np.hypot(np.linalg.norm(b-a)/2,rise+k)); up=A_([0,0,thick])
    A3=lambda p,q:A_([*p,q])
    for p,q,m,n,o in((a,d,h,e,1),(b,c,h,e,-1)):
        P=[A3(p,z-k),A3(q,z-k),A3(m,z+rise),A3(n,z+rise)]; uv=[(0,0),(L,0),(L,w),(0,w)]; top=[v+up for v in P]
        quad(g,top[::-1] if o>0 else top,mat,uv[::-1] if o>0 else uv,rnd); quad(g,P if o>0 else P[::-1],'sootmetal',uv if o>0 else uv[::-1],rnd)
    for m,n in((a,e),(e,b),(c,h),(h,d)): hz=lambda v:z+rise if v is e or v is h else z-k; beam(g,A3(m,hz(m)+thick*.4),A3(n,hz(n)+thick*.4),.07,thick+.16,edge)
    for p,q in((a,d),(b,c)): beam(g,A3(p,z-k+thick*.4),A3(q,z-k+thick*.4),.07,thick+.1,edge)
    if ridge: beam(g,A3(e,z+rise+thick+.02),A3(h,z+rise+thick+.02),.34,.06,'sheetgrey')
def shrubs(S,at,fine,seed=2,mats=('boxsprig','azaleasprig')):
    """low plants in beds and pots, each at [x, y, z, radius, height]"""
    from surfbeach import undergrowth
    t=undergrowth([[x,y,z,i*77%360,a*2.1,h] for i,(x,y,z,a,h) in enumerate(at)],seed,mats)[fine]; S.lib.update({f'ssu-{n}{seed}':m for n,m in t.lib.items()}); [S.put(f'ssu-{n}{seed}',w) for n,v in t.inst.items() for w in v]
def shade(g,x,y,z,fine,r=1.5,mat='discream',shut=False,h=2.5):
    """parasol, open or folded"""
    rod(g,(x,y,z),(x,y,z+h+.25),.028,'blackmetal',5 if fine else 3); n=12 if fine else 8
    if shut: lathe(g,[(.05,h-1.5),(.20,h-1.35),(.13,h-.4),(.0,h+.2)],8 if fine else 5,I[mat],c=(x,y,z),cap=False); return
    lathe(g,[(r,h-.42),(r*.55,h-.10),(.0,h+.16)],n,I[mat],c=(x,y,z),cap=False); lathe(g,[(.0,h+.12),(r*.55,h-.14),(r,h-.46),(r,h-.42)],n,I[mat],c=(x,y,z),cap=False); fine and [rod(g,(x,y,z+h-.55),(x+r*.9*np.cos(t),y+r*.9*np.sin(t),z+h-.40),.012,'blackmetal',3) for t in np.linspace(0,2*np.pi,7)[:-1]]
def table(g,x,y,z,a,fine,wood='deckwood'):
    """small table and two chairs"""
    W=T((x,y,z),rz=a); bx(g,(0,0,.72),(.7,.7,.04),wood,W); rod(g,(x,y,z),(x,y,z+.72),.035,'blackmetal',4)
    for s in(-1,1):
        bx(g,(s*.72,0,.44),(.42,.42,.05),wood,W); bx(g,(s*.92,0,.70),(.04,.42,.46),wood,W)
        if fine: [rod(g,put_(W,(s*(.72+i*.18),j*.18,0)),put_(W,(s*(.72+i*.18),j*.18,.44)),.014,'blackmetal',3) for i in(-1,1) for j in(-1,1)]
def machines(g,at,z,fine):
    """outdoor units of air conditioners on a roof: [x, y, turn]"""
    for x,y,a in at:
        W=T((x,y,z),rz=np.radians(a)); bx(g,(0,0,.52),(.95,.38,.90),'ivorypaint',W); bx(g,(0,0,.05),(1.0,.44,.08),'postgrey',W); fine and sheet(g,W,[(.30*np.cos(t)-.10,.52+.30*np.sin(t)) for t in np.linspace(0,2*np.pi,11)[:-1]],'postdark',-.20)
# ---------------------------------------------------------------- the storehouses
def cloth(g,W,x0,x1,z0,z1,fine):
    """white cloth on a wall with the outline of three gables and the name of the house"""
    bx(g,((x0+x1)/2,-.04,(z0+z1)/2),(x1-x0,.05,z1-z0),'discream',W); w,h,c=x1-x0,z1-z0,(x0+x1)/2
    if not fine: return
    X=np.linspace(-.30,.30,7)*w; Z=[0,.10,0,.10,0,.10,0]; P=[(c+X[0],z0+h*.44)]+[(c+x,z0+h*(.50+b)) for x,b in zip(X,Z)]+[(c+X[-1],z0+h*.44)]
    for p,q in zip(P[:-1],P[1:]): p,q=A_(p),A_(q); u=(q-p)/np.linalg.norm(q-p); k=A_([-u[1],u[0]])*.022; sheet(g,W,[p-k,q-k,q+k,p+k],'signblack',-.072)
    flat(g,W,'대림창고',c,z0+h*.34,.34,'signblack',y=-.072,t=.12,pitch=1.5)
    for i,m in enumerate(('signred','signorange','signyellow','signgreen','signnavy')): sheet(g,W,rect(c+(i-2.5)*.10,c+(i-1.5)*.10,z0+h*.72,z1-.04),m,-.072); sheet(g,W,rect(c+(i-2.5)*.10,c+(i-1.5)*.10,z0+.04,z0+h*.22),m,-.072)
def picture(g,W,x0,x1,z0,z1,k,fine):
    """tall picture behind glass in a thin steel frame: a few large shapes"""
    w,h=x1-x0,z1-z0; X=lambda *P:[(x0+w*a,z0+h*b) for a,b in P]; c=lambda a,b,r,n=18:[(x0+w*a+r*np.cos(t),z0+h*b+r*np.sin(t)) for t in np.linspace(0,2*np.pi,n+1)[:-1]]
    S_=(('blushpaint',[('discream',c(.5,.60,w*.30)),('lilacwood',X((0,0),(1,0),(1,.16),(0,.24))),('maroon',X((.42,.16),(.60,.16),(.56,.46),(.46,.46)))]),
        ('slateviolet',[('lilacwood',c(.5,.68,w*.26)),('discream',X((.12,.06),(.34,.06),(.60,.40),(.46,.46))),('navy',X((.62,.06),(.90,.06),(.70,.50)))]),
        ('inkmetal',[('sheetgrey',X((0,.62),(1,.72),(1,1),(0,1)))]+[('discream',X((a,.04),(a+.09,.04),(a+.15,.20),(a+.08,.20))) for a in(.04,.24,.44,.64)]+[('postdark',X((.40,.16),(.47,.16),(.46,.52),(.41,.52))),('discream',X((.56,.16),(.64,.16),(.62,.52),(.57,.52)))]))[k%3]
    sheet(g,W,rect(x0,x1,z0,z1),S_[0],.05); [sheet(g,W,P,m,.05-.008*(i+1)) for i,(m,P) in enumerate(S_[1]) if fine or i==0]
    for x in(x0,x1): bx(g,(x,.02,(z0+z1)/2),(.07,.10,h),'sheetgrey',W)
    for z in(z0,z1): bx(g,((x0+x1)/2,.02,z),(w,.10,.07),'sheetgrey',W)
def hangsign(g,W,x,z,w,h,text,fine,ground='ivorypaint',ink='signblack',foot='signnavy',off=.25):
    """name board that stands out from a wall and is read from both sides along the street"""
    o=-W[:3,1]; c=put_(W,(x,-(off+w/2),z))
    for n in(W[:3,0],-W[:3,0]):
        V=frame(c,np.cross(-n,UP),-n,UP); bx(g,(0,-.07,0),(w,.14,h),ground,V); bx(g,(0,-.145,-h/2+.16),(w,.012,.32),foot,V); fine and flat(g,V,text,0,.14,min(w*.78,(h-.5)/len(text)/1.06),ink,y=-.155,t=.14,pitch=1.06,up=True)
    [beam(g,put_(W,(x,0,z+s*h*.36)),put_(W,(x,-off-.1,z+s*h*.36)),.06,.06,'postdark') for s in(-1,1)]
def warehouserow(name='대림창고'):
    """row of brick storehouses on the east side of a road, seen from north to south: a low corner house with a terrace on its roof, a house of two storeys under a concrete eave, an office under a glazed steel frame, a hall with tall wooden doors, two halls joined into one shop, and a house clad in dark ribbed metal"""
    out=[]; P=lambda u,v:(u+20.,8.-v); w0=-44.5
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); west=lambda a,b:wall_(P(w0,a),P(w0,b)); con='boardcast'
        # corner house
        W=west(-35.,-21.); h=4.8; face(g,W,rect(0,6.6,-.2,h),'agedplaster'); face(g,W,rect(6.6,10.8,-.2,h),'brickred',[rect(7.2,10.2,.02,3.9)],1.5,'boardcast'); face(g,W,rect(10.8,14.,-.2,h),'paintbrick')
        cloth(g,W,1.7,6.3,.55,4.45,fine); hazard(g,W,6.6,7.2,0,h); hazard(g,W,10.2,10.8,0,h,lean=-1.); bx(g,(8.7,-.02,4.15),(3.,.06,.5),'brownsteel',W)
        pane(g,W,7.2,10.2,0,3.9,'sootbrick',y=1.5); sash(g,W,7.35,10.05,.05,3.1,4,3,fine,y=1.45); bx(g,(12.2,-.02,1.28),(2.5,.10,2.62),'paintbrick',W); [bx(g,(12.2+s*.6,-.06,1.27),(1.18,.07,2.5),'dooryellow',W) for s in(-1,1)]; fine and bx(g,(12.3,-.12,1.2),(.06,.06,.36),'postdark',W)
        pipes(g,W,[(10.95,-.12,h-.1),(10.95,-.12,0)],.06,fine=fine)
        N_=wall_(P(-30.5,-35.),P(w0,-35.)); face(g,N_,rect(0,14,-.2,h),'agedplaster',[rect(1.2,4.4,.7,3.),rect(5.4,6.6,.02,2.5),rect(8.,12.4,.02,3.1)],.3); sash(g,N_,1.2,4.4,.7,3.,4,3,fine); bx(g,(6.,.14,1.25),(1.2,.06,2.5),'postdark',N_); sash(g,N_,8.,12.4,.02,3.1,4,2,fine,mat='coatedglass'); bx(g,(10.2,-.45,3.35),(4.8,.9,.12),'postdark',N_)
        side(g,P(-30.5,-21.),P(-30.5,-35.),-.2,h,'brickred'); q=[P(w0,-21.),P(-30.5,-21.),P(-30.5,-35.),P(w0,-35.)]; lid(g,q,h+.32,'fairface')
        for a,b,L in((W,0,14.),(N_,0,14.)): bx(g,(L/2+(-.2 if a is N_ else -.2),-.10,h+.17),(L+.4,.62,.46),con,a); fine and bx(g,(L/2,-.16,h-.13),(L,.34,.14),'sootbrick',a)
        z=h+.40; E=[P(w0+.05,-21.4),P(w0+.05,-34.9),P(-30.6,-34.9),P(-30.6,-21.4)]; railing(g,[(*p,z) for p in E],1.25,'blackmetal',2.,(.12,),.024,fine,.15)
        for u,v,s in((-41.5,-33.,1),(-38.,-33.2,1),(-34.5,-33.,1),(-42.6,-28.,1),(-38.6,-28.6,0),(-34.4,-28.4,0)): p=P(u,v); shade(g,*p,h+.32,fine,1.6,'postgreen' if s else 'discream',s); table(g,p[0]+.7,p[1]-.2,h+.32,u,fine)
        for a,b in((-43.5,-24.8),(-39.,-24.8),(-34.6,-24.8)): p=P(a,b); rod(g,(*p,z),(*p,z+3.2),.06,'blackmetal',5 if fine else 4)   # steel frame against the next house
        p,q_,a,b=(*P(-43.5,-24.8),z+3.2),(*P(-34.6,-24.8),z+3.2),(*P(-34.6,-21.1),z+3.9),(*P(-43.5,-21.1),z+3.9); [rod(g,m,n,.05,'blackmetal',4) for m,n in((p,q_),(q_,a),(b,p),(b,a))]; twin(g,[p,q_,a,b],'postgreen'); [rod(g,A_(p)+(A_(q_)-A_(p))*t,A_(b)+(A_(a)-A_(b))*t,.03,'blackmetal',4) for t in(.25,.5,.75)]
        # house of two storeys
        W=west(-21.,-5.); L=16.; face(g,W,rect(0,L,-.2,4.95),'brickred',[rect(.9,1.9,2.2,3.4),rect(2.4,3.4,.02,2.25),rect(5.4,7.4,2.35,3.25),rect(9.,14.,.02,4.3)]); X=(2.3,5.7,10.3,13.7); face(g,W,rect(0,L,5.4,10.1),'brickred',[rect(x-1.3,x+1.3,6.3,8.5) for x in X])
        for x0,x1,z0,z1,m in((3.7,5.1,.1,3.1,'rosebrick'),(4.6,8.1,3.5,4.9,'oldbrick'),(14.1,16.,-.1,4.9,'boardcast'),(0,.9,.0,1.5,'oldbrick')): bx(g,((x0+x1)/2,.0,(z0+z1)/2),(x1-x0,.03,z1-z0),m,W)
        sash(g,W,.9,1.9,2.2,3.4,2,3,fine); bx(g,(2.9,.12,1.13),(1.,.06,2.2),'sheetgrey',W); sash(g,W,5.4,7.4,2.35,3.25,5,2,fine); sash(g,W,9.,14.,.02,3.35,8,4,fine,mat='coatedglass',bar='brownsteel'); bx(g,(11.5,.06,3.85),(5.,.34,.9),'sheetgrey',W); hazard(g,W,8.25,8.9,0,4.9); hazard(g,W,14.05,14.5,0,4.3,lean=-1.)
        bx(g,(15.1,-.03,1.1),(.95,.05,2.15),'ivorypaint',W); [sash(g,W,x-1.3,x+1.3,6.3,8.5,5,4,fine) for x in X]; [bx(g,(x,-.02,8.62),(2.9,.10,.22),con,W) for x in X]
        bx(g,(L/2,-.12,5.17),(L+.1,.66,.48),con,W); [bx(g,(x,-.05,7.5),(.42,.16,4.9),con,W) for x in(.22,8.,15.78)]; bx(g,(L/2,-.03,9.7),(L,.12,.8),con,W)
        q=[P(w0,-5.),P(-31.5,-5.),P(-31.5,-21.),P(w0,-21.)]; N_=wall_(P(-31.5,-21.),P(w0,-21.)); face(g,N_,rect(0,13,-.2,10.1),'brickred',[rect(2.,4.4,6.2,8.5),rect(6.4,7.5,5.15,7.6),rect(9.,11.4,6.2,8.5)]); [sash(g,N_,a,b,6.2,8.5,4,4,fine) for a,b in((2.,4.4),(9.,11.4))]; bx(g,(6.95,.1,6.4),(1.1,.06,2.4),'postdark',N_); bx(g,(6.5,-.03,9.7),(13.,.12,.8),con,N_)
        S_=wall_(P(w0,-5.),P(-31.5,-5.)); face(g,S_,rect(0,13,-.2,10.1),'brickred',[rect(8.2,10.4,7.9,9.2)] if fine else ()); fine and sash(g,S_,8.2,10.4,7.9,9.2,4,2,fine); side(g,P(-31.5,-5.),P(-31.5,-21.),-.2,10.1,'brickred')
        c=P(-38.3,-13.); bx(g,(*c,10.24),(14.2,17.2,.30),con); bx(g,(*c,10.42),(12.8,15.8,.10),'fairface'); bx(g,(*P(-35.3,-18.4),11.9),(4.6,5.,3.),'agedplaster'); bx(g,(*P(-35.3,-18.4),13.45),(4.9,5.3,.12),'sheetgrey')
        machines(g,[(*P(u,v),90) for u,v in((-43.2,-19.),(-43.2,-17.6),(-43.2,-16.2),(-33.,-9.),(-33.,-7.6))],10.45,fine); fine and [rod(g,(*P(-42.,v),10.55),(*P(-33.5,v),10.55),.05,'sheetgrey',4) for v in(-12.,-11.6)]
        pipes(g,W,[(.10,-.72,10.1),(.10,-.72,9.6),(.10,-.16,8.9),(.10,-.16,5.7),(.10,-.55,5.3),(.10,-.55,4.8),(.10,-.16,4.3),(.10,-.16,0)],.075,fine=fine); pipes(g,W,[(8.05,-.70,10.1),(8.05,-.70,9.7),(8.05,-.20,9.1),(8.05,-.20,5.6),(8.05,-.52,5.2),(8.05,-.52,4.8),(8.05,-.16,4.4),(8.05,-.16,0)],.06,fine=fine); pipes(g,W,[(15.9,-.72,10.1),(15.9,-.2,9.3),(15.9,-.2,0)],.06,fine=fine)
        hangsign(g,W,15.25,6.2,.92,3.1,name,fine); fine and [lathe(g,[(.05,.16),(.20,.0),(.17,-.02)],9,I['blackmetal'],c=put_(W,(x,-.55,3.95)),cap=False) or rod(g,put_(W,(x,0,4.2)),put_(W,(x,-.55,4.1)),.015,'blackmetal',4) for x in(1.4,4.4,7.9)]
        # office and the glazed frame over it
        W=west(-5.,1.5); face(g,W,rect(0,6.5,-.2,7.3),'brickred',[rect(.7,5.8,.02,2.55),rect(1.6,4.7,4.3,5.7)],.3); sash(g,W,.7,5.8,.02,2.55,6,3,fine,mat='coatedglass',y=.24); sash(g,W,1.6,4.7,4.3,5.7,6,3,fine); bx(g,(3.25,-.20,2.95),(5.9,.42,.62),'ivorypaint',W); fine and flat(g,W,'사무실',3.25,2.98,.42,'signblack',y=-.42,t=.14,pitch=1.75)
        bx(g,(3.25,-.04,6.1),(6.5,.14,.34),con,W); bx(g,(3.25,-.05,7.25),(6.6,.24,.16),con,W); side(g,P(w0,1.5),P(-31.5,1.5),-.2,7.3,'brickred'); side(g,P(-31.5,1.5),P(-31.5,-5.),-.2,7.3,'brickred'); lid(g,[P(w0,1.5),P(-31.5,1.5),P(-31.5,-5.),P(w0,-5.)],7.,'deckwood')
        F=lambda u,v,z:(*P(u,v),z); U_=np.linspace(w0+.2,-33.,5 if fine else 3); ve=(-4.6,1.2); vm=-1.7
        for i,u in enumerate(U_):
            [rod(g,F(u,v,7.),F(u,v,9.3),.05,'brownsteel',5 if fine else 4) for v in ve]; [rod(g,F(u,v,9.3),F(u,vm,10.9),.05,'brownsteel',5 if fine else 4) for v in ve]; fine and rod(g,F(u,ve[0],9.3),F(u,ve[1],9.3),.035,'brownsteel',4)
        for v,z in((*[(v,9.3) for v in ve],(vm,10.9),((ve[0]+vm)/2,10.1),((ve[1]+vm)/2,10.1))): rod(g,F(U_[0],v,z),F(U_[-1],v,z),.045,'brownsteel',4)
        for v in ve: n=8 if fine else 3; X=np.linspace(U_[0],U_[-1],n+1); [twin(g,[F(a+.04,v,9.34),F(b-.04,v,9.34),F(b-.04,vm,10.94),F(a+.04,vm,10.94)],'whiteglass',.4+.05*(i%3)) for i,(a,b) in enumerate(zip(X[:-1],X[1:]))]
        shrubs(S,[(*P(u,v),7.,.45,.9) for u,v in((-43.6,-4.),(-43.6,-2.8),(-43.6,-1.2),(-43.5,.4))],fine); [table(g,*P(u,-1.6),7.,.2*u,fine) for u in(-41.,-38.,-35.5)]
        # hall with the tall doors
        W=west(1.5,11.8); L=10.3; e,rz=5.4,2.2; face(g,W,[(0,-.2),(L,-.2),(L,e),(L/2,e+rz),(0,e)],'brickred',[rect(3.,7.7,.02,4.25),rect(4.35,6.05,6.0,6.65)],.45,'boardcast'); sash(g,W,4.35,6.05,6.,6.65,4,2,fine)
        hazard(g,W,2.5,3.,0,4.25); hazard(g,W,7.7,8.2,0,4.25,lean=-1.); hazard(g,W,2.5,8.2,4.25,4.72,w=.42,lean=.08); bx(g,(5.35,-.10,4.78),(6.2,.30,.12),'sootmetal',W)
        pane(g,W,3.,7.7,0,4.25,'sootbrick',y=2.2); twin(g,put_(W,[(3.,.45,.03),(7.7,.45,.03),(7.7,2.2,.03),(3.,2.2,.03)]),'fairface')
        n=6 if fine else 1; [bx(g,(5.55+2.1*(i+.5)/n,.30,2.1),(2.1/n*.97,.08,4.1),'doorpine',W,.3+.1*(i%4)) for i in range(n)]; [bx(g,(6.6,.24,z),(2.1,.05,.16),'doorpine',W) for z in(.5,2.1,3.7)]; bx(g,(3.95,.36,2.1),(.9,.07,4.1),'agedwood',W); sash(g,W,3.,3.5,.02,4.1,1,5,fine,mat='coatedglass',y=.38)
        solid(g,W,'3',1.35,1.75,.80,'ivorypaint',deep=.06,t=.16); pipes(g,W,[(.12,-.14,e+.1),(.12,-.14,0)],.075,fine=fine); pipes(g,W,[(L-.12,-.14,e+.1),(L-.12,-.14,0)],.075,fine=fine); bx(g,(8.75,-.06,2.9),(.34,.12,.5),'sootmetal',W)
        a,b,c,d=P(w0,1.5),P(w0,11.8),P(-10.,11.8),P(-10.,1.5); slopes(g,a,b,c,d,e+.1,rz,12); side(g,d,a,-.2,e+.1,'brickred'); side(g,b,c,-.2,e+.1,'brickred'); face(g,wall_(c,d),[(0,-.2),(L,-.2),(L,e),(L/2,e+rz),(0,e)],'brickred')
        a,b,c,d=P(-10.,2.5),P(-10.,10.8),P(-5.4,10.8),P(-5.4,2.5); lid(g,[a,b,c,d],4.6,'fairface'); [side(g,p,q_,-.2,4.7,'brickred') for p,q_ in((b,c),(c,d),(d,a))]; [bx(g,(*P(u,v),5.5+2.),(.5,.5,1.1),'sheetgrey') for u,v in((-26.,4.),(-16.,9.4))]
        # two halls joined into one shop
        W=west(12.,34.); e,rz=4.9,2.15; M_='rosebrick'; face(g,W,[(0,-.2),(22,-.2),(22,e),(16.5,e+rz),(11,e),(5.5,e+rz),(0,e)],M_,[rect(.6,3.9,.12,4.),rect(4.5,7.5,.06,2.55),rect(8.,10.7,.12,4.),rect(11.7,16.,.02,4.),rect(17.1,21.3,.12,4.)],.5)
        picture(g,W,.6,3.9,.12,4.,0,fine); picture(g,W,8.,10.7,.12,4.,1,fine); picture(g,W,17.1,21.3,.12,4.,2,fine); sash(g,W,4.5,7.5,.06,2.55,3,1,fine,mat='coatedglass',bar='postdark',y=.35); bx(g,(6.,-.03,2.68),(3.1,.12,.30),'sheetgrey',W)
        quad(g,put_(W,[(11.7,.34,.02),(16.,.34,.02),(16.,.34,4.),(11.7,.34,4.)]),'coatedglass',[(.05,.05),(.95,.05),(.95,.95),(.05,.95)]); [bx(g,(x,.30,2.),(.09,.12,4.),'satinsteel',W) for x in(11.75,12.5,14.,15.2,15.95)]; [bx(g,(13.85,.30,z),(4.3,.12,.09),'satinsteel',W) for z in(.06,2.74,3.95)]; fine and [bx(g,(x,.22,1.3),(.03,.05,.9),'satinsteel',W) for x in(13.85,14.15)]
        bx(g,(11.,-.03,4.06),(21.9,.10,.12),'sootmetal',W); fine and [solid(g,W,name,x,5.35,.50,'ivorypaint',deep=.05,t=.15,pitch=1.22) for x in(5.5,16.5)]; fine and bx(g,(11.35,-.05,.35),(.5,.06,.5),'ivorypaint',W)
        for v in(12.,23.):
            a,b,c,d=P(w0,v),P(w0,v+11.),P(1.6,v+11.),P(1.6,v); slopes(g,a,b,c,d,e+.1,rz,12,over=(.45,.0)); bx(g,(*P(-13.2,v+5.5),e+rz+.5),(3.2,2.4,.9),'sheetgrey'); bx(g,(*P(-13.2,v+5.5),e+rz+1.),(3.6,2.8,.12),'sootmetal')
            R=wall_(c,d); face(g,R,[(0,-.2),(11,-.2),(11,e),(5.5,e+rz),(0,e)],M_,[rect(3.4,7.6,.02,3.6)],.3); bx(g,(5.5,.2,1.8),(4.2,.08,3.6),'postdark',R)
        side(g,P(1.6,12.),P(w0,12.),-.2,e+.1,M_); side(g,P(w0,34.),P(1.6,34.),-.2,e+.1,M_)
        # dark house beyond
        W=west(35.,52.); q=[P(w0+1.3,52.),P(-30.5,52.),P(-30.5,35.),P(w0+1.3,35.)]; h=11.; [ribs(g,p,q_,-.2 if i!=3 else 3.4,h,1) for i,(p,q_) in enumerate(zip(q,np.roll(q,-1,0)))]; W=wall_(q[3],q[0]); sash(g,W,.3,16.7,0,3.4,7,1,fine,mat='coatedglass',y=.1); bx(g,(8.5,-.02,3.6),(17.,.16,.4),'sootmetal',W); [pane(g,W,x,x+4.4,6.3,7.4,'bayglass',y=-.03,cell=(1.1,1.1)) for x in(1.6,6.4,11.2)]; N_=wall_(q[2],q[3]); pane(g,N_,1.4,10.,7.2,8.1,'bayglass',y=-.03,cell=(1.4,.9))
        lid(g,q,h-.3,'roof_grey'); parapet(g,q,h-.3,.7,'sootmetal'); c=P(-38.6,43.5); bx(g,(*c,h+.1),(5.2,12.,.7),'deckwood'); r=np.random.default_rng(4); shrubs(S,[(c[0]+x,c[1]+y,h+.3,.8,1.1) for x,y in r.uniform((-2.,-5.4),(2.,5.4),(16 if fine else 9,2))],fine)
        # yard, court and sheds behind the front houses
        a,b,c,d=P(-31.5,-13.4),P(-31.5,-5.6),P(-10.4,-5.6),P(-10.4,-13.4); slopes(g,a,b,c,d,5.1,1.9,12,over=(.0,.3)); [side(g,p,q_,-.2,5.2,'brickred') for p,q_ in((b,c),(d,a))]; face(g,wall_(c,d),[(0,-.2),(7.8,-.2),(7.8,5.1),(3.9,7.),(0,5.1)],'brickred')
        q=[P(-31.5,-5.6),P(-31.5,1.4),P(-10.4,1.4),P(-10.4,-5.6)]; lid(g,ccw(q),4.4,'sheetgrey'); [side(g,p,q_,-.2,4.5,'brickred') for p,q_ in((P(-10.4,1.4),P(-10.4,-5.6)),)]
        q=[P(-31.5,-22.),P(-31.5,-13.4),P(-10.4,-13.4),P(-10.4,-22.)]; [side(g,p,q_,-.2,4.6,'brickred') for p,q_ in((q[2],q[3]),(q[3],q[0]))]; X=np.linspace(-31.2,-16.,6)
        for u0,u1 in zip(X[:-1],X[1:]): [twin(g,[(*P(u0+.1,v),z0),(*P(u0+.1,w),z1),(*P(u1-.1,w),z1),(*P(u1-.1,v),z0)],'whiteglass') for v,w,z0,z1 in((-21.8,-17.8,4.7,5.3),(-17.6,-13.6,5.3,4.9))]
        [rod(g,(*P(u,-21.9),4.65),(*P(u,-13.5),4.9),.06,'brownsteel',4) for u in X]; [rod(g,(*P(-31.2,v),z),(*P(-16.,v),z),.06,'brownsteel',4) for v,z in((-21.9,4.65),(-17.7,5.25),(-13.5,4.85))]; out.append(S)
    return out[0],out[1],[pt('daerim',*P(w0-.2,6.6),8.4)]
# ---------------------------------------------------------------- brick box with arched windows
def archbox(w=24.,d=24.,h=7.6,arches=(4.4,7.9,11.4)):
    """plain brick house of two storeys: three arched shop windows, above each a wide window in a white frame"""
    out=[]; X,Y=w/2,d/2
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); m='plumbrick'; F=wall_((-X,-Y),(X,-Y)); n=12 if fine else 6
        arc=lambda c,o=0.,z0=.12:[(c-1.28-o,z0),(c+1.28+o,z0)]+[(c+(1.28+o)*np.cos(t),1.95+(.38+o)*np.sin(t)) for t in np.linspace(0,np.pi,n+1)]
        W_=wall_((-X,Y),(-X,-Y)); doors=[rect(17.,19.4,.02,2.6)]; face(g,F,rect(0,w,-.2,h),m,[arc(c) for c in arches]+[rect(c-1.14,c+1.14,4.28,5.25) for c in arches]+doors,.38)
        face(g,W_,rect(0,d,-.2,h),m,[rect(c-1.3,c+1.3,.12,2.6) for c in(5.,9.,19.)]+[rect(c-1.14,c+1.14,4.28,5.25) for c in(5.,9.,13.,17.)],.38)
        for V,C,A in((F,arches,1),(W_,(5.,9.,13.,17.),0)):
            for c in C: sash(g,V,c-1.14,c+1.14,4.28,5.25,1,1,fine,mat='coatedglass',bar='ivorypaint',y=.06,edge=.10)
        for i,c in enumerate(arches):
            quad(g,put_(F,[(c-1.3,.36,.1),(c+1.3,.36,.1),(c+1.3,.36,2.4),(c-1.3,.36,2.4)]),'coatedglass',[(.05,.05),(.95,.05),(.95,.95),(.05,.95)]); bx(g,(c,.30,.16),(2.56,.08,.08),'postdark',F); O,K=arc(c,.24,1.95)[2:],arc(c,.0,1.95)[2:]; sheet(g,F,O+K[::-1],'burntbrick',-.014)
            if i==0: pane(g,F,c-.72,c+.85,.35,1.95,'azurecloth',y=.34); sheet(g,F,[(c-.72,1.35),(c-.1,1.95),(c-.72,1.95)],'navy',.33)
        [sash(g,W_,c-1.3,c+1.3,.12,2.6,2,1,fine,mat='coatedglass',y=.3) for c in(5.,9.,19.)]; bx(g,(18.2,.24,1.3),(2.4,.08,2.6),'postdark',F)
        side(g,(X,-Y),(X,Y),-.2,h,m); side(g,(X,Y),(-X,Y),-.2,h,m); q=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)]; lid(g,q,h-.6,'roof_grey'); [beam(g,(*a,h+.03),(*b,h+.03),.34,.10,'sootbrick') for a,b in zip(q,np.roll(A_(q),-1,0))]; [quad(g,[(*(A_(b)*.985),h-.6),(*(A_(a)*.985),h-.6),(*(A_(a)*.985),h),(*(A_(b)*.985),h)],m) for a,b in zip(q,np.roll(A_(q),-1,0))]
        bx(g,(1.5,2.,h+.4),(7.,4.6,2.),'agedplaster'); [bx(g,(1.5,y,h+1.45),(7.1,.14,.10),'deckwood') for y in np.linspace(-.1,4.1,9 if fine else 4)]; machines(g,[(-7.,7.,20),(-5.,8.4,80),(6.,8.,0),(8.,-2.,90),(8.,-3.6,90),(-8.,-4.,0),(-2.,-7.,0),(4.,-7.6,15)],h-.6,fine); fine and [rod(g,(-7,7,h-.3),(1,3,h-.3),.16,'satinsteel',7),rod(g,(6.,8.,h-.3),(3.,4.,h-.3),.16,'satinsteel',7)]
        out.append(S)
    return out[0],out[1],[pt('yeonmujang',-X-9.,-Y-4.,1.2)]
# ---------------------------------------------------------------- yard between two brick wings
def pillars(g,x,y0,y1,h,w=.55,d=.9,mat='rosecast'): bx(g,(x,(y0+y1)/2,h/2-.1),(w,abs(y1-y0),h+.2),mat)
def courtcomplex():
    """two long brick wings of an old chemical works with a planted yard between them: fins and balconies of painted concrete, a concrete frame across the way in from the west, parasols on the terrace of the northern wing, a shield on the head of the southern one"""
    out=[]; P=lambda u,v:(u-28.,7.-v); O_='rosecast'; B_='burntbrick'
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        # heads of the two wings towards the lane
        for v0,v1,u1,h,shield in((-12.,.6,16.,11.2,0),(13.4,26.,17.,11.6,1)):
            q=[P(11.,v1),P(u1,v1),P(u1,v0),P(11.,v0)]; W=wall_(q[3],q[0]); L=v1-v0; face(g,W,rect(0,L,-.2,h),B_,[rect(L*.55,L*.93,.5,2.9)] if not shield else [],.3); [side(g,a,b,-.2,h,B_) for a,b in((q[0],q[1]),(q[1],q[2]),(q[2],q[3]))]; lid(g,q,h-.5,'fairface'); [beam(g,(*a,h+.04),(*b,h+.04),.36,.12,'sootbrick') for a,b in zip(q,np.roll(A_(q),-1,0))]
            if shield:
                c=L*.34; z=8.7; K=[(c-.95,z+1.05),(c-.95,z-.35),(c,z-1.25),(c+.95,z-.35),(c+.95,z+1.05)]; [bar(g,W,a,b,.14,.14,'blackmetal') for a,b in zip(K,K[1:]+K[:1])]; bar(g,W,(c-.95,z+.62),(c+.95,z+.62),.10,.14,'blackmetal'); fine and solid(g,W,'성수연방',L*.60,3.6,.52,'ivorypaint',deep=.06,t=.14,pitch=1.3); beam(g,put_(W,(L*.52,-.05,6.9)),put_(W,(L,-.05,6.9)),.12,.20,'brownsteel')
            else:
                sash(g,W,L*.55,L*.93,.5,2.9,3,1,fine,mat='coatedglass'); n=10 if fine else 0
                [sheet(g,W,rect(1.2+.62*i,1.2+.62*i+.22,6.+.36*j,6.14+.36*j),'sootbrick',-.008) for i in range(n) for j in range(9) if (i+j)%2==0]
        # wings: [inner face, outer face, which way the yard lies, height of the back part]
        N=5; X=np.linspace(16.,41.,N+1); zf=3.55
        for s,v0,v1,vb in((1,-.6,-3.2,-12.),(-1,14.4,17.,26.)):   # s: 1 the northern wing, its yard to the south
            a,b=(P(16.5,v1),P(41.,v1)) if s>0 else (P(47.,v1),P(16.5,v1)); W=wall_(a,b); L=float(np.hypot(*(A_(b)-A_(a)))); m=int(L/4.9); x=lambda i:L*i/m
            face(g,W,rect(0,L,-.2,zf),'agedplaster',[rect(x(i)+.5,x(i+1)-.5,.02,2.8) for i in range(m)],.2); [sash(g,W,x(i)+.5,x(i+1)-.5,.02,2.8,4,1,fine,mat='coatedglass') for i in range(m)]
            face(g,W,rect(0,L,zf,7.),'agedplaster' if s>0 else B_,[rect(x(i)+.5,x(i+1)-.5,zf+.1,zf+2.6) for i in range(m)],.2); [sash(g,W,x(i)+.5,x(i+1)-.5,zf+.1,zf+2.6,4,1,fine,mat='coatedglass',bar='brownsteel') for i in range(m)]
            dv=abs(v1-v0); bx(g,(L/2,-dv/2,zf-.16),(L,dv+.1,.34),O_,W); bx(g,(L/2,-dv-.02,zf-.05),(L,.18,.42),O_,W); foot=[put_(W,(e,-dv-.02,zf+.15)) for e in(0,L)]; railing(g,foot,1.05,'ivorypaint',2.45,(.10,),.022,fine,.14)
            for i in range(m+1): bx(g,(min(max(x(i),.3),L-.3),-dv/2-.1,(5.3 if s<0 else 3.45)-.1),(.5,dv+.5,10.8 if s<0 else 7.1),O_,W)
            if s>0:   # terrace with parasols in front of a glazed top storey under a metal roof
                bx(g,(L/2,-dv/2+.1,6.95),(L,dv+.5,.30),O_,W); foot=[put_(W,(e,-dv-.1,7.1)) for e in(0,L)]; railing(g,foot,1.1,'ivorypaint',2.45,(.10,),.022,fine,.14); lid(g,[P(16.5,0.),P(41.,0.),P(41.,-12.),P(16.5,-12.)],7.08,'deckwood')
                [shade(g,*P(18.4+3.05*i,-1.9),7.1,fine,1.42,'discream') for i in range(8)]; [table(g,*P(18.9+3.05*i,-2.6),7.1,.3*i,fine) for i in range(8)]
                V=wall_(P(16.5,-4.2),P(41.,-4.2)); sash(g,V,0,24.5,7.1,9.7,10,1,fine,mat='coatedglass',y=0.); slopes(g,P(16.5,-11.8),P(16.5,-3.9),P(41.,-3.9),P(41.,-11.8),9.8,1.5,12,over=(.1,.3)); ribs(g,P(41.,-4.2),P(41.,-12.),7.1,9.8,1); ribs(g,P(41.,-12.),P(16.5,-12.),7.1,9.8,1); side(g,P(41.,-3.2),P(41.,-12.),-.2,7.1,B_); side(g,P(41.,-12.),P(16.,-12.),-.2,7.1,B_)
            else:
                face(g,W,rect(0,L,7.,10.6),B_,[rect(x(i)+1.9,x(i)+2.9,8.4,9.3) for i in range(0,m,2)],.15); [side(g,p,q_,-.2,10.6,B_) for p,q_ in((P(17.,26.),P(47.,26.)),(P(47.,26.),P(47.,17.)))]; lid(g,[P(17.,26.),P(47.,26.),P(47.,17.),P(17.,17.)],10.2,'deckwood')
                [bx(g,(*P((17.+47.)/2,v),10.62),(30.,.3,.12),'sootbrick') for v in(17.1,25.9)]; slopes(g,P(27.,17.6),P(27.,25.4),P(46.6,25.4),P(46.6,17.6),11.9,1.7,'milkroof',over=(.2,.3)); [side(g,p,q_,10.2,11.9,'ivorypaint') for p,q_ in((P(27.,25.4),P(46.6,25.4)),(P(46.6,17.6),P(27.,17.6)),(P(27.,17.6),P(27.,25.4)))]; shade(g,*P(14.6,17.6),11.1,fine,1.9,'honeypanel'); shrubs(S,[(*P(u,v),10.2,.6,.9) for u,v in((18.4,18.4),(20.,18.2),(22.,18.4),(24.,18.2),(25.6,20.),(25.6,22.),(25.4,24.))],fine)
        # frame across the way in
        for u in(12.4,16.2):
            for v in(.9,6.9,13.1): bx(g,(*P(u,v),1.7),(.7,.55,3.8),O_)
            a,b=P(u,.4),P(u,13.6); beam(g,(*a,3.75),(*b,3.75),.5,.62,O_)
        for v in(.9,6.9,13.1): beam(g,(*P(11.6,v),3.75),(*P(17.,v),3.75),.45,.5,O_)
        n=9 if fine else 4; [beam(g,(*P(12.4,v),3.9),(*P(16.2,v),3.9),.10,.24,'ivorypaint') for v in np.linspace(1.6,12.4,n)]; railing(g,[(*P(12.2,.6),4.06),(*P(12.2,13.4),4.06)],1.0,'ivorypaint',2.1,(.10,),.022,fine,.14); lid(g,[P(14.6,13.6),P(16.4,13.6),P(16.4,.4),P(14.6,.4)],4.07,'fairface')
        # ground of the yard: painted hexagons down the middle, gravel and beds to both sides
        lid(g,[P(8.5,13.4),P(47.,13.4),P(47.,-.6),P(8.5,-.6)],.06,'gravel'); lid(g,[P(8.5,9.),P(41.5,9.),P(41.5,5.),P(8.5,5.)],.085,'paintcream'); [lid(g,[P(8.5,v+.35),P(41.5,v+.35),P(41.5,v),P(8.5,v)],.10,'paintochre') for v in(5.,8.65)]; hexa=lambda c,r_:[(c[0]+r_*np.cos(t),c[1]+r_*np.sin(t)) for t in np.linspace(0,2*np.pi,7)[:-1]]
        for i in range(14): c=P(10.2+2.3*i,7.+(.55 if i%2 else -.55)); lid(g,hexa(c,1.02),.10,('paintslate','paintrust','paintslate')[i%3]); lid(g,hexa(c,.52),.112,('paintcream','paintcream','paintrust')[i%3])
        r=np.random.default_rng(6); bed=[(u,v) for u,v in r.uniform((18.,.8),(40.,13.),(150,2)) if not 4.4<v<9.6 and not(26.<u<29.)][:64 if fine else 40]; shrubs(S,[(*P(u,v),.05,k,k*1.25) for (u,v),k in zip(bed,r.uniform(.45,1.,len(bed)))],fine,5,('boxsprig','sprig','azaleasprig','boxsprig'))
        [table(g,*P(u,v),.08,u,fine) for u,v in((27.2,2.),(28.2,3.6),(27.4,11.2),(20.,2.),(35.,12.2),(13.4,3.4),(14.4,10.4))]; [bx(g,(*P(u,v),.42),(1.7,.5,.07),'honeypine') for u,v in((24.,3.9),(32.,10.1),(37.,3.9))]
        if fine:   # strings of small shields across the yard
            for u,z in((20.,5.6),(26.,5.9),(32.,5.7),(38.,5.8)):
                a,b=A_([*P(u,-.5),z]),A_([*P(u+2.,14.3),z]); q=[a+(b-a)*t-UP*1.1*4*t*(1-t) for t in np.linspace(0,1,15)]; [rod(g,m,n_,.010,'blackmetal',3) for m,n_ in zip(q[:-1],q[1:])]
                for i,p in enumerate(q[1:-1]): V=frame(p-UP*.02,(1,0,0),(0,1,0),UP); K=[(-.15,0),(-.15,-.24),(0,-.38),(.15,-.24),(.15,0)]; c=('discream','signred','ivorypaint','signnavy','signyellow')[i%5]; sheet(g,V,K[::-1],c,-.005); sheet(g,V@T(rz=np.pi),K[::-1],c,-.005)
        out.append(S)
    return out[0],out[1],[pt('yeonbang',*P(11.,6.9),5.4)]
# ---------------------------------------------------------------- towers of glass
def glasstower(rows):
    """office blocks behind a sheet of glass. rows: dicts of q outline, h height, glass, floor height of a storey, unit width of a pane, foot height of the closed ground storey, gap [side, place 0..1] of an upright joint, stone sides clad in panels, plant [x, y, w, d, h] on the roof, panels [x, y, w, d] of solar cells"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for b_ in rows:
            q=ccw(b_['q']); h=b_['h']; f=b_.get('floor',3.6); w=b_.get('unit',1.5); z0=b_.get('foot',4.2); m=b_.get('glass','towerglass'); N=len(q)
            for i in range(N):
                a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b); k=max(1,round(L/w)); n=max(1,round((h-z0)/f))
                if i in b_.get('stone',()): side(g,a,b,-.2,h,b_.get('clad','slatepanel'),rnd=.45); fine and [pane(g,W,L*(j+.5)/max(1,int(L/5))-.9,L*(j+.5)/max(1,int(L/5))+.9,z0+f*s+1.2,z0+f*s+2.1,'bayglass',y=-.03) for j in range(max(1,int(L/5))) for s in range(n)]; continue
                side(g,a,b,-.2,z0,'postdark',rnd=.5); pane(g,W,.6,L-.6,.3,z0-.7,'coatedglass',y=-.04,cell=(1.6,3.2)); nx=max(1,int(L/9)) if fine else 1
                for j in range(nx):   # a few tones, as the panes stand at slightly different angles
                    x0,x1=L*j/nx,L*(j+1)/nx; quad(g,put_(W,[(x0,0,z0),(x1,0,z0),(x1,0,h),(x0,0,h)]),m,[(k*j/nx,0),(k*(j+1)/nx,0),(k*(j+1)/nx,n),(k*j/nx,n)],.35+.3*((i*3+j*5)%7)/7)
                fine and [bx(g,(L/2,-.03,z0+(h-z0)*s/n),(L,.08,.10),'glassrib',W) for s in range(n+1)]; fine and L>12 and [bx(g,(L*j/max(1,int(L/4.5)),-.03,(z0+h)/2),(.07,.08,h-z0),'glassrib',W) for j in range(int(L/4.5)+1)]
            for i,t in b_.get('gap',()): a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); bx(g,(L*t,-.02,(z0+h)/2),(1.5,.10,h-z0),'postdark',wall_(a,b))
            lid(g,q,h-.9,'roof_grey'); [beam(g,(*a,h+.02),(*b,h+.02),.4,.16,'sheetgrey') for a,b in zip(q,np.roll(q,-1,0))]; [quad(g,[(*(b*.995+np.mean(q,0)*.005),h-.9),(*(a*.995+np.mean(q,0)*.005),h-.9),(*(a*.995+np.mean(q,0)*.005),h),(*(b*.995+np.mean(q,0)*.005),h)],'sheetgrey') for a,b in zip(q,np.roll(q,-1,0))]
            for x,y,W_,D_,H_ in b_.get('plant',()): bx(g,(x,y,h-.9+H_/2),(W_,D_,H_),'ivorypaint'); bx(g,(x,y,h-.85+H_),(W_+.3,D_+.3,.12),'sheetgrey')
            for x,y,W_,D_ in b_.get('panels',()):
                for j in range(max(1,int(D_/2.1))): yy=y-D_/2+2.1*(j+.5); quad(g,[(x-W_/2,yy-.85,h-.3),(x+W_/2,yy-.85,h-.3),(x+W_/2,yy+.7,h+.35),(x-W_/2,yy+.7,h+.35)],'crownglass',[(0,0),(W_/1.1,0),(W_/1.1,1),(0,1)])
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- railway on concrete frames
def stationviaduct(n=16,station=True,shops_=(),masts=3,name='성수역',mark=False):
    """railway above a road on two storeys of concrete frames with bent heads, the upper one closed with brick, windows and machines. Along x; n bays. station: a hall with two low roofs on top, otherwise open tracks between screens, under wires on portals. shops_: [first bay, last bay, side] of red metal shops set under it"""
    U,Y,Z=8.3,12.,11.2; X=n*U/2; out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); con='fairface'; r=np.random.default_rng(9)
        def bay(kind):
            m=M(); W=E_; k=np.random.default_rng(kind); low=[(.5,.02),(U-.5,.02),(U-.5,3.9),(U-1.9,4.95),(1.9,4.95),(.5,3.9)]; up=[(.5,6.),(U-.5,6.),(U-.5,8.1),(U-1.7,9.05),(1.7,9.05),(.5,8.1)]
            face(m,W,rect(0,U,-.1,Z),con,[low,up],.55); bx(m,(0,-.16,Z/2-.9),(.84,.34,Z-1.6),con,W); bx(m,(U/2,-.14,Z-.55),(U,.34,1.1),con,W); bx(m,(U/2,-.10,5.5),(U,.22,.55),con,W)
            sheet(m,W,up,'rosebrick',.34); a=(1.0,2.2) if kind%2 else (U-2.3,U-1.1); sash(m,W,*a,6.5,8.1,2,1,fine,bar='ivorypaint',y=.30); b=(U-2.3,U-1.1) if kind%2 else (1.,2.2); kind==2 or sash(m,W,*b,6.5,8.1,2,1,fine,bar='ivorypaint',y=.30)
            if fine: bx(m,((3.1,5.6,4.4)[kind],.02,6.75),(1.,.55,.8),'ivorypaint',W)
            hazard(m,W,-.42,.42,.1,1.2,y=-.34,w=.24); return m
        E_=np.eye(4)
        for k in range(3): S.lib[f'vb{k}']=('m',bay(k))
        put={k:[] for k in range(3)}
        for s in(-1,1):
            for i in range(n): x0=-X+U*i; put[int(r.integers(3))].append(T((x0,-Y,0)) if s<0 else T((x0+U,Y,0),rz=np.pi))
        for k in put: S.put(f'vb{k}',put[k])
        for s in(-1,1): bx(g,(X*s,0,2.4),(.9,.9,5.2),con)
        quad(g,[(-X,Y,4.95),(X,Y,4.95),(X,-Y,4.95),(-X,-Y,4.95)],con,rnd=.3); quad(g,[(-X,-Y,Z-.1),(X,-Y,Z-.1),(X,Y,Z-.1),(-X,Y,Z-.1)],'concrete'); quad(g,[(-X,-Y+.6,.05),(X,-Y+.6,.05),(X,Y-.6,.05),(-X,Y-.6,.05)],'greypaver')
        for i in range(n+1): [bx(g,(-X+U*i,y,2.5),(.8,.8,5.),con) for y in(-4.,4.)]; fine and bx(g,(-X+U*i,0,4.7),(.7,Y*2-.6,.6),con)
        for s in(-1,1): W=wall_((-X,-Y+.2),(X,-Y+.2)) if s<0 else wall_((X,Y-.2),(-X,Y-.2)); L=2*X; bx(g,(L/2,-.1,Z+.35),(L,.28,.9),con,W)
        if station:
            for s in(-1,1):
                W=wall_((-X,-Y+.5),(X,-Y+.5)) if s<0 else wall_((X,Y-.5),(-X,Y-.5)); L=2*X; pane(g,W,0,L,Z,13.0,'sheetgrey'); pane(g,W,0,L,13.,15.1,'coatedglass',cell=(1.4,2.1)); pane(g,W,0,L,15.1,16.4,'sheetgrey'); fine and [bx(g,(L*j/(n*3),-.05,Z+2.6),(.10,.14,5.2),'ivorypaint',W) for j in range(n*3+1)]; bx(g,(L/2,-.12,13.),(L,.26,.16),'ivorypaint',W); bx(g,(L/2,-.12,15.1),(L,.26,.16),'ivorypaint',W)
                y0,y1=(-Y+.1,-.4) if s<0 else (.4,Y-.1); ym=(y0+y1)/2; w=abs(y1-y0)/2; sl=float(np.hypot(w,1.5)); a,b,c,d=(-X,y0,16.4),(X,y0,16.4),(X,ym,17.9),(-X,ym,17.9); quad(g,[a,b,c,d],'sheetroof',[(0,0),(2*X,0),(2*X,sl),(0,sl)],15.35/16); e,f=(X,y1,16.4),(-X,y1,16.4); quad(g,[d,c,e,f],'sheetroof',[(0,sl),(2*X,sl),(2*X,0),(0,0)],15.8/16); bx(g,(0,ym,17.95),(2*X,.5,.12),'ivorypaint')
                for x in(-X,X): t=A_([(x,y0,16.4),(x,y1,16.4),(x,ym,17.9)]); g.add(t,[[0,1,2],[2,1,0]],None,I['sheetgrey'],.5); twin(g,[(x,y0,Z+2.),(x,y1,Z+2.),(x,y1,16.4),(x,y0,16.4)],'steelglass')
            bx(g,(0,0,16.5),(2*X,.9,.12),'sheetgrey')
        else:
            for t in(-6.2,-4.75,4.75,6.2): beam(g,(-X,t*.55,Z+.02),(X,t*.55,Z+.02),.09,.18,'satinsteel')
            [beam(g,(-X,t,Z-.02),(X,t,Z-.02),2.6,.10,'brownsteel') for t in(-3.0,3.0)]
            for s in(-1,1):
                y=s*(Y-.2); m=n*4 if fine else n; [bx(g,(-X+2*X*j/m,y,Z+2.1),(.09,.14,2.7),'zincsteel') for j in range(m+1)]; twin(g,[(-X,y,Z+.8),(X,y,Z+.8),(X,y,Z+2.),(-X,y,Z+2.)],'sheetgrey'); [rod(g,(-X,y,Z+z),(X,y,Z+z),.03,'zincsteel',4) for z in((2.35,2.7,3.05,3.4) if fine else (2.7,3.4))]
            for i in range(0,n+1,masts):
                x=-X+U*i; [bx(g,(x,s*(Y-.6),Z+3.9),(.22,.30,7.6),'sheetgrey') for s in(-1,1)]; [rod(g,(x,-Y+.6,z),(x,Y-.6,z),.05,'sheetgrey',4) for z in(Z+6.7,Z+7.5)]; K=np.linspace(-Y+.6,Y-.6,13 if fine else 5); fine and [rod(g,(x,a,Z+(6.7 if j%2 else 7.5)),(x,b,Z+(7.5 if j%2 else 6.7)),.03,'sheetgrey',3) for j,(a,b) in enumerate(zip(K[:-1],K[1:]))]
            [rod(g,(-X,t,Z+z),(X,t,Z+z),.02,'blackmetal',3) for t in(-3.,3.) for z in(5.4,6.5)]
        for a,b,s in shops_:
            x0,x1=-X+U*a,-X+U*b; W=wall_((x0,-Y-3.2),(x1,-Y-3.2)) if s<0 else wall_((x1,Y+3.2),(x0,Y+3.2)); L=x1-x0; bx(g,((x0+x1)/2,s*(Y+1.5),3.9),(L,3.4,2.),'gatered'); bx(g,((x0+x1)/2,s*(Y+1.3),1.45),(L-.2,2.8,2.9),'gatered'); m=int(L/3.4); [sash(g,W,L*i/m+.3,L*(i+1)/m-.3,.1,2.75,3,1,fine,mat='coatedglass',bar='postdark',y=-.06) for i in range(m)]; [twin(g,put_(W,[(L*i/m+.3,-.1,2.9),(L*(i+1)/m-.3,-.1,2.9),(L*(i+1)/m-.3,-1.3,2.5),(L*i/m+.3,-1.3,2.5)]),'tarpblue') for i in range(0,m,2)]
            fine and [bx(g,(L*i/(m*6),-.03,3.9),(.06,.06,1.9),'maroon',W) for i in range(m*6+1)]
        if station and mark: W=wall_((-X,-Y),(X,-Y)); c=2*X-9.; bx(g,(c,-.5,10.2),(6.4,.3,1.5),'signnavy',W); fine and flat(g,W,name,c+.5,10.2,.95,'signwhite',y=-.67,t=.14,pitch=1.25)
        out.append(S)
    return out[0],out[1],[pt('seongsu_stn',X-9.,-Y-1.,13.2)] if mark else []
# ---------------------------------------------------------------- corner house with a roof terrace
def cornercafe(mark='onion'):
    """single-storey corner house of dark red brick under a broad concrete ledge, turned into a cafe: a glazed corner entrance in a white frame, steel windows, tables and parasols on the roof"""
    out=[]; P=lambda u,v:(u-19.5,-363.-v); R=[(9.4,-357.5),(13.6,-351.8),(29.6,-351.4),(29.8,-360.2),(15.9,-361.2),(16.,-366.4),(26.2,-366.6),(26.6,-375.3),(9.6,-376.)]; h=3.75
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); q=[P(*p) for p in R]; N=len(q)
        for i in range(N):
            a,b=A_(q[i]),A_(q[(i+1)%N]); L=float(np.linalg.norm(b-a)); W=wall_(a,b); B_='plumbrick'
            if i==0:
                face(g,W,rect(0,L,-.2,h),B_,[rect(.9,6.2,.05,2.55)],.3,'agedplaster'); sash(g,W,.9,4.2,.05,2.55,3,1,fine,mat='coatedglass',bar='sheetgrey',y=.2); sash(g,W,4.2,6.2,.05,2.55,2,1,fine,mat='coatedglass',bar='ivorypaint',y=.2); [bx(g,(x,-.04,1.35),(.34,.12,2.7),'agedplaster',W) for x in(.72,6.38)]; bx(g,(3.55,-.04,2.68),(6.,.12,.20),'agedplaster',W); fine and solid(g,W,mark,3.5,2.86,.58,'cleanwhite',deep=.07,t=.17,pitch=.84,wide=.68)
            elif i==N-1:   # along the lane to the north
                hs=[rect(1.6,2.8,.9,2.4),rect(5.,6.3,1.1,2.5),rect(9.2,10.5,1.1,2.5),rect(13.2,14.2,.02,2.3),rect(15.6,16.9,1.1,2.5)]; face(g,W,rect(0,L,-.2,h),B_,hs,.25); [sash(g,W,x0,x1,z0,z1,3,3,fine,mat='bayglass' if z0>.5 else 'blackstone') for (x0,z0),_,(x1,z1),_ in hs]; [bx(g,((x0+x1)/2,-.03,z0-.07),(x1-x0+.3,.10,.14),'ivorypaint',W) for (x0,z0),_,(x1,z1),_ in hs if z0>.5]
            elif i==1:
                hs=[rect(1.2,2.2,.02,2.4),rect(4.,6.2,.9,2.4),rect(8.4,10.6,.9,2.4),rect(12.6,14.8,.9,2.4)]; face(g,W,rect(0,L,-.2,h),B_,hs,.25); [sash(g,W,x0,x1,z0,z1,3,3,fine) for (x0,z0),_,(x1,z1),_ in hs]
            else: side(g,a,b,-.2,h,B_)
            bx(g,(L/2,-.16,h+.14),(L+.5,.72,.34),'boardcast',W); bx(g,(L/2,-.02,h+.62),(L+.1,.26,.80),'boardcast',W); fine and bx(g,(L/2,-.10,h-.12),(L,.2,.16),'sootbrick',W)
        lid(g,q,h+.33,'fairface'); z=h+.33
        for i in(0,1,8): a,b=q[i],q[(i+1)%N]; railing(g,[(*a,h+1.02),(*b,h+1.02)],.55,'blackmetal',2.2,(),.022,fine)
        bx(g,(*P(19.8,-370.6),z+1.2),(11.,6.2,2.4),'agedplaster'); bx(g,(*P(19.8,-370.6),z+2.5),(12.,7.,.24),'boardcast'); W=wall_(P(14.3,-367.5),P(25.3,-367.5)); sash(g,W,2.,4.4,.3+z,2.1+z,3,1,fine,y=-.04); bx(g,(6.,-.04,z+1.05),(.95,.06,2.1),'brownsteel',W); machines(g,[(*P(16.5,-370.),0),(*P(22.,-371.),90)],z+2.6,fine)
        for i,(u,v) in enumerate(((18.2,-358.3),(21.4,-358.4),(12.4,-354.9),(15.6,-354.6),(20.3,-354.4),(23.8,-354.6),(27.4,-355.6),(12.,-360.4))): shade(g,*P(u,v),z,fine,1.45,'discream'); table(g,P(u,v)[0]+.5,P(u,v)[1]-.4,z,.4*i,fine)
        for u,v in((37.,-355.6),(41.5,-355.),(37.6,-352.8),(42.8,-352.4)): shade(g,*P(u,v),.05,fine,1.35,'ivorypaint'); table(g,P(u,v)[0]+.4,P(u,v)[1]-.3,.05,u,fine)
        lid(g,[P(30.2,-351.2),P(46.,-350.8),P(46.,-359.),P(30.2,-359.6)],.06,'agedpad' if 'agedpad' in I else 'gravel'); r=np.random.default_rng(3); shrubs(S,[(*P(u,v),.05,.5,.9) for u,v in r.uniform((34.5,-358.6),(45.5,-357.4),(10,2))],fine); out.append(S)
    return out[0],out[1],[pt('onion',*P(11.2,-354.4),5.6)]
# ---------------------------------------------------------------- pavilion of metal mesh
def starhouse(ring,door=0,u=.90,roof=()):
    """garden pavilion behind a front of metal mesh that draws the windows of a town house at a small scale: a ground storey in upright strips, four rows of little windows under flat arches, a row of round dormers in a curved eave, and a star on a pole over the entrance. ring: outline, door: the side with the entrance, roof: [outline, material] laid on the top"""
    out=[]; q=ccw(ring); N=len(q); z0,h,n,top=3.3,1.36,4,1.25; zt=z0+h*n; e_=1.25
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); E_=np.eye(4); ar=lambda w,z,r,k:[(w*u*np.cos(t),(z+r*np.sin(t))*h) for t in np.linspace(0,np.pi,k)]; k_=9 if fine else 5
        def window():
            m=M(); G=.29; O_=[(-G*u,.18*h),(G*u,.18*h)]+ar(G,.73,.055,k_); sheet(m,E_,rect(-u/2,u/2,0,h),'meshpanel',0.)
            sheet(m,E_,[(-.38*u,.13*h),(.38*u,.13*h)]+ar(.38,.76,.08,k_),'meshpale',-.012); sheet(m,E_,O_,'bayglass',-.024); sheet(m,E_,rect(-G*u,G*u,.18*h,.44*h),'meshpanel',-.032); fine and bx(m,(0,-.04,.75*h),(.67*u,.05,.045),'meshdark',E_)
            bx(m,(-u/2,-.03,h/2),(.05,.10,h),'meshpale',E_); bx(m,(0,-.03,0),(u,.08,.05),'satinsteel',E_); [sheet(m,E_,r_,'meshdark',-.008) for r_ in(rect(-u/2+.035,-u/2+.062,.03,h-.02),rect(u/2-.062,u/2-.035,.03,h-.02),rect(-u/2+.035,u/2-.035,h-.05,h-.025))]; return m
        def strips(k):
            m=M(); sheet(m,E_,rect(-u/2,u/2,0,z0),'coatedglass' if k else 'meshpanel',.05 if k else 0.); bx(m,(-u/2,-.03,z0/2),(.12 if k else .05,.12,z0),'meshpale' if k else 'satinsteel',E_)
            if not k: [bx(m,(x*u,-.02,z0/2),(.035,.05,z0-.3),'meshpale',E_) for x in(-.30,.30)]; fine and [sheet(m,E_,rect(x*u-.012,x*u+.012,.1,z0-.15),'meshdark',-.01) for x in(-.36,-.24,.24,.36)]
            bx(m,(0,-.03,z0-.05),(u,.11,.11),'satinsteel',E_); return m
        S.lib['sh-w']=('m',window()); S.lib['sh-p']=('m',strips(0)); S.lib['sh-g']=('m',strips(1)); wn,pn,gl=[],[],[]; c=np.mean(q,0); pr=lambda p,s:p+(c-p)/np.linalg.norm(c-p)*(e_*(1-np.cos(s)))
        for i in range(N):
            a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b); k=int(L/u); o=(L-k*u)/2
            for e in(0,1): side_=o/2 if e==0 else L-o/2; bx(g,(side_,.0,zt/2),(o+.04,.07,zt),'meshpale',W)
            for j in range(k):
                x=o+u*(j+.5); wn+=[W@T((x,0,z0+h*s)) for s in range(n)]
                if i==door and abs(x-L/2)<1.3: continue
                (gl if j%5 in(2,3) else pn).append(W@T((x,0,0)))
            if i==door: bx(g,(L/2,.9,1.7),(2.6,.1,3.3),'litwall',W); [bx(g,(L/2+s*1.32,-.1,1.75),(.14,.34,3.5),'satinsteel',W) for s in(-1,1)]; bx(g,(L/2,-.1,3.5),(2.78,.34,.18),'satinsteel',W); [bx(g,(0,0,1.65),(.06,1.1,3.2),'coatedglass',W@T((L/2+s*1.22,-.62,0),rz=s*.22)) for s in(-1,1)]; [bx(g,(L/2+s*1.27,.45,1.7),(.06,.9,3.3),'meshpale',W) for s in(-1,1)]; bx(g,(L/2,.45,3.36),(2.6,.9,.06),'meshpale',W)
            t=np.linspace(0,np.pi/2,6 if fine else 3); G=A_([[(*pr(p,s),zt+top*np.sin(s)) for p in(a,b)] for s in t]); grid(g,G,I['meshpanel'],smooth=True,rnd=.5)
            for j in range(0,k,2 if k>4 else 1):   # round dormers in the eave
                x=o+u*(j+.5); V=W@T((x,.08,zt+.16)); K=[(-.27,0),(.27,0)]+[(.27*np.cos(s),.40+.26*np.sin(s)) for s in np.linspace(0,np.pi,k_)]; sheet(g,V,K,'meshpale',-.08); sheet(g,V,[(x_*.66,.06+z_*.80) for x_,z_ in K],'bayglass',-.10); fine and [twin(g,put_(V,[(p[0],-.08,p[1]),(p2[0],-.08,p2[1]),(p2[0],.55,p2[1]),(p[0],.55,p[1])]),'meshpale') for p,p2 in zip(K[1:],K[2:]+K[:1])]
            [beam(g,(*(a+(b-a)*(o+u*j)/L),zt),(*pr(a+(b-a)*(o+u*j)/L,.8),zt+top*np.sin(.8)),.04,.04,'satinsteel') for j in range(0,k+1,1 if fine else 3)]
        for nm,l in(('sh-w',wn),('sh-p',pn),('sh-g',gl)): l and S.put(nm,l)
        inner=[p+(c-p)/np.linalg.norm(c-p)*e_ for p in q]; lid(g,inner,zt+top,'sheetgrey'); fine and [rod(g,(*a,zt+top+.05),(*b,zt+top+.05),.09,'ivorypaint',4) for a,b in zip(inner,np.roll(inner,-1,0))]
        for l,m_ in roof:
            lid(g,ccw(l),zt+top+.06,m_)
            if fine and m_=='mintglass': l=A_(l); a,b,d=l[0],l[1],l[-1]; [beam(g,(*(a+(b-a)*t_),zt+top+.1),(*(d+(l[2]-d)*t_),zt+top+.1),.07,.07,'ivorypaint') for t_ in np.linspace(0,1,8)]; [beam(g,(*(a+(d-a)*t_),zt+top+.1),(*(b+(l[2]-b)*t_),zt+top+.1),.07,.07,'ivorypaint') for t_ in np.linspace(0,1,15)]
        a,b=q[door],q[(door+1)%N]; W=wall_(a,b); L=float(np.linalg.norm(b-a)); V=W@T((L/2,1.1,zt+top)); rod(g,put_(V,(0,0,-.3)),put_(V,(0,0,.6)),.05,'ivorypaint',6); K=[((.95 if i%2==0 else .40)*np.sin(np.pi*i/5+.16),1.35+(.95 if i%2==0 else .40)*np.cos(np.pi*i/5+.16)) for i in range(10)][::-1]; sheet(g,V,K,'starpale',-.12); sheet(g,V@T(rz=np.pi),[(-x,z) for x,z in K][::-1],'starpale',-.12)
        for p,p2 in zip(K,K[1:]+K[:1]): quad(g,put_(V,[(p[0],.12,p[1]),(p2[0],.12,p2[1]),(p2[0],-.12,p2[1]),(p[0],-.12,p[1])][::-1]),'starpale')
        out.append(S)
    return out[0],out[1],[pt('dior',*(np.mean(q,0)),zt+top+2.6)]
# ---------------------------------------------------------------- streets
def lanefloor(asphalt=(),walks=(),paint=(),zebra=(),lines=(),guide=(),words=()):
    """ground of the streets: asphalt and raised walks with kerbs, painted patches [outline, material], crossings [a, b, width, paint, paint between the bars or None], lines [a, b, material, width, length of a dash or 0], tactile strips, words on the road [x, y, turn, height, width, text]"""
    S=H.Scene(); g=S.g('b')
    for q in asphalt: lid(g,q,.05,'tarmac')
    for q in walks: q=ccw(q); lid(g,q,.17,'ashpaver'); [beam(g,(*(a+(b-a)/max(np.linalg.norm(b-a),1e-6)*.05),.09),(*b,.09),.22,.19,'granite') for a,b in zip(q,np.roll(q,-1,0))]
    for q,m in paint: lid(g,q,.062,m)
    for a,b,w,m,m2 in zebra:
        a,b=A_(a),A_(b); L=float(np.linalg.norm(b-a)); x=(b-a)/L; y=A_([-x[1],x[0]])*w/2; n=max(1,int(round(L/.9))); m2 and lid(g,[a-y,b-y,b+y,a+y],.066,m2)
        for i in range(n): p,q=a+x*L*(i+.22)/n,a+x*L*(i+.78)/n; lid(g,[p-y,q-y,q+y,p+y],.072,m)
    for a,b,m,w,dash in lines:
        a,b=A_(a),A_(b); L=float(np.linalg.norm(b-a)); x=(b-a)/L; y=A_([-x[1],x[0]])*w/2; n=max(1,int(L/(dash*2))) if dash else 1
        for i in range(n): p,q=a+x*L*i/n,a+x*L*(i+(.5 if dash else 1))/n; lid(g,[p-y,q-y,q+y,p+y],.070,m)
    for a,b,w in guide: a,b=A_(a),A_(b); x=(b-a)/np.linalg.norm(b-a); y=A_([-x[1],x[0]])*w/2; lid(g,[a-y,b-y,b+y,a+y],.182,'guideblock')
    for x,y,a,h,w,t in words:   # laid flat, stretched along the way the cars go
        W=T((x,y,.075),rz=np.radians(a)); n=len(t)
        for i,c in enumerate(t):
            for s in Q.glyph(c):
                K=(A_(s)-.5)*[w*.9,h]+[(i-(n-1)/2)*w*1.1,0]
                for p,v in zip(K[:-1],K[1:]): d=(v-p)/max(float(np.linalg.norm(v-p)),1e-6)*.08; k=A_([-d[1],d[0]]); quad(g,put_(W,[(*z,0) for z in(p-d-k,v+d-k,v+d+k,p-d+k)]),'paintwhite')
    return S,None,[]
def sag(a,b,d,n): a,b=A_(a),A_(b); return [a+(b-a)*t-UP*d*4*t*(1-t) for t in np.linspace(0,1,n)]
def streetwires(lines,drops=(),h=11.):
    """concrete poles along a lane with bars, cans and the bundles of wires between them. lines: lists of [x, y, turn, kind 0 plain or 1 with transformers]; drops: [line, pole, x, y, z] where a wire goes off to a house"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=9 if fine else 4
        for l in lines:
            for i,(x,y,a,k) in enumerate(l):
                W=T((x,y,0),rz=np.radians(a)); lathe(g,[(.19,-.2),(.12,h)],9 if fine else 5,I['concrete'],c=(x,y,0),cap=True)   # the bars stand across the way of the wires
                for z in(h-.5,h-1.3): bx(g,(0,-.14,z),(2.0,.09,.11),'zincsteel',W)
                fine and [lathe(g,[(.05,0),(.07,.10),(.03,.24)],6,I['brownsteel'],c=put_(W,(e,-.14,z+.05))) for e in(-.85,-.3,.3,.85) for z in(h-.5,h-1.3)]
                if k:
                    for e in(-.5,.5): lathe(g,[(.0,0),(.27,0),(.27,.85),(.18,.95),(.0,.95)],10 if fine else 6,I['sheetgrey'],c=put_(W,(e,-.42,h-3.1)))
                    bx(g,(0,-.2,h-3.2),(1.7,.4,.10),'zincsteel',W)
                bx(g,(0,-.22,6.4),(.5,.22,.34),'postdark',W); [lathe(g,[(.20,z),(.20,z+.22)],9 if fine else 5,I['hazardpaint' if j%2 else 'signblack'],c=(x,y,0),cap=False) for j,z in enumerate(np.arange(.5,2.0,.22))]; fine and bx(g,(0,-.23,3.1),(.5,.03,.75),'signyellow',W)
            for p,q in zip(l[:-1],l[1:]):
                A,B=[T((v[0],v[1],0),rz=np.radians(v[2])) for v in(p,q)]
                for e,z,r_,d in((-.85,h-.3,.011,.45),(.3,h-.3,.011,.5),(.85,h-.3,.011,.42),(-.85,h-1.1,.011,.55),(.85,h-1.1,.011,.5),(.0,6.9,.020,.6),(-.14,6.5,.030,.75),(.12,6.25,.016,.95)):
                    if not fine and r_<.03: continue
                    K=sag(put_(A,(e,-.14,z)),put_(B,(e,-.14,z)),d,n); [rod(g,u,v,r_ if fine else r_*1.4,'blackmetal',3) for u,v in zip(K[:-1],K[1:])]
        for l,i,x,y,z in drops: p=lines[l][i]; K=sag((p[0],p[1],6.6),(x,y,z),.5,7 if fine else 4); [rod(g,u,v,.016 if fine else .022,'blackmetal',3) for u,v in zip(K[:-1],K[1:])]
        out.append(S)
    return out[0],out[1],[]
def streetlamps(lamps=(),signals=(),boards=()):
    """black lamp posts [x, y, turn] with one arm, traffic lights [x, y, turn, length of the arm] over a crossing, blue street name boards [x, y, turn, text]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=8 if fine else 5
        for x,y,a in lamps:
            W=T((x,y,0),rz=np.radians(a)); lathe(g,[(.12,0),(.10,1.2),(.065,8.2)],n,I['blackmetal'],c=(x,y,0),cap=False); K=[put_(W,p) for p in((0,0,8.),(0,-.5,8.5),(0,-2.1,8.75))]; [rod(g,p,q,.045,'blackmetal',5 if fine else 3) for p,q in zip(K[:-1],K[1:])]; bx(g,(0,-2.3,8.72),(.24,.75,.10),'blackmetal',W); bx(g,(0,-2.3,8.66),(.16,.55,.03),'ledline',W)
        for x,y,a,l in signals:
            W=T((x,y,0),rz=np.radians(a)); lathe(g,[(.14,0),(.11,6.4)],n,I['sheetgrey'],c=(x,y,0),cap=False); rod(g,put_(W,(0,0,6.)),put_(W,(0,-l,6.5)),.06,'sheetgrey',6 if fine else 4); V=W@T((0,-l+.9,6.35),rz=np.pi/2); bx(g,(0,0,0),(1.5,.24,.42),'blackmetal',V)
            [lathe_(g,V,(e,-.13,0),.13,m,10 if fine else 6) for e,m in((-.52,'signred'),(-.17,'agedwood'),(.17,'postgreen'),(.52,'postgreen'))]; bx(g,(.18,0,2.7),(.24,.3,.75),'blackmetal',W); lathe_(g,W@T((.18,0,0)),(0,-.16,2.88),.10,'signred',8); lathe_(g,W@T((.18,0,0)),(0,-.16,2.56),.10,'postgreen',8)
        for x,y,a,t in boards:
            W=T((x,y,0),rz=np.radians(a)); rod(g,(x,y,0),(x,y,3.5),.04,'sheetgrey',6 if fine else 4); w=.34*len(t)+.5
            for s in(0,1): V=W@T(rz=np.pi*s); sheet(g,V,[(0,3.0),(w,3.0),(w+.22,3.22),(w,3.44),(0,3.44)] if not s else [(0,3.0),(0,3.44),(-w,3.44),(-w-.22,3.22),(-w,3.0)],'signnavy',-.02); fine and flat(g,V,t,(w/2 if not s else -w/2),3.22,.27,'signwhite',y=-.03,t=.13,pitch=1.1)
        out.append(S)
    return out[0],out[1],[]
def lathe_(g,W,c,r,mat,n): a=np.linspace(0,2*np.pi,n+1)[:-1]; g.add(put_(W,[(c[0]+r*np.cos(t),c[1],c[2]+r*np.sin(t)) for t in a]),[list(range(n))],None,I[mat],.5)
# ---------------------------------------------------------------- houses and trees of the lanes
TRADES_=(('수제화','구두','가죽','신발'),('커피','카페','빵','찻집'),('옷','모자','안경','가방'),('공방','목공','금형','자수'),('꽃','향수','사진','책방'))
INKS=(('ivorypaint','blackmetal'),('blackmetal','discream'),('cleanwhite','navy'),('postdark','cleanwhite'),('discream','maroon'),('signnavy','cleanwhite'),('honeypine','discream'))
def shopfront(g,W,L,low,fine,r,awn=.3,signs=True,unit=4.4):
    """ground storey of a workshop house: cafes behind glass in thin black frames, plastered walls with one wide window, workshops with the shutter half down. A narrow name board, now and then a plain awning or a steel ledge"""
    n=max(1,int(round(L/unit))); w=L/n; pane(g,W,0,L,0,low,'postdark',y=.30)
    for i in range(n):
        x=w*(i+.5); k=np.random.default_rng(r.integers(1<<30)); q=k.random(); tr=TRADES_[int(k.integers(5))]; m,ink=INKS[int(k.integers(len(INKS)))]; a,b=x-w/2,x+w/2; wall=('agedplaster','paintslate','ivorypaint','postdark','rosebrick','paintcream')[int(k.integers(6))]; top=low-.62
        if q<.42:
            h=[rect(a+.3,b-.3,.12,top)]; face(g,W,rect(a,b,-.2,low),wall,h,.24); sash(g,W,a+.3,b-.3,.12,top,max(2,int(round((w-.6)/1.15))),2 if k.random()<.5 else 1,fine,mat='coatedglass')
        elif q<.74:
            c=a+w*(.64 if k.random()<.5 else .36); d=b-.95 if c<x else a+.95; c=c if c<x else c; h=[rect(c-w*.25,c+w*.25,.75,top-.05),rect(d-.5,d+.5,.02,2.2)]
            face(g,W,rect(a,b,-.2,low),wall,h,.22); sash(g,W,c-w*.25,c+w*.25,.75,top-.05,3,2,fine); bx(g,(d,.14,1.1),(1.,.06,2.2),('deckwood','postdark','postgreen','sheetgrey')[int(k.integers(4))],W); bx(g,(c,-.06,.68),(w*.5+.2,.20,.10),'fairface',W)
        else:
            z=k.choice([.0,.9,2.1]); h=[rect(a+.25,b-.25,.02,top)]; face(g,W,rect(a,b,-.2,low),wall,h,.16); N=int((top-z)/.16) if fine else 1; z<.1 or pane(g,W,a+.25,b-.25,.02,z,'blackstone',y=.28); [bx(g,(x,.10,z+(top-z)*(j+.5)/N),(w-.5,.05,(top-z)/N*.90),'zincsteel' if i%2 else 'sheetgrey',W) for j in range(N)]
        t=tr[int(k.integers(len(tr)))]; bx(g,(x,-.07,low-.30),(w*.90,.13,.46),m,W); fine and flat(g,W,t,x-(w*.25 if k.random()<.4 else 0),low-.30,.30,ink,y=-.145,t=.14,pitch=1.25)
        if k.random()<awn: c=('discream','postgreen','blackmetal','navy','discream')[int(k.integers(5))]; V=put_(W,[(a+.15,-.08,top+.02),(b-.15,-.08,top+.02),(b-.15,-1.15,top-.42),(a+.15,-1.15,top-.42)]); twin(g,V,c); fine and twin(g,put_(W,[(a+.15,-1.15,top-.42),(b-.15,-1.15,top-.42),(b-.15,-1.15,top-.60),(a+.15,-1.15,top-.60)]),c)
        elif fine and k.random()<.4: bx(g,(x,-.45,top+.03),(w-.3,.9,.07),'blackmetal',W)
        if k.random()<.55:
            for j in range(2): u=a+.45+j*.62; bx(g,(u,-.38,.28),(.46,.34,.46),('brownsteel','fairface','postdark')[int(k.integers(3))],W); fine and [tuftball(g,put_(W,(u+e,-.38,.66)),.26,k) for e in(-.12,.12)]
def tuftball(g,c,r,k,n=10):
    from cheongnam import tuft
    for _ in range(n): d=k.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2])*1.1-.2; tuft(g,A_(c)+d*r,.10,'boxsprig',k)
def lanehouses(rows,seed=5):
    """houses of an old workshop quarter, built like the blocks of a market (seomun.shop) but with the fronts of cafes and workshops. rows: [outline, height, storeys, wall, top, sides with fronts]"""
    old=Q.front,Q.TRADES,Q.SIGN; Q.front,Q.TRADES,Q.SIGN=shopfront,TRADES_,INKS
    try: return Q.shops(rows,seed)
    finally: Q.front,Q.TRADES,Q.SIGN=old
def roadtree(fine,v,leaf):
    """young street tree: one slim stem, limbs that rise steeply from two metres up and end in loose bunches of leaves"""
    from sights import spray
    m=M(); r=np.random.default_rng(70+v); H_=(6.6,7.4,5.9)[v%3]; X=np.cumsum(r.normal(size=(8,2))*.045,0); S_=[A_([X[i][0],X[i][1],H_*.90*t]) for i,t in enumerate(np.linspace(0,1,8))]; rad=lambda t:.085*(1-t)**.8+.012; ends=[]
    S_[0]=A_([0,0,-.15]); [rod(m,a,b,rad(i/7),'bark',(8 if fine else 4) if i<4 else (5 if fine else 3)) for i,(a,b) in enumerate(zip(S_[:-1],S_[1:]))]; lathe(m,[(.15,-.1),(.10,.12),(.085,.35)],8 if fine else 4,I['bark'],cap=False)
    at=lambda t:S_[min(int(t*7),6)]+(S_[min(int(t*7),6)+1]-S_[min(int(t*7),6)])*(t*7-min(int(t*7),6))
    def bough(p,d,l,q,deep):
        for i in range(3):
            d=d+r.normal(size=3)*[.16,.16,.06]+[0,0,.10]; d=d/np.linalg.norm(d); e=p+d*l/3
            (fine or deep==0) and rod(m,p,e,q*(1-.22*i),'bark',(5 if fine else 3) if deep==0 else 3); p=e
            if deep==0 and i>=(0 if l>1.4 else 1):
                for s in(-1,1): a=np.arctan2(d[1],d[0])+s*r.uniform(.6,1.2); bough(p,A_([np.cos(a)*.8,np.sin(a)*.8,r.uniform(.25,.75)]),l*r.uniform(.30,.44),q*.45,1)
            elif deep and i: ends.append((p,d))
        ends.append((p,d))
    for j,t in enumerate(np.linspace(.34,.94,9)): a=j*2.4+r.uniform(-.3,.3)+v; k=(1-abs(t-.52)*1.25)*H_*.33*r.uniform(.85,1.12); bough(at(t),A_([np.cos(a),np.sin(a),.75+.5*t]),max(k,.55),.036*(1.1-t*.6),0)
    for p,d in ends:
        for _ in range(4 if fine else 1): spray(m,p+r.normal(size=3)*(.15 if fine else .10),d+r.normal(size=3)*.7,(.20 if fine else .46)*r.uniform(.8,1.3),r,leaf,.85)
    return m
def roadtrees(at,poles=True):
    """street trees, each held by three short posts joined by a frame. at: [x, y, z of the foot, turn in degrees, size, leaf]"""
    out=[]; names=sorted({a[5] for a in at})
    for fine in(0,1):
        S=H.Scene(); m=M()
        for v in range(3):
            for n in names: S.lib[f'rt{v}{n}']=('m',roadtree(fine,v,n))
        for i in range(3): a=i*2*np.pi/3; b=a+2*np.pi/3; c=lambda t,k,z:(k*np.cos(t),k*np.sin(t),z); rod(m,c(a,.62,-.1),c(a,.30,1.35),.038,'trestle',5 if fine else 3); rod(m,c(a,.34,1.22),c(b,.34,1.22),.034,'trestle',5 if fine else 3)
        S.lib['rtp']=('m',m)
        for i,(x,y,z,a,k,n) in enumerate(at): S.put(f'rt{i%3}{n}',[T((x,y,z),rz=np.radians(a),s=(k,k,k))]); poles and S.put('rtp',[T((x,y,z),rz=np.radians(a))])
        out.append(S)
    return out[0],out[1],[]
def hedgedlawn(rings,lawn=(),path=(),beds=()):
    """narrow gardens: a low clipped hedge along each line [[x, y], ...], grass with a few shrubs on each outline, a paved path, a thick border of plants along each line of beds"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); [lid(g,q,.10,'grass') for q in lawn]; [lid(g,q,.14,'ashpaver') for q in path]; r=np.random.default_rng(3); at=[]
        for l in rings:
            for a,b in zip(l[:-1],l[1:]): a,b=A_(a),A_(b); n=max(1,int(np.linalg.norm(b-a)/(.55 if fine else .9))); at+=[(*(a+(b-a)*(i+.5)/n),.08,.42,.62) for i in range(n)]
        shrubs(S,at,fine,7,('boxsprig','boxsprig')); bed=[]
        for l in beds:
            for a,b in zip(l[:-1],l[1:]):
                a,b=A_(a),A_(b); L=float(np.linalg.norm(b-a)); n=max(1,int(L/(.34 if fine else .62))); w=A_([-(b-a)[1],(b-a)[0]])/max(L,1e-6); bed+=[(*(a+(b-a)*(i+r.uniform(0,1))/n+w*r.uniform(-.45,.45)),.08,r.uniform(.26,.44),r.uniform(.4,1.15)) for i in range(n)]
        for q in lawn:
            P=Polygon(q); x0,y0,x1,y1=P.bounds; bed+=[(x,y,.08,r.uniform(.7,1.),r.uniform(.9,1.5)) for x,y in r.uniform((x0,y0),(x1,y1),(9,2)) if P.buffer(-1.6).contains(Point(x,y))]
        shrubs(S,bed,fine,8,('boxsprig','azaleasprig','sprig','boxsprig')); out.append(S)
    return out[0],out[1],[]
MAKE=dict(warehouserow=warehouserow,archbox=archbox,courtcomplex=courtcomplex,glasstower=glasstower,stationviaduct=stationviaduct,cornercafe=cornercafe,starhouse=starhouse,lanefloor=lanefloor,streetwires=streetwires,streetlamps=streetlamps,lanehouses=lanehouses,roadtrees=roadtrees,hedgedlawn=hedgedlawn)
