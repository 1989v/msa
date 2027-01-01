"""Neighbours that stand round Lotte World Tower in every view of it: the gold twin towers across the crossing, the dark hotel and office blocks to the east, the white hotel slab and the department store on the other side of the road.
Same frame as lottemall.py. Outlines follow the map; heights and the steps of the roofs were judged from one photograph, so these are background models."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString,Point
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
def gold(g,lite):
    """two residential towers of gold glass: a notched core that rises above lower wings with leaning glass roofs, on a shared base"""
    T_=[[(-219.,212.),(-193.,186.),(-181.,181.),(-168.,188.),(-169.,214.),(-174.,236.),(-184.,252.),(-216.,237.)],[(-128.,217.),(-132.,196.),(-127.,172.),(-116.,166.),(-79.,180.),(-90.,217.),(-112.,227.)]]
    for k,P in enumerate(T_):
        q=Polygon(P); c=np.array(q.centroid.coords[0]); P=ccw(np.array(P)); n=len(P); wing=116.-6*k; core=148.
        block(g,P,20.,wing,'goldglass',1.7,3.5,'ochrebronze',1,None,lite=lite); S=c+(P-c)*.80; R=c+(P-c)*.66; wedge(g,P,S,wing,wing+13,'goldglass'); block(g,S,wing+13,core-9,'goldglass',1.7,3.5,'ochrebronze',1,None,lite=lite); wedge(g,S,R,core-9,core,'goldglass'); flat(g,R,core,'sheetgrey'); parapet(g,R,core-.2,'ochrebronze',1.6,.3)
        for i in range(0,n,2):       # proud bays at every other corner
            a,b=P[i],P[(i+1)%n]; d=(b-a)/np.hypot(*(b-a)); m=np.array([d[1],-d[0]]); l=np.hypot(*(b-a)); e=[a+d*l*.3,a+d*l*.7,a+d*l*.62+m*2.1,a+d*l*.38+m*2.1]; block(g,e,20.,wing+(9 if i%4 else -12),'goldglass',1.5,3.5,'ochrebronze',1,None,'goldglass',lite)
    B=[(-222.,210.),(-195.,182.),(-178.,177.),(-165.,169.5),(-142.,157.),(-128.6,158.4),(-117.,162.),(-75.,178.),(-88.,220.),(-113.,231.),(-132.,221.),(-171.,236.),(-183.,254.),(-220.,240.)]; block(g,B,-1.,20.,'goldglass',2.2,4.2,'ochrebronze',1,None,lite=lite)
    for a,b in(((-176.,175.),(-168.,170.)),((-138.,156.),(-130.,157.))): W,l=face(a,b); bump(g,W,0,l,-1,27.,1.6,'cleanwhite')
def dark(g,lite):
    """hotel and office block of dark glass with a lit band of shops at their foot, standing on white columns to the south"""
    P=[(344.8,176.1),(366.9,123.9),(338.4,112.),(316.3,164.2)]; block(g,P,24.,126.,'coatedglass',1.5,3.5,'inkmetal',1,'inkmetal',lite=lite,gap=1.5,p=.3); A=ccw(np.array(P)); n=len(A)
    for i in range(n):
        W,l=face(A[i],A[(i+1)%n]); south=abs((A[i]+A[(i+1)%n])[1]/2-118)<4
        if south: glaze(g,W,0,l,9.,24.,'milkglass',1.6,3.,.2); [bump(g,W,0,l,z,z+.8,.5,'panelwhite') for z in(8.6,13.4,18.2,23.4)]; [bump(g,W,x-.5,x+.5,-1,8.6,.2,'cleanwhite') for x in np.linspace(1.,l-1,6)]; glaze(g,W,0,l,-1,8.6,'coatedglass',1.6,4,5.); [bump(g,W,0,l,z,z+1.1,.16,'slatepanel') for z in np.arange(28.,122.,3.5*(3 if lite else 1))]
        else: glaze(g,W,0,l,-1,24.,'coatedglass',2.,4.); [bump(g,W,0,l,z,z+.5,.35,'slatepanel') for z in(7.,13.,19.,24.)]
    k=int(np.argmax(((A+np.roll(A,-1,0))/2)@np.array([np.cos(np.radians(203.)),np.sin(np.radians(203.))]))); W,l=face(A[k],A[(k+1)%n]); bump(g,W,l*.42,l+.3,52.,66.,1.4,'stormglass')      # glass lounge that stands out of the side towards the tower
    parapet(g,P,125.6,'inkmetal',2.4,.5); Q=[(397.9,196.2),(414.6,156.1),(383.5,143.3),(366.7,183.4)]; block(g,Q,-1.,130.,'deepglass',1.5,3.6,'slatepanel',1,None,lite=lite); parapet(g,Q,129.6,'inkmetal',2.,.5); block(g,[(368.6,179.),(375.6,162.2),(354.1,153.6),(347.3,170.4)],-1.,30.,'coatedglass',2.,4.,'slatepanel',1,None,lite=lite)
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
