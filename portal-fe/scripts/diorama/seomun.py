"""Covered market in the middle of a city: streets under white vaults that meet beneath glass domes, the blocks of shops between them, stalls and carts, the gates, and a monorail station over the road beside it.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from sights import rod
from seafront import quad
from sayuwon import A_,ccw,side,lid,body,railing
E4=np.eye(4); UP=A_([0,0,1])
def bx(g,c,size,mat,W=None,rnd=.5): box(g,c,size,0,I[mat],rnd,T=W)
def put_(W,p): p=A_(p); return p@W[:3,:3].T+W[:3,3]
def pane(g,W,x0,x1,z0,z1,mat,y=0.,rnd=.5,cell=(1.,1.)):
    """upright rectangle facing the front of W. cell: size of the panes drawn on glass"""
    quad(g,put_(W,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)]),mat,[(x0/cell[0],z0/cell[1]),(x1/cell[0],z0/cell[1]),(x1/cell[0],z1/cell[1]),(x0/cell[0],z1/cell[1])],rnd)
def beam(g,p,q,w,h,mat,rnd=.5):
    p,q=A_(p),A_(q); d=q-p; L=float(np.linalg.norm(d))
    if L<.02: return
    x=d/L; y=np.cross(UP,x); y/=np.linalg.norm(y); bx(g,(0,0,0),(L,w,h),mat,frame((p+q)/2,x,y,np.cross(x,y)),rnd)
def wall_(a,b,z=0.): a,b=A_(a),A_(b); return T((*a[:2],z),rz=np.arctan2(*(b-a)[:2][::-1]))   # x runs from a to b, the outside of a ring that runs anticlockwise is in front
def twin(g,P,mat,rnd=.5): P=A_(P); n=len(P); g.add(P,[list(range(n)),list(range(n))[::-1]],None,I[mat],rnd)
# ---------------------------------------------------------------- letters
_C=dict(zip('ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ',([[(0,.92),(.95,.92),(.80,0)]],[[(.05,1),(.05,.06),(1,.06)]],[[(1,.94),(.05,.94),(.05,.06),(1,.06)]],[[(.02,.96),(.95,.96),(.95,.53),(.05,.53),(.05,.05),(1,.05)]],[[(.05,.94),(.95,.94),(.95,.06),(.05,.06),(.05,.94)]],[[(.08,1),(.08,.05),(.92,.05),(.92,1)],[(.08,.52),(.92,.52)]],[[(.52,1),(.46,.55),(0,.02)],[(.47,.56),(1,.02)]],[[(.5+.48*np.cos(a),.5+.48*np.sin(a)) for a in np.linspace(0,2*np.pi,11)]],[[(.02,.95),(.98,.95)],[(.5,.95),(.44,.5),(0,.02)],[(.46,.52),(1,.02)]],[[(.34,1.06),(.66,1.06)],[(.02,.80),(.98,.80)],[(.5,.80),(.44,.42),(0,.02)],[(.46,.44),(1,.02)]],[[(0,.92),(.95,.92),(.80,0)],[(.05,.5),(.88,.5)]],[[(1,.95),(.05,.95),(.05,.06),(1,.06)],[(.05,.5),(.95,.5)]],[[(0,.94),(1,.94)],[(0,.06),(1,.06)],[(.28,.94),(.28,.06)],[(.72,.94),(.72,.06)]],[[(.3,1.04),(.7,1.04)],[(0,.80),(1,.80)],[(.5+.38*np.cos(a),.30+.32*np.sin(a)) for a in np.linspace(0,2*np.pi,9)]])))
_V={'ㅏ':(1,[[(.30,1),(.30,0)],[(.30,.52),(1,.52)]]),'ㅑ':(1,[[(.30,1),(.30,0)],[(.30,.66),(1,.66)],[(.30,.38),(1,.38)]]),'ㅓ':(1,[[(.75,1),(.75,0)],[(0,.52),(.75,.52)]]),'ㅕ':(1,[[(.75,1),(.75,0)],[(0,.66),(.75,.66)],[(0,.38),(.75,.38)]]),'ㅣ':(1,[[(.55,1),(.55,0)]]),'ㅐ':(1,[[(.22,1),(.22,0)],[(.85,1),(.85,0)],[(.22,.52),(.85,.52)]]),'ㅔ':(1,[[(.42,1),(.42,0)],[(.95,1),(.95,0)],[(0,.52),(.42,.52)]]),'ㅗ':(0,[[(.5,1),(.5,.06)],[(0,.06),(1,.06)]]),'ㅜ':(0,[[(0,.94),(1,.94)],[(.5,.94),(.5,0)]]),'ㅠ':(0,[[(0,.94),(1,.94)],[(.32,.94),(.32,0)],[(.68,.94),(.68,0)]]),'ㅡ':(0,[[(0,.5),(1,.5)]])}
for _d,_s in zip('ㄲㄸㅃㅆㅉ','ㄱㄷㅂㅅㅈ'): _C[_d]=[[(x*.46+o,y) for x,y in p] for o in(0,.54) for p in _C[_s]]
_V.update({'ㅛ':(0,[[(.32,1),(.32,.06)],[(.68,1),(.68,.06)],[(0,.06),(1,.06)]]),'ㅘ':(1,[[(-.78,.24),(-.78,.06)],[(-1.5,.06),(-.06,.06)],[(.30,1),(.30,0)],[(.30,.52),(1,.52)]]),'ㅝ':(1,[[(-1.5,.24),(-.02,.24)],[(-.78,.24),(-.78,-.10)],[(.75,1),(.75,-.14)],[(.02,-.02),(.75,-.02)]])})
HANJA={'西':[[(0,.95),(1,.95)],[(.10,.68),(.90,.68),(.90,.05),(.10,.05),(.10,.68)],[(.36,.95),(.36,.50),(.22,.32)],[(.64,.95),(.64,.42),(.85,.40)]],'門':[[(.05,0),(.05,.98),(.42,.98),(.42,.58),(.05,.58)],[(.05,.78),(.42,.78)],[(.95,0),(.95,.98),(.58,.98),(.58,.58),(.95,.58)],[(.58,.78),(.95,.78)]],'市':[[(.5,1.06),(.5,.86)],[(0,.84),(1,.84)],[(.16,.12),(.16,.60),(.84,.60),(.84,.12)],[(.5,.84),(.5,-.04)]],'場':[[(0,.62),(.34,.62)],[(.17,.92),(.17,.20)],[(0,.12),(.36,.24)],[(.48,1),(.90,1),(.90,.70),(.48,.70),(.48,1)],[(.48,.85),(.90,.85)],[(.40,.56),(1,.56)],[(.55,.56),(.40,.30)],[(.50,.42),(.95,.42),(.90,.02),(.78,.02)],[(.66,.42),(.42,.05)],[(.82,.42),(.58,0)]]}
LATIN=dict(A=[[(0,0),(.5,1),(1,0)],[(.2,.36),(.8,.36)]],C=[[(.95,.82),(.65,1),(.3,1),(.05,.72),(.05,.28),(.3,0),(.65,0),(.95,.18)]],E=[[(.95,1),(.08,1),(.08,0),(.95,0)],[(.08,.52),(.8,.52)]],K=[[(.08,1),(.08,0)],[(.92,1),(.1,.42)],[(.38,.62),(.95,0)]],L=[[(.1,1),(.1,0),(.92,0)]],M=[[(.02,0),(.1,1),(.5,.25),(.9,1),(.98,0)]],N=[[(.08,0),(.08,1),(.92,0),(.92,1)]],O=[[(.5+.47*np.cos(a),.5+.5*np.sin(a)) for a in np.linspace(0,2*np.pi,11)]],R=[[(.08,0),(.08,1),(.7,1),(.92,.84),(.92,.66),(.7,.5),(.08,.5)],[(.55,.5),(.95,0)]],S=[[(.92,.84),(.7,1),(.3,1),(.08,.82),(.1,.62),(.9,.38),(.92,.18),(.7,0),(.3,0),(.06,.16)]],T=[[(0,1),(1,1)],[(.5,1),(.5,0)]],U=[[(.08,1),(.08,.25),(.3,0),(.7,0),(.92,.25),(.92,1)]],W=[[(0,1),(.25,0),(.5,.8),(.75,0),(1,1)]]); LATIN['2']=[[(.08,.78),(.3,1),(.7,1),(.92,.78),(.85,.5),(.06,.02),(.96,.02)]]
def glyph(c):
    if c in LATIN: return LATIN[c]
    if c in HANJA: return HANJA[c]
    k=ord(c)-0xAC00; ini='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'[k//588]; v='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'[k%588//28]; f=('','ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ','ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ','ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ')[k%28]; up,V=_V[v]
    c_,v_,f_=((.02,.44,.56,.98) if f else (.02,.12,.56,.92),(.60,.40,.98,1.02) if f else (.60,-.02,.98,1.02),(.14,-.02,.92,.34)) if up else ((.16,.62,.84,1.02) if f else (.12,.50,.88,1.02),(.0,.38,1.,.55) if f else (.0,.0,1.,.40),(.14,-.04,.86,.27))
    if v=='ㅝ' and f: c_,v_,f_=(.10,.68,.50,1.02),(.60,.40,.98,1.02),(.14,-.04,.92,.24)   # room for the stroke under the ring
    fit=lambda Q,b:[[(b[0]+(b[2]-b[0])*x,b[1]+(b[3]-b[1])*y) for x,y in p] for p in Q]; return fit(_C[ini],c_)+fit(V,v_)+(fit(_C[f],f_) if f else [])
def word(g,W,text,x,z,e,mat,t=.13,deep=.10,pitch=1.10,wide=.94,lean=0.,y=0.):
    """letters e high in a row, their middle at x and their foot at z on the plane y of W"""
    for i,c in enumerate(text):
        if c==' ': continue
        o=A_([x+(i-(len(text)-1)/2)*e*pitch-e*wide/2,z])
        for s in glyph(c):
            P=A_(s)*[e*wide,e]; P[:,0]+=lean*P[:,1]; P+=o
            for p,q in zip(P[:-1],P[1:]): L=float(np.linalg.norm(q-p)); u=(q-p)/max(L,1e-6); m=(p+q)/2; bx(g,(0,0,0),(L+t*e*.7,deep,t*e),mat,W@frame((m[0],y-deep/2,m[1]),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
SIGN=(('yellow','blackmetal'),('postred','cleanwhite'),('cleanwhite','navy'),('navy','cleanwhite'),('cleanwhite','postred'),('blackmetal','yellow'),('postgreen','cleanwhite'),('skypaint','cleanwhite'),('boomyellow','postred'),('rosepaint','cleanwhite'))
TRADES=(('이불','침구','포목','커튼'),('한복','주단','자수','비단'),('신발','모자','가방','양말'),('내복','아동복','작업복','숙녀복'),('국수','만두','분식','우동','어묵','김밥'),('건어물','젓갈','약초','미역'),('그릇','주방','유기','소쿠리'),('채소','곡물','반찬','참기름'))
def board(g,W,x,z,w,h,r,fine,y=0.,deep=.16,up=False,trade=None):
    """name board of a shop: a coloured panel that says what is sold there"""
    m,ink=SIGN[int(r.integers(len(SIGN)))]; bx(g,(x,y-deep/2,z),(w,deep,h),m,W,.6)
    if not fine: return
    t=TRADES[int(r.integers(len(TRADES))) if trade is None else trade]; t=t[int(r.integers(len(t)))]; n=len(t); e=min(.60*w,.84*h/n/1.08) if up else min(.60*h,.84*w/n/1.12); q=1.14 if up else min(1.9,max(1.12,.62*w/n/e))
    for i,c in enumerate(t):
        o=(i-(n-1)/2)*e*q; cx,cz=(x,z-o) if up else (x+o,z)
        for s_ in glyph(c):
            P=(A_(s_)-.5)*[e*.92,e]+[cx,cz]
            for p,v in zip(P[:-1],P[1:]): u=(v-p)/max(float(np.linalg.norm(v-p)),1e-6)*.065*e; k=A_([-u[1],u[0]]); quad(g,put_(W,[(a,y-deep-.012,b) for a,b in(p-u-k,v+u-k,v+u+k,p-u+k)]),ink)
def word_(g,W,text,x,z,e,ink,y=0.,wide=1.12,t=.13):
    """letters e high painted on the plane y of W, the middle of the row at x and its foot at z"""
    for i,c in enumerate(text):
        if c==' ': continue
        for s_ in glyph(c):
            P=(A_(s_)-[.5,0])*[e*.92,e]+[x+(i-(len(text)-1)/2)*e*wide,z]
            for p,v in zip(P[:-1],P[1:]): u=(v-p)/max(float(np.linalg.norm(v-p)),1e-6)*t*e/2; k=A_([-u[1],u[0]]); quad(g,put_(W,[(a,y,b) for a,b in(p-u-k,v+u-k,v+u+k,p-u+k)]),ink)
# ---------------------------------------------------------------- the white roofs over the streets
def vault(g,fine,a,b,w=7.,h=8.4,rise=2.3,bays='vvvv',post=7.2,eave=(1.1,1.1),legs=(1,1),seed=1,boards=.75,spans=()):
    """one length of roof from a to b (x, y and the height of the ground). bays: v plain vault, s a bay that swells at its edges and has a round vent at its crown. eave: width of the sheet outside the gutters, right and left. legs: posts on the right and the left. spans: places (0 to 1) of cloth banners across the street"""
    a,b=A_(a),A_(b); d=b-a; L=float(np.hypot(*d[:2])); u=A_([*d[:2],0])/L; n=A_([-u[1],u[0],0]); N=len(bays); r=np.random.default_rng(seed); G=lambda s:a+d*s/L; nc=8 if fine else 6; F=np.linspace(0,np.pi,nc+1)
    for i,k in enumerate(bays):
        nt=(7 if fine else 5) if k=='s' else 2; P=[]
        for t in np.linspace(0,1,nt): sw=np.sin(np.pi*t)**.75 if k=='s' else 0.; c=G(L*(i+t)/N); hw=w/2+.80*sw; P.append(c+n*(-hw*np.cos(F))[:,None]+UP*(h+(rise+.30*sw)*np.sin(F)**.9)[:,None])
        P=A_(P); grid(g,P,I['arcsail'],smooth=True,rnd=.55); grid(g,P-[0,0,.05],I['arcsail'],smooth=True,rnd=.55,flip=True)
        if fine:
            for j in range(1,nc): [rod(g,p-[0,0,.10],q-[0,0,.10],.032,'arcwhite',4) for p,q in zip(P[:-1,j],P[1:,j])]
        if k=='s': c=G(L*(i+.5)/N)+UP*(h+rise+.28); lathe(g,[(.62,-.06),(.66,.05),(.42,.16),(.0,.24)],12 if fine else 8,I['postgrey'],c=c,cap=False); lathe(g,[(.0,-.16),(.60,-.14),(.62,-.06)],12 if fine else 8,I['stucco'],c=c,cap=False)
    for i in range(N*(2 if fine else 1)+1):
        c=G(L*i/(N*(2 if fine else 1))); whole=not fine or i%2==0; Q=c+n*(-(w/2)*np.cos(F))[:,None]+UP*(h+rise*np.sin(F)**.9-.12)[:,None]
        if not whole and bays[i//2]=='s': continue
        [rod(g,p,q,(.085 if fine else .11) if whole else .05,'arcwhite',6 if fine and whole else 4) for p,q in zip(Q[:-1],Q[1:])]
        if whole and fine: rod(g,Q[0],Q[-1],.030,'postgrey',4)
    for s,e,l in((-1,eave[0],legs[0]),(1,eave[1],legs[1])):
        o=n*s*w/2; beam(g,a+o+UP*(h-.14),b+o+UP*(h-.14),.30,.44,'arcwhite')
        if e: p,q=a+o+UP*(h-.02),b+o+UP*(h-.02); V=[p,q,q+n*s*e+UP*.34,p+n*s*e+UP*.34]; twin(g,V,'arcwhite',.4); fine and [beam(g,p+(q-p)*t-UP*.03,p+(q-p)*t+n*s*e+UP*.31,.05,.05,'arcwhite') for t in np.linspace(.01,.99,max(2,int(L/1.8)))]
        if not l: continue
        m=max(1,int(round(L/post)))
        for i in range(m+1):
            c=G(L*i/m)+o; c=c+u*(.25 if i==0 else -.25 if i==m else 0); lathe(g,[(.17,-.2),(.17,h-.3)],10 if fine else 6,I['arcwhite'],c=c,cap=False,rnd=.4)
            if not fine: continue
            lathe(g,[(.24,0),(.24,.16),(.18,.20)],10,I['postgrey'],c=c,cap=False); z=c+UP*5.4; rod(g,z,z-n*s*1.05+UP*.10,.03,'blackmetal',4); lathe(g,[(.05,-.02),(.24,-.16),(.22,-.30),(.0,-.38)],8,I['ledline'],c=z-n*s*1.05,cap=False)
            if r.random()<boards:
                W=frame(c-n*s*.62+UP*(4.1+r.uniform(0,.5)),n,u*-1.,UP); k=np.random.default_rng(r.integers(1<<30)); e_=int(k.integers(1<<30)); hh=float(k.uniform(1.3,2.3))
                if k.random()<.22:   # a lit disc on a bracket in place of an upright board
                    for q in(0,np.pi): m_=M(); lathe(m_,[(0,0),(.52,0),(.52,.07),(0,.07)],16,I['purple' if e_%2 else 'postred']); lathe(m_,[(0,.071),(.44,.071),(.44,.085),(0,.085)],16,I['rosepaint' if e_%2 else 'cleanwhite']); g.merge(m_,W@T((0,0,.5),rz=q)@T(rx=np.pi/2)); word_(g,W@T(rz=q),('솜','약','실','옷')[e_%4],0,.28,.5,'cleanwhite' if e_%2 else 'postred',y=-.10)
                else: [board(g,W@T(rz=q),0,0,.72,hh,np.random.default_rng(e_),True,up=True,deep=.08) for q in(0,np.pi)]
    for t in spans:
        c=G(L*t)+UP*(h-2.7); W=frame(c,n*-1,u,UP); bx(g,(0,0,0),(w*.92,.03,.98),'skycloth',W)
        if fine:
            for f in(1,-1): V=W@T(rz=0 if f>0 else np.pi); bx(g,(0,-.02,0),(w*.60,.02,.96),'arcwhite',V); [bx(g,(w*.40+.16*q,-.02,0),(.09,.02,.9),'skypaint',V) for q in(0,1,2)]; lathe_=M(); lathe(lathe_,[(0,0),(.30,0),(.30,.02),(0,.02)],12,I['ringorange']); g.merge(lathe_,V@T((-w*.36,-.03,0),rx=np.pi/2)); word_(g,V,'불조심',0,-.02,.42,'postred',y=-.035,wide=1.25); word_(g,V,'시장 안전',0,-.40,.24,'navy',y=-.035,wide=1.3)
            [rod(g,c+n*s*w*.46+UP*.4,c+n*s*w*.5+UP*.5,.012,'blackmetal',3) for s in(-1,1)]
def vaultways(ways):
    """roofs over the streets of a market, see vault"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); [vault(S.g('b'),fine,**w) for w in ways]; out.append(S)
    return out[0],out[1],[]
def crossdome(at,r=4.5,z=11.0,leg=5.4,turn=0.):
    """glass dome over a crossing of two roofed streets, in a white ring cut in scallops, on four posts. at: [x, y, height of the ground, size, half the width of the street along x, and of that along y]; sheets close the corners between the roofs"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for x,y,z0,k,hx,hy in at:
            c=A_([x,y,z0]); R=r*k; n=40 if fine else 20; a=np.linspace(0,2*np.pi,n+1); ro=(R+1.55)*(1+.075*np.abs(np.sin(5*a+turn))); ring=lambda rr,zz:c+np.c_[rr*np.cos(a),rr*np.sin(a),np.full(n+1,zz)]
            P=np.stack([ring(ro,z-.75),ring((ro+R)/2,z-.12),ring(np.full(n+1,R),z)],1); grid(g,P,I['arcsail'],smooth=True,rnd=.6); grid(g,P-[0,0,.05],I['arcsail'],smooth=True,rnd=.6,flip=True)
            p=np.linspace(0,np.pi/2,7 if fine else 5); D=np.stack([c+np.c_[R*np.cos(q)*np.cos(a),R*np.cos(q)*np.sin(a),np.full(n+1,z+R*.62*np.sin(q))] for q in p[:-1]]+[c+np.c_[np.zeros(n+1),np.zeros(n+1),np.full(n+1,z+R*.62)]],1); grid(g,D,I['cobaltglass'],smooth=True,rnd=.5); grid(g,D-[0,0,.08],I['arcsail'],smooth=True,rnd=.5,flip=True)
            for j in range(10): q=a[j*n//10]; V=c+np.c_[(R+.03)*np.cos(p)*np.cos(q),(R+.03)*np.cos(p)*np.sin(q),z+(R+.03)*.62*np.sin(p)]; [rod(g,u_,v_,.055 if fine else .08,'arcwhite',4) for u_,v_ in zip(V[:-1],V[1:])]
            C=ring(np.full(n+1,R),z); [rod(g,u_,v_,.12,'arcwhite',5 if fine else 3) for u_,v_ in zip(C[:-1:1 if fine else 2],C[1::1 if fine else 2])]; lathe(g,[(.5,-.02),(.34,.26),(0,.34)],8,I['arcwhite'],c=c+[0,0,z+R*.62],cap=False)
            for s in((-1,-1),(1,-1),(1,1),(-1,1)):
                f=c+[s[0]*leg*k,s[1]*leg*k,0]; lathe(g,[(.24,-.2),(.24,z-.9)],10 if fine else 6,I['arcwhite'],c=f,cap=False); v=A_([-s[0],-s[1],0])/2**.5; [rod(g,f+[0,0,z-2.6],f+v*q+[0,0,z-.5],.08,'arcwhite',5) for q in(1.6,)]; rod(g,f+[0,0,z-.9],c+[R*s[0]*.71,R*s[1]*.71,z-.05],.14,'arcwhite',6 if fine else 4)
            for s in((-1,-1),(1,-1),(1,1),(-1,1)): e=(R+1.4)*2**-.5; V=c+A_([[e,e,z-.66],[5.02,hx,z-2.5],[5.06,5.06,z-2.26],[hy,5.02,z-2.5]])*[s[0],s[1],1]; twin(g,V[[0,1,2]],'arcwhite',.5); twin(g,V[[0,2,3]],'arcwhite',.5)
            if fine: [rod(g,c+[R*np.cos(q),R*np.sin(q),z-.35],c+[-R*np.cos(q),-R*np.sin(q),z-.35],.05,'arcwhite',4) for q in(.79,2.36)]; lathe(g,[(.0,-.5),(.5,-.44),(.52,-.3),(.1,-.2)],10,I['ledline'],c=c+[0,0,z-.4],cap=False)
        out.append(S)
    return out[0],out[1],[pt('seomun_dome',at[0][0],at[0][1]-3,at[0][2]+z+r*.62)]
def sidecanopy(rows,lamps=True):
    """canopies along a street: posts in a row carry a dark gutter, arched ribs reach out from it over the street and the shops, and white membranes stretched between the ribs are cut in scallops. rows: [[x, y, z], [x, y, z], reach over the street (to the right of the way from the first point to the second), reach behind, height of the gutter]"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for a,b,D,B,h in rows:
            a,b=A_(a),A_(b); L=float(np.hypot(*(b-a)[:2])); m=max(1,int(round(L/5.))); u=(b-a)/L; o=A_([u[1],-u[0],0]); rz=lambda v:h+.35+1.75*np.sin(min(1.,abs(v))*np.pi*.62); nv=7 if fine else 5; nt=5 if fine else 3
            rib=lambda c,s,R,k:[c+o*s*R*v+UP*(rz(v)-(0 if s>0 else .35*v)) for v in np.linspace(0,1,k)]
            for i in range(m+1):
                c=a+(b-a)*i/m
                for s,R in((1,D),(-1,B)):
                    if not R: continue
                    Q=rib(c,s,R,9 if fine else 5); [beam(g,p,q,.10,.22 if fine else .24,'arcsteel') for p,q in zip(Q[:-1],Q[1:])]
                    if fine and s>0: rod(g,Q[-1],Q[-1]-[0,0,.35],.01,'blackmetal',3); lathe(g,[(.13,-.98),(.16,-.94),(.16,-.42),(.13,-.38)],6,I['nightlamp'],c=Q[-1],rnd=.2 if i%2 else .8)
                if i%2==0 or m<3:
                    lathe(g,[(.14,-.2),(.13,h)],10 if fine else 6,I['arcsteel'],c=c,cap=False)
                    if fine: rod(g,c+UP*(h-1.5),rib(c,1,D,9)[4],.05,'arcsteel',5); z=c+UP*(h-1.7); rod(g,z,z+o*.7+UP*.15,.03,'blackmetal',4); lathe(g,[(.05,.10),(.24,-.04),(.24,-.16),(.0,-.30)],10,I['ledline'],c=z+o*.7,cap=False); W=frame(z+o*.55-UP*.75,u*-1,o*-1,UP); lathe_=M(); lathe(lathe_,[(.0,0),(.42,0),(.42,.06),(.0,.06)],12,I['cleanwhite']); g.merge(lathe_,W@T(rx=np.pi/2)); bx(g,(0,-.075,.0),(.5,.02,.10),'navy',W); bx(g,(0,-.075,-.2),(.4,.02,.10),'postgreen',W)
                if i==m: break
                for s,R in((1,D),(-1,B)):
                    if not R: continue
                    P=[]
                    for t in np.linspace(0,1,nt): cut=1-.17*4*t*(1-t) if s>0 else 1.; P.append([a+(b-a)*(i+t)/m+o*s*R*v*cut+UP*(rz(v*cut)+.14-(0 if s>0 else .35*v)-.20*4*t*(1-t)*np.sin(np.pi*min(1,.15+.75*v))) for v in np.linspace(0,1,nv)])
                    P=A_(P); grid(g,P,I['nightsail'],smooth=True,rnd=.6,flip=s>0); grid(g,P-[0,0,.09],I['nightsail'],smooth=True,rnd=.6,flip=s<0); [rod(g,p,q,.022 if fine else .035,'arcsteel',3) for p,q in zip(P[:-1,-1],P[1:,-1])]
            beam(g,a+UP*(h+.10),b+UP*(h+.10),.62,.34,'postdark'); beam(g,a+UP*(h+.30),b+UP*(h+.30),.70,.06,'arcsteel')
            Q=[a+(b-a)*t+o*D*.55+UP*(rz(.55)-.12) for t in(0,1)]; rod(g,*Q,.06,'arcsteel',5 if fine else 3)
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- shops
def gable(g,q,z,rise,mat,rnd,over=.35):
    """two slopes over four corners, the ridge along the longer way"""
    q=ccw(q)
    if np.linalg.norm(q[1]-q[0])<np.linalg.norm(q[2]-q[1]): q=np.roll(q,-1,0)
    a,b,c,d=q; x=(b-a)/np.linalg.norm(b-a)*over; y=(d-a)/np.linalg.norm(d-a)*over; a,b,c,d=a-x-y,b+x-y,c+x+y,d-x+y; e,f=(b+c)/2,(a+d)/2; k=rise*.12
    for P in([(*a,z-k),(*b,z-k),(*e,z+rise),(*f,z+rise)],[(*c,z-k),(*d,z-k),(*f,z+rise),(*e,z+rise)]): L=np.linalg.norm(A_(P[1])-A_(P[0])); W=np.linalg.norm(A_(P[3])-A_(P[0])); quad(g,P,mat,[(0,0),(L,0),(L,W),(0,W)],rnd); quad(g,A_(P)[::-1]-[0,0,.05],mat,[(0,W),(L,W),(L,0),(0,0)],rnd)
    a,b,c,d=q; e,f=(b+c)/2,(a+d)/2; g.add([(*b,z),(*c,z),(*e,z+rise*.94)],[[0,1,2]],None,I['wallpale'],.4); g.add([(*d,z),(*a,z),(*f,z+rise*.94)],[[0,1,2]],None,I['wallpale'],.4)
def shed(g,q,z0,z1,mat,rnd,over=.3):
    """one slope over four corners: the first side lies at z0, the side across from it at z1"""
    a,b,c,d=A_(q); x=(b-a)/np.linalg.norm(b-a)*over; y=(d-a)/np.linalg.norm(d-a)*over; P=A_([(*(a-x-y),z0),(*(b+x-y),z0),(*(c+x+y),z1),(*(d-x+y),z1)]); L,W=np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[3]-P[0]); uv=[(0,0),(L,0),(L,W),(0,W)]; quad(g,P,mat,uv,rnd); quad(g,P[::-1]-[0,0,.06],mat,uv[::-1],rnd)
def parapet(g,q,z,h,mat,t=.18):
    q=ccw(q); [beam(g,(*(a+(b-a)/np.linalg.norm(b-a)*t/2),z+h/2),(*(b-(b-a)/np.linalg.norm(b-a)*t/2),z+h/2),t,h,mat) for a,b in zip(q,np.roll(q,-1,0)) if np.linalg.norm(b-a)>.3]
STOCK=(('blushpaint','discream','lilacwood','edgewhite','rosecloth','mintpaint','skycloth'),('rosecloth','lilacwood','discream','leafred','indigocloth','blushpaint','paleaqua'),('blackmetal','brownsteel','navy','maroon','wallpale','disc','discream'),('navy','slateviolet','disc','indigocloth','leafred','blackmetal','skycloth'),('ochrepanel','discream','maroon','zincsteel','wallpale','honeypanel','cleanwhite'),('ochrepanel','brownsteel','honeypanel','camopaint','discream','maroon','wallpale'),('zincsteel','cleanwhite','sheetgrey','discream','brownsteel','zincwhite','paleaqua'),('postgreen','ringorange','leafred','honeypanel','ochrepanel','discream','maroon'))
def front(g,W,L,low,fine,r,awn=.6,signs=True,unit=3.6,day=False):
    """ground storey of shops that stand open to the street: dark inside, goods on shelves, a name board over each and here and there an awning. day: under a white roof the back wall shows and the awnings are navy"""
    n=max(1,int(round(L/unit))); w=L/n; pane(g,W,0,L,0,low,'blackstone',y=.02)
    for i in range(n+1): bx(g,(min(max(w*i,.12),L-.12),-.06,low/2),(.24,.26,low),'wallpale',W)
    for i in range(n):
        x=w*(i+.5); k=np.random.default_rng(r.integers(1<<30)); q=k.random(); tr=int(k.integers(len(TRADES))); G_=STOCK[tr]
        if q<.16: [bx(g,(x,-.02,low*.06+low*.80*(j+.5)/(9 if fine else 1)),(w-.3,.05,low*.80/(9 if fine else 1)*.93),'sheetgrey' if k.random()<.5 else 'zincsteel',W) for j in range(9 if fine else 1)]
        elif q<.30: pane(g,W,x-w/2+.2,x+w/2-.2,.1,low-.5,'bayglass',y=-.03,cell=(1.1,2.6)); fine and [bx(g,(x+(w-.4)*t,-.05,low/2-.2),(.06,.06,low-.5),'cleanwhite',W) for t in(-.5,-.17,.17,.5)]
        elif fine:
            day and pane(g,W,x-w/2+.16,x+w/2-.16,.1,low-.4,'arcwall',y=.005); bx(g,(x,-.03,low-.62),(w-.5,.06,.07),'ledline',W)
            for z in(.34,.86,1.38,1.90): N=int(k.integers(5,10)); [(lambda hh:bx(g,(x-w/2+.3+(w-.6)*(j+.5)/N,-.05-.05*(z<.6),z-.20+hh/2),((w-.6)/N*k.uniform(.74,.96),.10+.10*(z<.6),hh),G_[int(k.integers(7))],W,k.random()))(k.uniform(.20,.42)) for j in range(N)]; bx(g,(x,-.05,z-.22),(w-.4,.16,.03),'wallpale',W)
        else: [bx(g,(x+(w-.5)*(j-1)/3,-.04,1.1),((w-.5)/3.2,.08,1.5),G_[int(k.integers(7))],W) for j in range(3)]
        if signs: board(g,W,x,low+.12,w*.93,k.uniform(.72,.95),k,fine,y=-.05,trade=tr)
        if k.random()<awn: m=('postred','boomyellow','tarpblue','postgreen','rosecloth','cleanwhite','tarpblue','discream')[int(k.integers(8))]; m='awnnavy' if day and m=='tarpblue' else m; o=k.uniform(.9,1.5); V=put_(W,[(x-w*.47,-.1,low-.36),(x+w*.47,-.1,low-.36),(x+w*.47,-o,low-.90),(x-w*.47,-o,low-.90)]); twin(g,V,m,k.random()); fine and twin(g,put_(W,[(x-w*.47,-o,low-.90),(x+w*.47,-o,low-.90),(x+w*.47,-o,low-1.12),(x-w*.47,-o,low-1.12)]),m,k.random())
def windows(g,W,L,z,h,n,fine,r,w=1.7,hh=1.35,gap=3.0,mat='bayglass'):
    """rows of windows, one row to a storey"""
    m=int((L-.8)/gap)
    if m<1: return
    for s in range(n):
        for i in range(m):
            x=L/2+(i-(m-1)/2)*gap; zc=z+h*(s+.52)
            if r.random()<.08: continue
            fine and bx(g,(x,-.02,zc),(w+.14,.07,hh+.14),'cleanwhite',W); pane(g,W,x-w/2,x+w/2,zc-hh/2,zc+hh/2,mat,y=-.065,rnd=r.random(),cell=(w/2,hh))
            if fine: bx(g,(x,-.07,zc),(.05,.03,hh),'cleanwhite',W); r.random()<.22 and bx(g,(x+w*.9,-.22,zc-.45),(.8,.34,.6),'cleanwhite',W)
LITWALL=dict(creampaint='arcwall',ivorypaint='arcwall',wallwhite='arcwhite',wallpale='arcwhite',stonepanel='arcwhite')
def shop(g,q,h,n,wall,top,fine,r,fronts=(),z=0.,low=3.2,over=None,under=0.,tiled=()):
    """building of a market block on its outline: shops below on the sides named in fronts, windows above, a roof as seen from the air. under: height up to which the sides with shops stand beneath a white roof; tiled: sides clad in pale tiles, with wide windows and one long board. top: ('flat', material), ('gable', shade) or ('shed', shade, rise) of coloured sheets, or ('tile',)"""
    q=ccw(q); N=len(q)
    for i in range(N):
        a,b=q[i],q[(i+1)%N]; L=float(np.linalg.norm(b-a))
        if L<.3: continue
        W=wall_(a,b,z); f=i in fronts; rw=.35+.4*((i*7+int(h*10))%5)/5; hu=min(h,under) if f and under and i not in tiled else 0.
        if hu>low: side(g,a,b,z+low,z+hu,LITWALL.get(wall,wall),rnd=rw)
        side(g,a,b,z+(max(low,hu) if f else -.4),z+h,wall,rnd=rw) if h>hu else None
        if f: front(g,W,L,low,fine,r,day=True)
        if i in tiled: tilefront(g,W,L,low,h,n,fine,r,tiled[i]); continue
        if f and hu>low+2.6 and L>4:   # large boards between the windows
            m=int(L/3.9); k=np.random.default_rng(r.integers(1<<30)); [board(g,W,L/2+(e-(m-1)/2)*3.9,low+2.15,3.3,k.uniform(1.3,2.0),np.random.default_rng(k.integers(1<<30)),fine,y=-.10,deep=.12) for e in range(m) if k.random()<.42]
        if n>1 and L>3: windows(g,W@T((0,0,low+.25)),L,0,(h-low-.3)/(n-1),n-1,fine,r)
        if f and n>1 and L>5 and r.random()<.7: k=np.random.default_rng(r.integers(1<<30)); x=k.uniform(.15,.85)*L; e_=int(k.integers(1<<30)); [board(g,W@T((x,-.65,0),rz=q),0,low+1.9,.9,2.3,np.random.default_rng(e_),fine,up=True,deep=.1) for q in(np.pi/2,-np.pi/2)]
    c=q.mean(0); k=top[0]
    if k=='flat':
        lid(g,q,z+h,top[1],rnd=.5); parapet(g,q,z+h,.65,wall)
        ar=abs(area(q)); a=np.arctan2(*(q[1]-q[0])[::-1]); R=T((*c,z+h),rz=a); sz=ar**.5
        if ar>70: w=min(4.2,sz*.3); bx(g,(sz*.20,sz*.12,1.25),(w,w*.8,2.5),wall,R); bx(g,(sz*.20,sz*.12,2.56),(w+.3,w*.8+.3,.12),'concrete',R)
        for j in range(int(min(6,ar/35))):
            x,y=r.uniform(-.34,.34,2)*sz; t=r.random()
            if t<.35: lathe(g,[(.62,0),(.66,.5),(.62,1.15),(.3,1.35),(0,1.38)],8 if fine else 6,I['yellow' if t<.14 else 'skypaint' if t<.26 else 'zincsteel'],c=put_(R,(x,y,.2)),cap=False)
            else: bx(g,(x,y,.5),(.95,.42,.8),'cleanwhite' if t<.7 else 'sheetgrey',R); fine and lathe(g,[(.28,0),(.28,.02),(0,.02)],8,I['blackmetal'],c=put_(R,(x,y,.9)),cap=False)
    elif k=='gable': gable(g,q,z+h,top[2] if len(top)>2 else 1.3,'sheetroof',(top[1]+.5)/16)
    elif k=='tile': gable(g,q,z+h,1.6,'roof_tilemod',.3)
    elif k=='shed': shed(g,q,z+h,z+h+top[2],'sheetroof',(top[1]+.5)/16); [side(g,q[i],q[(i+1)%4],z+h,(z+h+(top[2] if i==2 else 0 if i==0 else 0 if i==1 else top[2]),z+h+(top[2] if i in(1,2) else 0)),wall) for i in(1,2,3)]
def tilefront(g,W,L,low,h,n,fine,r,seed):
    """front on a main road: pale tiles in courses, wide windows, one long yellow or dark board, a striped awning with warm lamps under it"""
    fh=(h-low-.5)/max(1,n-1); m=max(1,int(round(L/4.6))); gp=L/m
    if fine: [bx(g,(L/2,-.004,z),(L,.014,.022),'sheetgrey',W) for z in np.arange(low+.9,h,.62)]; [bx(g,(x,-.004,(low+.8+h)/2),(.022,.014,h-low-.8),'sheetgrey',W) for x in np.arange(.9,L,.93)]
    for s in range(n-1):
        zc=low+.95+fh*(s+.52)
        for i in range(m):
            x=gp*(i+.5); w=gp-1.2; bx(g,(x,-.05,zc),(w+.16,.10,1.62),'postgrey',W); pane(g,W,x-w/2,x+w/2,zc-.72,zc+.72,'bayglass',y=-.11,rnd=r.random(),cell=(w/3,1.44)); fine and [bx(g,(x+w*(e-1)/3-w/6,-.13,zc),(.05,.04,1.44),'sheetgrey',W) for e in(1,2)]; fine and (i+s)%2 and bx(g,(x+w*.3,-.30,zc-1.05),(.85,.36,.58),'cleanwhite',W)
    c,ink=(('boardyellow','blackmetal'),('blackmetal','cleanwhite'),('cleanwhite','navy'),('boardyellow','maroon'))[seed%4]; t=('카스테라 어묵','만두 국수','이불 커튼','약초 인삼','양말 모자')[seed%5]; bx(g,(L/2,-.22,low+.42),(L*.96,.42,1.15),c,W,.6); fine and word_(g,W,t,L/2,low+.08,.72,ink,y=-.445,wide=1.2)
    a=('discream','postred','awnnavy','discream')[seed%4]; k=max(2,int(L/.55)) if fine else 1
    for i in range(k): x0,x1=L*.02+L*.96*i/k,L*.02+L*.96*(i+1)/k; twin(g,put_(W,[(x0,-.4,low-.20),(x1,-.4,low-.20),(x1,-2.1,low-.78),(x0,-2.1,low-.78)]),a if i%2 or not fine else ('honeypanel' if a=='discream' else a),.6)
    fine and [lathe(g,[(0,-.10),(.10,0),(0,.10)],7,I['ledline'],c=put_(W,(x,-1.5,low-.95)),cap=False) for x in np.arange(.8,L-.4,1.5)]
def shops(rows,seed=5,under=0.,tiled=()):
    """blocks of shops, see shop. rows: [outline, height, storeys, wall, top, sides with shops]; tiled: [row, side, number of its board] of fronts on a main road"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
        for j,(q,h,n,wall,top,f) in enumerate(rows): shop(g,q,h,n,wall,top,fine,np.random.default_rng(r.integers(1<<30)),f,under=under,tiled={b:c for a,b,c in tiled if a==j})
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- stalls
CLOTH=(('navy','blackmetal','indigocloth','slateviolet','disc','postdark','navy'),('discream','rosecloth','indigocloth','edgewhite','leafred','lilacwood','cleanwhite'),('maroon','postred','navy','blackmetal','leafred','discream','indigocloth'),('lilacwood','rosecloth','edgewhite','paleaqua','disc','blushpaint','skycloth'))
SOFT=('blushpaint','paleaqua','discream','lilacwood','edgewhite','rosecloth','mintpaint','creampaint','skycloth','cleanwhite')
def hung(m,x,y,z,w,h,mat,k,r):
    """garment on a hanger, seen from the front and the back: 0 coat or shirt, 1 trousers, 2 dress"""
    t=r.random(); s=w/2
    if k==1: [twin(m,[(x+a*s,y,z-h),(x+b*s,y,z-h),(x+c*s,y,z),(x+d*s,y,z)],mat,t) for a,b,c,d in((-.95,-.12,0.,-.80),(.12,.95,.80,0.))]
    elif k==2: twin(m,[(x-s*1.05,y,z-h),(x+s*1.05,y,z-h),(x+s*.5,y,z-h*.42),(x+s*.72,y,z-.03),(x-s*.72,y,z-.03),(x-s*.5,y,z-h*.42)],mat,t)
    else: twin(m,[(x-s*.78,y,z-h),(x+s*.78,y,z-h),(x+s*.70,y,z-.08),(x+s*.28,y,z),(x-s*.28,y,z),(x-s*.70,y,z-.08)],mat,t); [twin(m,[(x+e*s*.70,y-.01,z-.08),(x+e*s*1.12,y-.02,z-h*.62),(x+e*s*.86,y-.02,z-h*.66),(x+e*s*.66,y-.01,z-.30)],mat,t) for e in(-1,1)]
RACK=(('navy','postdark','blackmetal','slateviolet','navy','olivedrab','hullskin','umberboard','camopaint','postdark'),('discream','cleanwhite','indigocloth','blushpaint','postdark','rosecloth','slateviolet','cleanwhite','navy','drumgrey'),('navy','camopaint','postdark','blackmetal','umberboard','olivedrab','navy','hullskin','indigocloth','drumgrey'),('maroon','umberboard','drumgrey','postdark','slateviolet','leafred','hullskin','navy','discream','blackmetal'))
def worn(m,at,z,h,mat,r,w=.46,fine=1):
    """coat on a hanger seen from the front, with folds down the cloth and sleeves beside it. at: place and frame on the rail"""
    s=w/2; t=r.random(); u=np.array([-1,-.5,0,.5,1.]) if fine else np.array([-1,0,1.]); F=r.uniform(.03,.11,(2,len(u))); F[:,0]=F[:,-1]=.01; F[1]+=.03
    P=[at(x*s*.90,-.05-.03*(1-abs(x)),z-.03-.09*abs(x)**1.5) for x in u]+[at(x*s*(.92+.10*q),-.05-F[q][i],z-(h*.42 if q==0 else h)) for q in(0,1) for i,x in enumerate(u)]; n=len(u)
    m.add(A_(P),[[q*n+i+n,q*n+i+n+1,q*n+i+1,q*n+i] for q in(0,1) for i in range(n-1)],None,I[mat],t)
    for e in((-1,1) if fine else ()): V=[at(e*s*.88,-.05,z-.10),at(e*s*1.02,-.13,z-h*.40),at(e*s*1.24,-.05,z-h*.40),at(e*s*.96,-.14,z-h*.84),at(e*s*1.20,-.06,z-h*.84)]; m.add(A_(V),[g if e>0 else g[::-1] for g in([0,1,2],[1,3,4,2])],None,I[mat],t)
    if fine and r.random()<.45: m.add(A_([at(0,-.095,z-.26),at(s*.24,-.075,z-.045),at(-s*.24,-.075,z-.045)]),[[0,1,2]],None,I['drumgrey' if mat!='drumgrey' else 'postdark'],t)
def packed(m,at,x0,x1,z,h,cols,r,pitch,d=.22,stripe=False):
    """clothes close together on a rail, each seen from its edge: a fold that stands out towards the viewer, higher at the hook and sloping over the shoulder"""
    n=max(2,int(round((x1-x0)/pitch))); w=(x1-x0)/n; c=cols[int(r.integers(len(cols)))]
    for i in range(n):
        if stripe or r.random()<.72: c=cols[(i%2) if stripe else int(r.integers(len(cols)))]
        x=x0+w*(i+.5); e=r.uniform(-.3,.3)*w; q=r.uniform(.8,1.12); b=h*r.uniform(.88,1.03)
        m.add(A_([at(x,-.01,z),at(x+e*.5,-d*q,z-.13*(d>.15)),at(x+e,-d*q*1.1,z-b),at(x-w*.52,0,z-.05),at(x-w*.52,-.01,z-b),at(x+w*.52,0,z-.05),at(x+w*.52,-.01,z-b)]),[[3,4,2,1],[3,1,0],[1,2,6,5],[1,5,0]],None,I[c],r.random())
def rack(m,path,v,fine,r,corner=False):
    """wall of clothes with its front at -Y: three rails one over the other up to the eave, and a trolley of folded ones in front with a price on paper over its edge. path: points of the rail with the heading of its front; over a corner the rail and the trolley bend"""
    P=np.array(path,float); D=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; L=D[-1]; C=RACK[v%4]
    def at(x,y,z): i=min(max(int(np.searchsorted(D,x))-1,0),len(D)-2); t=(x-D[i])/(D[i+1]-D[i]); p=P[i]*(1-t)+P[i+1]*t; a=p[2]; return (p[0]-y*np.sin(a),p[1]+y*np.cos(a),z)
    for z in(2.86,2.04,1.24): [rod(m,at(a,0,z),at(b,0,z),.016 if fine else .025,'zincsteel',4 if fine else 3) for a,b in zip(D[:-1],D[1:])]
    [rod(m,at(x,.03,0),at(x,.03,2.9),.018,'zincsteel',3) for x in((.02,L-.02) if fine and not corner else ())]
    m.add(A_([at(x,.12,z) for z in(.1,2.95) for x in D]),[[i,i+1,len(D)+i+1,len(D)+i] for i in range(len(D)-1)],None,I['blackstone'],.5)
    face=v%4 in(0,3) or corner; n=max(3,int(round(L/(.27 if fine else .5))))
    if face:
        for i in range(n):
            vest=corner and i==n//2; on=lambda x,y,z,o=L*(i+.5)/n,y0=-.13 if vest else -.05*(i%2):at(min(max(o+x,0),L),y+y0,z); worn(m,on,2.84-r.uniform(0,.03),.66 if vest else r.uniform(.72,.82),'boardyellow' if vest else C[int(r.integers(10))],r,.46 if fine else .56,fine)
            if vest: [m.add(A_([on(-.21,-.13,z),on(.21,-.13,z),on(.21,-.13,z+.05),on(-.21,-.13,z+.05)]),[[0,1,2,3]],None,I['cleanwhite'],.5) for z in(2.34,2.48)]   # a work waistcoat with bright bands
    else: packed(m,at,0,L,2.84,.80,C,r,.088 if fine else .32)
    packed(m,at,0,L,2.02,.79,C,r,.080 if fine else .32); packed(m,at,0,L,1.22,.66,(C[5],C[7]) if v%4==1 else C,r,.056 if fine else .32,.12,stripe=v%4==1)
    k=len(D)-1 if corner else 1; G=D if corner else np.linspace(0,L,k+1)
    for z,a,b,mt in((.60,-.28,-.90,'drumgrey'),(.16,-.34,-.84,'zincsteel')):
        V=[at(x,y,z) for y in(b,a) for x in G]; m.add(A_(V),[[i,i+1,k+1+i+1,k+1+i] for i in range(k)],None,I[mt],.5); m.add(A_([at(x,b,z-q) for q in(.05,0) for x in G]),[[i,i+1,k+1+i+1,k+1+i] for i in range(k)],None,I[mt],.5)
    m.add(A_([at(x,-.40,q) for q in(0,.56) for x in G]),[[i,i+1,k+1+i+1,k+1+i] for i in range(k)],None,I['blackstone'],.5)
    [rod(m,at(x,y,0),at(x,y,.60),.016,'zincsteel',3) for x in((.04,L-.04) if fine else ()) for y in(-.86,)]
    def slab(x,w,y0,y1,z,h,mat,t):
        V=A_([at(x+a*w,y,q) for q,i in((z,1.),(z+h,.90)) for a,y in((-.5*i,y0),(.5*i,y0),(.5*i,y1),(-.5*i,y1))]); m.add(V,[[0,1,5,4],[1,2,6,5],[3,0,4,7],[4,5,6,7]],None,I[mat],t)
    n=max(3,int(round(L/(.29 if fine else .7))))
    for i in range(n):
        x=L*(i+.5)/n; w=L/n*.94; z=.60; c=C[int(r.integers(10))]
        for _ in range(int(r.integers(2,5)) if fine else 1): h=r.uniform(.045,.085)*(1 if fine else 3); slab(x+r.uniform(-.01,.01),w*r.uniform(.88,1),-.90+r.uniform(0,.04),-.36,z,h,c if r.random()<.6 else C[int(r.integers(10))],r.random()); z+=h
        if fine and r.random()<.62: q=r.uniform(.15,.34); slab(x,w*.96,-.82,-.42,.17,q,('postdark','umberboard','leafred','ochrepanel','hullskin','drumgrey','slateviolet','blackmetal')[int(r.integers(8))],r.random())
    for x in(np.arange(.24,L-.1,.44 if not corner else .40) if fine else np.arange(.45,L,.9)):
        x+=r.uniform(-.05,.05); w,h=r.uniform(.11,.145),r.uniform(.20,.30); q=r.uniform(-.02,.02); V=[at(x-w,-.935,.62-h+q),at(x+w,-.935,.62-h-q),at(x+w,-.915,.63),at(x-w,-.915,.63)]; m.add(A_(V),[[0,1,2,3]],None,I['cleanwhite'],r.random())
        if fine: [m.add(A_([at(x-w*.7,-.945,z),at(x-w*.7+e,-.945,z),at(x-w*.7+e,-.94,z+.022),at(x-w*.7,-.94,z+.022)]),[[0,1,2,3]],None,I['postdark'],.5) for z,e in((.55,w*r.uniform(.8,1.4)),(.49,w*r.uniform(.6,1.3)),(.44,w*r.uniform(.5,1.2))) if z>.64-h]
def stall(k,v,fine):
    """one stand 2.4 m wide with its front at -Y. k: c clothes, b bedding, s shoes and boxes, f food counter with stools, p produce, j jars, t stand under a tarpaulin, C wall of clothes up to an eave, K the same round a corner"""
    m=M(); r=np.random.default_rng(ord(k)*31+v); R=lambda a,b,q=.016,mt='zincsteel':rod(m,a,b,q if fine else q*1.6,mt,4 if fine else 3)
    if k=='c':
        P=CLOTH[v%4]; [R((x,.05,0),(x,.05,2.42)) for x in(-1.15,1.15)]; [R((-1.17,.05,z),(1.17,.05,z)) for z in(2.40,1.36)]
        for z,h,kd in((2.36,.88,0 if v%2 else 2),(1.33,.80,1 if v%2 else 0)):
            n=17 if fine else 6; [hung(m,-1.05+2.1*(i+.5)/n,.05-(.03 if i%2 else 0)-r.uniform(0,.05),z-r.uniform(0,.05),2.1/n*(1.45 if fine else 1.1),h*r.uniform(.84,1.04),P[int(r.integers(7))],kd,r) for i in range(n)]
        bx(m,(0,-.55,.30),(2.25,.62,.52),'greendk' if v%3 else 'navy')
        for i in range(8 if fine else 3): n=8 if fine else 3; h=r.uniform(.08,.22); bx(m,(-1.05+2.1*(i+.5)/n,-.55,.56+h/2),(2.1/n*.88,.46,h),P[int(r.integers(7))],rnd=r.random())
        if fine: [bx(m,(x,-.87,.40),(.26,.01,.20),'cleanwhite') for x in(-.6,.1,.8)]
    elif k=='C': rack(m,[(-1.3,.05,0.),(1.3,.05,0.)],v,fine,r)
    elif k=='K': rack(m,[(.78*np.sin(a),.98-.78*np.cos(a),a) for a in np.radians((-45,-22,0,22,45))],0,fine,r,True)
    elif k=='b':
        bx(m,(0,.25,.18),(2.3,.8,.34),'timber'); [bx(m,(x,.60,1.1),(.05,.06,2.1),'timber') for x in(-1.14,1.14)]
        for j in range(3):
            n=4 if fine else 2
            for i in range(n):
                z=.36; x=-1.1+2.2*(i+.5)/n
                for _ in range(4 if fine else 1): h=r.uniform(.14,.20)*(1 if fine else 4); bx(m,(x,.05+.24*j,z+h/2+.30*j),(2.2/n*.90,.50,h*.94),SOFT[int(r.integers(len(SOFT)))],rnd=r.random()); z+=h
    elif k=='s':
        V=[(-1.15,-.5,.55),(1.15,-.5,.55),(1.15,.45,.95),(-1.15,.45,.95)]; twin(m,V,'canvas'); bx(m,(0,-.02,.30),(2.2,.85,.55),'canvas')
        for i in range(7 if fine else 4):
            for j in range(3 if fine else 1):
                n=7 if fine else 4; x=-1.05+2.1*(i+.5)/n; y=-.32+.30*j; z=.55+(y+.5)*.42; c=(CLOTH[v%4]+SOFT)[int(r.integers(17))]
                [bx(m,(x+e,y,z+.06),(.085,.25,.10),c,rnd=r.random()) for e in((-.055,.055) if fine else (0,))]
        [bx(m,(-.95+.42*i,.72,.25+.5*j),(.40,.40,.24),'ochrepanel' if (i+j)%3 else 'cleanwhite',rnd=r.random()) for i in range(5 if fine else 3) for j in range(2)]
    elif k=='f':
        bx(m,(0,.1,.44),(2.3,.80,.80),'arcsteel'); bx(m,(0,-.32,.46),(2.3,.03,.62),('postred','navy','boomyellow','cleanwhite')[v%4]); bx(m,(0,-.48,.86),(2.34,.42,.05),'arcwhite'); bx(m,(0,.1,.86),(2.32,.82,.03),'arcwhite')
        if v%2==0: rod(m,(.9,.3,.8),(.9,.3,2.25),.018,'arcwhite',4); bx(m,(.9,.28,1.95),(.46,.04,.66),'rosecloth' if v else 'cleanwhite'); fine and [bx(m,(.9,.25,2.16-.115*i),(.34,.02,.045),'rosepaint' if i==0 else 'navy') for i in range(5)]
        for i in range(5 if fine else 2): x=-.95+1.9*i/(4 if fine else 1); q=r.uniform(.12,.17); lathe(m,[(q,0),(q,.24),(q*.9,.25)],12 if fine else 5,I[('zincsteel','sheetgrey','blackmetal')[int(r.integers(3))]],c=(x,.24,.84)); lathe(m,[(q*.88,.215),(0,.225)],12 if fine else 5,I[('ringorange','postred','honeypanel','cleanwhite','discream')[int(r.integers(5))]],c=(x,.24,.84),cap=False)
        if fine: [lathe(m,[(.05,0),(.09,.07),(.08,.07),(0,.05)],7,I['cleanwhite'],c=(x,-.48+r.uniform(-.06,.06),.885),cap=False) for x in np.linspace(-1,1,6)]; [board(m,T((.5,.45,1.72),rz=q),0,0,.64,.40,np.random.default_rng(v*5+2),True,deep=.02,trade=4) for q in(0,np.pi)]; R((.5,.47,.8),(.5,.47,1.95))
        for i in range(4): x=-.9+.6*i; c=('postred','blue','postred','cleanwhite')[(i+v)%4]; lathe(m,[(.17,0),(.13,.40),(.15,.42),(0,.43)],10 if fine else 4,I[c],c=(x,-1.02+.05*(i%2),0),cap=False)
        if v%2: bx(m,(0,-1.45,.38),(2.0,.50,.05),'cleanwhite'); [R((x,-1.45,0),(x,-1.45,.38)) for x in(-.8,.8)]
    elif k=='p':
        bx(m,(0,.15,.18),(2.3,1.1,.36),'timber')
        for i in range(4):
            for j in range(2):
                x=-.85+.57*i; y=-.15+.52*j; z=.36+.20*j; bx(m,(x,y,z+.07),(.53,.48,.14),('postred','skypaint','cleanwhite','timber')[int(r.integers(4))],rnd=r.random()); c=('limepaint','postgreen','ringorange','boomyellow','postred','discream','jadepaint','cleanwhite','maroon')[int(r.integers(9))]
                if fine: [lathe(m,[(0,-.07),(.085,0),(.06,.07),(0,.085)],6,I[c],c=(x+(a-1)*.16+r.uniform(-.02,.02),y+(b-.5)*.20,z+.19),cap=False) for a in range(3) for b in range(2)]; lathe(m,[(0,-.07),(.09,0),(.06,.07),(0,.085)],6,I[c],c=(x,y,z+.27),cap=False)
                else: bx(m,(x,y,z+.19),(.46,.42,.12),c)
        bx(m,(.95,-.45,.62),(.26,.02,.20),'yellow'); R((.95,-.44,.3),(.95,-.44,.62))
    elif k=='j':
        for j in range(3):
            bx(m,(0,-.35+.34*j,.42+.24*j),(2.3,.34,.05),'timber'); bx(m,(0,-.35+.34*j,.21+.12*j),(2.2,.28,.40+.24*j),'canvas')
            for i in range(9 if fine else 4): n=9 if fine else 4; c=('postred','maroon','postred','honeypanel','discream','brownsteel')[int(r.integers(6))]; q=.09 if fine else .2; h=r.uniform(.22,.34); z=.445+.24*j; x=-1.05+2.1*(i+.5)/n; lathe(m,[(q,0),(q,h*.8),(q*.6,h*.9)],7 if fine else 4,I[c],c=(x,-.35+.34*j,z),cap=False); lathe(m,[(q*.66,h*.88),(q*.66,h),(0,h)],7 if fine else 4,I[('yellow','cleanwhite','postred')[int(r.integers(3))]],c=(x,-.35+.34*j,z),cap=False)
    else:
        P=[(-1.2,-.62,0),(1.2,-.62,0),(1.2,.62,0),(-1.2,.62,0)]; U=[(-1.05,-.5,.95),(.2,-.52,1.15),(1.06,-.46,.9),(1.05,.5,1.05),(-.3,.5,1.25),(-1.06,.5,1.0)]; c='greendk' if v%2 else 'camopaint'
        m.add(A_(P+U+[(0,0,1.28)]),[[0,1,5],[0,5,4],[1,6,5],[1,2,6],[2,7,6],[2,3,8],[2,8,7],[3,9,8],[3,0,9],[0,4,9],[4,5,10],[5,6,10],[6,7,10],[7,8,10],[8,9,10],[9,4,10]],None,I[c],.5)
        if fine: [rod(m,(-1.21,y,z),(1.21,y,z+.05),.012,'cleanwhite',3) for y,z in((-.60,.5),(.60,.5))]; bx(m,(.5,-.9,.20),(.5,.4,.36),'ochrepanel'); lathe(m,[(.18,0),(.14,.4),(0,.42)],7,I['blue'],c=(-.6,-.95,0),cap=False)
    return m
def cart(kind,fine):
    """cart of the night market: y yellow with a striped awning, r a red cabin"""
    m=M()
    if kind=='y':
        bx(m,(0,0,.60),(2.3,1.15,.86),'yellow'); bx(m,(0,0,1.05),(2.4,1.25,.06),'zincsteel'); [lathe(m,[(.0,0),(.13,0),(.13,.07),(0,.07)],8 if fine else 5,I['blackmetal'],c=(x,y,0)) for x in(-.9,.9) for y in(-.45,.45)]; [rod(m,(x,y,1.05),(x,y,2.22),.03,'brownsteel',5 if fine else 3) for x in(-1.1,1.1) for y in(-.55,.55)]
        n=12 if fine else 4
        for i in range(n):
            x0,x1=-1.35+2.7*i/n,-1.35+2.7*(i+1)/n; c='yellow' if i%2 else 'honeypanel'; Q=[(-1.05,1.96),(-.72,2.22),(0,2.34),(.72,2.22),(1.05,1.96)]
            for (y0,z0),(y1,z1) in zip(Q[:-1],Q[1:]): twin(m,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],c,.6)
        bx(m,(0,-.95,2.36),(1.5,.05,.34),'cleanwhite'); fine and [bx(m,(-.45+.3*i,-.98,2.36),(.20,.02,.20),'maroon') for i in range(4)]; bx(m,(.45,-.59,.62),(.62,.02,.52),'cleanwhite'); fine and bx(m,(.45,-.605,.66),(.30,.01,.26),'ringorange')
        if fine: [bx(m,(x,0,1.14),(.5,.6,.10),c) for x,c in((-.75,'blackmetal'),(-.1,'zincsteel'),(.6,'cleanwhite'))]; bx(m,(0,-.3,1.95),(1.8,.05,.05),'ledline')
    else:
        bx(m,(0,0,.52),(2.4,1.7,1.04),'postred'); bx(m,(0,0,2.42),(2.6,1.95,.20),'postred'); bx(m,(0,-.86,2.12),(2.4,.05,.42),'cleanwhite'); fine and [bx(m,(-.8+.32*i,-.89,2.12),(.2,.02,.24),'postred') for i in range(6)]; [bx(m,(x,y,1.68),(.08,.08,1.3),'postred') for x in(-1.16,1.16) for y in(-.8,.8)]; bx(m,(0,-.95,1.06),(2.4,.34,.05),'zincsteel'); bx(m,(0,.5,1.5),(2.2,.06,.9),'blackmetal')
        if fine: bx(m,(0,-.3,1.95),(2.,.06,.06),'ledline'); [bx(m,(x,.0,1.16),(.5,.5,.24),c) for x,c in((-.7,'zincsteel'),(.05,'ringorange'),(.75,'boomyellow'))]
    return m
def awning(fine,mat='awnnavy'):
    """tarpaulin on posts over the sellers by the kerb, 6 m long"""
    m=M(); X=np.linspace(-3,3,7 if fine else 2); Q=[(-1.5,2.25),(-1.45,2.50),(.2,2.95),(1.5,2.65)]; P=A_([[(x,y,z-(.07*np.sin(np.pi*((x+3)%2)/2) if fine and 0<j<3 else 0)) for j,(y,z) in enumerate(Q)] for x in X]); grid(m,P,I[mat],smooth=False,rnd=.6); grid(m,P-[0,0,.03],I[mat],smooth=False,rnd=.3,flip=True)
    [rod(m,(x,y,0),(x,y,z),.026,'zincsteel',5 if fine else 3) for x in(-2.9,0,2.9) for y,z in((-1.42,2.5),(1.42,2.66))]; return m
def barrier(fine):
    """steel railing with a round badge that parts the stands from the road, 2.2 m long"""
    m=M(); [rod(m,(x,0,0),(x,0,.98),.045,'sheetgrey',6 if fine else 3) for x in(-1.05,1.05)]; bx(m,(0,0,.94),(2.1,.06,.10),'sheetgrey'); bx(m,(0,0,.16),(2.1,.05,.08),'sheetgrey')
    if fine: [bx(m,(x,0,.54),(.035,.025,.72),'sheetgrey') for x in np.linspace(-.95,.95,13)]
    else: bx(m,(0,0,.54),(2.0,.015,.66),'sheetgrey')
    b=M(); lathe(b,[(0,0),(.20,0),(.20,.05),(0,.05)],12 if fine else 6,I['cleanwhite']); m.merge(b,T((0,-.02,.56),rx=np.pi/2)); fine and bx(m,(0,-.085,.57),(.20,.01,.08),'navy'); return m
def parasol(fine,v=0):
    m=M(); rod(m,(0,0,0),(0,0,2.35),.025,'zincsteel',5); n=8; C=(('blue','cleanwhite','postred','cleanwhite'),('postred','boomyellow'),('skypaint','cleanwhite'),('postgreen','cleanwhite'))[v%4]
    for i in range(n): a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; twin(m,[(1.25*np.cos(a),1.25*np.sin(a),1.98),(1.25*np.cos(b),1.25*np.sin(b),1.98),(0,0,2.42)],C[i%len(C)],.6)
    return m
def stallrows(rows=(),ones=()):
    """stands side by side. rows: [[x, y, z], [x, y, z], kinds in turn, share left out, seed]; the buyer stands to the right of the way from the first point to the second. ones: [kind, x, y, z, heading of the front in degrees] of single pieces: y and r carts, A a blue awning, B a barrier, U a parasol, or a kind of stand"""
    out=[]; single=dict(y=lambda f,v:cart('y',f),r=lambda f,v:cart('r',f),A=lambda f,v:awning(f),O=lambda f,v:awning(f,'ringorange'),B=lambda f,v:barrier(f),U=parasol)
    for fine in(0,1):
        S=H.Scene(); S.g('b'); got={}
        def lay(k,v,Tm):
            n=f'{k}{v}'
            if n not in S.lib: S.lib[n]=('m',single[k](fine,v) if k in single else stall(k,v,fine))
            got.setdefault(n,[]).append(Tm)
        for a,b,kinds,skip,seed in rows:
            a,b=A_(a),A_(b); d=b-a; L=float(np.hypot(*d[:2])); m=max(1,int(L/2.5)); r=np.random.default_rng(seed); rz=np.arctan2(d[1],d[0])
            for i in range(m):
                k=kinds[int(r.integers(len(kinds)))]; v=int(r.integers(4)); t=r.random()
                if t>=skip: lay(k,v,T(a+d*(i+.5)/m+[0,0,.06],rz=rz+r.uniform(-.02,.02)))
        for i,(k,x,y,z,h) in enumerate(ones): lay(k,i%4 if k in'Ucbsfpjt' else 0,T((x,y,z+.06),rz=np.radians(h+90)))
        [S.put(n,v) for n,v in got.items()]; out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- the lot where a block burnt down
def netlot(ring,h=9.35,low=2.78,shelf=1.5,runs=()):
    """empty lot behind green shade cloth on a scaffold of pipes. Along its foot runs a hoarding with an eave of ribbed sheet over the stands that turns the corners, lit by tubes. ring: anticlockwise"""
    q=ccw(ring); out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b')
        for a,b in zip(q,np.roll(q,-1,0)):
            W=wall_(a,b); L=float(np.linalg.norm(b-a)); n=int(round(L/1.85)); X=np.linspace(0,L,n+1); up=low+.25
            V=put_(W,[(0,0,up),(L,0,up),(L,0,h),(0,0,h)]); uv=[(0,up),(L,up),(L,h),(0,h)]; quad(g,V,'shadenet',uv,.5); quad(g,(V-W[:3,1]*-.06)[::-1],'shadenet',uv[::-1],.5)
            pane(g,W,0,L,-.3,up,'sheetgrey',y=.02); quad(g,put_(W,[(L,.06,-.3),(0,.06,-.3),(0,.06,up),(L,.06,up)]),'sheetgrey')
            E=[(0,0,low+.42),(L,0,low+.42),(L+shelf,-shelf,low+.05),(-shelf,-shelf,low+.05)]; twin(g,put_(W,E),'arcwhite',.5); beam(g,put_(W,E[3]),put_(W,E[2]),.07,.16,'sheetgrey'); beam(g,put_(W,(-shelf*.8,-shelf*.8,low)),put_(W,(L+shelf*.8,-shelf*.8,low)),.07,.05,'arcsteel'); bx(g,(L/2,.05,h),(L,.08,.08),'postgrey',W)
            for i,x in enumerate(X):
                if not fine and i%3: continue
                [rod(g,put_(W,(x,y,0)),put_(W,(x,y,h+.35)),.03 if fine else .05,'postgrey',4 if fine else 3) for y in((.14,1.1) if fine else (.14,))]; fine and [rod(g,put_(W,(x,.14,z)),put_(W,(x,1.1,z)),.025,'postgrey',3) for z in(3.6,5.4,7.2)]
                if fine: bx(g,(x,-shelf*.8,low-.04),(1.25,.09,.045),'ledline',W); [beam(g,put_(W,(x+e,-.02,low+.40)),put_(W,(x+e,-shelf,low+.03)),.05,.05,'arcwhite') for e in(0,.62,1.24) if x+e<L]; i%2 or rod(g,put_(W,(x,-.02,low+1.2)),put_(W,(x,-shelf+.05,low+.12)),.02,'postgrey',3)
            for z in((3.6,5.4,7.2) if fine else ()): [rod(g,put_(W,(0,y,z)),put_(W,(L,y,z)),.028,'postgrey',4) for y in(.14,1.1)]; bx(g,(L/2,.62,z-.05),(L,.55,.04),'zincsteel',W)
            if fine: r=np.random.default_rng(int(L*10)); [rod(g,put_(W,(x,.16,2.)),put_(W,(x+3.7,.16,5.4)),.025,'postgrey',3) for x in np.arange(1,L-4,7.4)]
        out.append(S)
    a,b=q[0],q[1]; return out[0],out[1],[pt('seomun_lot',*((a+b)/2),h)]
# ---------------------------------------------------------------- the rebuilt block
def strip_glass(g,W,x0,x1,z0,z1,fine,rows=4,mat='mintglass',lead='blackmetal',y=-.05):
    """glass front of several storeys in tall panes, with dark fins between the rows"""
    pane(g,W,x0,x1,z0,z1,mat,y=y,cell=(1.24,(z1-z0)/rows/2)); [bx(g,((x0+x1)/2,y-.10,z0+(z1-z0)*i/rows),(x1-x0,.26,.15),lead,W) for i in range(1,rows)]; [bx(g,(x,y-.04,(z0+z1)/2),(.14,.16,z1-z0),'zincwhite',W) for x in(x0,x1)]
def newblock(w=114.6,d=41.5,h=23.,roof=None):
    """shopping block rebuilt after a fire: four storeys with a stone foot, a band of cream panels and long windows, large fronts of pale green glass and a red tower in the middle of the street side with a folded column of glass let into it; a garden on the roof"""
    out=[]; X,Y=w/2,d/2; q=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)]; TX0,TX1,TH,TY=-3.2,9.1,27.2,1.7
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); lid(g,q,h-1.3,'concrete')
        for i,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
            W=wall_(a,b); L=float(np.hypot(b[0]-a[0],b[1]-a[1])); pane(g,W,0,L,-.4,5.6,'rosepanel'); pane(g,W,0,L,5.6,h-1.6,'creampaint'); pane(g,W,0,L,h-1.6,h-.3,'sheetgrey',y=.04); bx(g,(L/2,-.16,h-.15),(L+.3,.5,.32),'zincwhite',W); bx(g,(L/2,.28,h-.6),(L-.6,.16,1.3),'wallpale',W); bx(g,(L/2,-.26,10.25),(L+.2,.62,.95),'zincwhite',W)
            fine and [bx(g,(L/2,-.02,h-1.5+.16*j),(L,.10,.05),'zincsteel',W) for j in range(7)]
            bx(g,(L/2,-.03,6.6),(L,.10,2.0),'rosepanel',W)
            pier=lambda x,z0,z1,ww=.9:bx(g,(x,-.12,(z0+z1)/2),(ww,.28,z1-z0),'rosepanel',W)
            n=int(round(L/6.)); [pier(L*k/n if 0<k<n else (.45 if k==0 else L-.45),-.3,4.5) for k in range(n+1)]
            for k in range(n):   # windows under the cream band, shop fronts on the ground
                x0,x1=L*k/n+.55,L*(k+1)/n-.55
                if i==0 and TX0-1<(x0+x1)/2-X<TX1+1: continue
                pane(g,W,x0,x1,7.62,8.75,'aquaglass',y=-.09,cell=(.95,1.15)); pane(g,W,x0,x1,.25,3.9,'bayglass' if k%3 else 'blackstone',y=-.07,cell=(1.25,3.65)); bx(g,((x0+x1)/2,-.10,4.05),(x1-x0,.18,.26),'zincwhite',W)
                if fine: [bx(g,(x,-.12,8.18),(.07,.07,1.13),'cleanwhite',W) for x in np.linspace(x0,x1,6)]; [bx(g,(x,-.10,2.1),(.07,.08,3.7),'cleanwhite',W) for x in np.linspace(x0,x1,5)]; i!=0 and k%2==0 and board(g,W,(x0+x1)/2,4.9,(x1-x0)*.8,.85,np.random.default_rng(k+i*50),True,y=-.14)
            if fine:
                [bx(g,(L/2,-.005,z),(L,.03,.03),'agedgrey',W) for z in(1.4,2.8,4.9)]; [bx(g,(L/2,-.005,z),(L,.03,.03),'wallpale',W) for z in(14.4,18.1)]; [bx(g,(x,-.005,16.),(.035,.03,10.6),'wallpale',W) for x in np.arange(3.,L-1,6.)]
            if i==1 or i==3: strip_glass(g,W,L*.30,L*.70,10.9,h-1.9,fine)
            if i==2: [strip_glass(g,W,L*u,L*v,10.9,h-1.9,fine) for u,v in((.10,.34),(.40,.60),(.66,.90))]
        W=wall_(q[0],q[1]); x_=lambda x:x+X; strip_glass(g,W,x_(TX1+.1),x_(TX1+13.2),10.9,h-1.7,fine); strip_glass(g,W,x_(TX0-28.5),x_(TX0-.1),10.9,h-1.7,fine); strip_glass(g,W,x_(30.),x_(49.),10.9,h-1.7,fine); pane(g,W,x_(TX0-31.),x_(TX0-28.5),10.7,h-1.7,'terracotta',y=-.06)
        # the red tower: two flanks beside a stepped opening with the folded glass in it
        cx=(TX0+TX1)/2; y=-TY; e_=3.1; V=W@T((X,0,0))
        fl=lambda x0,x1,z0,z1:(pane(g,V,x0,x1,z0,z1,'terracotta',y=y))
        fl(TX0,cx-3.1,5.9,TH); fl(cx+e_,TX1,5.9,TH); fl(cx-3.1,cx-2.3,19.6,TH); fl(cx-2.3,cx-.2,21.4,TH); fl(cx-.2,cx+1.4,22.9,TH); fl(cx+1.4,cx+e_,21.4,TH)
        for x,s in((TX0,1),(TX1,-1)): P=[(x,0,5.9),(x,y,5.9),(x,y,TH),(x,0,TH)]; quad(g,put_(V,P[::s]),'terracotta'); P=[(x,4.5,h-1.6),(x,0,h-1.6),(x,0,TH),(x,4.5,TH)]; quad(g,put_(V,P[::s]),'terracotta')
        quad(g,put_(V,[(TX1,4.5,h-1.6),(TX0,4.5,h-1.6),(TX0,4.5,TH),(TX1,4.5,TH)]),'terracotta'); quad(g,put_(V,[(TX0,y,TH),(TX1,y,TH),(TX1,4.5,TH),(TX0,4.5,TH)]),'concrete'); bx(g,(cx,y/2+2.2,TH+.08),(TX1-TX0+.3,4.9+TY,.18),'zincwhite',V); bx(g,(cx,1.6,TH-.35),(9.5,2.2,.9),'skypaint',V)
        for x0,x1,z0,z1 in((-3.1,3.1,6.2,19.6),(-2.3,3.1,19.6,21.4),(-.2,1.4,21.4,22.9)):   # prow of glass whose edge stands left of the middle
            px,py=cx-1.2,y+.15
            a_,b_=cx+x0,cx+x1; px=max(px,a_+.02); ya,yb=-.35,-.35; U=lambda x:x/1.1
            quad(g,put_(V,[(a_,ya,z0),(px,py,z0),(px,py,z1),(a_,ya,z1)]),'mintglass',[(U(a_)-9,z0/1.15),(U(px)-9,z0/1.15),(U(px)-9,z1/1.15),(U(a_)-9,z1/1.15)],.6); quad(g,put_(V,[(px,py,z0),(b_,yb,z0),(b_,yb,z1),(px,py,z1)]),'mintglass',[(0,z0/1.15),((b_-px)/1.2,z0/1.15),((b_-px)/1.2,z1/1.15),(0,z1/1.15)],.4)
        pane(g,V,cx-3.1,cx+3.1,5.6,23.,'blackstone',y=-.3)
        for z in np.arange(7.0,19.6,1.15 if fine else 2.3): bx(g,(cx-2.72,y+.35,z),(.76,.9,.12),'blackmetal',V); bx(g,(cx+2.72,y+.35,z),(.76,.9,.12),'blackmetal',V)
        [bx(g,(x,y-.02,z),(1.7,.05,.72),'rosepanel',V) for z in np.arange(8.2,21.,2.15) for x in((TX0+1.15),(TX1-1.15))]
        fine and [bx(g,((a+b)/2,y-.004,z),(b-a,.02,.022),'maroon',V) for z in np.arange(6.3,TH,.42) for a,b in([(TX0,cx-3.1),(cx+3.1,TX1)] if z<19.6 else [(TX0,cx-2.3),(cx+3.1,TX1)] if z<21.4 else [(TX0,cx-.2),(cx+1.4,TX1)] if z<22.9 else [(TX0,TX1)])]
        word(g,V,'서문시장',cx-.9,25.45,.88,'cleanwhite',deep=.16,y=y); word(g,V,'2',cx-4.5,23.55,1.72,'postred',deep=.18,y=y,t=.17); word(g,V,'지구',cx-2.72,23.55,1.34,'cleanwhite',deep=.16,y=y); word(g,V,'종합상가',cx+2.42,23.55,1.34,'cleanwhite',deep=.16,y=y,pitch=1.14)
        # red line of the canopy, doors, and the tall grey blade at the end
        bx(g,(cx+12.,y-.45,6.15),(39.,1.3,.55),'orangered',V,.2); bx(g,(cx,y-.2,5.3),(6.4,.7,1.1),'rosepanel',V); [bx(g,(x,y/2,2.9),(1.2,TY,6.2),'rosepanel',V) for x in(TX0+.6,TX1-.6)]; pane(g,V,TX0+1.2,TX1-1.2,0,4.8,'blackstone',y=-.06); [pane(g,V,TX0+1.3+2.4*k,TX0+3.5+2.4*k,.1,3.2,'aquaglass',y=-.10,cell=(1.1,3.1)) for k in range(4)]
        for x in(26.,-24.): [bx(g,(x+e,-.9,2.2),(.55,1.5,4.4),'orangered',V,.2) for e in(-3.,3.)]; bx(g,(x,-.9,4.6),(6.55,1.6,.6),'orangered',V,.2); pane(g,V,x-2.7,x+2.7,0,4.3,'blackstone',y=-.1)
        bx(g,(-X+1.2,-1.5,12.6),(1.1,4.4,25.4),'wallpale',V); [bx(g,(-X+1.2+.58,-1.6+u,z),(.05,a,b),c,V) for u,z,a,b,c in((.2,21.4,.9,3.2,'yellow'),(-.5,22.6,.8,2.0,'postred'),(.3,18.4,.8,1.5,'blue'),(0,11.,1.9,.5,'blackmetal'),(0,9.6,1.9,.35,'blackmetal'))]
        if roof: roofgarden(g,h-1.28,fine,**roof)
        out.append(S)
    return out[0],out[1],[pt('seomun_2',(TX0+TX1)/2,-Y-TY,25.),pt('seomun_sky',-15.,2.,h-.6)]
def roofgarden(g,z,fine,lawn=(),walk=(),hedges=(),round_=(),beds=(),pergolas=(),hall=None,units=(),ducts=()):
    """garden and machines on the roof of the block, by their outlines as seen from the air"""
    lid(g,walk,z+.06,'stucco',rnd=.3); [lid(g,q,z+.12,'lawn') for q in lawn]; [(body(g,q,z,z+.42,'timber','lawn')) for q in beds]
    for x,y,w,d in hedges: m=int(w/1.2)+1; r=np.random.default_rng(int(x*9+900)); [lathe(g,[(.0,.1),(.62,.45),(.66,.9),(.35,1.3),(0,1.38)],7 if fine else 5,I['leaf2'],c=(x-w/2+w*(i+.5)/m,y+r.uniform(-.2,.2),z),cap=False,rnd=r.random()) for i in range(m)]; bx(g,(x,y,z+.2),(w,d,.4),'timber')
    for x,y,r in round_: lathe(g,[(r,0),(r,.45),(r*.9,.47),(r*.9,.40),(0,.44)],12 if fine else 8,I['rustiron'],c=(x,y,z),cap=False)
    for x,y,w,d in pergolas: [rod(g,(x+a*w/2,y+b*d/2,z),(x+a*w/2,y+b*d/2,z+2.5),.07,'greendk',4) for a in(-1,1) for b in(-1,1)]; [bx(g,(x,y+d*(t-.5),z+2.55),(w+.4,.10,.14),'greendk') for t in np.linspace(0,1,12 if fine else 5)]
    if hall: x,y,w,d,h=hall; q=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]; body(g,q,z,z+h,'wallpale',None); lid(g,q,z+h,'sheetroof',rnd=11.5/16); parapet(g,q,z+h,.35,'zincwhite'); windows(g,wall_(q[0],q[1],z),w,0,h,1,fine,np.random.default_rng(3))
    for x,y,w,d,nx,ny in units:
        for i in range(nx):
            for j in range(ny): c=(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),z+.85); bx(g,c,(w/nx*.93,d/ny*.62,1.5),'zincwhite'); fine and [bx(g,(c[0]+w/nx*(u-.5)*.9,c[1],z+1.62),(w/nx*.2,d/ny*.44,.04),'blackmetal') for u in np.linspace(.12,.88,4)]
    for P,w in ducts: [beam(g,(*a,z+.9),(*b,z+.9),w,w,'zincsteel') for a,b in zip(P[:-1],P[1:])]
# ---------------------------------------------------------------- the other blocks
def oldblock(ring,h=10.4,n=3,leans=(),hatches=(),blues=(),green=None,units=()):
    """older block of three storeys: shops on all sides, blue sheets leaning against it over the street, its roof half grey and crowded with machines, half painted green with square hatches"""
    q=ccw(ring); out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(8); shop(g,q,h,n,'wallpale',('none',),fine,r,range(len(q)),low=3.4,under=7.6); lid(g,q,h,'sheetgrey',rnd=.35); parapet(g,q,h,.8,'wallpale')
        if green: lid(g,green,h+.05,'roofpaint',rnd=.2); parapet(g,green,h,.35,'zincwhite',.12)
        for x,y in hatches: bx(g,(x,y,h+.35),(1.9,1.9,.7),'roofpaint',rnd=.1); bx(g,(x,y,h+.72),(1.5,1.5,.06),'sheetgrey')
        for x,y in units: bx(g,(x,y,h+.55),(1.5,1.2,1.1),'cleanwhite' if (x*7+y)%3>1 else 'sheetgrey'); fine and lathe(g,[(.42,0),(.42,.03),(0,.03)],8,I['blackmetal'],c=(x,y,h+1.1),cap=False)
        for x,y,w,d,hh,c in blues: b=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)]; body(g,b,h,h+hh,'wallpale',None); gable(g,b,h+hh,.5,'sheetroof' if c>=0 else 'zincwhite',(c+.5)/16)
        for L,z0,z1 in leans: shed(g,L,z0,z1,'sheetroof',11.5/16,over=.1)
        out.append(S)
    return out[0],out[1],[pt('seomun_1',0,min(p[1] for p in q),h)]
def parkdeck(w=70.,d=36.5,n=5,fh=3.05,stairs=((-27.,-1.,15.,11.5),(24.,-1.,16.,11.5)),bays=((-14.6,-90),(-3.4,90),(1.6,-90),(14.6,90)),share=.45):
    """parking block: open floors behind low walls, a green deck on top with painted places, two dark blocks with the stairs and lifts"""
    out=[]; X,Y=w/2,d/2; q=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)]; top=n*fh+1.2
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); inn=[(x*(1-2.4/w),y*(1-2.4/d)) for x,y in q]; body(g,inn,0,top-.3,'blackstone',None)
        for i,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
            W=wall_(a,b); L=float(np.hypot(b[0]-a[0],b[1]-a[1])); m=int(round(L/7.))
            for k in range(1,n+1): z=1.2+k*fh; bx(g,(L/2,.12,z+(.15 if k<n else .2)),(L,.24,1.35 if k<n else 1.5),'wallpale',W); bx(g,(L/2,.65,z-.55),(L-.2,1.1,.22),'concrete',W); fine and bx(g,(L/2,-.02,z+.15),(L,.06,.10),'jadepaint' if k%2 else 'zincwhite',W)
            [bx(g,(min(max(L*k/m,.3),L-.3),.10,top/2),(.6,.5,top),'wallpale',W) for k in range(m+1)]; front(g,W,L,3.3,fine,np.random.default_rng(i+40),awn=.5,day=True)
        lid(g,[(x*.985,y*.985) for x,y in q],top-.25,'roofpaint',rnd=.4); z=top-.22
        for y,a in bays:
            m=int((w-3)/2.5); [bx(g,(-w/2+1.5+2.5*i,y,z),(.10,4.8,.02),'cleanwhite') for i in range(m+1)]; bx(g,(0,y+(-2.4 if a<0 else 2.4),z),(w-3,.10,.02),'cleanwhite')
        for x,y,ww,dd in stairs: b=[(x-ww/2,y-dd/2),(x+ww/2,y-dd/2),(x+ww/2,y+dd/2),(x-ww/2,y+dd/2)]; body(g,b,top-.3,top+4.6,'postgrey','postgrey',rnd=.3); parapet(g,b,top+4.6,.5,'postgrey'); windows(g,wall_(b[0],b[1],top),ww,0,4.,1,fine,np.random.default_rng(5)); bx(g,(x-ww*.2,y+1,top+5.6),(ww*.35,dd*.4,2.),'postgrey'); [bx(g,(x+ww*.25,y+(k-.5)*3,top+5.1),(1.6,1.2,1.),'sheetgrey') for k in(0,1)]
        from seabridge import CARS
        r=np.random.default_rng(6); A={}
        for e,(k,_) in enumerate(CARS): c=M(); autobody(c,'s' if e==2 else 'c',0,fine); S.lib[k]=('m',c)
        for y,a in bays:
            for i in range(int((w-3)/2.5)):
                x=-w/2+2.75+2.5*i
                if r.random()>share or any(abs(x-s[0])<s[2]/2+1.4 and abs(y-s[1])<s[3]/2+2.2 for s in stairs): continue
                A.setdefault(CARS[int(r.choice(4,p=[.44,.27,.24,.05]))][0],[]).append(T((x,y,z+.02),rz=np.radians(a)))
        [S.put(k,v) for k,v in A.items()]
        # the stage at the corner: a red back wall under a blue awning
        x0=X+.4; W=T((X-4.78,-Y-1.9,0)); bx(g,(0,.85,3.9),(9.5,1.9,6.2),'sheetgrey',W); bx(g,(0,-1.6,.45),(9.,3.2,.9),'blackmetal',W); pane(g,W,-4.5,4.5,.9,4.6,'postred',y=-.12); pane(g,W,-4.5,4.5,4.6,6.4,'postgreen',y=-.10); word(g,W,'WELCOME TO',-1.2,3.3,.42,'cleanwhite',deep=.05,y=-.13); word(g,W,'SEOMUN MARKET',0,2.55,.50,'cleanwhite',deep=.05,y=-.13)
        U=A_([[put_(W,(x,-.1-3.6*t,6.9-.9*t*t)) for t in np.linspace(0,1,4)] for x in(-4.9,4.9)]); grid(g,U,I['awnnavy'],smooth=True,rnd=.5,flip=True); grid(g,U-[0,0,.1],I['awnnavy'],smooth=True,rnd=.5); pane(g,W,-4.9,4.9,6.9,9.6,'yellow',y=-.12); [bx(g,(-3.4+1.5*i,-.16,8.2),(1.1,.06,1.8),c,W) for i,c in enumerate(('rosepaint','ringorange','skypaint','postred','purple'))]
        fine and [lathe(g,[(.02,.16),(.09,0),(0,.01)],6,I['ledline'],c=put_(W,(x,-3.5,5.9)),cap=False) for x in np.linspace(-4.4,4.4,10)]
        out.append(S)
    return out[0],out[1],[pt('seomun_park',0,-Y,top)]
def longblock(w=68.,d=41.,h=14.6,fh=3.6,green=(),sheds=(),ridge=(-20.,-9.),name='동산상가'):
    """block of four storeys with bands of windows, a large brown roof on struts leaning out over the street along its front, green decks and blue sheds on the rest"""
    out=[]; X,Y=w/2,d/2; q=[(-X,-Y+2.6),(-X+.6,-Y+.9),(-X+2.6,-Y),(X-6.5,-Y),(X,-Y+8.),(X,Y),(-X,Y)]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); r=np.random.default_rng(12)
        for i,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
            W=wall_(a,b); L=float(np.hypot(b[0]-a[0],b[1]-a[1])); side(g,a,b,3.6,h,'postgrey',rnd=.7)
            if L>5: front(g,W,L,3.6,fine,r,awn=.5,day=True)
            else: pane(g,W,0,L,-.3,3.6,'precast')
            for k in range(3):   # long windows between white ledges
                z=4.55+fh*k; pane(g,W,.25 if L>5 else 0,L-(.25 if L>5 else 0),z,z+1.9,'aquaglass',y=-.04,cell=(1.05,.95)); bx(g,(L/2,-.10,z-.10),(L+.06,.28,.16),'cleanwhite',W); bx(g,(L/2,-.08,z+2.),(L+.06,.24,.14),'cleanwhite',W)
                if fine: [bx(g,(x,-.07,z+.95),(.07,.08,1.9),'cleanwhite',W) for x in np.linspace(.25,L-.25,max(2,int(L/2.1)+1))]; L>5 and [bx(g,(x,-.25,z-.55),(.85,.36,.6),'cleanwhite',W) for x in np.arange(3.,L-2,6.3)]
        lid(g,q,h,'roof_green',rnd=.6); parapet(g,q,h,.9,'wallpale')
        for G in green: lid(g,G,h+.25,'lawn'); parapet(g,G,h,.55,'zincwhite',.2)
        for x,y,ww,dd,hh,c in sheds: b=[(x-ww/2,y-dd/2),(x+ww/2,y-dd/2),(x+ww/2,y+dd/2),(x-ww/2,y+dd/2)]; body(g,b,h,h+hh,'wallpale',None); gable(g,b,h+hh,.7,'sheetroof' if c>=0 else 'stucco',(c+.5)/16 if c>=0 else .5)
        # brown roof over a storey of glass along the front
        y0,y1=-Y-2.6,ridge[1]; x0,x1=-X+9.,X-7.; b=[(x0,-Y+.5),(x1,-Y+.5),(x1,y1),(x0,y1)]; body(g,b,h,lambda x,y:h+2.2+(y+Y)/(y1+Y)*2.1,'wallpale',None); W=wall_(b[0],b[1],h); pane(g,W,.3,x1-x0-.3,.5,2.1,'aquaglass',y=-.05,cell=(1.2,1.6)); shed(g,[(x0,y0),(x1,y0),(x1,y1+.4),(x0,y1+.4)],h+1.95,h+4.5,'roofbrown',.6,over=.3)
        for x in np.arange(x0+1,x1,5.2): rod(g,(x,-Y+.1,h-1.6),(x,y0+.3,h+1.9),.09,'postgrey',5 if fine else 3); rod(g,(x,-Y+.1,h+1.),(x,y0+.3,h+1.9),.06,'postgrey',4 if fine else 3)
        rod(g,(x0,y0+.2,h+1.85),(x1,y0+.2,h+1.85),.09,'postgrey',5 if fine else 3); W=wall_(q[-1],q[0]); word(g,W,name,d-9.5,10.55,1.15,'zincwhite',deep=.14,y=-.06); V=T((-X+6.,-Y-.5,0)); bx(g,(0,0,11.8),(8.4,.45,3.4),'brownsteel',V); word(g,V,'서문시장',0,11.6,1.15,'cleanwhite',deep=.10,y=-.24); [bx(g,(0,-.26,z),(6.4,.05,.16),'cleanwhite',V) for z in(10.95,10.6)]
        out.append(S)
    return out[0],out[1],[pt('seomun_dongsan',-X,0,11.)]
# ---------------------------------------------------------------- gates
def arcgate(span=22.,name='서문시장'):
    """gate over the street: two dark green arches that swing across each other and close an eye between them for the name, yellow waves at both sides"""
    out=[]; k=span/22.
    hi=A_([(-4.6,6.55),(-3.2,7.7),(-1.4,8.55),(.6,8.85),(2.8,8.55),(5.,7.6),(7.2,6.0),(9.2,3.7),(10.3,1.6),(10.8,-.3)])*k; lo=A_([(-10.8,-.3),(-10.4,1.8),(-9.6,3.9),(-8.4,5.5),(-6.8,6.45),(-4.6,6.55),(-2.4,5.75),(-.2,4.95),(1.8,4.85),(3.6,5.6),(5.,7.6)])*k
    from scipy.interpolate import splprep,splev
    def fair(P,n): t,_=splprep(P.T,s=0); return np.stack(splev(np.linspace(0,1,n),t),1)
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); n=34 if fine else 16
        for P,w in((hi,.95),(lo,.95)): Q=fair(P,n); sweep(g,[(-.35,-w/2),(.35,-w/2),(.35,w/2),(-.35,w/2)],np.c_[Q[:,0],0*Q[:,0],Q[:,1]],I['greendk'],up=(0,1,0),smooth=False,rnd=.4); fine and [rod(g,(p[0],y,p[1]),(q[0],y,q[1]),.035,'ledline',3) for y in(-.50,) for p,q in zip(Q[:-1],Q[1:])]
        U=fair(hi,40); D=fair(lo,40); u=U[U[:,0]<4.9*k]; d=D[(D[:,0]>-4.5*k)&(D[:,0]<4.9*k)]; eye=np.r_[d,u[::-1]]; extrude(g,eye,.5,I['blackstone'],rnd=.5)
        for s in(1,-1): W=T(rz=0 if s>0 else np.pi); [word(g,W,t,x*k*s,z*k,e*k,'cleanwhite',deep=dp,y=-.26,lean=l) for t,x,z,e,dp,l in(('WELCOME TO',-.1,7.78,.28,.05,.2),('SEOMUN MARKET',.75,7.32,.32,.05,.2),(name,.4,6.18,.98,.10,0.),('西門市場',.3,5.58,.46,.06,0.))]
        for Q,w in(([(-4.8,7.3),(-6.2,7.8),(-7.6,7.35),(-8.9,7.8),(-10.3,7.55)],.55),([(-5.6,6.55),(-7.,6.35),(-8.4,6.8),(-9.9,6.35),(-11.3,6.6)],.5),([(-7.3,5.75),(-8.4,5.45),(-9.5,5.75),(-10.6,5.35)],.45),([(5.2,7.5),(6.8,7.05),(8.2,7.65),(9.6,7.75),(10.4,7.15),(9.8,6.62),(9.,6.9)],.5),([(6.,6.6),(7.6,6.15),(9.2,6.4),(10.9,5.95),(11.8,5.3)],.5),([(8.3,5.35),(9.7,5.6),(10.8,5.05),(11.4,4.5)],.42)):   # ribbons of light that curl like cloud
            C=fair(A_(Q)*k,26 if fine else 12); d_=np.gradient(C,axis=0); d_/=np.linalg.norm(d_,axis=1)[:,None]; o=np.c_[-d_[:,1],d_[:,0]]*(w*k/2*np.sin(np.pi*np.linspace(.06,.94,len(C)))**.55)[:,None]; extrude(g,np.r_[C-o,(C+o)[::-1]],.26,I['boomyellow'],rnd=.7)
        [bx(g,(x*k,0,.25),(1.5,1.5,.6),'darkgranite') for x in(-10.8,10.8)]; out.append(S)
    return out[0],out[1],[pt('seomun_gate',0,-.4,8.5*k)]
def boardgate(w=9.2):
    """end of a roofed street towards the road: an arched name board of dark timber with four round patterns, a striped cloth below it, two white posts"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); a=np.linspace(0,1,13); top=np.c_[-w/2+w*a,9.1+1.75*np.sin(np.pi*a)**.8]; extrude(g,np.r_[[(-w/2,6.5),(w/2,6.5)],top[::-1]],.55,I['blackstone'],rnd=.5); fine and [bx(g,(0,-.285,z),(w*.99,.02,.03),'brownsteel') for z in np.arange(6.75,9.1,.26)]
        for s in(-1,1): lathe(g,[(.24,-.2),(.24,7.)],12 if fine else 7,I['cleanwhite'],c=(s*(w/2-.3),-.1,0),cap=False)
        X=np.linspace(-w/2+.5,w/2-.5,15 if fine else 8)
        for i,(x0,x1) in enumerate(zip(X[:-1],X[1:])): dz=lambda x:-.55*np.cos(x/w*2.6); twin(g,[(x0,-.35,6.55),(x1,-.35,6.55),(x1,-1.0,5.9+dz(x1)),(x0,-1.0,5.9+dz(x0))],'blackmetal' if i%2 else 'discream',.5)
        for x,z,R in((-w/2+.9,8.55,.95),(-w/2+1.0,7.1,.8),(w/2-.9,8.55,.95),(w/2-1.0,7.1,.8)):
            for q,c,y in((R,'cleanwhite',-.30),(R*.86,'blackmetal',-.32),(R*.30,'cleanwhite',-.34)): m=M(); lathe(m,[(0,0),(q,0),(q,.03),(0,.03)],16 if fine else 8,I[c]); g.merge(m,T((x,y,z),rx=np.pi/2))
            if fine: [bx(g,(x+R*.58*np.cos(t),-.375,z+R*.58*np.sin(t)),(.26*R,.02,.26*R),'cleanwhite') for t in np.arange(8)*np.pi/4]
        word(g,E4,'서문시장',.35,6.95,1.02,'cleanwhite',deep=.08,y=-.29,pitch=1.05); word(g,E4,'WELCOME TO SEOMUN MARKET',0,8.32,.225,'cleanwhite',deep=.05,y=-.29,lean=.15,pitch=1.0); word(g,E4,'西門市場',-1.75,9.15,.34,'cleanwhite',deep=.05,y=-.29)
        n=16 if fine else 7
        for x,c,h in((-.42,'cleanwhite','blackmetal'),(.46,'blushpaint','brownsteel')):   # the pair of small figures on the board
            lathe(g,[(0,-.42),(.30,-.34),(.34,-.05),(.20,.20),(0,.24)],n,I[c],c=(x,-.34,9.35),sy=.4,cap=False); lathe(g,[(0,-.30),(.22,-.22),(.31,0),(.24,.22),(0,.31)],n,I['creampaint'],c=(x,-.37,9.82),sy=.5,cap=False); lathe(g,[(.30,.04),(.27,.20),(.16,.31),(0,.35)],n,I[h],c=(x,-.36,9.84),sy=.55,cap=False)
            if fine: [lathe(g,[(0,-.05),(.045,0),(0,.05)],6,I['blackmetal'],c=(x+e,-.525,9.80),sy=.4,cap=False) for e in(-.1,.1)]; [rod(g,(x+e*.28,-.36,9.42),(x+e*.50,-.36,9.64),.055,c,6) for e in(-1,1)]
        out.append(S)
    return out[0],out[1],[]
# ---------------------------------------------------------------- the monorail
def beamway(line,piers,top=13.2,gap=3.7,train=None):
    """track of a straddle monorail over the middle of a road: two concrete beams with trays of cable beside them, on piers whose heads spread like a T. line: x, y and the height of the ground; piers: places along it in metres; train: [place of its head, heading +1 or -1, side]"""
    P=A_(line); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; n=int(l[-1]/9)+1; u=np.linspace(0,l[-1],n); C=np.c_[[np.interp(u,l,P[:,k]) for k in range(3)]].T
    for k in(0,1): C[:,k]=np.convolve(np.pad(C[:,k],3,'edge'),np.ones(7)/7,'valid')
    C[:,2]=np.convolve(np.pad(C[:,2],8,'edge'),np.ones(17)/17,'valid'); t=np.gradient(C[:,:2],axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[-t[:,1],t[:,0]]; at=lambda s:(A_([np.interp(s,u,C[:,k]) for k in range(3)]),A_([np.interp(s,u,t[:,k]) for k in range(2)])); S=H.Scene(); g=S.g('b')
    for s in(-1,1):
        Q=np.c_[C[:,:2]+N*s*gap/2,C[:,2]+top]; sweep(g,A_([(-.42,-1.5),(.42,-1.5),(.42,-1.18),(.30,-1.05),(.30,-.45),(.42,-.32),(.42,0),(-.42,0),(-.42,-.32),(-.30,-.45),(-.30,-1.05),(-.42,-1.18)]),Q,I['concrete'],rnd=.45); R=np.c_[C[:,:2]+N*s*(gap/2-.95),C[:,2]+top-1.35]; sweep(g,A_([(-.28,-.10),(.28,-.10),(.28,.10),(-.28,.10)]),R,I['postdark'],rnd=.5)
    m=M(); Q=[(-1.05,-.4),(1.05,-.4),(1.05,top-5.6)]+[(1.05+2.55*(1-np.cos(a)),top-5.6+2.35*np.sin(a)) for a in np.linspace(.25,np.pi/2,5)]+[(3.6,top-1.55)]; Q=Q+[(-x,z) for x,z in Q[::-1]][:-1]; extrude(m,Q,1.7,I['concrete'],rnd=.5); bx(m,(0,0,.5),(2.5,2.1,1.0),'concrete'); S.lib['pier']=('m',m)
    S.put('pier',[T((*c[:2],c[2]),rz=np.arctan2(d[1],d[0])+np.pi/2) for c,d in(at(s) for s in piers)])
    if train:
        s0,h,sd=train; cw=14.6
        for i in range(3):
            a,_=at(s0-h*i*(cw+.5)); b,_=at(s0-h*(i*(cw+.5)+cw)); d=(a-b)[:2]/np.hypot(*(a-b)[:2]); nn=A_([-d[1],d[0]]); mid=(a+b)/2; o=mid[:2]+N[int(np.argmin(np.abs(u-s0)))]*sd*gap/2; W=T((*o,mid[2]+top),rz=np.arctan2(d[1],d[0]))
            bx(g,(0,0,1.95),(cw,2.85,3.0),'cleanwhite',W); bx(g,(0,0,.10),(cw,2.7,1.0),'sheetgrey',W); bx(g,(0,0,3.55),(cw-1.2,2.3,.35),'sheetgrey',W)
            for e in(-1,1): V=W@T((0,e*1.43,0),rz=0 if e<0 else np.pi); pane(g,V,-cw/2+.5,cw/2-.5,1.75,2.95,'bayglass',y=-.01,cell=(1.6,1.2)); bx(g,(0,-.02,1.35),(cw,.04,.22),'yellow',V); bx(g,(0,-.02,.95),(cw,.04,.30),'skypaint',V)
            if i in(0,2): V=W@T(((1 if i==0 else -1)*cw/2,0,0),rz=np.pi/2 if i==0 else -np.pi/2); pane(g,V,-1.25,1.25,1.5,3.1,'bayglass',y=-.02); bx(g,(0,-.02,.95),(2.7,.04,.5),'yellow',V)
    return S,None,[]
def overstation(L=47.,w=16.6,rail=13.2,gap=3.7):
    """monorail station over a road: a white box for the concourse on broad piers, two platforms above it under an oval shell that is open along its ridge, covered stairs down to both pavements, a glass lift tower. x runs along the track, +x is the end with the lift"""
    out=[]; X,Y=L/2,w/2; zc,zt=5.9,10.9; zp=rail+.25
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); q=[(-X+1,-Y),(X-1,-Y),(X-1,Y),(-X+1,Y)]; body(g,q,zc,zt,'wallwhite','concrete',under='wallpale',rnd=.6)
        for i,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
            W=wall_(a,b); l=float(np.hypot(b[0]-a[0],b[1]-a[1])); fine and ([bx(g,(l/2,-.004,z),(l,.02,.025),'postgrey',W) for z in np.arange(zc+1.25,zt,1.25)],[bx(g,(x,-.004,(zc+zt)/2),(.025,.02,zt-zc),'postgrey',W) for x in np.arange(1.9,l,1.9)])
            for x in np.arange(4.,l-2,5.7): pane(g,W,x-.8,x+.8,zc+1.9,zc+3.7,'bayglass',y=-.02,cell=(.8,1.8))
            if i in(1,3): bx(g,(l-4.,-.12,zt-.62),(6.2,.24,.62),'postgrey',W); word(g,W,'서문시장',l-4.4,zt-.28,1.15,'cleanwhite',deep=.14,y=-.16); word(g,W,'서문시장',2.9,zc+.95,.78,'navy',deep=.05,y=-.02); word(g,W,'SEOMUN MARKET',2.9,zc+.55,.26,'navy',deep=.04,y=-.02,wide=.8,pitch=.95)
        for x in(-X+7.,0.,X-7.):
            Q=[(-1.1,-.3),(1.1,-.3),(1.1,zc-2.6)]+[(1.1+4.6*(1-np.cos(a)),zc-2.6+2.0*np.sin(a)) for a in np.linspace(.3,np.pi/2,5)]+[(6.4,zc)]; Q=Q+[(-u,z) for u,z in Q[::-1]][:-1]; m=M(); extrude(m,Q,1.9,I['concrete'],rnd=.6); g.merge(m,T((x,0,0),rz=np.pi/2)); fine and [bx(g,(x+e*.98,y,1.9),(.02,1.9,.9),'yellow') for e in(-1,1) for y in(0,)]
        for s in(-1,1):   # platforms
            bx(g,(0,s*(gap/2+.75+2.7),zp-.25),(L-3,5.0,.5),'concrete'); W=T((0,s*(Y-.15),zp),rz=0 if s<0 else np.pi); pane(g,W,-X+2.2,X-2.2,0,1.5,'aquaglass',y=0.,cell=(1.5,1.5)); pane(g,W@T(rz=np.pi),-X+2.2,X-2.2,0,1.5,'aquaglass',y=-.05,cell=(1.5,1.5)); bx(g,(0,0,1.53),(L-4,.08,.08),'zincwhite',W); pane(g,T((0,s*(gap/2+.95),zp),rz=0 if s>0 else np.pi),-X+3,X-3,0,1.5,'aquaglass',cell=(1.5,1.5)); [rod(g,(x,s*(Y-1.3),zp),(x,s*(Y-1.3),zp+3.9),.13,'zincwhite',7 if fine else 4) for x in np.linspace(-X+6,X-6,6)]
        [bx(g,(0,s*gap/2,rail-.75),(L+8,.84,1.5),'concrete') for s in(-1,1)]
        nu=21 if fine else 13; U=np.linspace(-1,1,nu); bw=lambda u:(Y+1.3)*(1-.50*abs(u)**3.4); cr=lambda u:zp+6.6-.7*u*u; ed=lambda u:zp+1.75+1.1*abs(u)**4; V_=np.linspace(0,1,8 if fine else 6)
        for s in(-1,1):
            P=A_([[(u*(X+1.6),s*(.35+(bw(u)-.35)*v),cr(u)-(cr(u)-ed(u))*(1-(1-v**2.1)**.62)) for v in V_] for u in U]); j=len(V_)-3; f=s<0; grid(g,P[:,:j+1],I['zincwhite'],smooth=True,rnd=.5,flip=f); uv=np.stack([np.repeat((P[:,0,0]/1.5)[:,None],3,1),np.repeat(A_([0,1.,2.])[None],nu,0)],2); grid(g,P[:,j:],I['aquaglass'],uv=uv,smooth=True,rnd=.5,flip=f); grid(g,P-[0,0,.08],I['tubegrey'],smooth=True,rnd=.5,flip=not f)
            for i in range(0,nu,2 if fine else 3): [rod(g,a+[0,0,.03],b+[0,0,.03],.05 if fine else .07,'postgrey',3) for a,b in zip(P[i,:-1],P[i,1:])]
            if fine: [rod(g,a+[0,0,.02],b+[0,0,.02],.022,'postgrey',3) for v in range(1,j+1) for a,b in zip(P[:-1,v],P[1:,v])]
            [rod(g,a,b,.10,'zincwhite',5 if fine else 3) for v in(0,-1) for a,b in zip(P[:-1,v],P[1:,v])]; P0=P[:,0]; [bx(g,((a+b)[0]/2,0,(a+b)[2]/2-.1),(.10,.8,.10),'postgrey') for a,b in zip(P0[:-1:2],P0[1::2])]
        for s in(-1,1):   # arms of the concourse and stairs under a white barrel
            bx(g,(3.,s*(Y+2.5),zc+1.75),(4.6,5.2,3.5),'wallwhite'); W=T((3.,s*(Y+2.5),0)); y=s*(Y+3.2); a,b=A_([5.2,y,zc+.1]),A_([18.5,y,.1]); m=11 if fine else 5; n=18 if fine else 4
            for i in range(n): c=a+(b-a)*(i+.5)/n; bx(g,(c[0],y,c[2]-.05),(13.3/n,2.6,zc/n+.12),'concrete')
            beam(g,a+[0,0,-.35],b+[0,0,-.35],2.9,.35,'wallpale'); R=[a+(b-a)*t for t in(0,1)]; F=np.linspace(0,np.pi,8); P=A_([[c+[0,-1.5*np.cos(f),2.35+.55*np.sin(f)] for f in F] for c in R]); grid(g,P,I['milkroof'],smooth=True,rnd=.6); grid(g,P-[0,0,.05],I['milkroof'],smooth=True,rnd=.6,flip=True)
            for e in(-1,1): V=A_([a+[0,e*1.45,.15],b+[0,e*1.45,.15],b+[0,e*1.45,2.35],a+[0,e*1.45,2.35]]); uv=[(0,0),(9,0),(9,2),(0,2)]; quad(g,V if e<0 else V[::-1],'aquaglass',uv if e<0 else uv[::-1]); V=V-[0,e*.06,0]; quad(g,V[::-1] if e<0 else V,'aquaglass',uv[::-1] if e<0 else uv); fine and [rod(g,a+(b-a)*t+[0,e*1.47,0],a+(b-a)*t+[0,e*1.47,2.35],.04,'zincwhite',4) for t in np.linspace(0,1,10)]
            [bx(g,(b[0]+.1,y+e*1.55,1.25),(.5,.3,2.6),'sunsetpaint') for e in(-1,1)]; bx(g,(b[0]+.1,y,2.65),(.5,3.4,.3),'sunsetpaint')
        for x,y,ww,z0,z1,c in((X-4.2,Y-1.8,3.5,zt,zp+8.6,'zincwhite'),(X-10.5,Y+2.4,3.3,0,zp+6.2,'postgrey')):   # glass lifts
            for k in range(4): W=T((x,y,0),rz=k*np.pi/2)@T((0,-ww/2,0)); pane(g,W,-ww/2+.2,ww/2-.2,z0,z1-.5,'aquaglass',cell=(1.,1.5)); bx(g,(-ww/2+.14,.0,(z0+z1)/2),(.30,.30,z1-z0),c,W); bx(g,(0,0,z1-.25),(ww,.32,.5),c,W); fine and [bx(g,(0,-.03,z),(ww-.3,.08,.08),c,W) for z in np.arange(z0+1.5,z1-.6,1.5)]
            bx(g,(x,y,z1),(ww+.2,ww+.2,.16),c)
        out.append(S)
    return out[0],out[1],[pt('seomun_station',0,-Y,zc+2.5)]
def roadbridge(w=35.,z=5.9,wide=3.2,stairs=((16.,1),(16.,-1))):
    """footbridge over a road along x: a shallow steel deck on round columns, railings, stairs at its far end"""
    out=[]
    for fine in(0,1):
        S=H.Scene(); g=S.g('b'); X=w/2; bx(g,(0,0,z-.35),(w,wide,.55),'postgrey'); bx(g,(0,0,z-.04),(w,wide-.1,.08),'wetpave')
        for y in(-wide/2+.06,wide/2-.06): railing(g,[(-X,y,z),(X,y,z)],1.25,'zincwhite',2.2,(.15,),.03,fine,.16)
        for x in(-X+1.,-1.5,X-1.): [lathe(g,[(.28,-.2),(.28,z-.6)],10 if fine else 6,I['postgrey'],c=(x,y,0),cap=False) for y in(-1.,1.)]
        for x,s in stairs:
            n=17; l=10.5
            for i in range(n if fine else 1): m=n if fine else 1; fine and bx(g,(x,s*(wide/2+l*(i+.5)/m),z*(1-(i+1)/m)+.06),(2.2,l/m+.03,.12),'concrete')
            a,b=A_([x,s*wide/2,z-.25]),A_([x,s*(wide/2+l),-.25]); [beam(g,a+[e,0,0],b+[e,0,0],.18,.5,'postgrey') for e in(-1.1,1.1)]; fine or beam(g,a,b,2.1,.12,'concrete'); [railing(g,[a+[e,0,.3],b+[e,0,.3]],1.1,'zincwhite',2.2,(),.03,fine,.18) for e in(-1.1,1.1)]
        out.append(S)
    return out[0],out[1],[]
def autobody(m,kind,k,fine=1):
    """car standing on z=0 with its nose at +x, its body and cabin rounded in both directions. kind: c saloon, s high estate car, t cab-over truck with an open bed. k: colour of a truck, 0 white, 1 and 2 blue; the others take theirs from where they stand"""
    c=I['autopaint' if kind!='t' else ('zincwhite','blue','bluepaint')[k%3]]; gl_=I['carglass']; r=.5; F=lambda Q:grid(m,A_(Q),c,smooth=True,rnd=r); pb=lambda at,size:box(m,at,size,0,c,r)
    def bar(a,b,w,h): n=len(m.mat); beam(m,a,b,w,h,'cleanwhite'); m.mat[n:]=[c]*(len(m.mat)-n); m.rnd[n:]=[r]*(len(m.rnd)-n)
    def wheel(x,w,R=.33,arch=True):
        for s in(-1,1):
            W=T((x,s*w,R),rx=np.pi/2 if s<0 else -np.pi/2); t=M(); n=12 if fine else 8
            if arch: lathe(t,[(R*1.15,-.005),(R*.8,-.005)],n,I['blackmetal'],cap=False)
            lathe(t,[(R,-.12),(R,.03),(R*.70,.05)],n,I['jetgrey'],cap=False); lathe(t,[(R*.70,.05),(R*.24,.02),(0,.03)],n,I['zincsteel'],smooth=False,cap=False); m.merge(t,W)
    if kind=='t':
        w=.84; P=[(.92,.50),(2.34,.50),(2.47,.62),(2.50,.98),(2.38,1.30),(2.16,1.86),(2.02,1.96),(1.06,1.96),(.92,1.86)]
        X=A_(P); mid=A_([1.66,1.2]); ring=[np.c_[mid[0]+(X[:,0]-mid[0])*q,np.full(len(X),y),mid[1]+(X[:,1]-mid[1])*q] for y,q in((-w,.90),(-w+.03,.97),(-w+.10,1.),(w-.10,1.),(w-.03,.97),(w,.90))]; G=A_([[v for v in R]+[R[0]] for R in ring]); grid(m,G,c,smooth=True,rnd=r)
        for R,f in((ring[0],1),(ring[-1],-1)): m.add(R,[list(range(len(R)))[::f]],None,c,r)
        gl=lambda V:twin(m,V,'carglass'); gl([(2.395,-.70,1.30),(2.395,.70,1.30),(2.185,.64,1.84),(2.185,-.64,1.84)]); [gl([(1.16,s*.846,1.22),(2.16,s*.846,1.22),(1.98,s*.846,1.78),(1.16,s*.846,1.78)]) for s in(-1,1)]; gl([(.905,-.6,1.3),(.905,.6,1.3),(.905,.6,1.75),(.905,-.6,1.75)])
        bx(m,(2.46,0,.72),(.10,1.2,.16),'blackmetal'); [bx(m,(2.43,s*.66,.78),(.12,.24,.20),'cleanwhite') for s in(-1,1)]; bx(m,(2.40,0,.52),(.20,1.66,.18),'sheetgrey')
        bx(m,(-.05,0,.52),(4.5,.9,.16),'blackmetal'); bx(m,(-.72,0,.80),(3.15,1.70,.07),'sheetgrey'); [pb((-.72,s*.84,1.02),(3.15,.05,.38)) for s in(-1,1)]; pb((-2.27,0,1.02),(.05,1.70,.38)); pb((.82,0,1.36),(.05,1.70,1.06))
        [bx(m,(-2.31,s*.62,.68),(.05,.34,.13),'postred') for s in(-1,1)]; bx(m,(-2.31,0,.66),(.03,.44,.14),'cleanwhite'); [bx(m,(2.16,s*1.02,1.38),(.10,.14,.30),'blackmetal') for s in(-1,1)]
        rr=np.random.default_rng(3); [bx(m,(x,y,.84+h/2),(.62,.72,h),q,rnd=rr.random()) for x in(-1.85,-1.15,-.45,.25) for y,h,q in((-.38,rr.uniform(.25,.62),('ochrepanel','honeypanel','cleanwhite')[int(rr.integers(3))]),(.38,rr.uniform(.25,.62),('ochrepanel','navy','discream')[int(rr.integers(3))]))]
        wheel(1.72,.72,.34,False); wheel(-1.35,.72,.34,False); return m
    e,w=(2.34,.915) if kind=='c' else (2.30,.94); up=0. if kind=='c' else .20
    st=[(-1.,.66,.84,.46),(-.975,.80,.95,.32),(-.90,.95,1.01,.24),(-.62,1.,.99,.19),(-.15,1.,.96,.18),(.30,1.,.93,.18),(.56,.99,.90,.19),(.80,.94,.80,.21),(.93,.84,.69,.26),(.985,.66,.60,.36),(1.,.50,.54,.42)]
    if kind=='s': st=[(x,q,z+up*(1. if x<.35 else .9),b+.05) for x,q,z,b in st]
    sec=lambda q,z,b:[(-q*.90,b),(-q*.985,b+(z-b)*.30),(-q,b+(z-b)*.62),(-q*.975,z-.10),(-q*.90,z-.025),(-q*.55,z+.012),(0,z+.022)]; Q=[]
    for x,q,z,b in st: h=sec(q*w,z,b); h=h+[(-y,zz) for y,zz in h[::-1][1:]]; Q.append([(x*e,y,zz) for y,zz in h])
    F(Q); m.add(A_(Q[0]),[list(range(len(Q[0])))],None,c,r); m.add(A_(Q[-1]),[list(range(len(Q[-1])))[::-1]],None,c,r); bx(m,(0,0,.24+up*.2),(e*1.66,w*1.66,.16),'blackmetal')
    belt=.965+up; top=(1.44 if kind=='c' else 1.68); x0,x1,x2,x3=((-.70,-.36,.10,.50) if kind=='c' else (-.93,-.78,.10,.46)); x0,x1,x2,x3=[v*e for v in(x0,x1,x2,x3)]; yb,yt=w*.84,w*.655
    arch=lambda x,y,z:[(x,-y,z-.075),(x,-y*.90,z-.022),(x,-y*.45,z+.006),(x,0,z+.014),(x,y*.45,z+.006),(x,y*.90,z-.022),(x,y,z-.075)]
    R=[arch(x1,yt,top-.03),arch(x1*.55+x2*.45,yt*1.01,top+.005),arch(x2,yt*.99,top-.02)]; F(R)
    fa=[(x3,-yb*.96,belt-.045),(x3+.10,-yb*.5,belt-.03),(x3+.13,0,belt-.025),(x3+.10,yb*.5,belt-.03),(x3,yb*.96,belt-.045)]; fb=[(x2+.02,-yt*.95,top-.06),(x2+.04,-yt*.5,top-.022),(x2+.05,0,top-.012),(x2+.04,yt*.5,top-.022),(x2+.02,yt*.95,top-.06)]; grid(m,A_([fb,fa]),gl_,smooth=True,rnd=.5)
    ra=[(x0,-yb*.93,belt+.03),(x0-.08,-yb*.5,belt+.04),(x0-.10,0,belt+.045),(x0-.08,yb*.5,belt+.04),(x0,yb*.93,belt+.03)]; rb=[(x1-.02,-yt*.95,top-.07),(x1-.03,-yt*.5,top-.034),(x1-.035,0,top-.024),(x1-.03,yt*.5,top-.034),(x1-.02,yt*.95,top-.07)]; grid(m,A_([ra,rb]),gl_,smooth=True,rnd=.5)
    for s in(-1,1):
        V=[(x0+.16,s*yb,belt-.01),(x3-.10,s*yb,belt-.03),(x2+.02,s*(yt+.012),top-.085),(x1+.05,s*(yt+.012),top-.085)]; m.add(A_(V),[[0,1,2,3][::-s]],None,gl_,.5)
        for a,b,q in((V[1],V[2],.045),(V[0],V[3],.085 if kind=='c' else .07),(((x0+x3)/2+.12,s*(yb+.004),belt-.01),((x1+x2)/2+.10,s*(yt+.016),top-.09),.032)): bar(a,b,q*1.7,q*.9)
        pb((x3-.22,s*(w+.07),belt+.02),(.12,.20,.13))
        bx(m,(e*.912,s*w*.60,.645+up*.85),(.17,.36,.085),'cleanwhite',rnd=.9); bx(m,(-e*.945,s*w*.60,.84+up*.9),(.16,.46,.12),'postred',rnd=.7)
        if fine: [bx(m,(x,s*(w*.992),.80+up),(.16,.03,.03),'zincsteel') for x in(-.34*e,.10*e)]; [bx(m,(x,s*(w*.996),.62+up*.6),(.012,.012,.56),'blackmetal') for x in(-.10*e,.33*e)]
    bx(m,(e*.985,0,.50+up*.7),(.07,.86,.10),'blackmetal'); bx(m,(-e*.995,0,.62+up*.5),(.05,.44,.11),'cleanwhite'); bx(m,(-e*.985,0,.86+up*.9),(.05,.84,.035),'postred'); wheel(-.60*e,w*.955,.325+up*.15); wheel(.63*e,w*.935,.325+up*.15); return m
def roadcars(at):
    """cars on a road, each at [x, y, height, heading in degrees, kind]: c saloon, v high estate car, t small truck with an open bed"""
    S=H.Scene(); S.g('b'); A={}; tint=dict(c=(0,),v=(0,),t=(2,0,2,2))
    for i,(x,y,z,a,k) in enumerate(at): A.setdefault((k,tint[k][(i*5+i//3)%len(tint[k])]),[]).append(T((x,y,z),rz=np.radians(a)))
    for (k,n),v in A.items(): m=M(); autobody(m,dict(c='c',v='s',t='t')[k],n); S.lib[f'rc-{k}{n}']=('m',m); S.put(f'rc-{k}{n}',v)
    return S,None,[]
def roadposts(lamps=(),arms=()):
    """along a road: lamp posts with one arm, [x, y, height of the ground, heading of the arm in degrees], and a post whose long arm holds a board of lights over the lanes"""
    S=H.Scene(); g=S.g('b'); m=M(); Q=[(0,0,0),(0,0,7.2),(.25,0,8.1),(.9,0,8.55),(2.1,0,8.7)]; [rod(m,a,b,q,'sheetgrey',7) for a,b,q in zip(Q[:-1],Q[1:],(.09,.07,.06,.05))]; lathe(m,[(.16,0),(.16,.5),(.09,.6)],8,I['sheetgrey'],cap=False); bx(m,(2.35,0,8.68),(.75,.26,.10),'sheetgrey'); bx(m,(2.38,0,8.62),(.55,.18,.03),'ledline'); S.lib['roadlamp']=('m',m); lamps and S.put('roadlamp',[T((x,y,z),rz=np.radians(a)) for x,y,z,a in lamps])
    for x,y,z,a,l in arms:
        W=T((x,y,z),rz=np.radians(a)); P=lambda *p:put_(W,p); rod(g,P(0,0,-.1),P(0,0,7.6),.17,'sheetgrey',10); rod(g,P(0,0,6.6),P(l,0,6.9),.10,'sheetgrey',8); rod(g,P(0,0,7.5),P(l*.45,0,6.8),.05,'sheetgrey',6)
        for q in(0,np.pi): V=W@T((l*.60,0,0),rz=q); bx(g,(0,-.16,6.1),(l*.66,.18,.92),'blackmetal',V); word_(g,V,'안전운행',0,5.76,.62,'limepaint',y=-.26,wide=1.5,t=.15)
    return S,None,[]
def streetfloor(rings,z=.05,lines=()):
    """surface of the lanes of a market. rings: [outline, [the blocks that stand in it], material]; lines: [[x, y], [x, y], material, width] of painted stripes"""
    S=H.Scene(); g=S.g('b'); [lid(g,q,z,m,holes) for q,holes,m in rings]
    for a,b,m,w in lines: a,b=A_(a),A_(b); n=A_([-(b-a)[1],(b-a)[0]])/np.linalg.norm(b-a)*w/2; quad(g,[(*(a-n),z+.03),(*(b-n),z+.03),(*(b+n),z+.03),(*(a+n),z+.03)],m)
    return S,None,[]
MAKE=dict(vaultways=vaultways,crossdome=crossdome,sidecanopy=sidecanopy,shops=shops,stallrows=stallrows,netlot=netlot,newblock=newblock,oldblock=oldblock,parkdeck=parkdeck,longblock=longblock,arcgate=arcgate,boardgate=boardgate,beamway=beamway,overstation=overstation,roadbridge=roadbridge,roadcars=roadcars,roadposts=roadposts,streetfloor=streetfloor)
