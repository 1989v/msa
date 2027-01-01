"""The buildings of Lotte World that stand between Seokchon Lake and the crossing: the white indoor park with its glass barrel roof, the hotel slab, the department store, the theatre, the bridge to the island with its cone towers, and the tented open-air theatre in the park.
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
from magicisland import turn,cone,disc,finialmesh,rails,balustermesh,battle,rect,CL,ST,on,Fr
import lottecity
WHITE,RED,CORAL,PANE,JOINT,STONE,GREEN='panelwhite','arenared','arenacoral','arenaglass','alupanel','theatrestone','arenagreen'
TOP,ROOF=42.4,41.7                                                                # parapet and floor of the green roof
AX=np.array([.955,.296])/np.hypot(.955,.296); NX=np.array([-AX[1],AX[0]])         # along and across the barrel roof
TEETH=[((99.6,-105.),(130.3,-95.5),(4.9,18.1,27.8)),((58.2,-114.6),(98.4,-101.5),(4.9,15.7,26.6,37.4)),((17.6,-117.),(54.6,-104.9),(4.6,14.7,24.9,35.2)),((-23.9,-119.2),(13.9,-107.1),(4.6,14.7,24.9,35.)),((-61.6,-120.8),(-26.2,-109.9),(2.6,12.6,22.8,33.))]   # foot of a fold, its other end, windows along it
ARC=[(130.3,-95.5),(130.,-90.6),(130.6,-85.),(131.6,-79.3),(133.3,-70.5),(135.8,-62.8),(139.6,-54.6),(145.,-45.9),(151.1,-36.7),(157.3,-29.6),(163.7,-23.2),(171.8,-16.1)]; ARCWIN=(4.8,14.8,24.7,34.6,44.5)
BACK=[(182.1,65.3),(128.5,48.5),(91.8,67.7),(88.3,78.2),(-83.3,23.8),(-115.,-38.),(-108.2,-65.),(-102.6,-62.5),(-84.8,-117.9),(-79.5,-115.6),(-64.1,-111.3)]
STORE=[(100.2,139.7),(115.7,139.),(129.,136.3),(140.5,132.),(151.1,126.8),(160.3,120.7),(168.7,114.2),(176.4,106.),(182.9,97.5),(189.6,76.5),(192.1,68.3),(182.1,65.3),(128.5,48.5),(91.8,67.7),(88.3,78.2),(73.2,125.9),(71.6,130.9)]
def joints(g,W,l,z0,z1,du=5.35,dv=4.2,p=.045,w=.07):
    """seams of the white panels as thin strips"""
    for x in np.arange(du,l-.8,du): quad(g,W,(x-w/2,-p,z0),(x+w/2,-p,z0),(x+w/2,-p,z1),(x-w/2,-p,z1),JOINT)
    for z in np.arange(z0+dv,z1-1.,dv): quad(g,W,(0,-p,z-w/2),(l,-p,z-w/2),(l,-p,z+w/2),(0,-p,z+w/2),JOINT)
def slot(g,W,x,lite):
    """tall window in a red frame with a pair of red wings over it"""
    z0,z1=13.4,35.2; bump(g,W,x-1.5,x+1.5,z0,z1,.30,RED); [quad(g,W,(x+e*.72-.33,-.33,z0+.4),(x+e*.72+.33,-.33,z0+.4),(x+e*.72+.33,-.33,z1-.4),(x+e*.72-.33,-.33,z1-.4),'parksoffit') for e in(-1,1)]
    if not lite: [quad(g,W,(x-1.1,-.36,z-.05),(x+1.1,-.36,z-.05),(x+1.1,-.36,z+.05),(x-1.1,-.36,z+.05),RED) for z in np.arange(z0+1.4,z1-.6,1.02)]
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
            for x in np.arange(3.,l-3,6.2): bump(g,W,x,x+4.6,6.2,11.4,.06,'parkdark',y=.5) if not lite else quad(g,W,(x,.4,6.2),(x+4.6,.4,6.2),(x+4.6,.4,11.4),(x,.4,11.4),'parkdark')
        if not lite and l>12: joints(g,W,l,13.1,TOP-.4)
    for i in range(0,len(south)-2,2):       # low down the next fold runs on across the recess, its edge cut at a slant
        W,l=face(south[i+2],south[i+3]); u_,h_=9.6,10.6; poly(g,W,[(-u_,12.9),(0,12.9),(0,12.9+h_)],0.,WHITE); g.add(np.array([(0,0,12.9+h_),(-u_,0,12.9),(-u_,4.2,12.9),(0,4.2,12.9+h_)])@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,1,0]],None,I[WHITE],.5)
    L=LineString(ARC); s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(ARC),axis=0).T))]
    for u in ARCWIN: a,b=[np.array(L.interpolate(u+e).coords[0]) for e in(-2.9,2.9)]; W,l=face(a,b); W=W.copy(); W[:2,3]-=W[:2,1]*.25; slot(g,W,l/2,lite)
    flat(g,P,ROOF,GREEN); parapet(g,ccw(np.array(P,float)),TOP-.1,WHITE,.1,.55)
    for x,y,a in((-21.,-109.,.05),(20.,-106.,.05),(-52.4,29.,.3),(48.3,60.,.3)): box(g,(0,0,ROOF+.9),(6.4,3.6,1.),0,I['paleaqua'],.5,T=T((x,y,0),rz=a)); [box(g,(e*2.6,0,ROOF+.2),(.25,3.2,.6),0,I['alupanel'],.5,T=T((x,y,0),rz=a)) for e in(-1,1)]
    # barrel roof: a length of it and two round ends of the same section
    c0=np.array((-67.3,-48.6))+AX*16.; LEN=156.; HW,Z0,RISE=31.2,43.1,14.7; R=(HW*HW+RISE*RISE)/(2*RISE); m=12 if lite else 22; f=np.linspace(0,np.arcsin(HW/R),m//2+1); r_=R*np.sin(f); z_=Z0+RISE-R+R*np.cos(f); arcs=R*f
    y=np.r_[-r_[::-1],r_[1:]]; z=np.r_[z_[::-1],z_[1:]]; av=np.r_[-arcs[::-1],arcs[1:]]; k=6 if lite else 24; X=np.linspace(0,LEN,k+1); at=lambda x,v:c0+AX*x+NX*v
    G=np.array([[(*at(x,v),h) for v,h in zip(y,z)] for x in X]); grid(g,G,I[PANE],uv=np.array([[((x-LEN/2)/1.083,a/1.3) for a in av] for x in X]),smooth=True,rnd=.5)
    th=np.arctan2(*AX[::-1]); q=16 if lite else 32
    for c,a0 in((at(0,0),th+np.pi/2),(at(LEN,0),th-np.pi/2)):
        A=np.linspace(a0,a0+np.pi,q+1); D=np.array([[(c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,h) for r,h in zip(r_,z_)] for a in A]); U=np.array([[((a-a0)/np.pi*q*3,s_/1.3) for s_ in arcs] for a in A]); grid(g,D,I[PANE],uv=U,smooth=True,rnd=.5,flip=True)
        for j in range(0,q+1,2 if lite else 1): tube(g,np.array([D[j][i]+[0,0,.10] for i in range(1 if j%4 else 0,len(r_))]),.09 if not lite else .13,'slatealu',3 if lite else 4,cap=False)
    for x in np.arange(0,LEN+.1,6.5 if lite else 3.25): tube(g,np.array([(*at(x,v),h+.10) for v,h in zip(y,z)]),(.11 if not lite else .16),'slatealu',3 if lite else 4,cap=False)
    for j in(len(y)//4,len(y)-1-len(y)//4): tube(g,np.array([(*at(x,y[j]),z[j]+.06) for x in(0,LEN)]),.10,'inkmetal',4,cap=False)
    for e in(-1.1,1.1): tube(g,np.array([(*at(x,e),z_[0]+.22) for x in(0,LEN)]),.13,'cleanwhite',4,cap=False)
    a,b=at(0,-1.),at(LEN,-1.); W,l=face(a,b); g.add(np.array([(*at(0,-1),z_[0]+.14),(*at(LEN,-1),z_[0]+.14),(*at(LEN,1),z_[0]+.14),(*at(0,1),z_[0]+.14)]),[[0,1,2,3]],None,I['parksoffit'],.5)
    o=Polygon([at(0,-HW)]+[at(LEN,-HW)]+[at(LEN,0)+np.array([np.cos(a),np.sin(a)])*HW for a in np.linspace(th-np.pi/2,th+np.pi/2,q+1)]+[at(0,0)+np.array([np.cos(a),np.sin(a)])*HW for a in np.linspace(th+np.pi/2,th+1.5*np.pi,q+1)]).buffer(0)
    E=ccw(np.array(o.buffer(.5).simplify(.03).exterior.coords)[:-1]); n=len(E); V=np.r_[np.c_[E,np.full(n,ROOF)],np.c_[E,np.full(n,Z0+.25)]]; g.add(V,[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],None,I[GREEN],.5); F=ccw(np.array(o.buffer(-.4).simplify(.03).exterior.coords)[:-1]); ringtop(g,o.buffer(.5),o.buffer(-.5),Z0+.25,'cleanwhite')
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
                if not lite: quad(g,W,(x-1.16,-.04,z-1.),(x+1.16,-.04,z-1.),(x+1.16,-.04,z+1.),(x-1.16,-.04,z+1.),'pinkashlar')
                quad(g,W,(x-1.05,-.07,z-.89),(x+1.05,-.07,z-.89),(x+1.05,-.07,z+.89),(x-1.05,-.07,z+.89),'parkdark')
        for i in range(6): c=x0+2.05+8.2*i; quad(g,W,(c-3.35,-.06,118.2),(c+3.35,-.06,118.2),(c+3.35,-.06,124.4),(c-3.35,-.06,124.4),'inkmetal'); quad(g,W,(c-3.3,-.06,114.4),(c+3.3,-.06,114.4),(c+3.3,-.06,116.),(c-3.3,-.06,116.),'parkdark')
        for i in range(7):
            x=x0-2.05+8.2*i
            if not lite: quad(g,W,(x-.06,-.04,28.),(x+.06,-.04,28.),(x+.06,-.04,118.),(x-.06,-.04,118.),JOINT); bump(g,W,x-.22,x+.22,117.,124.6,.45,'inkmetal')
            for d in((0,),) if lite else ((-2.,),(0,),(2.,)): A=W[:3,:3]@np.array([x,-.35,124.4])+W[:3,3]; B_=W[:3,:3]@np.array([x+d[0],-1.25,HT-.1])+W[:3,3]; tube(g,np.array([A,B_]),.15,'inkmetal',4,cap=False)
        if not lite: [quad(g,W,(0,-.03,z-.035),(l,-.03,z-.035),(l,-.03,z+.035),(0,-.03,z+.035),JOINT) for z in np.arange(31.8,128.,3.27)]
    for e in(-1,1):       # round ends with one dark upright slot
        W=frame(( *(HC+HU*e*(HS+HR)),0),(*(HV*e),0),(*(-HU*e),0),(0,0,1)); quad(g,W,(-1.05,-.10,24.),(1.05,-.10,24.),(1.05,-.10,123.8),(-1.05,-.10,123.8),'parksoffit')
        if not lite: [quad(g,W,(-1.05,-.14,z-.09),(1.05,-.14,z-.09),(1.05,-.14,z+.09),(-1.05,-.14,z+.09),JOINT) for z in np.arange(27.,123.,3.27)]
        for t in np.radians([-62,-38,-14,14,38,62]) if not lite else (): p=HC+HU*e*HS+(HU*e*np.cos(t)+HV*np.sin(t))*(HR+.03); o=HU*e*np.cos(t)+HV*np.sin(t); tube(g,np.array([(*p,24.),(*p,HT)]),.05,JOINT,4,cap=False)
    O_=stadium(HS,HR+1.3,n); flat(g,O_,HT+.35,'alupanel'); flat(g,O_,HT-.05,'alupanel',False); E=ccw(O_); k=len(E); g.add(np.r_[np.c_[E,np.full(k,HT-.05)],np.c_[E,np.full(k,HT+.35)]],[[i,(i+1)%k,(i+1)%k+k,i+k] for i in range(k)],None,I['alupanel'],.5)
    zt=137.; P=lambda u,v,z:np.array([*(HC+HU*u+HV*v),z]); flat(g,stadium(HS-.5,HR-1.6,n),HT+.6,GREEN)
    def wall_(a,b,z0,z1,mat='cleanwhite'): g.add(np.array([P(*a,z0),P(*b,z0),P(*b,z1),P(*a,z1)]),[[0,1,2,3],[3,2,1,0]],None,I[mat],.5)
    wall_((-24.,-5.9),(23.,-5.9),HT+.4,zt,'cleanwhite'); [wall_((e*24.,v),(e*31.8,v*.76),HT+.4,zt-.3) for e in(-1,1) for v in(-5.9,5.9)]; wall_((-31.8,-4.5),(-31.8,4.5),HT+.4,zt-.3); wall_((31.8,-4.5),(31.8,4.5),HT+.4,zt-.3)
    if not lite: [tube(g,np.array([P(-24.,-6.,z),P(23.,-6.,z)]),.05,JOINT,4,cap=False) for z in np.arange(HT+1.2,zt,.8)]
    for e in(-1,1):       # three rounded shells side by side at each end
        for k in(-1,0,1): o=HU*e; an=np.arctan2(o[1],o[0]); turn(g,HC+HU*e*31.9+HV*k*3.1,[(1.5,HT+.4),(1.8,HT+2.),(1.85,HT+5.6),(1.7,HT+6.5),(1.2,HT+7.),(.0,HT+7.1)],'cleanwhite',6 if lite else 12,an-1.75,an+1.75,soft=True)
    q=[HC+HU*u+HV*v for u,v in((-16.7,-5.2),(16.4,-5.2),(16.4,6.2),(-16.7,6.2))]; flat(g,q,zt-.3,GREEN); E=ccw(np.array(q)); g.add(np.r_[np.c_[E,np.full(4,zt-1.1)],np.c_[E,np.full(4,zt-.3)]],[[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)],None,I['cleanwhite'],.5); flat(g,q,zt-1.1,'slatepanel',False)
    fr=frame((*(HC+HU*-8.+HV*.6),zt-.22),(*HU,0),(*HV,0),(0,0,1)); at=np.linspace(0,2*np.pi,15 if lite else 33)
    for i in range(len(at)-1): x0,x1=at[i],at[i+1]; V=np.array([(np.cos(x)*r_,np.sin(x)*r_,0) for x,r_ in((x0,4.35),(x0,4.85),(x1,4.85),(x1,4.35))]); g.add(V@fr[:3,:3].T+fr[:3,3],[[0,1,2,3]],None,I['cleanwhite'],.5)
    for x,w,d in((-.95,.55,3.6),(.95,.55,3.6),(0,1.5,.55)): box(g,(x,0,-.02),(w,d,.06),0,I['cleanwhite'],.5,T=fr)
    for u,v,a_,b_ in((8.,3.9,11.,1.),(13.2,.6,1.,7.5),(7.6,-2.9,10.,1.)): box(g,(u+8.,v-.6,.25),(a_,b_,.5),0,I[GREEN],.5,T=fr)
    for u in(-23.8,-20.3,20.,23.): [tube(g,np.array([P(u,-5.8,z),P(u,5.8,z)]),.16,'alupanel',4,cap=False) for z in(zt-.4,zt-2.4)]; [tube(g,np.array([P(u,v,HT+.6),P(u,v,zt-.4)]),.16,'alupanel',4,cap=False) for v in(-5.8,0,5.8)]
    for u,w in((-23.8,-16.7),(23.,16.4)) if not lite else (): [tube(g,np.array([P(u,v,zt-.4),P(w,v,zt-.4)]),.14,'alupanel',4,cap=False) for v in(-5.8,-2,2,5.8)]; tube(g,np.array([P(u,-5.8,zt-.4),P(w,5.8,zt-.4)]),.10,'alupanel',4,cap=False); tube(g,np.array([P(u,5.8,zt-.4),P(w,-5.8,zt-.4)]),.10,'alupanel',4,cap=False)
    tube(g,np.array([P(-16.7,6.3,zt+.5),P(23.,6.3,zt+.5)]),.10,'cleanwhite',4,cap=False); tube(g,np.array([P(-16.7,-5.3,zt+.5),P(16.4,-5.3,zt+.5)]),.08,'alupanel',4,cap=False)
    E=np.r_[O_,O_[:1]]; tube(g,np.c_[E,np.full(len(E),HT+1.35)],.07,'cleanwhite',4,cap=False)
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
    P=mass(STORE,72.6,roof='taupetimber',rim=3.6)
    W,l=face((91.8,67.7),(128.5,48.5)); k=(l-4.)/10
    for z0,z1 in((64.6,66.6),(67.2,69.4)): quad(g,W,(2.2,-.08,z0),(l-2.,-.08,z0),(l-2.,-.08,z1),(2.2,-.08,z1),'parkdark')
    for z in(47.,51.5,56.,60.5): [quad(g,W,(2.+k*i+.8,-.08,z),(2.+k*i+3.1,-.08,z),(2.+k*i+3.1,-.08,z+2.),(2.+k*i+.8,-.08,z+2.),'parkdark') for i in range(10)]
    W,l=face((128.5,48.5),(182.1,65.3)); bump(g,W,14.,33.,41.,50.5,3.2,WHITE); quad(g,W,(17.5,-3.26,44.5),(29.,-3.26,44.5),(29.,-3.26,49.),(17.5,-3.26,49.),'parkdark')
    bed=lambda Q,z0,z1,side,top:(flat(g,Q,z1,top),[quad(g,face(Q[i],Q[(i+1)%len(Q)])[0],(0,0,z0),(face(Q[i],Q[(i+1)%len(Q)])[1],0,z0),(face(Q[i],Q[(i+1)%len(Q)])[1],0,z1),(0,0,z1),side) for i in range(len(Q))])
    R_=lambda *q:ccw(np.array(q,float))
    bed(R_((118.5,66.7),(103.9,106.4),(113.1,109.8),(128.1,70.1)),69.,75.,'cleanwhite','cleanwhite'); bed(R_((135.,72.9),(132.3,80.3),(162.3,90.4),(164.8,83.)),69.,75.,'cleanwhite','cleanwhite')
    fan=M(); turn(fan,(0,0),[(1.9,0),(2.05,.25),(1.95,1.5)],'cleanwhite',8 if lite else 14); disc(fan,(0,0),1.9,.9,'slatepanel',8 if lite else 14); [box(fan,(0,0,1.05),(3.5,.34,.08),0,I['silverpanel'],.5,T=T(rz=a_)) for a_ in(0.,np.pi/3,2*np.pi/3)] if not lite else None
    nm='lw_fan'+('_far' if lite else ''); S.lib[nm]=('m',fan); S.put(nm,[T((*(np.array((119.4,70.4))+np.array((-11.4,35.1))*i/7),75.)) for i in range(8)]+[T((*(np.array((135.8,77.4))+np.array((24.7,8.2))*i/5),75.)) for i in range(6)]+[T((*q,70.6),s=(.8,)*3) for q in((132.8,117.8),(141.2,113.1),(126.,121.),(148.,110.))])
    for i in range(0 if lite else 9): c=np.array((127.,70.9))+np.array((-14.5,38.2))*(i+.5)/9; box(g,(.0,0,72.),(.12,3.6,4.6),0,I['slatepanel'],.5,T=T((*c,0),rz=.36))
    bed(R_((87.8,87.),(102.6,91.6),(97.1,111.3),(81.4,105.5)),69.,75.2,WHITE,GREEN); bed(R_((126.,61.),(137.5,64.8),(136.2,68.4),(124.8,64.6)),69.,72.6,'cleanwhite','slatepanel'); bed(R_((161.,68.5),(166.5,70.2),(164.2,75.8),(159.,74.)),69.,72.4,'cleanwhite','terraceblue')
    bed(R_((133.5,83.),(150.8,88.3),(141.9,107.),(131.,115.),(112.,113.6),(118.5,96.)),69.,69.9,'stonepanel','lawn'); flat(g,R_((136.4,90.4),(143.,93.),(139.,100.5),(128.4,101.4)),70.,GREEN)
    for a,b in(((79.4,105.1),(91.8,68.8)),((91.8,68.8),(128.6,49.6)),((128.6,49.6),(181.5,66.2))):       # lattice gangway round the edge
        W,l=face(a,b); quad(g,W,(0,.3,72.9),(l,.3,72.9),(l,4.2,72.9),(0,4.2,72.9),'alupanel'); at=lambda x,y,z:W[:3,:3]@np.array([x,y,z])+W[:3,3]
        for y,z in((.3,73.9),(4.2,73.9),(4.2,71.)): tube(g,np.array([at(0,y,z),at(l,y,z)]),.09,'cleanwhite',4,cap=False)
        if not lite: n_=max(2,round(l/4.)); [tube(g,np.array([at(l*i/n_,4.2,69.2),at(l*i/n_,4.2,73.9)]),.08,'cleanwhite',4,cap=False) for i in range(n_+1)]; [tube(g,np.array([at(l*i/n_,4.2,71. if i%2 else 73.),at(l*(i+1)/n_,4.2,73. if i%2 else 71.)]),.06,'cleanwhite',4,cap=False) for i in range(n_)]
    f=np.linspace(0,2*np.pi,13 if lite else 29)       # steel hoops over the corner of the crossing
    for c,a_ in(((172.,98.),.5),((168.,103.),.8),((163.,108.),1.1),((157.,112.5),1.4)): tube(g,np.c_[c[0]+np.cos(a_)*np.cos(f)*7.,c[1]+np.sin(a_)*np.cos(f)*7.,76.+np.sin(f)*7.],.16,'silverpanel',4,cap=False)
    mass([(-163.9,54.),(-144.7,61.5),(-121.7,67.1),(-107.2,69.6),(-84.,76.8),(-96.,36.),(-120.,26.),(-165.5,18.)],51.)
    mass([(-84.,76.8),(73.2,125.9),(88.3,78.2),(-83.3,23.8)],36.,seam=False)
    u=np.array((.955,.298)); v=np.array((-.298,.955)); o=np.array((-83.3,23.8))
    for x,y,a,b,h,m,top in((12,26,20,42,5.,WHITE,'paleslab'),(46,12,34,14,1.2,'cleanwhite',GREEN),(44,34,30,18,4.,WHITE,GREEN),(86,24,12,44,6.,'slatepanel','slatepanel'),(112,14,26,18,1.,'cleanwhite',GREEN),(112,37,30,14,4.5,WHITE,'paleslab'),(143,22,20,34,5.,WHITE,'paleslab')):
        c=o+u*x+v*y; M_=T((*c,35.4),rz=np.arctan2(u[1],u[0])); box(g,(0,0,h/2),(a,b,h),0,I[m],.5,T=M_); q=[(-a/2+.3,-b/2+.3),(a/2-.3,-b/2+.3),(a/2-.3,b/2-.3),(-a/2+.3,b/2-.3)]; flat(g,[(M_[:2,:2]@np.array(p_)+M_[:2,3]) for p_ in q],35.4+h+.03,top)
        if not lite and top=='paleslab': [box(g,(x_,y_,h+.8),(3.,2.,1.6),0,I['cleanwhite'],.5,T=M_) for x_ in(-a/4,a/4) for y_ in(-b/4,0,b/4)]
    # parking deck on the roof of the west block
    K=[(-263.4,16.3),(-252.9,30.2),(-218.7,40.1),(-205.,28.3),(-169.4,-92.),(-174.1,-102.4),(-212.6,-113.1),(-233.6,-102.5),(-267.3,3.3)]; K=mass(K,24.6,roof='cityasphalt',rim=1.2)
    if not lite:
        kp=Polygon(K).buffer(-2.2); ka=np.array((.2755,-.9613)); kn=np.array((.9613,.2755)); ko=np.array((-236.,-36.))
        for v0,v1,sl in((-7.5,1.5,1),(13.5,21.2,1),(21.2,29.,1)):
            for u in np.arange(-70,72,3.3):
                a_,b_=ko+ka*(u+3.3*sl)+kn*v0,ko+ka*(u-3.3*sl)+kn*v1
                if kp.contains(LineString([a_,b_])): e_=(b_-a_)/np.hypot(*(b_-a_)); line=lambda p,q:g.add(np.array([(*(p-m_),24.63),(*(q-m_),24.63),(*(q+m_),24.63),(*(p+m_),24.63)]),[[3,2,1,0]],None,I['cleanwhite'],.5); m_=np.array([-e_[1],e_[0]])*.13; line(a_,b_); c_=b_-e_*0+ka*3.3*.72+kn*1.5; m_=np.array([-(c_-b_)[1],(c_-b_)[0]])/np.hypot(*(c_-b_))*.11; line(b_,c_)
    for i in range(len(K)):
        W,l=face(K[i],K[(i+1)%len(K)])
        if l>30: [quad(g,W,(2.,-.06,z),(l-2.,-.06,z),(l-2.,-.06,z+1.9),(2.,-.06,z+1.9),'parkdark') for z in(4.,8.,12.,16.,20.)]
    d_=np.array((-169.4+205.,-92.-28.3)); d_/=np.hypot(*d_); w_=np.array((-d_[1],d_[0])); ob=lambda a,b:np.array((-205.,28.3))+d_*a-w_*b
    for i in range(0 if lite else 30):
        for y0 in(14.,27.,45.): p0,p1=ob(14+i*3.3,y0),ob(14+i*3.3+3.4,y0+(6. if y0!=27. else 6.)); n_=(p1-p0)/np.hypot(*(p1-p0)); n_=np.array((-n_[1],n_[0]))*.11; g.add(np.array([(*(p0-n_),23.46),(*(p0+n_),23.46),(*(p1+n_),23.46),(*(p1-n_),23.46)]),[[0,1,2,3],[3,2,1,0]],None,I['cleanwhite'],.5)
    # blue terrace with a small glass vault, and the glazed hall at the west end
    mass([(-168.5,-6.9),(-125.3,6.7),(-115.,-38.),(-108.2,-65.),(-145.,-77.7),(-149.2,-67.4),(-161.4,-58.8),(-168.1,-43.5),(-163.,-23.8)],37.,roof='terraceblue',seam=False)
    a,b=np.array((-133.5,-54.)),np.array((-143.5,-25.)); d=(b-a)/np.hypot(*(b-a)); v=np.array([-d[1],d[0]]); m=8 if lite else 14; r=9.; fi=np.linspace(0,np.pi,m+1)
    X=np.array([[(*(c-v*np.cos(f)*r),36.3+5.2*np.sin(f)) for f in fi] for c in(a,b)]); grid(g,X,I[PANE],uv=np.array([[(u,f*r/1.05) for f in fi] for u in(0,30.)]),smooth=True,rnd=.5,flip=True)
    for c,e in((a,-1),(b,1)): A=np.linspace(-np.pi/2,np.pi/2,m+1); w=np.linspace(0,np.pi/2,5); D=np.array([[(*(c+(d*e*np.cos(t)+v*np.sin(t))*r*np.cos(k)),36.3+5.2*np.sin(k)) for k in w] for t in A]); grid(g,D,I[PANE],uv=np.array([[(t/np.pi*18,k*6) for k in w] for t in A]),smooth=True,rnd=.5,flip=e>0)
    C=np.array([(-149.6,-69.5),(-157.5,-63.5),(-163.6,-56.),(-167.,-47.),(-167.6,-37.5),(-165.6,-28.)]); N_=np.gradient(C,axis=0); N_/=np.hypot(*N_.T)[:,None]; N_=np.c_[N_[:,1],-N_[:,0]]       # curved canopy on the far edge of the terrace
    grid(g,np.stack([np.c_[C+N_*3.4,np.full(6,40.6)],np.c_[C-N_*.8,np.full(6,40.2)]],1),I['paleaqua'],smooth=True,rnd=.5); grid(g,np.stack([np.c_[C+N_*3.4,np.full(6,40.2)],np.c_[C-N_*.8,np.full(6,39.8)]],1),I['paleaqua'],smooth=True,rnd=.5,flip=True)
    for e,z in((3.4,40.6),(-.8,40.2)): grid(g,np.stack([np.c_[C+N_*e,np.full(6,z)],np.c_[C+N_*e,np.full(6,z-.9)]],1),I['paleaqua'],smooth=True,rnd=.5); grid(g,np.stack([np.c_[C+N_*e,np.full(6,z)],np.c_[C+N_*e,np.full(6,z-.9)]],1),I['paleaqua'],smooth=True,rnd=.5,flip=True)
    Q=[(-102.6,-62.5),(-84.8,-117.9),(-94.7,-121.9),(-108.5,-119.4),(-121.2,-113.7),(-131.,-103.),(-138.,-90.),(-145.,-77.)]; R=mass(Q,46.,roof='netteal',seam=False); k=len(R)
    for i in range(k):
        W,l=face(R[i],R[(i+1)%k]); front=max(R[i][0],R[(i+1)%k][0])>-95 and l>50
        if front: joints(g,W,l,42.2,46.) if not lite else None; at=lambda x,y,z:W[:3,:3]@np.array([x,y,z])+W[:3,3]; [tube(g,np.array([at(0,y,z),at(l,y,z)]),.14,'cleanwhite',4,cap=False) for y,z in((.4,46.4),(4.,46.6),(.4,48.6))]; [tube(g,np.array([at(x,.4,46.),at(x,2.2,50.6)]),.12,'cleanwhite',4,cap=False) for x in np.linspace(.5,l-.5,6 if lite else 14)]
        else: quad(g,W,(0,0,46.),(l,0,46.),(l,0,53.),(0,0,53.),'netteal'); quad(g,W@np.diag([-1,-1,1,1.]),(-l,-.3,46.),(0,-.3,46.),(0,-.3,53.),(-l,-.3,53.),'netteal')
        [bump(g,W,x-.14,x+.14,46.,54.,.28,'cleanwhite') for x in np.linspace(.4,l-.4,max(2,round(l/(9 if lite else 4.5))))] if not front else None
        (bump(g,W,-.4,l+.4,53.,54.6,.9,'cleanwhite'),bump(g,W,-.4,l+.4,53.,54.6,.0,'cleanwhite',y=1.1)) if not front else None
    # white block on the corner of the crossing, its upper part standing out over the pavement
    mass([(182.1,65.3),(182.7,63.6),(222.4,44.2),(239.,-9.2),(226.7,-33.8),(208.9,-24.6),(189.5,-14.5),(180.,-16.)],32.6,roof=GREEN,z0=13.5)
    c=ccw(np.array(Polygon([(182.1,65.3),(222.4,44.2),(239.,-9.2),(226.7,-33.8),(208.9,-24.6),(189.5,-14.5)]).buffer(-2.4,join_style=2).exterior.coords)[:-1])
    for i in range(len(c)): W,l=face(c[i],c[(i+1)%len(c)]); glaze(g,W,0,l,-.6,13.6,'parkdark',2.4,4.5); [bump(g,W,x-.4,x+.4,-.6,13.6,.5,'rawgranite') for x in np.arange(1.,l,9.)]
    flat(g,[(182.1,65.3),(182.7,63.6),(222.4,44.2),(239.,-9.2),(226.7,-33.8),(208.9,-24.6),(189.5,-14.5),(180.,-16.)],13.5,'parksoffit',False)
    W,l=face((208.9,-24.6),(226.7,-33.8)); bump(g,W,l*.30,l*.62,13.8,29.5,.05,'slatepanel'); W,l=face((226.7,-33.8),(239.,-9.2)); bump(g,W,l*.5,l*.5+.8,15.,29.5,.05,'slatepanel')
    W=T((223.5,-8.5,32.),rz=1.26); box(g,(0,0,2.9),(19.,13.,5.8),0,I[WHITE],.5,T=W); g.add(np.array([(-9.9,-6.9,5.9),(9.9,-6.9,5.9),(9.9,0,7.4),(-9.9,0,7.4),(9.9,6.9,5.9),(-9.9,6.9,5.9)])@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,4,5]],None,I['terraceblue'],.5); [g.add(np.array([(e*9.5,-6.5,5.8),(e*9.5,6.5,5.8),(e*9.5,0,7.3)])@W[:3,:3].T+W[:3,3],[[0,1,2],[2,1,0]],None,I[WHITE],.5) for e in(-1,1)]
    W=T((212.,19.,32.),rz=1.26); k=5 if lite else 11       # arbour of bent steel tubes over the terrace behind it
    for x in np.linspace(-16,16,k): y=np.linspace(-11,11,7 if lite else 13); tube(g,np.c_[np.full(len(y),x),y,7.6+1.5*(1-(y/11)**2)]@W[:3,:3].T+W[:3,3],.16,'cleanwhite',4,cap=False); [tube(g,np.array([(x,e*11,0),(x,e*11,7.6)])@W[:3,:3].T+W[:3,3],.14,'cleanwhite',4,cap=False) for e in(-1,1)]
    for y in np.linspace(-11,11,3 if lite else 7): tube(g,np.array([(-16,y,7.7+1.5*(1-(y/11)**2)),(16,y,7.7+1.5*(1-(y/11)**2))])@W[:3,:3].T+W[:3,3],.10,'cleanwhite',4,cap=False)
    c=np.array((190.,32.)); E_=np.linspace(0,2*np.pi,25); q=np.c_[c[0]+np.cos(1.9)*np.cos(E_)*19-np.sin(1.9)*np.sin(E_)*6.5,c[1]+np.sin(1.9)*np.cos(E_)*19+np.cos(1.9)*np.sin(E_)*6.5]; g.add(np.r_[[(*c,33.9)],np.c_[q[:-1],np.full(24,32.9)]],[[0,1+i,1+(i+1)%24] for i in range(24)],[[(0,0),(np.cos(E_[i])*14,np.sin(E_[i])*5),(np.cos(E_[i+1])*14,np.sin(E_[i+1])*5)] for i in range(24)],I[PANE],.5,True); tube(g,np.c_[q,np.full(25,33.)],.25,'cleanwhite',4,cap=False)
    return S
# ---------------------------------------------------------------- theatre
TE=np.array([.948,.319]); TN=np.array([-.319,.948])
GAL,ZP=1.9,4.95      # how far the street level stands back, height of the forecourt
def _theatre(lite):
    S=H.Scene(); g=S.g('theatre'); D='parkdark'
    def raised(g,W,x0,x1,z0,z1,p,mat,y=0.,cap=True):
        bump(g,W,x0,x1,z0,z1,p,mat,y,cap)
        if mat==STONE and not lite and p>=.1: e=.05+p*.16; quad(g,W,(x0-e,y-.012,z0-e*1.5),(x1+e,y-.012,z0-e*1.5),(x1+e,y-.012,z1),(x0-e,y-.012,z1),'stonepanel')
    def mass(P,z1,roof='slatealu',rim=.9,cor=(),z0=-.6):
        P=ccw(np.array(P,float)); n=len(P)
        for i in range(n):
            W,l=face(P[i],P[(i+1)%n]); quad(g,W,(0,0,z0),(l,0,z0),(l,0,z1),(0,0,z1),STONE)
            for z,h,p in cor: raised(g,W,-p*.6,l+p*.6,z,z+h,p,STONE)
        flat(g,P,z1-rim,roof); parapet(g,P,z1,STONE,.1,.45)
    def arch(W,x,s,w,t,rise,fine=True,blind=False,y=0.):
        h=head(w,t-rise,rise,8 if not lite else 5); q=np.r_[[(-w/2,s),(w/2,s)],h]+[x,0]; poly(g,W,q,y-.06,STONE if blind else D)
        if lite: return
        ring(g,W,x,t-(w*w/4+rise*rise)/(2*rise),(w*w/4+rise*rise)/(2*rise),(w*w/4+rise*rise)/(2*rise)+.35,-np.degrees(np.arcsin(min(1,w/2/((w*w/4+rise*rise)/(2*rise))))),np.degrees(np.arcsin(min(1,w/2/((w*w/4+rise*rise)/(2*rise))))),6,[STONE],.22,y); [raised(g,W,x+e*(w/2+.17)-.17,x+e*(w/2+.17)+.17,s,t-rise,.20,STONE,y) for e in(-1,1)]; raised(g,W,x-w/2-.4,x+w/2+.4,s-.3,s,.28,STONE,y)
        if not blind: [raised(g,W,x+e*w/6-.05,x+e*w/6+.05,s,t-rise*.25,.09,'inkmetal',y-.04) for e in(-1,1)]; [raised(g,W,x-w/2,x+w/2,z-.05,z+.05,.09,'inkmetal',y-.04) for z in np.linspace(s,t-rise,4)[1:]]
    mass([(165.,-93.5),(183.1,-87.4),(168.7,-45.6),(150.8,-51.3)],43.6)
    mass([(149.,-97.5),(165.,-93.3),(151.5,-51.5),(139.,-55.),(137.3,-60.)],40.8,'paleslab',cor=((38.5,.5,.45),(32.5,.5,.35),(24.5,.5,.35),(12.,.5,.3)))
    W,l=face((165.,-93.5),(183.1,-87.4))       # tall front with a great blind arch
    for x in(2.2,3.8,15.3,16.9): raised(g,W,x-.6,x+.6,-.6,33.2,.46,STONE); raised(g,W,x-.72,x+.72,32.6,33.6,.62,STONE)
    for a,b in((.9,5.1),(14.,18.2)): raised(g,W,a+.3,b-.3,33.6,34.5,.72,STONE); raised(g,W,a,b,34.5,35.1,1.05,STONE)
    half,rise=7.4,5.2; r=(half*half+rise*rise)/(2*rise); an=np.degrees(np.arcsin(half/r)); ring(g,W,9.55,35.1+rise-r,r,r+.95,-an,an,10 if lite else 18,[STONE],.55); ring(g,W,9.55,35.1+rise-r,r-.55,r,-an,an,10 if lite else 18,[STONE],.28); raised(g,W,8.95,10.15,39.4,43.9,.9,STONE); box(g,(9.55,-.55,48.6),(.42,.42,9.8),0,I['bronze'],.5,T=W); box(g,(9.55,-.72,41.8),(.5,.5,4.6),0,I['bronze'],.5,T=W); raised(g,W,5.3,13.8,16.,33.6,.24,'goldpaint'); quad(g,W,(5.6,-.3,16.3),(13.5,-.3,16.3),(13.5,-.3,33.3),(5.6,-.3,33.3),'panelivory'); raised(g,W,-.3,l+.3,42.6,43.6,.4,STONE)
    W,l=face((149.,-97.5),(165.,-93.3))
    for x in(.9,4.9,9.3,13.1,15.4): raised(g,W,x-.42,x+.42,33.,38.3,.26,STONE); raised(g,W,x-.55,x+.55,37.9,38.5,.38,STONE)
    for x in(2.9,7.1): arch(W,x,33.4,2.5,37.3,1.25,blind=True); [raised(g,W,x-1.5,x+1.5,a,b,.10,STONE) for a,b in((25.2,31.6),(13.2,23.6))]
    for x in np.arange(.8,l-.4,1.5) if not lite else (): raised(g,W,x-.28,x+.28,39.3,39.9,.07,STONE)
    for z,h in((33.3,3.),(28.9,2.7),(24.9,2.3),(20.,2.5),(15.,2.5)): raised(g,W,10.2,12.,z-.25,z+h+.25,.14,STONE) if not lite else None; quad(g,W,(10.4,-.2,z),(11.8,-.2,z),(11.8,-.2,z+h),(10.4,-.2,z+h),D)
    for x in(4.9,9.3,13.1): [raised(g,W,x-.3,x+.3,a,b,.16,STONE) for a,b in((25.,32.5),(12.5,24.5))]
    W,l=face((137.3,-60.),(149.,-97.5))
    for x in np.arange(1.,l,4.6): [raised(g,W,x-.4,x+.4,a,b,.22,STONE) for a,b in((33.,38.3),(25.,32.4),(12.5,24.4))]
    for x in np.arange(2.6,l-2,4.6):
        for z,h in((33.8,3.2),(27.,3.6),(19.,3.4),(13.6,3.2)): quad(g,W,(x,-.08,z),(x+1.5,-.08,z),(x+1.5,-.08,z+h),(x,-.08,z+h),D)
    M_=T((149.5,-79.,39.9),rz=np.arctan2(TN[1],TN[0])); box(g,(0,0,1.7),(19.,5.2,2.6),0,I['slatepanel'],.5,T=M_)       # cooling plant in a steel cage
    for i in range(3 if lite else 8): x=-9.5+19.*(i+.5)/(3 if lite else 8); [turn(g,(M_@np.array([x,y,0,1]))[:2],[(.95,42.9),(1.,43.3)],'cleanwhite',8) for y in(-1.25,1.25)]; [disc(g,(M_@np.array([x,y,0,1]))[:2],.95,43.2,'inkmetal',8) for y in(-1.25,1.25)]
    for x in np.linspace(-9.9,9.9,4 if lite else 9): [tube(g,np.array([(x,y,0),(x,y,4.)])@M_[:3,:3].T+M_[:3,3],.11,'alupanel',4,cap=False) for y in(-3.,3.)]; tube(g,np.array([(x,-3.,4.),(x,3.,4.)])@M_[:3,:3].T+M_[:3,3],.09,'alupanel',4,cap=False)
    for y in(-3.,0,3.): [tube(g,np.array([(-9.9,y,z),(9.9,y,z)])@M_[:3,:3].T+M_[:3,3],.10,'alupanel',4,cap=False) for z in((4.,) if y==0 else (2.6,4.))]
    # hall for the audience: a lower storey with arched windows and a set-back upper one
    low=[(184.,-82.1),(220.,-70.),(208.4,-37.6),(172.,-46.)]; up=[(183.,-78.4),(215.2,-67.6),(206.6,-42.),(171.5,-51.5)]; mass(low,27.5,cor=((25.8,.7,.55),(24.3,.25,.2),(16.0,.65,.75),(15.2,.8,1.05),(14.4,.8,.8)),z0=14.4)
    inn=ccw(np.array(Polygon(low).buffer(-GAL,join_style=2).exterior.coords)[:-1]); k=int(np.argmin(np.hypot(*(inn-np.array(low[0])).T))); inn=np.roll(inn,-k,0)       # street level: the walls stand back under the storey above, which rests on pairs of piers
    for i in range(4): W,l=face(inn[i],inn[(i+1)%4]); quad(g,W,(0,0,-.6),(l,0,-.6),(l,0,14.4),(0,0,14.4),STONE)
    flat(g,low,14.4,'parksoffit',False); mass(up,35.6,cor=((34.9,.35,.6),(34.3,.6,.42),(28.2,.4,.3)))
    for a,b,z0,z1,w_ in((29.5,35.5,-.6,38.2,7.),(26.5,29.5,-.6,31.,5.)): c=np.array((172.5,-50.))+TE*(a+b)/2-TE*3.; M_=T((*c,0),rz=.3245); box(g,(0,w_/2,(z0+z1)/2),(b-a,w_,z1-z0),0,I[STONE],.5,T=M_); box(g,(0,w_/2,z1+.1),(b-a+.6,w_+.6,.3),0,I[STONE],.5,T=M_)
    def pier(W,x,w=.72,y=.45): box(g,(x,y,9.3),(w,.78,10.2),0,I[STONE],.5,T=W); box(g,(x,y,5.3),(w+.24,1.0,1.3),0,I[STONE],.5,T=W) if not lite else None; box(g,(x,y,13.9),(w+.24,1.0,.7),0,I[STONE],.5,T=W) if not lite else None
    for a,b,i0,XS,ends in((low[0],low[1],0,[3.45+6.28*i for i in range(5)],True),(low[1],low[2],1,[6.6,12.,17.3,22.6,28.],False)):
        W,l=face(a,b); V,lv_=face(inn[i0],inn[i0+1]); w=3. if ends else 2.5; st=XS[1]-XS[0]
        for x in XS: arch(W,x,17.3,w,23.5,1.5 if ends else 1.15); raised(g,W,x-.3,x+.3,23.45,24.3,.34,STONE); [raised(g,W,x+u-.3,x+u+.3,26.55,27.05,.64,STONE) for u in(-2.1,0,2.1) if not lite]
        for x in [XS[0]-st/2]+[q+st/2 for q in XS]: raised(g,W,x-.45,x+.45,17.,25.,.24,STONE); raised(g,W,x-.6,x+.6,24.5,25.1,.36,STONE); [pier(W,x+e*.52) for e in(-1,1)]
        pier(W,.55,.9); pier(W,l-.55,.9)
        if ends: raised(g,W,l-4.9,l-1.3,17.3,23.5,.16,STONE); quad(g,W,(l-4.6,-.2,17.6),(l-1.6,-.2,17.6),(l-1.6,-.2,23.2),(l-4.6,-.2,23.2),D)
        else: [(raised(g,W,x-.65,x+.65,z-.15,z+1.15,.14,STONE),quad(g,W,(x-.47,-.17,z),(x+.47,-.17,z),(x+.47,-.17,z+1.),(x-.47,-.17,z+1.),D)) for x in(2.,32.6) for z in(17.2,22.5)]
        # in the shade behind the piers: glass all along the gallery by the road, three arched doors towards the square
        for x in XS:
            x-=GAL
            if not ends and x in(XS[1]-GAL,XS[2]-GAL,XS[3]-GAL): arch(V,x,4.9,2.7,11.3,1.3)
            elif ends or x<5: poly(g,V,[(x-1.9,4.9),(x+1.9,4.9),(x+1.9,11.4),(x-1.9,11.4)],-.05,D); [raised(g,V,x+u-.07,x+u+.07,4.9,11.4,.12,'inkmetal') for u in(-1.9,-.65,.65,1.9) if not lite]
            else: poly(g,V,[(x-.6,7.6),(x+.6,7.6),(x+.6,8.9),(x-.6,8.9)],-.05,D)
        if not ends:       # forecourt: pale squares between dark bands, as far as the kerb
            lay=lambda x0,x1,y0,y1,e,m:g.add(np.array([(x0,y1,ZP+e),(x0,y0,ZP+e),(x1,y0,ZP+e),(x1,y1,ZP+e)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(x0,y1),(x0,y0),(x1,y0),(x1,y1)]],I[m],.5)
            Q=[(-.9,GAL),(-.9,.4),(-.2,-1.9),(1.3,-3.7),(3.4,-4.8),(8.,-5.2),(20.,-5.6),(27.,-5.6),(30.5,-5.),(30.5,GAL)]; flat(g,np.array([(*q,0.) for q in Q])@W[:3,:3].T[:,:2]+W[:2,3],ZP,'blockpaver'); u=np.array([(*q,ZP) for q in Q]); [g.add(np.array([(*p[:2],ZP-1.5),(*q[:2],ZP-1.5),q,p])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['granite'],.5) for p,q in zip(u,u[1:])]
            [lay(x-.28,x+.28,-4.2 if x<4 else -5.2,GAL,.02,'darkpaver') for x in(2.7,7.45,12.3,17.1,22.,26.2)]; [lay(x0,x1,y-.28,y+.28,.02,'darkpaver') for y,x0,x1 in((.5,-.6,30.),(-3.7,1.6,30.))]
            bed=[(25.4,.3),(25.4,-1.4),(27.,-3.2),(30.3,-3.9),(34.4,-3.9),(34.4,.3)]; fb=np.array([(*q,0.) for q in bed])@W[:3,:3].T[:,:2]+W[:2,3]; flat(g,fb,ZP+.28,'lawn'); u=np.array([(*q,ZP+.3) for q in bed]); [g.add(np.array([(*p[:2],ZP-1.5),(*q[:2],ZP-1.5),q,p])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],None,I['granite'],.5) for p,q in zip(u,u[1:])]
    for a,b,nb in((up[0],up[1],5),(up[1],up[2],4)):
        W,l=face(a,b); st=l/nb
        for i in range(nb): arch(W,st*(i+.5),28.9,st*.62,33.6,1.9,blind=True)
        for i in range(nb+1): x=min(max(st*i,.5),l-.5); raised(g,W,x-.42,x+.42,28.6,34.3,.34,STONE); raised(g,W,x-.6,x+.6,35.6,37.1,.3,STONE,y=.3)
        x=l*.42 if nb==5 else l*.5; back=W@frame((0,1.5,0),(-1,0,0),(0,-1,0),(0,0,1))       # gable in the middle: scrolls, a cornice and a round head over it
        side=[(4.1,35.6),(6.6,35.6),(6.5,36.4),(5.6,36.7),(5.1,37.4),(4.9,38.5),(4.1,39.)]; q=np.array([(-u,z) for u,z in side[1:]]+[(-4.1,39.2),(4.1,39.2)]+side[1:][::-1]); poly(g,W,q+[x,0],-.35,STONE); poly(g,back,np.c_[-q[:,0]-x,q[:,1]],0.,STONE)
        for u,v in zip(q[:-1],q[1:]): g.add(np.array([(x+u[0],-.35,u[1]),(x+v[0],-.35,v[1]),(x+v[0],1.5,v[1]),(x+u[0],1.5,u[1])])@W[:3,:3].T+W[:3,3],[[0,1,2,3],[3,2,1,0]],None,I[STONE],.5)
        raised(g,W,x-4.9,x+4.9,39.1,39.7,.75,STONE); h=head(8.4,39.7,1.75,8)+[x,0]; poly(g,W,np.r_[[(x-4.2,39.7),(x+4.2,39.7)],h[1:-1]],-.3,STONE); poly(g,back,np.c_[-h[:,0],h[:,1]],0.,STONE)
        for u,v in zip(h[:-1],h[1:]): g.add(np.array([(u[0],-.6,u[1]+.35),(v[0],-.6,v[1]+.35),(v[0],1.6,v[1]+.35),(u[0],1.6,u[1]+.35)])@W[:3,:3].T+W[:3,3],[[3,2,1,0],[0,1,2,3]],None,I[STONE],.5); g.add(np.array([(u[0],-.6,u[1]-.05),(v[0],-.6,v[1]-.05),(v[0],-.6,v[1]+.35),(u[0],-.6,u[1]+.35)])@W[:3,:3].T+W[:3,3],[[1,0,3,2]],None,I[STONE],.5)
        if not lite: f=np.linspace(0,2*np.pi,13); tube(g,np.c_[x+np.cos(f)*.62,np.full(13,-.38),37.3+np.sin(f)*.85]@W[:3,:3].T+W[:3,3],.11,STONE,5,cap=False); [raised(g,W,x+e*3.3-.35,x+e*3.3+.35,35.7,39.1,.5,STONE) for e in(-1,1)]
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
    u=np.unique(np.r_[np.linspace(0,1,13 if fine else 7),[.0,.022,.034,.05,.07,.09,.106,.118] if fine else [.022,.07,.118]]); a,b=np.array((141.6,-187.6)),np.array((175.3,-246.2)); C=a+(b-a)*u[:,None]; z=.6-2.6*np.clip((u-.42)/.58,0,1)**1.5; arch=np.where(u>.42,-2.6-3.6*np.abs((u-.71)/.29)**2.2,-7.); arch=np.where(np.abs(u-.07)<.049,-4.4+3.2*np.sqrt(np.clip(1-((u-.07)/.048)**2,0,1)),arch); band(C,9.,z,np.minimum(arch,z-.7),ST,'sandpaver',cap=1.15)
    c=lambda p:np.array(p,float)
    for p in IN2:        # bastions with a cone tower, near the island
        p=c(p); turn(g,p,[(1.3,-6.6),(1.3,-4.4),(3.,-2.2),(3.2,-2.),(3.25,1.3),(3.45,1.3),(3.45,1.6),(2.9,1.6),(2.9,.5)],ST,12 if lite else 24); turn(g,p,[(1.9,.3),(1.9,1.9),(2.02,1.95),(2.02,2.15),(1.9,2.2),(1.9,4.3)],ST,12 if lite else 22); turn(g,p,[(1.9,4.3),(2.1,4.5),(2.1,5.)],CL,12 if lite else 22); cone(g,p,2.45,5.25,10.8,RT,14 if lite else 26,bell=.55)
    for p in OUT2:       # taller pair that carries the round balcony
        p=c(p); turn(g,p,[(2.1,-.6),(2.1,.5),(1.95,.6),(1.95,6.3),(2.12,6.4),(2.12,6.9),(1.95,7.),(1.95,9.2),(2.06,9.25),(2.06,9.45),(1.95,9.5),(1.95,11.)],ST,12 if lite else 22); turn(g,p,[(1.95,11.),(2.15,11.2),(2.15,11.7)],CL,12 if lite else 22); cone(g,p,2.45,11.95,17.3,RT,14 if lite else 26,bell=.55); [bump(g,on(p,1.95,t),-.22,.22,9.7,11.3,.42,CL) for t in np.radians([45,135,225,315])+.3] if fine else None; [bump(g,on(p,2.1,t),-.35,.35,8.3,10.,.06,'parkdark') for t in np.radians([-120,-30,60,150])] if fine else None
    for p,zt in [(p,10.8) for p in IN2]+[(p,17.3) for p in OUT2]: S.put('lw_finial' if fine else 'lw_finial_far',[T((*p,zt-.15),s=(.95,.95,.62))])
    # upper walk: from the covered bridge over the road down to the balcony
    M0,d=np.array((123.45,-148.2)),np.array((-.3051,.9523)); D=np.array([M0+d*.6,(125.,-151.9),(127.2,-158.9),(129.6,-165.8),(132.7,-172.7),(136.1,-179.),(139.8,-185.8),(143.1,-192.2)]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(D,axis=0).T))]; zu=11.6-5.1*s/s[-1]; A_,B_,_=band(D,9.7,zu,zu-1.5,CL,'walkpaver')
    if fine:       # pierced band along the parapets
        for Q in(A_*.982+B_*.018,B_*.982+A_*.018):
            l=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
            for v in np.arange(.5,l[-1]-.3,.44): p=np.array([np.interp(v,l,Q[:,k]) for k in(0,1)]); k=min(int(np.searchsorted(l,v)),len(l)-1); dd=Q[k]-Q[k-1]; box(g,(0,0,0),(.17,.374,.15),0,I['darkpaver'],.5,T=T((*p,np.interp(v,l,zu)+.80),rz=np.arctan2(dd[1],dd[0])))
    mid=(c(OUT2[0])+c(OUT2[1]))/2; dr=c(IN2[0])+c(IN2[1])-c(OUT2[0])-c(OUT2[1]); th=np.arctan2(dr[1],dr[0]); turn(g,mid,[(5.,4.7),(5.7,5.),(6.4,5.3),(6.6,5.4),(6.6,5.9),(6.35,6.),(6.35,7.3),(6.65,7.3),(6.65,7.6),(6.0,7.6),(6.0,6.5)],CL,14 if lite else 30,th-1.62,th+1.62); t=np.linspace(th-1.62,th+1.62,19); flat(g,np.r_[np.c_[mid[0]+np.cos(t)*6.2,mid[1]+np.sin(t)*6.2]],6.5,'beigepaver'); flat(g,np.r_[np.c_[mid[0]+np.cos(t)*6.2,mid[1]+np.sin(t)*6.2]],4.95,CL,False)
    for q in np.radians([-34,34]): p=mid+np.array([np.cos(th+q),np.sin(th+q)])*4.9; turn(g,p,[(.55,.1),(.42,.5),(.38,4.2),(.6,4.8)],CL,8 if lite else 14)
    if fine:       # raised triangles along the parapets of the balcony and of the two bastions
        for c_,rr,z_,a0,a1,n_ in((mid,6.37,6.65,th-1.5,th+1.5,26),(c(IN2[0]),3.27,.75,0,2*np.pi,24),(c(IN2[1]),3.27,.75,0,2*np.pi,24)):
            for i in range(n_): an=a0+(a1-a0)*(i+.5)/n_; W=on(c_,rr,an); w_=(a1-a0)*rr/n_*.42; e=1 if i%2 else -1; poly(g,W,[(-w_,z_-e*.26),(w_,z_-e*.26),(0,z_+e*.26)],-.03,ST)
    gd=np.arctan2(*(c(OUT2[1])-c(OUT2[0]))[::-1]); W=frame((143.2,-189.9,6.5),(np.cos(gd),np.sin(gd),0),(-np.sin(gd),np.cos(gd),0),(0,0,1)); gw,gdp,gh=2.,1.4,4.2       # small gatehouse behind the balcony
    for M_,hw_,y0 in((W,gw,-gdp),(W@frame((0,0,0),(-1,0,0),(0,-1,0),(0,0,1)),gw,-gdp),(W@frame((0,0,0),(0,1,0),(-1,0,0),(0,0,1)),gdp,-gw),(W@frame((0,0,0),(0,-1,0),(1,0,0),(0,0,1)),gdp,-gw)):
        quad(g,M_,(-hw_,y0,0),(hw_,y0,0),(hw_,y0,gh),(-hw_,y0,gh),CL); bump(g,M_,-hw_-.15,hw_+.15,gh-.5,gh,.22,CL,y0); n_=5 if hw_==gw else 4; [bump(g,M_,-hw_-.1+(2*hw_+.2)*(i+.2)/n_,-hw_-.1+(2*hw_+.2)*(i+.8)/n_,gh,gh+.55,.2,CL,y0) for i in range(n_)]
        if hw_==gw: [quad(g,M_,(x-.14,y0-.03,2.45),(x+.14,y0-.03,2.45),(x+.14,y0-.03,3.35),(x-.14,y0-.03,3.35),'dark') for x in(-1.1,0,1.1)]; q=np.r_[[(-.55,.0),(.55,.0)],head(1.1,1.35,.55,8)]; poly(g,M_,q,y0-.03,'bronze'); ring(g,M_,0,1.35,.55,.75,-90,90,7,[ST],.08,y0)
    flat(g,[(W@np.array([x,y,0,1]))[:2] for x,y in((-gw,-gdp),(gw,-gdp),(gw,gdp),(-gw,gdp))],6.5+gh-.3,'sandpaver')
    y=np.linspace(-1,1,7 if lite else 13); q0=c((142.9,-194.)); q1=c((136.5,-186.6)); dd=(q1-q0)/np.hypot(*(q1-q0)); nn=np.array([-dd[1],dd[0]])       # low glass hood over the stairs
    X=np.array([[(*(q0+dd*(1.4+x)+nn*(.9+1.75*v)),7.+.45*x/7.+1.1*(1-v*v)) for v in y] for x in(0,7.6)]); grid(g,X,I['walkglass'],uv=np.array([[(x/1.1,v*1.9) for v in y] for x in(0,7.6)]),smooth=True,rnd=.5); [tube(g,X[i],.09,'cleanwhite',4,cap=False) for i in(0,1)]
    for v in(13.2,26.4,39.): p=np.array([np.interp(v,s,D[:,i]) for i in(0,1)]); h=np.interp(v,s,zu)-1.5; k_=int(np.searchsorted(s,v)); e=D[k_]-D[k_-1]; n=np.array([-e[1],e[0]])/np.hypot(*e); [turn(g,p+n*k*3.6,[(.55,-1.),(.55,h-.7),(.95,h)],CL,8 if lite else 14) for k in(-1,1)]
    # covered part over the road: a walk below, a platform above it under half a cylinder of glass, flat eaves on both sides
    w_=np.array([-d[1],d[0]]); W=frame((*M0,0),(*d,0),(*w_,0),(0,0,1)); L=50.; RV,ZV=5.35,15.9; HO=np.arange(.2,L,8.05); BE='castlelime'
    box(g,(L/2,0,11.),(L,11.5,1.2),0,I[BE],.5,T=W); g.add(np.array([(.05,-5.6,11.63),(L,-5.6,11.63),(L,5.6,11.63),(.05,5.6,11.63)])@W[:3,:3].T+W[:3,3],[[0,1,2,3]],[[(0,0),(L/1.,0),(L/1.,11.2),(0,11.2)]],I['walkpaver'],.5)
    box(g,(L/2,0,15.25),(L-.3,11.3,.7),0,I['parksoffit'],.5,T=W); box(g,(.0,0,15.3),(.3,9.9,.9),0,I['terraceblue'],.5,T=W)
    a=np.linspace(0,np.pi,13 if lite else 25); ga=np.linspace(np.arcsin(2.25/RV),np.pi-np.arcsin(2.25/RV),11 if lite else 21); xs=np.linspace(0,L,8)
    for fl in(False,True): grid(g,np.array([[(x,np.cos(b)*RV,ZV+np.sin(b)*RV) for b in ga] for x in xs])@W[:3,:3].T+W[:3,3],I['walkglass'],uv=np.array([[((x-.2)/2.0125,b*RV/1.05) for b in ga] for x in xs]),smooth=True,rnd=.5,flip=fl)
    for x in HO[1:]: tube(g,np.array([(x,np.cos(b)*(RV+.06),ZV+np.sin(b)*(RV+.06)) for b in ga])@W[:3,:3].T+W[:3,3],.2,'cleanwhite',4,cap=False)
    def hoop(x0,x1,r0,r1,foot,mat):       # flat band in the shape of the vault, with legs
        q=[(r0,foot)]+[(np.cos(b)*r0,ZV+np.sin(b)*r0) for b in a]+[(-r0,foot)]; o=[(r1,foot)]+[(np.cos(b)*r1,ZV+np.sin(b)*r1) for b in a]+[(-r1,foot)]; f=lambda P,x:np.array([(x,*p) for p in P])@W[:3,:3].T+W[:3,3]
        for P,Q,x,y_,fl in((q,o,x0,x0,False),(o,o,x0,x1,False),(q,q,x0,x1,True)): grid(g,np.stack([f(P,x),f(Q,y_)],1),I[mat],smooth=False,rnd=.5,flip=fl)
    hoop(-.28,.3,RV-.18,RV+.42,15.,'cleanwhite')
    for k in(-1,1):
        box(g,(L/2,k*5.75,18.2),(L,1.9,.2),0,I['slatealu'],.5,T=W); box(g,(-.12,k*5.8,18.16),(.3,2.,.42),0,I['cleanwhite'],.5,T=W); box(g,(L/2,k*6.72,18.16),(L,.1,.34),0,I['cleanwhite'],.5,T=W); box(g,(L/2,k*4.86,16.9),(L-.4,.06,2.5),0,I['parksoffit'],.5,T=W)
        box(g,(L/2,k*5.6,15.25),(L,.34,.8),0,I[BE],.5,T=W); box(g,(L/2,k*5.68,11.85),(L,.2,.34),0,I['beigepaver'],.5,T=W); [box(g,(L/2,k*5.68,z),(L,.07,.07),0,I[BE],.5,T=W) for z in(12.35,12.7)]
        for x in HO: box(g,(x,k*5.6,14.85),(.34,.34,6.5),0,I[BE],.5,T=W)
        for x0 in HO[:-1]:
            tt=np.linspace(0,1,7 if lite else 15); lo=14.95-1.35*np.abs(2*tt-1)**2.6; P=np.array([[(x0+.15+7.75*u,k*5.6,z),(x0+.15+7.75*u,k*5.6,14.95)] for u,z in zip(tt,lo)]); [grid(g,P@W[:3,:3].T+W[:3,3],I[BE],smooth=False,rnd=.5,flip=f_) for f_ in(False,True)]
            if fine: [box(g,(x,k*5.68,12.3),(.05,.05,.8),0,I[BE],.5,T=W) for x in np.arange(x0+.5,x0+8.,.55)]
    for x in(4.,27.2): [turn(g,M0+d*x+w_*k*4.4,[(.62,-.6),(.62,9.7),(.9,10.45)],'rawgranite',8 if lite else 14) for k in(-1,1)]
    Wh,_=face((99.6,-105.),(130.3,-95.5)); q=np.linalg.solve(np.c_[d,-Wh[:2,0]],Wh[:2,3]-M0); x_=q[1]; o=[(x_+np.cos(b)*r,ZV+np.sin(b)*r) for r,bb in((6.5,a),(5.5,a[::-1])) for b in bb]; poly(g,Wh,o,-.42,BE); R_=[(x_+np.cos(b)*6.5,ZV+np.sin(b)*6.5) for b in a]; grid(g,np.array([[(u,-.42,z),(u,0,z)] for u,z in R_])@Wh[:3,:3].T+Wh[:3,3],I[BE],smooth=False,rnd=.5)
    # the two smaller bridges east and west of it
    u=np.linspace(0,1,13 if fine else 7)
    for P,w in((((101.5,-219.7),(119.1,-247.)),4.6),(((182.7,-165.5),(199.5,-197.6)),4.6)): a,b=c(P[0]),c(P[1]); C=a+(b-a)*u[:,None]; z=-1.9+1.5*(1-(2*u-1)**2); band(C,w,z,np.minimum(-2.9-3.4*np.abs(2*u-1)**2.4+.9,z-.5),CL,'pavesand',cap=.8); dd=(b-a)/np.hypot(*(b-a)); nn=np.array([-dd[1],dd[0]]); k=5 if lite else 11; [box(g,(0,0,.5),(.34,.46,1.05),0,I[ST],.5,T=T((*(a+(b-a)*v+nn*e*(w/2-.1)),-1.9+1.5*(1-(2*v-1)**2)),rz=np.arctan2(dd[1],dd[0]))) for v in np.linspace(.01,.99,k) for e in(-1,1)]
    if fine:
        for v in np.arange(.06,.97,.13): p=a_=np.array((141.6,-187.6))+(np.array((175.3,-246.2))-np.array((141.6,-187.6)))*v; e=np.array((33.7,-58.6))/67.6; n=np.array([-e[1],e[0]]); z=.6-2.6*max(0,(v-.42)/.58)**1.5; [S.put('lw_lamp',[T((*(p+n*k*3.7),z))]) for k in(-1,1)]
        for v in np.arange(3.5,s[-1]-5.,5.3):
            p=np.array([np.interp(v,s,D[:,i]) for i in(0,1)]); k_=int(np.searchsorted(s,v)); e=D[k_]-D[k_-1]; n=np.array([-e[1],e[0]])/np.hypot(*e); [S.put('lw_lamp',[T((*(p+n*k*4.15),np.interp(v,s,zu)))]) for k in(-1,1)]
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
TENT=[(9.2,-178.5),(21.2,-192.3),(28.3,-186.1),(41.,-190.2),(49.2,-197.2),(53.,-204.5),(54.5,-210.6),(54.5,-219.),(53.2,-223.3),(49.4,-229.9),(42.2,-235.6),(33.6,-238.5),(23.,-239.1),(11.3,-236.3),(2.2,-226.2),(-1.8,-214.2),(2.9,-206.4),(21.2,-192.3)]
def _tent(lite):
    S=H.Scene(); g=S.g('tent'); O_=Polygon(TENT[1:-1]).buffer(0); ax=np.array((.63,-.777)); nx=np.array((-ax[1],ax[0])); c=np.array((26.,-212.)); A=np.array(O_.exterior.coords)[:-1]-c; s0,s1=(A@ax).min()+1.2,(A@ax).max()-.4; n=17 if lite else 33; m=9 if lite else 17; G=[]; R=[]
    for s in np.linspace(s0,s1,n):
        q=LineString([c+ax*s-nx*60,c+ax*s+nx*60]).intersection(O_); e=np.array(q.coords if q.geom_type=='LineString' else max(q.geoms,key=lambda a:a.length).coords); v=(e-c)@nx; v=np.sort(v); u=(s-s0)/(s1-s0); ph=(u*4.6+.25)%1.; fold=abs(2*ph-1)*1.5-.75; w=np.linspace(0,1,m); hgt=7.8*max(.0,1-abs(2*u-.94)**2.5); R.append(ph); G.append([(*(c+ax*s+nx*(v[0]+(v[1]-v[0])*k)),9.2+hgt*(1-(2*k-1)**2)+fold*(.25+.75*(1-(2*k-1)**2))) for k in w])
    G=np.array(G); grid(g,G,I['cleanwhite'],smooth=False,rnd=.5,flip=True); grid(g,G-[0,0,.12],I['panelivory'],smooth=False,rnd=.5)
    K=[i for i in range(1,n-1) if min(R[i],1-R[i])<=min(min(R[i-1],1-R[i-1]),min(R[i+1],1-R[i+1]))]
    for i in K: tube(g,G[i]+[0,0,.12],.20,'silverpanel',4,cap=False); [tube(g,np.array([(*G[i][j][:2],0),G[i][j]+[0,0,5.5]]),.24,'cleanwhite',5,cap=False) for j in(0,-1)]
    tube(g,np.r_[G[:,0],G[-1],G[::-1,-1],G[0][::-1]],.14,'silverpanel',4,cap=False)
    k_=3 if lite else 7; d_=9.2/k_       # stepped seats under the tent
    for k in range(k_): q=O_.buffer(-1.-k*d_); z=3.9-k*3.8/k_; a=ccw(np.array(q.exterior.coords)[:-1]); l_=len(a); ringtop(g,q,q.buffer(-d_-.05),z,'granite'); g.add(np.r_[np.c_[a,np.full(l_,z-.01 if k else -1.)],np.c_[a,np.full(l_,z+(3.8/k_ if k else 0.))]],[[i,(i+1)%l_,(i+1)%l_+l_,i+l_][::-1 if k else 1] for i in range(l_)],None,I['granite'],.5)
    flat(g,np.array(O_.buffer(-10.).exterior.coords)[:-1],.15,'sandpaver'); return S
def _far_(lite):
    S=H.Scene(); g=S.g('gold'); lottecity.gold(g,lite); lottecity.dark(S.g('dark'),lite); return S
def made(c,f,parts): return lambda:centred(c,f(True),f(False),parts)
MAKE=dict(lwhall=made((20.,-40.),_hall,[pt('lwroof',20.,-52.,56.,(.1,-.7,.7)),pt('lwfront',78.,-109.5,36.)]),lwhotel=made((170.6,9.),_hotel,[]),lwstore=made((60.,20.),_store,[]),lwtheatre=made((180.,-66.),_theatre,[pt('lwtheatre',196.,-78.5,26.5)]),lwbridge=made((142.,-180.),_bridge,[pt('lwbridge',160.,-226.,.5,(-1.,0,0)),pt('lwbalcony',146.,-196.,8.,(.4,-.9,0))]),lwtent=made((26.,-212.),_tent,[]),lwtwins=made((0.,40.),_far_,[]))
