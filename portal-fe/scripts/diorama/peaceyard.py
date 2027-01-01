"""What stands round the car parks at Imjingak: a war memorial tower, the ring of people on five columns, the visitor centre, the cable-car station, a bunker's entrance, and the car parks with what is parked there.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import poly, quad
from garden import unit
from steam import tube, turned
from sights import rod
from imjin import both, lib, pt, E4
from seabridge import car, CARS
from cape import write
UP=lambda o,x,y:frame(o,x,y,(0,0,1))
def disc(g,r,z,mat,n=64,rnd=.5): a=np.arange(n)/n*2*np.pi; g.add(np.c_[np.cos(a)*r,np.sin(a)*r,np.full(n,z)],[list(range(n))],[np.c_[np.cos(a)*r,np.sin(a)*r]],I[mat],rnd)
def people(name,tris,f,lo,hi,mat='oldcopper',cell=.0145):
    """bronze figures joined into one body: f adds them to a distance field"""
    from sdf import S as D
    from landmarks import solid
    if name not in _P: s=D(lo,hi,cell); f(s); _P[name]=(solid(s,1.,mat,tris//5),solid(s,1.,mat,tris))
    return _P[name]
_P={}
# ---------------------------------------------------------------- monuments
def wartower(R=14.,n=12,h=13.2):
    """fluted tower of pale stone on a round stepped platform, four pedestals round it with green bronze groups"""
    from dongnim import person
    A=dict(right=((.30,.0,1.52),(.36,-.05,1.86)),left=((-.26,-.10,1.12),(-.16,-.34,1.20)),step=.12); B=dict(right=((.27,-.05,1.14),(.20,-.30,1.24)),left=((-.33,.0,1.56),(-.30,-.08,1.92)),step=.10)
    def group(s): person(s,o=(-.42,.10),turn=18,k=1.18,coat='jacket',**A); person(s,o=(.36,.16),turn=-14,k=1.22,coat='robe',**B); person(s,o=(-.02,-.30),turn=4,k=1.02,coat='robe',right=((.26,-.06,1.40),(.10,-.12,1.74)),left=((-.26,-.06,1.40),(-.10,-.12,1.74))); s.E((-.03,-.40,2.02),(.23,.23,.23),.02); s.u(s.box((0,0,.03),(1.0,.72,.09),.03),.03); s.L((.82,.10,.05),(.80,.06,2.65),.028,.022,.01)
    G=people('towergroup',26000,group,(-1.15,-.85,-.06),(1.15,.85,2.75))
    def make(S,g,lite):
        m=64 if not lite else 28; rise=2.0/n; tread=.36
        for i in range(n): r=R-.3-i*tread; q=M(); lathe(q,[(r,rise*i-(.6 if i==0 else 0)),(r,rise*(i+1)),(r-tread-.02,rise*(i+1))],m,I['tanstone'],smooth=False,cap=False,rnd=.45+.08*(i%2)); g.merge(q)
        zp=2.0; disc(g,R-.3-n*tread+.02,zp,'tanstone',m); r8=lambda r:np.c_[np.cos(np.arange(8)*np.pi/4+np.pi/8)*r,np.sin(np.arange(8)*np.pi/4+np.pi/8)*r]
        for r0,r1,z0,z1 in((3.5,3.5,0,.42),(3.15,3.15,.42,.80)): a,b=r8(r0),r8(r1); [g.add(np.array([(*a[i],zp+z0),(*a[(i+1)%8],zp+z0),(*b[(i+1)%8],zp+z1),(*b[i],zp+z1)]),[[0,1,2,3]],None,I['tanstone'],.4+.05*(i%3)) for i in range(8)]; g.add(np.c_[b,np.full(8,zp+z1)],[list(range(8))],None,I['tanstone'],.6)
        for k in range(4): W=T((0,0,zp),rz=k*np.pi/2); box(g,(0,-3.05,1.35),(1.5,.22,.95),0,I['blackmetal'],.4,T=W@T(rx=0)); [box(g,(e*1.35,-2.95,1.2),(.55,.35,.8),0,I['darkgranite'],.4,T=W) for e in(-1,1)]
        # the shaft: sixteen flutes, courses 1.25 m high with fine open joints
        N=16; a=np.arange(2*N)/(2*N)*2*np.pi+np.pi/(2*N); z0=.80; Z=np.r_[z0,np.arange(z0+1.6,h,1.25),h]; Z[-2:]=Z[-2:] if Z[-1]-Z[-2]>.5 else Z[-2:]
        rad=lambda z:np.interp(z,[z0,2.4,h],[3.0,2.35,1.10]); ring=lambda z,s=1.:np.array([(np.cos(t)*rad(z)*s*(1. if i%2 else .80),np.sin(t)*rad(z)*s*(1. if i%2 else .80)) for i,t in enumerate(a)])
        for j,(za,zb) in enumerate(zip(Z[:-1],Z[1:])):
            p,q=ring(za+.012),ring(zb-.012)
            for i in range(2*N): k=(i+1)%(2*N); g.add(np.array([(*p[i],zp+za+.012),(*p[k],zp+za+.012),(*q[k],zp+zb-.012),(*q[i],zp+zb-.012)]),[[0,1,2,3]],None,I['creamstone'],.30+.35*((i//2*7+j*5)%9)/9)
            if not lite: p,q=ring(zb-.012,.985),ring(zb+.012,.985); [g.add(np.array([(*p[i],zp+zb-.012),(*p[(i+1)%(2*N)],zp+zb-.012),(*q[(i+1)%(2*N)],zp+zb+.012),(*q[i],zp+zb+.012)]),[[0,1,2,3]],None,I['stone'],.1) for i in range(2*N)]
        g.add(np.c_[ring(h-.012),np.full(2*N,zp+h-.012)],[list(range(2*N))],None,I['creamstone'],.6)
        S.lib['towergroup']=('m',G[0 if lite else 1])
        for k in range(4):
            t=np.pi/4+k*np.pi/2; W=T((np.cos(t)*(R-2.6),np.sin(t)*(R-2.6),0),rz=t+np.pi/2); box(g,(0,0,1.35),(2.9,2.1,2.9),0,I['oldgranite'],.5,T=W); box(g,(0,0,2.86),(3.1,2.3,.16),0,I['granite'],.5,T=W); box(g,(0,-1.06,1.9),(1.5,.03,.8),0,I['darkgranite'],.5,T=W); S.put('towergroup',[W@T((0,0,2.94))])
        for e in(-1,1): m_=M(); lathe(m_,[(.12,0),(.30,.10),(.34,.34),(.22,.52),(.28,.60),(.24,.60),(.05,.50)],12 if not lite else 7,I['darkbronze']); g.merge(m_,T((e*1.6,-R+.3+n*tread-.9,zp)))
    F,N=both(make); return F,N,[pt('wartower',0,-2.6,8.5),pt('towergroup',-8.0,-8.8,4.6)]
def ringofpeople(h=5.2,n=10):
    """five slender columns out of a square black pool; on their heads a ring of bronze people who lean out, legs spread from foot to foot and arms from hand to hand"""
    R0,lean=1.30,np.radians(57); body=1.86; half=lambda q:np.tan(np.pi/n)*(R0+q*np.sin(lean))   # half the gap between neighbours at the height q of the body
    def man(s):
        L=lambda a,b,r0,r1,k=.03:s.L(a,b,r0,r1,k); ft,hd=half(.05),half(1.62)
        for d in(-1,1):
            L((d*.085,0,.90),(d*(.085+(ft-.085)*.50),-.03,.50),.088,.062); L((d*(.085+(ft-.085)*.50),-.03,.50),(d*(ft-.03),0,.08),.062,.040); L((d*(ft-.03),.01,.06),(d*(ft+.01),-.10,.05),.040,.030,.015)
            L((d*.17,0,1.43),(d*(.17+(hd-.17)*.5),-.03,1.50),.060,.046); L((d*(.17+(hd-.17)*.5),-.03,1.50),(d*(hd-.03),0,1.62),.046,.032); s.E((d*(hd-.005),0,1.625),(.05,.035,.04),.015)
        L((-.06,0,.92),(.06,0,.92),.115,.115); L((0,0,.95),(0,.01,1.18),.115,.120,.05); L((-.07,0,1.34),(.07,0,1.34),.125,.125,.06); L((0,.01,1.15),(0,0,1.34),.115,.130,.05); L((-.15,0,1.43),(.15,0,1.43),.060,.060,.04); L((0,0,1.44),(0,-.01,1.58),.050,.048,.02); s.E((0,-.005,1.70),(.076,.092,.108),.02); s.E((0,.03,1.72),(.082,.085,.10),.02)
    G=people('ringman',9000,man,(-1.0,-.34,-.02),(1.0,.34,body),'darkbronze',.0125)
    def make(S,g,lite):
        a=3.75; box(g,(0,0,.06),(2*a,2*a,.30),0,I['darkgranite'],.2); quad(g,frame((0,0,.215),(1,0,0),(0,0,-1),(0,1,0)),(-a+.3,0,-a+.3),(a-.3,0,-a+.3),(a-.3,0,a-.3),(-a+.3,0,a-.3),'poolwater'); [box(g,(e*(a-.15) if k else 0,0 if k else e*(a-.15),.20),(.3,2*a,.06) if k else (2*a,.3,.06),0,I['blackstone'],.5) for e in(-1,1) for k in(0,1)]
        for i in range(5): t=i*2*np.pi/5+.3; m=M(); lathe(m,[(.165,.1),(.150,h*.5),(.118,h)],14 if not lite else 7,I['concrete'],c=(np.cos(t)*1.12,np.sin(t)*1.12,0)); g.merge(m); tube(g,[(np.cos(t)*1.12,np.sin(t)*1.12,h-.04),(np.cos(t)*1.30,np.sin(t)*1.30,h+.06)],.07,'darkbronze',6)
        S.lib['ringman']=('m',G[0 if lite else 1]); S.put('ringman',[T((np.cos(t)*R0,np.sin(t)*R0,h+.04))@T(rz=t+np.pi/2)@T(rx=lean) for t in np.arange(n)*2*np.pi/n])
    F,N=both(make); return F,N,[pt('ringofpeople',0,-2.2,h+.9)]
def bunker131():
    """entrance to a wartime bunker under a hood of rusting steel plates: tall doorway, long sloping flank, a low concrete embrasure beside it. The door faces the front"""
    def make(S,g,lite):
        w,d,h=1.75,4.2,3.0; P=[(-.12,-d/2-.05,0),(w+.0,-d/2-.05,0)]; M_='corten'
        for x in(-w/2,w/2): extrude(g,np.array([(-d/2-.10,0),(d/2,0),(d/2,.5),(d/2-.9,h-.55),(-d/2-.02,h)]),.09,I[M_],T=frame((x,0,0),(0,1,0),(-1,0,0),(0,0,1)),rnd=.4)
        V=np.array([(-w/2,-d/2-.02,h),(w/2,-d/2-.02,h),(w/2,d/2-.9,h-.55),(-w/2,d/2-.9,h-.55),(w/2,d/2,.5),(-w/2,d/2,.5)]); g.add(V,[[0,1,2,3],[3,2,4,5]],None,I[M_],.5); box(g,(0,-d/2+.55,h/2-.1),(w-.2,.05,h-.3),0,I['dark'],.3); [box(g,(e*(w/2-.10),-d/2-.02,h/2-.05),(.20,.12,h),0,I[M_],.6) for e in(-1,1)]; box(g,(0,-d/2,h-.12),(w,.14,.24),0,I[M_],.6); box(g,(0,-d/2-.4,.04),(w-.1,.9,.10),0,I['concrete'],.4)
        if not lite: [box(g,(w/2+.052,y,1.4),(.012,.02,2.6),0,I['rustiron'],.4) for y in(-1.0,.2,1.2)]; write(g,frame((w/2+.05,-.9,0),(0,1,0),(-1,0,0),(0,0,1)),'BEAT 131',lambda i:(i*.155,1.62,0),.19,'brownsteel',t=.18,deep=.02)
        box(g,(w/2+.95,.9,.48),(1.7,2.1,1.0),0,I['pinkwall'],.35); box(g,(w/2+.95,.9,1.06),(1.95,2.35,.20),0,I[M_],.5); a=[(w/2-.02,-.27,1.16),(w/2+1.92,-.27,1.16),(w/2+1.92,2.07,1.16),(w/2-.02,2.07,1.16)]; c=(w/2+.95,.9,1.42); [g.add(np.array([a[i],a[(i+1)%4],c]),[[0,1,2]],None,I[M_],.45+.05*i) for i in range(4)]; box(g,(w/2+.95,-.16,.62),(.62,.05,.42),0,I['dark'],.4)
    F,N=both(make); return F,N,[pt('bunker131',0,-2.2,1.7)]
# ---------------------------------------------------------------- houses
def striped(g,W,L,z0,ztop,seed,lite,cream='ivorypaint',ochre='creampaint',holes=()):
    """wall of upright bands, white and ochre in turn. ztop: height of the wall along it"""
    r=np.random.default_rng(seed); x=-L/2; k=0
    while x<L/2-.05: w=min(r.choice([1.1,1.6,2.2,2.7]) if k%2 else r.choice([1.1,1.6,2.2]),L/2-x); a,b=x,x+w; poly(g,W,[(a,z0),(b,z0),(b,ztop(b)),(a,ztop(a))],0.,ochre if k%2 else cream); x=b; k+=1
def window(g,W,x,z,w,h,n=2,rows=1,mat='smokeglass',bar='white',lite=False):
    poly(g,W,[(x-w/2,z),(x+w/2,z),(x+w/2,z+h),(x-w/2,z+h)],-.02,mat); [box(g,(u,-.05,z+h/2),(.07,.08,h),0,I[bar],.5,T=W) for u in np.linspace(x-w/2,x+w/2,2 if lite else n+1)]; [box(g,(x,-.05,v),(w+.07,.08,.07),0,I[bar],.5,T=W) for v in np.linspace(z,z+h,2 if lite else rows+1)]
def tourcentre():
    """visitor centre of 2020: a long two-storey house in white and ochre bands, its roof in two folds, and a canopy on round columns that climbs along the whole front"""
    X0,X1,Y0,Y1=-21.5,21.5,-10.5,9.5; zt=lambda x:float(np.interp(x,[X0,4.,4.01,X1],[11.9,10.7,11.3,12.4])); cz=lambda x:float(np.interp(x,[X0-1,X1+3],[4.7,7.1]))
    def make(S,g,lite):
        FW,BW,LW,RW=UP((0,Y0,0),(1,0,0),(0,1,0)),UP((0,Y1,0),(-1,0,0),(0,-1,0)),UP((X0,0,0),(0,-1,0),(1,0,0)),UP((X1,0,0),(0,1,0),(-1,0,0)); fl=lambda f:(lambda x:f(-x))
        striped(g,FW,X1-X0,-1.2,zt,4,lite); striped(g,BW,X1-X0,-1.2,fl(zt),5,lite); striped(g,LW,Y1-Y0,-1.2,lambda x:zt(X0),6,lite); striped(g,RW,Y1-Y0,-1.2,lambda x:zt(X1),7,lite)
        for a,b in((X0-.9,4.),(4.,X1+.5)): p,q=zt(a if a>X0 else X0)+.02,zt(b-.001 if b<X1 else X1)+.02; p=zt(4.02) if a==4. else p; V=np.array([(a,Y0-1.1,p),(b,Y0-1.1,q),(b,Y1+.5,q),(a,Y1+.5,p)]); g.add(V+[0,0,.35],[[0,1,2,3]],None,I['sheetgrey'],.5); g.add(V,[[3,2,1,0]],None,I['ivorypaint'],.5); U=V+[0,0,.35]; [g.add(np.array([V[i],V[(i+1)%4],U[(i+1)%4],U[i]]),[[0,1,2,3]],None,I['ivorypaint'],.6) for i in range(4)]
        for i in range(6 if lite else 15):
            for j in range(2 if lite else 6): x=-13+i*(14.5/(5 if lite else 14)); y=-6.5+j*(13/(1 if lite else 5)); box(g,(x,y,zt(x)+.72),(.92 if not lite else 2.3,2.0 if not lite else 11,.06),0,I['navy'],.4+.1*((i+j)%2),T=T((0,0,0)))
        for k,(x,w) in enumerate(((-14.6,1.3),(-11.6,1.3),(-8.6,1.3))): window(g,FW,x,6.5,w,2.7,2,2,lite=lite)
        for x,w in((-13.,8.6),(9.2,6.4),(16.8,6.8)): window(g,FW,x,.5,w,2.6,6,1,lite=lite)
        window(g,FW,-2.2,.05,6.2,3.1,4,1,'glass','steel',lite); box(g,(-2.2,Y0-1.3,3.35),(6.8,2.6,.28),0,I['ivorypaint'],.6); [window(g,FW,x,7.2,.9,2.0,1,1,lite=lite) for x in(12.2,15.0,17.8)]; [window(g,BW,x,z,2.2,1.6,2,1,lite=lite) for x in np.arange(-18,19,5.2) for z in(1.6,6.6)]; [window(g,W,x,z,1.6,1.7,2,1,lite=lite) for W in(LW,RW) for x in(-5,0,5) for z in(1.6,6.6)]
        lite or write(g,UP((0,Y0-.02,0),(1,0,0),(0,1,0)),'한반도생태평화종합관광센터',lambda i:(6.0+i*.92+.35*(i>2)+.35*(i>4)+.35*(i>6)+.35*(i>8),10.0+.045*i,0),.66,'blackmetal',t=.15,deep=.06)
        # the climbing canopy
        a,b=X0-1.,X1+3.; V=np.array([(a,Y0-5.0,cz(a)),(b,Y0-5.0,cz(b)),(b,Y0+.05,cz(b)+.25),(a,Y0+.05,cz(a)+.25)]); U=V+[0,0,.55]; g.add(U,[[0,1,2,3]],None,I['sheetgrey'],.5); g.add(V,[[3,2,1,0]],None,I['ivorypaint'],.35); [g.add(np.array([V[i],V[(i+1)%4],U[(i+1)%4],U[i]]),[[0,1,2,3]],None,I['ivorypaint'],.6) for i in range(4)]
        for x in(-15.5,-9.8,-4.4,1.2,6.4,11.6,17.0,22.8): m=M(); lathe(m,[(.24,-1.2),(.24,cz(x)+.05)],14 if not lite else 7,I['cleanwhite'],c=(x,Y0-4.1,0),cap=False); g.merge(m)
        for x in(X0-.5,): m=M(); lathe(m,[(.27,-1.2),(.27,zt(X0))],14 if not lite else 7,I['cleanwhite'],c=(x,Y0-.6,0),cap=False); g.merge(m)
        for p,q in(((a+.1,Y0-4.9),(b-.1,Y0-4.9)),):
            for h in(.55,1.05): tube(g,[(p[0],p[1],cz(p[0])+.55+h),(q[0],q[1],cz(q[0])+.55+h)],.022,'steel',5)
            [box(g,(x,p[1],cz(x)+1.08),(.04,.04,1.06),0,I['steel'],.5) for x in np.linspace(p[0],q[0],8 if lite else 24)]
        box(g,(-27.,6.,2.2),(10.5,9.6,.35),0,I['ivorypaint'],.6); [box(g,(-27+e*4.9,6+f*4.4,.6),(.3,.3,3.2),0,I['ivorypaint'],.5) for e in(-1,1) for f in(-1,1)]
    F,N=both(make); return F,N,[pt('tourcentre',9.5,Y0-.4,9.6)]
def banner(g,W,x,z,w,h,lite):
    """printed banner: the river at sunset with two cabins on their rope, pale words on the right"""
    n,m=(6,4) if lite else (20,8); tone=lambda u,v:'plumpanel' if u>.80-.12*v else 'duskpaint' if v<.22 or u>.66-.10*v else 'sunsetpaint' if abs(u-.34)<.20+.10*v else 'duskpaint'
    for i in range(n):
        for j in range(m): quad(g,W,(x+w*i/n,-.10,z+h*j/m),(x+w*(i+1)/n,-.10,z+h*j/m),(x+w*(i+1)/n,-.10,z+h*(j+1)/m),(x+w*i/n,-.10,z+h*(j+1)/m),tone((i+.5)/n,(j+.5)/m))
    [box(g,(x+w/2,-.06,z+k),(w+.1,.10,.07),0,I['steel'],.5,T=W) for k in(0,h)]
    if lite: return
    for u,v,k in((.20,.52,1.),(.37,.60,.8)): cx,cz=x+w*u,z+h*v; box(g,(cx,-.115,cz),(1.3*k,.02,.95*k),0,I['plumpanel'],.4,T=W); box(g,(cx,-.125,cz+.12*k),(1.05*k,.02,.42*k),0,I['ivorypaint'],.5,T=W); box(g,(cx,-.115,cz+.85*k),(.05,.02,.8*k),0,I['plumpanel'],.4,T=W)
    for v,l,c in((.74,.30,'ivorypaint'),(.50,.36,'yellow'),(.28,.26,'ivorypaint')): [box(g,(x+w*(.60+l*(q+.5)/7),-.115,z+h*v),(w*l/7*.72,.02,h*(.17 if c=='yellow' else .11)),0,I[c],.5,T=W) for q in range(7)]
def cablestation():
    """lower station of the cable car over the river: a white block of glass-ended halls set across a wide two-storey base, its middle open where the cabins go out"""
    def make(S,g,lite):
        A=(-21.,21.,-13.,15.,12.6); x0,x1,y0,y1,zb=A; FW=UP((0,y0,0),(1,0,0),(0,1,0)); box(g,((x0+x1)/2,(y0+y1)/2,(zb+4.9)/2),(x1-x0,y1-y0,zb-4.9),0,I['cleanwhite'],.5); box(g,(0,(y0+y1)/2+.8,2.0),(x1-x0-.4,y1-y0-1.6,6.2),0,I['sheetgrey'],.4); box(g,(0,(y0+y1)/2,zb+.05),(x1-x0-.3,y1-y0-.3,.12),0,I['sheetgrey'],.6)
        box(g,(-1.2,y0-.25,5.9),(39.,.6,2.1),0,I['blackmetal'],.4); lite or write(g,UP((-1,y0-.58,0),(1,0,0),(0,1,0)),'파주임진각평화곤돌라',lambda i:((i-4.5)*1.12+.4*(i>1)+.4*(i>4)+.4*(i>6)-.6,5.9,0),.78,'white',t=.14,deep=.05)
        G=UP((0,y0+.85,0),(1,0,0),(0,1,0)); window(g,G,-11.,.1,17.,4.6,11,2,'smokeglass','steel',lite); window(g,G,6.5,.1,13.,4.6,8,2,'curtainglass','steel',lite); box(g,(16.6,y0+.6,2.4),(5.4,.6,4.8),0,I['dark'],.3); [box(g,(16.6,y0+.35-.0*i,.10+.0*i),(.1,.1,.1),0,I['steel'],.5) for i in range(1)]
        window(g,FW,-17.,8.6,3.6,1.7,2,1,'curtainglass','steel',lite); window(g,FW,12.,8.8,4.4,2.0,3,1,'curtainglass','steel',lite); banner(g,FW,-13.,7.55,20.,4.3,lite)
        U=(-15.,15.,-13.5,14.5,14.2,26.8); a0,a1,b0,b1,c0,c1=U; box(g,(0,(b0+b1)/2,(zb+c0)/2),(a1-a0-3.,b1-b0-3.,c0-zb),0,I['roofbrown'],.3); t=.8
        for z in(c0+1.1,c1-.6): box(g,(0,(b0+b1)/2,z),(a1-a0,b1-b0,2.2 if z<20 else 1.3),0,I['cleanwhite'],.5)
        [box(g,(e*(a1-t/2),(b0+b1)/2,(c0+c1)/2),(t,b1-b0,c1-c0),0,I['cleanwhite'],.6) for e in(-1,1)]; [box(g,(e*4.6,0,(c0+c1)/2),(.35,b1-b0-1.6,c1-c0-2.),0,I['sheetgrey'],.4) for e in(-1,1)]
        for y,W in((b0+.9,UP((0,b0+.9,0),(1,0,0),(0,1,0))),(b1-.9,UP((0,b1-.9,0),(-1,0,0),(0,-1,0)))): [window(g,W,e*9.6,c0+2.2,9.2,c1-c0-3.5,8,3,'curtainglass','steel',lite) for e in(-1,1)]
        for k,z in enumerate((c0+2.3,)): m=M(); lathe(m,[(3.2,z),(3.2,z+1.1),(3.1,z+1.1),(3.1,z)],24 if not lite else 10,I['steel'],c=(0,b0+3.6,0),cap=False); g.merge(m)
        for e in(-1,1): tube(g,[(e*2.9,b0-.2,c1-3.2),(e*2.9,b1+.2,c1-3.2)],.16,'steel',6); box(g,(e*2.9,0,c1-2.3),(.5,b1-b0-2,.5),0,I['steel'],.4)
        box(g,(-10.2,b0-.07,c1-.65),(8.6,.10,.95),0,I['maroon'],.5); box(g,(0,b0-.05,c0+1.0),(25.,.06,1.5),0,I['duskpaint'],.45); [box(g,(e*12.4,b0-.06,c0+1.0),(.5,.07,1.5),0,I['yellow'],.5) for e in(-1,1)]; lite or write(g,UP((0,b0-.10,0),(1,0,0),(0,1,0)),'민간인통제구역',lambda i:((i-3)*1.25+.5*(i>2)+2.,c0+1.0,0),.80,'yellow',t=.15,deep=.03)
        for W,L in((UP((x0,1,0),(0,-1,0),(1,0,0)),28),(UP((x1,1,0),(0,1,0),(-1,0,0)),28)): [window(g,W,x,z,3.2,1.6,3,1,'smokeglass','steel',lite) for x in(-9,-3,3,9) for z in(8.8,)]
        lite or [box(g,(x,y0-.02,9.0),(.04,.03,7.2),0,I['sheetgrey'],.5) for x in np.arange(-19,20,3.)]
    F,N=both(make); return F,N,[pt('cablestation',-9.,-13.9,21.)]
def gondolaline(rope,towers,gap=52.,off=2.9,seed=4):
    """cable car line with one moving rope on each side. rope: points (x, y, z) where it runs over the towers and into the stations; towers: (x, y, ground, head). The cabins hang from a bent arm, glass all round over a coloured tray"""
    r=np.random.default_rng(seed); p=np.asarray(rope,float)
    def cab(m,colour,lite):
        n=10 if lite else 28; a=np.linspace(0,2*np.pi,n+1); e=lambda c:np.sign(c)*np.abs(c)**.42; sec=lambda w,d,z:np.c_[e(np.cos(a))*w,e(np.sin(a))*d,np.full(n+1,z)]
        for L,mat in(([(.52,.72,-4.62),(.84,.98,-4.50),(.98,1.10,-4.20),(1.02,1.14,-3.82)],colour),([(1.02,1.14,-3.82),(1.03,1.15,-3.30),(.97,1.10,-2.72)],'smokeglass'),([(.97,1.10,-2.72),(.92,1.05,-2.52),(.72,.84,-2.40),(.01,.01,-2.36)],colour)): grid(m,np.array([sec(*q) for q in L]),I[mat],smooth=True,rnd=.5,flip=True)
        if not lite:
            for x in(-1,1): [tube(m,[(x*.985,y,-3.84),(x*.995,y,-3.3),(x*.93,y,-2.70)],.030,'blackmetal',5) for y in(-.55,.0,.55)]; box(m,(x*1.06,0,-3.98),(.05,1.5,.08),0,I['steel'],.6)
            for z,w,d in((-3.82,1.03,1.15),(-2.72,.98,1.11)): tube(m,sec(w,d,z),.030,'blackmetal',5)
        tube(m,[(0,0,-2.40),(0,0,-1.75),(.0,.0,-1.2),(.42,0,-.72),(.42,0,-.25),(.0,0,.02)],.055,'steel',5 if lite else 8); box(m,(0,0,.04),(.22,.72,.16),0,I['steel'],.5)
    def make(S,g,lite):
        d=(p[-1]-p[0])*[1,1,0]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0],0]); dn=float(np.arctan2(d[1],d[0]))
        for x,y,z0,z1 in towers:
            m=14 if not lite else 7; hh=z1-z0; lathe(g,[(.62+hh*.016,z0-1.5),(.62+hh*.014,z0+.02),(.40+hh*.004,z1-.9)],m,I['steel'],c=(x,y,0),rnd=.5); lathe(g,[(1.3+hh*.02,z0-2),(1.3+hh*.02,z0+.3)],m,I['concrete'],c=(x,y,0),rnd=.5); c=np.array([x,y,z1]); W=frame(c,d,n,(0,0,1)); box(g,(0,0,-.55),(.62,2*off+1.5,.55),0,I['steel'],.5,T=W)
            for s in(-1,1):
                box(g,(0,s*off,-.12),(4.6,.12,.24),0,I['postgrey'],.5,T=W); [box(g,(k*.9,s*off,-.34),(.14,.2,.5),0,I['steel'],.4,T=W) for k in(-1,1)]
                if not lite: [turned(g,tuple((W@np.array([k*.5,s*off-.06,.05,1]))[:3]),[(.17,0),(.17,.12),(.001,.12)],'blackmetal',9,n) for k in range(-4,5)]; box(g,(0,s*(off+.75),-.20),(4.4,.5,.04),0,I['zincsteel'],.5,T=W); [rod(g,tuple((W@np.array([k*2.1,s*(off+1.0),-.2,1]))[:3]),tuple((W@np.array([k*2.1,s*(off+1.0),.85,1]))[:3]),.025,'steel',4) for k in(-1,0,1)]; rod(g,tuple((W@np.array([-2.1,s*(off+1.0),.85,1]))[:3]),tuple((W@np.array([2.1,s*(off+1.0),.85,1]))[:3]),.025,'steel',4)
            if not lite: [rod(g,tuple(c+d*(.75+hh*.012*(1-k))+n*e-[0,0,(1-k)*hh*.96+.9]) if 0 else tuple(np.array([x,y,z0+.6+(hh-1.8)*k])+d*(.66+hh*.014*(1-k)+.12)+n*e),tuple(np.array([x,y,z0+.6+(hh-1.8)*(k+.05)])+d*(.66+hh*.014*(1-k-.05)+.12)+n*e),.022,'steel',4) for e in(-.22,.22) for k in np.arange(0,1,.05)]
        L_={}
        for k,c in enumerate(('postred','cleanwhite','navy')): L_[c]=M(); cab(L_[c],c,lite); S.lib[f'cab{k}']=('m',L_[c])
        X=[[],[],[]]
        for s in(-1,1):
            Q=[]
            for a,b in zip(p[:-1],p[1:]): l=np.hypot(*(b-a)[:2]); u=np.linspace(0,1,max(3,int(l/(40 if lite else 14))+1))[:-1]; Q+=[a+(b-a)*k+n*s*off-np.array([0,0,l*.030*4*k*(1-k)]) for k in u]
            Q=np.array(Q+[p[-1]+n*s*off]); [rod(g,a,b,.045 if not lite else .07,'blackmetal',4) for a,b in zip(Q[:-1],Q[1:])]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
            for v in np.arange(gap*(.55 if s>0 else .95),l[-1]-6,gap): X[int(r.choice([0,0,1,2]))].append(T([np.interp(v,l,Q[:,i]) for i in range(3)],rz=dn+np.pi/2+(0 if s>0 else np.pi)))
        [S.put(f'cab{k}',q) for k,q in enumerate(X) if q]
    F,N=both(make); return F,N,[pt('gondolacab',*(p[0]+(p[1]-p[0])*.5+[0,0,-2.]))]
def whitehall(ring,h=7.6,z=0.,seed=2):
    """exhibition hall in smooth white sheets over a glazed ground floor. ring: outline, counter-clockwise from the front left"""
    q=np.asarray(ring,float); c=q.mean(0)
    def make(S,g,lite):
        n=len(q); g.add(np.c_[q,np.full(n,h-.35)],[list(range(n))],None,I['sheetgrey'],.5); k=c+(q-c)*(1-.28/np.abs(q-c).max())
        for i in range(n):
            a,b=q[i],q[(i+1)%n]; L=np.linalg.norm(b-a); u=(b-a)/L; W=UP((*((a+b)/2),0),(*u,0),(-u[1],u[0],0)); m=max(1,int(round(L/3.0)))
            for j in range(m): x0,x1=-L/2+L*j/m,-L/2+L*(j+1)/m; poly(g,W,[(x0+.012,3.55),(x1-.012,3.55),(x1-.012,h),(x0+.012,h)],0.,'cleanwhite'); lite or poly(g,W,[(x0-.012,3.55),(x0+.012,3.55),(x0+.012,h),(x0-.012,h)],.01,'sheetgrey')
            box(g,(0,.12,h-.17),(L,.24,.36),0,I['cleanwhite'],.6,T=W); box(g,(0,.45,1.4),(L-.1,.9,4.2),0,I['cleanwhite'],.4,T=W) if i%2 else window(g,W@T((0,.10,0)),0,.05,L-.4,3.4,int(L/1.6),1,'smokeglass','steel',lite); box(g,(0,.05,3.5),(L,.10,.12),0,I['sheetgrey'],.4,T=W)
        for j in range(3): box(g,(c[0]-6+j*6,c[1],h+.45),(2.2,1.6,1.1),0,I['sheetgrey'],.5)
    F,N=both(make); return F,N,[]
def kiosk(w=5.,d=4.,h=2.7,wall='plumpanel',roof='roofbrown',over=.7):
    """ticket booth under a four-sided roof"""
    def make(S,g,lite):
        box(g,(0,0,h/2-.3),(w,d,h+.6),0,I[wall],.5); window(g,UP((0,-d/2,0),(1,0,0),(0,1,0)),0,.95,w*.66,1.25,3,1,'glass','steel',lite); window(g,UP((w/2,0,0),(0,1,0),(-1,0,0)),0,.95,d*.5,1.2,2,1,'glass','steel',lite); a,b=w/2+over,d/2+over; e=[(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]; r=(a-b); t=[(-r,0,h+b*.55),(r,0,h+b*.55)]
        V=np.array(e+t); g.add(V,[[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4],[3,2,1,0]],None,I[roof],.5); box(g,(0,0,h-.02),(2*a,2*b,.12),0,I[roof],.6)
    F,N=both(make); return F,N,[]
# ---------------------------------------------------------------- car parks
def coach(mat,band):
    """touring coach on z=0 with its nose at +x"""
    def f(m):
        l,w,h=11.6,2.5,3.35; e=l/2; ex=lambda q,w_,k,r=.5:extrude(m,np.array(q,float),w_,I[k],rnd=r)
        ex([(-e,.38),(e,.38),(e+.02,1.25),(e-.10,1.35),(e-.42,h-.25),(e-.75,h),(-e+.12,h),(-e,h-.15)],w,mat,.6); ex([(-e+.05,.22),(e-.05,.22),(e-.05,.42),(-e+.05,.42)],w-.08,'blackmetal',.3)
        for s in(-1,1):
            box(m,(-.15,s*(w/2+.004),2.18),(l-1.0,.02,1.02),0,I['glass'],.35); box(m,(0,s*(w/2+.006),1.36),(l-.2,.02,.26),0,I[band],.5); [box(m,(x,s*(w/2+.018),2.18),(.05,.02,1.02),0,I['blackmetal'],.4) for x in np.arange(-4.4,4.9,1.45)]
            for x in(-3.3,-2.2,3.6): t=M(); lathe(t,[(.50,0),(.50,.24),(.30,.25),(.05,.22)],12,I['blackmetal'],smooth=False,rnd=.3); W=np.eye(4); W[:3,:3]=np.array([[1,0,0],[0,0,-s],[0,s,0]],float).T; W[:3,3]=(x,s*(w/2-.22),.50); m.merge(t,W)
            tube(m,[(e-.3,s*(w/2+.02),2.9),(e+.12,s*(w/2+.22),2.95),(e+.16,s*(w/2+.24),2.5)],.04,'blackmetal',4); box(m,(e+.02,s*.85,.75),(.05,.44,.22),0,I['cleanwhite'],.9)
        g=[(e+.012,-w/2+.12,1.42),(e+.012,w/2-.12,1.42),(e-.40,w/2-.16,h-.30),(e-.40,-w/2+.16,h-.30)]; m.add(np.array(g)+[.02,0,0],[[0,1,2,3]],None,I['glass'],.3); [box(m,(x,0,h+.08),(1.9,1.7,.16),0,I['cleanwhite'],.5) for x in(-2.5,1.6)]
    return f
COACHES=(('coachwhite','cleanwhite','postred'),('coachred','postred','cleanwhite'),('coachblue','cobaltglass','cleanwhite'),('coachgold','yellow','cleanwhite'),('coachsilver','sheetgrey','navy'))
def carpark(rows=(),solar=(),arrows=(),seed=5,far=.6):
    """painted stalls with cars and coaches. rows: [x0, y0, z0, x1, y1, z1, depth, pitch, share taken, kind, side]: the line behind the stalls from one end to the other, how deep and how wide a stall is, 'car' or 'coach', and on which side of the line the stalls lie (1 = left). solar: [x0,y0,z0,x1,y1,z1,width] roofs of panels on posts"""
    def make(S,g,lite):
        r=np.random.default_rng(seed); [lib(S,k,car(m,False)) for k,m in CARS]; lib(S,'van',car('cleanwhite',True)); [lib(S,k,coach(m,b)) for k,m,b in COACHES]
        for x0,y0,z0,x1,y1,z1,deep,pitch,share,kind,side in rows:
            p,q=np.array([x0,y0,z0],float),np.array([x1,y1,z1],float); L=np.linalg.norm((q-p)[:2]); u=(q-p)/L; n=np.array([-u[1],u[0],0])*side; m=max(1,int(round(L/pitch))); up=np.array([0,0,.03]); an=np.arctan2(n[1],n[0])
            line=lambda a,b,w=.13:(lambda d:quad(g,E4,*(np.array(v)+up for v in((a-d,b-d,b+d,a+d) if np.cross((b-a)[:2],d[:2])>0 else (a+d,b+d,b-d,a-d))),'white'))(np.array([-(b-a)[1],(b-a)[0],0])/np.linalg.norm((b-a)[:2])*w/2)
            if deep>0: [line(p+u*L*i/m,p+u*L*i/m+n*deep) for i in range(m+1)]; line(p,q)
            for i in range(m):
                if r.random()>share: r.random(2); continue
                c=p+u*L*(i+.5)/m+n*(deep*.5+r.uniform(-.15,.15)); a=an+(np.pi if r.random()<.5 else 0)+r.uniform(-.02,.02)
                k=COACHES[r.integers(5)][0] if kind=='coach' else 'van' if r.random()<.15 else CARS[r.choice(4,p=[.44,.26,.24,.06])][0]; S.put(k,[T(c,rz=a)])
        for x0,y0,z0,x1,y1,z1,w in solar:
            p,q=np.array([x0,y0,z0],float),np.array([x1,y1,z1],float); L=np.linalg.norm((q-p)[:2]); u=(q-p)/L; n=np.array([-u[1],u[0],0]); W=frame((p+q)/2,u,n,(0,0,1)); H0=3.3; sl=.10; P=np.array([(-L/2,-w/2,H0-sl*w/2),(L/2,-w/2,H0-sl*w/2),(L/2,w/2,H0+sl*w/2),(-L/2,w/2,H0+sl*w/2)]); A=P@W[:3,:3].T+W[:3,3]; g.add(A,[[0,1,2,3]],None,I['navy'],.6); g.add(A-[0,0,.10],[[3,2,1,0]],None,I['sheetgrey'],.4)
            for i in range(0,int(L/1.7)+1,3 if lite else 1): x=-L/2+i*1.7; box(g,(0,0,0),(.05,w,.03),0,I['sheetgrey'],.6,T=W@T((x,0,H0+.02))@T(rx=np.arctan(sl)))
            for j in range(0,int(w/1.05)+1,3 if lite else 1): y=-w/2+j*1.05; box(g,(0,y,H0+sl*y+.02),(L,.05,.03),0,I['sheetgrey'],.6,T=W)
            for x in np.arange(-L/2+2,L/2,7.5): [box(g,(x,y,(H0+sl*y)/2-.2),(.20,.20,H0+sl*y+.3),0,I['steel'],.5,T=W) for y in(-w*.28,w*.28)]; box(g,(x,0,H0-.14),(.16,w*.94,.20),0,I['steel'],.5,T=W@T(rx=0))
    F,N=both(make); return F,N,[]
MAKE=dict(wartower=wartower,ringofpeople=ringofpeople,bunker131=bunker131,tourcentre=tourcentre,cablestation=cablestation,whitehall=whitehall,gondolaline=gondolaline,kiosk_=kiosk,carpark=carpark)
