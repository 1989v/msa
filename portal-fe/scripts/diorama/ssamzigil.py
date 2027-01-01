"""Ssamziegil, the market of craft shops on Insadong-gil: a ramp climbs round a narrow court past four storeys of shops, behind a row of old low shops with planted roofs, a dark brick tower with the yellow sign and a screen of upright slats.
The outline, the court and the low shops come from the map. The heights, the slope of the ramp, the glass and timber walls and what stands in the court are read from photographs of the court and the street front; the sides towards the back lanes are estimated.
Coordinates are the metres of the place; the maker shifts them to its anchor. Returns (far, near, parts)."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
from seomun import bx,put_,pane,beam,wall_,twin
from sayuwon import ccw,side,lid
from chinatown import A_,E4,both
from insadong import letters,label,awning,shelves,frames,room,table,cards,pots,bush,window,ground,plainwall,STOCK,CLOTH,rack
COURT=A_([(108.27,-126.96),(112.94,-131.61),(116.32,-129.73),(131.64,-142.72),(137.44,-137.78),(121.4,-120.51),(116.72,-123.17)])
RING=A_([(96.8,-122.6),(107.3,-132.4),(121.6,-145.3),(127.1,-150.2),(132.3,-155.2),(140.5,-149.4),(135.9,-144.6),(137.2,-143.7),(146.3,-136.1),(139.2,-128.4),(123.8,-109.8),(108.1,-117.5),(103.5,-119.6)])
FRONT=(A_([96.8,-122.6]),A_([132.3,-155.2])); GATE=(10.7,15.1); TOWER=10.6
LEVEL=(0.,4.0,7.4,10.8); WALK=2.2; TOP=10.8; WOODTOP=13.0
def ways():
    """the ramp: for every side of the court its ends and how far it has climbed there, as a share of one round"""
    n=len(COURT); L=[float(np.linalg.norm(COURT[(i+1)%n]-COURT[i])) for i in range(n)]; climb=sum(L[:5]); s=0; out=[]
    for i in range(n): a=min(1.,s/climb); s+=L[i]; out.append((COURT[i],COURT[(i+1)%n],a,min(1.,s/climb)))
    return out
def height(k,u): z0=LEVEL[k-1]; return z0+(LEVEL[k]-z0)*u
def out_(a,b,o): d=(b-a)/np.linalg.norm(b-a); return A_([d[1],-d[0]])*o      # away from the court
def mitre(o):
    """the court widened by o, corner for corner"""
    n=len(COURT); Q=[]
    for i in range(n): p,a,b=COURT[i-1],COURT[i],COURT[(i+1)%n]; n1,n2=out_(p,a,1.),out_(a,b,1.); m=(n1+n2)/(1+n1@n2); Q.append(a+m*o)
    return A_(Q)
def rail(g,fine,p,q,h=1.15,mat='blackmetal',pitch=.15):
    """railing of flat bars from p to q"""
    p,q=A_(p),A_(q); L=float(np.linalg.norm(q-p)); d=(q-p)/L; U=A_([0,0,1.]); beam(g,p+U*h,q+U*h,.06,.05,mat); beam(g,p+U*.10,q+U*.10,.03,.04,mat)
    if not fine: twin(g,[p+U*.1,q+U*.1,q+U*h,p+U*h],'netting',.4); return
    for t in np.arange(pitch/2,L,pitch): c=p+d*t; twin(g,[c-d*.014+U*.10,c+d*.014+U*.10,c+d*.014+U*h,c-d*.014+U*h],mat)
    for t in np.arange(0,L+.1,max(1.6,L/max(1,round(L/1.8)))): c=p+d*min(t,L); bx(g,(*c[:2],c[2]+h/2),(.05,.05,h),mat)
def gallery(g,fine,r):
    """slabs of the ramp, the railing along the court and the shops behind"""
    Q=mitre(WALK); n=len(COURT); W_=ways(); R=mitre(0.)
    for i,(a,b,u,v) in enumerate(W_):
        oa,ob=Q[i],Q[(i+1)%n]; L=float(np.linalg.norm(b-a)); street=i in(1,2)
        for k in(1,2,3):
            za,zb=height(k,u),height(k,v)
            if k==1 and i==0: continue                                   # the way in
            quad(g,[(*a,za),(*b,zb),(*ob,zb),(*oa,za)][::-1],'precast',rnd=.5); quad(g,[(*a,za-.34),(*b,zb-.34),(*ob,zb-.34),(*oa,za-.34)],'concrete',rnd=.35)
            if za>.5 or k>1: quad(g,[(*b,zb-.42),(*a,za-.42),(*a,za+.06),(*b,zb+.06)],'fairface',rnd=.7)
            else: quad(g,[(*b,0),(*a,0),(*a,za+.06),(*b,zb+.06)],'fairface',rnd=.7)
            if not street or k==1: rail(g,fine,(*a,za+.04),(*b,zb+.04),pitch=.17)
            if fine and not street: [bush(g,(*(a+(b-a)*t),za+(zb-za)*t+.15),r.uniform(.22,.4),14,r,flat=1.5) for t in r.uniform(.05,.95,max(1,int(L/4)))]
        if street: continue
        m=max(1,int(round(np.linalg.norm(ob-oa)/3.9)))
        for k in range(4):
            for j in range(m):
                t0,t1=j/m,(j+1)/m; tm=(t0+t1)/2; um=u+(v-u)*tm; zf=0. if k==0 else height(k,um)
                if k==3 and i in(4,): continue                             # open terrace on the long side
                if i==0 and k==0: continue
                top=(height(k+1,um) if k<3 else TOP+3.3)-.36
                if top-zf<2.0: continue
                W=wall_(oa+(ob-oa)*t1,oa+(ob-oa)*t0,zf); w=float(np.linalg.norm(ob-oa))/m; hi=min(2.75,top-zf-.1)
                [bx(g,(x,-.02,(top-zf)/2),(.26,.30,top-zf),'fairface',W) for x in(.13,)]; bx(g,(w/2,0,(hi+top-zf)/2),(w,.12,max(.05,top-zf-hi)),'fairface',W)
                timber=i==3 and k>=2
                if timber: wood(g,fine,W,0,w,0,hi,r); continue
                room(g,fine,W,.26,w,.06,hi,1.6,'panelivory'); frames(g,fine,W,.26,w,.06,hi,3,'blackmetal',.05,(.82,)); q=np.random.default_rng(r.integers(1<<30)); pal=STOCK[('craft','pot','cloth','paper','craft')[int(q.integers(5))]]
                if fine: shelves(g,fine,W,.35,w-.1,.4,hi-.35,1.5,pal,q,3 if k<2 else 2,q.random()<.25); q.random()<.5 and table(g,fine,W,w*.35,.55,w*.34,.5,.6,pal,q,'honeypine',2,.1); k<2 and q.random()<.4 and rack(g,fine,W,.6,w-.5,-.45,1.5,CLOTH,q,.2,.9)
                if q.random()<.55: label(g,fine,W,w*.5,hi+.02,w*.5,.34,('공예','도자기','한지','자수','매듭','은공예','염색','목공예','칠보','모자','인형','향')[int(q.integers(12))],('edgewhite','blackmetal','yellow','postred','honeypine')[int(q.integers(5))],'maroon',y=-.06,deep=.05)
def wood(g,fine,W,x0,x1,z0,z1,r,mat='palewood'):
    """upright boards of uneven tone"""
    w=.16 if fine else 1.2
    for x in np.arange(x0,x1-.01,w): e=min(x+w*.9,x1); quad(g,put_(W,[(x,-.03,z0),(e,-.03,z0),(e,-.03,z1),(x,-.03,z1)]),mat,[(z0,x),(z0,e),(z1,e),(z1,x)],r.random())
    quad(g,put_(W,[(x0,.0,z0),(x1,.0,z0),(x1,.0,z1),(x0,.0,z1)]),'umber')
def glasswall(g,fine,r):
    """side of the court towards the street: open below, a band of glass that follows the ramp, timber above"""
    for i,(a,b,u,v) in enumerate(ways()):
        if i not in(1,2): continue
        L=float(np.linalg.norm(b-a)); W=wall_(b,a); z=lambda k,x:height(k,v+(u-v)*x/L); m=max(2,int(round(L/1.55)))
        for j in range(m):
            x0,x1=L*j/m,L*(j+1)/m; quad(g,put_(W,[(x0,0,z(2,x0)+.06),(x1,0,z(2,x1)+.06),(x1,0,z(3,x1)-.42),(x0,0,z(3,x0)-.42)]),'greenglass',[(0,0),(1,0),(1,1),(0,1)],r.random()); fine and bx(g,(x0,-.03,(z(2,x0)+z(3,x0))/2-.2),(.05,.06,z(3,x0)-z(2,x0)-.4),'satinsteel',W)
        fine and beam(g,put_(W,(0,-.03,(z(2,0)+z(3,0))/2-.5)),put_(W,(L,-.03,(z(2,L)+z(3,L))/2-.5)),.05,.05,'satinsteel')
        w=.17 if fine else 1.3
        for x in np.arange(0,L-.01,w):
            e=min(L,x+w*.9); q=r.random(); quad(g,put_(W,[(x,-.05,z(3,x)-.02),(e,-.05,z(3,e)-.02),(e,-.05,WOODTOP),(x,-.05,WOODTOP)]),'palewood',[(0,x),(0,e),(3,e),(3,x)],q)
        quad(g,put_(W,[(0,-.01,z(3,0)-.1),(L,-.01,z(3,L)-.1),(L,-.01,WOODTOP),(0,-.01,WOODTOP)]),'umber'); bx(g,(L/2,.1,WOODTOP+.05),(L,.45,.12),'zincsteel',W)
        if i==2:
            [window(g,fine,W,x,11.3,1.5,.62,'drumgrey','bayglass',1,y=-.05) for x in(L*.62,L*.42)]; bx(g,(L-.25,-.14,11.1),(.42,.14,4.0),'limepaint',W)
            for x in np.linspace(1.,L-1.,5): bx(g,(x,.2,1.9),(.34,.34,3.8),'fairface',W)
def street(g,fine,r):
    """front on the street"""
    a,b=FRONT; L=float(np.linalg.norm(b-a)); W=wall_(a,b)
    quad(g,put_(W,[(0,0,0),(TOWER,0,0),(TOWER,0,12.3),(0,0,12.3)]),'umberbrick',[(0,0),(TOWER,0),(TOWER,12.3),(0,12.3)]); bx(g,(TOWER/2,.15,12.36),(TOWER+.1,.5,.14),'zincsteel',W)
    quad(g,put_(W,[(TOWER,0,0),(TOWER,4.3,0),(TOWER,4.3,12.3),(TOWER,0,12.3)]),'umberbrick',[(0,0),(4.3,0),(4.3,12.3),(0,12.3)])
    for x in(TOWER-3.95,TOWER-2.25):                                                     # the yellow sign: two figures with round heads
        s=LineString([(0,3.05),(-.02,2.1),(-.62,.12)]).buffer(.33,6).union(LineString([(.05,1.75),(.68,.12)]).buffer(.33,6)).union(LineString([(0,3.0),(0,3.2)]).buffer(.38,6)).simplify(.02); extrude(g,A_(s.exterior.coords)[:-1],.34,I['yellow'],T=W@T((x,-.2,6.3),s=.80),rnd=.6)
        if fine: [bx(g,(x+o*.8,-.345,8.80),(.05,.02,.06),'blackmetal',W) for o in(-.12,.12)]
    fine and letters(g,W,TOWER-1.35,9.5,.62,'쌈지길','rosepaint',-.10,1.02,t=.13); bx(g,(2.5,-.06,8.1),(3.6,.05,5.0),'edgewhite',W)
    if fine: [bx(g,(2.5+dx,-.095,8.1+dz),(w_,.02,h_),m,W,.5) for dx,dz,w_,h_,m in((-.7,.9,1.5,2.6,'discream'),(.8,-.2,1.2,2.0,'rosecloth'),(-.4,-1.6,2.1,.9,'skycloth'),(.9,1.7,1.0,.5,'maroon'))]
    # slats, in two storeys, with the slabs of the galleries between them
    for z0,z1 in((4.9,7.0),(8.0,10.4),(11.2,12.2)):
        for x in np.arange(TOWER+.1,L-.05,.21 if fine else .84): q=r.random(); bx(g,(x,-.06,(z0+z1)/2),(.06 if fine else .26,.09,z1-z0),'honeypine' if x<GATE[1]+1 else 'hanokwood',W,q)
        [bx(g,((TOWER+L)/2,-.0,z),(L-TOWER,.05,.06),'blackmetal',W) for z in(z0+.15,z1-.15)]
    for z in(4.25,7.5,10.9): bx(g,((TOWER+L)/2,.5,z),(L-TOWER,1.1,.34),'fairface',W)
    for x in np.linspace(GATE[1]+.15,L-.2,6): bx(g,(x,.35,6.),(.3,.3,12.),'fairface',W)
    for z0,z1 in((4.4,7.3),(7.7,10.7)): pane(g,W,GATE[1]+.1,L-.1,z0,z1,'bayglass',y=2.0,cell=(1.6,2.9))
    fine and bx(g,(GATE[0]+1.9,-.16,6.1),(3.3,.04,1.0),'skycloth',W)
    bx(g,(GATE[0]+.35,-.3,3.1),(.9,.08,2.4),'edgewhite',W); fine and [bx(g,(GATE[0]+.35,-.35,3.95-.42*i),(.72,.02,.30),STOCK['craft'][i*3%11],W) for i in range(5)]
LOWSHOPS=(('umberbrick','umber','한복','awninggreen'),('umberbrick','umberbrick','전통찻집','awninggreen'),('umberbrick','umber','부채','slateviolet'),('umberbrick','umberbrick','도자기','ringorange'),('umberbrick','umber','한지공예','awninggreen'),('umberbrick','umberbrick','은공예','postgreen'),('umberbrick','maroon','떡집','boomyellow'))
def aircon(g,fine,W,x,y,z):
    """outdoor unit of an air conditioner"""
    bx(g,(x,y,z+.34),(.86,.34,.66),'discream',W)
    if fine: [bx(g,(x-.10,y-.18,z+.34+d),(.50*w_,.02,.05),'drumgrey',W) for d,w_ in((-.2,.6),(-.1,.9),(0,1.),(.1,.9),(.2,.6))]; bx(g,(x,y,z+.0),(.7,.3,.05),'blackmetal',W)
def lowshops(g,fine,strips,r):
    """the single-storey shops along the pavement: brick piers, an awning each, a planted roof that rises to the building behind. strips: the two ends of each front and its depth"""
    c=0
    for a,b,d in strips:
        a,b=A_(a),A_(b); L=float(np.linalg.norm(b-a)); W=wall_(a,b); n=max(1,int(round(L/4.4))); w=L/n; quad(g,put_(W,[(0,0,3.55),(L,0,3.55),(L,d,4.75),(0,d,4.75)]),'grass'); bx(g,(L/2,-.05,3.5),(L+.2,.5,.30),'umberbrick',W)
        for x,s in((0,1),(L,-1)): g.add(put_(W,[(x,0,0),(x,0,3.55),(x,d,4.75),(x,d,0)]),[[0,1,2,3][::s]],[[(0,0),(0,3.5),(d,4.7),(d,0)][::s]],I['umberbrick'],.5)
        if fine:
            for _ in range(int(L*5)): x,y=r.uniform(.1,L-.1),r.uniform(0,d); bush(g,put_(W,(x,y,3.5+1.2*y/d)),r.uniform(.25,.5),7,r,'boxsprig' if r.random()<.7 else 'sprig',.9)
            for x in np.arange(.3,L,.5): bush(g,put_(W,(x,-.25,3.45)),r.uniform(.2,.38),8,r,'sprig',.4)
        for x in np.arange(1.1,L-.5,2.35): aircon(g,fine,W,x+r.uniform(-.3,.3),.05,3.66)
        for i in range(n):
            o,board,name,aw=LOWSHOPS[c%len(LOWSHOPS)]; c+=1; k=np.random.default_rng(r.integers(1<<30)); V=W@T((w*i,0,0)); kind=('glass','rack','rack','glass','brush','glass','food')[c%7]; ground(g,fine,V,w,kind,k,2.55,.60,o,board,'edgewhite',name,(aw,1.55),'hanokwood','cloth' if c%3==0 else ('craft','pot','paper')[c%3],text=name)
            if k.random()<.8: table(g,fine,V,w*.5,-1.15,w*.6,.6,.62,STOCK[('craft','paper','pot')[c%3]],k); fine and cards(g,fine,V,w*.12,-1.1,k)
def yard(g,fine,r):
    """floor of the court and what stands on it"""
    Q=mitre(WALK+.4); lid(g,Q,.04,'ashpaver'); G=wall_(*FRONT); quad(g,put_(G,[(GATE[0],-5.,.05),(GATE[1],-5.,.05),(GATE[1],4.8,.05),(GATE[0],4.8,.05)]),'ashpaver')
    n=len(COURT); R=mitre(-.55); [beam(g,(*R[i],.05),(*R[(i+1)%n],.05),.12,.02,'edgewhite') for i in range(n)]
    def hut(x,y,a,w,d,h,wall,roof):
        V=T((x,y,0),rz=a); bx(g,(0,0,h/2),(w,d,h),wall,V); e=.35; P=[(-w/2-e,-d/2-e,h-.1),(w/2+e,-d/2-e,h-.1),(w/2+e,d/2+e,h-.1),(-w/2-e,d/2+e,h-.1)]; t=[(-w/2-.1,0,h+.95),(w/2+.1,0,h+.95)]
        for q_ in([P[0],P[1],t[1],t[0]],[P[2],P[3],t[0],t[1]]): twin(g,put_(V,q_),roof,.5)
        g.add(put_(V,[P[1],P[2],t[1]]),[[0,1,2]],None,I[wall],.4); g.add(put_(V,[P[3],P[0],t[0]]),[[0,1,2]],None,I[wall],.4); pane(g,V,-w*.35,w*.35,1.0,h-.35,'blackstone',y=-d/2-.01); bx(g,(0,-d/2-.16,.98),(w*.84,.34,.08),'honeypine',V)
        if fine: table(g,fine,V,0,-d/2+.02,w*.7,.3,1.02,STOCK['craft'],r,'honeypine',1,0.)
    hut(112.9,-127.3,np.radians(-46),2.2,1.7,2.35,'postgreen','brownsteel'); hut(118.6,-125.6,np.radians(152),2.6,1.8,2.3,'honeypine','honeyroof')
    for x,y,m,h in((124.6,-127.9,'yellow',2.3),(130.6,-137.4,'tarpblue',2.5),(127.3,-132.4,'chinared',2.3)):
        k=10 if fine else 6; a=np.arange(k)*2*np.pi/k; rod(g,(x,y,0),(x,y,h+.5),.03,'edgewhite',5); P=np.c_[x+1.35*np.cos(a),y+1.35*np.sin(a),np.full(k,h)]; [twin(g,[P[i],P[(i+1)%k],(x,y,h+.55)],m,.5+.2*(i%2)) for i in range(k)]
        lathe(g,[(.5,.68),(.5,.72),(0,.72)],10 if fine else 6,I['edgewhite'],c=(x,y,0)); rod(g,(x,y,0),(x,y,.7),.05,'blackmetal',5)
        if fine: [bx(g,(x+.85*np.cos(t),y+.85*np.sin(t),.42),(.36,.36,.06),'honeypine') for t in(.6,2.5,4.4)]; [bx(g,(x+.85*np.cos(t),y+.85*np.sin(t),.2),(.28,.28,.40),'blackmetal') for t in(.6,2.5,4.4)]
    for x,y in((121.0,-130.2),(132.9,-138.3)):                                  # trees in tubs ringed by a bench
        lathe(g,[(.95,0),(.95,.42),(.45,.44)],12 if fine else 7,I['honeypine'],c=(x,y,0)); lathe(g,[(.45,.42),(.50,.75),(.0,.72)],10 if fine else 6,I['jadepaint'],c=(x,y,0)); S_=np.random.default_rng(int(x*10)); rod(g,(x,y,.6),(x+.1,y,2.3),.05,'bark',5)
        for i in range(7 if fine else 3): e=A_([x,y,2.1])+S_.normal(size=3)*[.7,.7,.45]+[0,0,.5]; rod(g,(x+.08,y,1.5),e,.02,'bark',4); bush(g,e,.55,30 if fine else 12,S_,'sprig',.8)
    if fine:                                                                   # wishes written on paper, tied to a wire tree
        x,y=117.2,-128.6; lathe(g,[(.32,0),(.38,.6),(.30,.62)],8,I['edgewhite'],c=(x,y,0)); S_=np.random.default_rng(4); rod(g,(x,y,.5),(x,y,1.7),.03,'umber',4)
        for i in range(90): p=A_([x,y,1.75])+S_.normal(size=3)*[.45,.45,.38]; u=S_.normal(size=3); u/=np.linalg.norm(u); v=np.cross(u,[0,0,1.]); v/=np.linalg.norm(v)+1e-6; twin(g,[p-v*.05,p+v*.05,p+v*.05-[0,0,.15],p-v*.05-[0,0,.15]],('rosepaint','edgewhite','leafred','yellow','blushpaint')[int(S_.integers(5))],S_.random())
def shell(g,fine,r):
    """outer walls towards the lanes, the roof terraces and the cafe on top"""
    n=len(RING)
    for i in range(n):
        a,b=RING[i],RING[(i+1)%n]; L=float(np.linalg.norm(b-a))
        if i<4: continue
        W=wall_(a,b); mat='umberbrick' if i==n-1 else 'fairface'; h=12.3 if i==n-1 else TOP+1.1; quad(g,put_(W,[(0,0,-1.5),(L,0,-1.5),(L,0,h),(0,0,h)]),mat,[(0,-1.5),(L,-1.5),(L,h),(0,h)],.5)
        if L>5: [window(g,fine,W,L*(j+.5)/max(1,int(L/4.5)),z,2.2,1.5,'blackmetal','bayglass',2,r=r.random()) for j in range(max(1,int(L/4.5))) for z in(2.,5.5,8.9)]
    W=wall_(*FRONT); L=float(np.linalg.norm(FRONT[1]-FRONT[0])); lid(g,RING,TOP-.02,'walkwood',[COURT]); T_=A_([put_(W,p)[:2] for p in((0,0,0),(TOWER,0,0),(TOWER,4.3,0),(0,4.3,0))]); lid(g,T_,12.3,'concrete'); side(g,T_[2],T_[3],TOP,12.3,'umberbrick')
    Q=mitre(WALK+.1); P=[Q[5],RING[10],RING[11],RING[12],Q[0],Q[6]]                # glass cafe over the north side
    for i in range(len(P)): a,b=P[i],P[(i+1)%len(P)]; i in(0,4-1) and side(g,a,b,TOP,TOP+3.3,'panelwhite')
    for a,b in((P[1],P[2]),(P[2],P[3])): side(g,a,b,TOP,TOP+3.3,'panelwhite')
    lid(g,P,TOP+3.34,'zincwhite'); lid(g,P,TOP+3.0,'panelwhite',down=True)
    for a,b in((P[5],P[0]),(P[4],P[5])): V=wall_(a,b,TOP); L_=float(np.linalg.norm(b-a)); bx(g,(L_/2,0,3.16),(L_,.3,.42),'panelwhite',V)
    # green canopy, tables and planters on the long terrace
    a,b=COURT[4],COURT[5]; d=(b-a)/np.linalg.norm(b-a); o=out_(a,b,1.); c=(a+b)/2+o*4.4; V=frame((*c,TOP),(*d,0),(*(-o),0) if np.cross(d,-o)>0 else (*o,0),(0,0,1.))
    for x in(-4.2,0,4.2): [bx(g,(x,y,1.3),(.12,.12,2.6),'postgreen',V) for y in(-1.5,1.5)]
    for s in(-1,1): twin(g,put_(V,[(-4.8,s*2.1,2.45),(4.8,s*2.1,2.45),(4.8,0,3.15),(-4.8,0,3.15)]),'awninggreen',.5); twin(g,put_(V,[(-4.8,s*2.1,2.2),(4.8,s*2.1,2.2),(4.8,s*2.1,2.45),(-4.8,s*2.1,2.45)]),'awninggreen',.3)
    for x in(-3.4,-1.2,1.1,3.3): bx(g,(x,0,.72),(1.3,.8,.05),'honeypine',V); bx(g,(x,0,.35),(.1,.1,.7),'blackmetal',V); fine and [bx(g,(x+s*.42,t*.72,.44),(.38,.38,.05),'honeypine',V) for s in(-1,1) for t in(-1,1)]
    for x in np.linspace(3,L-3,7): p=put_(W,(x+9 if x<9 else x,5.6,TOP)); bx(g,(0,0,.3),(1.8,.6,.6),'honeypine',T(tuple(p),rz=W_ang(W))); bush(g,p+[0,0,.6],.7,26 if fine else 9,r)
    for i in range(4,n-2): a,b=RING[i],RING[(i+1)%n]; np.linalg.norm(b-a)>1 and rail(g,fine and False,(*a,TOP+1.05),(*b,TOP+1.05),.5)
def W_ang(W): return float(np.arctan2(W[1,0],W[0,0]))
def ssamzigil(at=(120.,-133.),strips=(),part='court'):
    """part: court or street. strips: fronts of the low shops: [end, end, depth]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=M(); r=np.random.default_rng(12); [f(g,fine,r) for f in((gallery,glasswall,yard,shell) if part=='court' else (street,))]; part=='street' and lowshops(g,fine,strips,r); S.g('b').merge(g,T((-at[0],-at[1],0))); out.append(S)
    P=[]
    W=wall_(*FRONT); loc=lambda p:(p[0]-at[0],p[1]-at[1],p[2])
    a,b,u,v=ways()[4]; P=[pt('ssj_sign',*loc(put_(W,(TOWER-3.1,-.5,7.6)))),pt('ssj_ramp',*loc((*((a+b)/2),height(2,(u+v)/2)+.6))),pt('ssj_court',*loc((124.,-131.,1.4))),pt('ssj_shops',*loc(put_(W,(24.,-5.2,2.9))))]
    return out[0],out[1],P[1:3] if part=='court' else [P[0],P[3]]
MAKE=dict(ssamzigil=ssamzigil)
