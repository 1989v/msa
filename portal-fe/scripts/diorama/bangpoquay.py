"""The fishing quay and the park on either side of the flower bridge at Bangpo harbour: paved ground behind walls, stones thrown at their foot, pines, the inn, the fish halls and the white tiered house.
Ground plan read by eye from a satellite picture, heights and faces from a photograph taken over the harbour at dusk and two taken from the shore. The back of each building, which no photograph shows, is a guess.
Makers follow landmarks.py: x east, y north, z up, metres, returning (far, near, parts). Ground is written round the middle of the place, buildings round their own."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString,Point
from shapely import contains_xy,distance,points
from kit import *
from parts import I
from sights import rod,pt
from coast import block
from garden import tube
def prism(*a,**k): import landmarks as L; return L.prism(*a,**k)
from seafront import quad
from seomun import bx,put_,word
import seastacks as K
A_=lambda q:np.asarray(q,float)
at_=lambda q:K.near_(A_(q)/3+[880.,0.]).reshape(A_(q).shape)      # enlarged picture of the harbour, pixel to metre
TOP=7.5                                       # height of the quay and of the ground in the park
NORTH=at_([(-255,690),(-72,585),(90,492),(165,545),(441,655),(630,738),(782,790),(850,815),(905,818),(955,798),(990,745),(1012,665),(1100,548),(1195,402),(1285,258),(1308,150),(1290,40),(1290,-12),(1225,-12),(1222,150),(1150,300),(1095,370),(985,330),(900,330),(700,372),(450,362),(285,318),(215,275),(100,200),(0,300),(-255,600)])
PARK=at_([(1110,1052),(1072,1018),(1146,958),(1262,826),(1336,744),(1396,620),(1464,418),(1545,378),(1710,350),(1830,385),(1830,690),(1640,800),(1395,958),(1064,1165)])
STRIP=at_([(1110,1052),(1064,1165),(870,1292),(700,1440),(520,1565),(444,1502),(546,1407),(699,1297),(966,1106)])
DECKS=(NORTH,PARK,STRIP)
SEAWALL=NORTH[1:10]; CREEKWALL=NORTH[9:18]; LANDN=K.LAND[6:16]   # the two sides of the quay and the edge of the flats before it
def pinetree(S,fine,n=3):
    """pines of a windy shore, a metre tall: a bare leaning trunk under a wide broken head"""
    for v in range(n):
        m=M(); r=np.random.default_rng(510+v); a=v*2.2; lean=A_([np.cos(a),np.sin(a),0])*.09; C=[lean*t**1.5+[0,0,-.03+t*.80] for t in np.linspace(0,1,5 if fine else 3)]; [rod(m,p,q,.017*(1-.13*i),'bark',6 if fine else 3) for i,(p,q) in enumerate(zip(C[:-1],C[1:]))]
        L=[(lean+[0,0,.90],.15)]+[(lean*(.5+z)+[np.cos(b)*d,np.sin(b)*d,z],w) for i,(z,d,w) in enumerate([(.78,.15,.16),(.76,.17,.15),(.79,.14,.14),(.63,.24,.16),(.60,.25,.15),(.65,.22,.16),(.58,.23,.14),(.46,.20,.12)]) for b in [i*2.4+v+r.normal()*.2]]
        for c,w in L: K.mound(m,c,(w,w,w*.55),21 if fine else 8,.041 if fine else .085,'seapine',r,.08,-.1); rod(m,lean*.6+[0,0,c[2]-.10],c,.008,'bark',4 if fine else 3)
        for _ in range(46 if fine else 9): b,e=r.uniform(0,6.283),.22*np.sqrt(r.random()); K.needle(m,lean+[np.cos(b)*e,np.sin(b)*e,r.uniform(.52,.80)],A_([np.cos(b)*.4,np.sin(b)*.4,-.1]),.036 if fine else .07,r,A_([.02,.02,.02]),'pineshade')
        S.lib[f'sp{v}']=('m',m)
PINESN=[(828,782,5.6),(852,792,7.4),(872,772,6.4),(898,788,7.6),(922,782,6.0),(942,768,6.6),(806,768,4.6),(884,756,4.8)]
PINESP=[(1094,1088,8.6),(1078,1124,8.),(1118,1100,7.4),(1146,1070,8.2),(1160,1040,7.),(1186,990,7.6),(1214,1006,8.8),(1206,944,7.),(1236,968,8.2),(1262,980,9.),(1250,918,7.4),(1288,900,8.4),(1336,946,9.2),(1318,972,8.),(1342,868,7.6),(1318,836,8.2),(1384,836,7.8),(1362,780,7.4),(1436,884,8.4),(1470,856,7.8),(1408,906,7.2),(970,1180,5.2),(854,1274,5.0)]
WOOD=at_([(1392,770),(1408,690),(1440,600),(1490,500),(1600,410),(1720,392),(1822,418),(1822,610),(1700,690),(1600,742),(1520,790),(1440,826)])
def bank(step):
    """the slope of thrown stone before the quay: its foot on the flats, its top against the wall, and how near each place is to the point where the bridge lands"""
    line=LineString(NORTH[:18]); c,n=K.along(LANDN,step); n=np.where(contains_xy(K.RING,*(c+n*3.).T)[:,None],n,-n); q=np.array([line.interpolate(line.project(Point(p))).coords[0] for p in c]); tip=np.exp(-(np.hypot(*(c-at_([925,800])).T)/26.)**2); w=1.5+5.5*tip; foot=c+n*w[:,None]; z=K.shape(*foot.T)[0]; d=np.linalg.norm(foot-q,axis=1); top=np.minimum(5.4+1.7*tip,z+1.+.62*d+1.2*tip); return np.c_[foot,z-.4],np.c_[q-n*.4,top],tip
def stones(S,fine):
    """loose stones on that slope, biggest round the point"""
    a,b,tip=bank(1.5 if fine else 3.6); R,B=[],[]; r=np.random.default_rng(3); k=5 if fine else 2
    for p,q,t in zip(a,b,tip):
        for i in range(k): u=(i+r.uniform(.1,.9))/k; (B if t>.4 else R).append(p*(1-u)+q*u-[0,0,.06])
    K.rubble(S,'foot',A_(R),1.05 if fine else 2.2,7,('stackrock',.95,.05)); K.rubble(S,'point',A_(B),1.45 if fine else 2.4,8,('stackrock',.80,.10))
def rail(g,line,fine,step=4.,h=1.05,mat='postgrey'):
    c,_=K.along(line,step if fine else step*2); [lathe(g,[(.085,TOP),(.085,TOP+h),(.0,TOP+h+.06)],7 if fine else 4,I[mat],c=(*p,0),smooth=False,rnd=.5) for p in c]; [tube(g,np.c_[c,np.full(len(c),TOP+z)],.032,'cleanwhite',5 if fine else 3) for z in((.5,.86) if fine else (.86,))]
def lamp(g,x,y,a,fine,h=8.5):
    d=A_([np.cos(a),np.sin(a),0]); o=A_([x,y,TOP]); rod(g,o,o+[0,0,h],.075,'postgrey',7 if fine else 4); rod(g,o+[0,0,h-.1],o+d*1.9+[0,0,h+.35],.045,'postgrey',5 if fine else 3); W=T(tuple(o+d*2.2+[0,0,h+.33]),rz=a); bx(g,(0,0,0),(.85,.30,.13),'postgrey',W)
def quayside(at=(0.,0.),grove=()):
    """ground on both sides of the harbour mouth, held by walls: the paved quay with stones at its foot, a knoll of pines where the bridge lands and the park with its trees across the water. grove: x, y, z, height of pines beyond the road"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(6)
        prism(g,NORTH,-1.,TOP,'brownpier','quaypave'); prism(g,STRIP,-1.,TOP,'brownpier','quaypave'); prism(g,PARK,-1.,TOP,'brownpier','lawn')
        # slope of broken stone between the quay and the flats
        a,b,_=bank(3. if fine else 7.); m_=(a+b)/2+[0,0,.25]; [grid(g,np.stack([a,m_,b],1),I['stackrock'],uv=np.tile(A_([.95,.05]),(len(a),3,1)),smooth=False,rnd=0.,flip=f) for f in(False,True)]
        stones(S,fine)
        # copings: a parapet to the sea, a kerb and a rail to the creek, a parapet along the strip and the park
        for l,h,w in((SEAWALL[:-2],.85,.35),(CREEKWALL,.28,.45),(STRIP[5:][::-1],.75,.40),(PARK[1:8],.45,.45)): c,n=K.along(l,3. if fine else 8.); sec=[(-w/2,-.9),(-w/2,h),(w/2,h),(w/2,-.9)]; grid(g,np.stack([np.c_[c+n*a,np.full(len(c),TOP+b)] for a,b in sec],1),I['pierstone'],smooth=False,rnd=.5,flip=False); grid(g,np.stack([np.c_[c+n*a,np.full(len(c),TOP+b)] for a,b in sec],1),I['pierstone'],smooth=False,rnd=.5,flip=True)
        rail(g,CREEKWALL[1:]+A_([-1.,.6]),fine); rail(g,PARK[2:6]+A_([.8,-.8]),fine)
        # tarred road along the creek, painted edges, places for cars by the sea wall
        rd=at_([(930,700),(985,655),(1072,540),(1168,392),(1248,250),(1270,120),(1252,-10)]); c,n=K.along(rd,5.); [grid(g,np.stack([np.c_[c+n*(o-w/2),np.full(len(c),TOP+z)],np.c_[c+n*(o+w/2),np.full(len(c),TOP+z)]],1),I[m],smooth=False,rnd=.5,flip=True) for o,w,z,m in((0,6.4,.02,'tarmac'),(-2.9,.14,.035,'cleanwhite'),(2.9,.14,.035,'cleanwhite'))]
        for a,b in((at_([300,560]),at_([745,742])),(at_([960,1126]),at_([725,1288]))):
            L=np.linalg.norm(b-a); e=(b-a)/L; n_=A_([-e[1],e[0]]); [quad(g,[(*(a+e*(t+s*.06)+n_*o),TOP+.03) for s,o in((-1,.5),(1,.5),(1,5.5),(-1,5.5))],'cleanwhite') for t in np.arange(0,L,2.6 if fine else 5.2)]
        gs=at_([(1050,1172),(872,1284),(716,1412),(640,1438),(842,1262),(1026,1146)]); prism(g,gs,TOP-.1,TOP+.10,'pierstone','lawn')
        # the knoll at the point
        cx=at_([872,776]); ax=at_([955,790])-at_([790,765]); ax/=np.linalg.norm(ax); ay=A_([-ax[1],ax[0]]); m,k=(28,7) if fine else (12,3); t=np.linspace(0,2*np.pi,m+1); G=[]
        for i in range(k+1): f=i/k; xy=cx+ax*(np.cos(t)*16.5*f)[:,None]+ay*(np.sin(t)*6.4*f)[:,None]; G.append(np.c_[xy,TOP-.05+1.7*(1-f**2)+.22*K.wave(xy[:,0],xy[:,1],3.,2)*(f<.95)])
        grid(g,np.stack(G),I['duff'],smooth=True,rnd=.3,flip=False); hill=lambda x,y:TOP-.05+1.7*max(0.,1-(((A_([x,y])-cx)@ax)/16.5)**2-(((A_([x,y])-cx)@ay)/6.4)**2)
        K.thicket(S,fine); [S.lib.pop(f'wp{v}') for v in range(3)]; X=[[] for _ in range(3)]
        for i in range(34): a=r.uniform(0,6.283); f=r.uniform(.55,1.02); p=cx+ax*np.cos(a)*16.*f+ay*np.sin(a)*6.2*f; e=r.uniform(.6,1.5); X[i%3].append(T((*p,hill(*p)+.15*e),rz=a,s=(e,e,e*.8)))
        # the park: pines in groups, scrub along the wall, a wood farther in
        pinetree(S,fine); Y=[[] for _ in range(3)]
        for i,(x,y,h) in enumerate(PINESN+PINESP): p=at_([x,y]); Y[i%3].append(T((*p,hill(*p) if i<len(PINESN) else TOP),rz=i*2.3,s=(h*1.4,h*1.4,h)))
        wall=LineString(PARK[1:6]); u=np.arange(2.,wall.length,2.1)
        for i,v in enumerate(u): p=A_(wall.interpolate(v).coords[0]); n_=A_([.62,-.78]); e=r.uniform(.5,1.15); r.random()<.72 and X[i%3].append(T((*(p+n_*r.uniform(1.6,4.5)),TOP+.15*e),rz=i*1.,s=(e,e,e*.85)))
        q=K.scatter(Polygon(WOOD).buffer(0),6.6,77); m_=S.lib
        for i,p in enumerate(q): h=r.uniform(6.5,9.5); Y[i%3].append(T((*p,TOP),rz=i*1.7,s=(h*1.5,h*1.5,h)))
        for i,(x,y,z,h) in enumerate(grove): Y[i%3].append(T((x,y,z-.2),rz=i*2.9,s=(h*1.45,h*1.45,h)))
        for v in range(3): S.put(f'bush{v}',X[v]); S.put(f'sp{v}',Y[v])
        S.lib={k_:v for k_,v in S.lib.items() if S.inst.get(k_)}
        # what stands about: net boxes, a container, crates, lamps, the round seat in the park
        for x,y,a,(l,w,h),m in((966,688,-38,(5.8,2.4,2.5),'creamslab'),(946,668,-38,(3.,2.3,2.3),'orangepaint'),(1004,632,52,(2.2,2.,1.7),'orangepaint'),(1016,618,48,(1.6,1.6,1.3),'tawnymetal'),(846,742,-14,(3.4,1.5,.9),'orangepaint'),(808,742,-20,(3.,1.4,.8),'bluepaint'),(560,420,-5,(6.,2.4,2.5),'cleanwhite'),(1110,520,52,(2.4,1.4,1.1),'bluepaint')): W=T((*at_([x,y]),TOP),rz=np.radians(a)); bx(g,(0,0,h/2),(l,w,h),m,W); h>2 and bx(g,(0,0,h+.05),(l+.12,w+.12,.10),'terracotta',W)
        for x,y,a in((792,690,-2.),(600,640,-2.),(400,560,-2.),(1040,600,.9),(1165,410,.9),(1255,230,.3),(1114,1150,2.2),(1174,962,2.4),(1256,940,2.4),(1396,930,2.2),(700,1420,2.2)): lamp(g,*at_([x,y]),a,fine)
        x,y=at_([1305,917]); t=np.linspace(0,2*np.pi,25 if fine else 13); tube(g,np.c_[x+2.1*np.cos(t),y+2.1*np.sin(t),0*t+TOP+.42],.20,'cleanwhite',6 if fine else 4); [rod(g,(x+2.1*np.cos(b),y+2.1*np.sin(b),TOP),(x+2.1*np.cos(b),y+2.1*np.sin(b),TOP+.4),.06,'postgrey',4) for b in t[:-1:3]]
        out.append(S)
    return K.home((out[0],out[1],[]),(*at,0.))
# ------------------------------------------------------------------ buildings, each in its own frame with the front to -y
def wins(g,W,xs,z0,z1,w,frame_,y=0.,fine=True,glass='smokeglass',sill=True):
    """windows in a row: dark panes set in a frame that stands a little proud of the wall"""
    for x in xs:
        quad(g,put_(W,[(x-w/2,y-.03,z0),(x+w/2,y-.03,z0),(x+w/2,y-.03,z1),(x-w/2,y-.03,z1)]),glass,[(0,0),(1,0),(1,1),(0,1)],.35+.3*abs(np.sin(x*7+z0)))
        if not fine: continue
        for a,b,c,d in((x-w/2,z0,.09,z1-z0),(x+w/2,z0,.09,z1-z0),(x,z0,.06,z1-z0)): bx(g,(a,y-.06,b+d/2),(c,.10,d),frame_,W)
        for z in(z0,z1): bx(g,(x,y-.07,z),(w+.16,.13 if z==z1 or not sill else .22,.09),frame_,W)
def both(make):
    out=[]
    for fine in(0,1): S=H.Scene(); make(S,S.g('b'),fine); out.append(S)
    return out
def quayinn():
    """the inn on the quay, its short end to the bridge: a white ribbed end wall under a projecting cornice, three lit panes above a tall slot of a window; a pale blue flank of large windows with a set-back top floor; a maroon tank room and letters turned to the sea on the roof; a blue metal hall on posts beside it. Long axis along x, the end wall at +x"""
    def make(S,g,fine):
        L,D=34.,14.5; E=np.eye(4); F=T((0,-D/2,0)); N=T((0,D/2,0),rz=np.pi); R=T((L/2,0,0),rz=np.pi/2); B=T((-L/2,0,0),rz=-np.pi/2)
        bx(g,(0,0,5.1),(L,D,11.4),'paleaqua'); bx(g,(-3.,0,12.3),(L-9.,D-2.4,3.),'slateblue'); bx(g,(L/2-4.5,0,6.6),(9.2,D+.3,14.4),'cleanwhite'); bx(g,(L/2-4.3,0,13.9),(10.,D+1.5,.55),'wallpale'); bx(g,(-4.5,0,10.95),(L-8.,D+.5,.35),'cleanwhite'); bx(g,(-3.,0,13.95),(L-8.4,D-1.8,.30),'cleanwhite'); bx(g,(0,0,.35),(L+.2,D+.5,.9),'pierstone')
        if fine: [bx(g,(L/2+.13,y,6.6),(.05,.07,13.2),'wallpale') for y in np.arange(-D/2+.3,D/2,.42)]
        wins(g,R,(-4.2,0.,4.2),12.1,13.1,2.,'cleanwhite',y=-.12,fine=fine,glass='litpanel'); wins(g,R,(-.6,),3.6,9.6,.95,'inkmetal',y=-.12,fine=fine); bx(g,(-.6,-.5,1.35),(1.7,.12,2.7),'inkmetal',R@T((0,.3,0))); bx(g,(-.6,-1.0,3.0),(3.,1.9,.16),'slateblue',R)
        for i,c in enumerate('모텔'): word(g,R,c,3.1,8.3-i*1.7,1.25,'navy',t=.15,deep=.08,y=-.13)
        for W,s in((N,1),(F,-1)):
            xs=[x for x in np.linspace(-L/2+2.2,L/2-11.4,7)]; xs=[-x for x in xs] if s>0 else xs
            for z in(.9,4.3,7.7): wins(g,W,xs,z+.2,z+(2.3 if z<1 else 2.45),1.7,'cleanwhite' if z>1 else 'inkmetal',fine=fine)
            wins(g,W@T((0,1.2,0)),xs,11.8,13.2,1.5,'cleanwhite',fine=fine); e=(-(L/2-4.5) if s>0 else L/2-4.5); wins(g,W,(e-2.,e+2.),8.2,9.6,1.0,'inkmetal',y=-.18,fine=fine); wins(g,W,(e-2.,e+2.),4.8,6.2,1.0,'inkmetal',y=-.18,fine=fine)
        wins(g,B,(-4.5,0.,4.5),4.5,6.3,1.5,'cleanwhite',fine=fine); wins(g,B,(-4.5,0.,4.5),7.9,9.7,1.5,'cleanwhite',fine=fine)
        bx(g,(5.2,-.6,15.5),(6.8,5.6,3.),'oxidesteel'); [bx(g,(5.2+dx,-.6,17.2),(.14,.14,.9),'inkmetal') for dx in(-2,2)]; bx(g,(5.2,-.6,18.2),(4.6,.25,1.3),'inkmetal')
        if fine: word(g,T((0,-D/2+.4,0)),'MOTEL',L/2-6.4,14.9,1.9,'inkmetal',t=.17,deep=.14,pitch=1.12); [bx(g,(L/2-11.4+2.5*i,-D/2+.75,15.5),(.08,.08,2.7),'postgrey') for i in range(5)]
        else: bx(g,(L/2-6.4,-D/2+.4,15.8),(9.6,.12,.9),'inkmetal')
        for z in(15.2,16.5): bx(g,(L/2-6.4,-D/2+.75,z),(10.6,.07,.07),'postgrey')
        # the metal hall on posts on the harbour side
        W=T((17.5,D/2+6.8,0)); bx(g,(0,0,5.9),(13.,10.,8.2),'jetgrey',W); bx(g,(0,0,10.1),(13.4,10.4,.25),'slateblue',W); [bx(g,(x,y,.9),(.28,.28,1.9),'inkmetal',W) for x in(-6,-2,2,6) for y in(-4.6,4.6)]; bx(g,(-1.5,.5,1.),(9.4,8.,2.),'gateframe',W)
        for U,l in((W@T((0,5.,0),rz=np.pi),13.),(W@T((6.5,0,0),rz=np.pi/2),10.)): wins(g,U,np.linspace(-l/2+2.2,l/2-2.2,3),6.9,8.4,1.9,'slateblue',fine=fine); wins(g,U,(-l/4,l/5),3.,4.7,1.5,'slateblue',fine=fine); fine and [bx(g,(x,-.03,5.9),(.06,.06,8.1),'slateblue',U) for x in np.arange(-l/2+.5,l/2,1.)]
    F,N=both(make); return F,N,[]
def fishhall():
    """the large fish hall on the creek: eating rooms behind white windows under a row of name boards, a stone-clad upper floor with green frames and a bright blue cornice that swells over the corner; a lower hall with the same roof beside it. Front to -y"""
    from gwangjang import signs,flat
    def make(S,g,fine):
        w,d=27.,31.; r=np.random.default_rng(4); bx(g,(0,0,1.9),(w,d,4.2),'ironbrown'); bx(g,(0,0,5.9),(w-.3,d-.3,4.2),'beigepaint'); food=('회','조개구이','꽃게탕','해물탕','대하구이','게국지','생선구이','매운탕')
        for e,l,o in((0,w,d/2),(90,d,w/2),(180,w,d/2),(270,d,w/2)):
            W=T((0,0,0),rz=np.radians(e))@T((0,-o,0)); n=int(l/3.3); xs=(np.arange(n)-(n-1)/2)*l/n
            if e in(0,90,270): wins(g,W,[x for i,x in enumerate(xs) if i%4!=2],.9,2.5,2.2,'cleanwhite',fine=fine); [bx(g,(x,-.05,1.2),(1.9,.10,2.4),'inkmetal',W) for i,x in enumerate(xs) if i%4==2]
            if e in(0,90) : signs(g,W@T((-l/2,0,0)),l,3.35,1.25,fine,r,words=food,unit=5.2,y=-.22)
            wins(g,W@T((0,.15,0)),xs[::1] if e!=180 else xs[::2],4.9,6.9,1.9,'jadepaint',fine=fine)
            # cornice: a band that leans outward
            P=A_([(-l/2-.9,-.9,7.5),(l/2+.9,-.9,7.5),(l/2+.35,-.35,8.7),(-l/2-.35,-.35,8.7)]); quad(g,put_(W,P),'bluepaint'); quad(g,put_(W,A_([(-l/2,.1,7.4),(l/2,.1,7.4),(l/2+.9,-.9,7.5),(-l/2-.9,-.9,7.5)])),'cleanwhite')
            if fine: [bx(g,(x,-.63,8.1),(.07,.08,1.3),'bluepaint',W@T((0,-.05,0))) for x in np.arange(-l/2,l/2+.1,.9)]
        bx(g,(0,0,8.55),(w+.5,d+.5,.30),'tarpblue'); bx(g,(4,6,9.6),(5,4,2.2),'wallwhite'); [bx(g,(x,y,9.1),(1.4,.9,1.),'sheetgrey') for x,y in((-8,-9),(-5.5,-9),(8,-3),(-9,4),(6,-11))]
        for i,c in enumerate('횟집'): word(g,T((-6.+i*2.3,-d/2+.6,0)),c,0,9.3,1.7,'tilebrick',t=.16,deep=.16)
        [bx(g,(-7.2+3.*i,-d/2+1.0,9.9),(.07,.07,2.5),'postgrey') for i in range(2)]
        # the lower hall, one step to the west
        W=T((-20.8,3.,0)); w2,d2=11.,25.; bx(g,(0,0,2.2),(w2,d2,5.4),'wallwhite',W); bx(g,(0,0,5.1),(w2+.8,d2+.8,.5),'tarpblue',W)
        for e,l,o in((0,w2,d2/2),(90,d2,w2/2),(180,w2,d2/2),(270,d2,w2/2)): U=W@T((0,0,0),rz=np.radians(e))@T((0,-o,0)); n=max(2,int(l/3.6)); wins(g,U,(np.arange(n)-(n-1)/2)*l/n,.8,2.6,2.3,'sheetgrey',fine=fine); e==0 and signs(g,U@T((-l/2,0,0)),l,3.5,1.1,fine,r,words=food,unit=5.,y=-.2)
    F,N=both(make); return F,N,[]
def tierhouse():
    """the white house on the bay west of the quay: three floors that step back like decks, each under a slab that runs past its windows, and a grey stair tower. Front to -y"""
    def make(S,g,fine):
        for z,w,d,x in((0.,25.,15.,0.),(3.7,19.,11.,1.5),(7.1,12.,8.,3.)):
            n=9 if fine else 5; t=np.linspace(-np.pi/2,np.pi/2,n); ring=lambda w,d:np.r_[np.c_[w/2-d/2+d/2*np.cos(t)+x,d/2*np.sin(t)],np.c_[-w/2+d/2-d/2*np.cos(t)+x,-d/2*np.sin(t)]]
            prism(g,ring(w,d),z-.6,z+3.4,'wallwhite'); prism(g,ring(w+.14,d+.14),z+1.0,z+2.5,'smokeglass'); prism(g,ring(w+2.2,d+2.2),z+3.0,z+3.45,'cleanwhite')
            if fine: [bx(g,(*p,z+1.75),(.14,.14,1.6),'cleanwhite') for p in K.rim_of(Polygon(ring(w+.2,d+.2)),1.7)]
            if fine and z<7: c=K.rim_of(Polygon(ring(w+1.9,d+1.9)),1.6); c=np.r_[c,c[:1]]; tube(g,np.c_[c,np.full(len(c),z+4.35)],.03,'satinsteel',4); [rod(g,(*p,z+3.4),(*p,z+4.35),.02,'satinsteel',3) for p in c[:-1]]
        bx(g,(10.4,1.,8.),(3.4,3.4,17.),'fairface'); bx(g,(10.4,-.72,8.5),(1.5,.06,12.),'greenglass'); bx(g,(-17.,1.,1.6),(12.,8.,4.),'wallwhite'); bx(g,(-17.,1.,3.7),(12.8,8.8,.3),'cleanwhite'); wins(g,T((-17.,-3.,0)),(-4,-1.3,1.4,4.1),.8,2.5,1.9,'sheetgrey',fine=fine)
    F,N=both(make); return F,N,[]
MAKE=dict(quayside=quayside,quayinn=quayinn,fishhall=fishhall,tierhouse=tierhouse)
