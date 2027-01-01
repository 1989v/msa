"""Fronts on Insadong-gil that stand apart from their neighbours: the two-storey timber house of an old art dealer, the tavern with balconies of flowers, and the hotel with the red steel screen and its yard.
Outlines come from the map; storeys, openings, roofs, railings and colours are read from photographs; rear walls are estimated.
Coordinates are metres from the anchor, x east, y north. Returns (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
from seomun import bx,put_,pane,beam,wall_,twin
from sayuwon import ccw,side,lid
from chinastreet import clutter,plainwall
from chinatown import A_,E4,both,eaves
from insadong import letters,label,blade,awning,room,frames,window,face,shelves,table,cards,bush,ground,hexwall,rows_,garment,STOCK
def plank(g,W,x0,x1,z,d=1.,mat='umberboard'): bx(g,((x0+x1)/2,-d/2+.1,z),(x1-x0,d,.16),mat,W)
def tongin(q=(),front=2,z=0.):
    """timber house over the pavement: shops with orange awnings, a balcony with a pierced rail, windows with white shutters, a long tiled roof"""
    def make(g,fine):
        Q=ccw(q); a,b=Q[front],Q[(front+1)%4]; L=float(np.linalg.norm(b-a)); D=float(np.linalg.norm(Q[(front+2)%4]-b)); W=wall_(a,b,z); r=np.random.default_rng(3); wood='umberboard'; post='hanokwood'; h1,h2=3.35,6.05
        for i in range(4):
            if i!=front: c,d=Q[i],Q[(i+1)%4]; side(g,c,d,z-1,z+h1,'umberbrick'); side(g,c,d,z+h1,z+h2+.2,'plaster')
        bx(g,(L/2,.05,-.06),(L,.7,.36),'ashstone',W); n=5; X=np.linspace(.15,L-.15,n+1)
        for x in X: bx(g,(x,.02,(h2+.1)/2),(.24,.24,h2+.1),post,W)
        for i in range(n):
            x0,x1=X[i]+.12,X[i+1]-.12; k=np.random.default_rng(40+i)
            if i==n-1:                                                        # way in, with a stone figure
                room(g,fine,W,x0,x1,.1,h1-.55,2.6,'wallpale','ashstone'); bx(g,((x0+x1)/2,-.03,h1-.36),(x1-x0,.06,.34),'paperwall',W); fine and letters(g,W,(x0+x1)/2,h1-.36,.24,'통인가게','blackmetal',-.07,1.2)
                S_=put_(W,((x0+x1)/2+.2,1.4,.1)); lathe(g,[(.30,0),(.34,.25),(.26,.5),(.30,1.),(.24,1.3),(.17,1.42),(.24,1.6),(.22,1.85),(.10,2.0),(0,2.05)],9 if fine else 6,I['ashstone'],c=S_); continue
            room(g,fine,W,x0,x1,.1,h1-.3,1.5,'panelivory'); frames(g,fine,W,x0,x1,.1,h1-.3,3,'blackmetal',.05,(.78,)); fine and (shelves(g,fine,W,x0+.1,x1-.1,.5,2.5,1.4,STOCK[('pot','craft','paper','pot')[i]],k,4,i in(0,3)),table(g,fine,W,(x0+x1)/2,-.75,1.7,.55,.85,STOCK['craft'],k,'edgewhite',2,.05))
            awning(g,fine,W,X[i]+.1,X[i+1]-.05,h1-.18,1.75,.75,'terracotta' if i else 'discream',.20)
        plank(g,W,-.35,L+.35,h1+.06,1.25); bx(g,(L/2,-.42,h1-.06),(L+.5,.14,.22),post,W)      # balcony
        zr=h1+.14; y=-1.08
        for z0,hh in((zr+.02,.14),(zr+.78,.12)): bx(g,(L/2,y,z0+hh/2),(L+.7,.10,hh),post,W)
        bx(g,(L/2,y,zr+.45),(L+.7,.05,.36),wood,W); bx(g,(L/2,y,zr+.69),(L+.7,.04,.05),wood,W)
        for x in np.arange(-.3,L+.35,.95 if fine else 2.4): bx(g,(x,y,zr+.44),(.11,.12,.9),post,W); fine and x+.9<L+.3 and [bx(g,(x+.48+s*.22,y-.03,zr+.45),(.20,.02,.07),'blackstone',W) for s in(-1,1)]
        for s,x in((-1,-.35),(1,L+.35)): bx(g,(x,-.5,zr+.42),(.08,1.2,.84),wood,W)
        face(g,W,L,h1+.1,h2+.1,'umberboard',.5,y=.10)
        for i in range(n):                                                  # windows with white shutters
            x=(X[i]+X[i+1])/2; w=1.75 if i else 1.45; zc=zr+1.45; window(g,fine,W,x,zc,w,1.75,'blackmetal','bayglass',2,y=.06,r=r.random())
            for s in(-1,1): V=W@T((x+s*(w/2+.12),0,0),rz=s*.95); bx(g,(s*.34,-.02,zc),(.66,.05,1.85),'edgewhite',V); fine and bx(g,(s*.34,-.05,zc),(.70,.03,.04),'wallpale',V)
        if fine: [(rod(g,put_(W,(x,-.25,h2-.2)),put_(W,(x,-.25,h2+.1)),.015,'blackmetal',4),lathe(g,[(.03,-.25),(.10,-.22),(.11,0),(.03,.06)],6,I['ledline'],c=put_(W,(x,-.25,h2-.22)))) for x in X[1:-1]]
        eaves(g,fine,L/2,h2+.16,L+1.9,D+2.5,1.55,(.34,.34),'darktile',.90,y=D/2-.1,W=W,under='umber',beasts=False,disc='discream')
        if fine: [rod(g,put_(W,(x,.1,h2+.36)),put_(W,(x,-1.15,h2+.13)),.05,post,5) for x in np.arange(-.3,L+.4,.36)]
        label(g,fine,W,X[3]-1.,h2-.02,1.5,.52,'통인가게','hanokwood','discream',y=-.95,deep=.07)
        for x,w,m,t_,ink in((4.2,1.0,'yellow','찻집','postred'),(8.6,1.3,'postred','커피','edgewhite'),(12.6,1.5,'blackmetal','화랑','boomyellow')): label(g,fine,W,x,zr+.45,w,.68,t_,m,ink,y=y-.06,deep=.05)
        V=W@T((L+.2,-1.9,0),rz=0); bx(g,(0,0,.75),(1.5,.7,1.5),'darkgranite',V); bx(g,(0,0,1.95),(1.4,.5,.9),'blackmetal',V); bx(g,(0,-.26,1.95),(1.1,.02,.66),'edgewhite',V); eaves(g,False,0,2.45,1.8,1.0,.35,(.05,.05),'darktile',.9,W=V,under='umber',beasts=False)
    F,N=both(make); W=wall_(ccw(q)[front],ccw(q)[(front+1)%4],z); return F,N,[pt('is_tongin',*put_(W,(7.5,-1.3,5.2)))]
def fret(g,W,x0,x1,z0,z1,y,mat='brownsteel',t=.035):
    """railing of linked squares"""
    for z in(z0,z1): bx(g,((x0+x1)/2,y,z),(x1-x0,.05,t*1.5),mat,W)
    h=z1-z0; n=max(1,int(round((x1-x0)/h))); w=(x1-x0)/n
    for i in range(n):
        x=x0+w*(i+.5); [bx(g,(x+s*w/2,y,(z0+z1)/2),(t,.04,h),mat,W) for s in((-1,1) if i==0 else (1,))]
        for dx,dz,a,b in((0,.20,w*.55,t),(0,-.20,w*.55,t),(-.27*w,0,t,h*.42),(.27*w,0,t,h*.42),(0,.36,t,h*.28),(0,-.36,t,h*.28),(-.39*w,0,w*.24,t),(.39*w,0,w*.24,t)): bx(g,(x+dx,y,(z0+z1)/2+dz*h),(a,.035,b),mat,W)
def flowers(g,fine,W,x0,x1,z,y,r,mat='discream'):
    """box of flowers on a railing"""
    bx(g,((x0+x1)/2,y,z),(x1-x0,.26,.24),'umberboard',W); n=int((x1-x0)/(.13 if fine else .5))
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n; p=put_(W,(x,y+r.uniform(-.10,.10),z+.14+r.uniform(.05,.26))); bush(g,p-[0,0,.10],.15 if fine else .3,4,r)
        for _ in range(2 if fine else 1): u=r.normal(size=3); u/=np.linalg.norm(u); v=np.cross(u,[.3,.2,1.]); v/=np.linalg.norm(v); c=p+r.normal(size=3)*.05+[0,0,.06]; s=.055 if fine else .14; twin(g,[c-u*s-v*s,c+u*s-v*s,c+u*s+v*s,c-u*s+v*s],mat,r.random())
def lamp(g,W,x,y,z,R=.17,mat='ringorange',fine=1): lathe(g,[(.05,-.26),(R,-.14),(R*1.1,0),(R,.14),(.05,.26)],8 if fine else 5,I[mat],c=put_(W,(x,y,z))); bx(g,(x,y,z+.28),(.12,.12,.05),'blackmetal',W); bx(g,(x,y,z-.28),(.12,.12,.05),'blackmetal',W)
def tavern(q=(),front=0,z=0.,h=17.4):
    """shops below, two storeys of balconies with flower boxes and fretwork, boards and brick between them, two tiled storeys above"""
    def make(g,fine):
        Q=ccw(q); r=np.random.default_rng(9); n=len(Q)
        for i in range(n):
            if i!=front: a,b=Q[i],Q[(i+1)%n]; plainwall(g,fine,wall_(a,b,z),float(np.linalg.norm(b-a)),0,h,5,'creamrender',np.random.default_rng(60+i),'drumgrey')
        a,b=Q[front],Q[(front+1)%n]; L=float(np.linalg.norm(b-a)); W=wall_(a,b,z); side(g,a,b,z-1.5,z+.02,'ashstone'); X=np.linspace(0,L,5)
        for i,(kind,name,board,ink,stock) in enumerate((('rack','한복','blackmetal','edgewhite','cloth'),('glass','도장','discream','blackmetal','craft'),('glass','필방','ironbrown','honeypanel','paper'),('food','칼국수','maroon','edgewhite','sweet'))): ground(g,fine,W@T((X[i],0,0)),X[i+1]-X[i],kind,np.random.default_rng(70+i),2.75,1.05,'umberbrick',board,ink,name,None,'blackmetal',stock)
        z1,z2,z3=3.8,7.3,10.6
        for z0,zt,y0 in((z1,z2,0),(z2,z3,0)): face(g,W,L,z0,zt,'umberboard' if z0>z1 else 'jeondol',.5,True,y=.9)
        bx(g,(L/2,.45,z1+.02),(L,1.1,.24),'jeondol',W); bx(g,(L/2,.45,z2),(L,1.1,.5),'umberboard',W); bx(g,(L/2,.1,z3+.15),(L,.5,.5),'umberboard',W)
        for x in X: bx(g,(min(max(x,.3),L-.3),.35,(z1+z2)/2),(.6,1.1,z2-z1),'jeondol',W); bx(g,(min(max(x,.35),L-.35),.35,(z2+z3)/2),(.7,1.1,z3-z2),'umberboard',W)
        for i in range(4):
            x0,x1=max(X[i],0)+.34,min(X[i+1],L)-.34; xm=(x0+x1)/2; k=np.random.default_rng(80+i)
            for lv,z0 in enumerate((z1+.15,z2+.25)):
                if lv==1 and i==0: window(g,fine,W,xm,z0+1.5,x1-x0,2.3,'blackmetal','bayglass',1,y=.25); continue
                pane(g,W,x0,x1,z0,z0+2.9,'blackstone',y=.86); [bx(g,(x,.02,z0+1.45),(.07,.07,2.9),'blackmetal',W) for x in(x0+.03,xm,x1-.03)]; bx(g,(xm,.02,z0+2.55),(x1-x0,.07,.07),'blackmetal',W)
                if fine: fret(g,W,x0,x1,z0+.14,z0+.74,-.04)
                else: bx(g,(xm,-.04,z0+.45),(x1-x0,.05,.6),'brownsteel',W)
                for s in(0,1): flowers(g,fine,W,x0+.1+s*(x1-x0)/2,x0+(s+1)*(x1-x0)/2-.1,z0+.84,-.16,k,'discream' if lv==0 else 'boomyellow')
                fine and [(lamp(g,W,x0+(x1-x0)*t,.45,z0+2.1,.2,'ledline')) for t in(.3,.7)]
                if lv==0: awning(g,fine,W,x0-.2,x1+.2,z0+3.15,.95,.62,'postred',.22,'전통찻집','edgewhite',y=.0)
                fine and bush(g,put_(W,(xm,-.3,z0+.30)),.26,26,k,'sprig')
        for x in(X[1]-.1,X[2],X[3],L-.3): lamp(g,W,x,-.42,z2+1.5,.21,'ringorange',fine)
        eaves(g,fine,X[1]/2,z2+.05,X[1]-.1,1.4,.55,(.05,.05),'darktile',.99,y=.25,W=W,under='umber',beasts=False,disc='darktile',bare=True); eaves(g,fine,(X[3]+L)/2+.9,z2-.10,2.6,1.2,.5,(.05,.05),'darktile',.99,y=.25,W=W,under='umber',beasts=False,disc='darktile',bare=True)
        if fine: letters(g,W,L*.52,z2+.08,.62,'풍경이 있는 찻집','postgreen',-.13,1.1); letters(g,W,L*.44,z3+.15,.70,'인사동 전통주점','skypaint',-.17,1.15)
        quad(g,put_(W,[(0,.06,z3+.4),(L,.06,z3+.4),(L,.06,h),(0,.06,h)]),'creamrender',[(0,0),(L,0),(L,h-z3),(0,h-z3)])
        for a_,b_ in rows_(z3+.5,h-.3,2):
            for i in range(6): x=L*(i+.5)/6; window(g,fine,W,x,a_+(b_-a_)*.52,L/6-.7,1.7,'blackmetal','bayglass',2,y=.03,r=r.random())
            [bx(g,(L*i/6,-.06,(a_+b_)/2),(.5,.24,b_-a_),'creamrender',W) for i in range(7)]
        clutter(g,fine,Q,z+h-.5,'creamrender',np.random.default_rng(5),True,'concrete'); eaves(g,fine,L/2,h+.1,L+.9,1.5,.5,(.12,.12),'darktile',.97,y=.1,W=W,under='umber',beasts=False,disc='darktile',bare=True)
        x=L-.35; z0=4.6                                                        # column of signs at the corner
        for hh,t_,m,ink in((.8,'액자','yellow','blackmetal'),(1.0,'생맥주','boomyellow','maroon'),(1.1,'한지','blackmetal','discream'),(.9,'칠보','maroon','discream'),(1.,'서예','navy','skycloth'),(1.1,'도장','ringorange','maroon'),(1.1,'부채','edgewhite','blackmetal')): blade(g,fine,W,x,z0+hh/2,.85,hh-.06,t_,m,ink,.15); z0+=hh
    F,N=both(make); return F,N,[]
def pavilion(g,fine,x,y,z,R=2.0):
    """six posts of orange timber under a tiled roof"""
    a=np.arange(6)*np.pi/3+.3; P=np.c_[x+R*np.cos(a),y+R*np.sin(a)]
    for p in P: rod(g,(*p,z),(*p,z+2.7),.11,'honeypine',8 if fine else 5); bx(g,(*p,z+.1),(.34,.34,.2),'ashstone')
    for i in range(6): b,c=P[i],P[(i+1)%6]; beam(g,(*b,z+2.6),(*c,z+2.6),.14,.22,'honeypine'); beam(g,(*b,z+2.25),(*c,z+2.25),.10,.10,'honeypine'); i and beam(g,(*b,z+.48),(*c,z+.48),.34,.07,'honeypine')
    m=7 if fine else 3; U=np.linspace(0,1,m); E=P-[x,y]
    for i in range(6):
        b,c=E[i]*1.62,E[(i+1)%6]*1.62; rows=[]
        for u in U: s=1-u*.96; zz=z+2.75+1.75*u**1.25; V=np.linspace(0,1,9 if fine else 3); rows.append([(x+(b[0]*(1-v)+c[0]*v)*s,y+(b[1]*(1-v)+c[1]*v)*s,zz+.30*(abs(2*v-1)**3)*(1-u)) for v in V])
        G=A_(rows); grid(g,G,I['darktile'],smooth=True,rnd=.5); D=G-[0,0,.10]; grid(g,D,I['umberboard'],smooth=True,rnd=.4,flip=True); e=np.stack([G[0],D[0]]); grid(g,e,I['darktile'],smooth=False,flip=True); sweep(g,A_([(-.07,-.08),(.07,-.08),(.07,.09),(-.07,.09)]),A_([G[j][0]+[0,0,.06] for j in range(m)]),I['darktile'],rnd=.3)
    lathe(g,[(.20,0),(.14,.15),(.22,.3),(.12,.5),(.15,.62),(0,.85)],8 if fine else 5,I['darktile'],c=(x,y,z+4.5))
def screenhotel(q=(),front=9,sides=(),z=0.,podium=20.5,h=45.,setback=13.,yard=None):
    """podium behind the red steel screen on the street, with blades along the yard, a round white post at the corner, and the hotel set back on top"""
    from shapely.geometry import Polygon
    def make(g,fine):
        Q=ccw(q); r=np.random.default_rng(4); n=len(Q); a,b=Q[front],Q[(front+1)%n]; L=float(np.linalg.norm(b-a)); W=wall_(a,b,z); side(g,a,b,z-1.5,z+.02,'ashstone')
        ground(g,fine,W,L*.62,'glass',np.random.default_rng(1),3.4,1.1,'rosebrick','rosebrick','honeypanel','양갱',None,'blackmetal','sweet'); ground(g,fine,W@T((L*.62,0,0)),L*.38,'gallery',np.random.default_rng(2),3.9,.6,'blackmetal','blackmetal','edgewhite','',None,'blackmetal','paper')
        hexwall(g,fine,W,L,4.5,podium,r,'oxidesteel'); bx(g,(L/2,.3,podium+.15),(L+.1,1.,.3),'drumgrey',W)
        if fine: label(g,fine,W,L*.80,5.4,3.4,.9,'안녕인사동','oxidesteel','edgewhite',y=-.25)
        bx(g,(L*.64,-.35,2.9),(1.5,.06,3.9),'maroon',W)
        for i in range(n):
            if i==front: continue
            a,b=Q[i],Q[(i+1)%n]; L_=float(np.linalg.norm(b-a)); V=wall_(a,b,z)
            if i in sides:
                side(g,a,b,z-1.5,z+4.3,'charbrick'); k=max(1,int(round(L_/8)))
                for j,(z0,z1) in enumerate(rows_(4.5,podium,4)):
                    pane(g,V,0,L_,z0,z1,'bayglass',y=.25,cell=(2.,z1-z0)); bx(g,(L_/2,-.05,z0+.02),(L_,.5,.26),'fairface',V)
                    for zz in np.arange(z0+.25,z1-.05,.24 if fine else .9): bx(g,(L_/2,-.02,zz),(L_,.16,.05 if fine else .2),'oxidesteel',V)
                    for x in np.linspace(.06,L_-.06,max(2,int(L_/(1.0 if fine else 3.)))): bx(g,(x,-.10,(z0+z1)/2),(.06,.10,z1-z0),'oxidesteel',V)
                    for x in ([] if k<2 else np.linspace(0,L_,k+1)[1:-1]+(1.5 if j%2 else 0)): x<L_-.3 and bx(g,(x,-.08,(z0+z1)/2),(.26,.3,z1-z0),'fairface',V)
            else: plainwall(g,fine,V,L_,0,podium,5,'greyrender',np.random.default_rng(90+i),'drumgrey',3.4,1.8)
        clutter(g,fine,Q,z+podium-.5,'greyrender',r,False,'concrete')
        d=(Q[(front+1)%n]-Q[front])/L; inn=A_([-d[1],d[0]]); P=Polygon(Q); C=Q.mean(0); far_=A_([Q[front]+inn*setback-d*60,Q[front]+inn*setback+d*80,Q[front]+inn*140+d*80,Q[front]+inn*140-d*60]); t=P.buffer(-1.2).intersection(Polygon(far_)).simplify(1.); t=max(getattr(t,'geoms',[t]),key=lambda e:e.area); K=ccw(A_(t.exterior.coords)[:-1]); m=len(K)
        for i in range(m):
            a,b=K[i],K[(i+1)%m]; L_=float(np.linalg.norm(b-a)); V=wall_(a,b,z+podium)
            if L_<.4: continue
            side(g,a,b,z+podium-.5,z+h,'wallpale',rnd=.5); k=max(1,int(L_/3.4))
            for j,(z0,z1) in enumerate(rows_(.3,h-podium-1.,8)):
                for c in range(k): x=L_*(c+.5)/k; L_>3 and (bx(g,(x,-.03,(z0+z1)/2),(L_/k*.66,.07,(z1-z0)*.66),'blackmetal',V),pane(g,V,x-L_/k*.30,x+L_/k*.30,z0+(z1-z0)*.2,z0+(z1-z0)*.8,'bayglass',y=-.075,rnd=r.random(),cell=(L_/k*.3,2.)))
        clutter(g,fine,K,z+h-.4,'wallpale',r,True,'concrete')
        if yard: pavilion(g,fine,*yard,z)
    F,N=both(make); W=wall_(ccw(q)[front],ccw(q)[(front+1)%len(q)],z); return F,N,[pt('is_screen',*put_(W,(8.,-.5,8.5)))]
MAKE=dict(tonginhouse=tongin,insatavern=tavern,screenhotel=screenhotel)
