"""Insadong-gil in Seoul: the paved street, the buildings along it one by one on their map outlines, what stands on the pavement, and the lamps and stone blocks.
Storeys, wall materials, windows, awnings and the places of signs are read from photographs taken along the street; signs carry the trade, not the name of the shop.
Makers follow landmarks.py: x east, y north, z up, metres from the anchor, returning (far, near, parts). On a wall, x runs along it, the street is at -y."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
from seomun import bx,put_,pane,beam,wall_,twin,glyph,parapet,_V
from sayuwon import ccw,side,lid
from chinastreet import clutter,plainwall
from chinatown import A_,E4,both
for _k,_v in {'ㅖ':(1,[[(.42,1),(.42,0)],[(.95,1),(.95,0)],[(0,.66),(.42,.66)],[(0,.38),(.42,.38)]]),'ㅚ':(1,[[(-.78,.24),(-.78,.06)],[(-1.5,.06),(-.06,.06)],[(.55,1),(.55,0)]]),'ㅟ':(1,[[(-1.5,.16),(-.06,.16)],[(-.78,.16),(-.78,-.08)],[(.55,1),(.55,0)]]),'ㅢ':(1,[[(-1.5,.06),(-.06,.06)],[(.55,1),(.55,0)]]),'ㅝ':(1,[[(-1.5,.16),(-.06,.16)],[(-.78,.16),(-.78,-.08)],[(.75,1),(.75,0)],[(.15,.44),(.75,.44)]])}.items(): _V.setdefault(_k,_v)
CLOTH=('blushpaint','discream','lilacwood','edgewhite','rosecloth','mintpaint','skycloth','indigocloth','maroon','ochrepanel','slateviolet','navy','honeypanel','leafred','postgreen')
STOCK=dict(cloth=CLOTH,craft=('postred','yellow','tarpblue','edgewhite','boomyellow','rosepaint','postgreen','skypaint','discream','chinared','limepaint'),pot=('tileaqua','discream','edgewhite','mintpaint','brownsteel','wallpale','paleaqua','terracotta'),paper=('edgewhite','discream','blushpaint','boomyellow','skycloth','rosecloth','leafred','wallpale'),sweet=('boomyellow','honeypanel','discream','leafred','ringorange','edgewhite','limepaint'))
# ---------------------------------------------------------------- letters and signs
def letters(g,W,x,z,e,text,ink,y=0.,pitch=1.12,up=False,t=.066):
    """flat strokes of a word, its middle at x, z on the plane y of W; e: height of a letter"""
    n=len(text)
    for i,c in enumerate(text):
        if c==' ': continue
        o=(i-(n-1)/2)*e*pitch; cx,cz=(x,z-o) if up else (x+o,z)
        for s_ in glyph(c):
            P=(A_(s_)-.5)*[e*.92,e]+[cx,cz]
            for p,v in zip(P[:-1],P[1:]): u=(v-p)/max(float(np.linalg.norm(v-p)),1e-6)*t*e; k=A_([-u[1],u[0]]); quad(g,put_(W,[(a,y-.012,b) for a,b in(p-u-k,v+u-k,v+u+k,p-u+k)]),ink)
def label(g,fine,W,x,z,w,h,text,ground,ink,y=0.,deep=.10,up=None,e=None):
    """board on a wall with a word on it"""
    bx(g,(x,y-deep/2,z),(w,deep,h),ground,W,.55); up=(h>w*1.25) if up is None else up
    if not text: return
    n=len(text); e=e or (min(.68*w,.88*h/n/1.1) if up else min(.60*h,.86*w/n/1.12)); q=max(1.1,min(1.5,(.86*h if up else .7*w)/n/e))
    if fine: letters(g,W,x,z,e,text,ink,y-deep,q,up)
    elif n*e*(w if not up else h)>2.2: bx(g,(x,y-deep-.01,z),(e*.5,.01,n*e*q*.8) if up else (n*e*q*.8,.01,e*.42),ink,W)
def blade(g,fine,W,x,z,w,h,text,ground,ink,out=.28):
    """sign that stands out from a wall and is read along the street"""
    for s in(1,-1): label(g,fine,W@T((x,-out-w/2,0),rz=s*np.pi/2),0,z,w,h,text,ground,ink,deep=.09)
    if fine: [rod(g,put_(W,(x,0,z+s*h*.36)),put_(W,(x,-out,z+s*h*.36)),.022,'blackmetal',4) for s in(-1,1)]
def stack(g,fine,W,x,z0,w,items,out=.22):
    """signs of every tenant one above the other. items: [height, word, board, letters]"""
    for h,t,a,b in items: blade(g,fine,W,x,z0+h/2,w,h-.06,t,a,b,out); z0+=h
    rod(g,put_(W,(x,-out-w/2,z0-sum(i[0] for i in items)-.2)),put_(W,(x,-out-w/2,z0+.25)),.05,'postdark',4)
def awning(g,fine,W,x0,x1,z,out=1.5,drop=.62,mat='postred',val=.22,text='',ink='edgewhite',y=0.):
    """cloth roof on a shop front with a strip hanging from its edge"""
    a,b=(y-.05,z),(y-out,z-drop); twin(g,put_(W,[(x0,*a),(x1,*a),(x1,*b),(x0,*b)]),mat,.5); twin(g,put_(W,[(x0,*b),(x1,*b),(x1,b[0],b[1]-val),(x0,b[0],b[1]-val)]),mat,.3)
    if not fine: return
    for x in(x0,x1): g.add(put_(W,[(x,*a),(x,*b),(x,a[0],b[1])]),[[0,1,2],[2,1,0]],None,I[mat],.25); rod(g,put_(W,(x,y-.02,z-drop-.9)),put_(W,(x,*b)),.02,'blackmetal',4)
    text and letters(g,W,(x0+x1)/2,b[1]-val/2,val*.74,text,ink,b[0]-.006,1.3)
# ---------------------------------------------------------------- goods
def good(g,W,c,s,mat,rnd=.5):
    """box seen from the street: front, top and sides"""
    x,y,z=c; a,d,h=s[0]/2,s[1]/2,s[2]/2; V=[(x-a,y-d,z-h),(x+a,y-d,z-h),(x+a,y-d,z+h),(x-a,y-d,z+h),(x-a,y+d,z-h),(x+a,y+d,z-h),(x+a,y+d,z+h),(x-a,y+d,z+h)]; g.add(put_(W,V),[[0,1,2,3],[3,2,6,7],[1,5,6,2],[4,0,3,7]],None,I[mat],rnd)
def garment(g,W,x,y,z,w,h,mat,a,rnd,kind):
    """one piece on a hanger: a jacket, a dress or a length of cloth"""
    P={0:[(-.30,0),(-.10,.06),(.10,.06),(.30,0),(.50,-.52),(.36,-.56),(.27,-.25),(.28,-1.),(-.28,-1.),(-.27,-.25),(-.36,-.56),(-.50,-.52)],1:[(-.24,0),(-.08,.05),(.08,.05),(.24,0),(.20,-.38),(.44,-1.),(-.44,-1.),(-.20,-.38)],2:[(-.22,.02),(.22,.02),(.27,-1.),(-.27,-1.)]}[kind]
    V=A_([(p*w*np.cos(a),p*w*np.sin(a),q*h) for p,q in P])+[x,y,z]; t,_=tri(A_(P)); F=[list(map(int,f)) for f in t]; g.add(put_(W,V),F+[f[::-1] for f in F],None,I[mat],rnd)
def rack(g,fine,W,x0,x1,y,z,pal,r,step=.16,h=.95,stand=True):
    """clothes on a rail"""
    if not fine: [bx(g,(x0+(x1-x0)*(i+.5)/3,y,z-h*.5),((x1-x0)/3.1,.3,h*.95),pal[int(r.integers(len(pal)))],W,r.random()) for i in range(3)]; return
    rod(g,put_(W,(x0,y,z+.06)),put_(W,(x1,y,z+.06)),.016,'satinsteel',4)
    if stand: [rod(g,put_(W,(x,y,.02)),put_(W,(x,y,z+.06)),.016,'satinsteel',4) for x in(x0,x1)]
    k=int(r.integers(3)); c=int(r.integers(len(pal)))
    for x in np.arange(x0+.08,x1-.04,step):
        if r.random()<.25: c=int(r.integers(len(pal)))
        garment(g,W,x,y,z,.48,h*r.uniform(.78,1.05),pal[c],1.25+r.uniform(-.16,.16),r.random(),k)
def table(g,fine,W,x,y,w,d,h,pal,r,skirt=None,rows=3,tier=.16):
    """stand with small goods in steps towards the street"""
    bx(g,(x,y,h/2),(w,d,h),skirt or pal[int(r.integers(len(pal)))],W,r.random())
    if not fine: bx(g,(x,y,h+.1),(w*.9,d*.8,.2),pal[int(r.integers(len(pal)))],W); return
    for j in range(rows):
        n=max(2,int(w/r.uniform(.17,.30))); yy=y-d/2+d*(j+.5)/rows; zz=h+tier*j; j and bx(g,(x,yy,h+tier*j/2),(w*.96,d/rows,tier*j),'wallpale',W)
        for i in range(n): a=r.uniform(.10,.24); good(g,W,(x-w/2+w*(i+.5)/n,yy,zz+a/2),(w/n*r.uniform(.6,.92),d/rows*.72,a),pal[int(r.integers(len(pal)))],r.random())
def cards(g,fine,W,x,y,r,h=1.55,w=.55):
    """turning stand of postcards and small prints"""
    for a in(.3,.3+np.pi/2): V=W@T((x,y,0),rz=a); bx(g,(0,0,h/2+.12),(w,.05,h-.2),'edgewhite',V); fine and [bx(g,((i-1)*w*.31,s*.035,.36+j*.24),(w*.25,.015,.19),STOCK['craft'][int(r.integers(11))],V,r.random()) for j in range(int((h-.35)/.24)) for i in range(3) for s in(-1,1)]
def jar(g,W,x,y,z,h,mat,r):
    q=r.integers(3); p=[[(.20,0),(.42,.35),(.44,.62),(.18,.88),(.22,1.)],[(.22,0),(.36,.3),(.20,.75),(.13,.85),(.17,1.)],[(.26,0),(.50,.5),(.46,.85),(.36,1.)]][int(q)]; lathe(g,[(a*h,b*h) for a,b in p],8,I[mat],c=put_(W,(x,y,z)),cap=False,rnd=r.random())
def shelves(g,fine,W,x0,x1,z0,z1,y,pal,r,n=4,pots=False):
    """goods on boards against a back wall"""
    for j in range(n):
        z=z0+(z1-z0)*j/n; h=(z1-z0)/n; bx(g,((x0+x1)/2,y-.12,z-.02),(x1-x0,.26,.04),'honeypine',W)
        if not fine: bx(g,((x0+x1)/2,y-.1,z+h*.35),((x1-x0)*.9,.2,h*.5),pal[int(r.integers(len(pal)))],W,r.random()); continue
        m=max(2,int((x1-x0)/r.uniform(.20,.36)))
        for i in range(m):
            x=x0+(x1-x0)*(i+.5)/m; a=h*r.uniform(.35,.78)
            if pots and r.random()<.7: jar(g,W,x,y-.14,z,a,pal[int(r.integers(len(pal)))],r)
            else: good(g,W,(x,y-.13,z+a/2),((x1-x0)/m*r.uniform(.5,.86),.16,a),pal[int(r.integers(len(pal)))],r.random())
def brushes(g,W,x0,x1,z,y,r):
    """writing brushes hung in rows, thick and thin"""
    for j,(zz,l) in enumerate(((z,.42),(z-.50,.36),(z-.94,.30))):
        rod(g,put_(W,(x0,y,zz+.03)),put_(W,(x1,y,zz+.03)),.012,'honeypine',4)
        for x in np.arange(x0+.05,x1-.03,.095): k=l*r.uniform(.8,1.); good(g,W,(x,y,zz-k*.32),(.022,.022,k*.62),('hanokwood','honeypine','blackstone','discream')[int(r.integers(4))],r.random()); good(g,W,(x,y,zz-k*.8),(.032,.032,k*.36),('edgewhite','discream','umber')[int(r.integers(3))],r.random())
def pots(g,fine,W,x0,x1,y,r,n=3):
    """potted plants by a door"""
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n; h=r.uniform(.26,.42); lathe(g,[(h*.34,0),(h*.5,h)],8 if fine else 5,I[('terracotta','postgrey','brownsteel','edgewhite')[int(r.integers(4))]],c=put_(W,(x,y,0)),rnd=r.random()); bush(g,put_(W,(x,y,h)),r.uniform(.26,.42),26 if fine else 8,r)
def bush(g,c,R,n,r,mat='boxsprig',flat=.8):
    """loose ball of leaves"""
    for i in range(n): d=r.normal(size=3); d[2]=abs(d[2]); d/=np.linalg.norm(d); p=A_(c)+d*[R,R,R*flat*1.3]*r.uniform(.55,1.); u=np.cross(d,r.normal(size=3)); u/=np.linalg.norm(u); v=np.cross(d,u)+d*.5; s=R*.42; g.add(A_([p-u*s-v*s,p+u*s-v*s,p+u*s+v*s,p-u*s+v*s]),[[0,1,2,3],[3,2,1,0]],[[(0,0),(1,0),(1,1),(0,1)],[(0,1),(1,1),(1,0),(0,0)]],I[mat],r.random())
def room(g,fine,W,x0,x1,z0,z1,d,wall='panelivory',floor_='walkwood'):
    """recess behind an opening: floor, back, sides and ceiling with a strip of light"""
    if not fine: pane(g,W,x0,x1,z0,z1,'blackstone',y=.10); return
    pane(g,W,x0,x1,z0,z1,wall,y=d); quad(g,put_(W,[(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)]),floor_); quad(g,put_(W,[(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)]),'drumgrey')
    quad(g,put_(W,[(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)]),wall); quad(g,put_(W,[(x1,d,z0),(x1,0,z0),(x1,0,z1),(x1,d,z1)]),wall); bx(g,((x0+x1)/2,d*.45,z1-.05),((x1-x0)*.8,.10,.05),'ledline',W)
def frames(g,fine,W,x0,x1,z0,z1,n,mat='blackmetal',t=.06,rows=(),y=.06,d=.10):
    """bars of a shop window without the glass"""
    [bx(g,((x0+x1)/2,y,z),(x1-x0,d,t),mat,W) for z in(z0+t/2,z1-t/2,*[z0+(z1-z0)*k for k in rows])]; [bx(g,(min(max(x0+(x1-x0)*i/n,x0+t/2),x1-t/2),y,(z0+z1)/2),(t,d,z1-z0),mat,W) for i in range(n+1) if fine or i in(0,n)]
# ---------------------------------------------------------------- ground storeys
def ground(g,fine,W,L,kind,r,low=2.95,band=.78,wall='greypaver',board='blackmetal',ink='edgewhite',name='',awn=None,frame_='blackmetal',stock='craft',sill=.12,text=''):
    """shop on the street. kind: glass, rack, brush, tea, gallery or food"""
    top=low+band; n=max(1,int(round(L/(3.6 if kind in('glass','gallery') else 3.0)))); w=L/n; pal=STOCK[stock]; p=.16
    bx(g,(L/2,.10,sill/2-.2),(L,.5,sill+.4),'ashstone',W)
    for i in range(n+1): x=min(max(w*i,p/2+.02),L-p/2-.02); bx(g,(x,.02,low/2),(p*(1.7 if i in(0,n) else 1),.24,low),wall if kind!='tea' else 'hanokwood',W)
    for i in range(n):
        a,b=w*i+p,w*(i+1)-p; k=np.random.default_rng(r.integers(1<<30)); door=i==n//2
        if kind in('glass','gallery'):
            room(g,fine,W,a,b,sill,low,1.5,'wallwhite' if kind=='gallery' else 'panelivory'); m=max(2,int((b-a)/1.25)); frames(g,fine,W,a,b,sill,low,m,frame_,.055,(.80,) if door else ())
            if kind=='gallery': [bx(g,(a+(b-a)*t,1.42,1.6),((b-a)*.32,.06,k.uniform(.8,1.3)),pal[int(k.integers(len(pal)))],W,k.random()) for t in(.27,.73)]
            else: fine and shelves(g,fine,W,a+.1,b-.1,sill+.25,low-.5,1.45,pal,k,3,stock=='pot'); fine and not door and [table(g,fine,W,a+(b-a)*t,.55,(b-a)*.36,.5,.55,pal,k,'honeypine',2,.10) for t in(.27,.73)]
        elif kind=='rack':
            room(g,fine,W,a,b,sill,low,1.3,'panelivory'); fine and shelves(g,fine,W,a+.05,b-.05,sill+.3,low-.35,1.25,pal,k,4); rack(g,fine,W,a+.1,b-.1,-.10,low-.45,CLOTH if stock=='cloth' else pal,k,.20,.9,False)
        elif kind=='brush':
            room(g,fine,W,a,b,sill,low,1.2,'panelivory'); fine and (brushes(g,W,a+.1,b-.1,low-.35,.30,k),shelves(g,fine,W,a+.05,b-.05,sill+.25,low-1.3,1.15,STOCK['paper'],k,3)); table(g,fine,W,(a+b)/2,-.05,(b-a)*.9,.6,.62,STOCK['paper'],k,'hanokwood',3)
        elif kind=='tea':
            pane(g,W,a,b,sill,low,'paperwall',y=.12); frames(g,fine,W,a,b,sill,low,max(2,int((b-a)/.62)),'hanokwood',.05,(.26,.30,.86),y=.08); bx(g,((a+b)/2,.07,sill+.36),(b-a,.08,.70),'hanokwood',W)
            if fine: [bx(g,((a+b)/2,.085,z),(b-a,.03,.022),'hanokwood',W) for z in np.arange(sill+1.0,low-.45,.20)]; [bx(g,(x,.085,(sill+low)/2+.2),(.022,.03,low-sill-.9),'hanokwood',W) for x in np.arange(a+.15,b,.155)]
        elif kind=='food':
            room(g,fine,W,a,b,sill,low,1.2,'discream'); bx(g,((a+b)/2,-.05,.55),(b-a-.1,.7,1.1),'satinsteel',W); fine and table(g,fine,W,(a+b)/2,-.05,(b-a)*.86,.5,1.1,STOCK['sweet'],k,'satinsteel',2,.06); bx(g,((a+b)/2,.5,low-.55),((b-a)*.9,.06,.8),'boomyellow',W); fine and [bx(g,(a+(b-a)*(j+.5)/5,.46,low-.55),((b-a)*.14,.02,.5),STOCK['sweet'][int(k.integers(7))],W,k.random()) for j in range(5)]
    bx(g,(L/2,-.03,low+band/2),(L,.30,band),board,W)
    if name: e=min(.50*band+.08,.8*L/len(name)/1.25); (letters(g,W,L/2,low+band/2+.02,e,name,ink,-.18,1.28) if fine else bx(g,(L/2,-.19,low+band/2),(len(name)*e*1.1,.01,e*.5),ink,W))
    if awn: awning(g,fine,W,.1,L-.1,low+.06,awn[1] if len(awn)>1 else 1.45,.55,awn[0],text=text,y=-.14)
    return top
# ---------------------------------------------------------------- walls above
def rows_(z0,z1,n): h=(z1-z0)/n; return [(z0+h*i,z0+h*(i+1)) for i in range(n)]
def window(g,fine,W,x,z,w,h,frame_='blackmetal',glass='bayglass',n=2,y=0.,t=.05,rows=(),r=.5,proud=.06):
    """window with bars, its glass a little behind the face of the frame"""
    pane(g,W,x-w/2,x+w/2,z-h/2,z+h/2,glass,y=y-proud*.35,rnd=r,cell=(w/n,h))
    for s in(-1,1): bx(g,(x+s*(w/2+t/2),y-proud/2,z),(t,proud,h+t*2),frame_,W); bx(g,(x,y-proud/2,z+s*(h/2+t/2)),(w,proud,t),frame_,W)
    if fine: [bx(g,(x-w/2+w*i/n,y-proud*.55,z),(t*.8,proud*.5,h),frame_,W) for i in range(1,n)]; [bx(g,(x,y-proud*.55,z-h/2+h*k),(w,proud*.5,t*.8),frame_,W) for k in rows]
def face(g,W,L,z0,z1,mat,rnd,swap=False,y=0.):
    """plain wall, the grain upright when swap is set"""
    quad(g,put_(W,[(0,y,z0),(L,y,z0),(L,y,z1),(0,y,z1)]),mat,[(z0,0),(z0,L),(z1,L),(z1,0)] if swap else [(0,z0),(L,z0),(L,z1),(0,z1)],rnd)
def ledges(g,fine,W,L,z0,z1,mat,r,pitch=.60,lip=.16):
    """wall of overlapping boards or rough courses, each leaning out over the one below"""
    m=max(1,int(round((z1-z0)/pitch))); h=(z1-z0)/m
    if not fine: m=max(1,m//3); h=(z1-z0)/m
    for i in range(m):
        z=z0+h*i; k=r.random(); u=r.uniform(0,7); quad(g,put_(W,[(0,-.02,z),(L,-.02,z),(L,-lip,z+h*.94),(0,-lip,z+h*.94)]),mat,[(u,z),(u+L,z),(u+L,z+h),(u,z+h)],k); quad(g,put_(W,[(0,-lip,z+h*.94),(L,-lip,z+h*.94),(L,0,z+h),(0,0,z+h)]),mat,rnd=k*.5)
        for x,s in((0,1),(L,-1)): g.add(put_(W,[(x,0,z),(x,-.02,z),(x,-lip,z+h*.94),(x,0,z+h)]),[[0,1,2,3][::s]],None,I[mat],k)
def upper(g,fine,W,L,z0,z1,n,kind,r,wall='wallpale',frame_='blackmetal',glass='bayglass',gap=2.6,w=1.3,hh=1.55,lines=1.2,sill=.95):
    """storeys above the shops. kind: ribbon, punched, boards, ledge, bars, slats, panels, curtain, arches, frame, hex or blank"""
    R=rows_(z0,z1,n); q=r.random()
    if kind in('ledge',): ledges(g,fine,W,L,z0,z1,wall,r,lines); y=-.17
    elif kind=='hex': hexwall(g,fine,W,L,z0,z1,r,wall)
    elif kind!='curtain': face(g,W,L,z0,z1,wall,q,kind=='boards'); y=0.
    if kind=='boards' and fine: [bx(g,(x,-.012,(z0+z1)/2),(.02,.024,z1-z0),'umber',W) for x in np.arange(.30,L-.1,.30)]
    if kind=='panels' and fine: [bx(g,(L/2,-.004,z),(L,.012,.03),'drumgrey',W) for z in np.arange(z0+lines/2,z1-.1,lines/2)]; [bx(g,(x,-.004,(z0+z1)/2),(.025,.012,z1-z0),'drumgrey',W) for x in np.arange(lines,L-.3,lines)]
    if kind in('ribbon','panels'):
        for a,b in R: window(g,fine,W,L/2,a+(b-a)*.54,L-(.9 if kind=='ribbon' else 1.6),hh,frame_,glass,max(2,int(L/1.25)),r=r.random())
    elif kind in('punched','boards'):
        m=max(1,int(round(L/gap)))
        for a,b in R:
            for i in range(m): window(g,fine,W,L*(i+.5)/m,a+(b-a)*.52,min(w,L/m-.5),min(hh,(b-a)*.66),frame_,glass,2,r=r.random())
    elif kind=='ledge':
        for a,b,c,d in ((L*.72,z0+(z1-z0)*.50,1.15,1.75),(L*.30,z0+(z1-z0)*.80,1.0,1.5),(L*.80,z0+(z1-z0)*.84,1.1,1.3)): window(g,fine,W,a,b,c,d,'duskpaint','pane',1,y=-.16,r=r.random())
    elif kind=='arches': arches(g,fine,W,L,z0,z1)
    elif kind=='frame':
        for a,b in R:
            window(g,fine,W,L/2,a+(b-a)*.52,L-.8,(b-a)*.74,frame_,glass,max(2,int(L/1.4)),r=r.random())
            if fine: [bx(g,(x,-.12,(a+b)/2),(.05,.12,(b-a)*.80),'honeypine',W,r.random()) for x in np.arange(.45,L-.4,.30) if (x/L)%.5<.27]
        [bx(g,(L/2,-.14,z),(L,.30,.34),wall,W) for z in(z0+.17,*[b-.17 for _,b in R])]; [bx(g,(x,-.14,(z0+z1)/2),(.36,.30,z1-z0),wall,W) for x in(.18,L-.18)]
    elif kind=='curtain':
        for a,b in R: k=max(2,int(round(L/1.5))); pane(g,W,0,L,a,b,glass,y=0.,rnd=r.random(),cell=(L/k,(b-a)/2)); fine and [bx(g,(L*i/k,-.03,(a+b)/2),(.05,.07,b-a),frame_,W) for i in range(k+1)]; fine and [bx(g,(L/2,-.03,z),(L,.07,.05),frame_,W) for z in(a,(a+b)/2)]
    elif kind=='bars':
        for a,b in R: window(g,fine,W,L/2,a+(b-a)*.5,L-.5,(b-a)*.72,frame_,glass,max(2,int(L/1.1)),rows=(.5,),r=r.random())
        for z in np.arange(z0+.1,z1,.30 if fine else .9): bx(g,(L/2,-.62,z),(L,.10,.07 if fine else .2),'zincsteel',W)
        for i in range(int(L/2.2)+2): x=min(L*i/(int(L/2.2)+1),L-.05); bx(g,(x,-.55,(z0+z1)/2),(.07,.07,z1-z0),'zincsteel',W); fine and [bx(g,(x,-.28,a),(.06,.56,.06),'zincsteel',W) for a,_ in R]
    elif kind=='slats':
        m=max(1,int(round(L/3.2)))
        for a,b in R: window(g,fine,W,L/2,a+(b-a)*.5,L*.5,(b-a)*.6,frame_,glass,3,r=r.random())
        for s in(0,1): x0,x1=(0,L*.24) if s==0 else (L*.76,L); [bx(g,(x,-.10,(z0+z1)/2),(.055 if fine else .2,.14,z1-z0),'hanokwood',W,r.random()) for x in np.arange(x0+.1,x1,.145 if fine else .5)]
def strut(g,p,q,w,d,mat,W):
    """bar from p to q, upright ones included"""
    if np.hypot(*(q-p)[:2])<.004: o=W.copy(); o[:3,3]=(p+q)/2; bx(g,(0,0,0),(w,d,abs(q[2]-p[2])),mat,o)
    else: beam(g,p,q,w,d,mat)
def arches(g,fine,W,L,z0,z1,mat='creamrender'):
    """screen of upright strips that gather into columns with pointed openings between them, a net of lozenges along the top"""
    for a,b in rows_(z0,z1,3): pane(g,W,.2,L-.2,a+.2,b-.15,'bayglass',y=-.02,cell=(1.2,b-a-.35))
    m=max(2,int(round(L/3.0))); w=L/m; zs=z0+(z1-z0)*.52; k=int(w/(.30 if fine else .9)); top=z1+.9
    for i in range(m+1):
        for j in range(-k//2,k//2+1):
            x=w*i+w*j/k
            if not -.02<=x<=L+.02: continue
            U=np.linspace(0,1,6 if fine else 3); X=w*i+(x-w*i)*(.16+.84*np.sqrt(np.clip(1-(1-U)**2,0,1))**1.5); Z=z0-2.6+(zs-z0+2.6)*U; P=[put_(W,(a,-.55,b)) for a,b in zip(X,Z)]; [strut(g,p,q,.075,.16,mat,W) for p,q in zip(P[:-1],P[1:])]; bx(g,(x,-.55,(zs+z1-1.4)/2),(.075,.16,z1-1.4-zs),mat,W)
    p=w/k*2
    for x in np.arange(0,L-.01,p):
        for a,b in((x,x+p/2),(x+p/2,x),(x+p/2,x+p),(x+p,x+p/2)): a<=L and b<=L+.02 and beam(g,put_(W,(a,-.55,z1-1.4)),put_(W,(b,-.55,top-.9)),.06,.12,mat); a<=L and b<=L+.02 and beam(g,put_(W,(b,-.55,top-.9)),put_(W,(a,-.55,top)),.06,.12,mat)
    for z in(z0+.1,zs,z1-1.4): bx(g,(L/2,-.3,z),(L,.5,.10),mat,W)
def hexwall(g,fine,W,L,z0,z1,r,mat='oxidesteel'):
    """glass behind a steel screen: slanting rungs between uprights below, level blades above"""
    zm=z0+(z1-z0)*.45; [pane(g,W,0,L,a,b,'bayglass',y=.35,cell=(1.4,b-a)) for a,b in rows_(z0,z1,4)]; p=L/max(2,int(round(L/(.72 if fine else 2.1)))); n=int(round(L/p))
    for i in range(n+1): bx(g,(min(max(p*i,.04),L-.04),-.10,(z0+z1)/2),(.07,.22,z1-z0),mat,W)
    for i in range(n):
        for z in np.arange(z0+.1+.28*(i%2),zm-.5,.78 if fine else 2.3): s=.42 if i%2 else -.42; beam(g,put_(W,(p*i,-.10,z+max(0,-s))),put_(W,(p*(i+1),-.10,z+max(0,s))),.18,.06,mat)
    for z in np.arange(zm,z1,.24 if fine else .9): bx(g,(L/2,-.08,z),(L,.20,.055 if fine else .2),mat,W)
    for z in(z0+.1,zm,(zm+z1)/2,z1-.1): bx(g,(L/2,-.1,z),(L,.30,.26),mat,W)
def banner(g,W,x0,x1,z0,z1,mat,bands,r,y=-.06):
    """printed sheet on a wall: a ground colour and a few shapes"""
    bx(g,((x0+x1)/2,y,(z0+z1)/2),(x1-x0,.04,z1-z0),mat,W)
    for a,b,c,d,m in bands: bx(g,(x0+(x1-x0)*a,y-.025,z0+(z1-z0)*b),((x1-x0)*c,.012,(z1-z0)*d),m,W,r.random())
# ---------------------------------------------------------------- one building on its outline
def building(g,fine,q,z,h,n,fronts,r,wall='wallpale',back=None,top='flat',low=2.95,band=.78,shop_=None,up=None,signs=(),stacks=(),extra=(),hut=True,roof='concrete'):
    """q: outline, z: ground, h: height, n: storeys, fronts: its sides on the street. shop_, up: arguments of ground() and upper()"""
    q=ccw(q); back=back or wall; shop_=shop_ and {**dict(low=low,band=band),**shop_}; t=shop_['low']+shop_['band'] if shop_ else low+band
    for i in range(len(q)):
        a,b=q[i],q[(i+1)%len(q)]; L=float(np.linalg.norm(b-a)); W=wall_(a,b,z)
        if L<.05: continue
        if i not in fronts: plainwall(g,fine,W,L,0,h,n,back,np.random.default_rng(r.integers(1<<30)),'drumgrey'); continue
        k=np.random.default_rng(r.integers(1<<30)); side(g,a,b,z-1.6,z+.02,'ashstone')
        if shop_: ground(g,fine,W,L,r=k,**shop_)
        else: face(g,W,L,0,t,wall,.5)
        if n>1 and up:
            u=up if isinstance(up,(list,tuple)) else [up]; m=sum(e.get('m',1) for e in u) if len(u)>1 else n-1; z_=t
            for e in u: e=dict(e); c=e.pop('m',1); c=c if len(u)>1 else n-1; e.setdefault('wall',wall); d=(h-t)*c/m; upper(g,fine,W,L,z_,z_+d,c,r=k,**e); z_+=d
        bx(g,(L/2,-.03,h-.10),(L+.04,.14,.22),'zincsteel' if wall not in('wallwhite','cleanwhite') else 'postgrey',W)
    if fronts:
        a,b=q[fronts[0]],q[(fronts[0]+1)%len(q)]; W=wall_(a,b,z); L=float(np.linalg.norm(b-a))
        for s in signs: blade(g,fine,W,L*s[0],*s[1:])
        for s in stacks: stack(g,fine,W,L*s[0],*s[1:])
        for e in extra:
            k=e[0]
            if k=='board': label(g,fine,W,L*e[1],*e[2:])
            elif k=='banner': banner(g,W,L*e[1],L*e[2],*e[3:6],e[6],r)
            elif k=='awning': awning(g,fine,W,L*e[1],L*e[2],*e[3:])
            elif k=='box': bx(g,(L*e[1],e[2],e[3]),e[4],e[5],W)
    if top=='flat': clutter(g,fine,q,z+h-.55,back,np.random.default_rng(r.integers(1<<30)),hut,roof)
    elif top=='low': lid(g,q,z+h,roof)
def row(rows=(),seed=1):
    """some neighbouring buildings. rows: arguments of building()"""
    def make(g,fine):
        for i,b in enumerate(rows): building(g,fine,r=np.random.default_rng(seed*97+i),**b)
    F,N=both(make); return F,N,[]
MAKE=dict(insarow=row)
