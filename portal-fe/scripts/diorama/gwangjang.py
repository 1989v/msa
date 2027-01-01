"""Old covered market between an avenue and a stream: streets under curved sheets on green steel, food counters down their middle, a white gate of crossing arches, an arched board over the east end, the striped stone front to the west, and a brick hall around a round court.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import importlib.util, numpy as np, hanok as H, seomun as Q
from scipy.interpolate import PchipInterpolator
from kit import *
from parts import I
from masonry import pt
from sights import rod,face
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
        t=words[int(k.integers(len(words)))]; e=min(.56*h,.66*w/len(t)/1.1); off=k.uniform(-.08,.08)*w+(w*.06); mark=k.random()<.6; lo=h*.78-w*.5
        if mark: e=min(e,(w*.48-lo)/len(t)/1.08)   # a word never runs into the round mark beside it
        p_=min(1.5,max(1.08,.56*w/len(t)/e))
        if mark: p_=max(1.08,min(p_,(w*.48-lo)/len(t)/e)); off=min(max(off,lo+len(t)*p_*e/2),w*.48-len(t)*p_*e/2)
        flat(g,W,t,x+off,z+h*.08,e,ink,y=y-.012,t=.15,pitch=p_); u=min(w*.30,w*.49-off)
        quad(g,put_(W,[(x+off-u,y-.012,z-h*.40),(x+off+u,y-.012,z-h*.40),(x+off+u,y-.012,z-h*.31),(x+off-u,y-.012,z-h*.31)]),ink)
        if mark: s=x-w*.5+h*.42; a=np.linspace(0,2*np.pi,9)[:-1]; c_=('boomyellow','ringorange','cleanwhite','honeypanel')[int(k.integers(4))]; g.add(put_(W,np.c_[s+h*.30*np.cos(a),np.full(8,y-.014),z+h*.30*np.sin(a)]),[list(range(8))],None,I[c_ if c_!=m else 'maroon'],.5)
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
WARE=('jeon','gimbap','tteok','sundae','banchan','salad','basins','sweets')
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
# ---------------------------------------------------------------- what stands on, under and over the counters of a lane
def card(m,W,x,z,w,h,rnd,y=0.,mat='laneprint',word=0):
    """printed sheet on the plane y of W, its middle at x, z. Its texture coordinates carry how wide it is for its height, in sixteenths, so that the words fit it; rnd picks colours and layout. word: on a carton, which of GOODS in lettering.py stands on it, from 1; 0 leaves it to chance"""
    a=min(126,max(1,round(16*w/h))); o=8*word; u=a/16; quad(m,put_(W,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)]),mat,[(o,a+.01),(o+u,a+.01),(o+u,a+.99),(o,a+.99)],rnd)
def steeltop(m,W,x0,x1,y0,y1,z,lip=.065):
    """counter top of sheet steel: flat, the edge towards y0 rolled over and turned down"""
    P=[(y1,z),(y0+.022,z),(y0+.006,z-.008),(y0,z-.024),(y0,z-lip),(y0+.030,z-lip)]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(A_(P),axis=0).T))]
    for (ya,za),(yb,zb),la,lb in zip(P[:-1],P[1:],l[:-1],l[1:]): quad(m,put_(W,[(x0,yb,zb),(x1,yb,zb),(x1,ya,za),(x0,ya,za)]),'lanesteel',[(x0,lb),(x1,lb),(x1,la),(x0,la)],.5)
    for x,f in((x0,1),(x1,-1)): V=[(x,y1,z),(x,y0+.01,z),(x,y0,z-lip),(x,y1,z-lip)]; quad(m,put_(W,V if f>0 else V[::-1]),'lanesteel')
def nest(m,x,y,z,r,n,mat='lanepot',step=.030,k=14,tilt=None):
    """bowls set into one another, the rim of each showing above the next"""
    for j in range(n): q=z+step*j; turned(m,[(.50*r,q),(.80*r,q+.34*r),(r,q+.66*r),(1.03*r,q+.68*r),(.97*r,q+.66*r)]+([(.74*r,q+.30*r),(.42*r,q+.08*r),(0,q+.06*r)] if j==n-1 else []),k,mat,c=(x,y,0),rnd=.3+.4*(j%2),T_=None)
def plates(m,x,y,z,r,n,mat='ricewhite',k=14): [turned(m,[(.55*r,z+.011*j),(r,z+.011*j+.010),(r,z+.011*j+.014)]+([(.62*r,z+.011*j+.007),(0,z+.011*j+.007)] if j==n-1 else []),k,mat if j%5 else 'packcream',c=(x,y,0)) for j in range(n)]
def cups(m,x,y,z,r,n,mat,k=10): [turned(m,[(.80*r,z+.016*j),(r,z+.016*j+.05),(1.05*r,z+.016*j+.052),(.96*r,z+.016*j+.052)],k,mat,c=(x,y,0),rnd=.3+.4*(j%2)) for j in range(n)]; turned(m,[(.96*r,z+.016*n+.036),(.7*r,z+.016*n-.01),(0,z+.016*n-.01)],k,'laneshade',c=(x,y,0))
def sack(m,x,y,z,a,b,h,mat,k,n=11):
    """tied bag or bundle in a soft heap"""
    dome(m,(x,y,z),a,b,h*.86,mat,k,n,4,.26); turned(m,[(.16*a,z+h*.80),(.10*a,z+h*.90),(.24*a,z+h*1.08),(0,z+h*1.0)],7,mat,c=(x,y,0))
def carton(m,x,y,z,w,d,h,rnd=.5,mat='lanecard',W=E4,word=0):
    """box standing at x, y, z with a word on each of its four sides"""
    X=W@T((x,y,z)); [card(m,X@T(rz=q*np.pi/2),0,h/2,(w,d)[q%2],h,rnd,-(d,w)[q%2]/2,mat,word) for q in range(4)]; quad(m,put_(X,[(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h)]),mat,[(0,0),(w,0),(w,d),(0,d)],rnd)
def tongs(m,p,q): p,q=A_(p),A_(q); v=np.cross(q-p,UP); v/=np.linalg.norm(v); [rod(m,p,q+v*e*.026,.0045,'lanepot',4) for e in(-1,1)]
def kit(n,k):
    """one small group of things, front towards -y. k_: on a counter, c_: on the cook's table, f_: .9 m of the front of a counter, h_: hanging, sp_: a metre of stock on a shelf"""
    m=M(); O=np.eye(4)
    if n=='k_cond':   # sauces, salt and sticks in a tray
        dish(m,0,0,0,.34,.17,.022,'lanepot'); bottle(m,-.13,.19,.027,'gatebrown','packred',10,.02); bottle(m,-.07,.17,.024,'packred','ricewhite',10,-.03); turned(m,[(.034,.006),(.036,.075),(.038,.078),(.020,.092),(.009,.096),(.011,.108),(0,.112)],12,'lanepot',c=(.005,.01,0)); turned(m,[(.034,.006),(.036,.12),(.031,.12),(.030,.06),(0,.06)],12,'lanewood',c=(.10,.0,0))
        for _ in range(11): u,v=k.uniform(-.018,.018,2); rod(m,(.10+u,v,.05),(.10+u*2.0,v*2.0,.215+k.uniform(-.02,.02)),.0032,'lanepot' if k.random()<.7 else 'kraftboard',3)
    elif n=='k_bowls': nest(m,-.10,.02,0,.088,6); nest(m,.10,-.01,0,.080,3); turned(m,[(.3*.09,.168),(.06,.185),(.088,.222),(.083,.222),(.052,.188),(0,.186)],14,'lanepot',c=(-.10,.02,.0))
    elif n=='k_plates': plates(m,-.09,0,0,.085,15); plates(m,.09,.01,0,.075,9,'packcream'); bowl(m,.09,.01,.108,.06,True,'sauceglow',12)
    elif n=='k_cups': cups(m,-.09,.02,0,.036,9,'lanepot'); cups(m,0,.0,0,.036,12,'lanepot'); cups(m,.09,.02,0,.036,7,'ricewhite'); cups(m,.05,-.055,0,.030,5,'packcream')
    elif n=='k_tissue':
        bx(m,(-.05,0,.045),(.23,.12,.09),'lanepack',None,.42); [quad(m,A_([(-.10,-.03+.05*e,.09),(.0,-.03+.05*e,.09),(.01,.0+.03*e,.15),(-.09,.01,.145)])[::f],'ricewhite') for e in(0,1) for f in(1,-1)]; turned(m,[(.052,0),(.052,.11),(.052,.11),(.019,.11),(.019,.09),(0,.09)],14,'ricewhite',c=(.13,.0,0))
    elif n=='k_sign':   # price card standing in its holder, a dish of pepper paste beside it
        W=T((0,.01,0),rx=-.16); card(m,W,-.02,.135,.25,.21,.1,-.006); card(m,W@T(rz=np.pi),.02,.135,.25,.21,.1,-.006); bx(m,(-.02,0,.135),(.26,.008,.22),'ricewhite',W); bx(m,(-.02,.02,.012),(.20,.09,.024),'lanepot'); bowl(m,.165,-.01,0,.045,True,'sauceglow',12)
    elif n=='k_board':   # chopping board, knife and what is being cut
        bx(m,(0,0,.014),(.42,.24,.028),'packcream'); [turned(m,[(0,0),(.026,0),(.026,0),(.026,.012),(.026,.012),(0,.012)],9,['liverbrown']*2+['bloodsausage']*3,T_=T((-.15+.026*i,-.02+.02*(i%2),.045),ry=.9)) for i in range(8)]; bx(m,(.13,.0,.031),(.045,.17,.004),'lanepot',T(rz=.4)); bx(m,(.10,.13,.036),(.026,.10,.018),'blackmetal',T(rz=.4)); dome(m,(-.12,.08,.028),.07,.035,.035,'herbgreen',k,10,3,.3)
    elif n=='k_foil':   # tray lined with foil, fried pieces, tongs across it
        dish(m,0,0,0,.40,.25,.035,'lanefoil'); [cake(m,-.12+.11*(i%3),-.045+.09*(i//3),.020+.004*i,.058,.018,'lanejeon',11) for i in range(6)]; tongs(m,(.20,-.10,.075),(-.03,.02,.05))
    elif n=='k_sauce': [turned(m,[(.030,0),(.032,.11),(.014,.135),(.010,.165),(.004,.18),(0,.18)],11,c,c=(x,y,0)) for x,y,c in((-.12,0,'packred'),(-.05,.02,'packyellow'),(.02,-.01,'packcream'))]; bowl(m,.12,0,0,.058,True,'soupcream',13)
    elif n=='k_pans': [turned(m,[(.11,.0),(.135,.05),(.142,.052),(.128,.045),(.105,.012),(0,.012)],16,'lanepot',c=(-.06,0,.052*j)) for j in range(2)]; stick(m,(.06,-.01,.085),(.25,-.05,.10),.010,'blackmetal',6); turned(m,[(.02,.062),(.07,.074),(0,.10)],12,'friedgold',c=(-.06,0,0))
    elif n=='c_pots': pot(m,-.10,0,0,.17,.25,True); nest(m,-.10,0,.33,.10,2); pot(m,.20,.03,0,.11,.20,True,False)
    elif n=='c_oil': carton(m,-.12,0,0,.22,.22,.34,.50,'lanepack',word=5); turned(m,[(.03,.34),(.03,.36),(0,.36)],8,'packred',c=(-.06,-.05,0)); bottle(m,.07,.30,.045,'mutewhite','packblue',10,.03); bottle(m,.16,.27,.040,'packyellow','packred',10,-.04); sack(m,.13,.10,0,.09,.07,.20,'mutewhite',k)
    elif n=='c_boxes': carton(m,-.07,0,0,.38,.30,.24,.2); carton(m,-.04,.01,.24,.34,.27,.19,.7); carton(m,-.05,.0,.43,.28,.20,.07,.8,'lanepack',word=1); sack(m,.19,-.02,0,.09,.11,.19,'mutewhite',k)
    elif n=='c_basins': [basin(m,-.08,0,.045*j,.17,.11,('packred','lanepot','packblue')[j%3],16) for j in range(4)]; dome(m,(-.08,0,.19),.14,.14,.08,'herbgreen',k,12,3,.25); bx(m,(.17,.02,.10),(.16,.24,.20),'lanepot'); [stick(m,(.14+.03*i,.02,.18),(.12+.05*i,.05,.40),.008,'lanewood' if i%2 else 'lanepot',5) for i in range(3)]
    elif n=='c_cooker': turned(m,[(.15,0),(.165,.03),(.165,.22),(.165,.22),(.17,.225),(.17,.25),(.13,.30),(.04,.315),(0,.315)],16,['gatebrown','packred','packred','lanepot','lanepot','packred','packred','gatebrown'],c=(-.08,0,0)); plates(m,.18,0,0,.085,18); nest(m,.18,0,.21,.075,2)
    elif n=='c_bundle': sack(m,-.12,0,0,.16,.14,.26,'lanetarp',k,13); sack(m,.13,.02,0,.13,.13,.20,'packgreen',k,12); bx(m,(.05,-.10,.05),(.30,.12,.10),'packblue')
    elif n[:2]=='f_':
        quad(m,[(-.45,.13,0),(.45,.13,0),(.45,.13,.16),(-.45,.13,.16)],'laneshade'); [rod(m,(x,.03,0),(x,.03,.14),.018,'lanepot',5) for x in(-.41,.41)]
        if n=='f_open':
            quad(m,[(-.45,.34,.13),(.45,.34,.13),(.45,.34,.84),(-.45,.34,.84)],'laneshade'); [bx(m,(x,.17,.48),(.02,.34,.70),'lanesteel') for x in(-.44,.44)]; [bx(m,(0,.17,z),(.88,.34,.02),'lanesteel') for z in(.14,.47)]
            basin(m,-.24,.14,.15,.15,.13,'packblue',13); carton(m,.17,.16,.15,.34,.26,.22,.4); sack(m,-.22,.16,.48,.17,.13,.22,'mutewhite',k); basin(m,.12,.13,.48,.13,.09,'packred',12); bottle(m,.31,.24,.035,'packgreen','ricewhite',9,.12); m.v[-1][:,2]+=.48
        else:
            quad(m,[(-.45,0,.13),(.45,0,.13),(.45,0,.84),(-.45,0,.84)],'lanesteel',[(0,0),(.9,0),(.9,.71),(0,.71)],.5); quad(m,[(-.45,.13,.13),(.45,.13,.13),(.45,0,.13),(-.45,0,.13)],'laneshade'); bx(m,(0,-.006,.145),(.9,.014,.03),'lanesteel')
            if n=='f_print': card(m,O,.0,.41,.80,.47,.3,-.010); [bx(m,(x,-.013,z),(.07,.004,.030),'packcream',T(ry=0)) for x in(-.38,.38) for z in(.632,.188)]
            elif n=='f_menu': card(m,O,-.23,.415,.38,.46,.6,-.010); card(m,O,.21,.495,.40,.30,.9,-.010)
            elif n in('f_cloth','f_sheet'):
                x=np.linspace(-.45,.45,25); f=lambda q:.016*np.sin(x*31+q)+.010*np.sin(x*57+2*q); G=np.stack([np.c_[x,-.030+f(0)*e-(.02 if e>.5 else 0),np.full(25,z)+.012*np.sin(x*9)*(e>.9)] for z,e in((.82,.25),(.55,.8),(.22,1.))],1); grid(m,G[:,::-1],I['lanetarp' if n=='f_sheet' else 'mutenavy'],smooth=True,rnd=.5); rod(m,(-.45,-.03,.815),(.45,-.03,.815),.008,'lanepot',4)
    elif n=='h_fan':   # fan in a wire cage on an arm, looking towards -y and a little down
        W=T((0,-.16,-.10),rx=.28); R=.20
        for y,rr in((-.05,R),(.03,R),(-.075,R*.55)): a=np.linspace(0,2*np.pi,15); Q=put_(W,np.c_[rr*np.cos(a),np.full(15,y),rr*np.sin(a)]); [rod(m,p,q,.0055,'mutewhite',3) for p,q in zip(Q[:-1],Q[1:])]
        for a in np.linspace(0,2*np.pi,17)[:-1]: Q=put_(W,[(.03*np.cos(a),-.085,.03*np.sin(a)),(R*.55*np.cos(a),-.075,R*.55*np.sin(a)),(R*np.cos(a),-.05,R*np.sin(a)),(R*np.cos(a),.03,R*np.sin(a))]); [rod(m,p,q,.0028,'mutewhite',3) for p,q in zip(Q[:-1],Q[1:])]
        for a in(0,2.09,4.19): P=[(.02,-.01,-.02),(.15,-.045,-.055),(.165,.01,.06),(.02,.005,.03)]; c,s=np.cos(a),np.sin(a); twin(m,put_(W,[(x*c-z*s,y,x*s+z*c) for x,y,z in P]),'muteblue')
        turned(m,[(0,0),(.055,.01),(.06,.11),(.04,.15),(0,.155)],11,'mutewhite',T_=W@T((0,.0,0),rx=-np.pi/2)); rod(m,put_(W,(0,.13,0)),(0,0,0),.016,'postgrey',5)
    elif n=='h_hood':   # hood of sheet wrapped in foil over a griddle, its pipe goes up through the cloth
        turned(m,[(.36,0),(.37,.05),(.10,.34),(.085,.36),(.085,.95)],18,'lanefoil'); turned(m,[(.085,.36),(.10,.34),(.345,.05),(.36,0)],18,'laneshade')
    elif n=='h_wires':   # cords tied along a pole, a box with a plug
        for j in range(4):
            x=np.linspace(-1.35,1.35,10); z=-.03-.045*j*np.abs(np.sin(x*(2.1+.5*j)+j)); Q=np.c_[x,.02*j+.012*np.sin(x*7+j),z]; [rod(m,p,q,.0062,'blackmetal' if j%3 else 'mutewhite',3) for p,q in zip(Q[:-1],Q[1:])]
        bx(m,(.55,-.01,-.20),(.11,.05,.18),'mutewhite'); rod(m,(.55,0,-.11),(.50,0,-.02),.006,'blackmetal',3); bx(m,(-.62,-.01,-.13),(.24,.035,.05),'mutewhite'); [bx(m,(-.70+.07*i,-.032,-.13),(.04,.03,.035),'blackmetal') for i in range(3)]
    elif n=='h_bags':   # clear bags and a roll of paper on hooks
        [sack(m,x,0,-.34-.03*i,.065,.045,.26,c,k,9) for i,(x,c) in enumerate(((-.17,'mutewhite'),(-.02,'lanetarp'),(.13,'packblue')))]; turned(m,[(0,0),(.055,0),(.055,0),(.055,.11),(.055,.11),(0,.11)],12,'ricewhite',T_=T((.24,.0,-.16),ry=np.pi/2)); rod(m,(-.26,0,-.01),(.38,0,-.01),.007,'lanepot',4)
    elif n=='h_menu': card(m,O,0,-.30,.62,.46,.2,-.012); card(m,T(rz=np.pi),0,-.30,.62,.46,.2,-.012); bx(m,(0,0,-.30),(.64,.018,.48),'mutewhite'); [rod(m,(x,0,-.07),(x,0,.02),.004,'blackmetal',3) for x in(-.25,.25)]
    elif n=='h_strip': card(m,O,0,-.42,.24,.78,.5,-.008); card(m,T(rz=np.pi),0,-.42,.24,.78,.5,-.008); rod(m,(-.13,0,-.03),(.13,0,-.03),.007,'lanewood',4)
    elif n[:3]=='sp_':   # a metre of shelf packed with goods in printed wrappers, two deep in places
        x=-.5; w=0.
        if int(n[3:])>3:   # cartons, tubs and tied bags in place of packets
            while x<.44: j=int(k.integers(4)); w=min((.30,.24,.20,.26)[j],.5-x); u=x+w/2; h=k.uniform(.16,.24); carton(m,u,0,0,w*.97,.22,h,float(k.random()),'lanecrate' if j else 'lanestock') if j<2 else basin(m,u,0,0,w*.46,.13,('packblue','packgreen')[j%2],9) if j==2 else sack(m,u,0,0,w*.48,.11,.19,'lanestock',k,8); x+=w+.01
            return m
        while x<.46:
            j=int(k.integers(5)); c=float(k.random()); w=(.125,.075,.085,.16,.10)[j]; q=min(int(k.integers(2,5)),max(1,int((.5-x)/w)))
            for i in range(q):
                u=x+w*(i+.5); rr=(c+.004*i)%1.
                if u+w/2>.52: break
                if j==0: bag(m,u,w*.97,.21,'lanestock',.055,'lanestock',rr)
                elif j==1: turned(m,[(.032,0),(.034,.14),(.013,.19),(.013,.20),(.016,.20),(.016,.225),(0,.225)],9,['lanestock','lanestock','lanestock','packred','packred','packred'],c=(u,0,0),rnd=rr)
                elif j==2: [turned(m,[(.039,.105*s),(.039,.105*s+.10),(0,.105*s+.10)],10,['lanestock','lanepot'],c=(u,0,0),rnd=(rr+.3*s)%1) for s in(0,1)]
                elif j==3: [carton(m,u+k.uniform(-.006,.006),0,.07*s,w*.96,.13,.066,(rr+.23*(s%2))%1,'lanestock') for s in range(3)]
                else: carton(m,u,0,0,w*.95,.12,.23,rr,'lanestock')
            x+=w*q+.006
    elif n=='w_packs':   # open carton of sweets
        dish(m,0,0,0,.45,.48,.10,'lanecard'); [bx(m,(-.165+.066*i+k.uniform(-.006,.006),-.15+.15*j,.10+.02*k.random()),(.060,.135,.055),'lanepack',T((0,0,0),rz=k.uniform(-.06,.06)),float(k.random())) for i in range(6) for j in range(3)]
    return m
def inlane(m): # the same things in the paints of the lane
    S={I[a]:I[b] for a,b in dict(friedgold='lanejeon',friedbrown='lanejeon',stallsteel='lanepot').items()}; m.mat=[S.get(x,x) for x in m.mat]; return m
class Shop:
    """things that stand in a street many times over: each is built once and set down where it is wanted"""
    def __init__(s,S): s.S=S; s.at={}
    def put(s,name,W): s.at.setdefault(name,[]).append(W)
    def done(s):
        for n,v in s.at.items(): s.S.lib[n]=('m',lampkind() if n=='lamp' else shelfrow(int(n[2:])) if n[:2]=='sh' else ware(n[2:]) if n[:2]=='w_' and n!='w_packs' else inlane(ware(n[2:])) if n[:2]=='l_' else kit(n,np.random.default_rng(sum(map(ord,n))))); s.S.put(n,v)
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
                for e in range(m): u=x-h/2+h*(e+.5)/m; bx(g,(u,y,z+.05),(h/m*.92,.35,.10),c(('packblue','packred','ricewhite','kraftboard')),W) if not fine else K.put('w_'+c(('basins','sweets','sweets','salad')),W@T((u,y,z+.004),s=(h/m/.47,.76,1.))); fine or knoll(g,W,u,y,z+.09,h/m*.40,.15,k.uniform(.08,.16),c(HEAPS),k)
        if not fine: continue
        for z in(1.42,1.80,2.16):   # shelf behind
            bx(g,(x,-.10,z-.02),(h,.20,.03),'agedpanel',W)
            if q<.52 or q>=.72: m=max(1,int(round(h/1.1))); [K.put(f'sh{int(k.integers(5))}',W@T((x-h/2+h*(e+.5)/m,-.115,z),s=(h/m*.98,1.,1.))) for e in range(m) if k.random()<.93]
        u=x-h/2
        while u<x+h/2-.35:
            b_=k.uniform(.36,.8); b_=min(b_,x+h/2-u); m_,ink=(('signwhite','signblack'),('signyellow','signred'),('signwhite','signred'),('signred','signwhite'))[int(k.integers(4))]; k.random()<.78 and menu(g,W,u+b_/2,low-.38-k.uniform(0,.08),b_*.94,k.uniform(.34,.52),m_,ink,k); u+=b_
FRONTS=('f_steel','f_print','f_menu','f_sheet','f_cloth','f_open')
ONTOP=('k_cond','k_cups','k_sign','k_sauce','k_tissue','k_bowls','k_plates','k_foil','k_board')
BEHIND=('c_pots','c_oil','c_boxes','c_basins','c_cooker','c_bundle','k_bowls','k_plates','k_pans')
def laneshop(g,W,L,low,fine,r,K,deep=1.05,unit=3.5):
    """shops of a food street seen from the lane: each a dark room with a wall of goods at its back, a steel counter in front whose face is sheet metal, printed vinyl or a curtain, price sheets hung over it. deep: how far back the room goes"""
    n=max(1,int(round(L/unit))); w=L/n; pane(g,W,0,L,0,low,'laneshade',y=deep); quad(g,put_(W,[(0,deep,low-.02),(L,deep,low-.02),(L,0,low-.02),(0,0,low-.02)]),'laneshade'); quad(g,put_(W,[(0,0,.05),(L,0,.05),(L,deep,.05),(0,deep,.05)]),'laneshade')
    for i in range(n+1): x=min(max(w*i,.10),L-.10); bx(g,(x,deep/2,low/2),(.07,deep,low),'laneshade',W); bx(g,(x,-.05,low/2),(.13,.16,low),'postgrey',W)
    for i in range(n):
        x=w*(i+.5); k=np.random.default_rng(r.integers(1<<30)); q=k.random(); h=w-.42; c=lambda s:s[int(k.integers(len(s)))]; x0=x-h/2
        if q<.07: [bx(g,(x,-.02,low*.9*(j+.5)/(8 if fine else 1)),(h+.2,.05,low*.9/(8 if fine else 1)*.93),'sheetgrey',W) for j in range(8 if fine else 1)]; continue
        if not fine:
            bx(g,(x,-.36,.42),(h,.60,.80),'lanesteel',W); [pane(g,W,x0+h*(e+.1)/3,x0+h*(e+.9)/3,.90,1.06,c(HEAPS),y=-.60) for e in range(3)]; [pane(g,W,x0,x0+h,z,z+.2,'lanepack',y=deep-.1,rnd=float(k.random()),cell=(1,4)) for z in(.95,1.4,1.85)]; [card(g,W,x0+h*(e+.5)/3,low-.45,h*.28,.5,float(k.random()),-.30) for e in range(3)]; continue
        m=max(1,int(round(h/1.05)))
        for z in(.90,1.18,1.46,1.74,2.02,2.30):   # goods up the back wall
            bx(g,(x,deep-.15,z-.015),(h+.3,.28,.022),'lanewood',W); [K.put(f'sp_{int(k.integers(7))}',W@T((x0+h*(e+.5)/m,deep-.17,z),s=(h/m,1.,1.))) for e in range(m) if k.random()<.95]
        if q<.72:   # counter of sheet steel
            f=max(1,int(round(h/.92))); s=h/f/.90; steeltop(g,W,x0,x0+h,-.74,-.06,.875); quad(g,put_(W,[(x0,-.06,0),(x0+h,-.06,0),(x0+h,-.06,.81),(x0,-.06,.81)][::-1]),'laneshade'); [quad(g,put_(W,[(v,-.70,.12),(v,-.06,.12),(v,-.06,.82),(v,-.70,.82)][::o]),'lanesteel') for v,o in((x0,-1),(x0+h,1))]
            [K.put(FRONTS[int(k.choice(6,p=(.30,.22,.22,.07,.05,.14)))],W@T((x0+h*(e+.5)/f,-.70,0),s=(s,1.,1.))) for e in range(f)]; u=x0+.02; goods=[c(WARE[:6]) for _ in range(3)]; e=0
            while u<x0+h-.40:
                if k.random()<.62: K.put('l_'+goods[min(2,int((u-x0)/h*3))],W@T((u+.24,-.44,.875+.035*(e%2)))); u+=.49
                else: K.put(c(ONTOP),W@T((u+.20,-.58+k.uniform(-.02,.03),.875),rz=k.uniform(-.2,.2))); K.put(c(BEHIND),W@T((u+.20,-.24,.875),s=.82)); u+=.43
                e+=1
        elif q<.86:   # drinks behind glass beside a stack of cartons
            m2=2; bw=h*.62/m2
            for e in range(m2):
                u=x0+bw*(e+.5); bx(g,(u,-.24,.98),(bw*.96,.44,1.96),'packcream',W); pane(g,W,u-bw*.42,u+bw*.42,.24,1.72,'laneshade',y=-.465); card(g,W,u,1.84,bw*.9,.20,float(k.random()),-.467)
                for z in(.26,.62,.98,1.34): bx(g,(u,-.475,z-.01),(bw*.82,.07,.015),'lanepot',W); K.put(f'sh{int(k.integers(5,8))}',W@T((u,-.505,z),s=(bw*.82,.62,1.)))
            z=0.
            while z<1.5: d=float(k.uniform(.22,.33)); carton(g,x+h*.33+k.uniform(-.05,.05),-.34+k.uniform(-.04,.04),z,h*.30,.46,d-.006,float(k.random()),W=W); z+=d
        else:   # crates in two steps
            for y,z in((-.20,.74),(-.60,.38)):
                bx(g,(x,y,z/2),(h,.38,z),'lanewood',W); m2=int(h/.46); [K.put('w_'+c(('basins','packs','packs','packs','salad')),W@T((x0+h*(e+.5)/m2,y,z+.004),rx=.0,s=(h/m2/.47,.78,1.))) for e in range(m2)]
        u=x0+.04   # price sheets under the name board, a second row hung lower here and there
        while u<x0+h-.30: b_=min(float(k.uniform(.34,.86)),x0+h-u); d=float(k.uniform(.34,.56)); k.random()<.86 and card(g,W,u+b_/2,low-.14-d/2,b_*.95,d,float(k.random()),-.30-.02*(len(g.f)%2)); u+=b_
        for _ in range(2):
            v=x0+h*k.uniform(.1,.9); K.put(c(('h_bags','h_strip','h_bags','h_menu')),W@T((v,-.42,low-.12)))
        K.put('h_wires',W@T((x,-.50,low+.02)))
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
            p,q=a+u*s0+o*1.03,a+u*s1+o*1.03; p,q=(p,q) if e>0 else (q,p); W=wall_(p,q); l=s1-s0; laneshop(g,W,l,low,fine,np.random.default_rng(r.integers(1<<30)),K,min(D-.12,1.05)); signs(g,W,l,low+.58,1.12,fine,np.random.default_rng(r.integers(1<<30)),wd)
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
    if fine:   # slack cords from one side to the other
        k=np.random.default_rng(seed+90)
        for s in np.arange(2.3,L-1.,2.7):
            X=np.linspace(-w/2+.05,w/2-.05,9); d=k.uniform(.25,.75); z=low+1.9+k.uniform(-.3,.5); pts=[a+u*(s+k.uniform(-.02,.02)+x*.10)+n*x+UP*(z-d*(1-(2*x/w)**2)) for x in X]; [rod(g,p,q,.0085,'blackmetal',3) for p,q in zip(pts[:-1],pts[1:])]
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
    """2.7 m of an island of food counters: the cook stands in the middle between two steel counters, wooden benches run along the lanes, sheets of clear plastic patched with cardboard hang over it on a frame of thin pipe. v says what is cooked; what changes from stall to stall is set down by foodrow"""
    m=M(); r=np.random.default_rng(v*17+3); L=2.7; kinds=('jeon','gimbap','sundae','noodle','bibim','raw')
    for s in(-1,1):
        W=T(rz=0 if s<0 else np.pi); x0,x1=-L/2+.01,L/2-.01
        if fine:
            steeltop(m,W,x0,x1,-1.45,-.67,.89); quad(m,put_(W,[(x1,-.70,.10),(x0,-.70,.10),(x0,-.70,.84),(x1,-.70,.84)]),'laneshade'); [quad(m,put_(W,[(x,-1.24,.12),(x,-.70,.12),(x,-.70,.84),(x,-1.24,.84)][::o]),'lanesteel') for x,o in((x0,-1),(x1,1))]; quad(m,put_(W,[(x0,-1.45,.83),(x0,-.67,.83),(x1,-.67,.83),(x1,-1.45,.83)]),'laneshade')
            bx(m,(0,-1.64,.452),(L*.97,.29,.042),'lanewood',W); [bx(m,(x,-1.64,.21),(.05,.24,.42),'lanewood',W) for x in(-1.2,0,1.2)]; bx(m,(0,-1.64,.16),(L*.9,.05,.05),'lanewood',W)
        else: bx(m,(0,-.98,.42),(L*.985,.56,.80),'lanesteel',W); bx(m,(0,-1.06,.865),(L*.985,.78,.05),'lanesteel',W); bx(m,(0,-1.64,.45),(L*.96,.30,.05),'lanewood',W)
        k=kinds[(v+(3 if s>0 else 0))%6]; z=.89
        if k=='jeon':
            if fine: bx(m,(-.62,s*.95,z+.008),(1.24,.50,.014),'lanefoil')
            bx(m,(-.62,s*.94,z+.03),(1.12,.44,.06),'blackmetal'); [cake(m,-.98+.35*(i%3),s*(.84+.21*(i//3)),z+.058,.112,.024,'friedgold' if i%3 else 'friedbrown',20 if fine else 5) for i in range(6 if fine else 2)]
            for i,(x,n) in enumerate(((.25,7),(.60,5),(.96,8))): [cake(m,x+r.uniform(-.02,.02),s*.92+r.uniform(-.02,.02),z+.030*j,.135,.030,'friedbrown' if (i+j)%3==0 else 'friedgold',18) for j in range(n)] if fine else heap(m,x,s*.92,z,'friedgold',.135,.24,5)
        elif k=='gimbap':
            if fine: bx(m,(-.66,s*.92,z+.006),(1.04,.44,.010),'lanefoil'); [rollpile(m,x,s*.92-.15,z+.01,.30,.030,(5,4,3),r) for x in(-1.0,-.66,-.32)]; redpan(m,.42,s*.92,z,.56,.42,r,26); pan(m,1.02,s*.92,z,.20,'friedgold',fine)
            else: [rod(m,(x-.14,s*.95+(j-.5)*.055,z+.03),(x+.14,s*.95+(j-.5)*.055,z+.03),.027,'laverblack',6) for x in(-1.0,-.62,-.24) for j in range(2)]; pan(m,.42,s*.95,z,.27,'sauceglow',fine); pan(m,.98,s*.95,z,.20,'friedgold',fine)
        elif k=='sundae':
            if fine: dish(m,-.66,s*.92,z,.95,.44,.05,'lanefoil'); [coil(m,(x,s*.92,z+zz),R,.034,'bloodsausage',20,8) for x in(-.90,-.46) for R,zz in((.155,.05),(.084,.05),(.120,.108),(.050,.108))]
            else: [rod(m,(-.95+.3*i,s*.95-.17,z+.05),(-.92+.3*i,s*.95+.17,z+.06),.042,'bloodsausage',4) for i in range(3)]
            pan(m,.10,s*.92,z,.19,'liverbrown',fine); pan(m,.54,s*.92,z,.20,'sauceglow',fine); pot(m,.98,s*.90,z,.19,.26,fine,False)
        elif k=='noodle': pot(m,-.92,s*.90,z,.21,.32,fine); pot(m,-.45,s*.90,z,.20,.28,fine,False); pan(m,.0,s*.93,z,.18,'ricewhite',fine,.07); pan(m,.42,s*.93,z,.17,'packcream',fine,.07); [nest(m,x,s*y,z,.10,c_) for x,y,c_ in((.78,.84,7),(1.02,.86,5),(.90,1.06,4))] if fine else turned(m,[(.14,0),(.14,.26),(0,.26)],5,'lanepot',c=(.9,s*.92,z))
        elif k=='bibim': [pan(m,x,s*(.80+.25*(i%2)),z,.155,c,fine,.08) for i,(x,c) in enumerate(zip(np.linspace(-1.12,1.12,9),('herbgreen','ricewhite','friedgold','liverbrown','herbgreen','sauceglow','packyellow','herbgreen','ricewhite')))]
        else: bx(m,(-.3,s*.93,z+.05),(1.7,.46,.10),'mutewhite'); [dome(m,(x,s*.93,z+.10),.15,.15,.085,c,r,16,4,.14) if fine else heap(m,x,s*.93,z+.10,c,.14,.09) for x,c in((-.95,'packred'),(-.6,'packcream'),(-.2,'ricewhite'),(.2,'liverbrown'))]; pan(m,.9,s*.93,z,.19,'herbgreen',fine)
    if fine:   # the cook's table: a cabinet with a shelf of darkness under it
        steeltop(m,np.eye(4),-1.22,1.22,-.28,.28,.66,.05); [bx(m,(x,0,.33),(.045,.50,.62),'lanesteel') for x in(-1.2,-.4,.4,1.2)]; bx(m,(0,0,.12),(2.4,.5,.03),'lanesteel'); bx(m,(0,.0,.40),(2.38,.02,.50),'laneshade'); [carton(m,x,y,.135,.55,.20,.30,q) for x,y,q in((-.8,-.14,.2),(.05,-.14,.6),(.8,.14,.4),(-.05,.14,.8))]; basin(m,.82,-.14,.135,.16,.20,'packblue',14); basin(m,-.8,.14,.135,.16,.20,'packred',14)
    else: bx(m,(0,0,.40),(2.4,.5,.80),'lanecard')
    for y in(-1.18,1.18): rod(m,(0,y,0),(0,y,2.42),.024,'lanepot',8 if fine else 3)
    for x in((-L/2,0,L/2) if fine else (0,)): rod(m,(x,-1.48,2.42),(x,1.48,2.42),.018,'lanepot',5 if fine else 3)
    [rod(m,(-L/2,y,2.42),(L/2,y,2.42),.016,'lanepot',4 if fine else 3) for y in((-1.48,-1.18,-.4,.4,1.18,1.48) if fine else (-1.18,1.18))]
    nx,ny=(12,13) if fine else (2,3); X=np.linspace(-L/2,L/2,nx); Y=np.linspace(-1.60,1.60,ny); hang=lambda x,y:2.445+.14*(1-(y/1.6)**2)+((-.050*abs(np.sin((x+L/2)*np.pi/.675))*abs(np.cos(y*np.pi/.8))+.016*np.sin(x*9+y*5+v)) if fine else 0); P=A_([[(x,y,hang(x,y)) for y in Y] for x in X]); grid(m,P,I['lanetarp'],smooth=True,rnd=.5); grid(m,P-[0,0,.035],I['lanetarp'],smooth=True,rnd=.5,flip=True)
    if fine:
        for s in(-1,1):   # its edge hangs over the pipe in an uneven fringe
            x=np.linspace(-L/2,L/2,19); d=.13+.05*np.sin(x*5+v)+.05*r.random(19); G=np.stack([np.c_[x,np.full(19,s*1.60),[hang(a_,s*1.6) for a_ in x]],np.c_[x,s*(1.60+.03*np.sin(x*11)),2.445-d]],1); grid(m,G,I['lanetarp'],smooth=True,rnd=.5); grid(m,G,I['lanetarp'],smooth=True,rnd=.5,flip=True)
        for i in range(2+v%2):   # cardboard pushed up under the cloth
            x,y=(-.72,.55,.0)[i]+r.uniform(-.1,.1),(.85,-.80,.1)[i]+r.uniform(-.15,.15); w,d=r.uniform(.75,1.05),r.uniform(.55,.75); z=2.405; e=.03*r.uniform(-1,1); quad(m,[(x-w/2,y+d/2,z+e),(x+w/2,y+d/2,z),(x+w/2,y-d/2,z-e),(x-w/2,y-d/2,z)],'lanecard',[(0,0),(w,0),(w,d),(0,d)],r.random())
    for x in((-.9,0,.9) if fine else (0,)):
        for s in(-1,1): zb=1.92+.06*((int(x*10)+v)%3); lamp(m,(x,s*1.02,zb),16,2.24-zb) if fine else turned(m,[(0,-.11),(.095,0),(.035,.13)],5,'hotbulb',c=(x,s*1.02,zb))
    if fine:
        for s,t in((-1,FOOD[(v*3)%16]),(1,FOOD[(v*3+5)%16])): W=T((.1,s*1.24,2.20),rz=0 if s<0 else np.pi); mt,ink=(('signgreen','signwhite'),('signwhite','signred'),('signwhite','signblack'))[(v+(s>0))%3]; bx(m,(0,0,0),(1.25,.03,.42),mt,W); [flat(m,X,t,0,0,min(.30,1.1/len(t)),ink,y=-.02,t=.14) for X in(W,W@T(rz=np.pi))]
        s=1 if v%2 else -1; W=T((-.98,s*1.25,2.02),rz=0 if s<0 else np.pi); bx(m,(0,0,0),(.26,.02,.80),'signyellow',W); [flat(m,X,('칼국수','수제비','비빔밥','빈대떡','떡볶이','모듬전')[v%6],0,0,.172,'signblack',y=-.014,t=.125,wide=1.08,up=True,pitch=1.42) for X in(W,W@T(rz=np.pi))]
        if 'jeon' in(kinds[v%6],kinds[(v+3)%6]): h_=M(); h_.merge(kit('h_hood',r)); s=-1 if kinds[v%6]=='jeon' else 1; m.merge(h_,T((-.62,s*.90,1.72)))
    return inlane(m)
def setout(K,X,k):
    """what stands about one counter: the fronts, small things along the lane side, pots and boxes behind, a fan and price sheets overhead"""
    for s in(0,np.pi):
        W=X@T(rz=s); [K.put(FRONTS[int(k.choice(6,p=(.32,.24,.20,.08,.06,.10)))],W@T((x,-1.24,0))) for x in(-.895,0,.895)]
        for x in(-1.10,-.66,-.22,.22,.66,1.10):
            if k.random()<.90: K.put(ONTOP[int(k.integers(len(ONTOP)))],W@T((x+k.uniform(-.03,.03),-1.32+k.uniform(-.015,.02),.89),rz=k.uniform(-.25,.25)))
        for x in(-.92,-.30,.32,.94): k.random()<.92 and K.put(BEHIND[int(k.integers(len(BEHIND)))],W@T((x+k.uniform(-.04,.04),-.13,.66),rz=k.uniform(-.2,.2),s=.92))
        K.put('h_wires',W@T((0,-1.20,2.40))); k.random()<.55 and K.put('h_fan',W@T((k.choice((-.55,.62)),-1.16,2.30),rz=k.uniform(-.5,.5))); k.random()<.6 and K.put(('h_menu','h_strip','h_bags')[int(k.integers(3))],W@T((k.uniform(.85,1.05),-1.22,2.40),rz=k.uniform(-.15,.15)))
def foodrow(rows,mark=False):
    """islands of food counters along a street. rows: [[x, y], [x, y], share left out, seed]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); S.g('b'); got={}; K=Shop(S)
        for a,b,skip,seed in rows:
            a,b=A_([*a[:2],.03]),A_([*b[:2],.03]); d=b-a; L=float(np.hypot(*d[:2])); m=max(1,int(L/2.75)); r=np.random.default_rng(seed); rz=np.arctan2(d[1],d[0]); last=-1
            for i in range(m):
                v=int(r.integers(6)); v=v if v!=last else (v+1)%6; last=v
                if r.random()<skip: continue
                S.lib.setdefault(f'fc{v}',('m',counter(v,fine))); X=T(a+d*(i+.5)/m,rz=rz+(np.pi if r.random()<.5 else 0)); got.setdefault(f'fc{v}',[]).append(X); fine and setout(K,X,np.random.default_rng(seed*100+i))
        [S.put(n,v) for n,v in got.items()]; K.done(); out.append(S)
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
                t=np.linspace(0,1,7 if fine else 4); B=np.c_[bez((8.95,5.1),(8.9,5.95),(8.2,6.45),n=7 if fine else 3)]; P=np.r_[[(9.2,-.15),(9.1,2.6)],B,[(7.05,7.25)]]; P=np.c_[P[:,0]*s*k,np.full(len(P),y),P[:,1]]; boxline(g,P,.44,.40,'stainwhite',rnd=.45)
            [bx(g,(s*x*k,0,z),(.16,.7,.16),'stainwhite') for x,z in((9.12,1.4),(9.05,3.2),(8.93,5.0))]; [bx(g,(s*9.18*k,y,.16),(.74,.70,.34),'darkgranite') for y in(-.52,.52)]
            bx(g,(s*9.02*k,-.80,3.62),(1.05,.08,.52),'blue'); fine and flat(g,E4,mark,s*9.02*k,3.62,.27,'cleanwhite',y=-.845,t=.14)
        x=np.linspace(-8.75,8.75,n); A=np.c_[x*k,0*x,5.72+1.42*(1-(x/8.75)**2)]; boxline(g,A,.50,1.30,'stainwhite',rnd=.55); fine and [boxline(g,A+[0,e*.66,-.02],.07,.03,'postgrey') for e in(-1,1)]
        x=np.linspace(-6.1,6.1,n); lo=lambda x:7.62+1.12*(np.abs(x)/6.1)**2; boxline(g,np.c_[x*k,0*x,lo(x)],.30,1.05,'stainwhite',rnd=.5)
        x=np.linspace(-4.75,4.75,n); hi=lambda x:lo(4.75)+.16+1.02*(1-(x/4.75)**2); extrude(g,np.r_[np.c_[x*k,lo(x)],np.c_[x*k,hi(x)][::-1]],.52,I['stainwhite'],rnd=.5)
        fine and boxline(g,np.c_[x*k,0*x,hi(x)],.10,.62,'postgrey')
        for s in(1,-1): solid(g,T(rz=0 if s>0 else np.pi),name,0,8.02,1.02 if fine else 1.0,'letterdark',y=-.26,deep=.24,t=.19,pitch=1.34,wide=.96)
        for x in(-5.4,-3.6,3.6,5.4): zt=5.72+1.42*(1-(x/8.75)**2); [rod(g,(x*k,y,zt),(x*k,y,lo(x)),.05,'postgrey',5 if fine else 3) for y in(-.4,.4)]
        if fine:   # steel stubs on the posts, a seam where the beam is joined
            [rod(g,(s*x*k-.34*s*0,y-.20,z),(s*x*k,y-.34,z),.055,'satinsteel',7) for s in(-1,1) for y in(-.52,) for x,z in((9.16,1.1),(9.12,2.3),(9.08,4.35))]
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
def glassfront(g,W,L,low,fine,r,c='cleanwhite'):
    """ground storey closed by glazed doors in white metal under a thin dark canopy"""
    n=max(1,int(round(L/3.1))); w=L/n; pane(g,W,0,L,0,low,'blackstone',y=.02)
    for i in range(n):
        x=w*(i+.5); pane(g,W,x-w*.44,x+w*.44,.12,low-.55,'bayglass',y=-.03,rnd=r.random(),cell=(w*.44,1.2)); [bx(g,(x+s*w*.47,-.05,low/2),(w*.06,.14,low),c,W) for s in(-1,1)]
        if fine: [bx(g,(x+w*.88*(q-.5),-.06,low/2-.2),(.08,.06,low-.5),c,W) for q in(1/3,2/3)]; [bx(g,(x,-.06,z),(w*.9,.06,.08),c,W) for z in(.14,.95,low-.55)]
    bx(g,(L/2,-.42,low-.10),(L+.1,1.0,.10),'postdark',W); bx(g,(L/2,-.03,low-.34),(L,.08,.40),'sheetgrey',W)
def mast(g,x,y,z,a,fine):
    """aerials of a telephone network on a roof edge: tall white cylinders and a flat case on poles"""
    V=T((x,y,z),rz=a)
    for u,h,k in((-.9,2.3,'c'),(-.25,2.9,'c'),(.55,2.5,'b')):
        rod(g,put_(V,(u,0,0)),put_(V,(u,0,h)),.045,'zincsteel',5 if fine else 3)
        if k=='c': lathe(g,[(0,0),(.16,.02),(.16,1.5),(0,1.54)],9 if fine else 5,I['cleanwhite'],c=put_(V,(u,-.18,h-1.45)),cap=False)
        else: bx(g,(u,-.16,h-.55),(.62,.20,1.15),'cleanwhite',V)
FADED=dict(yellow='muteyellow',boomyellow='muteyellow',postred='mutered',rosepaint='mutered',navy='mutenavy',awnnavy='mutenavy',tarpblue='mutenavy',postgreen='mutegreen',skypaint='muteblue',cleanwhite='mutewhite',rosecloth='mutered',leafred='mutered',ringorange='muteyellow')
def faded(g,make,*a,**k):
    """draws with make and exchanges the strong paints for ones that have hung in the sun"""
    m=M(); make(m,*a,**k); S={I[x]:I[y] for x,y in FADED.items()}; m.mat=[S.get(x,x) for x in m.mat]; m.v and g.merge(m)
def marketshops(*a,**k):
    """blocks of shops around the market, built as at the other market, their boards and awnings in faded paint"""
    keep=Q.front,Q.board; Q.front,Q.board=[(lambda f:lambda g,*b,**c:faded(g,f,*b,**c))(f) for f in keep]
    try: return Q.shops(*a,**k)
    finally: Q.front,Q.board=keep
def officeblock(rows,seed=3):
    """old brick houses at the mouth of a market street. rows: dicts of q outline, h height, n storeys, wall, low height of the ground storey, win sides with long windows, glass sides closed by glazed doors, glaze [side, from, to] such doors along a part of a side, front the paint of their frames, shop sides with open shops, signs [side, place along it 0..1, height, width, height of the board, words, ground, ink], post sides that end in a plastered pier, mast [x, y, turn], units [side, place, height], hang [side, place, height, 1 or 2 fans] of outdoor units, stock [side, from, to, kind, seed] of open rooms full of goods or shutters let down, both ends counted from the left and below 0 from the right, canopy [side, from, to, height, depth, cloth], pipes [side, place], old: thin grimy frames and dull blinds, hat height of a tiled slope above the wall"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); K=Shop(S)
        for m_,b_ in enumerate(rows):
            r=np.random.default_rng(seed+m_); q=[A_(v) for v in b_['q']]; N=len(q); h,n,wall,low=b_['h'],b_['n'],b_['wall'],b_.get('low',3.4); sh=(h-low-.5)/max(1,n-1); trim=b_.get('trim','ivorypaint')
            for i in range(N):
                a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b); op=i in b_.get('glass',()) or i in b_.get('shop',()) or i in [v[0] for k_ in('stock','glaze') for v in b_.get(k_,())]; side(g,a,b,low if op else -.3,h,wall,rnd=.45)
                if L<1.2: continue
                if i in b_.get('glass',()): glassfront(g,W,L,low,fine,r,b_.get('front','cleanwhite'))
                for i_,x0,x1 in b_.get('glaze',()): i_==i and glassfront(g,W@T((x0,0,0)),(x1 if x1>0 else L+x1)-x0,low,fine,r,b_.get('front','cleanwhite'))
                if i in b_.get('shop',()): faded(g,front,W,L,low,fine,np.random.default_rng(r.integers(1<<30)))
                for i_,x0,x1,kind,sd in b_.get('stock',()):
                    if i_!=i: continue
                    x0,x1=(x if x>0 else L+x for x in(x0,x1)); V=W@T((x0,0,0)); laneshop(g,V,x1-x0,low,fine,np.random.default_rng(sd),K,1.05,3.3) if kind=='goods' else (pane(g,W,x0,x1,0,low,'laneshade',y=.06),shutter(g,W,x0+.12,x1-.12,low-.05,fine),[bx(g,(x,-.03,low/2),(.24,.20,low),wall,W) for x in(x0,x1)])
                for i_,x0,x1,z,o_,cl in b_.get('canopy',()): i_==i and oldcanopy(g,W,x0,x1 if x1>0 else L+x1,z,fine,o_,o_*.36,cl,i+m_)
                for i_,f,z,two in b_.get('hang',()): i_==i and outunit(g,W,L*f,z,fine,two>1)
                for i_,f in b_.get('pipes',()): i_==i and rod(g,put_(W,(L*f,-.09,.1)),put_(W,(L*f,-.09,h-.2)),.05,trim,6 if fine else 3)
                bands=b_.get('bands',True) and [low+.12+sh*k for k in range(1,n)]+[h-.42]; bands and [bx(g,(L/2,-.05,z),(L+.1,.12,.20),trim,W) for z in bands]
                if i in b_.get('win',()):
                    w=b_.get('pane',2.7); m=max(1,int((L-.9)/(w+1.1)))
                    for k in range(1,n):
                        for j in range(m): (oldwindow if b_.get('old') else longwindow)(g,W,L*(j+.5)/m,low+sh*(k-.5)+.12,min(w,L-1.3),b_.get('tall',1.5),fine,r,b_.get('blind',.55),trim)
                if i in b_.get('post',()): bx(g,(L-.32,-.10,h/2+.2),(.64,.34,h+.4),b_.get('pier','wallpale'),W)
            lid(g,q,h,'roof_grey',rnd=.5); parapet(g,q,h,.5,wall); [beam(g,(*a,h+.54),(*b,h+.54),.34,.09,trim) for a,b in zip(q,np.roll(q,-1,0))]
            if b_.get('hat'):   # steep tiled slope set back above the eaves
                c=np.mean(q,0); k=[v+(c-v)/np.linalg.norm(v-c)*1.3 for v in q]; [quad(g,[(*q[i],h+.5),(*q[(i+1)%N],h+.5),(*k[(i+1)%N],h+b_['hat']),(*k[i],h+b_['hat'])],'maroon',rnd=.5) for i in range(N)]; lid(g,k,h+b_['hat'],'roof_grey',rnd=.5)
            for i,f,z,w,d,text,mat,ink in b_.get('signs',()):
                a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a)); W=wall_(a,b); mat,ink=FADED.get(mat,mat),FADED.get(ink,ink); bx(g,(L*f,-.14,z),(w,.26,d),mat,W,.6)
                if fine and text: e=min(d*.62,w*.8/len(text)/1.1); flat(g,W,text,L*f,z,e,ink,y=-.285,t=.15,pitch=max(1.08,min(1.5,w*.72/len(text)/e)))
            for x,y,a in b_.get('mast',()): mast(g,x,y,h+.4,a,fine)
            for i,f,z in b_.get('units',()): W=wall_(q[i],q[(i+1)%N]); L=float(np.linalg.norm(q[(i+1)%N]-q[i])); bx(g,(L*f,-.38,z),(.95,.42,1.35),'cleanwhite',W); fine and [disc(g,W,L*f,-.60,z+e*.32,.27,.03,'postgrey',9) for e in(-1,1)]
        K.done(); out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- the south mouth of the market, seen from the road along the stream
def loft(m,secs,mat,rnd=.5,n=10,p=2.6):
    """smooth body along x. secs: [x, half width, foot, top]; p: how square its cross section is"""
    a=np.linspace(0,2*np.pi,n+1); f=lambda v:np.sign(v)*np.abs(v)**(2/p); s=[secs[0][:1]+[.001,(secs[0][2]+secs[0][3])/2,(secs[0][2]+secs[0][3])/2],*secs,secs[-1][:1]+[.001,(secs[-1][2]+secs[-1][3])/2,(secs[-1][2]+secs[-1][3])/2]]
    grid(m,np.stack([np.c_[np.full(n+1,x),y*f(np.cos(a)),(z0+z1)/2+(z1-z0)/2*f(np.sin(a))] for x,y,z0,z1 in s]),I[mat],smooth=True,rnd=rnd,flip=True)
def wire(g,a,b,d=.4,r=.012,n=9,mat='blackmetal'):
    """cord that hangs d below the straight line from a to b"""
    a,b=A_(a),A_(b); t=np.linspace(0,1,n)[:,None]; P=a+(b-a)*t-UP*d*4*t*(1-t); [rod(g,p,q,r,mat,3) for p,q in zip(P[:-1],P[1:])]
def sheet2(g,P,mat,to,rnd=.5,gap=.012):
    """cloth seen from both sides. P: rows of points, to: the way its face looks"""
    P=A_(P); to=A_(to); face(g,P,mat,to,smooth=True,rnd=rnd); face(g,P-to/np.linalg.norm(to)*gap,mat,-to,smooth=True,rnd=rnd)
def oldwindow(g,W,x,z,w,h,fine,r,blind=.6,trim='sootframe',lights=4):
    """window of a worn office floor: a thin grimy frame, four lights, behind them dull blinds, each let down as far as its user liked or rolled up under the lintel"""
    pane(g,W,x-w/2,x+w/2,z-h/2,z+h/2,'bayglass',y=-.02,rnd=r.random(),cell=(w/lights,h)); k=np.random.default_rng(r.integers(1<<30)); t_=k.random()
    for s in(-1,1): bx(g,(x+s*(w/2+.045),-.05,z),(.09,.11,h+.18),trim,W,t_)
    bx(g,(x,-.05,z+h/2+.045),(w,.11,.09),trim,W,t_); bx(g,(x,-.09,z-h/2-.05),(w+.28,.20,.08),trim,W,t_)
    for i in range(lights if fine else 2):
        m=lights if fine else 2; x0,x1=x-w/2+w*(i+.03)/m,x-w/2+w*(i+.97)/m; q=k.random()/blind
        if q<1: u=h*(.10 if q<.22 else k.uniform(.30,.60) if q<.80 else .94); pane(g,W,x0,x1,z+h/2-u,z+h/2,'rustblind',y=-.026,rnd=.2+.6*k.random()); fine and bx(g,((x0+x1)/2,-.034,z+h/2-u),(x1-x0,.022,.07 if q<.22 else .025),'rustblind',W,.2)
    if fine: [bx(g,(x-w/2+w*i/lights,-.045,z),(.045,.05,h),trim,W,t_) for i in range(1,lights)]; [bx(g,(x,-.034,z+(h/2-.02)*s),(w,.03,.04),trim,W,t_) for s in(-1,1)]
def outunit(g,W,x,z,fine,two=False):
    """outdoor part of an air conditioner on brackets, its pipe led into the wall"""
    h=1.12 if two else .58; w=.84; bx(g,(x,-.36,z+h/2),(w,.32,h),'sootframe',W,.9); [bx(g,(x+s*w*.34,-.27,z-.03),(.04,.50,.05),'zincsteel',W) for s in(-1,1)]
    if fine:
        for c in((.29,.83) if two else (.29,)): disc(g,W,x-.09,-.525,z+c,.235,.02,'blackmetal',12); [bx(g,(x-.09,-.545,z+c+e),(.44*np.sqrt(max(0,1-(e/.23)**2)),.008,.012),'sootframe',W) for e in(-.15,-.05,.05,.15)]; disc(g,W,x-.09,-.55,z+c,.06,.01,'sootframe',8)
        P=put_(W,[(x+w*.36,-.20,z+.10),(x+w*.60,-.10,z+.16),(x+w*.64,-.04,z+h+.25)]); [rod(g,p,q,.022,'mutewhite',4) for p,q in zip(P[:-1],P[1:])]
def oldcanopy(g,W,x0,x1,z,fine,out=1.5,drop=.55,mat='oldawning',seed=0):
    """awning of tired cloth over a shop: it hangs down between its ribs and its flap ends unevenly"""
    r=np.random.default_rng(seed); m=max(1,int(round((x1-x0)/1.25))); nx=m*(4 if fine else 1)+1; ny=5 if fine else 2; X=np.linspace(x0,x1,nx); t=np.linspace(0,1,ny); hang=np.abs(np.sin(np.pi*(X-x0)/(x1-x0)*m))*r.uniform(.6,1.3,nx); V=A_([[(x,-.06-out*v,z-drop*v-.11*h*np.sin(np.pi*(.12+.80*v))) for v in t] for x,h in zip(X,hang)]); V=put_(W,V.reshape(-1,3)).reshape(nx,ny,3); o=put_(W,(0,-1,.0))-put_(W,(0,0,0)); sheet2(g,V,mat,o*.3+UP,.5)
    F=V[:,-1]; E=F-UP*(.17+.07*hang+r.uniform(0,.05,nx))[:,None]+o*.02; sheet2(g,np.stack([F,E],1),mat,o,.35)
    if fine: [rod(g,put_(W,(x,-.06,z-.02)),put_(W,(x,-.06-out,z-drop-.02)),.016,'zincsteel',4) for x in np.linspace(x0,x1,m+1)]; rod(g,put_(W,(x0,-.06-out,z-drop-.02)),put_(W,(x1,-.06-out,z-drop-.02)),.018,'zincsteel',4); [rod(g,put_(W,(x,-.05,z-drop-.55)),put_(W,(x,-.02-out*.8,z-drop*.8-.04)),.014,'zincsteel',4) for x in(x0+.05,x1-.05)]
def shutter(g,W,x0,x1,z,fine):
    """roller shutter let down, its case above it"""
    n=int(z/.17) if fine else 1; [bx(g,((x0+x1)/2,.03,(z-.3)*(i+.5)/n),(x1-x0,.05,(z-.3)/n*(.90 if fine else 1)),'oldshutter',W,.35+.25*((i*7)%3)) for i in range(n)]; bx(g,((x0+x1)/2,-.02,z-.15),(x1-x0,.26,.30),'oldshutter',W,.8)
def roadshops(rows):
    """shops of the old brick houses along the road, pushed out over the pavement. rows: dicts of a and b ends of the front from the left to the right, low height of the rooms, out how far they stand before the wall, seed, words, awn [from, to, cloth] along the front"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); K=Shop(S)
        for b_ in rows:
            p,q=A_(b_['a']),A_(b_['b']); L=float(np.linalg.norm(q-p)); d=b_.get('out',.9); low=b_.get('low',2.75); V=wall_(p,q); W=V@T((0,-d,0)); s=b_['seed']; top=low+1.06; laneshop(g,W,L,low,fine,np.random.default_rng(s),K,d-.06,3.3); signs(g,W,L,low+.54,.96,fine,np.random.default_rng(s+1),b_.get('words',CLOTH),3.3,-.14)
            quad(g,put_(W,[(0,0,top),(L,0,top),(L,d,top+.10),(0,d,top+.10)]),'sheetgrey'); [quad(g,put_(W,[(x,0,0),(x,d,0),(x,d,top+.10),(x,0,top)][::e]),'sootframe') for x,e in((0,-1),(L,1))]
            [oldcanopy(g,W,x0,x1,low-.02,fine,1.35,.45,m,s+i) for i,(x0,x1,m) in enumerate(b_.get('awn',()))]
        K.done(); out.append(S)
    return out[0],out[1],[]
def sunshade(g,x,y,cols,fine,z=2.12,r=1.32,a=0.):
    """market umbrella of eight panels, the cloth slack between its ribs"""
    n=8; t=np.linspace(0,1,5 if fine else 2); R=[(0,.58),(.35,.50),(.72,.28),(1.,0.)] if fine else [(0,.58),(1.,0.)]
    for i in range(n):
        A=a+2*np.pi*(i+t)/n; P=[[(x+r*f*np.cos(v)*(1-.045*np.sin(np.pi*s)*f),y+r*f*np.sin(v)*(1-.045*np.sin(np.pi*s)*f),z+h-.07*np.sin(np.pi*s)*f) for v,s in zip(A,t)] for f,h in R]; c=cols[i%len(cols)]; o=A_([np.cos(A.mean()),np.sin(A.mean()),1.6]); sheet2(g,P,c,o,.5); E=A_(P[-1]); sheet2(g,np.stack([E,E-UP*.13*(1-.5*np.sin(np.pi*t))[:,None]]),c,o*[1,1,0],.4)
        fine and rod(g,(x,y,z+.55),P[-1][0],.008,'zincsteel',3)
    rod(g,(x,y,.0),(x,y,z+.64),.020,'zincsteel',6 if fine else 3); turned(g,[(.26,.0),(.26,.10),(.10,.14),(.04,.16)],10 if fine else 5,'letterdark',c=(x,y,0))
def mouth(a,b,w=8.,h=6.3,rise=2.2,text='광장시장에 오신 것을 환영합니다',shades=(),racks=(),words=(),ends=()):
    """what hangs and stands in the mouth of a roofed street that ends at b: a long sagging banner before the edge of the roof, bulbs and round lit signs under it, and the dark an eye in the sun sees inside. shades: [x, y, panels] umbrellas with a stand of goods under them, racks: [x, y, heading] of clothes, words: [place across the street, height, ground, ink, word] of round signs, ends: [from, to, wall, words, ground, ink, tall words] of the narrow walls left and right of the mouth"""
    a,b=A_([*a,0.]),A_([*b,0.]); L=float(np.linalg.norm(b-a)); u=(b-a)/L; n=A_([-u[1],u[0],0.]); out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); K=Shop(S); F=np.linspace(0,np.pi,17 if fine else 9); hx=w/2+.10; R=np.r_[[b+u*.10-n*hx+UP*.06],[b+u*.10-n*hx*np.cos(f)+UP*(h+rise*np.sin(f)**.88) for f in F],[b+u*.10+n*hx+UP*.06]]; c=b+u*.10+UP*3.4; m=len(R); S.g('clearglass').add(np.r_[R,[c]],[[i,m,(i+1)%m] for i in range(m)],None,I['mouthshade'],.5)
        t0,t1=-6.7,6.9; zt=lambda t:6.46-.16*np.sin(np.pi*(t-t0)/(t1-t0))-.10*np.clip(t,0,9)/6-.60*np.clip((-t-2.6)/3.6,0,1.15); tail=lambda t:np.clip((t-5.0)/(t1-5.0),0,1)
        cloth=lambda t,v,o=0.:b+u*(.55+.055*np.sin(t*4.3+v*1.6)*(.35+v)+.030*np.sin(t*9.7-v*2.)+.10*v+o)+n*(t+.22*tail(t)*v)+UP*(zt(t)-1.30*v*(1-.16*tail(t))-.62*tail(t)**1.6*v+.018*np.sin(t*6.1))
        T_=np.linspace(t0,t1,76 if fine else 14); V_=np.linspace(0,1,7 if fine else 2); sheet2(g,[[cloth(t,v) for v in V_] for t in T_],'cleanwhite',u,.6)
        for t,z in((t0,6.05),(t1,7.2)): rod(g,cloth(t,0.),b+n*(t+(-.5 if t<0 else .5))+UP*z,.010,'mutewhite',3); rod(g,cloth(t,1.),b-u*.2+n*(t+(-.3 if t<0 else .5))+UP*4.6,.010,'mutewhite',3)
        if fine:
            e=.65; p=.715; l=len(text); red=text.find(' ')
            for i,ch in enumerate(text):
                if ch==' ': continue
                tc=-.20+(i-(l-1)/2)*p
                for s in letter(ch):
                    Q_=(A_(s)-.5)*[e*.92,e]; D=[Q_[0]]
                    for q in Q_[1:]: k=max(1,int(np.ceil(np.linalg.norm(q-D[-1])/.11))); q0=D[-1]; D+=[q0+(q-q0)*j/k for j in range(1,k+1)]
                    for q in ribbon(D,.072*e): quad(g,[cloth(tc+x,.50-z/1.30,.022) for x,z in q],'mutered' if i<red-1 else 'mutenavy')
            [K.put('lamp',T(b+u*.24+n*t+UP*(3.02-.10*(j%3)))) for j,t in enumerate(np.arange(-3.3,3.4,.82))]; wire(g,b+u*.24-n*3.9+UP*3.55,b+u*.24+n*3.9+UP*3.5,.06,.010)
        for t,z,ground,ink,wd in words:
            W=frame(b+u*.34+n*t+UP*z,n,-u,UP); disc(g,W,0,0,0,.36,.14,ground,16 if fine else 8); fine and [flat(g,W,wd,0,0,.30,ink,y=-.072,t=.15,pitch=1.02),rod(g,put_(W,(0,0,.34)),put_(W,(0,.1,1.5)),.014,'blackmetal',4)]
        for j,(t0_,t1_,wall,wd,ground,ink,tall) in enumerate(ends):
            W=frame(b+u*.09+n*t0_,n,-u,UP); l=t1_-t0_; bx(g,(l/2,0,1.6),(l,.10,3.2),wall,W,.45); bx(g,(l/2,.01,5.03),(l,.08,1.50),'stainpanel',W,.4); bx(g,(l/2,-.10,3.74),(l+.06,.26,1.08),ground,W); bx(g,(l/2,-.10,4.32),(l+.10,.30,.05),'sootframe',W); bx(g,(l/2,-.02,5.80),(l+.10,.24,.08),'sheetgrey',W)
            if not fine: continue
            e=min(.56,.80*l/len(wd)/1.1); flat(g,W,wd,l/2,3.74,e,ink,y=-.245,t=.15,pitch=1.12); k=np.random.default_rng(j+3); x=l-.42 if j else .42; bx(g,(x,-.10,1.86),(.52,.03,2.1),'limebanner',W,.5); [flat(g,W,c_,x,2.66-.46*i,.38,'mutered',y=-.125,t=.16) for i,c_ in enumerate(tall)]; quad(g,put_(W,[(x-.22,-.122,.86),(x+.22,-.122,.86),(x+.22,-.122,.98),(x-.22,-.122,.98)]),'mutered')
            for x in(np.arange(1.0,l-.25,.56) if l>1.6 else ()):   # sheets of paper pasted on the wall
                for z in(1.35,2.15): v,q_=k.uniform(-.05,.05,2); m_=('mutewhite','packcream','muteyellow','muteblue')[int(k.integers(4))]; bx(g,(x+v,-.058,z+q_),(.42,.012,.60),m_,W); [bx(g,(x+v,-.066,z+q_+.20-.10*i),(.30-.06*(i%2),.006,.05 if i else .10),('mutered','mutenavy','gatebrown')[int(k.integers(3))],W) for i in range(4)]
        for j,(x,y,cols) in enumerate(shades):
            sunshade(g,x,y,cols,fine,2.12+.12*(j%2),1.32,.3*j); W=T((x,y,0),rz=-np.radians(0)+np.arctan2(u[1],u[0])+np.pi/2)
            bx(g,(0,.35,.36),(1.75,.80,.72),'lanewood',W)
            if fine: [K.put('w_'+k,W@T((-.62+.42*i,.18,.725),s=(.86,.80,1.))) for i,k in enumerate((('basins','packs','salad','packs'),('packs','sweets','packs','basins'))[j%2])]; [K.put('w_packs',W@T((-.62+.42*i,.52,.84),s=(.86,.70,1.))) for i in range(4)]; carton(g,-1.15,.2,0,.44,.36,.34,.3,W=W); carton(g,-1.12,.24,.34,.38,.32,.26,.7,W=W); carton(g,1.16,.3,0,.40,.38,.30,.5,W=W)
        for x,y,h_ in racks:
            W=T((x,y,0),rz=np.radians(h_)); [rod(g,put_(W,(s*.85,0,0)),put_(W,(s*.85,0,1.72)),.018,'zincsteel',5) for s in(-1,1)]; rod(g,put_(W,(-.85,0,1.70)),put_(W,(.85,0,1.70)),.018,'zincsteel',5); k=np.random.default_rng(5)
            for i in range(11 if fine else 3):
                m_=11 if fine else 3; q=-.74+1.48*(i+.5)/m_; l=k.uniform(.62,.98); v=.20 if fine else .30; c_=('mutered','gatebrown','mutegreen','mutenavy','packcream','mutered','blackmetal','muteblue')[int(k.integers(8))]; P=[[put_(W,(q+d_+.03*np.sin(3*e+i),e*v*(.55+.45*f),1.66-l*f-.10*abs(e)*(1-f))) for e in np.linspace(-1,1,5)] for d_,f in((0,0),(.03,.35),(-.02,1.))]; sheet2(g,P,c_,put_(W,(1,0,0))-put_(W,(0,0,0)),.5)
        K.done(); out.append(S)
    return out[0],out[1],[]
def mouthwires(lines,poles=(),signs_=()):
    """cords from house to house, lines: [from, to, slack, thickness]; poles: [x, y, height, heading of its crossbar]; signs_: [x, y, heading, words] of blue road signs on a post"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for a,b,d,r in lines: wire(g,a,b,d,r,13 if fine else 5)
        for x,y,h,a in poles:
            W=T((x,y,0),rz=np.radians(a)); lathe(g,[(.17,0),(.155,2.),(.11,h)],9 if fine else 5,I['concrete'],c=(x,y,0)); [bx(g,(0,0,z),(1.9,.09,.09),'zincsteel',W) for z in(h-.35,h-1.15)]; turned(g,[(.20,h-2.9),(.24,h-2.85),(.24,h-2.05),(.20,h-2.0),(0,h-1.98)],12 if fine else 6,'sootframe',c=put_(W,(.42,0,0))); fine and [turned(g,[(.05,z+.05),(.07,z+.08),(.05,z+.20),(0,z+.21)],7,'mutewhite',c=put_(W,(u_,0,0))) for z in(h-.35,h-1.15) for u_ in(-.85,-.3,.3,.85)]; bx(g,(0,-.20,1.9),(.34,.16,.5),'sootframe',W)
        for x,y,a,t in signs_: W=T((x,y,0),rz=np.radians(a)); rod(g,(x,y,0),(x,y,3.3),.045,'postgrey',8 if fine else 4); bx(g,(0,-.08,2.95),(.92,.05,.72),'mutewhite',W); bx(g,(0,-.10,2.95),(.84,.05,.64),'signnavy',W); fine and flat(g,W,t,0,2.95,.26,'signwhite',y=-.13,t=.14)
        out.append(S)
    return out[0],out[1],[]
def roadside(E,walk,lanes,fronts,patches=(),trench=(),lids=(),dash=3.,skip=()):
    """road along a stream that runs up to the mouth of a market. E: points of the railing line from the left to the right; walk: depth of the pavement along it; lanes: [outline, material] of the road; fronts: [outline] of the pavement along the shops; patches: [outline, material] of mended places; trench: [from, to, width] of a strip laid later; lids: [x, y] of manholes; skip: [x0, x1] where the shop side has no kerb"""
    S=H.Scene(); g=S.g('b'); E=A_(E); d=np.gradient(E,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.c_[-d[:,1],d[:,0]]; off=lambda k:E+n*k; z=.05
    def band(k0,k1,z,mat,rnd=.5): A,B=off(k0),off(k1); face(g,np.stack([np.c_[A,np.full(len(A),z)],np.c_[B,np.full(len(B),z)]]),mat,UP,rnd=rnd)
    for q,m in lanes: lid(g,q,z,m)
    band(.10,walk-.16,.17,'walkbrick'); band(walk-.16,walk,.18,'granite'); A=off(walk); face(g,np.stack([np.c_[A,np.full(len(A),0.)],np.c_[A,np.full(len(A),.18)]]),'granite',(0,1,0))
    band(walk+.42,walk+.57,z+.012,'muteyellow'); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; C=off(walk+.5+3.3); at=lambda s:A_([np.interp(s,l,C[:,k]) for k in(0,1)])
    for s in np.arange(4.,l[-1]-dash,dash+5.): p,q=at(s),at(s+dash); v=(q-p)/dash; v=A_([-v[1],v[0]])*.075; quad(g,[(*(p-v),z+.012),(*(q-v),z+.012),(*(q+v),z+.012),(*(p+v),z+.012)],'mutewhite')
    for q in fronts: body(g,q,-.05,.17,'granite',None); lid(g,q,.17,'slabpave')
    for q,m in patches: lid(g,q,z+.006,m)
    for p,q,w in trench: p,q=A_(p),A_(q); v=(q-p)/np.linalg.norm(q-p); v=A_([-v[1],v[0]])*w/2; quad(g,[(*(p-v),z+.008),(*(q-v),z+.008),(*(q+v),z+.008),(*(p+v),z+.008)],'tarpatch')
    for x,y in lids:
        ring=lambda r:[(x+r*np.cos(a),y+r*np.sin(a)) for a in np.linspace(0,2*np.pi,25)[:-1]]; lid(g,ring(.52),z+.010,'tarpatch'); lid(g,ring(.37),z+.014,'letterdark'); lid(g,ring(.335),z+.018,'postdark')
        for r in(.10,.19,.28): P=A_(ring(r)); O=A_(ring(r+.022)); m=len(P); [quad(g,[(*P[i],z+.021),(*O[i],z+.021),(*O[(i+1)%m],z+.021),(*P[(i+1)%m],z+.021)],'letterdark') for i in range(0,m,1)]
    return S,None,[]
def winterrow(at,seed=4):
    """young zelkovas along a street of shops: [x, y, z, height, width]. Two forms; their twigs stand bare in winter"""
    from twinriver import fan,reach,puffs,girths,limbs,unit
    out=[]
    for fine in(0,1):
        S=H.Scene(); S.g('b')
        for v in range(2):
            A=fan(9.,8.6,.17,1.9,5,(0,0),seed+v,low=.24); r=np.random.default_rng(seed+v); m=M(); N=[];P=[];own=[]
            for s in A['stems']: k=len(N); s=np.array(s,float); [(N.append(q[:3]),P.append(-1 if i==0 else k+i-1),own.append(q[3])) for i,q in enumerate(s)]
            N,P=reach(N,P,puffs(A['lobes'],1.30 if fine else 1.9,9 if fine else 6,r),.55 if fine else .70,.62 if fine else .85); R=girths(N,P,own); limbs(m,N,P,R,'zelkbark',.012 if fine else .030,False); kids=np.bincount(P[P>=0],minlength=len(N)); c0=np.array([0,0,5.2])
            for i in range(len(N)):
                if P[i]<0 or R[i]>.05 or (kids[i] and i%3): continue
                for _ in range(2): k=r.uniform(.66,.98); o=unit(N[i]-c0); z=unit(o*.5+r.normal(size=3)*.55+[0,0,.55]); u=unit(np.cross(z,r.normal(size=3))); w=np.cross(z,u)*k*.5; c=N[i]+r.normal(size=3)*[.36,.36,.22]+o*.12; m.add([c-u*k*.5-w,c+u*k*.5-w,c+u*k*.5+w,c-u*k*.5+w],[[0,1,2,3]],[[(2,0),(3,0),(3,1),(2,1)]],I['zelkleaf'],float(r.uniform(.05,.95)))
            S.lib[f'zrow{v}']=('m',m)
        r=np.random.default_rng(seed); got={0:[],1:[]}; [got[i%2].append(T((x,y,z),rz=r.uniform(0,6.28),s=(w/8.6,w/8.6,h/9.))) for i,(x,y,z,h,w) in enumerate(at)]; [S.put(f'zrow{v}',k) for v,k in got.items() if k]; out.append(S)
    return out[0],out[1],[]
GLOSS=dict(postred=.968,blackmetal=.806,cleanwhite=.19,navy=.903)
def tyre(g,W,u,v,r,t,fine,cast=True):
    """wheel with a round tyre, on cast spokes or on wire"""
    n=12 if fine else 7; m=M(); lathe(m,[(r*.78,-t*.36),(r*.90,-t*.50),(r*.985,-t*.28),(r,0),(r*.985,t*.28),(r*.90,t*.50),(r*.78,t*.36)] if fine else [(r*.72,-t/2),(r,-t/3),(r,t/3),(r*.72,t/2)],n,I['blackmetal'],cap=False,smooth=True,rnd=.2); lathe(m,[(r*.70,-t*.30),(r*.79,-t*.38),(r*.79,t*.38),(r*.70,t*.30),(r*.70,-t*.30)],n,I['letterdark' if cast else 'zincsteel'],cap=False); lathe(m,[(0,-t*.62),(r*.17,-t*.62),(r*.17,t*.62),(0,t*.62)],8,I['zincsteel'])
    if fine:
        if cast: [bx(m,(0,0,0),(r*1.46,r*.13,t*.34),'letterdark',T(rz=np.pi*i/3)) for i in range(3)]
        else: [rod(m,(r*.14*np.cos(a),r*.14*np.sin(a),s*t*.4),(r*.74*np.cos(a+.5*s),r*.74*np.sin(a+.5*s),0),.006,'zincsteel',3) for i in range(9) for s in(-1,1) for a in(2*np.pi*i/9,)]
    else: lathe(m,[(0,-t*.2),(r*.74,-t*.2),(r*.74,t*.2),(0,t*.2)],n,I['postgrey'])
    g.merge(m,W@T((u,v,r),rx=np.pi/2))
def parkedwheels(at):
    """black tyres on five-spoked rims for cars that stand close to the eye. at: [x, y, z, heading, kind] of the cars, c saloon or v estate"""
    S=H.Scene(); S.g('b'); m=M(); R=.345; lathe(m,[(R,-.13),(R,.055),(R*.95,.088),(R*.76,.094),(R*.71,.070),(R*.71,.058),(0,.058)],20,I['blackmetal'],cap=False,smooth=False,rnd=.25); lathe(m,[(R*.72,.060),(R*.70,.080),(R*.64,.066)],20,I['zincsteel'],cap=False); lathe(m,[(R*.20,.060),(R*.18,.084),(0,.088)],10,I['zincsteel'],cap=False)
    for i in range(5):
        a=2*np.pi*i/5+.3
        for s in(-.11,.11): p,q=(R*.15*np.cos(a),R*.15*np.sin(a),.074),(R*.67*np.cos(a+s*1.5),R*.67*np.sin(a+s*1.5),.070); beam(m,p,q,.022,.020,'zincsteel')
    S.lib['pwheel']=('m',m); W=[]
    for x,y,z,h,k in at:
        e,w,u=(2.34,.915,0.) if k=='c' else (2.30,.94,.03); V=T((x,y,z),rz=np.radians(h)); W+=[V@T((f*e,s*w*o,.325+u),rx=-np.pi/2*s) for f,o in((-.60,.955),(.63,.935)) for s in(-1,1)]
    S.put('pwheel',W); return S,None,[]
def guard(m,u,r,w,a0,a1,mat,rnd,fine,z=None):
    """mudguard round a wheel, from a0 to a1 degrees"""
    a=np.radians(np.linspace(a0,a1,8 if fine else 3)); z=r if z is None else z; R=r+.045; q=np.linspace(-1,1,5 if fine else 2); face(m,[[(u+(R-.03*e*e)*np.cos(v),w/2*e,z+(R-.03*e*e)*np.sin(v)) for e in q] for v in a],mat,(0,0,1),smooth=True,rnd=rnd)
def motorcycle(g,W,c,fine):
    """heavy delivery motorcycle: tank, saddle, engine and exhaust, cases at its sides and a box behind"""
    m=M(); k=GLOSS.get(c,.806); tyre(g,W,.68,0,.305,.12,fine); tyre(g,W,-.66,0,.305,.15,fine); P=lambda *v:v
    guard(m,.68,.305,.15,25,155,'autopaint',k,fine); guard(m,-.66,.305,.20,10,150,'blackmetal',.5,fine)
    [rod(m,(.68,s*.10,.305),(.40,s*.10,.98),.026,'satinsteel',6 if fine else 3) for s in(-1,1)]; rod(m,(.30,-.37,1.06),(.30,.37,1.06),.016,'blackmetal',5); [rod(m,(.40,s*.08,.99),(.30,s*.30,1.06),.016,'blackmetal',4) for s in(-1,1)]; [bx(m,(.27,s*.38,1.06),(.05,.13,.05),'blackmetal') for s in(-1,1)]
    loft(m,[[.30,.10,.72,.98],[.42,.17,.66,1.02],[.54,.17,.70,.98],[.62,.11,.76,.92]],'autopaint',k,12 if fine else 6); turned(m,[(0,-.02),(.085,0),(.085,.02),(0,.03)],10,['blackmetal','packcream','packcream'],T_=T((.585,0,.85),ry=np.pi/2)); loft(m,[[-.12,.10,.66,.82],[.02,.155,.64,.94],[.20,.165,.64,.97],[.34,.11,.66,.92]],'autopaint',k,12 if fine else 6); loft(m,[[-.72,.12,.76,.84],[-.50,.16,.72,.86],[-.20,.14,.70,.82],[.0,.09,.72,.84]],'blackmetal',.3,10 if fine else 6)
    bx(m,(.06,0,.43),(.34,.28,.34),'postgrey'); [bx(m,(.10,0,.44+.055*i),(.30,.36,.018),'letterdark') for i in range(5 if fine else 0)]; bx(m,(-.30,0,.48),(.46,.20,.22),'blackmetal'); [rod(m,p,q,r,'satinsteel',7 if fine else 4) for p,q,r in(((.24,-.14,.34),(.10,-.19,.24),.028),((.10,-.19,.24),(-.42,-.21,.27),.030),((-.42,-.21,.27),(-1.02,-.23,.40),.050))]; rod(m,(-.66,.13,.305),(.0,.13,.36),.028,'zincsteel',4)
    for s in(-1,1): q=M(); loft(q,[[-.90,.07,.50,.80],[-.86,.11,.46,.84],[-.48,.11,.46,.84],[-.42,.06,.52,.78]],'autopaint',k,10 if fine else 6,4.); m.merge(q,T((0,s*.27,0)))
    bx(m,(-.90,0,.90),(.50,.34,.03),'zincsteel'); q=M(); loft(q,[[-1.16,.19,.94,1.24],[-1.12,.23,.92,1.28],[-.74,.23,.92,1.28],[-.69,.19,.94,1.22]],'blackmetal',.6,12 if fine else 6,5.); m.merge(q); bx(m,(-1.165,0,1.02),(.02,.30,.05),'mutered'); bx(m,(-1.03,0,.60),(.02,.24,.16),'mutewhite'); bx(m,(-.98,0,.78),(.05,.22,.07),'mutered')
    if fine: [(rod(m,(.28,s*.26,1.07),(.24,s*.34,1.28),.007,'blackmetal',3),bx(m,(.24,s*.36,1.30),(.03,.14,.08),'blackmetal')) for s in(-1,1)]; P_=[[(.56-.16*t-.03*e*e,.20*e*(1-.25*t),1.00+.34*t) for e in np.linspace(-1,1,5)] for t in(0,.5,1)]; sheet2(m,P_,'clearpane',(1,0,.3))
    rod(m,(-.05,.16,.34),(-.14,.34,.02),.014,'zincsteel',4); g.merge(m,W@T(rx=-.10))
def cub(g,W,c,fine):
    """step-through delivery motorcycle: white leg shields, a round lamp, wheels on wire spokes"""
    m=M(); k=GLOSS.get(c,.19); tyre(g,W,.60,0,.29,.075,fine,False); tyre(g,W,-.60,0,.29,.085,fine,False); guard(m,.60,.29,.13,20,165,'autopaint',k,fine); guard(m,-.60,.29,.15,5,150,'autopaint',k,fine)
    [rod(m,(.60,s*.07,.29),(.37,s*.06,.84),.024,'zincsteel',6 if fine else 3) for s in(-1,1)]; loft(m,[[.28,.07,.60,.94],[.36,.12,.62,1.00],[.46,.10,.72,.98]],'autopaint',k,10 if fine else 6); turned(m,[(0,-.02),(.075,0),(.075,.02),(0,.03)],10,['zincsteel','packcream','packcream'],T_=T((.47,0,.90),ry=np.pi/2)); rod(m,(.28,-.33,.99),(.28,.33,.99),.015,'zincsteel',5); [bx(m,(.27,s*.33,.99),(.045,.11,.045),'blackmetal') for s in(-1,1)]
    for s in(-1,1): face(m,[[(.36-.13*t-.05*e,s*(.07+.19*e),.84-.54*t) for e in(0,.5,1.)] for t in(0,.33,.66,1.)],'autopaint',(1,0,0),smooth=True,rnd=k); face(m,[[(.345-.13*t-.05*e,s*(.07+.19*e),.84-.54*t) for e in(0,.5,1.)] for t in(0,.33,.66,1.)],'autopaint',(-1,0,0),smooth=True,rnd=k)
    loft(m,[[-.34,.06,.42,.62],[.0,.055,.36,.48],[.24,.05,.44,.62]],'autopaint',k,8 if fine else 5); loft(m,[[-.62,.08,.56,.72],[-.40,.12,.48,.74],[-.12,.09,.46,.70]],'autopaint',k,10 if fine else 6); loft(m,[[-.58,.11,.74,.82],[-.34,.14,.72,.84],[-.08,.10,.70,.80]],'blackmetal',.3,8 if fine else 5); bx(m,(.04,0,.31),(.28,.20,.17),'zincsteel'); rod(m,(.02,-.13,.24),(-.78,-.15,.27),.032,'satinsteel',6 if fine else 3); bx(m,(-.70,0,.78),(.42,.28,.02),'zincsteel'); bx(m,(-.88,0,.62),(.05,.13,.08),'mutered'); bx(m,(-.90,0,.48),(.02,.20,.14),'mutewhite')
    fine and [(rod(m,(.27,s*.24,1.0),(.25,s*.30,1.20),.006,'zincsteel',3),turned(m,[(.05,0),(.05,.015),(0,.02)],9,'zincsteel',T_=T((.245,s*.31,1.23),ry=-np.pi/2))) for s in(-1,1)]; rod(m,(-.08,.12,.28),(-.12,.30,.01),.012,'zincsteel',4); g.merge(m,W@T(rx=-.09))
def trike(g,W,c,fine):
    """three wheeler: painted nose and box, a bent frame, a tall windscreen and a slack hood of clear plastic gone dull"""
    m=M(); k=GLOSS.get(c,.968); tyre(g,W,1.00,0,.235,.11,fine); [tyre(g,W,-.52,s*.44,.235,.12,fine) for s in(-1,1)]; guard(m,1.00,.235,.16,15,165,'blackmetal',.4,fine)
    loft(m,[[.60,.34,.30,.84],[.74,.36,.30,.90],[.90,.27,.42,.88],[1.06,.13,.52,.78]],'autopaint',k,12 if fine else 6,3.4); turned(m,[(0,-.02),(.085,0),(.085,.025),(0,.035)],12,['blackmetal','packcream','packcream'],T_=T((1.035,0,.70),ry=np.pi/2)); [rod(m,(1.0,s*.075,.235),(.90,s*.07,.55),.022,'zincsteel',5) for s in(-1,1)]; bx(m,(.20,0,.30),(.95,.74,.07),'blackmetal'); [loft(m,[[-.90,.30,.34,.62],[-.84,.42,.30,.66],[-.16,.42,.30,.66],[-.08,.36,.32,.60]],'autopaint',k,12 if fine else 6,5.)]
    loft(m,[[-.42,.20,.66,.78],[-.30,.25,.66,.80],[.02,.25,.66,.78],[.10,.18,.66,.74]],'blackmetal',.3,8 if fine else 5); loft(m,[[-.50,.20,.72,1.16],[-.44,.24,.72,1.22],[-.38,.20,.72,1.16]],'blackmetal',.3,8 if fine else 5); rod(m,(.58,-.32,1.02),(.58,.32,1.02),.016,'blackmetal',5); rod(m,(.72,0,.84),(.58,0,1.02),.022,'blackmetal',5); bx(m,(-.99,0,.66),(.34,.56,.30),'packyellow'); bx(m,(-.99,0,.79),(.30,.50,.06),'laneshade'); [bx(m,(-.91,s*.33,.46),(.02,.10,.07),'mutered') for s in(-1,1)]
    E=[(.78,.88),(.56,1.52),(.40,1.72),(.14,1.80),(-.46,1.79),(-.70,1.66),(-.80,1.16),(-.82,.64)]
    for s in(-1,1): [rod(m,(p[0],s*.42,p[1]),(q[0],s*.42,q[1]),.018,'blackmetal',5 if fine else 3) for p,q in zip(E[:-1],E[1:])]; rod(m,(.14,s*.42,1.80),(.20,s*.42,.34),.014,'blackmetal',4)
    [rod(m,(x,-.42,z),(x,.42,z),.016,'blackmetal',4) for x,z in((.78,.88),(.40,1.72),(-.46,1.79),(-.80,1.16))]; e=np.linspace(-.41,.41,5 if fine else 2); sheet2(m,[[(.785-.22*t+.03*(1-(y/.41)**2),y,.90+.62*t) for y in e] for t in(0,.5,1.)],'clearpane',(1,0,.35),.9); rod(m,(.80,.05,.95),(.70,-.16,1.26),.008,'blackmetal',3)
    top=E[1:8]; w=np.linspace(0,1,13 if fine else 2); slack=lambda i,y:.030*np.sin(y*17.+i*1.9)+.05*np.cos(y*3.4); sheet2(m,[[(x+(.02*np.sin(y*13+i) if i>3 else 0),y,z+(slack(i,y)-.02 if 0<i<5 else 0)) for y in(-.43+.86*w)] for i,(x,z) in enumerate(top)],'dullvinyl',(-.2,0,1),.5)
    for s in(-1,1):   # side sheets: gathered, tied back behind the door
        X=np.linspace(-.80,.16,17 if fine else 3); rows=[]
        for t in np.linspace(0,1,8 if fine else 2): rows.append([(x+.05*t*np.sin(9*x)+(.06*t if x>0 else 0),s*(.475+.045*np.sin(x*21.+t*2.6)*(.25+t)+.03*t),(1.78 if x>-.5 else 1.78-.46*(-.5-x)/.3)*(1-t)+(.50+.07*np.sin(x*11.))*t) for x in X])
        sheet2(m,rows,'dullvinyl',(0,s,0),.5)
    fine and [(rod(m,(.60,s*.30,1.03),(.66,s*.50,1.22),.008,'blackmetal',3),bx(m,(.66,s*.53,1.25),(.03,.12,.15),'blackmetal')) for s in(-1,1)]; g.merge(m,W)
def bikes(at):
    """delivery machines left at a market. at: [x, y, heading, kind, paint]: s step-through with white leg shields, m heavy motorcycle with cases, k three wheeler under a hood of clear plastic"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); [dict(k=trike,m=motorcycle,s=cub)[k](g,T((x,y,.05),rz=np.radians(a)),c,fine) for x,y,a,k,c in at]; out.append(S)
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
MAKE=dict(marketshops=marketshops,streamreach=streamreach,streamplain=streamplain,streamdeck=streamdeck,tentbridge=tentbridge,greenarcade=greenarcade,foodrow=foodrow,southgate=southgate,eastgate=eastgate,westgate=westgate,courthall=courthall,officeblock=officeblock,bikes=bikes,lanesheds=lanesheds,roadshops=roadshops,mouth=mouth,mouthwires=mouthwires,roadside=roadside,winterrow=winterrow,parkedwheels=parkedwheels)
