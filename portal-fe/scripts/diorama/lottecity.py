"""Neighbours that stand round Lotte World Tower in every view of it: the gold twin towers across the crossing, the dark hotel and office blocks to the east, the white hotel slab and the department store on the other side of the road.
Same frame as lottemall.py. Outlines follow the map; heights and the steps of the roofs were judged from one photograph, so these are background models."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from kit import *
from parts import I
from masonry import quad,bump
from steam import tube
from seoultower import bar
from ddp import ccw
from ddpground import centred,big
from lottemall import face,glaze,flat,curved,spread,parapet
def block(g,P,z0,z1,mat,su=1.6,sv=3.4,band=None,every=1,fins=None,top='paleslab',lite=False,p=.18,gap=3.2):
    """straight block over an outline: glass, lines of the floors, upright bars"""
    P=ccw(np.array(P,float)); n=len(P)
    for i in range(n):
        W,l=face(P[i],P[(i+1)%n]); glaze(g,W,0,l,z0,z1,mat,su,sv)
        if band and l>3: [bump(g,W,0,l,z,z+(.9 if lite else .55),p,band) for z in np.arange(z0+sv*every,z1-.5,sv*every*(3 if lite else 1))]
        if fins and l>6: [bump(g,W,x-.26,x+.26,z0,z1,.5,fins) for x in np.arange(gap*.4,l-.5,gap*2 if lite else gap)]
    flat(g,P,z1,top)
def wedge(g,P,Q,z0,z1,mat,sv=3.4):
    """glazed slope between an outline and a smaller one above it"""
    P,Q=ccw(np.array(P,float)),ccw(np.array(Q,float)); k=int(np.argmin(np.hypot(*(Q-P[0]).T))); Q=np.roll(Q,-k,0); n=len(P)
    for i in range(n): j=(i+1)%n; l=np.hypot(*(P[j]-P[i])); u=max(1,round(l/1.6)); g.add(np.array([(*P[i],z0),(*P[j],z0),(*Q[j],z1),(*Q[i],z1)]),[[0,1,2,3]],[[(0,0),(u,0),(u,round((z1-z0)/sv)+1),(0,round((z1-z0)/sv)+1)]],I[mat],.5)
POD=[(-217.5,234.4),(-220.4,240.6),(-190.6,254.4),(-184.7,257.1),(-183.2,254.),(-179.7,255.6),(-170.6,236.2),(-132.4,221.),(-124.8,226.1),(-113.4,230.9),(-88.1,220.1),(-74.9,178.),(-117.3,161.8),(-119.6,166.6),(-129.9,163.2),(-128.6,158.4),(-142.1,157.1),(-159.8,168.9),(-171.4,172.2),(-178.3,177.4),(-183.8,177.1),(-193.2,183.2),(-195.2,182.2),(-222.,210.3),(-218.6,220.6),(-223.7,231.6)]      # outline of the base of the gold towers
def footprints():
    """the low building between the gold towers, which ends at its white western wall, and the ground all three stand on"""
    a=np.radians(23.); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); low=Polygon(POD).buffer(0).difference(Polygon([(-203.5,190.9),(-160.3,232.3),(-200.,290.),(-260.,260.),(-240.,190.)])); all_=[]
    for c in((-191.,227.),(-104.,190.)):
        bx=lambda x0,y0,x1,y1:Polygon([R@np.array(p)+c for p in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]); low=low.difference(bx(-22.,-22.,22.,22.).buffer(1.,join_style=2)); all_+=[bx(-15.6,-15.6,15.6,15.6),*[bx(*sorted((3.*i,22.*i))[:1],*sorted((3.*j,22.*j))[:1],*sorted((3.*i,22.*i))[1:],*sorted((3.*j,22.*j))[1:]) for i in(-1,1) for j in(-1,1)]]
    low=big(low.buffer(-3.,join_style=2).buffer(3.,join_style=2)); return low,big(unary_union([low.buffer(1.1,join_style=2),*all_]))
LOW,STAND=footprints()
def gold(g,lite):
    """two residential towers of bronze and gold glass on a shared base. Each is three squares one inside the other, all with sharp edges: four corner bays below with a dark slot in the middle of every side, four narrower ones above, a flat box on top. The head of every bay is cut off at a slant, lowest at the corner of the tower"""
    G_,B_,DK,WH='bronzeband','bronzegrid','hotelfin','panelwhite'; PW,ST=1.25,3.5; LO,UP,BX=22.,17.3,12.; a=np.radians(23.); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    for k,(cx,cy,foot,plain) in enumerate(((-191.,227.,0.,121.),(-104.,190.,0.,76.))):
        at=lambda u,v:R@np.array([u,v])+(cx,cy); cut3=lambda P,uv,mat:g.add(np.array([(*at(x,y),z) for x,y,z in P]),[list(range(len(P)))],[uv],I[mat],.5)
        def wall(p,q,z0,zp,zq,mat):
            """upright sheet from p to q whose head runs from height zp to zq"""
            l=np.hypot(*(np.array(q)-p))/PW; n=max(1,round(l)); cut3([(*p,z0),(*q,z0),(*q,zq),(*p,zp)],[(0,(z0-foot)/ST),(n,(z0-foot)/ST),(n,(zq-foot)/ST),(0,(zp-foot)/ST)],mat)
        def split(p,q,z0,zp,zq,mat):
            """the same, in bands up to the height where the wall turns plain"""
            m=min(plain,zp-1,zq-1); z0<m and wall(p,q,z0,m,m,mat); wall(p,q,max(z0,m),zp,zq,B_)
        for s in range(4):        # quarter turns: in each the corner bay stands at +u,+v
            T_=np.linalg.matrix_power(np.array([[0,-1],[1,0]]),s); f=lambda x,y:tuple(T_@np.array([x,y],float)); top=lambda x,y:103.+.37*((LO-x)+(LO-y)); c,b=f(LO,LO),3.
            split(f(LO,b),c,-1.,top(LO,b),103.,G_); split(c,f(b,LO),-1.,103.,top(b,LO),G_); wall(f(b,LO),f(b,16.),-1.,top(b,LO),top(b,16.),B_); wall(f(16.,b),f(LO,b),-1.,top(16.,b),top(LO,b),B_)
            cut3([(*f(x,y),top(x,y)) for x,y in((LO,LO),(b,LO),(b,b),(LO,b))],[(0,0),(15,0),(15,6),(0,6)],B_)
            n_=5.3; h=lambda d:122.+.35*d; C,D=f(UP,UP),f(BX,BX); z1,z2=h(UP-n_),130.4
            split(f(UP,n_),C,98.,z1,122.,G_); split(C,f(n_,UP),98.,122.,z1,G_); wall(f(n_,UP),f(n_,15.6),98.,z1,z1+1.8,B_); wall(f(15.6,n_),f(UP,n_),98.,z1+1.8,z1,B_)
            A_,E_=(*f(n_,UP),z1),(*f(UP,n_),z1); I1,I2,DD,CC=(*f(n_,BX),z2),(*f(BX,n_),z2),(*D,z2),(*C,122.)
            for q in((CC,A_,DD),(A_,I1,DD),(CC,DD,E_),(E_,DD,I2)): cut3(q,[(0,0),(8,0),(8,3)],G_)
            # core between the bays, its sloping head and the flat box
            wall(f(5.3,15.6),f(-5.3,15.6),-1.,128.,128.,B_); cut3([(*f(5.3,15.6),128.),(*f(-5.3,15.6),128.),(*f(-5.3,BX),z2),(*f(5.3,BX),z2)],[(0,0),(8,0),(8,2),(0,2)],G_); wall(f(BX,BX),f(-BX,BX),z2,135.2,135.2,G_)
            if lite: continue
            for p,q,zp,zq in((f(LO,b),c,top(LO,b),103.),(c,f(b,LO),103.,top(b,LO))):       # slanting edge of the bay, its thin white uprights and the white panels beside the slot
                W,l=face(at(*p),at(*q)); e=np.array([[0,-.12,zp],[l,-.12,zq]])@W[:3,:3].T+W[:3,3]; bar(g,tuple(e[0]),tuple(e[1]),.26,DK); inner=zp>zq; glaze(g,W,*((0,1.5) if inner else (l-1.5,l)),22.,min(plain-4,101.),'whiteladder',1.5,3.5,-.14); [bump(g,W,x-.07,x+.07,22.,min(plain,100.)-3,.12,WH,cap=False) for x in(l*.36,l*.68)]
            for p,q,zp,zq in((f(UP,n_),C,z1,122.),(C,f(n_,UP),122.,z1)): e=np.array([(*at(*p),zp),(*at(*q),zq)]); bar(g,tuple(e[0]),tuple(e[1]),.24,DK)
        sq=[at(*p) for p in((BX,BX),(-BX,BX),(-BX,-BX),(BX,-BX))]; flat(g,sq,134.5,'sheetgrey'); parapet(g,sq,134.9,DK,.3,.4)
        lite or lathe(g,[(0,135.5),(6.4,135.5),(6.4,135.1)][::-1],20,I['sheetgrey'],c=(cx,cy,0))
    # shared base between the two towers, which come down to the ground beside it: glass with a pale line at every floor, four terraces with brown edges above
    own=LOW; ring=lambda p:np.array(big(p).simplify(.3).exterior.coords)[:-1]; mid=Polygon([(-186.,140.),(-112.,140.),(-112.,250.),(-172.,262.)])
    for k,(p,z0,z1) in enumerate(((own,-1.,23.6),(own.buffer(-2.6,join_style=2),23.6,27.5),(own.buffer(-5.4,join_style=2).intersection(mid),27.5,31.4),(own.buffer(-8.2,join_style=2).intersection(mid),31.4,35.))): block(g,ring(p),z0,z1,'coatedglass',1.3,4.1 if k==0 else 3.9,'tanboard' if k==0 else None,1,None,top='sheetgrey',lite=lite,p=.22); parapet(g,ring(p),z1-.1,'brownpanel' if k<3 else 'umberboard',.8,.4)
    # low vault between the towers, white walls at the ends of the base and, beside the east tower, a recess with a white slab at every floor
    n=7 if lite else 17; t=np.linspace(0,np.pi,n); e=np.array([.93,.37]); m=np.array([-.37,.93]); c=np.array((-147.,197.)); V=np.array([[(*(c+e*np.cos(x)*18.+m*y),34.6+4.2*np.sin(x)) for x in t] for y in(-17.,17.)]); grid(g,V,I['tawnymetal'],uv=np.array([[(y,x*4.5) for x in t] for y in(0,20)]),smooth=True,rnd=.5); [g.add(np.r_[V[i],[(*(c+m*y),34.6)]],[[*(range(n) if i else range(n)[::-1])]],None,I[DK],.5) for i,y in((0,-17.),(1,17.))]
    for p,q,z,d,mat in(((-193.4,200.6),(-203.5,190.9),30.,.4,WH),((-203.5,190.9),(-195.2,182.2),30.,1.4,WH),((-193.2,183.2),(-184.6,177.6),30.,1.4,WH),((-142.1,157.1),(-128.6,158.4),33.,1.2,WH),((-128.6,158.4),(-129.9,163.2),33.,.3,WH),((-119.6,166.6),(-117.3,161.8),36.,.3,WH),((-117.3,161.8),(-110.4,164.4),36.,.5,WH)): W,l=face(p,q); bump(g,W,0 if d>1 else -.3,l,-1.,z,d,mat)
    W,l=face((-129.9,163.2),(-119.6,166.6)); bump(g,W,0,l*.72,-1.,36.,.1,'sheetgrey',cap=False); glaze(g,W,l*.72,l,-1.,36.,'hotelglass',1.5,3.6,-.1); [bump(g,W,0,l*.8,z,z+.7,1.1,WH) for z in np.arange(3.2,36.,7.2 if lite else 3.6)]; W,l=face((-195.,182.9),(-193.,183.6)); bump(g,W,0,l,2.,30.,.2,'brownpanel')
def dark(g,lite):
    """hotel and office block of dark glass with a lit band of shops at their foot, standing on white columns to the south"""
    P=[(344.8,176.1),(366.9,123.9),(338.4,112.),(316.3,164.2)]; block(g,P,24.,126.,'hotelglass',1.5,3.5,'hotelfin',1,'hotelfin',lite=lite,gap=3.,p=.3); A=ccw(np.array(P)); n=len(A)
    for i in range(n):
        W,l=face(A[i],A[(i+1)%n]); south=abs((A[i]+A[(i+1)%n])[1]/2-118)<4
        if south: glaze(g,W,0,l,9.,24.,'coatedglass',1.6,3.,.2); [bump(g,W,0,l,z,z+.5,.5,'sheetgrey') for z in(8.6,13.4,18.2,23.4)]; [bump(g,W,x-.5,x+.5,-1,8.6,.2,'cleanwhite') for x in np.linspace(1.,l-1,6)]; glaze(g,W,0,l,-1,8.6,'hotelglass',1.6,4,5.); [bump(g,W,0,l,z,z+1.1,.16,'hotelfin') for z in np.arange(28.,122.,3.5*(3 if lite else 1))]
        else: glaze(g,W,0,l,-1,24.,'hotelglass',2.,4.); [bump(g,W,0,l,z,z+.5,.35,'hotelfin') for z in(7.,13.,19.,24.)]
    k=int(np.argmax(((A+np.roll(A,-1,0))/2)@np.array([np.cos(np.radians(203.)),np.sin(np.radians(203.))]))); W,l=face(A[k],A[(k+1)%n]); bump(g,W,l*.42,l+.3,52.,66.,1.4,'coatedglass')      # glass lounge that stands out of the side towards the tower
    parapet(g,P,125.6,'hotelfin',2.4,.5); Q=[(397.9,196.2),(414.6,156.1),(383.5,143.3),(366.7,183.4)]; block(g,Q,-1.,130.,'hotelglass',1.5,3.6,'hotelfin',1,None,lite=lite); parapet(g,Q,129.6,'hotelfin',2.,.5); block(g,[(368.6,179.),(375.6,162.2),(354.1,153.6),(347.3,170.4)],-1.,30.,'coatedglass',2.,4.,'hotelfin',1,None,lite=lite)
def west(g,lite):
    """white hotel slab with rounded ends, the department store beside it and the long low roof of the indoor park with its dome"""
    a=np.radians(-38.); u,v=np.array([np.cos(a),np.sin(a)]),np.array([-np.sin(a),np.cos(a)]); c=np.array((-237.,-116.)); t=np.linspace(0,2*np.pi,13 if lite else 33)[:-1]; P=np.array([c+u*27*np.sign(np.cos(x))*abs(np.cos(x))**.55+v*9.5*np.sign(np.sin(x))*abs(np.sin(x))**.75 for x in t]); P=ccw(P); R=np.r_[P,P[:1]]
    curved(g,R,[20.,126.],'panelwhite'); flat(g,P,126.,'sheetgrey'); S=c+(P-c)*.86; curved(g,np.r_[S,S[:1]],[126.,133.],'cleanwhite'); flat(g,S,133.,'paleslab')
    for z in np.arange(27.,118.,3.3*(2 if lite else 1)):
        for s in(1,-1):
            for x in np.linspace(-19.,19.,7 if lite else 15): p=c+u*x+v*s*(9.5*(1-(abs(x)/27)**(2/.55))**.375+.07); d=u*(.62 if not lite else 1.5); q=[(*(p-d),z),(*(p+d),z),(*(p+d),z+1.7),(*(p-d),z+1.7)]; g.add(np.array(q if s<0 else q[::-1]),[[0,1,2,3]],None,I['postdark'],.5)
    for s in(1,-1): e=c+u*s*27.1; W,_=face(e-v*s*1.5,e+v*s*1.5); bump(g,W,0,3.,22.,118.,.25,'postdark')
    D=[(-276.2,3.3),(-251.4,-3.7),(-231.6,-15.),(-215.6,-29.7),(-209.,-38.3),(-199.8,-67.5),(-263.4,-87.3),(-300.1,-68.),(-320.3,-4.8)]; E=ccw(np.array(D)); m=len(E)
    for i in range(m):
        W,l=face(E[i],E[(i+1)%m]); quad(g,W,(0,0,-1),(l,0,-1),(l,0,50.),(0,0,50.),'panelwhite')
        for z in(24.,30.,36.): [bump(g,W,x,x+2.1,z,z+1.8,.06,'postdark') for x in np.arange(3.,l-4,8.6 if lite else 4.3)]
        bump(g,W,2.,max(2.4,l-2),41.5,46.,.1,'inkmetal')
        bump(g,W,0,l,-1,6.,.5,'coatedglass')
    flat(g,E,50.,'paleslab'); parapet(g,E,49.6,'panelwhite',1.4,.4)
    L=[(-199.8,-67.5),(-209.3,-72.2),(-169.6,-91.5),(-153.,-145.),(-165.2,-169.5),(-199.4,-151.4),(-218.,-155.6),(-251.9,-190.9),(-223.9,-182.9),(-181.9,-176.),(-172.1,-205.1),(-210.8,-221.3),(-242.9,-232.9),(-291.2,-240.4),(-334.6,-250.8),(-374.5,-252.6),(-415.,-254.7),(-449.,-255.4),(-449.,-50.8),(-318.7,-9.8),(-303.6,-57.5),(-300.1,-68.),(-263.4,-87.3)]
    q=ccw(np.array(big(Polygon(L).buffer(0)).exterior.coords)[:-1]); m=len(q)
    for i in range(m):
        W,l=face(q[i],q[(i+1)%m]); z=23.; quad(g,W,(0,0,-1),(l,0,-1),(l,0,z),(0,0,z),'panelcast' if q[i][1]<-150 else 'panelwhite')
        if l>7 and q[i][1]<-140: [bump(g,W,x,x+1.7,4.,8.4,.06,'postdark') for x in np.arange(1.4,l-2,8. if lite else 4.)]; [bump(g,W,x,x+1.5,11.5,15.,.06,'postdark') for x in np.arange(1.5,l-2,8. if lite else 4.)]; bump(g,W,0,l,9.4,10.1,.3,'panelwhite'); bump(g,W,0,l,21.4,23.,.5,'panelwhite')
    flat(g,q,23.,'greenroof'); parapet(g,q,22.8,'panelwhite',1.1,.4)
    c=np.array((-318.,-150.)); n=16 if lite else 36; k=5 if lite else 9; r0=52.; A=np.linspace(0,2*np.pi,n+1); F=np.linspace(0,np.pi/2*.98,k); G=np.array([[(*(c+np.array([np.cos(x)*1.25,np.sin(x)*.8])*r0*np.cos(f)),23.+17*np.sin(f)) for x in A] for f in F]); grid(g,G,I['coatedglass'],uv=np.array([[(x/(2*np.pi)*72,f/(np.pi/2)*14) for x in A] for f in F]),smooth=True,rnd=.5,flip=True)
    if not lite: [tube(g,np.array([G[j][i]*[1,1,1]+[0,0,.12] for j in range(k-1)]),.16,'cleanwhite',4,cap=False) for i in range(0,n,2)]; [tube(g,np.array([G[j][i]+[0,0,.1] for i in range(n+1)]),.12,'cleanwhite',4,cap=False) for j in range(1,k-1,2)]
    tube(g,np.array([G[0][i]+[0,0,.3] for i in range(n+1)]),.9,'panelwhite',5,cap=False)
def _city(lite):
    S=H.Scene(); gold(S.g('gold'),lite); dark(S.g('dark'),lite); west(S.g('west'),lite); return S
def city(): F,_,P=centred((0.,40.),_city(False),_city(True),[]); return F,None,P
MAKE=dict(lotteneighbours=city)
