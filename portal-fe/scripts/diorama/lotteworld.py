"""The buildings of Lotte World that stand between Seokchon Lake and the crossing: the white indoor park with its glass barrel roof, the hotel slab, the department store, the theatre, and the bridge to the island with its cone towers.
Plans follow the map; heights, window rows and roofs were read off one photograph from the tower and one from the south-west whose cameras were solved together. Signs and the letters on the roof are left out.
All positions are metres in the frame of the place, x east, y north, z above the pavement at the foot of Lotte World Tower."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString,Point
from kit import *
from parts import I
from masonry import pt,poly,quad,bump,head,ring
from steam import tube
from ddp import ccw
from ddpground import centred
from lottemall import face,glaze,flat,parapet
from magicisland import turn,cone,disc,finialmesh,rails,balustermesh,rect,CL,ST,on
import lottecity
WHITE,RED,CORAL,PANE,JOINT,STONE='panelwhite','leafred','rosecloth','coatedglass','alupanel','precast'
TOP,ROOF=42.4,41.7                                                                # parapet and floor of the green roof
AX=np.array([.955,.296])/np.hypot(.955,.296); NX=np.array([-AX[1],AX[0]])         # along and across the barrel roof
TEETH=[((99.6,-105.),(130.3,-95.5),(4.9,18.4,27.9)),((58.2,-114.6),(98.4,-101.5),(5.7,16.9,28.,39.)),((17.6,-117.),(54.6,-104.9),(5.4,16.1,26.8,37.3)),((-23.9,-119.2),(13.9,-107.1),(5.3,16.1,26.6,37.6)),((-61.6,-120.8),(-26.2,-109.9),(3.,13.4,23.9,34.6))]   # foot of a fold, its other end, windows along it
ARC=[(130.3,-95.5),(130.,-90.6),(130.6,-85.),(131.6,-79.3),(133.3,-70.5),(135.8,-62.8),(139.6,-54.6),(145.,-45.9),(151.1,-36.7),(157.3,-29.6),(163.7,-23.2),(171.8,-16.1)]; ARCWIN=(4.8,14.8,24.7,34.6,44.5)
BACK=[(182.1,65.3),(128.5,48.5),(91.8,67.7),(88.3,78.2),(-83.3,23.8),(-115.,-38.),(-108.2,-65.),(-102.6,-62.5),(-84.8,-117.9),(-79.5,-115.6),(-64.1,-111.3)]
STORE=[(100.2,139.7),(115.7,139.),(129.,136.3),(140.5,132.),(151.1,126.8),(160.3,120.7),(168.7,114.2),(176.4,106.),(182.9,97.5),(189.6,76.5),(192.1,68.3),(182.1,65.3),(128.5,48.5),(91.8,67.7),(88.3,78.2),(73.2,125.9),(71.6,130.9)]
def joints(g,W,l,z0,z1,du=5.35,dv=4.2,p=.045,w=.07):
    """seams of the white panels as thin strips"""
    for x in np.arange(du,l-.8,du): quad(g,W,(x-w/2,-p,z0),(x+w/2,-p,z0),(x+w/2,-p,z1),(x-w/2,-p,z1),JOINT)
    for z in np.arange(z0+dv,z1-1.,dv): quad(g,W,(0,-p,z-w/2),(l,-p,z-w/2),(l,-p,z+w/2),(0,-p,z+w/2),JOINT)
def slot(g,W,x,lite):
    """tall window in a red frame with a pair of red wings over it"""
    z0,z1=13.4,35.2; bump(g,W,x-1.55,x+1.55,z0,z1,.30,RED); quad(g,W,(x-.95,-.33,z0+.7),(x+.95,-.33,z0+.7),(x+.95,-.33,z1-.7),(x-.95,-.33,z1-.7),'parkdark')
    if not lite: quad(g,W,(x-.09,-.37,z0),(x+.09,-.37,z0),(x+.09,-.37,z1),(x-.09,-.37,z1),RED); [quad(g,W,(x-.95,-.37,z-.11),(x+.95,-.37,z-.11),(x+.95,-.37,z+.11),(x-.95,-.37,z+.11),RED) for z in np.arange(z0+2.1,z1-1.,1.55)]
    for s in(-1,1): q=np.array([(x+s*2.8,38.65),(x+s*.2,38.65),(x+s*.32,36.55),(x+s*1.8,36.55)]); poly(g,W,q,-.12,CORAL)
def _hall(lite):
    S=H.Scene(); g=S.g('hall'); south=[]
    for a,b,wins in TEETH: south=[a,b]+south
    P=south+ARC[1:]+BACK; n=len(P); win={(a,b):w for a,b,w in TEETH}
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; W,l=face(a,b); lake=i<len(south)+len(ARC)-1
        quad(g,W,(0,0,12.9),(l,0,12.9),(l,0,TOP),(0,0,TOP),WHITE)
        if lake: quad(g,W,(0,.5,-.6),(l,.5,-.6),(l,.5,12.9),(0,.5,12.9),'stonepanel'); bump(g,W,0,l,12.4,13.1,.14,'beigepaver'); quad(g,W,(0,0,12.4),(0,.5,12.4),(l,.5,12.4),(l,0,12.4),'parksoffit')
        else: quad(g,W,(0,0,-.6),(l,0,-.6),(l,0,12.9),(0,0,12.9),WHITE)
        for x in win.get((a,b),()): slot(g,W,x,lite)
        if lake and l>20:
            for x in np.arange(3.,l-3,6.2): bump(g,W,x,x+4.6,1.2,10.6,.06,'parkdark',y=.5) if not lite else quad(g,W,(x,.4,1.2),(x+4.6,.4,1.2),(x+4.6,.4,10.6),(x,.4,10.6),'parkdark')
        if not lite and l>12: joints(g,W,l,13.1,TOP-.4)
    L=LineString(ARC); s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(ARC),axis=0).T))]
    for u in ARCWIN: a,b=[np.array(L.interpolate(u+e).coords[0]) for e in(-2.9,2.9)]; W,l=face(a,b); W=W.copy(); W[:2,3]-=W[:2,1]*.25; slot(g,W,l/2,lite)
    flat(g,P,ROOF,'greenroof'); parapet(g,ccw(np.array(P,float)),TOP-.1,WHITE,.1,.55)
    for x,y in((-21.,-110.),(20.,-107.),(-52.4,29.),(48.3,60.)): box(g,(x,y,ROOF+.9),(4.6,7.4,1.8),.0 if lite else .1,I['paleaqua'],.5,T=T((0,0,0)) if lite else None)
    # barrel roof: a length of it and two round ends of the same section
    c0=np.array((-67.3,-48.6))+AX*16.; LEN=156.; HW,Z0,RISE=31.2,44.,13.8; R=(HW*HW+RISE*RISE)/(2*RISE); m=12 if lite else 22; f=np.linspace(0,np.arcsin(HW/R),m//2+1); r_=R*np.sin(f); z_=Z0+RISE-R+R*np.cos(f); arcs=R*f
    y=np.r_[-r_[::-1],r_[1:]]; z=np.r_[z_[::-1],z_[1:]]; av=np.r_[-arcs[::-1],arcs[1:]]; k=6 if lite else 24; X=np.linspace(0,LEN,k+1); at=lambda x,v:c0+AX*x+NX*v
    G=np.array([[(*at(x,v),h) for v,h in zip(y,z)] for x in X]); grid(g,G,I[PANE],uv=np.array([[(x/1.65,a/1.5) for a in av] for x in X]),smooth=True,rnd=.5)
    th=np.arctan2(*AX[::-1]); q=16 if lite else 32
    for c,a0 in((at(0,0),th+np.pi/2),(at(LEN,0),th-np.pi/2)):
        A=np.linspace(a0,a0+np.pi,q+1); D=np.array([[(c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,h) for r,h in zip(r_,z_)] for a in A]); U=np.array([[((a-a0)*HW/1.65,s_/1.5) for s_ in arcs] for a in A]); grid(g,D,I[PANE],uv=U,smooth=True,rnd=.5,flip=True)
        for j in range(0,q+1,2 if lite else 1): tube(g,np.array([D[j][i]+[0,0,.10] for i in range(1 if j%4 else 0,len(r_))]),.15,'slatealu',3 if lite else 4,cap=False)
    for x in np.arange(0,LEN+.1,6.5 if lite else 3.25): tube(g,np.array([(*at(x,v),h+.10) for v,h in zip(y,z)]),.17 if not lite else .22,'slatealu',3 if lite else 4,cap=False)
    for j in range(2,len(y)-2,3 if lite else 2): tube(g,np.array([(*at(x,y[j]),z[j]+.10) for x in(0,LEN)]),.09 if not lite else .14,'slatealu',4,cap=False)
    for e in(-1.1,1.1): tube(g,np.array([(*at(x,e),z_[0]+.22) for x in(0,LEN)]),.13,'cleanwhite',4,cap=False)
    a,b=at(0,-1.),at(LEN,-1.); W,l=face(a,b); g.add(np.array([(*at(0,-1),z_[0]+.14),(*at(LEN,-1),z_[0]+.14),(*at(LEN,1),z_[0]+.14),(*at(0,1),z_[0]+.14)]),[[0,1,2,3]],None,I['parksoffit'],.5)
    o=Polygon([at(0,-HW)]+[at(LEN,-HW)]+[at(LEN,0)+np.array([np.cos(a),np.sin(a)])*HW for a in np.linspace(th-np.pi/2,th+np.pi/2,q+1)]+[at(0,0)+np.array([np.cos(a),np.sin(a)])*HW for a in np.linspace(th+np.pi/2,th+1.5*np.pi,q+1)]).buffer(0)
    E=ccw(np.array(o.buffer(.5).simplify(.03).exterior.coords)[:-1]); n=len(E); V=np.r_[np.c_[E,np.full(n,ROOF)],np.c_[E,np.full(n,Z0+.25)]]; g.add(V,[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],None,I['cleanwhite'],.5); F=ccw(np.array(o.buffer(-.4).simplify(.03).exterior.coords)[:-1]); ringtop(g,o.buffer(.5),o.buffer(-.5),Z0+.25,'cleanwhite')
    if not lite: tr=np.array(o.buffer(4.2).simplify(.1).exterior.coords); tube(g,np.c_[tr,np.full(len(tr),ROOF+.22)],.13,'slatealu',4,cap=False)
    return S
def ringtop(g,a,b,z,mat):
    from ddp import fill
    A=np.array(shapely_seg(a,4.)); B=np.array(shapely_seg(b,4.)); q=Polygon(A,[B]); V,t,_=fill(q,[A,B],50.); g.add(np.c_[V,np.full(len(V),z)],t.tolist(),None,I[mat],.5)
def shapely_seg(p,d):
    import shapely
    return np.array(shapely.segmentize(p,d).simplify(.02).exterior.coords)[:-1]
# ---------------------------------------------------------------- hotel
HC=np.array((170.6,9.)); HA=np.radians(110.2); HU=np.array([np.cos(HA),np.sin(HA)]); HV=np.array([-HU[1],HU[0]]); HS,HR,HT=28.4,8.2,130.6
def stadium(a,r,n): t=np.linspace(-np.pi/2,np.pi/2,n+1); q=np.r_[np.c_[a+np.cos(t)*r,np.sin(t)*r],np.c_[-a-np.cos(t)*r,-np.sin(t)*r]]; return HC+q[:,:1]*HU+q[:,1:]*HV
def _hotel(lite):
    S=H.Scene(); g=S.g('hotel'); n=10 if lite else 18; P=ccw(stadium(HS,HR,n)); m=len(P); s=np.r_[0,np.cumsum(np.hypot(*(np.roll(P,-1,0)-P).T))]; Q=np.r_[P,P[:1]]
    G=np.array([[(*p,z) for p in Q] for z in(0.,HT)]); grid(g,G,I[WHITE],uv=np.array([[(u,z) for u in s] for z in(0.,HT)]),smooth=False,rnd=.5,flip=True)
    for e in(-1,1):       # the two long fronts
        a,b=HC-HU*HS*e*-1+HV*HR*e,HC+HU*HS*e*-1+HV*HR*e; W,l=face(a,b); x0=(l-45.1)/2; X=x0+np.arange(12)*4.1
        for j in range(25):
            z=30.2+3.27*j
            for x in X:
                if not lite: quad(g,W,(x-1.15,-.05,z-.85),(x+1.15,-.05,z-.85),(x+1.15,-.05,z+.95),(x-1.15,-.05,z+.95),'leafred')
                quad(g,W,(x-.95,-.09,z-.65),(x+.95,-.09,z-.65),(x+.95,-.09,z+.75),(x-.95,-.09,z+.75),'parkdark')
        for i in range(6): c=x0+2.05+8.2*i; quad(g,W,(c-3.35,-.06,118.2),(c+3.35,-.06,118.2),(c+3.35,-.06,124.4),(c-3.35,-.06,124.4),'slatepanel'); quad(g,W,(c-3.3,-.06,114.4),(c+3.3,-.06,114.4),(c+3.3,-.06,116.),(c-3.3,-.06,116.),'parkdark')
        for i in range(7):
            x=x0-2.05+8.2*i
            if not lite: quad(g,W,(x-.06,-.04,28.),(x+.06,-.04,28.),(x+.06,-.04,118.),(x-.06,-.04,118.),JOINT); bump(g,W,x-.22,x+.22,117.,124.6,.45,'inkmetal')
            for d in((0,),) if lite else ((-2.,),(0,),(2.,)): A=W[:3,:3]@np.array([x,-.35,124.4])+W[:3,3]; B_=W[:3,:3]@np.array([x+d[0],-1.25,HT-.1])+W[:3,3]; tube(g,np.array([A,B_]),.15,'inkmetal',4,cap=False)
        if not lite: [quad(g,W,(0,-.03,z-.035),(l,-.03,z-.035),(l,-.03,z+.035),(0,-.03,z+.035),JOINT) for z in np.arange(31.8,128.,3.27)]
    for e in(-1,1):       # round ends with one dark upright slot
        W=frame(( *(HC+HU*e*(HS+HR)),0),(*(HV*e),0),(*(-HU*e),0),(0,0,1)); quad(g,W,(-1.05,-.10,24.),(1.05,-.10,24.),(1.05,-.10,123.8),(-1.05,-.10,123.8),'parkdark')
        if not lite: [quad(g,W,(-1.05,-.14,z-.09),(1.05,-.14,z-.09),(1.05,-.14,z+.09),(-1.05,-.14,z+.09),JOINT) for z in np.arange(27.,123.,3.27)]
        for t in np.radians([-62,-38,-14,14,38,62]) if not lite else (): p=HC+HU*e*HS+(HU*e*np.cos(t)+HV*np.sin(t))*(HR+.03); o=HU*e*np.cos(t)+HV*np.sin(t); tube(g,np.array([(*p,24.),(*p,HT)]),.05,JOINT,4,cap=False)
    O_=stadium(HS,HR+1.3,n); flat(g,O_,HT+.35,'alupanel'); flat(g,O_,HT-.05,'alupanel',False); E=ccw(O_); k=len(E); g.add(np.r_[np.c_[E,np.full(k,HT-.05)],np.c_[E,np.full(k,HT+.35)]],[[i,(i+1)%k,(i+1)%k+k,i+k] for i in range(k)],None,I['alupanel'],.5)
    K=stadium(HS-2.,HR-1.5,n); parapet(g,ccw(K),HT+.4,'cleanwhite',3.3,.4); flat(g,K,HT+.9,'greenroof')
    a=[HC+HU*u+HV*v for u,v in((-12.,-6.3),(15.,-6.3),(15.,6.3),(-12.,6.3))]; flat(g,a,HT+4.2,'greenroof'); E=ccw(np.array(a)); g.add(np.r_[np.c_[E,np.full(4,HT+3.4)],np.c_[E,np.full(4,HT+4.2)]],[[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)],None,I['cleanwhite'],.5)
    t=np.linspace(0,2*np.pi,25); h=HC-HU*3.; tube(g,np.c_[h[0]+np.cos(t)*4.6,h[1]+np.sin(t)*4.6,np.full(25,HT+4.2)],.28,'cleanwhite',4,cap=False)
    for e in(-1,1):       # white shells at the two ends of the roof
        c=HC+HU*e*(HS-1.); turn(g,c,[(6.,HT+.4),(6.7,HT+3.2),(7.1,HT+6.2),(6.8,HT+6.6),(6.2,HT+6.2)],'cleanwhite',8 if lite else 14,np.arctan2(*(HU*e)[::-1])-1.25,np.arctan2(*(HU*e)[::-1])+1.25)
    return S
# ---------------------------------------------------------------- department store and the lower blocks round it
def _store(lite):
    S=H.Scene(); g=S.g('store')
    def mass(P,z1,mat=WHITE,roof='paleslab',z0=-.6,rim=1.1,seam=True):
        P=ccw(np.array(P,float)); n=len(P)
        for i in range(n):
            W,l=face(P[i],P[(i+1)%n]); quad(g,W,(0,0,z0),(l,0,z0),(l,0,z1),(0,0,z1),mat)
            if seam and not lite and l>6: joints(g,W,l,max(z0,2.),z1-.3,5.,4.2)
        flat(g,P,z1-rim*.6,roof); parapet(g,P,z1,mat,.1,.5); return P
    P=mass(STORE,72.6)
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]; W,l=face(a,b)
        if l<30: continue
        quad(g,W,(4.,-.07,64.5),(l-4,-.07,64.5),(l-4,-.07,69.5),(4.,-.07,69.5),'parkdark')
        for z in(47.,51.5,56.,60.5): [quad(g,W,(x,-.07,z),(x+2.3,-.07,z),(x+2.3,-.07,z+1.9),(x,-.07,z+1.9),'parkdark') for x in np.arange(4.,l-6,9.6 if lite else 4.8)]
    for a,b in(((93.,71.),(126.,53.5)),((131.,53.),(178.,67.5))):       # cooling towers along the edge of its roof
        a,b=np.array(a),np.array(b); k=8
        for i in range(k): c=a+(b-a)*(i+.5)/k; box(g,(*c,74.2),(3.8,3.8,3.6),0,I['cleanwhite'],.5); disc(g,c,1.5,76.05,'slatepanel',8 if lite else 12)
    mass([(-163.9,54.),(-144.7,61.5),(-121.7,67.1),(-107.2,69.6),(-84.,76.8),(-96.,36.),(-120.,26.),(-165.5,18.)],51.)
    mass([(-84.,76.8),(73.2,125.9),(88.3,78.2),(-83.3,23.8)],36.,seam=False)
    for x,y,a,b,h in((-50,52,30,16,5.),(-8,62,22,20,7.),(32,78,26,10,3.),(50,98,22,12,6.)): box(g,(x,y,36+h/2),(a,b,h),0,I['paleslab'],.5,T=T((0,0,0)))
    # blue terrace with a small glass vault, and the glazed hall at the west end
    mass([(-168.5,-6.9),(-125.3,6.7),(-115.,-38.),(-108.2,-65.),(-145.,-77.7),(-149.2,-67.4),(-161.4,-58.8),(-168.1,-43.5),(-163.,-23.8)],37.,roof='skycloth',seam=False)
    a,b=np.array((-133.5,-54.)),np.array((-143.5,-25.)); d=(b-a)/np.hypot(*(b-a)); v=np.array([-d[1],d[0]]); m=8 if lite else 14; r=9.; fi=np.linspace(0,np.pi,m+1)
    X=np.array([[(*(c-v*np.cos(f)*r),36.3+5.2*np.sin(f)) for f in fi] for c in(a,b)]); grid(g,X,I[PANE],uv=np.array([[(u,f*r/1.6) for f in fi] for u in(0,19.)]),smooth=True,rnd=.5,flip=True)
    for c,e in((a,-1),(b,1)): A=np.linspace(-np.pi/2,np.pi/2,m+1); w=np.linspace(0,np.pi/2,5); D=np.array([[(*(c+(d*e*np.cos(t)+v*np.sin(t))*r*np.cos(k)),36.3+5.2*np.sin(k)) for k in w] for t in A]); grid(g,D,I[PANE],uv=np.array([[(t*r/1.6,k*5) for k in w] for t in A]),smooth=True,rnd=.5,flip=e>0)
    Q=[(-102.6,-62.5),(-84.8,-117.9),(-94.7,-121.9),(-108.5,-119.4),(-121.2,-113.7),(-131.,-103.),(-138.,-90.),(-145.,-77.)]; R=mass(Q,46.,roof='aquaglass',seam=False); k=len(R)
    for i in range(k):
        W,l=face(R[i],R[(i+1)%k]); front=max(R[i][0],R[(i+1)%k][0])>-95 and l>50
        if front: quad(g,W,(0,0,42.),(l,0,42.),(l,0,54.4),(0,0,54.4),WHITE); quad(g,W@np.diag([-1,-1,1,1.]),(-l,-.5,46.),(0,-.5,46.),(0,-.5,54.4),(-l,-.5,54.4),WHITE); joints(g,W,l,42.6,54.) if not lite else None; bump(g,W,0,l,54.4,54.6,.0,WHITE,y=.25)
        else: glaze(g,W,0,l,46.,53.,'tealglass',3.,3.5)
        for x in np.linspace(.4,l-.4,max(2,round(l/(9 if lite else 4.5)))): bump(g,W,x-.14,x+.14,46.,54.,.28,'cleanwhite')
        bump(g,W,0,l,53.,54.,.3,'cleanwhite') if not front else None
    # white block on the corner of the crossing, its upper part standing out over the pavement
    mass([(182.1,65.3),(182.7,63.6),(222.4,44.2),(239.,-9.2),(226.7,-33.8),(208.9,-24.6),(189.5,-14.5),(180.,-16.)],32.6,roof='greenroof',z0=13.5)
    c=ccw(np.array(Polygon([(182.1,65.3),(222.4,44.2),(239.,-9.2),(226.7,-33.8),(208.9,-24.6),(189.5,-14.5)]).buffer(-2.4,join_style=2).exterior.coords)[:-1])
    for i in range(len(c)): W,l=face(c[i],c[(i+1)%len(c)]); glaze(g,W,0,l,-.6,13.6,'parkdark',2.4,4.5); [bump(g,W,x-.4,x+.4,-.6,13.6,.5,'rawgranite') for x in np.arange(1.,l,9.)]
    flat(g,[(182.1,65.3),(182.7,63.6),(222.4,44.2),(239.,-9.2),(226.7,-33.8),(208.9,-24.6),(189.5,-14.5),(180.,-16.)],13.5,'parksoffit',False)
    W,l=face((208.9,-24.6),(226.7,-33.8)); bump(g,W,l*.30,l*.62,13.8,29.5,.05,'slatepanel'); W,l=face((226.7,-33.8),(239.,-9.2)); bump(g,W,l*.5,l*.5+.8,15.,29.5,.05,'slatepanel')
    box(g,(0,0,35.2),(13.,16.,5.4),0,I['cleanwhite'],.5,T=T((225.,-6.,0),rz=-.45)); box(g,(0,0,38.),(13.4,16.4,.3),0,I['skycloth'],.5,T=T((225.,-6.,0),rz=-.45))
    return S
# ---------------------------------------------------------------- theatre
TE=np.array([.948,.319]); TN=np.array([-.319,.948])
def _theatre(lite):
    S=H.Scene(); g=S.g('theatre'); D='parkdark'
    def mass(P,z1,roof='sheetgrey',rim=.9,cor=()):
        P=ccw(np.array(P,float)); n=len(P)
        for i in range(n):
            W,l=face(P[i],P[(i+1)%n]); quad(g,W,(0,0,-.6),(l,0,-.6),(l,0,z1),(0,0,z1),STONE)
            for z,h,p in cor: bump(g,W,-p*.6,l+p*.6,z,z+h,p,STONE)
        flat(g,P,z1-rim,roof); parapet(g,P,z1,STONE,.1,.45)
    def arch(W,x,s,w,t,rise,fine=True,blind=False,y=0.):
        h=head(w,t-rise,rise,8 if not lite else 5); q=np.r_[[(-w/2,s),(w/2,s)],h]+[x,0]; poly(g,W,q,y-.06,STONE if blind else D)
        if lite: return
        ring(g,W,x,t-(w*w/4+rise*rise)/(2*rise),(w*w/4+rise*rise)/(2*rise),(w*w/4+rise*rise)/(2*rise)+.35,-np.degrees(np.arcsin(min(1,w/2/((w*w/4+rise*rise)/(2*rise))))),np.degrees(np.arcsin(min(1,w/2/((w*w/4+rise*rise)/(2*rise))))),6,[STONE],.22,y); [bump(g,W,x+e*(w/2+.17)-.17,x+e*(w/2+.17)+.17,s,t-rise,.20,STONE,y) for e in(-1,1)]; bump(g,W,x-w/2-.4,x+w/2+.4,s-.3,s,.28,STONE,y)
        if not blind: [bump(g,W,x+e*w/6-.05,x+e*w/6+.05,s,t-rise*.25,.09,'inkmetal',y-.04) for e in(-1,1)]; [bump(g,W,x-w/2,x+w/2,z-.05,z+.05,.09,'inkmetal',y-.04) for z in np.linspace(s,t-rise,4)[1:]]
    mass([(165.,-93.5),(183.1,-87.4),(168.7,-45.6),(150.8,-51.3)],43.6)
    mass([(149.,-97.5),(165.,-93.3),(151.5,-51.5),(139.,-55.),(137.3,-60.)],40.8,'paleslab',cor=((38.5,.5,.45),(32.5,.5,.35),(24.5,.5,.35),(12.,.5,.3)))
    W,l=face((165.,-93.5),(183.1,-87.4))       # tall front with a great blind arch
    for x in(2.,4.7,14.4,17.1): bump(g,W,x-.75,x+.75,-.6,33.2,.42,STONE); bump(g,W,x-.95,x+.95,33.2,34.1,.62,STONE)
    for a,b in((.7,6.),(13.1,18.4)): bump(g,W,a,b,34.1,35.1,.85,STONE)
    half,rise=7.4,5.2; r=(half*half+rise*rise)/(2*rise); an=np.degrees(np.arcsin(half/r)); ring(g,W,9.55,35.1+rise-r,r,r+1.1,-an,an,10 if lite else 18,[STONE],.55); bump(g,W,5.9,13.2,16.,33.6,.18,STONE); quad(g,W,(6.5,-.24,16.6),(12.6,-.24,16.6),(12.6,-.24,33.),(6.5,-.24,33.),'panelivory'); bump(g,W,-.3,l+.3,42.6,43.6,.4,STONE)
    W,l=face((149.,-97.5),(165.,-93.3))
    for z,h in((33.3,3.),(28.9,2.7),(24.9,2.3),(20.,2.5),(15.,2.5)): bump(g,W,10.2,12.,z-.25,z+h+.25,.14,STONE) if not lite else None; quad(g,W,(10.4,-.2,z),(11.8,-.2,z),(11.8,-.2,z+h),(10.4,-.2,z+h),D)
    for x in(1.2,4.4,7.6,13.6): [bump(g,W,x-.3,x+.3,a,b,.16,STONE) for a,b in((33.,38.5),(25.,32.5),(12.5,24.5))]
    W,l=face((137.3,-60.),(149.,-97.5))
    for x in np.arange(3.,l-2,4.6):
        for z,h in((34.,2.8),(28.,2.8),(20.,2.6),(15.,2.6)): quad(g,W,(x,-.08,z),(x+1.5,-.08,z),(x+1.5,-.08,z+h),(x,-.08,z+h),D)
    for i in range(6 if not lite else 3): p=np.array((150.5,-91.))+TN*i*(4.6 if not lite else 9.)+TE*((i%2)*1.2); box(g,(0,0,42.1),(5.4,3.4 if not lite else 7.,3.2),0,I['slatepanel'],.5,T=T((*p,0),rz=.32)); [disc(g,p+TE*e,1.1,43.75,'cleanwhite',10) for e in(-1.3,1.3)] if not lite else None
    # hall for the audience: a lower storey with arched windows and a set-back upper one
    low=[(184.,-82.1),(220.,-70.),(208.4,-37.6),(172.,-46.)]; up=[(183.,-78.4),(215.2,-67.6),(206.6,-42.),(171.5,-51.5)]; mass(low,27.5,cor=((25.8,.7,.55),(23.9,.25,.2),(16.2,.6,.4),(12.2,.5,.3))); mass(up,35.6,cor=((34.3,.6,.5),(28.2,.4,.3)))
    for a,b,nw,ends in((low[0],low[1],5,True),(low[1],low[2],5,False)):
        W,l=face(a,b); st=6.28 if ends else l/5
        for i in range(nw):
            x=(l-3.1-st*(nw-i)) if ends else st*(i+.5); arch(W,x,17.6,3.,23.7,1.5)
            if not ends: arch(W,x,1.,3.2,10.4,1.6)
            for e in(-1,1) if not lite else (): bump(g,W,x+e*st*.5-.45,x+e*st*.5+.45,12.7,25.8,.24,STONE)
        if ends: bump(g,W,l-4.7,l-1.5,17.6,23.2,.06,D); [arch(W,l-3.1-st*i,3.,3.,10.,1.4) for i in range(0,6)]
    for a,b,nb in((up[0],up[1],5),(up[1],up[2],4)):
        W,l=face(a,b); st=l/nb
        for i in range(nb): arch(W,st*(i+.5),28.9,st*.62,33.6,1.9,blind=True)
        for i in range(nb+1): x=min(max(st*i,.5),l-.5); bump(g,W,x-.42,x+.42,28.6,34.3,.34,STONE); bump(g,W,x-.6,x+.6,35.6,37.1,.3,STONE,y=.3)
        x=l*.42 if nb==5 else l*.5; h=head(8.2,38.2,2.2,8); q=np.r_[[(-4.1,35.6),(4.1,35.6)],h]+[x,0]; poly(g,W,q,-.3,STONE); poly(g,W@frame((0,1.2,0),(-1,0,0),(0,-1,0),(0,0,1)),np.c_[-q[:,0],q[:,1]],0.,STONE)
        for u,v in zip(h[:-1],h[1:]): g.add(np.array([(x+u[0],-.55,u[1]+.3),(x+v[0],-.55,v[1]+.3),(x+v[0],1.3,v[1]+.3),(x+u[0],1.3,u[1]+.3)])@W[:3,:3].T+W[:3,3],[[3,2,1,0],[0,1,2,3]],None,I[STONE],.5); g.add(np.array([(x+u[0],-.55,u[1]-.2),(x+v[0],-.55,v[1]-.2),(x+v[0],-.55,v[1]+.3),(x+u[0],-.55,u[1]+.3)])@W[:3,:3].T+W[:3,3],[[1,0,3,2]],None,I[STONE],.5)
        for e in(-1,1): bump(g,W,x+e*5.6-.9,x+e*5.6+.9,35.6,37.9,.3,STONE,y=.5)
    if not lite:
        S.BL=[]; P=np.array([(184.6,-81.4),(219.4,-69.6),(208.2,-38.4)]); rails(S.BL,g,P,27.5,h=1.,pitch=.7); Q=np.array([(183.4,-77.9),(214.6,-67.3),(206.4,-42.4)]); rails(S.BL,g,Q,35.6,h=1.1,pitch=.7); S.lib['isle_baluster']=('m',balustermesh()); S.put('isle_baluster',S.BL); del S.BL
    return S
# ---------------------------------------------------------------- bridge to the island
OUT2,IN2=[(139.9,-196.4),(148.8,-191.4)],[(149.9,-213.9),(158.9,-208.4)]
def _bridge(lite):
    S=H.Scene(); g=S.g('bridge'); S.BL=[]; RT='patchshingle'; fine=not lite
    def band(C,w,zt,zb,mat,top='rosestone',rail=True,cap=1.1):
        """deck along a plan line: paving, side walls down to zb, parapets"""
        C=np.array(C,float); d=np.gradient(C,axis=0); d/=np.hypot(*d.T)[:,None]; N=np.c_[-d[:,1],d[:,0]]; L,R=C+N*w/2,C-N*w/2; s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; zt,zb=np.broadcast_to(zt,len(C)).astype(float),np.broadcast_to(zb,len(C)).astype(float)
        st=lambda A,za,B_,zb_,m,f=False: grid(g,np.stack([np.c_[A,za],np.c_[B_,zb_]],1),I[m],smooth=False,rnd=.5,flip=f)
        st(L,zt,R,zt,top,True); st(L,zb,R,zb,mat)
        for A,f in((L,True),(R,False)): st(A,zb,A,zt+(cap if rail else 0),mat,f)
        if rail:
            for A,e in((L,-1),(R,1)): B_=A+N*e*.35; st(A,zt+cap,B_,zt+cap,ST if mat!=ST else CL,e<0); st(B_,zt,B_,zt+cap,mat,e<0)
        return L,R,N
    u=np.linspace(0,1,13 if fine else 7); a,b=np.array((141.6,-187.6)),np.array((175.3,-246.2)); C=a+(b-a)*u[:,None]; z=.6-2.6*np.clip((u-.42)/.58,0,1)**1.5; arch=np.where(u>.42,-2.6-3.6*np.abs((u-.71)/.29)**2.2,-5.); band(C,9.,z,np.minimum(arch,z-.7),ST,'sandpaver',cap=1.15)
    c=lambda p:np.array(p,float)
    for p in IN2:        # bastions with a cone tower, near the island
        p=c(p); turn(g,p,[(1.3,-6.6),(1.3,-4.4),(3.,-2.2),(3.2,-2.),(3.2,1.3),(3.35,1.3),(3.35,1.75),(2.8,1.75),(2.8,.5)],ST,12 if lite else 24); turn(g,p,[(2.05,.3),(2.05,4.9)],ST,12 if lite else 20); cone(g,p,2.65,5.2,10.8,RT,14 if lite else 26,bell=.52)
    for p in OUT2:       # taller pair that carries the round balcony
        p=c(p); turn(g,p,[(2.45,-.6),(2.45,.3),(2.1,.5),(2.1,11.6)],ST,12 if lite else 20); cone(g,p,2.6,11.9,17.3,RT,14 if lite else 26,bell=.52); [bump(g,on(p,2.1,t),-.35,.35,8.3,10.,.06,'parkdark') for t in np.radians([-120,-30,60,150])] if fine else None
    for p,zt in [(p,10.8) for p in IN2]+[(p,17.3) for p in OUT2]: S.put('lw_finial' if fine else 'lw_finial_far',[T((*p,zt-.15),s=(.95,.95,.62))])
    # upper walk: from the covered bridge over the road down to the balcony
    D=np.array([(117.,-154.5),(122.,-162.),(128.5,-172.),(135.2,-182.5),(141.5,-191.5)]); zu=np.array([9.6,9.,8.1,7.1,6.5]); band(D,8.6,zu,zu-1.5,ST,'sandpaver'); mid=(c(OUT2[0])+c(OUT2[1]))/2; dr=c(IN2[0])+c(IN2[1])-c(OUT2[0])-c(OUT2[1]); th=np.arctan2(dr[1],dr[0]); turn(g,mid,[(4.6,4.9),(5.5,4.9),(5.5,7.55),(5.15,7.55),(5.15,6.5)],CL,12 if lite else 24,th-1.5,th+1.5); t=np.linspace(th-1.5,th+1.5,15); flat(g,np.r_[np.c_[mid[0]+np.cos(t)*5.4,mid[1]+np.sin(t)*5.4]],6.5,'sandpaver'); flat(g,np.r_[np.c_[mid[0]+np.cos(t)*5.4,mid[1]+np.sin(t)*5.4]],4.95,CL,False)
    for q in np.radians([-50,0,50]): p=mid+np.array([np.cos(th+q),np.sin(th+q)])*4.7; turn(g,p,[(.34,.3),(.28,.7),(.25,4.3),(.42,4.9)],CL,8)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(D,axis=0).T))]
    for v in np.arange(5.,s[-1]-6,7.5): p=np.array([np.interp(v,s,D[:,i]) for i in(0,1)]); h=np.interp(v,s,zu)-1.5; e=D[3]-D[1]; n=np.array([-e[1],e[0]])/np.hypot(*e); [turn(g,p+n*k*3.,[(.75,-1.),(.6,h-.8),(1.1,h)],ST,8 if lite else 12) for k in(-1,1)]
    # glass vault over the road
    A,B=c((117.,-154.5)),c((110.3,-102.4)); d=(B-A)/np.hypot(*(B-A)); n=np.array([-d[1],d[0]]); L=np.hypot(*(B-A)); W=frame((*A,0),(*d,0),(*n,0),(0,0,1)); hw,zs,ri=6.1,18.9,3.7; r=(hw*hw+ri*ri)/(2*ri); f=np.linspace(-np.arcsin(hw/r),np.arcsin(hw/r),9 if lite else 17); y,zz=np.sin(f)*r,zs+ri-r+np.cos(f)*r; X=np.linspace(0,L,9); G=np.array([[(*(A+d*x+n*v),h) for v,h in zip(y,zz)] for x in X]); grid(g,G,I['vaultglass'],uv=np.array([[(x/2.1,a*r/1.5) for a in f] for x in X]),smooth=True,rnd=.5)
    for x in X: tube(g,np.array([(*(A+d*x+n*v),h+.08) for v,h in zip(y,zz)]),.16 if 0<x<L-.1 else .34,'cleanwhite',4,cap=False)
    for e in(-1,1):
        for z0,z1,m,p in((16.,18.9,'silverpanel',0.),(10.2,11.2,'beigepaver',.05),(14.6,16.,'beigepaver',.05)): box(g,(L/2,e*(hw+p),(z0+z1)/2),(L,.25,z1-z0),0,I[m],.5,T=W)
        for x in np.linspace(.3,L-.3,8 if lite else 16): box(g,(x,e*hw,12.9),(.3,.3,3.5),0,I['beigepaver'],.5,T=W)
    box(g,(L/2,0,9.9),(L,2*hw,.9),0,I['beigepaver'],.5,T=W); box(g,(L/2,0,15.4),(L,2*hw-.3,.5),0,I['alupanel'],.5,T=W)
    for x in(.16*L,.80*L): [turn(g,A+d*x+n*k*3.4,[(.7,-.6),(.7,9.5)],'rawgranite',8 if lite else 14) for k in(-1,1)]
    # the two smaller bridges east and west of it
    for P,w in((((101.5,-219.7),(119.1,-247.)),4.6),(((182.7,-165.5),(199.5,-197.6)),4.6)): a,b=c(P[0]),c(P[1]); C=a+(b-a)*u[:,None]; z=-1.9+1.5*(1-(2*u-1)**2); band(C,w,z,np.minimum(-2.9-3.4*np.abs(2*u-1)**2.4+.9,z-.5),CL,'pavesand',cap=.95)
    if fine:
        for v in np.arange(.06,.97,.13): p=a_=np.array((141.6,-187.6))+(np.array((175.3,-246.2))-np.array((141.6,-187.6)))*v; e=np.array((33.7,-58.6))/67.6; n=np.array([-e[1],e[0]]); z=.6-2.6*max(0,(v-.42)/.58)**1.5; [S.put('lw_lamp',[T((*(p+n*k*3.7),z))]) for k in(-1,1)]
        S.lib['lw_lamp']=('m',lantern()); S.lib['lw_finial']=('m',finialmesh(True))
    else: S.lib['lw_finial_far']=('m',finialmesh(False))
    del S.BL; return S
def lantern():
    """black iron post with a ring of four lanterns and one on top"""
    m=M(); turn(m,(0,0),[(.20,0),(.20,.25),(.10,.45),(.06,.9),(.055,3.5)],'inkmetal',6)
    for k,(x,y,z) in enumerate([(.5,0,3.15),(-.5,0,3.15),(0,.5,3.15),(0,-.5,3.15),(0,0,3.6)]):
        if k<4: tube(m,np.array([(0,0,2.9),(x*.6,y*.6,2.85),(x,y,3.1)]),.025,'inkmetal',4,cap=False)
        turn(m,(x,y),[(.08,z),(.17,z+.42)],'lampglass',6); turn(m,(x,y),[(.21,z+.42),(.02,z+.66)],'inkmetal',6)
    return m
def _far_(lite):
    S=H.Scene(); g=S.g('gold'); lottecity.gold(g,lite); lottecity.dark(S.g('dark'),lite); return S
def made(c,f,parts): return lambda:centred(c,f(True),f(False),parts)
MAKE=dict(lwhall=made((20.,-40.),_hall,[pt('lwroof',20.,-52.,56.,(.1,-.7,.7)),pt('lwfront',78.,-109.5,36.)]),lwhotel=made((170.6,9.),_hotel,[]),lwstore=made((60.,20.),_store,[]),lwtheatre=made((180.,-66.),_theatre,[pt('lwtheatre',196.,-78.5,26.5)]),lwbridge=made((142.,-180.),_bridge,[pt('lwbridge',160.,-226.,.5,(-1.,0,0)),pt('lwbalcony',146.,-196.,8.,(.4,-.9,0))]),lwtwins=made((0.,40.),_far_,[]))
