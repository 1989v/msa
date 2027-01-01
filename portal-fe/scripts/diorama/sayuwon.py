"""Buildings that stand scattered through a garden in the hills: a fork of cast concrete on a ridge, a leaning lookout, a house of rusted steel over a cliff, a covered way of steel along a stream, a court sunk in the ground, a hall on a pond, a tower for birds, a small white chapel, and what goes with them.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
A_=lambda a:np.asarray(a,float)
ccw=lambda q:(lambda p:p if area(p)>0 else p[::-1])(A_(q))
def uv_(mat,s,z,lift): return (s,z/lift) if mat=='boardcast' else (s/1.2,z) if mat=='weathersteel' else (s,z)
def side(g,a,b,lo,hi,mat='boardcast',s0=0.,lift=2.7,foot=0.,rnd=.5):
    """upright face from a to b, seen from the right-hand side of that way. lo, hi: one height, or the two at its ends"""
    a,b=A_(a),A_(b); lo,hi=np.broadcast_to(lo,2),np.broadcast_to(hi,2); L=float(np.linalg.norm(b-a))
    if L<.01: return s0
    s1=s0+L; quad(g,[(*a,lo[0]),(*b,lo[1]),(*b,hi[1]),(*a,hi[0])],mat,[uv_(mat,s,z-foot,lift) for s,z in((s0,lo[0]),(s1,lo[1]),(s1,hi[1]),(s0,hi[0]))],rnd); return s1
def facet(g,O,U,V,out,mat,holes=(),uv=None,rnd=.5):
    """flat face with openings: O a point on it, U and V the axes its outline is given in, U x V pointing outward"""
    o=ccw(out); hs=[ccw(h)[::-1] for h in holes]; f,P=tri(o,hs); P=A_(P); O,U,V=A_(O),A_(U),A_(V); uv=uv or (lambda p:uv_(mat,p[0],p[1],2.7)); F=[list(t) if np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])>0 else list(t)[::-1] for t in f]; g.add(O+P[:,:1]*U+P[:,1:2]*V,F,[[uv(P[i]) for i in t] for t in F],I[mat],rnd)
def lid(g,q,z,mat='concrete',holes=(),rnd=.5,down=False):
    """cover over an outline, level or with its height given by a function of x and y. down: seen from below"""
    o=ccw(q); hs=[ccw(h)[::-1] for h in holes]; f,P=tri(o,hs); P=A_(P); Z=A_([z(*p) for p in P]) if callable(z) else np.full(len(P),float(z)); g.add(np.c_[P,Z],[(list(t) if np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])>0 else list(t)[::-1])[::-1 if down else 1] for t in f],None,I[mat],rnd)
def body(g,q,lo,hi,mat='boardcast',top='concrete',lift=2.7,foot=0.,skip=(),rnd=.5,under=None):
    """upright solid over an outline; lo and hi are heights or functions of x and y"""
    q=ccw(q); v=lambda f,p:float(f(*p)) if callable(f) else float(f); s=0.; n=len(q)
    for i in range(n):
        a,b=q[i],q[(i+1)%n]; s=s if i not in skip else s
        if i not in skip: s=side(g,a,b,(v(lo,a),v(lo,b)),(v(hi,a),v(hi,b)),mat,s,lift,foot,rnd)
    if top: lid(g,q,hi,top,rnd=rnd)
    if under: lid(g,q,lo,under,rnd=rnd,down=True)
def along(line,h):
    """height by the place along a line: h is one number or one for every point of the line"""
    l=LineString(line); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A_(line),axis=0),axis=1))]; h=np.broadcast_to(h,len(d)).astype(float); return lambda x,y:float(np.interp(l.project(Point(x,y)),d,h))
def strip(g,line,lo,hi,t,mat='boardcast',top=None,lift=2.7,foot=0.,rnd=.5):
    """free-standing wall t thick along a line; lo and hi: one height, or one for every point of the line"""
    q=A_(LineString(line).buffer(t/2,cap_style=2,join_style=2).exterior.coords)[:-1]; body(g,q,along(line,lo),along(line,hi),mat,top or ('concrete' if mat=='boardcast' else mat),lift,foot,rnd=rnd)
def block(g,c,size,mat,rz=0.,top=None,lift=2.7,foot=None,rnd=.5):
    """box standing on c with faces that carry the marks of their material"""
    w,d,h=size; a=np.radians(rz); R=A_([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); q=A_([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)])@R.T+A_(c[:2]); body(g,q,c[2],c[2]+h,mat,top or ('concrete' if mat=='boardcast' else mat),lift,c[2] if foot is None else foot,rnd=rnd)
def railing(g,line,h=1.1,mat='cleanwhite',every=1.5,bars=(.55,),r=.022,fine=1,pickets=0.):
    """railing of thin tubes along points x, y, z of its foot"""
    P=A_(line)
    for a,b in zip(P[:-1],P[1:]):
        L=float(np.linalg.norm(b-a)); n=max(1,int(round(L/every))); [rod(g,a+(b-a)*k/n,a+(b-a)*k/n+[0,0,h],r*1.1 if fine else r*1.7,mat,5 if fine else 3) for k in range(n+1)]; [rod(g,a+[0,0,z],b+[0,0,z],r if fine else r*1.5,mat,5 if fine else 3) for z in((*bars,h) if fine else (h,))]
        if pickets and fine: m=max(1,int(L/pickets)); [rod(g,a+(b-a)*k/m+[0,0,.08],a+(b-a)*k/m+[0,0,h],r*.45,mat,3) for k in range(1,m)]
# ---------------------------------------------------------------- the fork on the ridge
def forkhouse():
    """two long hollow bars of cast concrete that part at the entrance: a straight one rising out of the hill until its open end hangs over the valley, and a low one bending away from it, with a closed court and a lawn between them. In front of the entrance lie a pit of rocks, and a yard dug into the ridge with a reading room beside it. Heights count from the roof over the open end"""
    i_=lambda x,y:A_([30.5-(x-967)*.0792,-3.17+(y-384)*.0805]); P=lambda *q:A_([i_(*p) for p in q]); out=[]
    T_,N,A,J=P((967,384),(1003,424),(969,458),(1043,459)); F0,F1=P((1675,384),(1675,460)); arm_o=P((1025,514),(1075,565),(1110,600),(1140,632),(1165,655),(1190,672),(1215,684),(1240,691),(1265,695),(1290,695.5),(1422,696)); arm_i=P((1422,643),(1290,642),(1265,641),(1240,636),(1215,627),(1195,615),(1175,599),(1150,572),(1100,520),(1060,477))
    bar_=Polygon([F0,T_,N,J,F1]); arm=Polygon([N,A,*arm_o,*arm_i,J]); mid=P((1000,440),(1085,535),(1155,612),(1190,640),(1230,660),(1275,668),(1422,669)); L=LineString(mid); dz=.06
    zb=lambda x:-3.3*(x+25.5)/56.; za=lambda x,y:-3.3-2.*min(1.,L.project(Point(x,y))/L.length); low=lambda x,y:arm.distance(Point(x,y))<bar_.distance(Point(x,y))
    J0,J1=J+A_([-dz,0]),J+A_([dz*.5,dz]); U=ccw([F0,T_,N,A,*arm_o,*arm_i,J1,J0,F1]); top=lambda x,y:za(x,y) if low(x,y) or np.hypot(*(A_([x,y])-J1))<.03 or np.hypot(*(A_([x,y])-A))<.1 else zb(x)
    dip=lambda x:float(np.interp(x,[-10,26],[.05,.92])); foot=lambda x,y:-10.3 if x<-19.5 and y<5 else -14.
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); k=len(U); s=0.
        for a,b in zip(U,np.roll(U,-1,0)):
            if np.allclose([a[0],b[0]],F0[0]): continue   # the open end is drawn below
            if max(a[1],b[1])<5 and min(a[0],b[0])<-19.5<max(a[0],b[0]):   # where the bar leaves the slope its underside comes free
                m=a+(b-a)*(-19.5-a[0])/(b[0]-a[0]); za_,zm,zc=top(*a),top(*m),top(*b); f=(-10.3,-14.) if a[0]<b[0] else (-14.,-10.3); s=side(g,a,m,f[0],(za_,zm),s0=s,foot=-.65); s=side(g,m,b,f[1],(zm,zc),s0=s,foot=-.65)
            else: s=side(g,a,b,-14.,(top(*a),top(*b)),s0=s,foot=-.65)
        t=.30; Uin=Polygon(U).buffer(-t,join_style=2); q=ccw(A_(Uin.exterior.coords)[:-1]); lid(g,U,top,'concrete',[q],rnd=.62)
        roof=lambda x,y:(-3.95-1.6*min(1.,L.project(Point(x,y))/L.length)) if low(x,y) else zb(x)-dip(x)
        for a,b in zip(q[::-1],np.roll(q[::-1],-1,0)): side(g,a,b,(roof(*a)-.06,roof(*b)-.06),(top(*a),top(*b)),'concrete',rnd=.45)
        for p in(bar_,arm):
            r=p.buffer(.06).intersection(Uin.buffer(.02)); r=max(getattr(r,'geoms',[r]),key=lambda w:w.area); u=ccw(A_(r.exterior.coords)[:-1]); f=(lambda x,y:-3.95-1.6*min(1.,L.project(Point(x,y))/L.length)) if p is arm else (lambda x,y:zb(x)-dip(x)); lid(g,u,f,'concrete',rnd=.56)
        # open end: a deep frame, a closed panel set back in it, and under the panel the floor that looks out over the valley
        x0=F0[0]; y0,y1=F0[1],F1[1]; w=.42; fr=[(-y1,-10.3),(-y0,-10.3),(-y0,0.),(-y1,0.)]; ho=[(-y1+w,-10.0),(-y0-w,-10.0),(-y0-w,-.36),(-y1+w,-.36)]; facet(g,(x0,0,0),(0,-1,0),(0,0,1),fr,'boardcast',[ho],uv=lambda p:(p[0],(p[1]+.65)/2.7)); ya,yb=y0+w,y1-w; d=1.75
        side(g,(x0,ya),(x0+6.5,ya),-10.,-.36,rnd=.35,foot=-.65) if False else None
        side(g,(x0+6.5,ya),(x0,ya),-10.,-.36,rnd=.42,foot=-.65); side(g,(x0,yb),(x0+6.5,yb),-10.,-.36,rnd=.42,foot=-.65); lid(g,[(x0,ya),(x0+d,ya),(x0+d,yb),(x0,yb)],-.36,'concrete',down=True); facet(g,(x0+d,0,0),(0,-1,0),(0,0,1),[(-yb,-7.75),(-ya,-7.75),(-ya,-.36),(-yb,-.36)],'boardcast',uv=lambda p:(p[0],(p[1]+.65)/2.7)); lid(g,[(x0+d,ya),(x0+6.5,ya),(x0+6.5,yb),(x0+d,yb)],-7.75,'concrete',down=True,rnd=.3); lid(g,[(x0,ya),(x0+6.5,ya),(x0+6.5,yb),(x0,yb)],-10.,'pavewash',rnd=.4); facet(g,(x0+6.5,0,0),(0,-1,0),(0,0,1),[(-yb,-10.),(-ya,-10.),(-ya,-7.75),(-yb,-7.75)],'dark'); lid(g,[(x0,y0),(x0+6.5,y0),(x0+6.5,y1),(x0,y1)],-10.3,'concrete',down=True)
        railing(g,[(x0+.25,ya,-10.),(x0+.25,yb,-10.)],1.05,'cleanwhite',1.3,(.35,.70),fine=fine)
        # shaft in the roof with a turned cube of rusted steel in it, and the railing of the terrace
        h0,h1=i_(1531,388),i_(1562,417); xa,xb=sorted((h0[0],h1[0])); ya_,yb_=sorted((h0[1],h1[1])); zr=zb((xa+xb)/2)-.05; lid(g,[(xa,ya_),(xb,ya_),(xb,yb_),(xa,yb_)],zr+.02,'dark'); strip(g,[(xa,ya_),(xa,yb_),(xb,yb_),(xb,ya_)],zr-.3,zr+.24,.22,'concrete'); W=T(((xa+xb)/2-.25,(ya_+yb_)/2-.15,zr-.15),rz=.55,rx=.35,ry=.25); box(g,(0,0,0),(1.45,1.45,1.45),0,I['weathersteel'],.5,T=W)
        e=zb(-9.); railing(g,[(-9.,y1-.5,e-.1),(x0+.45,y1-.5,-.02),(x0+.45,y0+.5,-.02),(-9.,y0+.5,e-.1)],1.1,'cleanwhite',1.6,(.38,.74),fine=fine)
        # openings of the low bar: a well in its back and a notch in its end
        c=i_(1134.5,613); a=np.radians(45); u,v=A_([-np.cos(a),np.sin(a)]),A_([np.sin(a),np.cos(a)]); zc=za(*c); n_=v; q=[c+u*sx*.68+n_*sy for sx,sy in((-1,-.62),(1,-.62),(1,.80),(-1,.80))]; lid(g,q,zc+.03,'dark'); strip(g,[q[3],q[0],q[1],q[2]],zc-.7,zc+.16,.20,'concrete',rnd=.7); O=c+n_*.845; e_=O+u*.68; f_=O-u*.68; fs=(f_,e_) if np.cross(e_-f_,n_)<0 else (e_,f_); side(g,*fs,zc-1.25,zc+.02,'dark')
        e0,e1=i_(1400,660),i_(1423,678); xn,xm=sorted((e0[0],e1[0])); yn,ym=sorted((e0[1],e1[1])); ze=za(xn,yn); lid(g,[(xn,yn),(xm,yn),(xm,ym),(xn,ym)],ze+.02,'dark'); side(g,(xn-.02,ym),(xn-.02,yn),ze-1.3,ze+.02,'dark'); strip(g,[(xn,yn-.1),(xm+.1,yn-.1),(xm+.1,ym+.1),(xn,ym+.1)],ze-.5,ze+.14,.2,'concrete',rnd=.7); yy=i_(1422,643)[1],i_(1422,696)[1]; railing(g,[(xn+.25,yy[0]+.35,ze-.25),(xn+.25,yn-.25,ze-.25)],1.05,'cleanwhite',.9,(.5,),fine=fine); railing(g,[(xn+.25,ym+.25,ze-.25),(xn+.25,yy[1]-.35,ze-.25)],1.05,'cleanwhite',.9,(.5,),fine=fine)
        # small rooms that push out of the long walls
        def room(x0_,x1_,y0_,y1_,z1): a,b=i_(x0_,y0_),i_(x1_,y1_); q=[(b[0],a[1]),(a[0],a[1]),(a[0],b[1]),(b[0],b[1])]; body(g,q,-14.,z1,foot=z1-2.7,rnd=.55); return min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1])
        room(1365,1415,355,386,-7.4); bx=room(1508,1548,458,503,-7.35); side(g,(bx[1]+.012,bx[2]+.9),(bx[1]+.012,bx[3]-.35),-10.4,-7.75,'dark'); side(g,(bx[1]+.03,bx[2]+1.75),(bx[1]+.03,bx[3]-.35),-10.4,-7.75,'slatepaint',rnd=.4); block(g,(bx[1]+.35,bx[3]-.2,-10.7),(.7,.3,3.35),'boardcast'); ax=room(1288,1328,692,729,-6.7); side(g,(ax[0]-.01,ax[3]-.5),(ax[0]-.01,ax[2]+1.1),-10.,-8.2,'dark')
        link=Polygon(P((1303,458),(1303,510),(1212,510),(1146,576),(1165,597),(1223,536),(1331,537),(1331,458))); q=ccw(A_(link.exterior.coords)[:-1]); body(g,q,-14.,-7.9,foot=-10.6,top=None); q2=ccw(A_(link.buffer(.22,join_style=2).exterior.coords)[:-1]); body(g,q2,-7.9,-7.6,'concrete','concrete',rnd=.66,under='concrete')
        lid(g,P((1043,459),(1303,459),(1303,510),(1212,510),(1150,572)),-10.62,'blackstone',rnd=.4); cw=P((1303,466),(1303,508)); side(g,cw[0]+A_([.03,0]),cw[1]+A_([.03,0]),-10.4,-8.15,'smokeglass') if cw[0][1]<cw[1][1] else side(g,cw[1]+A_([.03,0]),cw[0]+A_([.03,0]),-10.4,-8.15,'smokeglass')
        # pit of rocks under the two points of the entrance
        pit=P((967,386),(921,387),(953,471),(968,463)); strip(g,pit,-8.6,-5.05,.30,'boardcast',foot=-5.05); lid(g,[*P((967,386),(921,387),(953,471),(969,458)),N],-7.6,'pavewash',rnd=.4)
        # the yard dug into the ridge: the floor goes down from the level of the path to the door of the reading room
        fz=lambda x,y:-8.75+3.05*float(np.clip((x-40)/40.,0,1)); yard=P((340,504),(440,483),(637,442),(652,424),(700,414),(775,401),(845,391),(910,459),(843,458),(770,502),(786,529),(741,519),(728,498),(623,500),(608,502),(575,527),(440,531),(372,540)); q=ccw(yard); lid(g,q,fz,'pavewash',rnd=.52)
        wl=P((326,507),(440,483),(637,442),(652,424),(700,414),(775,401),(845,391),(910,459),(843,458),(770,502),(834,609)); strip(g,wl,-9.6,[-5.35,-5.2,-5.1,-5.1,-5.05,-5.0,-5.0,-5.0,-5.1,-5.1,-5.3],.34,'boardcast',foot=-5.4,lift=2.1,rnd=.58); strip(g,P((606,502),(575,527),(440,531),(372,540)),-9.6,[-5.1,-5.15,-5.25,-5.35],.34,'boardcast',foot=-5.4,lift=2.1,rnd=.55); strip(g,P((765,557),(805,625)),-9.6,[-5.1,-5.3],.30,'boardcast',foot=-5.4,lift=2.1,rnd=.5)
        a,b=i_(758,520),i_(820,617); m=14 if fine else 7; t_=(b-a)/np.linalg.norm(b-a); rz=np.degrees(np.arctan2(t_[1],t_[0])); l=np.linalg.norm(b-a)
        for j in range(m): c_=a+(b-a)*(j+.5)/m; z_=-8.75+3.05*(j+1)/m; block(g,(*c_,z_-.9),(l/m+.02,2.7,.9),'pavewash',rz,top='pavewash',rnd=.45+.1*(j%2))
        rm=P((623,500),(728,498),(765,557),(623,561)); body(g,rm,-9.6,-3.25,foot=-8.75,lift=2.75); lid(g,rm,-3.23,'pavewash',rnd=.85); r2=P((628,561),(765,557),(775,583),(628,583)); body(g,r2,-9.6,-4.7,foot=-8.75,lift=2.75); a,b=P((727,498),(624,500)); o=A_([0,-.03]); g0,g1=(a,b) if a[0]<b[0] else (b,a); side(g,g0+o+[.5,0],g1+o-[.5,0],fz(45,0)-.02,-5.9,'smokeglass'); [side(g,A_([x,g0[1]])+o*1.6-[.04,0],A_([x,g0[1]])+o*1.6+[.04,0],-8.8,-5.9,'blackmetal') for x in np.linspace(g0[0]+.5,g1[0]-.5,6)] if fine else None
        # marks on the lawn: a tall post of steel with a white head, a bench, two weathered figures
        for x,y,h,mt in((-3.2,11.6,4.9,'weathersteel'),): block(g,(x,y,-10.6),(.34,.34,h),mt); block(g,(x,y,-10.6+h),(.34,.34,.95),'whiteglass',rnd=.9)
        block(g,(-8.,9.6,-10.15),(1.9,.42,.07),'weathersteel',70.); [block(g,(-8.+k*.3,9.6+k*.82,-10.6),(.36,.06,.46),'weathersteel',70.) for k in(-1,1)]
        out.append(S)
    return out[0],out[1],[pt('soyoheon',0.,0.,1.6),pt('soyoheon_end',F0[0]-.2,0.,-4.6),pt('soyoheon_yard',56.,1.,-4.6)]
# ---------------------------------------------------------------- the leaning lookout
def leantower(h=20.5,w=5.2,lean=3.2,sill=16.7,reach=2.7,lift=3.55):
    """square tower of cast concrete that leans as one piece toward the view, with a level room pushed out over its front and openings cut out of its back corners"""
    out=[]; t=lean/h; c=np.cos(np.arctan(t)); hw=w/2; s_=lambda z:-z*t; uvs=lambda y,z:((y+z*t)*c,((z-y*t)*c-17.1/c)/lift+20.); cuts={1:[(18.,19.05),(12.2,13.3)],-1:[(13.1,14.05)]}; B,D=1.8,1.0
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); lo=-1.6
        for sx in(-1,1):
            # side: shaft and room in one outline, with the bites of the corners
            up=[(hw+s_(lo),lo)]
            for z0,z1 in sorted(cuts[sx]): up+=[(hw+s_(z0),z0),(hw+s_(z0)-D,z0),(hw+s_(z1)-D,z1),(hw+s_(z1),z1)]
            fr=[(-hw+s_(sill),sill)]+([(-hw+s_(2.2),2.2),(-hw+s_(2.2)+1.,2.2),(-hw+s_(0)+1.,0.),(-hw+s_(0),0.)] if sx<0 else [])+[(-hw+s_(lo),lo)]
            o=up+[(hw+s_(h),h),(-hw+s_(h)-reach,h),(-hw+s_(sill)-reach,sill)]+fr; q=A_(o); U=(0,1,0) if sx>0 else (0,-1,0); q=q if sx>0 else q*[-1,1]; facet(g,(sx*hw,0,0),U,(0,0,1),q,'boardcast',uv=(lambda p,e=sx:uvs(p[0]*e,p[1])),rnd=.5+.06*sx)
        # back: seen from behind x runs to the left
        edge=lambda sx:[p for z0,z1 in sorted(cuts[sx]) for p in((sx*hw,z0),(sx*(hw-B),z0),(sx*(hw-B),z1),(sx*hw,z1))]; o=[(hw,lo)]+edge(1)+[(hw,h),(-hw,h)]+edge(-1)[::-1]+[(-hw,lo)]; V=A_([0,-t,1.]); facet(g,(0,hw,0),(-1,0,0),V,A_(o)*[-1,1],'boardcast',uv=lambda p:(p[0]+3.,((p[1]/c-17.1/c)/lift+20.)),rnd=.47)
        for sx in(-1,1):
            for z0,z1 in cuts[sx]:
                y0,y1=hw+s_(z0),hw+s_(z1); x0,x1=sorted((sx*hw,sx*(hw-B))); lid(g,[(x0,y0-D),(x1,y0-D),(x1,y0),(x0,y0)],z0,'concrete',rnd=.35); lid(g,[(x0,y1-D),(x1,y1-D),(x1,y1),(x0,y1)],z1,'concrete',rnd=.3,down=True); g.add(A_([(x0,y0-D,z0),(x1,y0-D,z0),(x1,y1-D,z1),(x0,y1-D,z1)]),[[1,0,3,2]],None,I['dark'],.5); xi=sx*(hw-B); g.add(A_([(xi,y0-D,z0),(xi,y0,z0),(xi,y1,z1),(xi,y1-D,z1)]),[[0,1,2,3][::sx]],None,I['dark'],.5)
        # front of the shaft with the entrance cut out of one corner
        o=[(-hw+1.2,0.),(-hw+1.2,2.2),(-hw,2.2),(-hw,sill),(hw,sill),(hw,lo),(-hw,lo),(-hw,0.)]; facet(g,(0,-hw,0),(1,0,0),V,o[::-1],'boardcast',uv=lambda p:(p[0]+9.,(p[1]/c-17.1/c)/lift+20.),rnd=.52); y0=-hw+s_(0); g.add(A_([(-hw,y0+1,0),(-hw+1.2,y0+1,0),(-hw+1.2,y0+1-2.2*t,2.2),(-hw,y0+1-2.2*t,2.2)]),[[0,1,2,3]],None,I['dark'],.5); g.add(A_([(-hw+1.2,y0,0),(-hw+1.2,y0+1,0),(-hw+1.2,y0+1-2.2*t,2.2),(-hw+1.2,y0-2.2*t,2.2)]),[[3,2,1,0]],None,I['dark'],.5); lid(g,[(-hw,y0-2.2*t),(-hw+1.2,y0-2.2*t),(-hw+1.2,y0+1-2.2*t),(-hw,y0+1-2.2*t)],2.2,'concrete',down=True,rnd=.3)
        # the room: an open frame to the view
        yf=lambda z:-hw+s_(z)-reach; e=.34; V_=A_([0,-t,1.]); O=(0,-hw-reach,0); facet(g,O,(1,0,0),V_,[(-hw,sill),(hw,sill),(hw,h),(-hw,h)],'boardcast',[[(-hw+e,sill+e),(hw-e,sill+e),(hw-e,h-e),(-hw+e,h-e)]],uv=lambda p:(p[0],p[1]/lift+.3),rnd=.58); za,zb_=sill+e,h-e; ya,yb=yf(za),yf(zb_); k=5.2
        for sx in(-1,1): x=sx*(hw-e); g.add(A_([(x,ya,za),(x,ya+k,za),(x,ya+k,zb_),(x,yb,zb_)]),[[0,1,2,3][::-sx]],[[(0,0),(k,0),(k,1),(0,1)][::-sx]],I['boardcast'],.42)
        lid(g,[(-hw+e,ya),(hw-e,ya),(hw-e,ya+k),(-hw+e,ya+k)],za,'concrete',rnd=.4); lid(g,[(-hw+e,yb),(hw-e,yb),(hw-e,ya+k),(-hw+e,ya+k)],zb_,'concrete',rnd=.35,down=True); side(g,(-hw+e,ya+k),(hw-e,ya+k),za,zb_,'boardcast',rnd=.2,lift=lift); side(g,(-1.,ya+k-.02),(1.9,ya+k-.02),za,za+2.3,'dark'); lid(g,[(-hw,yf(sill)),(hw,yf(sill)),(hw,-hw+s_(sill)),(-hw,-hw+s_(sill))],sill,'boardcast',down=True,rnd=.4)
        lid(g,[(-hw,yf(h)),(hw,yf(h)),(hw,hw+s_(h)),(-hw,hw+s_(h))],h,'concrete',rnd=.62); railing(g,[(-hw+e,ya+.22,za),(hw-e,ya+.22,za)],1.1,'sheetgrey',.5,(.28,),.022,fine)
        out.append(S)
    return out[0],out[1],[pt('sodae',0.,s_(h)-1.,h+1.5),pt('sodae_room',0.,-hw+s_(18)-reach-.3,19.)]
# ---------------------------------------------------------------- house over the cliff
def steelhouse(L=31.,w=7.2,slope=4.4,tail=13.):
    """house of rusted steel whose glass room hangs out over a cliff on a narrow foot of concrete. Behind the room two long walls of steel run back into the hill and hold a garden between them, with a way down cut through its middle. Heights count from the ground under the front; slope: how much higher the ground lies at the back; tail: how far the walls go on past the house"""
    out=[]; X=w/2; fl=4.1; ce=6.95; pa=9.0
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); hw=4.05
        q=[(-X+.9,2.1),(X-.9,2.1),(X-.9,27.),(-X+.9,27.)]; body(g,q,-2.5,3.,lift=.9,rnd=.6); body(g,[(-X+.9,8.),(X-.9,8.),(X-.9,27.),(-X+.9,27.)],3.,fl-.35,lift=.9,rnd=.6,top=None); side(g,(-X+1.6,2.08),(X-1.6,2.08),.1,2.5,'deepglass'); side(g,(-X+1.5,2.05),(X-1.5,2.05),2.45,2.62,'blackmetal'); [side(g,(x-.05,2.06),(x+.05,2.06),.1,2.5,'blackmetal') for x in(-X+1.6,-.9,.9,X-1.6)]
        box(g,(0,1.2,.0),(w-1.,2.2,.14),0,I['walkwood'],.5)
        # underside that spreads from the foot to the room, and the band of steel under the glass
        lo=A_([(-X+.9,2.1),(X-.9,2.1),(X-.9,8.),(-X+.9,8.)]); up=A_([(-hw,0),(hw,0),(hw,8.),(-hw,8.)]); V=np.r_[np.c_[lo,np.full(4,3.)],np.c_[up,np.full(4,fl-.35)]]; g.add(V,[[1,0,4,5][::-1],[2,1,5,6][::-1],[3,0,4,7]],None,I['brownsteel'],.4); body(g,up,fl-.35,fl+.45,'weathersteel',top=None,rnd=.5); a_=up+A_([(.25,.25),(-.25,.25),(-.25,0),(.25,0)]); body(g,a_,fl+.45,fl+.72,'blackmetal',top=None)
        hg=hw+.22; gz=A_([(-hg,-.2),(hg,-.2),(hg,7.),(-hg,7.)]); z0,z1=fl+.45,ce
        [side(g,a,b,z0+.27,z1,'glass',rnd=.35) for a,b in zip(gz,np.roll(gz,-1,0))]; body(g,gz,z0,z0+.27,'blackmetal',top=None,rnd=.4); [rod(g,(x,y,z0),(x,y,z1),.035,'blackmetal',4) for x,y in((-hg,-.2),(hg,-.2),(-2.2,-.2),(2.2,-.2),(-hg,3.4),(hg,3.4))]
        lid(g,gz,fl+.46,'walkwood',rnd=.5); [box(g,(x,2.6,fl+.9),(.9,.9,.75),0,I['timber'],.5) for x in(-2.,0,2.)] if fine else None
        # thin eave that spreads wider than the glass, then the box of the roof garden
        ea=A_([(-hw-1.5,-1.4),(hw+1.5,-1.4),(hw+1.5,7.5),(-hw-1.5,7.5)]); body(g,ea,ce+.34,ce+.46,'weathersteel',top='brownsteel',rnd=.62); g.add(np.r_[np.c_[gz,np.full(4,ce)],np.c_[ea,np.full(4,ce+.34)]],[[1,0,4,5][::-1],[2,1,5,6][::-1],[3,2,6,7][::-1],[0,3,7,4][::-1]],None,I['weathersteel'],.45); zt=pa; E=L+tail; rim=[(-X,1.2),(X,1.2)]
        ym=25.; lid(g,[(-X,8.),(X,8.),(X,ym),(-X,ym)],fl-.35,'brownsteel',down=True,rnd=.35)
        for sx in(-1,1):
            s=0.
            for u0,u1,b0 in(((1.2,ym,fl-.35),(ym,E,-3.)) if sx>0 else ((ym,E,-3.),(1.2,ym,fl-.35))): a,b=((sx*X,u0),(sx*X,u1)); a,b=(a,b) if sx>0 else (b,a); side(g,a,b,b0,zt,'weathersteel',s0=u0 if sx>0 else E-u1,rnd=.5+.05*sx)
            a,b=((sx*(X-.16),1.36),(sx*(X-.16),E)); a,b=(b,a) if sx>0 else (a,b); side(g,a,b,ce*0+4.,zt,'weathersteel',rnd=.44); lid(g,[(min(sx*X,sx*(X-.16)),1.2),(max(sx*X,sx*(X-.16)),1.2),(max(sx*X,sx*(X-.16)),E),(min(sx*X,sx*(X-.16)),E)],zt,'weathersteel',rnd=.6); side(g,*(((sx*X,E),(sx*(X-.16),E)) if sx>0 else ((sx*(X-.16),E),(sx*X,E))),-3.,zt,'weathersteel')
        side(g,*rim,ce,zt,'weathersteel',rnd=.52); side(g,(X,1.36),(-X,1.36),ce,zt,'weathersteel',rnd=.4); lid(g,[(-X,1.2),(X,1.2),(X,1.36),(-X,1.36)],zt,'weathersteel'); side(g,(-X,9.5),(-X,7.),fl,ce,'weathersteel') if False else None
        for sx in(-1,1): x=sx*(X+.012); a,b=((x,10.6),(x,11.3)); side(g,*((a,b) if sx>0 else (b,a)),fl+.6,ce-.2,'whiteglass' if sx<0 else 'smokeglass',rnd=.8)
        # garden between the walls: level over the house, down broad steps, then along the slot to the back
        y1,y2=15.5,21.5; hi,lo_=ce+.75,slope+.55; prof=lambda x,y:float(np.interp(y,[1.3,y1,y2,E],[hi,hi,lo_,lo_-.35])); cw=.62
        for sx in(-1,1):
            x0,x1=sorted((sx*(cw+.3),sx*(X-.16))); n=8
            lid(g,[(x0,1.36),(x1,1.36),(x1,y1),(x0,y1)],hi,'lawn',rnd=.5); lid(g,[(x0,y2),(x1,y2),(x1,E),(x0,E)],prof,'lawn',rnd=.5)
            for j in range(n): a=y1+(y2-y1)*j/n; z=hi-(hi-lo_)*(j+1)/n; block(g,((x0+x1)/2,a+(y2-y1)/n/2,z-.9),(x1-x0,(y2-y1)/n+.02,.9),'agedwood' if fine else 'lawn',top='lawn',rnd=.5)
        lid(g,[(-cw-.3,1.36),(cw+.3,1.36),(cw+.3,y1-.4),(-cw-.3,y1-.4)],hi,'lawn',rnd=.5); dn=slope-.25
        for sx in(-1,1):
            ys=[y1-.4,y1,y2,E-3.]; zs=[hi+.34,hi+.34,lo_+.55,lo_+.35]; li=[(sx*(cw+.15),y) for y in ys]; strip(g,li,fl,zs,.30,'weathersteel',rnd=.55)
        strip(g,[(-cw-.3,y1-.4),(cw+.3,y1-.4)],hi-.3,hi+.34,.30,'weathersteel',rnd=.55); lid(g,[(-cw,y1-.3),(cw,y1-.3),(cw,E-3.),(-cw,E-3.)],lambda x,y:float(np.interp(y,[y1,y2,E-3.],[fl,fl+.1,lo_-.25])),'pavewash',rnd=.4); side(g,(cw,y1-.24),(-cw,y1-.24),fl,hi-.1,'dark'); side(g,(.45,y1-.22),(-.45,y1-.22),fl,fl+2.3,'smokeglass')
        box(g,(0,y1-3.,hi+.42),(2.3,.85,.07),0,I['agedwood'],.5); [box(g,(x,y1-3.,hi+.2),(.08,.7,.4),0,I['agedwood'],.4) for x in(-.9,.9)]; [box(g,(0,y1-3.+o,hi+.24),(2.3,.34,.05),0,I['agedwood'],.45) for o in(-.85,.85)]
        out.append(S)
    return out[0],out[1],[pt('hyeonam',0.,2.,pa+1.5)]
# ---------------------------------------------------------------- covered way along the stream
def steelway(runs,w=2.5,h=2.75,deck=(),tower=None):
    """covered way of rusted steel that goes down beside a stream in stretches. runs: for each stretch its points [x, y, floor], and letters for its sides, one pair for every length: w shut, l upright blades, o open. deck: [x, y, floor, heading, length] of boards past an end. tower: [x, y, foot, heading, height]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(4)
        for pts,kinds in runs:
            P=A_(pts); C=P[:,:2]; l=LineString(C); L_,R_=(A_(l.parallel_offset(w/2,s,join_style=2,mitre_limit=3).coords) for s in('left','right')); R_=R_[::-1] if np.linalg.norm(R_[0]-C[0])>np.linalg.norm(R_[-1]-C[0]) else R_; L_=L_[::-1] if np.linalg.norm(L_[0]-C[0])>np.linalg.norm(L_[-1]-C[0]) else L_; n=len(P)
            for i in range(n-1):
                a,b,c,d=R_[i],R_[i+1],L_[i+1],L_[i]; z0,z1=P[i][2],P[i+1][2]; q=[a,b,c,d]; fl=lambda x,y,i=i:float(np.interp(LineString(C[i:i+2]).project(Point(x,y)),[0,np.linalg.norm(C[i+1]-C[i])],[P[i][2],P[i+1][2]])); tl=r.uniform(.38,.62)
                V=lambda e:A_([(*a,z0+e),(*b,z1+e),(*c,z1+e),(*d,z0+e)]); [g.add(V(e),[[0,1,2,3][::f]],None,I[m],tl) for e,f,m in((h,1,'weathersteel'),(h-.12,-1,'brownsteel'),(0.,1,'brownsteel'),(-.22,-1,'brownsteel'))]
                for (u0,u1),(e0,e1),k in(((a,b),(z0,z1),kinds[i][0]),((c,d),(z1,z0),kinds[i][1])):
                    side(g,u0,u1,(e0-.22,e1-.22),(e0+.04,e1+.04),'weathersteel',rnd=tl); side(g,u0,u1,(e0+h-.20,e1+h-.20),(e0+h,e1+h),'weathersteel',rnd=tl)
                    if k=='w': side(g,u0,u1,(e0+.04,e1+.04),(e0+h-.2,e1+h-.2),'weathersteel',rnd=tl); nn=A_([(u1-u0)[1],-(u1-u0)[0]])/np.linalg.norm(u1-u0)*.05; side(g,u1-nn,u0-nn,(e1,e0),(e1+h,e0+h),'brownsteel',rnd=.4)
                    elif k=='l':
                        m=max(2,int(np.linalg.norm(u1-u0)/(.46 if fine else .92))); t_=(u1-u0)/np.linalg.norm(u1-u0); nn=A_([t_[1],-t_[0]])
                        for j in range(m+1): p=u0+(u1-u0)*j/m-nn*.14; z=e0+(e1-e0)*j/m; W=frame((*p,z+h/2),(*nn,0),(-nn[1],nn[0],0),(0,0,1)); box(g,(0,0,0),(.28,.05 if fine else .10,h-.1),0,I['weathersteel'],.3+.4*r.random(),T=W)
                if fine:   # round holes that let spots of light through the roof
                    m=int(l.length/3); t_=(C[i+1]-C[i])/np.linalg.norm(C[i+1]-C[i]); nn=A_([-t_[1],t_[0]])
                    for _ in range(m): k,o=r.uniform(.1,.9),r.uniform(-.8,.8); c_=C[i]+(C[i+1]-C[i])*k+nn*o; rr=r.uniform(.09,.20); a_=np.arange(8)*np.pi/4; z=z0+(z1-z0)*k+h+.012; g.add(np.c_[c_[0]+rr*np.cos(a_),c_[1]+rr*np.sin(a_),np.full(8,z)+(z1-z0)*((np.c_[rr*np.cos(a_),rr*np.sin(a_)]@t_)/max(.1,np.linalg.norm(C[i+1]-C[i])))],[list(range(8))],None,I['dark'],.5)
                m=max(1,int(np.linalg.norm(C[i+1]-C[i])/3.2)); [rod(g,(*(C[i]+(C[i+1]-C[i])*(j+.5)/m+A_([0,0])+sg*A_([-(C[i+1]-C[i])[1],(C[i+1]-C[i])[0]])/np.linalg.norm(C[i+1]-C[i])*w*.32),z0+(z1-z0)*(j+.5)/m-1.7),(*(C[i]+(C[i+1]-C[i])*(j+.5)/m+sg*A_([-(C[i+1]-C[i])[1],(C[i+1]-C[i])[0]])/np.linalg.norm(C[i+1]-C[i])*w*.32),z0+(z1-z0)*(j+.5)/m-.2),.07,'blackmetal',4) for j in range(m) for sg in(-1,1)]
        for x,y,z,a,l in deck:
            W=T((x,y,z),rz=np.radians(a)); box(g,(l/2,0,-.05),(l,w*.82,.10),0,I['bridgeboard'],.5,T=W); box(g,(l/2,0,-.18),(l,w*.82,.16),0,I['weathersteel'],.5,T=W); [rod(g,(W@[u,s*w*.34,-1.7,1])[:3],(W@[u,s*w*.34,-.1,1])[:3],.06,'blackmetal',4) for u in(l*.45,l*.9) for s in(-1,1)]; rod(g,(W@[l-.4,-.5,0,1])[:3],(W@[l-.4,-.5,1.25,1])[:3],.05,'weathersteel',4); box(g,(l-.4,-.5,1.28),(.42,.9,.05),0,I['weathersteel'],.6,T=W)
        if tower: x,y,z,a,hh=tower; block(g,(x,y,z-1.),(2.7,2.3,1.35),'boardcast',a); block(g,(x,y,z+.35),(2.6,2.2,hh-.35),'weathersteel',a,rnd=.5)
        out.append(S)
    p=A_(runs[len(runs)//2][0]); c=p[len(p)//2]; return out[0],out[1],[pt('wasa',c[0],c[1],c[2]+h+1.4)]
# ---------------------------------------------------------------- court sunk into the hill
def sunkcourt(X=11.5,Y=9.5,up=1.1,deep=6.9):
    """court sunk into a hilltop: walls of cast concrete, room for a pool over the whole floor, its water drawn with the ground, a wall of rough dark stone with water running down it on the side to the south, four red panels between fins at the west end, a box of a balcony on the north wall. The way down runs between two walls round the west and north sides. Heights count from the ground outside"""
    out=[]; x0,x1,y0,y1=-X+1.9,X-.45,-4.1,Y-1.9; f=-deep; w=.42
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        strip(g,[(-X+w/2,-Y+1.9),(-X+w/2,Y-w/2),(X-w/2,Y-w/2),(X-w/2,-Y+w/2),(-X+w/2+.0,-Y+w/2)],f-.5,up,w,'boardcast',foot=up-8.1,rnd=.55)
        # inner walls: the north one is plain, the west one opens below in four bays
        side(g,(x0,y1),(x1,y1),f,up-.25,'boardcast',foot=up-8.1,rnd=.5); side(g,(x1,y1+w),(x0-w,y1+w),f,up-.25,'boardcast',foot=up-8.1,rnd=.45); lid(g,[(x0-w,y1),(x1,y1),(x1,y1+w),(x0-w,y1+w)],up-.25,'concrete',rnd=.62)
        bt=f+3.05; side(g,(x0,y0),(x0,y1),bt,up-.25,'boardcast',foot=up-8.1,rnd=.46); side(g,(x0-w,y1+w),(x0-w,y0-5.),f,up-.25,'boardcast',foot=up-8.1,rnd=.5); lid(g,[(x0-w,y0-4.9),(x0,y0-4.9),(x0,y1),(x0-w,y1)],up-.25,'concrete',rnd=.62); lid(g,[(x0-w,y0),(x0,y0),(x0,y1),(x0-w,y1)],bt,'concrete',down=True,rnd=.4)
        side(g,(x0-w+.02,y0),(x0-w+.02,y1),f,bt,'postred',rnd=.4); n=4; [block(g,(x0-w/2+.02,y1+(y0-y1)*k/n*.985-.1,f),(w,.26,3.05),'boardcast',rnd=.55) for k in range(n+1)]
        side(g,(x1,y1),(x1,y0),f,up,'boardcast',foot=up-8.1,rnd=.42)
        # wall of rough stone with its door, and the roof of the rooms behind it
        d0,d1=2.3,3.4; st=up-.75; facet(g,(0,y0,0),(-1,0,0),(0,0,1),[(-x1,f-.3),(-x0,f-.3),(-x0,st),(-x1,st)],'wetashlar',[[(-d1,f+.15),(-d0,f+.15),(-d0,f+2.75),(-d1,f+2.75)],[(1.4,f+1.5),(1.62,f+1.5),(1.62,f+2.6),(1.4,f+2.6)],[(4.4,f+1.5),(4.62,f+1.5),(4.62,f+2.6),(4.4,f+2.6)]]); lid(g,[(d0-.4,y0-.8),(d1+.4,y0-.8),(d1+.4,y0),(d0-.4,y0)],f+.15,'palestone'); side(g,(5,y0-.5),(-5,y0-.5),f,f+2.8,'dark'); [block(g,(x,y0+.02,f-.1),(.24,.3,2.95),'rawgranite') for x in(d0-.12,d1+.12)]; block(g,((d0+d1)/2,y0+.02,f+2.75),(1.7,.34,.36),'rawgranite'); box(g,(3.6,y0+1.5,f+.10),(3.2,.95,.12),0,I['palestone'],.5)
        rf=up-.55; lid(g,[(x0-w,-Y+w),(x1,-Y+w),(x1,y0+.06),(x0-w,y0+.06)],rf,'concrete',rnd=.55); strip(g,[(x0-w,y0-.2),(x1,y0-.2)],rf-.1,up-.12,.42,'concrete',rnd=.72)
        k=7 if fine else 3; [body(g,[(a,-Y+1.0),(a+16./k*.72,-Y+1.0),(a+16./k*.72,-Y+2.0),(a,-Y+2.0)],rf,rf+.16,'concrete','smokeglass',rnd=.6) for a in np.linspace(x0+1.2,x0+1.2+16*(k-1)/k,k)]; block(g,(1.,-Y+3.45,rf),(17.,.9,.42),'concrete',rnd=.8); [block(g,(x,-Y+3.45,rf),(2.4,1.5,.75),'concrete',rnd=.76) for x in(-6.5,6.)]; railing(g,[(x0+.6,-Y+2.5,rf),(x1-.5,-Y+2.5,rf)],.95,'blackmetal',2.2,fine=fine)
        # balcony, slot of light above it, slim openings at the foot
        bx,bz=-.6,f+3.5; block(g,(bx,y1-.75,bz),(2.3,1.55,1.75),'boardcast',foot=bz-.9,rnd=.6); lid(g,[(bx-1.15,y1-1.52),(bx+1.15,y1-1.52),(bx+1.15,y1),(bx-1.15,y1)],bz,'boardcast',down=True,rnd=.3); side(g,(bx-.05,y1-.02),(bx+.45,y1-.02),bz+1.75,bz+3.1,'dark'); side(g,(6.9,y1-.02),(7.2,y1-.02),f+.1,f+1.9,'dark')
        for z,a,b in((f+.02,(x0,y1-1.35),(x1,y1)),(f+.02,(x0,y0+.2),(x0+1.2,y1)),(f+.02,(x1-1.3,y0+2.1),(x1,y1))): body(g,[(a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1])],f-.3,z,'concrete','pavewash',rnd=.6)
        lid(g,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],f-.45,'blackstone',rnd=.4); block(g,(x1-.5,.8,f),(.5,3.4,.42),'palestone'); m=M(); lathe(m,[(.01,0),(.30,.05),(.42,.22),(.42,.5),(.30,.7),(.01,.76)],12 if fine else 7,I['palestone']); g.merge(m,T((x1-.7,-2.1,f+.02)))
        # the wall that runs on from the corner and holds the field up, and the shaft beside the other corner
        strip(g,[(-X+w/2,-Y+w/2),(-X-17.,-Y-2.4),(-X-27.,-Y+1.5)],-6.,[up,.75,.35],w,'boardcast',foot=up-8.1,rnd=.58); body(g,[(X+.9,-Y+1.6),(X+2.7,-Y+1.6),(X+2.7,-Y+3.4),(X+.9,-Y+3.4)],-1.5,3.3,'boardcast',rnd=.5); side(g,(X+1.3,-Y+1.58),(X+2.3,-Y+1.58),1.6,2.8,'dark')
        # the way down between the walls
        lid(g,[(-X+w,-Y+w),(x0-w,-Y+w),(x0-w,Y-w),(-X+w,Y-w)],lambda x,y:float(np.interp(y,[-Y+1,Y-2],[-.05,f*.5])),'pavewash',rnd=.45); lid(g,[(x0-w,y1+w),(x1,y1+w),(x1,Y-w),(x0-w,Y-w)],lambda x,y:float(np.interp(x,[x0,x1-2],[f*.5,f])),'pavewash',rnd=.45)
        out.append(S)
    return out[0],out[1],[pt('myeongjeong',0.,0.,up+2.2)]
# ---------------------------------------------------------------- hall on the pond
def pondhall(L=31.,w=8.,h=4.5,deck=29.,out_=5.2):
    """long low hall of black steel on the bank of a pond: a room behind large panes at one end, a stair of folded plates up its face, a glazed floor set back on the roof, and a pale deck that hangs over the water. Heights count from the deck"""
    o_=[]; X=L/2; y=-w/2
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); a0,a1=-X+1.9,-X+7.1; facet(g,(0,y,0),(1,0,0),(0,0,1),[(-X,-.1),(X,-.1),(X,h),(-X,h)],'millsteel',[[(a0,.12),(a1,.12),(a1,2.95),(a0,2.95)],[(a1+.35,.05),(a1+1.5,.05),(a1+1.5,2.95),(a1+.35,2.95)],[(X-8.2,.05),(X-7.1,.05),(X-7.1,2.9),(X-8.2,2.9)]],rnd=.5)
        body(g,[(-X,y),(X,y),(X,-y),(-X,-y)],-1.5,h,'millsteel',top=None,skip=(0,)); side(g,(-X,y),(X,y),-1.5,-.1,'millsteel')
        side(g,(a0,y+.25),(a1,y+.25),.12,2.95,'whiteglass',rnd=.5); [side(g,(x-.05,y+.20),(x+.05,y+.20),.12,2.95,'blackmetal') for x in(a0+.05,a0+1.,(a0+a1)/2+.3,a1-.05)]; side(g,(a1+.35,y+.3),(a1+1.5,y+.3),0,3.,'brownsteel'); [box(g,(x,y+.16,1.5),(.05,.08,2.9),0,I['rustiron'],.6) for x in np.linspace(a1+.42,a1+1.43,11 if fine else 4)]; side(g,(X-8.2,y+.5),(X-7.1,y+.5),0,3.,'timber'); [lid(g,[(u0,y),(u1,y),(u1,y+.5),(u0,y+.5)],z,'blackmetal',down=True) for u0,u1,z in((a0,a1,2.95),(a1+.35,a1+1.5,2.95),(X-8.2,X-7.1,2.9))]
        n=18; u0=X-14.6
        for i in range(n): box(g,(u0+(i+.5)*.29,y-.55,(i+.5)*h/n-.03),(.31,1.05,h/n if fine else h/n),0,I['blackmetal'],.45)
        rod(g,(u0,y-.06,.95),(u0+n*.29,y-.06,h+.95),.02,'blackmetal',4)
        strip(g,[(-X+.1,y+.1),(X-.1,y+.1),(X-.1,-y-.1),(-X+.1,-y-.1),(-X+.1,y+.1)],h-.5,h,.12,'blackmetal') if fine else None; lid(g,[(-X,y),(X,y),(X,-y),(-X,-y)],h-.45,'concrete',rnd=.45); lid(g,[(-X,y),(X,y),(X,y+1.5),(-X,y+1.5)],.06,'walkwood',rnd=.45)
        ux0,ux1=-X+4.4,X-4.6; q=[(ux0,y+2.6),(ux1,y+2.6),(ux1,-y-.3),(ux0,-y-.3)]; z0,z1=h-.45,h+2.95; body(g,q,z0,z1,'iceglass',top='palestone',rnd=.5); side(g,(ux0+5.6,y+2.57),(ux1-2.6,y+2.57),z0+.5,z0+.95,'bayglass',rnd=.4); side(g,(ux0+.02,y+2.57),(ux0+4.2,y+2.57),z0+.1,z1-.1,'greenglass',rnd=.4); side(g,(ux0-.03,y+5.5),(ux0-.03,y+2.6),z0+.1,z1-.1,'greenglass',rnd=.4); m=24 if fine else 9; [box(g,(x,y+2.56,(z0+z1)/2),(.05,.08,z1-z0),0,I['cleanwhite' if 0 else 'steel'],.5) for x in np.linspace(ux0,ux1,m)]; box(g,((ux0+ux1)/2,y+2.55,z1-.05),(ux1-ux0+.2,.14,.16),0,I['blackmetal'],.5)
        [box(g,(x,0.7,z1+.18),(5.,1.6,.36),0,I['palestone'],.7) for x in(-5.,3.)]
        dx=-X+deck/2-1.6; box(g,(dx,y-out_/2,-.09),(deck,out_,.17),0,I['bridgeboard'],.75); box(g,(dx,y-out_/2+.25,-.30),(deck-.5,out_-.5,.30),0,I['blackmetal'],.4); [rod(g,(x,y-out_*.55,-2.2),(x,y-out_*.55,-.3),.12,'blackmetal',4) for x in np.linspace(dx-deck*.45,dx+deck*.45,8)]
        o_.append(S)
    return o_[0],o_[1],[pt('sadam',0.,0.,h+4.6)]
# ---------------------------------------------------------------- tower for birds
def birdtower(h=16.5,w=3.1,d=2.9,seed=5):
    """tall narrow tower clad in upright boards, with openings of many sizes for birds to nest in and small ledges under them"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); body(g,[(-w/2+.06,-d/2+.06),(w/2-.06,-d/2+.06),(w/2-.06,d/2-.06),(-w/2+.06,d/2-.06)],-1.,h-.1,'dark',top='agedwood',rnd=.4)
        for k,(a,b) in enumerate((((-w/2,-d/2),(w/2,-d/2)),((w/2,-d/2),(w/2,d/2)),((w/2,d/2),(-w/2,d/2)),((-w/2,d/2),(-w/2,-d/2)))):
            a,b=A_(a),A_(b); L=np.linalg.norm(b-a); t=(b-a)/L; n=A_([t[1],-t[0]]); z0=-.4; lifts=[0,3.6,7.2,10.6,h]; H_=[(L*.30,L*.78,h-3.5,h-2.1)] if k in(0,1) else [(L*.34,L*.66,h-3.3,h-2.4)]
            for z in(1.6,2.6,4.6,5.6,8.3,9.4):
                for _ in range(2 if r.random()<.6 else 1): u=r.uniform(.15,.8)*L; H_.append((u,u+r.uniform(.25,.5),z+r.uniform(-.3,.3),z+r.uniform(.55,.95)))
            if k==0: H_.append((L*.55,L*.9,-.4,2.2))
            m=(18 if fine else 7)
            for j in range(m):
                u0,u1=L*j/m+.004,L*(j+1)/m-.004; cuts=sorted([(p[2],p[3]) for p in H_ if p[0]<(u0+u1)/2<p[1]]); z=z0
                for c0,c1 in [*cuts,(h+r.uniform(-.06,.06),h)]:
                    if c0-z>.05: side(g,a+t*u0+n*.0,a+t*u1,z,c0,'trestle',rnd=r.uniform(.1,.95))
                    z=max(z,c1)
            if fine: [rod(g,(*(a+t*p[0]+n*.16),p[2]-.03),(*(a+t*p[1]+n*.16),p[2]-.03),.035,'agedwood',4) for p in H_[1:-1]]
            for z in lifts[1:-1]: side(g,a+n*.02,b+n*.02,z-.03,z+.03,'agedwood')
        lid(g,[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],h-.05,'agedwood'); out.append(S)
    return out[0],out[1],[pt('josa',0.,0.,h+1.3)]
# ---------------------------------------------------------------- white chapel
def foldchapel(mat='cleanwhite'):
    """small white chapel: a folded roof like a tent over the door, a taller and narrower one behind it, and a tall box at the back with a tilted window"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); f=lambda P,rn=.6,m=mat:g.add(A_(P),[list(range(len(P)))],None,I[m],rn)
        def tent(y0,y1,w0,w1,e0,e1,a0,a1,x0=0.,x1=0.,soffit=None):   # gable with its ridge along Y: half widths, eaves and ridge heights in front and behind
            A,B,C=(x0-w0,y0,e0),(x0+w0,y0,e0),(x0,y0+.35,a0); D,E,F=(x1-w1,y1,e1),(x1+w1,y1,e1),(x1,y1,a1); f([A,B,C],.72); f([B,E,F],.5); f([B,F,C],.5); f([D,A,C],.66); f([D,C,F],.66); f([E,D,F],.5); f([D,E,B,A],.4,soffit or mat)
        body(g,[(-1.55,-3.1),(1.7,-3.1),(1.7,1.),(-1.55,1.)],-1.2,2.75,mat,top=None,rnd=.6); side(g,(-.35,-3.125),(.85,-3.125),-.05,2.5,'pine',rnd=.25); side(g,(-.42,-3.115),(.92,-3.115),-.05,2.57,'timber'); box(g,(.72,-3.2,1.15),(.05,.08,.5),0,I['blackmetal'],.5); box(g,(.2,-3.9,-.02),(1.9,1.2,.16),0,I['palestone'],.4)
        tent(-5.,-1.2,2.75,2.3,2.62,2.55,5.5,5.1,0.,.25,'agedwood'); body(g,[(-1.9,-1.3),(2.1,-1.3),(2.1,2.),(-1.9,2.)],-1.2,1.4,mat,top=None,rnd=.55); tent(-1.9,2.2,2.1,2.3,1.2,1.2,6.9,6.3,.35,.1)
        q=A_([(-2.3,1.2),(2.5,1.5),(2.3,6.),(-2.5,5.6)]); tp=lambda x,y:7.3+.35*(y-1.2)/4.5-.10*x; body(g,q,-1.2,tp,mat,top=mat,rnd=.62); c=A_([-1.35,1.24,6.0]); a=.55; W_=[(c[0]+(u*np.cos(a)-v*np.sin(a))*.52,1.235,c[2]+(u*np.sin(a)+v*np.cos(a))*.46) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; f(W_,.5,'deepglass'); [rod(g,p,q_,.05,'blackmetal',4) for p,q_ in zip(W_,W_[1:]+W_[:1])] if fine else None
        out.append(S)
    return out[0],out[1],[pt('naesim',0.,1.,9.2)]
# ---------------------------------------------------------------- house by the garden pond
def yuwon(w=13.2,d=5.9,fl=.42,up=.75,ov=.62,low=-2.5):
    """small house of fresh pine under a hip-and-gable roof: two rooms at the left behind a narrow veranda, a hall of two bays open to the front, and at the right end a raised floor that stands out over the water on long posts, with a railing round it. It rests on two low courses of pale granite over a wall of rough squared stones. Front faces the yard"""
    hw,hd=w/2,d/2; B=w/5; CX=[-hw+i*B for i in range(6)]; yv=-hd+1.25; out=[]; WD='newpine'; real=H.tier
    def tier(*a,**k): t=real(*a,**k); t.XG=hw-.1; t.zb=t.zc1+.20; t.pur=t.zb+.28; t.rs=.74; return t   # the gables stand nearly over the end columns; the eaves hang low, so beam and rafters lie lower than usual
    h=H.Hall(w=w,d=d,nx=5,ny=2,roof='pal',col=2.75,base=0,over=1.6,cr=.165,paint='plain',front='OOOOO',back='OOOOO',side='OO',along=(B,)*5,across=(hd,hd),head='beam',pitch=.7,lift=.5,drop=1.1,pads=False,podium=False)
    for fine in(0,1):
        H.tier=tier
        try: S=H.make(h) if fine else H.far(h)
        finally: H.tier=real
        t=H.tier(h,0.); z1=t.zc0; new={I['pine']:I[WD],I['pinewall']:I['wallwhite']}
        for m in [*S.m.values(),*(l[1] for l in S.lib.values())]: m.mat=[new.get(a,a) for a in m.mat]
        if 'inner' in S.m: S.m['inner'].mat=[I[WD]]*len(S.m['inner'].mat)
        g=S.g('house'); r=np.random.default_rng(4); eye=np.eye(4); bx=lambda c,size,mat=WD,W=eye,rn=None:box(g,c,size,0,I[mat],float(r.uniform(.3,.7)) if rn is None else rn,T=W); post=lambda x,y,lo,hi,k=.165:rod(g,(x,y,lo),(x,y,hi),k,WD,12 if fine else 6)
        # ground works: two courses of granite, a shelf for plants, the wall of rough stones that runs on under the raised floor
        x0,x1,y0=-hw-.95,CX[4]+.35,hd+.9
        for k,(lo,hi,e) in enumerate(((-.74,-.34,.10),(-.34,0.,0.))):
            if fine:
                for (ax,ay),(bx_,by) in (((x0-e,-y0-e),(x1+e,-y0-e)),((x1+e,-y0-e),(x1+e,y0+e)),((x1+e,y0+e),(x0-e,y0+e)),((x0-e,y0+e),(x0-e,-y0-e))):
                    L=np.hypot(bx_-ax,by-ay); u=A_([bx_-ax,by-ay])/L; s=0.; v=A_([-u[1],u[0]])
                    while s<L-.05: q=min(float(r.uniform(.95,1.7)),L-s); q=L-s if L-s-q<.5 else q; c=A_([ax,ay])+u*(s+q/2)+v*.25; box(g,(0,0,0),(q-.014,.5,hi-lo-.012),0,I['rawgranite'],float(r.uniform(.3,.8)),T=T((*c,(lo+hi)/2),rz=float(np.arctan2(u[1],u[0])))); s+=q
                lid(g,[(x0-e+.3,-y0-e+.3),(x1+e-.3,-y0-e+.3),(x1+e-.3,y0+e-.3),(x0-e+.3,y0+e-.3)],hi-.02,'palestone',rnd=.5)
            else: block(g,((x0+x1)/2,0,lo),(x1-x0+2*e,2*(y0+e),hi-lo),'rawgranite',rnd=.55)
        Q=[(x0-1.6,-y0-2.3),(x1+1.1,-y0-2.3),(x1+1.1,hd-.4),(x1-.5,y0+.3),(x0-1.6,y0+.3)]; lid(g,Q,-.70,'duff',rnd=.55); s=0.
        for a,b in zip(Q,Q[1:]+Q[:1]): L=float(np.hypot(b[0]-a[0],b[1]-a[1])); quad(g,[(*a,low-.6),(*b,low-.6),(*b,-.68),(*a,-.68)],'fieldstone',[(u*2.1,v*2.6) for u,v in((s,low-.6),(s+L,low-.6),(s+L,-.68),(s,-.68))],.75); s+=L; fine and strip(g,[a,b],-.78,-.62,.34,'rawgranite',rnd=.4)
        for x in((CX[i]+CX[i+1])/2 for i in range(4)): bx((x,-hd-.42,.11),(1.55,.42,.22),'rawgranite',rn=.7); fine and bx((x,hd+.30,.05),(.9,.34,.10),'rawgranite',rn=.6)
        for i in range(3): bx((CX[2],-y0-.30-.36*i,-.38-.12*i-.25),(1.9,.38,.5),'rawgranite',rn=.55)
        if fine: [bx((x,y,.03),(.52,.52,.10),'rawgranite',rn=.45) for x in CX[:5] for y in(-hd,hd)]
        # floors
        X0,X1=CX[4]-.02,hw+ov; Yo=hd+ov
        bx(((-hw+CX[4])/2,0,fl-.05),(CX[4]+hw+.2,d+.24,.10)); [bx(((-hw+CX[4])/2,s*(hd+.06),fl-.10),(CX[4]+hw+.24,.16,.20)) for s in(-1,1)]; bx(((X0+X1)/2,0,up-.05),(X1-X0,2*Yo,.10)); bx((X0,0,(fl+up)/2),(.10,2*Yo,up-fl+.02))
        [bx(((X0+X1)/2,s*Yo,up-.15),(X1-X0+.16,.16,.30)) for s in(-1,1)]; bx((X1,0,up-.15),(.16,2*Yo+.16,.30)); fine and [bx((x,0,up-.26),(.15,2*Yo-.2,.22)) for x in(X0+.3,(X0+hw)/2,hw)]
        [post(x,y,low-.4,up) for x,y in((hw,-hd),(hw,0),(hw,hd))]; [post(x,y,0,z1) for x,y in((CX[2],0),(CX[4],0),(CX[1],yv),(CX[2],yv),(CX[0],yv))]
        if fine:   # boards
            for lo,hi,y_,z,n in((CX[2]+.1,X0-.06,hd-.08,fl,9),(X0+.06,X1-.1,Yo-.1,up,8)): [bx((lo+(hi-lo)*(i+.5)/n,0,z+.006),((hi-lo)/n-.012,2*y_,.012),rn=.2+.6*((i*5)%7)/7) for i in range(n)]
        # plinth of white plaster under the floor of the back and the ends, with its round vents
        side(g,(CX[4],hd-.02),(-hw,hd-.02),-.02,fl-.18,'wallwhite',rnd=.7); side(g,(-hw+.02,hd),(-hw+.02,-hd),-.02,fl-.18,'wallwhite',rnd=.7)
        if fine:
            for x in(3.3,2.,.7,-.7,-2.6,-4.6): m=M(); lathe(m,[(.08,0),(.08,.03),(0,.03)],10,I['dark'],smooth=False); g.merge(m,T((x,hd-.03,.12),rx=-np.pi/2))
        # walls. Local axes of a wall: x along it, front -Y
        N,F,WE,EA=T((0,hd,0),rz=np.pi),T((0,yv,0)),T((-hw,0,0),rz=-np.pi/2),T((CX[2],0,0),rz=np.pi/2)
        def rails(W,a,b,zs,xs=(),k=.09): [bx(((a+b)/2,0,z),(b-a,.12,k),W=W) for z in zs]; [bx((x,0,(zs[0]+zs[-1])/2),(k,.13,zs[-1]-zs[0]),W=W) for x in xs]
        def fill(W,a,b,lo,hi,mat='wallwhite'): bx(((a+b)/2,.0,(lo+hi)/2),(b-a,.07,hi-lo),mat,W,.6)
        def leaf(W,a,b,lo,hi,mat='door_han',off=0.,turn=0.,hinge=-1): g.merge(H.panel(mat),W@T((a if hinge<0 else b,off,lo),rz=np.radians(turn))@T(((b-a)/2*(1 if hinge<0 else -1),0,0),s=(b-a,1,hi-lo)))
        def plank(W,a,b,lo,hi,off=0.,turn=0.,hinge=-1):   # door of boards in a frame
            M_=W@T((a if hinge<0 else b,off,0),rz=np.radians(turn)); c=(b-a)/2*(1 if hinge<0 else -1); bx((c,0,(lo+hi)/2),(b-a,.05,hi-lo),W=M_,rn=.35)
            if fine: [bx((c,0,z),(b-a,.075,.09),W=M_,rn=.6) for z in(lo+.05,(lo*.55+hi*.45),hi-.05)]; [bx((c+s*((b-a)/2-.045),0,(lo+hi)/2),(.09,.075,hi-lo),W=M_,rn=.6) for s in(-1,1)]
        th=1.98+fl*.5; f0=fl
        for i in(0,1):   # back wall of the rooms; a small window in the one next to the hall
            a,b=-CX[i+1]+.16,-CX[i]-.16; fill(N,a,b,f0,z1); rails(N,a,b,(f0+.05,f0+.95,th+.05,z1-.04),(a+.04,b-.04)); c=(a+b)/2
            if i==1: rails(N,c-.52,c+.52,(f0+.95,th+.05),(c-.50,c+.50)); leaf(N,c-.47,c+.47,f0+1.0,th,off=-.075)
        for i in(2,3):   # back of the hall: doors of boards on either side of an opening, a low sill under it
            a,b=-CX[i+1]+.16,-CX[i]-.16; o=.50; fill(N,a,b,th+.1,z1); bx(((a+b)/2,0,f0+.17),(b-a,.10,.34),W=N); rails(N,a,b,(f0+.05,f0+.38,th+.05,z1-.04),(a+o+.05,b-o-.05)); plank(N,a,a+o,f0+.42,th); plank(N,b-o,b,f0+.42,th)
            if fine: plank(N,a+o+.02,a+o+.55,f0+.44,th-.02,off=-.10,turn=-160,hinge=-1); plank(N,b-o-.55,b-o-.02,f0+.44,th-.02,off=-.10,turn=160,hinge=1); [bx((a+(b-a)*(j+.5)/5,-.055,f0+.2),((b-a)/5-.07,.02,.20),W=N,rn=.3) for j in range(5)]
        fill(WE,-hd+.16,hd-.16,f0,z1); rails(WE,-hd+.16,-yv-.16,(f0+.05,f0+.95,th+.05,z1-.04),(0.,)); plank(WE,-yv+.1,hd-.1,f0+.1,th); rails(WE,-yv,hd-.14,(f0+.05,th+.05),())   # left end: the veranda is closed there by a door
        for i in(0,1):   # rooms behind the veranda: two narrow leaves of lattice in a white wall over low wooden panels
            a,b=CX[i]+.16,CX[i+1]-.16; c=(a+b)/2; fill(F,a,b,f0,z1); rails(F,a,b,(f0+.05,f0+.42,th+.05,z1-.04),(a+.04,c-.60,c+.60,b-.04)); bx((c,-.02,f0+.24),(b-a,.07,.28),W=F); [leaf(F,c+s*.29-.27,c+s*.29+.27,f0+.48,th,off=-.06) for s in(-1,1)]
        fill(EA,yv+.1,hd-.1,th+.1,z1); rails(EA,yv,hd,(f0+.04,th+.05,z1-.04),()); n=(hd-yv-.3)/4; [leaf(EA,yv+.15+n*j,yv+.15+n*(j+1)-.02,f0+.08,th) for j in range(4)]; fill(EA,-hd+.16,yv-.14,z1-.5,z1)
        # railing of the raised floor
        def rail(p,q,n):
            p,q=A_(p),A_(q); L=float(np.linalg.norm(q-p)); W=T((*p,up),rz=float(np.arctan2(*(q-p)[::-1]))); m=L/n; b=lambda c,size,rn=.55:bx(c,size,W=W,rn=rn)
            b((L/2,0,.05),(L,.09,.10)); b((L/2,0,.80),(L,.08,.075)); b((L/2,0,.56),(L,.06,.055))
            for i in range(n+1): b((m*i,0,.32),(.06,.06,.50))
            for i in range(n):
                c=m*(i+.5); b((c,0,.655),(.17,.10,.13))
                if fine: [b((c+s*.10,0,.325),(.032,.04,.235),.4) for s in(-1,1)]; [b((c,0,.325+s*.10),(.235,.04,.032),.4) for s in(-1,1)]; [b((c+s*(.11+m/2)/2,0,.325),(m/2-.11,.04,.032),.4) for s in(-1,1)]; [b((c,0,.325+s*.155),(.032,.04,.10),.4) for s in(-1,1)]
                else: b((c,0,.325),(.24,.04,.24))
        o=ov-.06; rail((X0+.1,-hd-o),(hw+o,-hd-o),5); rail((hw+o,-hd-o),(hw+o,hd+o),12); rail((hw+o,hd+o),(X0+.1,hd+o),5)
        for x,y in((X0+.1,-hd-o),(hw+o,-hd-o),(hw+o,hd+o),(X0+.1,hd+o)): bx((x,y,up+.48),(.15,.15,1.0)); fine and bx((x,y,up+1.01),(.19,.19,.08))
        # chimney at the back: courses of dark tiles in pale clay under a little roof
        cx,cy=-3.6,hd+1.5; bx((cx,cy,-.45),(1.0,1.0,.9),'rawgranite')
        if fine:
            for j in range(20): bx((cx,cy,.05+.115*j),(.66,.66,.115),'clay',rn=.8); bx((cx,cy,.045+.115*j),(.76,.76,.042),'darktile',rn=.2+.5*((j*3)%5)/5)
        else: bx((cx,cy,1.15),(.72,.72,2.3),'clay',rn=.3)
        bx((cx,cy,2.38),(.98,.98,.10),'darktile',rn=.4); bx((cx,cy,2.48),(.70,.70,.12),'darktile',rn=.5); bx((cx,cy,2.62),(.34,.34,.18),'darktile',rn=.4)
        if fine:
            bx((hw-.35,-.2,up+.34),(.46,3.0,.05),rn=.7); [bx((hw-.35,y,up+.16),(.40,.06,.32),rn=.6) for y in(-1.5,-.2,1.1)]
            W=T((CX[3]-.5,-hd-.55,z1+.24),rx=np.radians(-18)); bx((0,0,0),(1.25,.05,.42),W=W,rn=.4); bx((0,-.03,0),(1.12,.02,.32),'palewood',W,.7)
            for M_ in np.concatenate(S.inst['mangwa']):   # white mortar at the ends of the ridges
                R=M_[:3,:3]/np.linalg.norm(M_[:3,0]); m=M(); a=np.linspace(-np.pi/2,np.pi/2,6); lathe(m,[(float(np.cos(b)),float(np.sin(b))) for b in a],9,I['cleanwhite']); k=.8 if M_[2,3]<5.6 else 1.; g.merge(m,frame(M_[:3,3]+R[:,1]*.10-R[:,2]*.10,R[:,0]*.19*k,R[:,1]*.15*k,R[:,2]*.20*k))
            # gables: white plaster with wavy lines of tile, under a verge of tiles laid crosswise
            S.m['gable']=M(); A,Bc=H.dims(t,0)[2:]; xg=hw-.1-.50; zb=float(H.surf(t,*H.dims(t,1)[2:],0,xg))-.10; top=lambda y:float(H.surf(t,A,Bc,hw-.26,abs(y))); ztop=lambda y:top(y)-.14; half=next((y for y in np.arange(.2,3.2,.02) if ztop(y)<zb+.05),3.)
            for sx in(-1,1):
                W=T((sx*xg,0,0),rz=sx*np.pi/2); ys=np.linspace(-half,half,21); facet(g,W[:3,3],W[:3,0],(0,0,1),[(-half,zb-.05),(half,zb-.05),*[(y,ztop(y)) for y in ys][::-1]],'cleanwhite',rnd=.5)
                for k in range(6):
                    z=zb+.16+k*(ztop(0)-zb-.2)/6; e=next((y for y in np.arange(half,0,-.02) if ztop(y)>z+.16),0)
                    if e<.14: continue
                    u=np.linspace(-e,e,25); v=z+(.05*np.sin(u*11.) if k%2 else 0*u); [box(g,(0,0,0),(float(np.hypot(b-a,d_-c))+.01,.05,.04),0,I['darktile'],.4,T=W@T(((a+b)/2,-.02,(c+d_)/2),ry=-float(np.arctan2(d_-c,b-a)))) for a,b,c,d_ in zip(u[:-1],u[1:],v[:-1],v[1:])]
                for q in(-1,1):
                    o=np.arange(.10,half+.25,.27)
                    for a,b in zip(o[:-1],o[1:]): p=A_([(xg+hw+.06)/2*sx,q*(a+b)/2,(top(a)+top(b))/2-.05]); an=np.arctan2(top(b)-top(a),b-a); box(g,(0,0,0),(hw+.06-xg,.25,.05),0,I['darktile'],.35,T=T(p,rx=q*an)); rod(g,(sx*(hw-.02),p[1],p[2]-.04),(sx*(hw+.10),p[1],p[2]-.04),.085,'darktile',8)
        out.append(S)
    return out[0],out[1],[pt('yuwon',0.,0.,7.2),pt('hapgak',hw+.15,0.,5.4)]
# ---------------------------------------------------------------- trained pines and maples of the garden
PINE_=[  # trunk (x, y, z), its radii, limbs (height along the trunk 0-1, direction in degrees, reach, rise)
 ([(0,0,-.4),(.55,0,.22),(1.35,.05,.85),(2.25,.12,1.42),(3.0,.10,1.95),(3.45,0,2.75),(3.65,-.15,3.6),(4.0,-.1,4.5),(4.2,0,5.2)],(.31,.27,.25,.23,.21,.17,.13,.09,.05),[(.46,4,4.4,.9),(.47,70,2.5,.7),(.52,195,2.7,1.1),(.58,-62,3.1,.9),(.64,48,3.1,.8),(.70,160,2.8,.7),(.74,-12,3.0,.6),(.80,-120,2.5,.6),(.84,95,2.4,.5),(.90,20,2.0,.4),(.94,-75,1.7,.3),(.97,190,1.5,.3),(1.,60,.9,.3)]),
 ([(0,0,-.4),(-.16,0,1.2),(-.05,.10,2.4),(.50,.10,3.5),(.85,0,4.5),(.52,-.10,5.3),(.02,0,6.0),(.22,.10,6.9),(.52,.05,7.7),(.56,0,8.2)],(.28,.24,.22,.21,.18,.16,.13,.10,.07,.04),[(.50,185,3.6,-.2),(.52,40,2.6,.3),(.60,-35,2.8,.3),(.62,215,3.0,.2),(.66,110,2.6,.4),(.72,170,2.7,.3),(.76,-15,3.1,.4),(.80,-100,2.3,.3),(.85,65,2.6,.4),(.89,200,2.5,.3),(.93,-40,2.1,.3),(.97,120,1.7,.3),(1.,0,1.,.2)]),
 ([(0,0,-.4),(.10,0,.8),(.38,.05,1.6),(.30,.10,2.5),(.02,.05,3.3),(.15,0,4.1),(.30,0,4.8)],(.25,.22,.20,.17,.13,.09,.05),[(.48,10,3.5,.6),(.52,135,3.3,.7),(.56,250,3.4,.6),(.62,70,3.1,.6),(.66,190,3.1,.6),(.70,-50,3.0,.6),(.78,30,2.6,.5),(.80,150,2.5,.5),(.84,265,2.5,.5),(.91,90,1.9,.4),(.94,210,1.8,.4),(.97,-30,1.7,.3),(1.,60,.8,.3)]),
 ([(0,0,-.3),(.12,.05,.5),(.05,.10,1.1),(.22,.02,1.8),(.15,0,2.5),(.2,0,3.0)],(.12,.10,.08,.07,.05,.03),[(.34,20,1.3,.3),(.38,150,1.3,.3),(.42,270,1.3,.3),(.52,75,1.25,.3),(.58,200,1.2,.3),(.64,-40,1.2,.3),(.74,110,1.,.3),(.80,240,.95,.25),(.86,0,.85,.2),(.94,130,.65,.2),(1.,0,.4,.2)])]
def gardenpine(lite,v):
    """red pine kept by gardeners. 0: leaning low over the lawn with one limb held far out, 1: tall with a trunk of several bends and a crown in its upper half, 2: a broad low umbrella, 3: a small bushy one"""
    from drive import fan
    from sights import branch
    m=M(); R=np.random.default_rng(40+v); P,q,limbs=PINE_[v]; P,q=A_(P),A_(q); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t/=t[-1]; u=np.linspace(0,1,len(P) if lite else 2*len(P)-1)
    from scipy.interpolate import PchipInterpolator
    C=np.stack([PchipInterpolator(t,P[:,j])(u) for j in range(3)],1); r=np.interp(u,t,q); n=len(C)//2; at=lambda k:np.array([PchipInterpolator(t,P[:,j])(k) for j in range(3)])
    if lite: [rod(m,a,b,k,'oldbark' if i<n else 'flakebark',5) for i,(a,b,k) in enumerate(zip(C[:-1],C[1:],r))]
    else: branch(m,C[:n+1],r[:n+1],11,'oldbark',.14,v); branch(m,C[n:],r[n:],9,'flakebark',.08,v+1)
    for i,(k,a,l,up) in enumerate(limbs):
        p=at(k); a=np.radians(a); o=A_([np.cos(a),np.sin(a),0]); n_=A_([-o[1],o[0],0]); w=np.linspace(0,1,3 if lite else 6)[:,None]; B=p+o*l*w+[0,0,up]*w-[0,0,.10*l]*np.sin(np.pi*w)+n_*np.sin(w*5+i)*l*.07; rr=float(np.interp(k,t,q))*np.interp(w[:,0],[0,1],[.62,.14])+.008
        [rod(m,x,y,z,'flakebark',3) for x,y,z in zip(B[:-1],B[1:],rr)] if lite else branch(m,B,rr,6,'flakebark',0.,v+i)
        E=[(1.,0,1.),(.74,.30,.85),(.70,-.32,.85)]+([(.46,.22,.7),(.42,-.24,.7)] if l>2.2 else [])
        for f,sd,d in E:
            c=p+(B[-1]-p)*f+n_*l*sd+[0,0,.16+.10*(1-f)]; lite or rod(m,p+(B[-1]-p)*f*.72-[0,0,l*.05],c-[0,0,.1],.018,'flakebark',4); R_=(.50+.21*l)*d
            for _ in range(11 if lite else 84): b=R.uniform(0,6.283); s=np.sqrt(R.random()); fan(m,c+[np.cos(b)*s*R_,np.sin(b)*s*R_,.34*R_*(1-s*s)*R.uniform(.1,1.)],(np.cos(b)*s*.9,np.sin(b)*s*.9,.8),(.50 if lite else .225)*R.uniform(.8,1.2)*(1 if v<3 else .8),R,mat='sunpine')
    return m
def stakes(g,x,y,z,r=1.9,h=2.3,n=3,a0=.4,lite=False):
    """poles that hold up a tree planted not long ago"""
    for k in range(n): a=a0+k*2*np.pi/n; rod(g,(x+r*np.cos(a),y+r*np.sin(a),z-.5),(x+.10*np.cos(a),y+.10*np.sin(a),z+h),.045,'trestle',4 if lite else 6)
def gardenpines(at,poles=()):
    """trained red pines. at: [x, y, z of the foot, turn in degrees, size, kind 0-3]; poles: [x, y, z, reach, height, number]"""
    def make(lite):
        S=H.Scene(); g=S.g('poles')
        for k in sorted({int(a[5]) for a in at}): S.lib[f'syp{k}']=('m',gardenpine(lite,k))
        for x,y,z,a,k,v in at: S.put(f'syp{int(v)}',[T((x,y,z),rz=np.radians(a),s=(k,k,k))])
        [stakes(g,x,y,z,r,h,int(n),lite=lite) for x,y,z,r,h,n in poles]; return S
    return make(True),make(False),[]
def conifers(at,poles=()):
    """young Korean pines that stand close, branched nearly to the ground. at: [x, y, z of the foot, turn in degrees, height]; poles: see gardenpines"""
    from namisum import koreanpine
    def make(lite):
        S=H.Scene(); g=S.g('poles')
        for k in range(3): S.lib[f'syc{k}']=('m',koreanpine(lite,20+k,bare=3.4))
        for i,(x,y,z,a,h) in enumerate(at): S.put(f'syc{i%3}',[T((x,y,z),rz=np.radians(a),s=(h/15.,h/15.,h/21.))])
        [stakes(g,x,y,z,r,h,int(n),lite=lite) for x,y,z,r,h,n in poles]; return S
    return make(True),make(False),[]
def bushtree(lite,v,mat):
    """many-stemmed small tree with thin crooked limbs and loose leaves. 0: broad and open, 1: upright, 2: a low mound of leaves and dry flower heads, 3: a slender young tree with few leaves"""
    from sights import spray
    m=M(); R=np.random.default_rng(60+v); tips=[]
    if v==2:
        for _ in range(70 if lite else 420): d=R.normal(size=3); d[2]=abs(d[2])*.8; d/=np.linalg.norm(d); spray(m,d*[1.15,1.0,.95]*R.uniform(.78,1.),d,(.30 if lite else .15)*R.uniform(.8,1.2),R,mat,.9)
        for _ in range(26):
            d=R.normal(size=3); d[2]=abs(d[2])+.25; d/=np.linalg.norm(d); c=d*[1.18,1.03,1.]; lathe(m,[(.02,-.07),(.10,-.02),(.11,.04),(.06,.09),(0,.10)],5 if lite else 7,I['mumbloom'],c=tuple(c))
        return m
    def grow(p,d,l,r,k):
        q=p
        for i in range(3):
            d=d+R.normal(size=3)*[.20,.20,.08]+[0,0,.04]; d/=np.linalg.norm(d); e=q+d*l/3; rod(m,q,e,r*(1-.12*i),'oldbark',3 if lite or k>1 else 7); q=e
            if k>1 and not(lite and i<2): tips.append((q,d))
        if k==3: return
        for j in range(3): a=R.uniform(0,6.283); s=(.72 if v==0 else .46)+.06*k; grow(q,d*.7+A_([np.cos(a)*s,np.sin(a)*s,.20 if v==0 else .34]),l*R.uniform(.62,.80),r*.58,k+1)
    N_,s,l0,r0=[(5,1.,1.35,.085),(4,.42,1.75,.085),None,(3,.20,2.0,.055)][v]
    for j in range(N_): a=j*2*np.pi/N_+R.uniform(-.3,.3); grow(A_([.10*np.cos(a),.10*np.sin(a),-.2]),A_([np.cos(a)*s,np.sin(a)*s,.85]),l0,r0,0 if not lite else 1)
    for q,d in tips:
        for _ in range((3 if lite else 5) if v!=3 else 2 if lite else 3): spray(m,q+R.normal(size=3)*(.22 if lite else .17),d+R.normal(size=3)*.6,(.24 if lite else .056)*R.uniform(.75,1.3),R,mat,.9)
    return m
def bushtrees(at,poles=()):
    """small many-stemmed trees of a garden. at: [x, y, z of the foot, turn in degrees, size, kind 0-2, leaf]"""
    def make(lite):
        S=H.Scene(); g=S.g('poles')
        for k,n in sorted({(int(a[5]),a[6]) for a in at}): S.lib[f'syb{k}{n}']=('m',bushtree(lite,k,n))
        for x,y,z,a,k,v,n in at: S.put(f'syb{int(v)}{n}',[T((x,y,z),rz=np.radians(a),s=(k,k,k))])
        [stakes(g,x,y,z,r,h,int(n),lite=lite) for x,y,z,r,h,n in poles]; return S
    return make(True),make(False),[]
def worn(m,seed,nu,nv,mat):
    """one weathered stone of the garden in the unit box: a few broad worn faces, level cracks and a pitted skin, its foot sunk"""
    r=np.random.default_rng(seed); q=r.normal(size=(13,3)); q/=np.linalg.norm(q,axis=1)[:,None]; q=np.r_[q,[[0,0,1],[0,0,-1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0]]]; e=np.r_[r.uniform(.80,1.08,13),.80,.9,1.,1.,.92,.92]
    t=np.linspace(0,2*np.pi,nu+1); f=np.linspace(-np.pi/2,np.pi/2,nv)[:,None]; U=np.stack([np.cos(f)*np.cos(t),np.cos(f)*np.sin(t),np.broadcast_to(np.sin(f),(nv,nu+1))],2); R_=(np.maximum(np.einsum('ijk,lk->ijl',U,q)/e,0)**24).sum(2)**(-1/24); P=U*R_[...,None]
    w=0.
    for k,a in((3.1,.050),(6.3,.030),(12.5,.016)):
        for _ in range(3): d=r.normal(size=3); w=w+a*np.sin(P@d*k/np.linalg.norm(d)*1.4+r.uniform(0,6.3))
    z=P[...,2]+.10*np.sin(P[...,0]*2.3+r.uniform(0,6))+.07*np.sin(P[...,1]*3.1); c=sum(np.exp(-((z-h)/.045)**2) for h in r.uniform(-.25,.62,3)); P=P*(1+w-.07*c)[...,None]; P[:,-1]=P[:,0]; P[0]=P[0].mean(0); P[-1]=P[-1].mean(0)
    grid(m,P*.5,I[mat],smooth=True,rnd=float(r.uniform(.25,.75)),flip=True)
def gardenstones(at,mats=('limestone','limestone','slabrock','limestone','limestone','slabrock'),seed=5):
    """weathered stones set about a garden, half sunk. at: [x, y, z of the foot, width, depth, height, turn]"""
    def make(lite):
        S=H.Scene(); W=[[] for _ in mats]; r=np.random.default_rng(seed)
        for k,n in enumerate(mats): m=M(); worn(m,seed*17+k,12 if lite else 30,7 if lite else 17,n); S.lib[f'sygs{k}']=('m',m)
        for x,y,z,w,d,h,a,*_ in at: W[int(r.integers(len(mats)))].append(T((x,y,z+h*.28),rz=np.radians(a),rx=r.normal(0,.09),ry=r.normal(0,.09),s=(w,d,h*1.25)))
        [S.put(f'sygs{k}',v) for k,v in enumerate(W) if v]; return S
    return make(True),make(False),[]
# ---------------------------------------------------------------- cube of slabs on the hilltop
def slabcube(w=5.3,h=7.7,out=.95):
    """water tank clad in upright slabs of concrete. A stair winds round it: a short flight along the left side, a long one along the front, and a third on the right that climbs into a gap in the wall, where the steps go on between the wall and a square platform with a round stone. Front faces the lawn"""
    X=w/2; G=-1.4; L1,L2,L3=1.3,4.2,5.55; R1=X+out; out_=[]; TOP=h-.3
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(3); tone=lambda:float(r.uniform(.60,.70))
        W_=lambda q,lo,hi,mat='fairface',top='fairface',rn=None:body(g,q,lo,hi,mat,top=top,lift=3.9,foot=0.,rnd=tone() if rn is None else rn)
        rc=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        W_(rc(-X,X,-X,X),G,L3,rn=.66)                                                        # the tank
        W_(rc(-X,1.21,-X,-X+.34),L3,h-.22); W_(rc(-.80,1.21,-X-.16,-X+.34),L3-2.1,h); W_(rc(1.21,X-.16,-X,-X+.34),L3,h-.10)   # front wall, its middle stands forward and higher
        W_(rc(X-.50,X-.16,-X+.34,-.5),L3,h-.10); W_(rc(1.74,X-.16,-.80,-.5),L3,h-.10)        # right wall up to the gap, and its return
        W_([(X-.34,.48),(X,.20),(X,X),(X-.34,X)],L3,h-.12)                                    # beyond the gap
        W_(rc(.44,X-.34,X-.34,X),L3,h-.12); W_(rc(-1.27,.44,X-.52,X-.20),L3,h-.34); W_(rc(-X,-1.27,X-.38,X-.04),L3,h-.16)   # back wall
        W_(rc(-X,-X+.34,.85,X-.38),L3,h-.06); W_(rc(-X+.34,-X+.50,-X+.34,.85),L3,h-.06); W_(rc(-X+.16,-X+.50,-X,.85),L3,h-.06)
        W_(rc(-1.47,1.74,-1.31,1.63),L3,TOP,rn=.75); W_(rc(-X+.5,1.74,1.63,X-.5),L3,h-1.35,rn=.70); W_(rc(-X+.5,-1.47,-.2,1.63),L3,h-1.35,rn=.70)   # platform, and the walk round it
        for i in range(4): box(g,(1.74+.43,.62+i*.29,(L3+(L3+.20*(i+1)))/2),(.82,.30,.20*(i+1)),0,I['fairface'],.6); box(g,(1.35-.28*i,1.63+.40,(L3+L3+.8+.10*(i+1))/2),(.29,.80,.8+.10*(i+1)),0,I['fairface'],.6)
        for i in range(3): box(g,(-1.47-.15-.28*i,.9,h-1.35+(.26*(3-i))/2),(.29,.9,.26*(3-i)),0,I['fairface'],.62)
        m=M(); lathe(m,[(1.42,0),(1.42,.06),(0.,.06)],28 if fine else 12,I['rawgranite'],smooth=False); g.merge(m,T((.13,.16,TOP)))
        if fine:
            for k in range(13): c_=np.radians(k*30); box(g,(0,0,0),(1.0,.02,.012),0,I['fairface'],.3,T=T((.13,.16,TOP+.064),rz=c_)@T((.88,0,0)))
            m=M(); lathe(m,[(.30,0),(.30,.02),(0,.02)],16,I['fairface'],smooth=False); g.merge(m,T((.13,.16,TOP+.06)))
        # the stairs, solid down to the ground
        flight=lambda p,d,n,z0,z1,t,wd,lo=G:[box(g,(0,0,0),(t+.004 if d[0] else wd,wd if d[0] else t+.004,z0+(z1-z0)*(i+1)/n-lo),0,I['fairface'],.60,T=T((p[0]+d[0]*t*(i+.5),p[1]+d[1]*t*(i+.5),(z0+(z1-z0)*(i+1)/n+lo)/2))) for i in range(n)]
        xa=-R1+out; ya=-X-out/2; n1,n2,n3=7,16,8; t1,t2=.30,.27; y3=-X+.06; t3=(-.5-y3)/n3
        W_(rc(-R1,-X,-R1,-X),G,L1,rn=.66); flight((-X-out/2,-X+n1*t1),(0,-1),n1,.05,L1,t1,out); x2=-X+n2*t2; flight((-X,ya),(1,0),n2,L1,L2,t2,out); W_(rc(x2,R1,-R1,-X),G,L2,rn=.66); W_(rc(X,R1,-X,y3),G,L2,rn=.66); flight((X+out/2,y3),(0,1),n3,L2,L3,t3,out); W_(rc(X,R1,-.5,.35),G,L3,rn=.66)
        # skin of the stairs: flat faces that carry the marks of the boards
        sk=lambda O,U,P,rn:facet(g,O,U,(0,0,1),P,'fairface',rnd=.64); e=.012
        step=lambda s0,t,n,z0,z1:[q_ for i in range(n) for q_ in((s0+t*i,z0+(z1-z0)*(i+1)/n),(s0+t*(i+1),z0+(z1-z0)*(i+1)/n))]
        sk((-R1,-R1-e,0),(1,0,0),[(0,G),(2*R1,G),(2*R1,L2),(R1+x2,L2),*step(out,t2,n2,L1,L2)[::-1],(out,L1),(0,L1)],.56)
        sk((R1+e,-R1,0),(0,1,0),[(0,G),(R1+X,G),(R1+X,4.75),(R1+1.2,4.75),(R1+1.2,5.0),(R1+.35,5.0),(R1+.35,L3),(R1-.5,L3),*step(R1+y3,t3,n3,L2,L3)[::-1],(R1+y3,L2),(0,L2)],.42)
        yb=-X+n1*t1; sk((-R1-e,yb,0),(0,-1,0),[(0,G),(yb+R1,G),(yb+R1,L1),(n1*t1,L1),*step(0,t1,n1,.05,L1)[::-1]],.60)
        W_(rc(X,R1,.35,X),G,4.75,rn=.66); W_(rc(X,R1-.12,.35,1.2),4.75,5.0,rn=.66); W_(rc(X,X+.30,.62,X),4.75,h-.95,rn=.66); W_(rc(X+.30,X+.44,1.55,2.35),4.75,h-.75,rn=.66)
        # slabs on the four sides: from and to along the side as seen by who faces it, foot, top, how far they stand out
        for k,rows in enumerate(((( -X,X-.9,L1,h-1.62,.07),(-1.45,.35,L1+.2,h-2.85,.17),(1.15,X,L2,h-1.15,.15),(-X,-X+.5,L1,h-3.6,.05)),
                                 ((1.1-R1+X,2.1,-1.2,2.7,.15),(.9,1.5,-1.2,1.55,.26)),
                                 ((-X,-X+1.,G,h-.95,.16),(-1.35,-.35,G,h-2.2,.10),(.1,1.2,G,h-1.6,.22),(.7,1.9,G,h-4.4,.34),(1.75,X,G,h-2.9,.12),(-X+.6,-.6,G,h-5.2,.28)),
                                 ((-X,X,G,h-1.62,.08),(-X,-X+.62,G,h-1.5,.20),(-X+.82,-X+1.72,G,h-3.55,.27),(-X-.02,-X+.45,G,h-5.1,.34),(-.95,X-.25,L1-.9,h-4.3,.16)))):
            a=np.radians(90*k); R=A_([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); d0=out if k==1 else 0.
            for u0,u1,z0,z1,d in rows: P=A_([(u0,-X-d0-d),(u1,-X-d0-d),(u1,-X-d0+.1),(u0,-X-d0+.1)])@R.T; body(g,P,z0,z1,'fairface',lift=3.9,foot=0.,rnd=tone(),under='fairface' if z0>0 else None)
            if fine: [box(g,(0,0,0),(.022,.02,z1-z0),0,I['concrete'],.3,T=T(rz=a)@T((u,-X-d-.004,(z0+z1)/2))) for u,z0,z1,d in {0:((-1.35,h-1.55,h-.25,0.),(.2,h-2.8,h-.02,.16)),2:((-1.9,1.,h-1.,.16),(.6,3.5,h-1.65,.22),(-.9,.5,h-2.3,.10)),3:((1.1,h-1.5,h-.1,-.16),(.1,3.,h-1.65,.08),(.4,.2,h-4.35,.16))}.get(k,())]
        if fine:
            box(g,(.1,-R1-.02,.75),(.62,.05,1.9),0,I['millsteel'],.5); box(g,(-.75,-R1-.02,.2),(.5,.04,.75),0,I['cleanwhite'],.5)
        rl=lambda P:railing(g,P,.95,'blackmetal',1.5,(.02,),r=.018,fine=fine)
        rl([(-R1+.08,yb-.9,L1*.45),(-R1+.08,-X-.1,L1),(-R1+.08,-R1+.08,L1),(-X,-R1+.08,L1),(-X+t2*6,-R1+.08,L1+(L2-L1)*6/n2)]) if fine else None; rl([(x2-t2*5,-X-.08,L2-(L2-L1)*5/n2),(x2,-X-.08,L2),(X+.1,-X-.08,L2)]); rl([(R1-.08,-R1+.08,L2),(R1-.08,y3,L2),(R1-.08,-.5,L3),(R1-.08,.3,L3)])
        if fine:   # joints of the forms
            for k in range(4):
                a=np.radians(90*k); R=T(rz=a); o=R1 if k in(0,1) else X
                for u,z0,z1 in(((-1.9,-.1,1.25),(.95,-.1,3.2),(2.3,-.1,4.1)),((-1.75,-.1,4.6),(.55,-.1,4.6)),((-2.,-.1,5.),(1.3,-.1,4.6)),((-1.5,-.1,4.8),(.35,-.1,5.)))[k]: box(g,(0,0,0),(.016,.016,z1-z0),0,I['concrete'],.3,T=R@T((u,-o-.002,(z0+z1)/2)))
                for u0,u1,z in(((-.2,R1,1.6),(1.1,R1,2.9)),((-R1,X,1.55),(-R1,X,3.1)),((-X,X,1.5),(-X,X,3.1)),((-X,X,1.5),(-X,1.2,3.0)))[k]: box(g,(0,0,0),(u1-u0,.016,.016),0,I['concrete'],.3,T=R@T(((u0+u1)/2,-o-.002,z)))
        q=[(.65,-8.65),(3.15,-8.65),(3.15,-7.75),(.65,-7.75)]; iq=[(.77,-8.53),(3.03,-8.53),(3.03,-7.87),(.77,-7.87)]; body(g,q,-.6,.78,'concrete',top=None,rnd=.35); lid(g,q,.78,'concrete',[iq],rnd=.4); [side(g,b_,a_,.45,.78,'concrete',rnd=.3) for a_,b_ in zip(iq,iq[1:]+iq[:1])]; lid(g,iq,.45,'dark')
        for x,y in((-3.9,-5.2),(4.1,3.7)): rod(g,(x,y,-.4),(x,y,1.35),.07,'weathersteel',8); rod(g,(x,y,1.35),(x,y,1.85),.072,'cleanwhite',8)
        out_.append(S)
    return out_[0],out_[1],[pt('cheomdan',.1,.1,h+1.)]
# ---------------------------------------------------------------- glass cafe, raft, folded steel
def glasscafe(L=29.,w=9.6):
    """low cafe of glass under two roofs of concrete: a thin one that reaches far out over a walled garden at the left end and along the back, and a thicker one on it with its parapet and machines. Beside the right end lies a white terrace on a low wall. Front faces the pond"""
    out=[]; X,y=L/2,w/2
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); h=3.2; body(g,[(-X,-y+.3),(X,-y+.3),(X,y),(-X,y)],h,h+.34,'concrete',top='roof_grey',rnd=.55,under='concrete'); q=[(-X+5.2,-y),(X,-y),(X,y-2.3),(-X+5.2,y-2.3)]; iq=[(-X+5.6,-y+.4),(X-.4,-y+.4),(X-.4,y-2.7),(-X+5.6,y-2.7)]; body(g,q,h-.05,h+1.25,'concrete',top=None,rnd=.45,under='concrete'); lid(g,q,h+1.25,'concrete',[iq],rnd=.72); [side(g,b,a,h+.95,h+1.25,'concrete',rnd=.5) for a,b in zip(iq,iq[1:]+iq[:1])]; lid(g,iq,h+.95,'whitewalk',rnd=.75)
        body(g,[(-X+1.6,-y+1.6),(-X+6.,-y+1.6),(-X+6.,y-3.4),(-X+1.6,y-3.4)],h+.34,h+.62,'concrete',top='roof_grey',rnd=.6)
        for x,y_,a,b,c in((1.,.2,2.,1.1,.9),(4.4,-.3,1.5,1.,.8),(7.2,.5,2.2,.9,.7),(10.,-.6,3.2,.35,.35),(-3.2,.4,.9,.6,1.2)): block(g,(x,y_-.6,h+.95),(a,b,c),'concrete',rnd=.55) if not fine else [box(g,(x,y_-.6,h+.95+c*.5),(a*.55,b*.6,c*.9),0,I['metal'],.5)]+[rod(g,(x-a/2,y_-.6+s_*b/2,h+1.+c*k),(x+a/2,y_-.6+s_*b/2,h+1.+c*k),.03,'metal',4) for s_ in(-1,1) for k in(.5,.95)]
        gx0,gx1=-X+5.6,X-.8; q=[(gx0,-y+1.3),(gx1,-y+1.3),(gx1,y-1.4),(gx0,y-1.4)]; body(g,q,-.8,.42,'concrete',rnd=.5,top=None); body(g,q,.42,h,'glass',top=None,rnd=.35); [rod(g,(x,y_,.42),(x,y_,h),.035,'blackmetal',4) for x in np.linspace(gx0,gx1,11 if fine else 5) for y_ in(-y+1.28,y-1.38)]; block(g,(-X+6.4,.6,-.5),(.5,w-4.6,h+.5),'boardcast'); block(g,(3.5,1.,-.5),(3.2,2.,h+.5),'millsteel')
        strip(g,[(gx0+5.,-y+.9),(-X-3.5,-y+.9),(-X-3.5,y-1.),(-X+5.,y-1.)],-.9,.72,.28,'concrete',rnd=.66); lid(g,[(-X-3.4,-y+1.),(gx0,-y+1.),(gx0,y-1.1),(-X-3.4,y-1.1)],.06,'duff',rnd=.5)
        x0,x1,y0,y1=X-9.6,X+5.6,-y-3.2,-y+1.2; T_=[(x0,y0),(x1,y0),(x1,2.2),(X-.6,2.2),(X-.6,y1),(x0,y1)]; body(g,T_,-.9,.42,'concrete','whitewalk',rnd=.74); strip(g,[(x0,y0+.1),(x1-.1,y0+.1),(x1-.1,2.1)],.42,.80,.14,'concrete',rnd=.74); strip(g,[(x0,y1-.1),(x0+.1,y0)],.42,1.35,.05,'whiteglass')
        for x,y_ in((x0+2.2,y0+1.9),(x0+5.4,y0+2.2),(x1-2.2,y0+1.8),(x1-2.,-1.6)) if fine else (): box(g,(x,y_,1.14),(1.1,.75,.05),0,I['blackmetal'],.5); [box(g,(x+a*.4,y_+b*.28,.78),(.05,.05,.70),0,I['blackmetal'],.5) for a in(-1,1) for b in(-1,1)]; [(box(g,(x+a*.95,y_,.88),(.42,.44,.05),0,I['blackmetal'],.5),box(g,(x+a*1.14,y_,1.08),(.04,.44,.42),0,I['blackmetal'],.5),box(g,(x+a*.95,y_,.66),(.36,.36,.42),0,I['dark'],.5)) for a in(-1,1)]
        out.append(S)
    return out[0],out[1],[pt('gagabinbin',0.,0.,5.9)]
def raft(w=17.6,d=13.6,top=.55):
    """wide dark deck that fills most of a pond, its boards laid the short way"""
    S=H.Scene(); g=S.g('b'); n=int(w/.30); [box(g,(-w/2+(i+.5)*w/n,0,top-.05),(w/n-.016,d,.10),0,I['postdark'],.25+.5*((i*7)%5)/5) for i in range(n)]
    box(g,(0,0,top-.24),(w-.2,d-.2,.28),0,I['blackmetal'],.4); [rod(g,(x,y,-1.6),(x,y,top-.3),.13,'blackmetal',5) for x in np.linspace(-w*.44,w*.44,5) for y in(-d*.42,d*.42)]
    return S,None,[]
def foldframe(w=15.,d=10.,h0=4.6,h1=7.6):
    """open pavilion of folded black steel: sheets cut to points that touch the ground only at the corners, a sloping roof with ribs under it, and a floor of polished concrete"""
    out=[]; X,Y=w/2,d/2; P={'a':(-X,-Y,h0),'b':(X,-Y,h1),'c':(X,Y,h0+.8),'d':(-X,Y,h0-.3)}; t=.34
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); lid(g,[(-X-1.4,-Y-1.),(X+1.,-Y-1.4),(X+1.6,Y+1.),(-X-.8,Y+1.4)],.06,'disc',rnd=.5)
        for p,q,gap in(('a','b',lambda L,ha,hb:[(.5,-.3),(.75,ha-1.15),(L-.6,hb-1.35),(L-.5,-.3)]),('b','c',lambda L,ha,hb:[(1.3,-.3),(L*.60,3.5),(L-.8,-.3)]),('c','d',lambda L,ha,hb:[(1.1,-.3),(L*.42,3.0),(L-1.2,-.3)]),('d','a',lambda L,ha,hb:[(.9,-.3),(L*.55,2.7),(L-1.,-.3)])):
            A,B=A_(P[p]),A_(P[q]); L=np.linalg.norm((B-A)[:2]); u=np.r_[(B-A)[:2]/L,0]; n=A_([u[1],-u[0],0]); cut=gap(L,A[2],B[2]); o=[(0,-.3),*cut,(L,-.3),(L,B[2]),(0,A[2])]
            facet(g,(*A[:2],0),u,(0,0,1),o,'millsteel',rnd=.5); O=A_([*A[:2],0])-n*t; facet(g,O+u*L,-u,(0,0,1),[(L-a,b) for a,b in o],'blackmetal',rnd=.35)
            for (s0,z0),(s1,z1) in zip(cut[:-1],cut[1:]): g.add(A_([O+u*s0+[0,0,z0],O+u*s1+[0,0,z1],O+n*t+u*s1+[0,0,z1],O+n*t+u*s0+[0,0,z0]]),[[0,1,2,3]],None,I['millsteel'],.4)
            if fine: m=int(L/.3); [rod(g,O-n*.05+u*s_+[0,0,max(.1,np.interp(s_,[k[0] for k in cut],[k[1] for k in cut]) if cut[0][0]<s_<cut[-1][0] else 0)],O-n*.05+u*s_+[0,0,A[2]+(B[2]-A[2])*s_/L-.1],.035,'blackmetal',3) for s_ in np.linspace(.2,L-.2,m)]
        V=A_([P[k] for k in 'abcd']); g.add(V,[[0,1,3],[1,2,3]],None,I['millsteel'],.6); g.add(V-[0,0,.3],[[3,1,0],[3,2,1]],None,I['blackmetal'],.35)
        q=[(-X-3.6,-Y+1.),(-X,-Y+1.),(-X,-Y+4.),(-X-3.6,-Y+4.)]; body(g,q,-.3,3.1,'millsteel',top='millsteel',rnd=.45); out.append(S)
    return out[0],out[1],[pt('nammyeong',0.,0.,h1+1.2)]
# ---------------------------------------------------------------- walls of the gardens, entrance
def gardenwalls(rows):
    """walls through a garden. rows: [material, thickness, [[x, y, foot, top], ...]]"""
    S=H.Scene(); g=S.g('b')
    for m,t,P in rows: P=A_(P); strip(g,P[:,:2],P[:,2],P[:,3],t,m,rnd=.5)
    return S,None,[]
def entrycourt(sign=(0.,0.),walls=(),booth=None,slabs=()):
    """entrance: a dark upright stone with the name of the garden, walls of rusted steel, a ticket booth under a flat steel roof, and broad slabs of concrete laid on the slope. slabs: [[x, y, z] x 4]"""
    from prison import syllable
    S=H.Scene(); g=S.g('b')
    for q in slabs: q=A_(q); g.add(q,[[0,1,2,3] if area(q[:,:2])>0 else [3,2,1,0]],None,I['pavewash'],.6)
    for P in walls: P=A_(P); strip(g,P[:,:2],P[:,2],P[:,3],.16,'weathersteel')
    x,y=sign[:2]; z=sign[2] if len(sign)>2 else 0.; a=sign[3] if len(sign)>3 else 0.; W=T((x,y,z),rz=np.radians(a)); box(g,(0,0,1.45),(.95,.30,3.3),0,I['darkgranite'],.35,T=W)
    if booth: x,y,z,a=booth; W=T((x,y,z),rz=np.radians(a)); box(g,(0,0,1.15),(5.4,2.8,2.9),0,I['weathersteel'],.5,T=W); box(g,(0,-1.42,1.6),(4.4,.06,1.3),0,I['deepglass'],.4,T=W); box(g,(0,-.3,2.72),(6.6,4.,.22),0,I['weathersteel'],.65,T=W)
    return S,None,[pt('chiheomun',sign[0],sign[1],z+4.2)]
MAKE=dict(yuwon=yuwon,gardenpines=gardenpines,bushtrees=bushtrees,conifers=conifers,gardenstones=gardenstones,forkhouse=forkhouse,leantower=leantower,steelhouse=steelhouse,steelway=steelway,sunkcourt=sunkcourt,pondhall=pondhall,birdtower=birdtower,foldchapel=foldchapel,slabcube=slabcube,glasscafe=glasscafe,raft=raft,foldframe=foldframe,gardenwalls=gardenwalls,entrycourt=entrycourt)
