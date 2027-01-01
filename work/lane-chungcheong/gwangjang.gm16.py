"""Old covered market between an avenue and a stream: streets under curved sheets on green steel, food counters down their middle, a white gate of crossing arches, an arched board over the east end, the striped stone front to the west, and a brick hall around a round court.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import importlib.util, numpy as np, hanok as H, seomun as Q
from scipy.interpolate import PchipInterpolator
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
from sayuwon import A_,ccw,side,lid,body
from seomun import bx,put_,pane,beam,wall_,twin,glyph,front,parapet,gable,E4,UP
Q._V.setdefault('ㅚ',(1,[[(-.78,.24),(-.78,.06)],[(-1.5,.06),(-.06,.06)],[(.55,1),(.55,0)]])); Q._V.setdefault('ㅝ',(1,[[(-1.5,.20),(-.06,.20)],[(-.78,.20),(-.78,-.04)],[(.75,1),(.75,0)],[(.15,.42),(.75,.42)]])); Q._V.setdefault('ㅢ',(1,[[(-1.5,.06),(-.06,.06)],[(.55,1),(.55,0)]]))
Q.LATIN.setdefault('G',[[(.95,.82),(.65,1),(.3,1),(.05,.72),(.05,.28),(.3,0),(.65,0),(.95,.18),(.95,.48),(.58,.48)]]); Q.LATIN.setdefault('J',[[(.8,1),(.8,.22),(.58,0),(.3,0),(.08,.2)]])
for _k,_s in {'0':[[(.5+.40*np.cos(a),.5+.5*np.sin(a)) for a in np.linspace(0,2*np.pi,11)]],'1':[[(.22,.78),(.56,1),(.56,0)]]}.items(): Q.LATIN.setdefault(_k,_s)
GREEN='beamgreen'
def letter(c):
    """strokes of one letter; above a vowel that lies and stands at once the consonant is drawn shorter, so that the two do not run together"""
    P=glyph(c); k=ord(c)-0xAC00
    if k<0 or k%28 or k%588//28 not in(11,14,19): return P
    n=len(Q._C['ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'[k//588]]); return [[(x,.36+(z-.12)*.72) for x,z in s] for s in P[:n]]+P[n:]
def ribbon(P,h):
    """four-cornered pieces of a stroke 2h wide along P, mitred where it bends gently and run past the corner where it bends hard"""
    P=A_([a for i,a in enumerate(P) if i==0 or np.linalg.norm(a-P[i-1])>1e-6]); n=len(P)-1
    if n<1: return []
    d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; k=np.c_[-d[:,1],d[:,0]]; ring=np.linalg.norm(P[0]-P[-1])<1e-6; out=[]
    def end(i,at,e):   # the two corners at the end `at` of piece i; e: -1 start, 1 finish
        o=i+e
        if ring: o%=n
        if 0<=o<n and d[i]@d[o]>.3: m=k[i]+k[o]; m=m/(m@k[i])*h; return at-m,at+m
        q=at+d[i]*e*h; return q-k[i]*h,q+k[i]*h
    for i in range(n): a,b=end(i,P[i],-1); c,f=end(i,P[i+1],1); out.append((a,c,f,b))
    return out
def flat(g,W,text,x,z,e,mat,y=0.,t=.13,pitch=1.08,wide=.92,up=False):
    """letters painted on the plane y of W, their middle at x, z"""
    n=len(text)
    for i,c in enumerate(text):
        if c==' ': continue
        o=(i-(n-1)/2)*e*pitch; cx,cz=(x,z-o) if up else (x+o,z)
        for s in letter(c):
            P=(A_(s)-.5)*[e*wide,e]+[cx,cz]
            for a in ribbon(P,t*e/2): quad(g,put_(W,[(q[0],y,q[1]) for q in a]),mat)
def solid(g,W,text,x,z,e,mat,y=0.,deep=.10,t=.15,pitch=1.10,wide=.94): Q.word(g,W,text,x,z,e,mat,t=t,deep=deep,pitch=pitch,wide=wide,y=y)
def strip(g,P,v,w,mat,down=False,rnd=.5):
    """ribbon w wide along the points P, spread along v"""
    P=A_(P); v=A_(v)*w/2; grid(g,np.stack([P-v,P+v],1),I[mat],smooth=False,rnd=rnd,flip=down)
def disc(g,W,x,y,z,r,t,mat,n=12):
    m=M(); lathe(m,[(0,0),(r,0),(r,t),(0,t)],n,I[mat]); g.merge(m,W@T((x,y+t/2,z),rx=np.pi/2))
SIGNS=(('signred','signwhite'),)*4+(('signyellow','signblack'),)*2+(('signwhite','signnavy'),)*2+(('signgreen','signwhite'),)*2+(('signnavy','signwhite'),('signorange','signwhite'),('signwhite','signred'),('signblack','signyellow'))
FOOD=('빈대떡','꼬마김밥','육회','순대','족발','칼국수','보리밥','비빔밥','만두','떡볶이','잡채','수제비','호박죽','팥죽','모듬전','생선회','매운탕','반찬','건어물','홍삼'); CLOTH=('한복','주단','포목','이불','커튼','수입구제','침구','양장지','원단','자수','모자','가방')
def signs(g,W,L,z,h,fine,r,words=FOOD,unit=3.6,y=-.16):
    """row of name boards that close up along a street, here and there a smaller panel between two of them"""
    n=max(1,int(round(L/unit))); w=L/n
    for i in range(n):
        k=np.random.default_rng(r.integers(1<<30)); m,ink=SIGNS[int(k.integers(len(SIGNS)))]; x=w*(i+.5); dh=k.uniform(-.08,.14); bx(g,(x,y/2,z+dh/2),(w*.985,abs(y),h+dh),m,W,.6)
        if not fine: continue
        t=words[int(k.integers(len(words)))]; e=min(.56*h,.66*w/len(t)/1.1); off=k.uniform(-.08,.08)*w+(w*.06); flat(g,W,t,x+off,z+h*.08,e,ink,y=y-.012,t=.15,pitch=min(1.5,max(1.08,.56*w/len(t)/e)))
        quad(g,put_(W,[(x+off-w*.30,y-.012,z-h*.40),(x+off+w*.30,y-.012,z-h*.40),(x+off+w*.30,y-.012,z-h*.31),(x+off-w*.30,y-.012,z-h*.31)]),ink)
        if k.random()<.6: s=x-w*.5+h*.42; a=np.linspace(0,2*np.pi,9)[:-1]; c_=('boomyellow','ringorange','cleanwhite','honeypanel')[int(k.integers(4))]; g.add(put_(W,np.c_[s+h*.30*np.cos(a),np.full(8,y-.014),z+h*.30*np.sin(a)]),[list(range(8))],None,I[c_ if c_!=m else 'maroon'],.5)
FLAGS=(('cleanwhite','postred'),('postred','cleanwhite'),('navy','postred'),('tilegreen','yellow'),('navy','cleanwhite'),('yellow','postred'),('tilegreen','cleanwhite'),('skypaint','cleanwhite'),('postred','yellow'),('cleanwhite','blue'))
HEAPS=('friedgold','sauceglow','laverblack','kraftboard','herbgreen','packcream','bloodsausage','packyellow','ricewhite'); DRINK=('packgreen','packyellow','ricewhite','packred','packblue','gatebrown')
# ---------------------------------------------------------------- goods, lamps and dishes
def turned(m,prof,n,mats,c=(0,0,0),sx=1.,sy=1.,rnd=.5,T_=None):
    """round thing with a smooth side. prof: (reach, height) from the foot to the top, a point given twice makes a sharp edge. mats: one paint, or one for each step of the profile"""
    a=np.arange(n)/n*2*np.pi; V=np.concatenate([np.c_[r*sx*np.cos(a),r*sy*np.sin(a),np.full(n,float(z))] for r,z in prof])+A_(c); F=[]; MT=[]
    for i,((r0,z0),(r1,z1)) in enumerate(zip(prof[:-1],prof[1:])):
        if abs(r0-r1)+abs(z0-z1)<1e-6: continue
        for j in range(n): k=(j+1)%n; F.append([i*n,(i+1)*n+k,(i+1)*n+j] if r0<1e-5 else [i*n+j,i*n+k,(i+1)*n] if r1<1e-5 else [i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j]); MT.append(I[mats if isinstance(mats,str) else mats[i]])
    m.add(V if T_ is None else put_(T_,V),F,None,MT,rnd,True)
def along(p,q):
    """axes with z from p to q"""
    p,q=A_(p),A_(q); w=(q-p)/np.linalg.norm(q-p); u=np.cross(UP if abs(w[2])<.9 else A_([1.,0,0]),w); u/=np.linalg.norm(u); return frame(p,u,np.cross(w,u),w)
def stick(m,p,q,r,mat,n=8,rnd=.5): L=float(np.linalg.norm(A_(q)-A_(p))); turned(m,[(0,-.5*r),(.72*r,-.3*r),(r,.12*r),(r,L-.12*r),(.72*r,L+.3*r),(0,L+.5*r)],n,mat,rnd=rnd,T_=along(p,q))
def coil(m,c,R,r,mat,n=16,k=7):
    a,b=np.linspace(0,2*np.pi,n+1),np.linspace(0,2*np.pi,k+1); P=np.stack([np.stack([c[0]+(R+r*np.cos(v))*np.cos(a),c[1]+(R+r*np.cos(v))*np.sin(a),c[2]+r*np.sin(v)+0*a],1) for v in b],1); grid(m,P,I[mat],smooth=True,rnd=.5,flip=False)
def dome(m,c,a,b,h,mat,k,n=14,rings=4,rough=.12):
    """goods heaped up loosely"""
    t=np.linspace(0,2*np.pi,n+1); V=[]
    for i in range(rings): f=i/rings*np.pi/2; e=1+rough*(k.random(n)-.5)*2; e=np.r_[e,e[0]]; V.append(np.c_[c[0]+a*np.cos(f)*e*np.cos(t),c[1]+b*np.cos(f)*e*np.sin(t),c[2]+h*np.sin(f)*(1+(e-1)*.8*(i>0))])
    V.append(np.c_[np.full(n+1,c[0]),np.full(n+1,c[1]),np.full(n+1,c[2]+h)]); grid(m,np.stack(V,1),I[mat],smooth=True,rnd=float(k.random()))
def dish(m,x,y,z,w,d,h,mat,floor=None):
    """open tray with a rim"""
    Q=[(.47*w,.46*d,0),(.5*w,.5*d,h),(.475*w,.472*d,h),(.45*w,.44*d,.3*h)]; V=A_([(x+a*u,y+b*v,z+e) for a,b,e in Q for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]); F=[[i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j] for i in range(3) for j in range(4)]; m.add(V,F,None,I[mat],.5); m.add(V[12:],[[0,1,2,3]],None,I[floor or mat],.5)
def basin(m,x,y,z,r,h,mat,n=20): turned(m,[(.74*r,0),(.93*r,.72*h),(r,h),(1.04*r,1.02*h),(1.02*r,1.08*h),(.95*r,1.02*h),(.86*r,.60*h),(0,.56*h)],n,mat,c=(x,y,z))
def cake(m,x,y,z,r,t,mat,n=16): turned(m,[(.90*r,-.12*t),(r,.45*t),(.92*r,t),(0,1.08*t)],n,mat,c=(x,y,z))
def rolled(m,x,y,z,L,r,core,n=12): turned(m,[(0,0),(.40*r,0),(.40*r,0),(.86*r,0),(.86*r,0),(r,.02),(r,.02),(r,L),(r,L),(0,L)],n,[core,core,'ricewhite','ricewhite','laverblack','laverblack','laverblack','laverblack','laverblack'],T_=T((x,y,z),rx=-np.pi/2))
CORE=('sauceglow','packyellow','herbgreen')
def rollpile(m,x,y,z,L,r,rows,k):
    for lv,n in enumerate(rows): [rolled(m,x+(j-(n-1)/2)*2.0*r,y+k.uniform(-.006,.006),z+r+1.74*r*lv,L,r,CORE[(j+lv)%3]) for j in range(n)]
def redpan(m,x,y,z,w,d,k,n=16):
    dish(m,x,y,z,w,d,.065,'stallsteel','packred'); a,b=w*.44,d*.43; quad(m,[(x-a,y-b,z+.046),(x+a,y-b,z+.046),(x+a,y+b,z+.046),(x-a,y+b,z+.046)],'sauceglow',rnd=.3)
    for _ in range(n): u,v,t=x+k.uniform(-.78,.78)*a,y+k.uniform(-.78,.78)*b,k.uniform(0,3.14); e=A_([np.cos(t),np.sin(t),0])*.036; stick(m,A_([u,v,z+.050])-e,A_([u,v,z+.054])+e,.0135,'ricecake' if k.random()<.72 else 'packcream',7)
def tuns(m,x,y,z,w,d,mats,k):
    """tubs of side dishes, two by two"""
    for i,c in enumerate(mats): u,v=x+(i%2-.5)*w/2,y+(i//2-.5)*d/2; dish(m,u,v,z,w*.47,d*.47,.06,'stallsteel' if i%3 else 'packcream'); dome(m,(u,v,z+.035),w*.205,d*.20,.055+.03*k.random(),c,k,12,3,.22)
WARE=('jeon','gimbap','tteok','sundae','banchan','salad','basins','packs')
def ware(v):
    """what lies on .46 by .50 m of a counter; the lane is towards -y"""
    m=M(); k=np.random.default_rng(WARE.index(v)+40)
    if v=='jeon':
        dish(m,0,.11,0,.44,.25,.04,'stallsteel'); [cake(m,x+k.uniform(-.008,.008),.11+k.uniform(-.008,.008),.014+.021*j,.092,.021,'friedgold' if (j+i)%3 else 'friedbrown',14) for i,(x,n) in enumerate(((-.108,7),(.108,5))) for j in range(n)]
        dish(m,0,-.13,0,.44,.22,.035,'stallsteel')
        for i in range(11): t=k.uniform(-.5,.5); e=A_([np.sin(t),np.cos(t),0])*.05; c=A_([-.16+.032*i,-.13+k.uniform(-.02,.02),.030+.026*(i%2)]); stick(m,c-e,c+e,.019,'friedgold' if i%4 else 'kraftboard',7)
    elif v=='gimbap': dish(m,0,0,0,.45,.46,.025,'stallsteel'); rollpile(m,0,-.20,.010,.38,.033,(6,5,4),k)
    elif v=='tteok': redpan(m,0,0,0,.45,.46,k,20)
    elif v=='sundae':
        dish(m,0,.05,0,.45,.36,.035,'stallsteel'); [coil(m,(x,.06,z),R,.023,'bloodsausage') for x,R,z in((-.11,.088,.034),(-.11,.042,.034),(-.11,.066,.074),(.12,.076,.034),(.12,.032,.034))]
        for i in range(9): turned(m,[(0,0),(.023,0),(.023,0),(.023,.016),(.023,.016),(0,.016)],10,['liverbrown','liverbrown','bloodsausage','bloodsausage','liverbrown'],T_=T((-.17+.042*i,-.17,.030),rx=.9))
        dish(m,0,-.18,0,.45,.10,.022,'packcream')
    elif v=='banchan': tuns(m,0,0,0,.45,.48,('sauceglow','herbgreen','packyellow','bloodsausage'),k)
    elif v=='salad': tuns(m,0,0,0,.45,.48,('ricewhite','sauceglow','friedgold','herbgreen'),k)
    elif v=='basins': [(basin(m,x,y,0,.105,.085,c,16),dome(m,(x,y,.05),.088,.088,.062,g_,k,12,3,.07)) for x,y,c,g_ in((-.11,-.12,'packred','kraftboard'),(.11,-.12,'stallsteel','friedgold'),(-.11,.12,'stallsteel','liverbrown'),(.11,.12,'packred','packcream'))]
    else:
        for y,z in((-.13,0.),(.12,.05)):
            dish(m,0,y,z,.45,.23,.075,'kraftboard')
            for i in range(6): c=('packred','packcream','packblue','packyellow','packgreen','ricewhite')[int(k.integers(6))]; bx(m,(-.175+.070*i,y,z+.085),(.060,.17,.10),c,T(rx=0.)@T((0,0,0),rx=.0),k.random())
    return m
def bag(m,x,w,h,mat,d=.055,top='packcream',k=.5):
    """packet: full below, pinched flat along the top"""
    n=10; a=np.arange(n)/n*2*np.pi+np.pi/n; ux,uy=np.sign(np.cos(a))*np.abs(np.cos(a))**.55,np.sign(np.sin(a))*np.abs(np.sin(a))**.8; L=((.82,.8,0),(.98,1.,.18*h),(1.,.9,.55*h),(.95,.34,.86*h),(1.,.06,h)); V=np.concatenate([np.c_[x+w/2*e*ux,d*f*uy,np.full(n,z)] for e,f,z in L]); m.add(V,[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(L)-1) for j in range(n)],None,[I[top if i==2 else mat] for i in range(len(L)-1) for j in range(n)],k,True)
def bottle(m,x,h,r,mat,cap='ricewhite',n=9,y=0.): turned(m,[(.9*r,0),(r,.03*h),(r,.62*h),(.34*r,.84*h),(.34*r,.90*h),(.46*r,.90*h),(.46*r,h),(0,h)],n,[mat,mat,mat,mat,cap,cap,cap],c=(x,y,0))
def tin(m,x,h,r,mat,lid_='zincsteel',n=10): turned(m,[(r,0),(r,.86*h),(1.05*r,.86*h),(1.05*r,h),(1.05*r,h),(0,h)],n,[mat,lid_,lid_,lid_,lid_],c=(x,0,0))
PACK=('packred','packcream','packblue','packyellow','packgreen','ricewhite','kraftboard','packcream')
def shelfrow(v):
    """a metre of a shelf: packets, bottles, tins and boxes, a few of a kind side by side"""
    m=M(); k=np.random.default_rng(v+70); x=-.49; c=lambda:PACK[int(k.integers(len(PACK)))]
    while x<.40:
        t=int(k.integers(4)) if v<5 else 1+int(k.random()<.25); n=int(k.integers(2,5)); col,cap=c(),c()
        for i in range(n):
            if t==0: w=.135; x+w<.5 and bag(m,x+w/2,w*.95,.20,col,.055,cap,k.random())
            elif t==1: w=.072; x+w<.5 and bottle(m,x+w/2,.235,.031,('packgreen','gatebrown','packyellow','packgreen','packred')[(v+n)%5],cap)
            elif t==2: w=.088; x+w<.5 and tin(m,x+w/2,.15,.039,col)
            else: w=.110; x+w<.5 and (bx(m,(x+w/2,0,.10),(w*.94,.11,.20),col),quad(m,[(x+w*.12,-.0565,.07),(x+w*.88,-.0565,.07),(x+w*.88,-.0565,.14),(x+w*.12,-.0565,.14)],'ricewhite' if col!='ricewhite' else 'packred'))
            x+=w
        x+=.012
    return m
def lamp(m,c,n=16,cord=.5):
    """bulb of a market stall: a milky globe on a white neck in a black socket"""
    turned(m,[(0,-.102),(.046,-.094),(.080,-.066),(.096,-.022),(.094,.018),(.082,.040),(.082,.040),(.058,.078),(.038,.125),(.038,.125),(.031,.13),(.029,.19),(.008,.205)],n,['hotbulb']*6+['signwhite']*3+['blackmetal']*3,c=c); rod(m,(c[0],c[1],c[2]+.2),(c[0],c[1],c[2]+.2+cord),.007,'blackmetal',3)
def lampkind():
    m=M(); lamp(m,(0,0,0),cord=.42); return m
class Shop:
    """things that stand in a street many times over: each is built once and set down where it is wanted"""
    def __init__(s,S): s.S=S; s.at={}
    def put(s,name,W): s.at.setdefault(name,[]).append(W)
    def done(s):
        for n,v in s.at.items(): s.S.lib[n]=('m',lampkind() if n=='lamp' else shelfrow(int(n[2:])) if n[:2]=='sh' else ware(n[2:])); s.S.put(n,v)
def knoll(g,W,x,y,z,a,b,h,mat,k):
    """goods piled up in a tray: a low mound with a broken top"""
    n=6; T_=np.linspace(0,2*np.pi,n+1)[:-1]+k.uniform(0,1); V=np.r_[[(x+a*np.cos(s),y+b*np.sin(s),z) for s in T_],[(x+a*.55*np.cos(s),y+b*.55*np.sin(s),z+h*k.uniform(.7,1)) for s in T_],[(x,y,z+h)]]; g.add(put_(W,V),[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i,n+(i+1)%n,2*n] for i in range(n)],None,I[mat],k.random())
def menu(g,W,x,z,w,h,mat,ink,k,y=-.30):
    """price board: a few lines too small to read"""
    bx(g,(x,y,z),(w,.03,h),mat,W); n=max(2,int(h/.13))
    for i in range(n): u=w*k.uniform(.45,.8); zz=z+h/2-h*(i+.6)/(n+.2); quad(g,put_(W,[(x-w*.42,y-.018,zz-.022),(x-w*.42+u,y-.018,zz-.022),(x-w*.42+u,y-.018,zz+.022),(x-w*.42,y-.018,zz+.022)]),ink)
def stallfront(g,W,L,low,fine,r,cloth=False,unit=3.5,K=None):
    """shops of a food street seen from the lane: lit inside, a counter heaped with what they sell, drinks behind glass, dried goods in crates, price boards over it all. cloth: bolts and folded bedding instead. K: takes the things that are repeated, see Shop"""
    n=max(1,int(round(L/unit))); w=L/n; pane(g,W,0,L,0,low,'litwall',y=.012)
    for i in range(n+1): bx(g,(min(max(w*i,.10),L-.10),-.05,low/2),(.16,.20,low),'agedpanel',W)
    for i in range(n):
        x=w*(i+.5); k=np.random.default_rng(r.integers(1<<30)); q=k.random(); h=w-.5; c=lambda s:s[int(k.integers(len(s)))]
        if q<.09: [bx(g,(x,-.02,low*.9*(j+.5)/(8 if fine else 1)),(h+.2,.05,low*.9/(8 if fine else 1)*.93),'sheetgrey',W) for j in range(8 if fine else 1)]; continue
        if cloth:
            for j,z in enumerate((.55,1.12,1.69)):
                bx(g,(x,-.12,z-.03),(h,.34,.03),'agedpanel',W); m=int(h/.30) if fine else 3; s=c(Q.STOCK)
                for e in range(m): u=x-h/2+h*(e+.5)/m; hh=k.uniform(.32,.46); [bx(g,(u,-.14-.02*(f%2),z+hh*(f+.5)/3),(h/m*.93,.28,hh/3*.92),s[int(k.integers(7))],W,k.random()) for f in range(3 if fine else 1)]
            m=int(h/.16) if fine else 3; s=c(Q.STOCK); [lathe(g,[(.066,0),(.066,.98)],6,I[s[int(k.integers(7))]],c=put_(W,(x-h/2+h*(e+.5)/m,-.42-.05*(e%2),.02)),smooth=True,rnd=k.random()) for e in range(m)] if fine else bx(g,(x,-.42,.5),(h,.14,.96),s[2],W); continue
        base=c(('stallsteel','stallsteel','agedpanel','kraftboard','packcream')); d=.62
        if q<.52:   # counter with trays
            bx(g,(x,-.42,.42),(h,d,.84),base,W); bx(g,(x,-.44,.86),(h+.04,d+.10,.05),'stallsteel',W); m=int(h/.46) if fine else 2
            menu_=[c(WARE[:6]) for _ in range(3)]
            for e in range(m):
                u=x-h/2+h*(e+.5)/m
                if fine: K.put('w_'+menu_[e*3//m],W@T((u,-.44,.888))); continue
                for v in(-.42,): bx(g,(u,v,.90),(h/m*.90,.27 if fine else .5,.05),'zincsteel',W); knoll(g,W,u,v,.92,h/m*.40,.12 if fine else .22,k.uniform(.08,.17),c(HEAPS),k)
        elif q<.72:   # drinks behind glass beside a stack of boxes
            m=2; bw=h*.62/m
            for e in range(m):
                u=x-h/2+bw*(e+.5); bx(g,(u,-.24,.98),(bw*.96,.44,1.96),'cleanwhite',W); pane(g,W,u-bw*.40,u+bw*.40,.28,1.70,'litwall',y=-.47); bx(g,(u,-.48,1.84),(bw*.9,.02,.20),c(('signred','signnavy','signgreen')),W)
                for z in((.32,.68,1.04,1.38) if fine else (.6,1.2)):
                    if fine: bx(g,(u,-.475,z-.01),(bw*.80,.07,.015),'zincsteel',W); K.put(f'sh{int(k.integers(5,8))}',W@T((u,-.505,z),s=(bw*.80,.62,1.))); continue
                    col=c(DRINK); [bx(g,(u+bw*.76*((f+.5)/2-.5),-.485,z+.13),(bw*.76/2*.72,.03,.4),col,W,k.random()) for f in range(2)]
            for e in range(5 if fine else 1):
                u=x+h*.33+k.uniform(-.04,.04); z=.16+.31*e if fine else .7; o=c(('ricewhite','kraftboard','kraftboard','packcream')); bx(g,(u,-.34,z),(h*.30,.46,.30 if fine else 1.4),o,W,k.random())
                if fine: pane(g,W,u-h*.15,u+h*.15,z+.118,z+.146,'agedpanel',y=-.574); pane(g,W,u-h*.10,u+h*.02,z-.07,z+.06,c(('packred','packgreen','packblue')),y=-.574); [pane(g,W,u+h*.045,u+h*.12,z+v,z+v+.022,'laverblack',y=-.574) for v in(.03,-.01,-.05)]
        else:   # crates in two steps
            for lv,(y,z) in enumerate(((-.24,.78),(-.62,.40))):
                bx(g,(x,y,z/2),(h,.38,z),'honeypine',W); m=int(h/.40) if fine else 2
                for e in range(m): u=x-h/2+h*(e+.5)/m; bx(g,(u,y,z+.05),(h/m*.92,.35,.10),c(('packblue','packred','ricewhite','kraftboard')),W) if not fine else K.put('w_'+c(('basins','packs','packs','salad')),W@T((u,y,z+.004),s=(h/m/.47,.76,1.))); fine or knoll(g,W,u,y,z+.09,h/m*.40,.15,k.uniform(.08,.16),c(HEAPS),k)
        if not fine: continue
        for z in(1.42,1.80,2.16):   # shelf behind
            bx(g,(x,-.10,z-.02),(h,.20,.03),'agedpanel',W)
            if q<.52 or q>=.72: m=max(1,int(round(h/1.1))); [K.put(f'sh{int(k.integers(5))}',W@T((x-h/2+h*(e+.5)/m,-.115,z),s=(h/m*.98,1.,1.))) for e in range(m) if k.random()<.93]
        u=x-h/2
        while u<x+h/2-.35:
            b_=k.uniform(.36,.8); b_=min(b_,x+h/2-u); m_,ink=(('signwhite','signblack'),('signyellow','signred'),('signwhite','signred'),('signred','signwhite'))[int(k.integers(4))]; k.random()<.78 and menu(g,W,u+b_/2,low-.38-k.uniform(0,.08),b_*.94,k.uniform(.34,.52),m_,ink,k); u+=b_
# ---------------------------------------------------------------- the streets
def street(g,K,fine,a,b,w=8.,h=6.3,rise=2.2,bay=6.,out=(2.4,1.5),gaps=((),()),dark=(),seed=1,words=(FOOD,FOOD),flags=1.7,low=3.05,ends=(True,True)):
    """one length of roofed street from a to b (x, y). gaps: open lengths (metres from a) on the left and on the right, where lanes come in. dark: bays roofed in old grey sheets. out: how far the shops reach behind their front, left and right"""
    a,b=A_([*a[:2],0.]),A_([*b[:2],0.]); L=float(np.linalg.norm(b-a)); u=(b-a)/L; n=A_([-u[1],u[0],0.]); N=max(1,int(round(L/bay))); bl=L/N; r=np.random.default_rng(seed); nc=10 if fine else 6; F=np.linspace(0,np.pi,nc+1); arc=lambda s,dz=0.,q=1.:a+u*s+n*(-(w/2+.12)*q*np.cos(F))[:,None]+UP*(h+rise*np.sin(F)**.88+dz)[:,None]
    for i in range(N):
        s0,s1=bl*i,bl*(i+1); od=i in dark; P=np.stack([arc(s0,.10 if od else 0.),arc(s1,.10 if od else 0.)]); grid(g,P,I['sheetgrey' if od else 'agedroof'],smooth=True,rnd=.3 if od else .55+.25*((i*7)%3-1)); grid(g,np.stack([arc(s0,-.05),arc(s1,-.05)]),I['marketroof'],smooth=True,rnd=.35 if od else .55,flip=True)
        if fine:
            m=5
            for j in range(m): s=s0+bl*(j+.5)/m; strip(g,arc(s,-.10),u,.055,'postgrey',True); strip(g,arc(s,.13 if od else .03),u,.09,'sheetgrey' if od else 'slabjoint')
            [twin(g,A_([p-UP*.085+UP*0,q-UP*.085,q-UP*.13,p-UP*.13]),'postgrey') for p,q in zip(arc(s0)[1:-1:1],arc(s1)[1:-1:1])]
    for i in range(N+1):
        s=min(max(bl*i,.12),L-.12); c=a+u*s; beam(g,c-n*w/2+UP*(h-.05),c+n*w/2+UP*(h-.05),.13,.22,GREEN)
        if fine:
            [rod(g,c+n*e*w/2+UP*(h-1.0),c+n*e*(w/2-1.25)+UP*(h-.10),.055,GREEN,4) for e in(-1,1)]; q=arc(s,-.16,.985); [rod(g,p,v,.07,GREEN,4) for p,v in zip(q[:-1],q[1:])]
            for e in(-1,1): f=c+n*e*w*.24+UP*(h-.24)+u*.0; beam(g,f-n*.75,f+n*.75,.16,.10,'honeypanel'); beam(g,f-n*.66-UP*.065,f+n*.66-UP*.065,.07,.03,'tubelight')
        else: q=arc(s,-.08); [rod(g,p,v,.10,GREEN,3) for p,v in zip(q[:-1],q[1:])]
    for e in(1,-1):
        o=n*e*w/2; rod(g,a+o+UP*h,b+o+UP*h,.15,GREEN,8 if fine else 4); m=max(1,int(round(L/(bay*2)))); [rod(g,a+u*min(max(L*i/m,.25),L-.25)+n*e*(w/2-.10)+UP*-.1,a+u*min(max(L*i/m,.25),L-.25)+n*e*(w/2-.10)+UP*h,.13,'postgrey',8 if fine else 4) for i in range(m+1)]
        G=sorted(gaps[0 if e>0 else 1]); S=[0.]; [S.extend(k) for k in G]; S.append(L); D=out[0 if e>0 else 1]; wd=words[0 if e>0 else 1]
        for s0,s1 in zip(S[::2],S[1::2]):
            if s1-s0<2.: continue
            p,q=a+u*s0+o*1.03,a+u*s1+o*1.03; p,q=(p,q) if e>0 else (q,p); W=wall_(p,q); l=s1-s0; stallfront(g,W,l,low,fine,np.random.default_rng(r.integers(1<<30)),wd is CLOTH,K=K); signs(g,W,l,low+.58,1.12,fine,np.random.default_rng(r.integers(1<<30)),wd)
            z0,z1=low+1.15,h-.62; pane(g,W,0,l,z0,z1,'litpanel',y=-.03,rnd=.3); [quad(g,put_(W,[(.15,-.045,z),(l-.15,-.045,z),(l-.15,-.045,z+.11),(.15,-.045,z+.11)]),'louvre',rnd=.4) for z in np.linspace(z0+.38,z1-.34,4 if fine else 2)]
            quad(g,put_(W,[(0,-.05,z1),(l,-.05,z1),(l,D,z1+.10),(0,D,z1+.10)]),'sheetgrey'); [endwall(g,p_,q_,D,low,z1,fine,wd,r) for p_,q_ in((put_(W,[(0,D,0)])[0],put_(W,[(0,0,0)])[0]),(put_(W,[(l,0,0)])[0],put_(W,[(l,D,0)])[0]))]
            if not fine: continue
            [bx(g,(x,-.06,(z0+z1)/2),(.07,.05,z1-z0),'sheetgrey',W) for x in np.arange(1.2,l-.4,2.4)]
            [K.put('lamp',W@T((x,-.55,low-.50-.12*(int(x*7)%3)))) for x in np.arange(1.1,l-.6,1.55)]; bx(g,(l/2,-.55,low+.04),(l-.4,.03,.03),'postgrey',W)
            [bx(g,(x,.42,low-.16),(2.2,.06,.05),'tubelight',W) for x in np.arange(1.7,l-1.,3.4)]
            k=np.random.default_rng(seed*7+int(e)+int(s0))
            for x in np.arange(2.2,l-.8,3.6):
                if k.random()<.28: continue
                m_,ink=SIGNS[int(k.integers(len(SIGNS)))]; two=[v for v in wd if len(v)==2]; t=two[int(k.integers(len(two)))]; zc=low+1.72+k.uniform(-.1,.2); V=W@T((x+k.uniform(-.5,.5),-.62,zc),rz=np.pi/2); disc(g,V,0,0,0,.42,.10,m_,12); beam(g,put_(V,[(0,0,.2)])[0],put_(V,[(-.0,0,.2)])[0]+put_(W,[(0,.6,0)])[0]-put_(W,[(0,0,0)])[0],.03,.03,'blackmetal')
                for q_ in(0,np.pi): flat(g,V@T(rz=q_),t,0,0,.34,ink,y=-.062,t=.15,pitch=1.02)
    if fine and flags:   # strings of small flags from eave to eave
        k=np.random.default_rng(seed+50); m=int(w/.56)
        for s in np.arange(.9,L-.5,flags):
            X=np.linspace(-w/2+.3,w/2-.3,m+1); sag=k.uniform(.35,.6); zz=lambda x:h-.62-sag*(1-(2*x/w)**2); pts=[a+u*(s+.25*np.sin(x))+n*x+UP*zz(x) for x in X]; [rod(g,p,q,.007,'cleanwhite',3) for p,q in zip(pts[:-1:2],pts[2::2])]
            for j,x in enumerate(X[:-1]):
                c=(pts[j]+pts[j+1])/2; t,d_=FLAGS[int(k.integers(len(FLAGS)))]; v=n*.19; sw=u*k.uniform(-.10,.10); twin(g,[c-v-UP*.15+sw/2,c+v-UP*.15+sw/2,c+v,c-v],t); twin(g,[c-v-UP*.29+sw,c+v-UP*.29+sw,c+v-UP*.15+sw/2,c-v-UP*.15+sw/2],d_)
def endwall(g,a,b,D,low,top,fine,words,r):
    """end of a row of shops where a lane comes in: brick, the name board carried round the corner, the grey panel over it"""
    W=wall_(a,b); pane(g,W,0,D,-.1,low+.05,'brickred'); pane(g,W,0,D,low+1.1,top,'agedpanel'); signs(g,W,D,low+.58,1.12,fine,np.random.default_rng(r.integers(1<<30)),[w for w in words if len(w)<4],D,-.10)
def greenarcade(ways):
    """roofed streets of the market, see street"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); K=Shop(S); [street(S.g('b'),K,fine,**w) for w in ways]; K.done(); out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- food counters
def heap(m,x,y,z,mat,r,h,n=9): lathe(m,[(r,0),(r*.86,h*.5),(r*.45,h*.9),(0,h)],n,I[mat],c=(x,y,z),cap=False)
def pan(m,x,y,z,r,mat,fine,h=.10,metal='stallsteel'):
    n=22 if fine else 6; turned(m,[(r*.80,0),(r*.97,h*.8),(r,h),(r*.965,h*1.03),(r*.93,h*.74)],n,metal,c=(x,y,z))
    if fine: dome(m,(x,y,z+h*.66),r*.91,r*.91,h*.42,mat,np.random.default_rng(int(abs(x)*97)+int(r*1000)),18,4,.10)
    else: turned(m,[(r*.95,h*.72),(0,h*.80)],n,mat,c=(x,y,z))
def pot(m,x,y,z,r,h,fine,lidded=True):
    n=22 if fine else 6; turned(m,[(r*.94,0),(r,.03*h),(r,.94*h),(r*1.035,.97*h),(r*1.035,h),(r*.965,h)],n,'stallsteel',c=(x,y,z))
    if lidded: turned(m,[(r*1.04,h),(r*.96,h*1.05),(r*.50,h*1.13),(.035,h*1.16),(.035,h*1.16),(.030,h*1.21),(.040,h*1.25),(0,h*1.27)],n,'stallsteel',c=(x,y,z))
    else: turned(m,[(r*.965,h),(r*.95,h*.84),(r*.95,h*.84),(0,h*.85)],n,['stallsteel','stallsteel','soupcream'],c=(x,y,z))
    if fine: [stick(m,(x+e*r*1.0,y-.05,z+h*.80),(x+e*r*1.0,y+.05,z+h*.80),.014,'blackmetal',6) for e in(-1,1)]
def bowl(m,x,y,z,r,fine,fill='soupcream',n=18): turned(m,[(.42*r,0),(.46*r,.06*r),(.80*r,.36*r),(r,.74*r),(.95*r,.74*r),(.90*r,.58*r),(0,.58*r)],n if fine else 5,['ricewhite']*5+[fill],c=(x,y,z))
def counter(v,fine):
    """2.7 m of an island of food counters: the cook stands in the middle, steel counters and wooden benches run along both sides, a sheet of clear plastic and bulbs hang above. v says what is cooked"""
    m=M(); r=np.random.default_rng(v*17+3); L=2.7; kinds=('jeon','gimbap','sundae','noodle','bibim','raw')
    for s in(-1,1):
        bx(m,(0,s*.98,.42),(L*.985,.56,.84),'zincsteel'); bx(m,(0,s*1.06,.865),(L*.985,.78,.05),'stallsteel'); bx(m,(0,s*1.64,.45),(L*.96,.30,.05),'honeypanel'); bx(m,(0,s*1.66,.21),(L*.94,.20,.42),'stallsteel')
        k=kinds[(v+(3 if s>0 else 0))%6]; z=.89; X=np.linspace(-1.05,1.05,5)
        if k=='jeon':
            bx(m,(-.62,s*.98,z+.03),(1.15,.62,.07),'blackmetal'); [cake(m,-.98+.36*(i%3),s*(.84+.28*(i//3)),z+.066,.15,.026,'friedgold' if i%3 else 'friedbrown',20 if fine else 5) for i in range(6 if fine else 2)]
            for i,(x,n) in enumerate(((.25,7),(.62,5),(1.0,8))): [cake(m,x+r.uniform(-.02,.02),s*.95+r.uniform(-.02,.02),z+.036*j,.16,.036,'friedbrown' if (i+j)%3==0 else 'friedgold',18) for j in range(n)] if fine else heap(m,x,s*.95,z,'friedgold',.16,.28,5)
        elif k=='gimbap':
            if fine: [rollpile(m,x,s*.95-.15,z,.30,.030,(5,4,3),r) for x in(-1.0,-.66,-.32)]; redpan(m,.45,s*.98,z,.60,.46,r,26); pan(m,1.04,s*.98,z,.22,'friedgold',fine)
            else: [rod(m,(x-.14,s*.95+(j-.5)*.055,z+.03),(x+.14,s*.95+(j-.5)*.055,z+.03),.027,'laverblack',6) for x in(-1.0,-.62,-.24) for j in range(2)]; pan(m,.42,s*.98,z,.29,'sauceglow',fine); pan(m,.98,s*.98,z,.22,'friedgold',fine)
        elif k=='sundae':
            if fine: dish(m,-.66,s*.97,z,.95,.52,.05,'stallsteel'); [coil(m,(x,s*.97,z+zz),R,.036,'bloodsausage',20,8) for x in(-.90,-.46) for R,zz in((.165,.05),(.088,.05),(.126,.112),(.052,.112))]
            else: [rod(m,(-.95+.3*i,s*.95-.17,z+.05),(-.92+.3*i,s*.95+.17,z+.06),.042,'bloodsausage',4) for i in range(3)]
            pan(m,.10,s*.98,z,.20,'liverbrown',fine); pan(m,.58,s*.98,z,.22,'sauceglow',fine); pot(m,1.02,s*.98,z,.20,.26,fine,False)
        elif k=='noodle': pot(m,-.85,s*.95,z,.26,.34,fine); pot(m,-.25,s*.95,z,.24,.30,fine,False); pan(m,.24,s*.98,z,.18,'ricewhite',fine,.07); pan(m,.62,s*.98,z,.17,'packcream',fine,.07); [bowl(m,1.0,s*.95,z+.042*j,.12,fine) for j in range(6 if fine else 1)]
        elif k=='bibim': [pan(m,x,s*(.85+.27*(i%2)),z,.17,c,fine,.08) for i,(x,c) in enumerate(zip(np.linspace(-1.1,1.1,9),('herbgreen','ricewhite','friedgold','liverbrown','herbgreen','sauceglow','packyellow','herbgreen','ricewhite')))]
        else: bx(m,(-.3,s*.98,z+.05),(1.7,.52,.10),'ricewhite'); [dome(m,(x,s*.98,z+.10),.15,.15,.085,c,r,16,4,.14) if fine else heap(m,x,s*.98,z+.10,c,.14,.09) for x,c in((-.95,'packred'),(-.6,'packcream'),(-.2,'ricewhite'),(.2,'liverbrown'))]; pan(m,.9,s*.98,z,.20,'herbgreen',fine)
        if fine: [bowl(m,x+r.uniform(-.1,.1),s*1.36,.89,.085,fine,f_,16) for x,f_ in((-.9,'soupcream'),(-.1,'sauceglow'),(.7,'soupcream'))]; [bottle(m,x,.20,.030,c,'packred',10,s*1.38) for x,c in((-.45,'packred'),(-.36,'gatebrown'),(.3,'ricewhite'))]
    pot(m,-.7,0,.55,.24,.42,fine); bx(m,(-.7,0,.28),(.55,.5,.52),'stallsteel'); bx(m,(.55,.1,.30),(.6,.45,.60),('packred','ricewhite','packblue')[v%3]); bx(m,(.55,.1,.62),(.64,.48,.06),'ricewhite')
    for x in(-L/2+.05,L/2-.05):
        for y in(-1.18,1.18): rod(m,(x,y,0),(x,y,2.42),.024,'stallsteel',5 if fine else 3)
        rod(m,(x,-1.35,2.42),(x,1.35,2.42),.020,'stallsteel',4 if fine else 3)
    [rod(m,(-L/2,y,2.42),(L/2,y,2.42),.018,'stallsteel',4 if fine else 3) for y in(-1.18,0,1.18)]
    if v%4!=3: nx,ny=(5,5) if fine else (2,3); X=np.linspace(-L/2,L/2,nx); Y=np.linspace(-1.55,1.55,ny); P=A_([[(x,y,2.46+.10*np.cos(y*1.0)+(.045*np.sin(x*3.1+y*2+v) if fine else 0)) for y in Y] for x in X]); mt='clothsheet'; grid(m,P,I[mt],smooth=True,rnd=.5); grid(m,P-[0,0,.02],I[mt],smooth=True,rnd=.5,flip=True)
    else: bx(m,(0,.35,2.47),(L*.9,1.3,.05),'litpanel')
    for x in((-.9,0,.9) if fine else (0,)):
        for s in(-1,1): zb=1.92+.06*((int(x*10)+v)%3); lamp(m,(x,s*1.02,zb),16,2.24-zb) if fine else turned(m,[(0,-.11),(.095,0),(.035,.13)],5,'hotbulb',c=(x,s*1.02,zb))
    if fine:
        for s,t in((-1,FOOD[(v*3)%16]),(1,FOOD[(v*3+5)%16])): W=T((.1,s*1.24,2.20),rz=0 if s<0 else np.pi); mt,ink=(('signgreen','signwhite'),('signwhite','signred'),('signwhite','signblack'))[(v+(s>0))%3]; bx(m,(0,0,0),(1.25,.03,.42),mt,W); [flat(m,X,t,0,0,min(.30,1.1/len(t)),ink,y=-.02,t=.14) for X in(W,W@T(rz=np.pi))]
        s=1 if v%2 else -1; W=T((-.98,s*1.25,2.02),rz=0 if s<0 else np.pi); bx(m,(0,0,0),(.26,.02,.80),'signyellow',W); [flat(m,X,('칼국수','수제비','비빔밥','빈대떡','떡볶이','모듬전')[v%6],0,0,.20,'signblack',y=-.014,t=.15,up=True,pitch=1.15) for X in(W,W@T(rz=np.pi))]
    return m
def foodrow(rows,mark=False):
    """islands of food counters along a street. rows: [[x, y], [x, y], share left out, seed]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); S.g('b'); got={}
        for a,b,skip,seed in rows:
            a,b=A_([*a[:2],.03]),A_([*b[:2],.03]); d=b-a; L=float(np.hypot(*d[:2])); m=max(1,int(L/2.75)); r=np.random.default_rng(seed); rz=np.arctan2(d[1],d[0]); last=-1
            for i in range(m):
                v=int(r.integers(6)); v=v if v!=last else (v+1)%6; last=v
                if r.random()<skip: continue
                S.lib.setdefault(f'fc{v}',('m',counter(v,fine))); got.setdefault(f'fc{v}',[]).append(T(a+d*(i+.5)/m,rz=rz+(np.pi if r.random()<.5 else 0)))
        [S.put(n,v) for n,v in got.items()]; out.append(S)
    return out[0],out[1],[pt('gwangjang_food',*((A_(rows[0][0][:2])+A_(rows[0][1][:2]))/2),2.9)] if mark else []
# ---------------------------------------------------------------- gates
def boxline(g,P,w,d,mat,up=(0,1,0),rnd=.5): sweep(g,[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],P,I[mat],up=up,smooth=False,rnd=rnd)
def southgate(name='광장시장',mark='남1문',half=9.):
    """white gate over the mouth of the street: pairs of bent posts carry a long flat arch, on it a second beam curves the other way and holds a name board shaped like an eye"""
    out=[]; k=half/9.
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=25 if fine else 11
        for s in(-1,1):
            for y in(-.52,.52):
                t=np.linspace(0,1,7 if fine else 4); B=np.c_[bez((8.95,5.1),(8.9,5.95),(8.2,6.45),n=7 if fine else 3)]; P=np.r_[[(9.2,-.15),(9.1,2.6)],B,[(7.05,7.25)]]; P=np.c_[P[:,0]*s*k,np.full(len(P),y),P[:,1]]; boxline(g,P,.44,.40,'cleanwhite',rnd=.45)
            [bx(g,(s*x*k,0,z),(.16,.7,.16),'cleanwhite') for x,z in((9.12,1.4),(9.05,3.2),(8.93,5.0))]; [bx(g,(s*9.18*k,y,.16),(.74,.70,.34),'darkgranite') for y in(-.52,.52)]
            bx(g,(s*9.02*k,-.80,3.62),(1.05,.08,.52),'blue'); fine and flat(g,E4,mark,s*9.02*k,3.62,.27,'cleanwhite',y=-.845,t=.14)
        x=np.linspace(-8.75,8.75,n); A=np.c_[x*k,0*x,5.72+1.42*(1-(x/8.75)**2)]; boxline(g,A,.50,1.30,'cleanwhite',rnd=.55); fine and [boxline(g,A+[0,e*.66,-.02],.07,.03,'postgrey') for e in(-1,1)]
        x=np.linspace(-6.1,6.1,n); lo=lambda x:7.62+1.12*(np.abs(x)/6.1)**2; boxline(g,np.c_[x*k,0*x,lo(x)],.30,1.05,'cleanwhite',rnd=.5)
        x=np.linspace(-4.75,4.75,n); hi=lambda x:lo(4.75)+.16+1.02*(1-(x/4.75)**2); extrude(g,np.r_[np.c_[x*k,lo(x)],np.c_[x*k,hi(x)][::-1]],.52,I['ivorypaint'],rnd=.5)
        fine and boxline(g,np.c_[x*k,0*x,hi(x)],.10,.62,'postgrey')
        for s in(1,-1): solid(g,T(rz=0 if s>0 else np.pi),name,0,8.02,1.02 if fine else 1.0,'postgrey',y=-.26,deep=.16,t=.19,pitch=1.34,wide=.96)
        for x in(-5.4,-3.6,3.6,5.4): zt=5.72+1.42*(1-(x/8.75)**2); [rod(g,(x*k,y,zt),(x*k,y,lo(x)),.05,'postgrey',5 if fine else 3) for y in(-.4,.4)]
        out.append(S)
    return out[0],out[1],[pt('gwangjang_south',0,-.5,8.5)]
def eastgate(w=10.2,name='광장시장',latin='KWANGJANG MARKET',mark='동문'):
    """end of a roofed street towards the road: a pointed arch of dark steel, above it a round-topped board with the name"""
    out=[]; h=w/2
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=9 if fine else 4
        for s in(-1,1):
            C=bez((h-.25,3.3),(h-.5,4.35),(h*.62,5.0),n=n); D=bez((h*.62,5.0),(h*.30,5.60),(0,6.05),n=n); P=np.r_[[(h-.2,-.1)],C,D[1:]]; boxline(g,np.c_[P[:,0]*s,0*P[:,0],P[:,1]],.50,.66,'gatebrown'); bx(g,(s*(h-.2),0,.3),(.9,.95,.6),'darkgranite')
        lathe(g,[(0,-.42),(.30,-.30),(.42,0),(.30,.30),(0,.42)],12 if fine else 6,I['ledline'],c=(-h-.05,0,4.75),cap=False); bx(g,(-h+.0,0,4.28),(.14,.14,.3),'gatebrown')
        a=np.linspace(0,np.pi,21 if fine else 9); R=h*.94; top=np.c_[R*np.cos(a),6.55+2.55*np.sin(a)]; extrude(g,top,.5,I['gatebrown'],rnd=.5); bx(g,(0,0,6.42),(w*1.0,.62,.34),'gatebrown'); bx(g,(w*.23,-.05,6.50),(w*.60,.66,.62),'gatebrown')
        if fine: [rod(g,(p[0],-.27,p[1]),(q[0],-.27,q[1]),.07,'brownsteel',4) for p,q in zip(top[1:-2]*[.955,1]+[0,-.16],top[2:-1]*[.955,1]+[0,-.16])]; [beam(g,(x,0,9.0-.1*abs(x)),(x,-.55,9.3-.1*abs(x)),.05,.05,'blackmetal') for x in(-2,0,2)]
        solid(g,E4,name,-.15,7.18,1.12,'gatecream',y=-.26,deep=.14,t=.17,pitch=1.42); bx(g,(-h*.80,-.34,6.45),(1.6,.12,.50),'gatebrown')
        if fine: flat(g,E4,latin,w*.24,6.52,.33,'gatecream',y=-.385,pitch=1.0,t=.14); flat(g,E4,mark,-h*.80,6.45,.34,'gatecream',y=-.41,pitch=1.5)
        for x in(-h*.8,-h*.4,0,h*.4,h*.8): rod(g,(x,.3,6.3),(x*.95,2.6,6.1),.05,GREEN,4)
        out.append(S)
    return out[0],out[1],[pt('gwangjang_east',0,-.5,8.0)]
EMBLEM={'廣':[[(.5,1.02),(.5,.92)],[(.08,.90),(.98,.90)],[(.12,.90),(.12,.45),(0,.02)],[(.26,.76),(.94,.76)],[(.44,.84),(.44,.62)],[(.74,.84),(.74,.62)],[(.44,.62),(.74,.62)],[(.28,.52),(.90,.52),(.90,.22),(.28,.22),(.28,.52)],[(.28,.37),(.90,.37)],[(.59,.60),(.59,.22)],[(.44,.18),(.24,.0)],[(.72,.18),(.94,.0)]],'藏':[[(.04,.90),(.96,.90)],[(.32,1.0),(.32,.80)],[(.68,1.0),(.68,.80)],[(.10,.74),(.94,.74)],[(.18,.74),(.18,.40),(.04,.0)],[(.04,.56),(.18,.56)],[(.30,.60),(.60,.60),(.60,.14),(.30,.14),(.30,.60)],[(.30,.45),(.60,.45)],[(.30,.29),(.60,.29)],[(.45,.60),(.45,.14)],[(.72,.80),(.78,.30),(.98,.02)],[(.94,.56),(.66,.06)],[(.84,.84),(.92,.78)]]}
def westgate(pts,back,h=13.2,stock=True):
    """front of the market towards the crossing: three faces of cream stone in rose bands, the middle one with a dark red frame around a picture over the way in, a louvred name board leaning out along the roof. pts: four corners of the front from the left to the right as one looks at it, back: the corners behind, going on around"""
    out=[]; ring=[*pts,*back]; q=A_(ring)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); F=[wall_(a,b) for a,b in zip(q[:3],q[1:4])]; L=[float(np.linalg.norm(b-a)) for a,b in zip(q[:3],q[1:4])]; r=np.random.default_rng(4); w1=L[1]; op=(.9,w1-.9)
        for i in(0,2): side(g,q[i],q[i+1],-.3,h,'creamslab',rnd=.55)
        W=F[1]; [pane(g,W,x0,x1,z0,z1,'creamslab',rnd=.55,cell=(1,1)) for x0,x1,z0,z1 in((0,op[0],-.3,h),(op[1],w1,-.3,h),(op[0],op[1],3.6,h))]
        for z in np.arange(.55,h-.3,1.08): [quad(g,put_(F[i],[(0,-.03,z),(L[i],-.03,z),(L[i],-.03,z+.42),(0,-.03,z+.42)]),'bandstone',rnd=.35+.3*((i+int(z*3))%3)/3) for i in range(3) if not(i==1 and z<10.2)]
        for z in np.arange(.55,10.2,1.08): [quad(g,put_(W,[(x0,-.03,z),(x1,-.03,z),(x1,-.03,z+.42),(x0,-.03,z+.42)]),'bandstone',rnd=.5) for x0,x1 in((0,.45),(w1-.45,w1))]
        for i in range(3): bx(g,(L[i]/2,-.02,h-.10),(L[i]+.1,.30,.22),'creamslab',F[i])
        if fine:   # joints of the slabs, one row half a slab out of step with the next
            for i in range(3):
                cut=lambda x,z:i==1 and .5<x<w1-.5 and z<10.4
                for j,z in enumerate(np.arange(.01,h-.4,.54)):
                    n=int(round(L[i]/.95)); X=[L[i]*(v+.5*(j%2))/n for v in range(n+1)]; quad(g,put_(F[i],[(0,-.036,z),(L[i],-.036,z),(L[i],-.036,z+.016),(0,-.036,z+.016)]),'slabjoint') if i!=1 or z>10.4 else None
                    [quad(g,put_(F[i],[(x,-.036,z),(x+.016,-.036,z),(x+.016,-.036,z+.54),(x,-.036,z+.54)]),'slabjoint') for x in X if .05<x<L[i]-.05 and not cut(x,z)]
        x0,x1=.42,w1-.42
        for x in(x0+.55,x1-.55): bx(g,(x,-.12,5.2),(1.10,.34,10.4),'gateframe',W,.4)
        bx(g,(w1/2,-.12,9.60),(x1-x0-2.2,.34,1.62),'gateframe',W,.4); bx(g,(w1/2,-.02,3.62),(x1-x0-2.2,.24,.28),'gateframe',W,.4)
        X0,X1=x0+1.1,x1-1.1; cx=w1/2; pane(g,W,X0,X1,3.74,8.80,'tealboard',y=-.10,rnd=.4)
        if fine:
            [bx(g,(cx,-.12,z),(X1-X0+.16,.10,.10),'brownsteel',W) for z in(3.76,8.78)]; flat(g,W,'대한민국 최초 상설시장',cx-.7,7.35,.42,'cleanwhite',y=-.125,pitch=1.02); flat(g,W,'광장시장',cx-1.5,6.05,1.12,'cleanwhite',y=-.125,t=.17,pitch=1.05)
            for x,z,R,c,d_ in((X1-1.25,7.2,1.15,'boomyellow','ochrepanel'),(X1-1.9,4.95,.95,'tilegreen','discream'),(X1-3.9,4.85,.80,'maroon','postred')):
                a=np.arange(6)*np.pi/3+np.pi/6
                for s,mt,y in((1.,'boomyellow',-.125),(.93,c,-.13),(.60,d_,-.135)): g.add(put_(W,np.c_[x+R*s*np.cos(a),np.full(6,y),z+R*s*np.sin(a)]),[list(range(6))],None,I[mt],.5)
        bx(g,(cx,-.38,10.55),(2.35,.26,2.5),'cleanwhite',W,.6)   # the emblem: a gold ring around two letters
        m=M(); t=np.linspace(0,2*np.pi,25 if fine else 9); rr=lambda a,k:(k*(1-.10*np.abs(np.cos(2*a))**6)); P=np.stack([np.c_[rr(t,R)*np.cos(t),np.full(len(t),y),rr(t,R)*np.sin(t)] for R,y in((.98,0),(.98,-.08),(.74,-.08),(.74,0))],1); grid(m,P,I['ochrepanel'],smooth=False,rnd=.6); g.merge(m,W@T((cx,-.51,10.55)))
        for c,z in(('廣',10.90),('藏',10.18)):
            for s in EMBLEM[c]:
                V=(A_(s)-.5)*[.66,.62]+[cx,z]
                for a,b in zip(V[:-1],V[1:]):
                    l=float(np.linalg.norm(b-a)); u=(b-a)/max(l,1e-6); mm=(a+b)/2; fine and bx(g,(0,0,0),(l+.05,.05,.065),'ochrepanel',W@frame((mm[0],-.535,mm[1]),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])),.6)
        # the way in: a dark hall with racks along it
        d=6.5; o=lambda x,y:put_(W,[(x,y,0)])[0][:2]; A,B,C,D=o(X0,0),o(X1,0),o(X1,d),o(X0,d); side(g,D,A,0,3.6,'brickred'); side(g,B,C,0,3.6,'brickred'); side(g,A_(C),A_(D),0,3.6,'blackstone'); lid(g,[A,B,C,D],3.58,'wallpale',down=True); [beam(g,(*o(x,.5),3.5),(*o(x,d-.5),3.5),.14,.05,'tubelight') for x in np.linspace(X0+1.4,X1-1.4,3)]
        for x,rz in((X0+.9,-np.pi/2),(X1-.9,np.pi/2)):
            for y in(1.3,3.9): g.merge(Q.stall('c',int(y)%3,fine),W@T((x,y,0),rz=-rz))
        g.merge(Q.stall('b',2,fine),W@T((cx,d-1.2,0)))
        # right face: a shutter and a stair, a board over them. left face: a small shop
        W=F[2]; l=L[2]; bx(g,(l*.52,-.16,4.05),(l*.84,.26,1.0),'postred',W); pane(g,W,l*.12,l*.44,0,3.2,'sheetgrey',y=-.05); pane(g,W,l*.52,l*.92,0,3.3,'blackstone',y=-.05); [bx(g,(l*.72,-.02-.0*i,.1+.18*i),(l*.38,.12,.05),'postgrey',W) for i in range(6)]
        fine and (flat(g,W,'수입구제',l*.52,4.12,.56,'yellow',y=-.30,t=.15,pitch=1.5),[bx(g,(l*.28,-.06,z),(l*.32,.03,.02),'postgrey',W) for z in np.arange(.2,3.2,.2)])
        W=F[0]; l=L[0]; pane(g,W,l*.2,l*.8,0,2.9,'bayglass',y=-.05); bx(g,(l*.5,-.14,3.3),(l*.8,.22,.7),'cleanwhite',W); fine and flat(g,W,'커튼',l*.5,3.3,.42,'navy',y=-.26,pitch=1.6)
        # name board on the roof: dark slats, one length over each face, leaning out
        for i,(t,x,e,c) in enumerate((('KWANG JANG MARKET',.5,.40,'discream'),('광장시장',.46,1.62,'cleanwhite'),('KWANG JANG MARKET',.5,.56,'cleanwhite'))):
            over=.75; W=F[i]@T((0,-.25,h+.25),rx=.34); l=L[i]; s0,s1=(-.32,l+.28) if i==1 else ((-.3,l+.28) if i==0 else (-.28,l+.9)); hh=2.35
            for z in np.linspace(.08,hh,13 if fine else 4): bx(g,((s0+s1)/2,0,z),(s1-s0,.10,(.145 if fine else .5)),'postdark',W,.4)
            [bx(g,(s0+(s1-s0)*j,.10,hh/2),(.08,.10,hh+.1),'blackmetal',W) for j in(.02,.25,.5,.75,.98)]
            if t!='광장시장': e=min(e,(s1-s0)*.90/len(t)); fine and solid(g,W,t,(s0+s1)/2,hh*.42,e,c,y=-.06,deep=.08,t=.20,pitch=1.0,wide=.84)
            else: solid(g,W,t,l*x,.34,e,c,y=-.06,deep=.14,t=.21,pitch=1.34)
            if fine: [rod(g,put_(W,[(s0+(s1-s0)*j,.15,hh*.9)])[0],put_(F[i],[(s0+(s1-s0)*j,1.5,h+.1)])[0],.04,'postgrey',4) for j in(.1,.5,.9)]
        for i in range(3,len(q)): side(g,q[i],q[(i+1)%len(q)],-.3,h-.5,'creampaint',rnd=.4)
        lid(g,q,h-.35,'sheetgrey',rnd=.4); parapet(g,q,h-.5,.6,'creampaint',.16); c=q.mean(0); c=c+(q[4]-c)*.25; [bx(g,(c[0]+dx,c[1]+dy,h+.2),(1.5,1.1,1.1),'cleanwhite') for dx,dy in((0,0),(2.2,.4),(4.2,-.6))]
        p=put_(F[0],[(L[0]*.4,2.6,0)])[0]; rod(g,p+UP*(h-.3),p+UP*(h+5.2),.045,'satinsteel',6 if fine else 3); f=p+UP*(h+4.1); u=A_([.75,-.66,0]); K=[f+u*(1.5*t)+UP*(.10*np.sin(4*t)) for t in np.linspace(0,1,6)]
        for a,b in zip(K[:-1],K[1:]): twin(g,[a,b,b+UP*1.0,a+UP*1.0],'cleanwhite',.7)
        if fine:
            nv=np.cross(u,UP)
            for e in(-1,1): a=np.linspace(0,np.pi,9); [g.add(A_([f+u*.75+UP*.55+nv*e*.07+(u*np.cos(v)+UP*np.sin(v)*(1 if k_ else -1))*.25 for v in a]),[list(range(9)) if (e>0)==bool(k_) else list(range(9))[::-1]],None,I['postred' if k_ else 'blue'],.5) for k_ in(0,1)]
        out.append(S)
    m=(q[1]+q[2])/2; n_=A_([q[2][1]-q[1][1],-(q[2][0]-q[1][0])]); n_=n_/np.linalg.norm(n_)*.6
    return out[0],out[1],[pt('gwangjang_west',m[0]+n_[0],m[1]+n_[1],10.5)]
# ---------------------------------------------------------------- the brick hall around the round court
def courthall(ring,h=11.8,drum=None,plain=(),shops_=(),boxes=(),units=(),deck=None,ells=(),pots=(),screen=None):
    """hall of three storeys in red brick, its roof crowded with sheds and machines. drum: [x, y, inner radius] of the round court under a tent of milky glass. shops_: sides with shops below, plain: sides without windows. boxes: sheds [x, y, w, d, height, turn, shade of its sheet or -1 for a flat top, wall]. ells: ridged roofs along a bent line"""
    out=[]; q=ccw(ring)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); K_=Shop(S); r=np.random.default_rng(12); N=len(q)
        for i in range(N):
            a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b); f=i in shops_; side(g,a,b,3.2 if f else -.3,h,'brickred',rnd=.45)
            if f: front(g,W,L,3.2,0,np.random.default_rng(r.integers(1<<30)),awn=0.,signs=False,unit=4.2); signs(g,W,L,3.66,.95,fine,np.random.default_rng(r.integers(1<<30)),CLOTH,4.2)
            if i in plain or L<5: continue
            m=int((L-2)/4.1)
            for s in range(2):
                for j in range(m):
                    x=L/2+(j-(m-1)/2)*4.1; z=5.75+3.35*s; bx(g,(x,.02,z),(1.95,.10,1.75),'brownsteel',W); pane(g,W,x-.88,x+.88,z-.78,z+.78,'bayglass',y=-.045,rnd=r.random(),cell=(.9,1.5)); fine and bx(g,(x,-.05,z),(.07,.03,1.6),'brownsteel',W)
            if fine: [rod(g,put_(W,[(x,-.14,0)])[0],put_(W,[(x,-.14,h)])[0],.07,'postgrey',5) for x in np.arange(3.,L-1,14.)]
        R=drum[2] if drum else 0; hole=[] if not drum else [[(drum[0]+R*np.cos(t),drum[1]+R*np.sin(t)) for t in np.linspace(0,2*np.pi,33)[:-1]]]
        lid(g,q,h,'roof_grey',hole,rnd=.35); parapet(g,q,h,.75,'brickred',.24); [beam(g,(*a,h+.78),(*b,h+.78),.34,.07,'concrete') for a,b in zip(q,np.roll(q,-1,0)) if np.linalg.norm(b-a)>.5]
        if deck: lid(g,deck,h+.06,'pavecast',hole,rnd=.6)
        if drum:
            c=A_([drum[0],drum[1],0.]); n=72 if fine else 16; t=np.linspace(0,2*np.pi,n+1); rg=lambda rr,z:c+np.c_[rr*np.cos(t),rr*np.sin(t),np.full(n+1,z)]
            grid(g,np.stack([rg(R,3.4),rg(R,h+.9)],1),I['litbrick'],smooth=True,rnd=.4,flip=False); grid(g,np.stack([rg(R+.3,h),rg(R+.3,h+.9)],1),I['brickred'],smooth=True,rnd=.4,flip=True); lid(g,[tuple(p[:2]) for p in rg(R+3.2,0)[:-1]],.06,'marketfloor',rnd=.4)
            ro,ri,z0,z1=R+1.75,3.1,h+1.75,h+4.25
            grid(g,np.stack([rg(R+.35,h+.9),rg(R+.35,z0+.35)],1),I['mintglass'],smooth=True,rnd=.5,flip=True); grid(g,np.stack([rg(R+.36,h+.9),rg(R+.27,z0+.52)],1),I['courtglass'],smooth=True,rnd=.5); grid(g,np.stack([rg(R+.26,z0+.10),rg(R+.26,z0+.34)],1),I['skypaint'],smooth=True,rnd=.5)
            fine and [rod(g,p+UP*(h+.9),p+UP*(z0+.4),.035,'postgrey',4) for p in rg(R+.20,0.)[:-1:3]]
            K=[(ro,z0),(R*.66,z0+1.62),(ri,z1)]; P=np.stack([rg(a,b) for a,b in K],1); grid(g,P,I['agedroof'],smooth=False,rnd=.42,flip=False); grid(g,P-[0,0,.07],I['courtglass'],smooth=False,rnd=.5,flip=True)
            V=np.stack([rg(a,b) for a,b in((ri,z1),(ri,z1+.35),(ri*.55,z1+.85),(.01,z1+1.0))],1); grid(g,V,I['cleanwhite' if not fine else 'whiteglass'],smooth=True,rnd=.6); grid(g,V[:,1:]-[0,0,.06],I['courtglass'],smooth=True,rnd=.7,flip=True)
            hz=lambda rr:float(np.interp(-rr,[-ro,-R*.66,-ri],[z0,z0+1.62,z1])); nb=72 if fine else 16
            for j in range(nb):   # ribs under the glass, every other one ends at the middle ring
                x=2*np.pi*j/nb; v=A_([np.cos(x),np.sin(x),0]); E=[ro,R*.66]+([ri] if j%2==0 or not fine else []); big=j%4==0
                for a,b in zip(E[:-1],E[1:]): beam(g,c+v*a+UP*(hz(a)-(.20 if big else .15)),c+v*b+UP*(hz(b)-(.20 if big else .15)),.10 if big else .065,.17 if big else .09,'postgrey'); rod(g,c+v*a+UP*(hz(a)+.03),c+v*b+UP*(hz(b)+.03),.03,'sheetgrey',3)
            for f in(np.linspace(0,1,12) if fine else (0.,.5,1.)): rr=ro+(ri-ro)*f; C=rg(rr,hz(rr)-.14); w_=.075 if f in(0.,1.) else .032; [rod(g,p,v,w_,'postgrey',4) for p,v in zip(C[:-1],C[1:])]; C=rg(rr,hz(rr)+.03); [rod(g,p,v,.026,'sheetgrey',3) for p,v in zip(C[:-1],C[1:])]
            if fine: [rod(g,c+A_([np.cos(x),np.sin(x),0])*ri+UP*(z1+.30),c+UP*(z1+.94),.035,'postgrey',4) for x in np.linspace(0,2*np.pi,13)[:-1]]
            C=rg(ro+.02,z0-.03); [rod(g,p,v,.10,'skypaint',4) for p,v in zip(C[:-1],C[1:])]
            if fine:
                for j in range(6): v=A_([np.cos(.4+j*np.pi/3),np.sin(.4+j*np.pi/3),0])*R*.66; rod(g,c+v,c+v+UP*(z0+1.5),.11,'cleanwhite',8)
                m=14; C=[c+A_([(R+.02)*np.cos(x),(R+.02)*np.sin(x),0]) for x in np.linspace(0,2*np.pi,m+1)]
                for j in range(m):
                    if j%7 in(0,): continue
                    W=wall_(C[j+1],C[j]); l=float(np.linalg.norm(C[j+1]-C[j])); stallfront(g,W,l,3.0,1,np.random.default_rng(j+3),False,3.4,K_); bx(g,(l/2,-.2,2.84),(l*.6,.06,.05),'tubelight',W); signs(g,W,l,3.35,.75,1,np.random.default_rng(j+9),FOOD if j%2 else CLOTH,4.)
                T_='120년 전통의 광장시장'
                for j,ch in enumerate(T_): ph=np.pi/2+1.12-.104*j; o=c+A_([np.cos(ph),np.sin(ph),0])*(R-.10); W=frame(o,A_([np.sin(ph),-np.cos(ph),0]),A_([np.cos(ph),np.sin(ph),0]),UP); ch!=' ' and flat(g,W,ch,0,6.85,.86,'litwall',y=-.03,t=.17)
                for ph,w in((2.35,1.5),(1.95,2.6),(1.25,2.6),(3.0,1.8)): o=c+A_([np.cos(ph),np.sin(ph),0])*(R-.04); W=frame(o,A_([np.sin(ph),-np.cos(ph),0]),A_([np.cos(ph),np.sin(ph),0]),UP); bx(g,(0,0,8.35),(w+.16,.12,1.6),'brownsteel',W); [bx(g,(x,-.06,8.35),(w/2-.1,.04,1.36),'bayglass',W) for x in(-w/4,w/4)]
                m=16; A0,A1=-.5,1.25; V=np.linspace(A0,A1,m+1); zz=np.linspace(.2,4.6,m+1)   # stair that winds up along the wall behind a brick parapet
                for j in range(m): p=[c+A_([rr*np.cos(x),rr*np.sin(x),0]) for x,rr in((V[j],R-2.1),(V[j+1],R-2.1),(V[j+1],R-.05),(V[j],R-.05))]; z=zz[j+1]; quad(g,[v+UP*z for v in p],'concrete'); quad(g,[v+UP*z for v in p][::-1],'concrete'); quad(g,[p[0]+UP*(z-.28),p[3]+UP*(z-.28),p[3]+UP*z,p[0]+UP*z][::-1],'concrete')
                W0=np.stack([c+np.c_[(R-2.1)*np.cos(V),(R-2.1)*np.sin(V),np.maximum(zz-.5,0)],c+np.c_[(R-2.1)*np.cos(V),(R-2.1)*np.sin(V),zz+1.15]],1); grid(g,W0,I['litbrick'],smooth=True,rnd=.4); W1=W0.copy(); W1[:,:,:2]=c[:2]+(W0[:,:,:2]-c[:2])*(R-1.9)/(R-2.1); grid(g,W1,I['litbrick'],smooth=True,rnd=.4,flip=True); grid(g,np.stack([W0[:,1],W1[:,1]],1),I['concrete'],smooth=False,rnd=.5)
        for x,y,s in pots: lathe(g,[(.30*s,0),(.42*s,.62*s),(.36*s,.62*s),(.34*s,.52*s),(0,.52*s)],12 if fine else 6,I['discream'],c=(x,y,h+.06),cap=False); [lathe(g,[(.02,0),(.34*s*k_,.10*s),(.26*s*k_,.55*s),(0,1.0*s)],9 if fine else 5,I['greendk'],c=(x,y,h+.06+(.52+.42*i)*s),cap=False,rnd=.3+.2*i) for i,k_ in enumerate((1.,.84,.62))]
        if screen:
            a,b,hs=screen; W=wall_(a,b,h); L=float(np.hypot(b[0]-a[0],b[1]-a[1])); n=int(L/.16) if fine else 1; [bx(g,(L*(i+.5)/n,0,hs/2+.1),(L/n*(.9 if fine else 1),.05,hs),'freshpine',W,.35+.3*((i*5)%7)/7) for i in range(n)]; [bx(g,(L/2,.05,z),(L,.06,.09),'freshpine',W) for z in(.4,hs-.2)]
        for x,y,w,d,hh,a,sh,wall in boxes: shed(g,x,y,w,d,h,hh,a,sh,wall)
        for line,half,z,rise,sh in ells: ridge(g,line,half,h,h+z,rise,sh)
        k=np.random.default_rng(3)
        for x,y in units:
            t=k.random(); W=T((x,y,h),rz=k.uniform(-.1,.1))
            if t<.30: lathe(g,[(.72,0),(.78,.6),(.72,1.35),(.3,1.6),(0,1.64)],9 if fine else 6,I['yellow' if t<.10 else 'skypaint' if t<.16 else 'satinsteel'],c=(x,y,h+.25),cap=False)
            elif t<.45 : rod(g,(x-2.4,y,h+.6),(x+2.4,y,h+.6),.28,'zincsteel',8 if fine else 4); lathe(g,[(.28,0),(.28,1.1)],8 if fine else 4,I['zincsteel'],c=(x+2.4,y,h-.1))
            else: bx(g,(0,0,.55),(1.1,.5,.95),'cleanwhite',W); fine and disc(g,W,-.18,-.27,.60,.34,.03,'postgrey',9)
        K_.done()
        out.append(S)
    return out[0],out[1],([pt('gwangjang_court',drum[0],drum[1]-drum[2]*.5,h+4.2)] if drum else [])
def shed(g,x,y,w,d,z,hh,a=0.,sh=7,wall='brickred',rise=None):
    """box on a roof: under two slopes of sheets of shade sh, or flat where sh is below 0; sh 20 is a glazed roof with white ribs"""
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); q=[(x+c*u-s*v,y+s*u+c*v) for u,v in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]; body(g,q,z,z+hh,wall,None); rise=min(w,d)*.20 if rise is None else rise
    if sh<0: lid(g,q,z+hh,'sheetgrey',rnd=.5); parapet(g,q,z+hh,.3,wall,.14)
    elif sh>=20:
        gable(g,q,z+hh,rise,'agedroof',.6,.15); L,S_=(w,d) if w>=d else (d,w); ax=(c,s) if w>=d else (-s,c); nx=(-ax[1],ax[0]); m=max(2,int(L/1.6))
        for i in range(m+1):
            t=(i/m-.5)*L; o=A_([x+ax[0]*t,y+ax[1]*t,z+hh]); [rod(g,o+A_([*nx,0])*e*S_/2+UP*.03,o+UP*(rise+.03),.04,'cleanwhite',3) for e in(-1,1)]
    else: gable(g,q,z+hh,rise,'sheetroof',(sh+.5)/16)
def ridge(g,line,half,z0,z,rise,sh,wall='creampaint'):
    """ridged roof over a room that turns a corner, mitred where it turns"""
    P=A_(line); d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; m=[n[0]]+[(a+b)/(1+a@b) for a,b in zip(n[:-1],n[1:])]+[n[-1]]; m=A_(m); A,B=P+m*half,P-m*half; A2,B2=P+m*(half+.35),P-m*(half+.35); body(g,np.r_[B,A[::-1]],z0,z,wall,None)
    for i in range(len(P)-1):
        for E,f in((A2,0),(B2,1)):
            l=float(np.linalg.norm(P[i+1]-P[i])); V=[(*E[i],z-.12),(*E[i+1],z-.12),(*P[i+1],z+rise),(*P[i],z+rise)]; uv=[(0,0),(l,0),(l,half),(0,half)]; quad(g,V if f else V[::-1],'sheetroof',uv if f else uv[::-1],(sh+.5)/16)
    for i,f in((0,1),(len(P)-1,0)): V=[(*A[i],z),(*B[i],z),(*P[i],z+rise*.97)]; g.add(V if f else V[::-1],[[0,1,2]],None,I[wall],.4)
def lanesheds(rows,letters=None,base=3.4):
    """roofs laid across the lanes between the halls: [x, y, w, d, foot, height of the eaves above it, turn, shade, wall]. letters: [x, y, z, height, text, heading] of standing letters on a frame"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); [shed(g,x,y,w,d,z,hh,a,sh,wall) for x,y,w,d,z,hh,a,sh,wall in rows]
        if letters:
            x,y,z,e,t,a=letters; W=T((x,y,z),rz=np.radians(a+90)); solid(g,W,t,0,.55,e,'zincsteel',deep=.28,t=.20,pitch=1.30); l=len(t)*e*1.3
            for i in range(len(t)*2): u=(i-(len(t)*2-1)/2)*e*.60; rod(g,put_(W,[(u,0,0)])[0],put_(W,[(u,0,e*.9)])[0],.045,'cleanwhite',4); rod(g,put_(W,[(u,1.3,0)])[0],put_(W,[(u,.05,e*.7)])[0],.04,'cleanwhite',4)
            [beam(g,put_(W,[(-l/2,.02,k)])[0],put_(W,[(l/2,.02,k)])[0],.08,.08,'cleanwhite') for k in(.50,.50+e*.5)]
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- the stream along the south side
# ---------------------------------------------------------------- houses beside the south gate
def longwindow(g,W,x,z,w,h,fine,r,blind=.5,trim='ivorypaint'):
    """window of an old office floor: four lights in white metal inside a broad stone frame, blinds let down behind some of them"""
    pane(g,W,x-w/2,x+w/2,z-h/2,z+h/2,'bayglass',y=-.03,rnd=r.random(),cell=(w/4,h))
    for s in(-1,1): bx(g,(x+s*(w/2+.11),-.07,z),(.22,.14,h+.44),trim,W); bx(g,(x,-.07,z+s*(h/2+.11)),(w,.14,.22),trim,W)
    if not fine: return
    for i in range(5): bx(g,(x-w/2+w*i/4,-.05,z),(.07,.05,h),'cleanwhite',W)
    bx(g,(x,-.05,z-h*.26),(w,.05,.05),'cleanwhite',W); drop=r.random()<blind
    for i in range(4):
        if drop and r.random()<.9: u=h*r.choice([.70,.70,.55,.9]); quad(g,put_(W,[(x-w/2+w*(i+a)/4,-.036,c) for a,c in((.05,z+h/2-u),(.95,z+h/2-u),(.95,z+h/2),(.05,z+h/2))]),'bandstone',rnd=.4+.3*r.random())
def glassfront(g,W,L,low,fine,r):
    """ground storey closed by glazed doors in white metal under a thin dark canopy"""
    n=max(1,int(round(L/3.1))); w=L/n; pane(g,W,0,L,0,low,'blackstone',y=.02)
    for i in range(n):
        x=w*(i+.5); pane(g,W,x-w*.44,x+w*.44,.12,low-.55,'bayglass',y=-.03,rnd=r.random(),cell=(w*.44,1.2)); [bx(g,(x+s*w*.47,-.05,low/2),(w*.06,.14,low),'cleanwhite',W) for s in(-1,1)]
        if fine: [bx(g,(x+w*.88*(q-.5),-.06,low/2-.2),(.08,.06,low-.5),'cleanwhite',W) for q in(1/3,2/3)]; [bx(g,(x,-.06,z),(w*.9,.06,.08),'cleanwhite',W) for z in(.14,.95,low-.55)]
    bx(g,(L/2,-.42,low-.10),(L+.1,1.0,.10),'postdark',W); bx(g,(L/2,-.03,low-.34),(L,.08,.40),'sheetgrey',W)
def mast(g,x,y,z,a,fine):
    """aerials of a telephone network on a roof edge: tall white cylinders and a flat case on poles"""
    V=T((x,y,z),rz=a)
    for u,h,k in((-.9,2.3,'c'),(-.25,2.9,'c'),(.55,2.5,'b')):
        rod(g,put_(V,(u,0,0)),put_(V,(u,0,h)),.045,'zincsteel',5 if fine else 3)
        if k=='c': lathe(g,[(0,0),(.16,.02),(.16,1.5),(0,1.54)],9 if fine else 5,I['cleanwhite'],c=put_(V,(u,-.18,h-1.45)),cap=False)
        else: bx(g,(u,-.16,h-.55),(.62,.20,1.15),'cleanwhite',V)
def officeblock(rows,seed=3):
    """old brick houses at the mouth of a market street. rows: dicts of q outline, h height, n storeys, wall, low height of the ground storey, win sides with long windows, glass sides closed by glazed doors, shop sides with open shops, signs [side, place along it 0..1, height, width, height of the board, words, ground, ink], post sides that end in a plastered pier, mast [x, y, turn], units [side, place, height], hat height of a tiled slope above the wall"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for m_,b_ in enumerate(rows):
            r=np.random.default_rng(seed+m_); q=[A_(v) for v in b_['q']]; N=len(q); h,n,wall,low=b_['h'],b_['n'],b_['wall'],b_.get('low',3.4); sh=(h-low-.5)/max(1,n-1); trim=b_.get('trim','ivorypaint')
            for i in range(N):
                a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b); op=i in b_.get('glass',()) or i in b_.get('shop',()); side(g,a,b,low if op else -.3,h,wall,rnd=.45)
                if L<1.2: continue
                if i in b_.get('glass',()): glassfront(g,W,L,low,fine,r)
                if i in b_.get('shop',()): front(g,W,L,low,fine,np.random.default_rng(r.integers(1<<30)))
                bands=b_.get('bands',True) and [low+.12+sh*k for k in range(1,n)]+[h-.42]; bands and [bx(g,(L/2,-.05,z),(L+.1,.12,.20),trim,W) for z in bands]
                if i in b_.get('win',()):
                    w=b_.get('pane',2.7); m=max(1,int((L-.9)/(w+1.1)))
                    for k in range(1,n):
                        for j in range(m): longwindow(g,W,L*(j+.5)/m,low+sh*(k-.5)+.12,min(w,L-1.3),b_.get('tall',1.5),fine,r,b_.get('blind',.55),trim)
                if i in b_.get('post',()): bx(g,(L-.32,-.10,h/2+.2),(.64,.34,h+.4),'wallpale',W)
            lid(g,q,h,'roof_grey',rnd=.5); parapet(g,q,h,.5,wall); [beam(g,(*a,h+.54),(*b,h+.54),.34,.09,trim) for a,b in zip(q,np.roll(q,-1,0))]
            if b_.get('hat'):   # steep tiled slope set back above the eaves
                c=np.mean(q,0); k=[v+(c-v)/np.linalg.norm(v-c)*1.3 for v in q]; [quad(g,[(*q[i],h+.5),(*q[(i+1)%N],h+.5),(*k[(i+1)%N],h+b_['hat']),(*k[i],h+b_['hat'])],'maroon',rnd=.5) for i in range(N)]; lid(g,k,h+b_['hat'],'roof_grey',rnd=.5)
            for i,f,z,w,d,text,mat,ink in b_.get('signs',()):
                a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b); bx(g,(L*f,-.14,z),(w,.26,d),mat,W,.6)
                if fine and text: e=min(d*.62,w*.8/len(text)/1.1); flat(g,W,text,L*f,z,e,ink,y=-.285,t=.15,pitch=max(1.08,min(1.5,w*.72/len(text)/e)))
            for x,y,a in b_.get('mast',()): mast(g,x,y,h+.4,a,fine)
            for i,f,z in b_.get('units',()): W=wall_(q[i],q[(i+1)%N]); L=float(np.linalg.norm(q[(i+1)%N]-q[i])); bx(g,(L*f,-.38,z),(.95,.42,1.35),'cleanwhite',W); fine and [disc(g,W,L*f,-.60,z+e*.32,.27,.03,'postgrey',9) for e in(-1,1)]
        out.append(S)
    return out[0],out[1],[]
def bikes(at):
    """delivery machines left at a market. at: [x, y, heading, kind, paint]: s scooter with a box, m motorcycle with a goods rack, k three wheeler under a clear hood"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=14 if fine else 7
        for x,y,a,k,c in at:
            W=T((x,y,0),rz=np.radians(a)); R=.25 if k!='m' else .30; B=.64 if k!='m' else .70
            def wheel(u,v=0.,r=R,t=.10):
                m=M(); lathe(m,[(r*.62,-t/2),(r*.94,-t/2),(r,-t/4),(r,t/4),(r*.94,t/2),(r*.62,t/2)],n,I['blackmetal'],cap=False); lathe(m,[(0,-t*.3),(r*.64,-t*.3),(r*.64,t*.3),(0,t*.3)],n,I['zincsteel'],cap=False); g.merge(m,W@T((u,v,r),rx=np.pi/2))
            P=lambda *v:put_(W,v)
            if k=='k':
                wheel(.95); wheel(-.62,.42); wheel(-.62,-.42); bx(g,(-.05,0,.42),(1.7,.92,.16),c,W); bx(g,(.78,0,.62),(.34,.66,.52),c,W); bx(g,(-.25,0,.72),(.55,.62,.16),'blackmetal',W); bx(g,(-.50,0,.98),(.12,.62,.46),'blackmetal',W)
                E=[(1.0,.84),(.80,1.55),(.35,1.78),(-.72,1.78),(-.86,.55)]
                for s in(-.48,.48): [rod(g,P(p[0],s,p[1]),P(q[0],s,q[1]),.022,'blackmetal',4) for p,q in zip(E[:-1],E[1:])]
                [twin(g,[P(p[0],-.48,p[1]),P(p[0],.48,p[1]),P(q[0],.48,q[1]),P(q[0],-.48,q[1])],'whiteglass' if j!=2 else 'discream') for j,(p,q) in enumerate(zip(E[:-1],E[1:]))]; continue
            wheel(B); wheel(-B)
            rod(g,P(B,0,R),P(B-.26,0,.98),.035,'zincsteel',6 if fine else 3); rod(g,P(B-.27,-.33,1.02),P(B-.27,.33,1.02),.020,'blackmetal',5 if fine else 3); bx(g,(B-.20,0,.94),(.16,.22,.18),c,W)
            if k=='s':
                extrude(g,[(-.86,.40),(-.10,.30),(.34,.26),(.40,.34),(-.02,.42),(-.12,.72),(-.80,.76)],.30,I[c],T=W,rnd=.5); quad_=[(.46,.22),(.56,.30),(.44,.92),(.34,.90)]; extrude(g,quad_,.40,I[c],T=W,rnd=.5); bx(g,(-.42,0,.80),(.74,.28,.10),'blackmetal',W); bx(g,(-.92,0,1.02),(.42,.46,.40),'cleanwhite' if c!='cleanwhite' else 'postred',W); bx(g,(B,0,.55),(.34,.14,.07),c,W)
            else:
                extrude(g,[(-.55,.42),(.28,.38),(.36,.74),(.10,.86),(-.15,.72),(-.60,.72)],.26,I['zincsteel'],T=W,rnd=.4); extrude(g,[(-.10,.70),(.36,.72),(.30,.92),(.02,.92)],.30,I[c],T=W,rnd=.5); bx(g,(-.38,0,.80),(.62,.30,.11),'blackmetal',W); [rod(g,P(-1.25,s,.86),P(-.30,s,.86),.02,'zincsteel',4) for s in(-.32,.32)]; bx(g,(-.85,0,.88),(.86,.70,.04),'zincsteel',W); bx(g,(-.88,0,1.12),(.66,.60,.44),'blue' if c=='postred' else 'honeypanel',W)
            [rod(g,P(B-.27,s*.24,1.02),P(B-.18,s*.30,1.26),.010,'blackmetal',3) for s in(-1,1)]; fine and [bx(g,(B-.18,s*.30,1.28),(.02,.11,.07),'blackmetal',W) for s in(-1,1)]
        out.append(S)
    return out[0],out[1],[]
def _stream():
    """the makers of the reopened stream, laid along the part of it that passes this market"""
    s=importlib.util.find_spec('cheonggye'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
    m.MID=PchipInterpolator([-300,-230,-170,-140,-110,-80,-50,-20,10,40,70,100,130,160,190,220,250,345],[-170,-159.5,-150.8,-144.5,-136.7,-128.8,-121,-113,-105.2,-97.9,-90.6,-83.7,-76.9,-70.4,-64.9,-62.6,-62.2,-60.7]); return m
def streamreach(**a): F,N,_=_stream().natural(**a); return F,N,[]
def streamplain(x0,x1):
    """the cut of the stream farther off: walls, a strip of grass and the walks at the foot, without plants"""
    C=_stream(); xa=(x0+x1)/2
    def make(S,g,fine):
        xs=np.linspace(x0,x1,int((x1-x0)/12)+2)
        for s,m in((1,'pinkpath'),(-1,'streampaver')): C.strip(g,xs,[(s*C.EDGE,.05),(s*(C.EDGE-.35),.05),(s*(C.EDGE-.4),C.SLOPE),(s*C.FOOT,-1.3),(s*C.FOOT,C.WALK),(s*6.1,C.WALK),(s*4.6,C.WALK-.45),(s*3.2,C.WATER-.3)],['longgranite','granitewall','lawn','streamwall',m,'lawn','lawn'])
    F,_=C.made(make,xa); return F,None,[]
def streamdeck(**a): return _stream().roadbridge(**a)
def tentbridge(x=42.5,w=4.6):
    """footbridge over the stream; its northern half stands under a white cloth drawn to a point over the water from a leaning mast"""
    C=_stream(); y0=float(C.MID(x)); E=C.EDGE; out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=17 if fine else 7; u=np.linspace(-1,1,n); Y=u*(E+1.2); Z=.10+.55*(1-u*u)
        bd=lambda e,dz:np.c_[np.full(n,e),Y,Z+dz]; grid(g,np.stack([bd(-w/2,0),bd(w/2,0)],1),I['deckwood'],smooth=False,flip=False); grid(g,np.stack([bd(-w/2,-.5),bd(w/2,-.5)],1),I['fairface'],smooth=False,flip=True)
        for s in(-1,1):
            grid(g,np.stack([bd(s*w/2,-.5),bd(s*w/2,0)],1),I['sheetgrey'],smooth=False,flip=s<0); [[rod(g,p,q,r_,'polishsteel',5 if fine else 3) for p,q in zip(bd(s*w/2,k)[:-1],bd(s*w/2,k)[1:])] for k,r_ in((1.1,.035),(.75,.014),(.42,.014))]; [rod(g,p,p+UP*1.1,.03,'postgrey',4) for p in bd(s*w/2,0)[::2]]
        M0=A_([6.4,E-1.,.0]); T_=A_([9.6,-E*.55,9.4]); B=bez(M0,(7.0,E*.2,10.5),T_,n=15 if fine else 7); [rod(g,p,q,.17,'cleanwhite',8 if fine else 5) for p,q in zip(B[:-1],B[1:])]
        NW,NE,TIP=A_([-5.2,E+1.0,4.4]),A_([5.0,E+1.0,5.6]),A_([1.4,-E*.35,4.0]); [rod(g,(p[0],p[1],0),p,.09,'cleanwhite',6) for p in(NW,NE)]; rod(g,TIP,T_,.03,'cleanwhite',4); rod(g,NE,B[len(B)//2],.03,'cleanwhite',4)
        k=9 if fine else 4; V=np.stack([[(NW*(1-a)+NE*a)*(1-b)+TIP*b+UP*(2.1*np.sin(np.pi*a)*(1-b)**1.5-1.2*np.sin(np.pi*b)*(.4+.6*abs(2*a-1))) for a in np.linspace(0,1,k)] for b in np.linspace(0,.985,k)]); grid(g,V,I['milkroof'],smooth=True,rnd=.7); grid(g,V-[0,0,.03],I['milkroof'],smooth=True,rnd=.7,flip=True); out.append(S)
    return out[0],out[1],[]
MAKE=dict(streamreach=streamreach,streamplain=streamplain,streamdeck=streamdeck,tentbridge=tentbridge,greenarcade=greenarcade,foodrow=foodrow,southgate=southgate,eastgate=eastgate,westgate=westgate,courthall=courthall,officeblock=officeblock,bikes=bikes,lanesheds=lanesheds)
