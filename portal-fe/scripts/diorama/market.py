"""A country market where a creek joins the river: goods under open halls, cloth drawn over the lanes, statues on the square, and the arch bridge painted in two colours. Local axes: x right, -y forward, z up."""
import numpy as np, hanok as H
from kit import *
from parts import I
from sights import rod,UP
from works import beam

def face(g,P,mat,to=UP,uv=None,smooth=False,rnd=None):
    """grid whose front looks the given way, one direction for the sheet or one for each cell"""
    P=np.asarray(P,float); n=np.cross(P[1:,:-1]-P[:-1,:-1],P[:-1,1:]-P[:-1,:-1]); grid(g,P,I[mat],uv=uv,smooth=smooth,rnd=rnd,flip=bool((n*np.asarray(to,float)).sum()<0))
def slab(g,C,N,w,t,top,side=None):
    """roadway of thickness t along the centre line C"""
    a,b=C+N*w/2,C-N*w/2; dn=np.array([0,0,t]); side=side or top; face(g,np.stack([a,b],1),top); face(g,np.stack([a-dn,b-dn],1),side,-UP); face(g,np.stack([a,a-dn],1),side,N[:-1,None]); face(g,np.stack([b,b-dn],1),side,-N[:-1,None])
GOODS=('paper','canvas','white','paper','canvas','sprig','clay','mud','sand','orangered','yellow','petal','leaf','copper')
JAMO=dict(n=((0,1,0,0),(0,0,1,0)),g=((0,1,1,1),(1,1,.75,0)),c=((.3,1.15,.7,1.15),(0,.85,1,.85),(.5,.85,0,0),(.5,.5,1,0)),j=((0,1,1,1),(.5,1,0,0),(.5,.55,1,0)),o=((.3,1,.7,1),(.7,1,1,.5),(1,.5,.7,0),(.7,0,.3,0),(.3,0,0,.5),(0,.5,.3,1)),m=((0,1,1,1),(1,1,1,0),(1,0,0,0),(0,0,0,1)),s=((.5,1,0,0),(.5,.6,1,0)),r=((0,1,1,1),(1,1,1,.5),(1,.5,0,.5),(0,.5,0,0),(0,0,1,0)),b=((0,1,0,0),(1,1,1,0),(0,.5,1,.5),(0,0,1,0)))
VOWEL=dict(a=((.72,1,.72,0),(.72,.5,.95,.5)),ya=((.72,1,.72,0),(.72,.65,.95,.65),(.72,.35,.95,.35)),eo=((.82,1,.82,0),(.60,.5,.82,.5)),ae=((.68,1,.68,0),(.92,1,.92,0),(.68,.5,.92,.5)),i=((.80,1,.80,0),),oh=((0,.06,1,.06),(.5,.06,.5,.34)))
def syllable(c,v,f=''):
    """strokes of one written block in the unit square: first consonant, vowel and closing consonant"""
    lo=.42 if f else 0.; h=1-lo; put=lambda S,x0,x1,y0,y1:[(x0+(x1-x0)*a,y0+(y1-y0)*b,x0+(x1-x0)*c_,y0+(y1-y0)*d) for a,b,c_,d in S]
    return (put(JAMO[c],.18,.82,lo+h*.48,.92) if v=='oh' else put(JAMO[c],0,.50,lo+h*.12,.90))+put(VOWEL[v],0,1,lo,1.)+(put(JAMO[f],.18,.86,0,.30) if f else [])
WARES=((('n','oh','g'),('c','a')),(('j','ae'),('c','eo','b')),(('o','ya','g'),('c','oh')),(('m','ae'),('s','i','r')))   # green tea, river clams, herbs, plums
def _plate(g,x,y,z,w,h,turn=0.,strokes=3,seed=0):
    """lit sign in a black frame with the name of what the stand sells"""
    r=np.random.default_rng(seed); A=T((x,y,z),rz=turn); box(g,(0,0,0),(w+.12,.09,h+.12),0,I['blackmetal'],T=A)
    for s in(-1,1):
        box(g,(0,s*.05,0),(w,.012,h),0,I['white'],T=A)
        for k,q_ in enumerate(WARES[(seed+strokes)%4] if strokes else ()):
            zz=h*(.25-k*.5); e=min(w*.62,h*.38)
            for a,b,c,d in syllable(*q_): p,q=(np.array([a,b])-.5)*e,(np.array([c,d])-.5)*e; l=np.linalg.norm(q-p); u=(q-p)/l; m=(p+q)/2; box(g,(0,0,0),(l+.02,.012,.022),0,I['blackmetal'],T=A@frame((-s*m[0],s*.06,zz+m[1]),(-s*u[0],0,u[1]),(0,1,0),(-u[1],0,-s*u[0])))
def _pack(g,x,y,z,w,d,h,mat,W,kind,r):
    """what lies on a shelf: 0 a tied bag that leans a little, 1 a basket with a heap in it, 2 a jar with a lid"""
    if kind==2:
        m=M(); lathe(m,[(w*.36,0),(w*.42,h*.3),(w*.40,h*.75),(w*.30,h*.86)],7,I[mat],cap=False); lathe(m,[(w*.32,h*.84),(w*.32,h)],7,I['orangered' if r.random()<.5 else 'white']); g.merge(m,W@T((x,y,z))); return
    k,t=(.74,.42) if kind==0 else (1.12,.30); u,v=r.uniform(-.05,.05,2); q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*[w/2,d/2]; lo=h if kind==0 else h*.45; P=np.r_[np.c_[q+[x,y],np.full(4,z)],np.c_[q*k+[x+u*.4,y],np.full(4,z+lo*.62)],np.c_[q*t+[x+u,y+v],np.full(4,z+lo)]]
    P=P@W[:3,:3].T+W[:3,3]; side=lambda a,b:[[a+i,a+(i+1)%4,b+(i+1)%4,b+i] for i in range(4)]
    if kind==0: g.add(P,side(0,4)+side(4,8)+[[8,9,10,11]],None,I[mat],r.random()); return
    g.add(P[:8],side(0,4),None,I['clay'],r.random()); c=np.r_[P[4:8],[(P[4:8].mean(0)+[0,0,h*.42])]]; g.add(c,[[i,(i+1)%4,4] for i in range(4)],None,I[mat],r.random())
def goods(rows=((-9.,0,9.,0),),z=.15,seed=3,step=2.9,skip=.12,tiers=3,signs=2.42,walls=(),ceiling=None,lamps=()):
    """market stands along lines from (x0,y0) to (x1,y1); the buyer stands on the right hand of the line. Shelves climb towards the back with bags, baskets and jars on them. walls: low brick partitions with a timber cap; ceiling: [width, depth, height] of the boards under the roof, lamps hang from it"""
    F,N=H.Scene(),H.Scene(); r=np.random.default_rng(seed); f,n=F.g('far'),N.g('b')
    for x0,y0,x1,y1 in rows:
        a,b=np.array([x0,y0]),np.array([x1,y1]); L=np.linalg.norm(b-a); d=(b-a)/L; tu=np.arctan2(d[1],d[0]); m=max(1,int(round(L/step)))
        for i in range(m):
            if r.random()<skip: continue
            c=a+d*(i+.5)*L/m; W=T((*c,z),rz=tu); w=L/m-.5; cloth=str(r.choice(['white','yellow','canvas','navy','pine','pine'])); kind=r.random(); pick=GOODS if kind<.6 else ('sprig','leaf','yellow','orangered','paper') if kind<.8 else ('clay','mud','sand','copper','canvas'); sort=0 if kind<.45 else 1 if kind<.8 else 2
            for g,fine in((f,False),(n,True)):
                q=np.random.default_rng(seed*97+i+int(x0*7)); box(g,(0,.42,.24),(w,.9,.48),0,I[cloth],T=W); fine and box(g,(0,-.045,.40),(w*.86,.02,.16),0,I['white' if cloth!='white' else 'yellow'],T=W)
                for k in range(tiers):
                    y,h=.12+.34*k,.50+.26*k; box(g,(0,y,h),(w,.36,.05),0,I['pine'],T=W); s=.30 if fine else .95; u=-w/2+s*.55
                    while u<w/2-s*.3:
                        t=q.uniform(.24,.38); c_=str(q.choice(pick)); _pack(g,u,y,h+.025,s*.94,.31,t,c_,W,sort if fine else 0,q)
                        if fine and k<tiers-1 and q.random()<.4: box(g,(u,y-.185,h+.04),(.13,.012,.09),0,I['yellow' if q.random()<.6 else 'white'],T=W)
                        u+=s
                box(g,(0,1.05,.95),(w,.05,1.1),0,I['pine'],T=W)
                if signs: P=(W@np.array([w*.5+.22,-.12,signs-z,1]))[:3]; _plate(g,*P,.42,.62,tu,1+seed if fine else 0,i)
    for x0,y0,x1,y1,h in walls:
        a,b=np.array([x0,y0]),np.array([x1,y1]); c=(a+b)/2; L=np.linalg.norm(b-a); W=T((*c,z),rz=np.arctan2(*(b-a)[::-1]))
        for g in(f,n): box(g,(0,0,h/2),(L,.12,h),0,I['claytile'],T=W); box(g,(0,0,h+.03),(L+.06,.18,.06),0,I['pine'],T=W)
    if ceiling:
        w,d,h=ceiling; X=np.linspace(-w/2,w/2,int(w/1.5)+1); Y=np.linspace(-d/2,d/2,int(d/1.5)+1)
        for g in(f,n): face(g,np.stack([np.c_[X,np.full(len(X),y),np.full(len(X),h)] for y in Y]),'pine',-UP); [box(g,(x,0,h-.09),(.14,d,.18),0,I['pine']) for x in np.arange(-w/2+1.4,w/2,2.9)]
    for x,y,h in lamps:
        for g in(f,n): lathe(g,[(.24,0),(.05,.16)],8,I['white'],c=(x,y,h)); rod(g,(x,y,h+.1),(x,y,h+.6),.012,'blackmetal',3)
    return F,N,[]
def shades(cloths,seed=5):
    """cloth stretched over a lane between two rows of thin posts. cloths: {path: [[x, y, z], ...] of the middle line, w, mat, post, gap, sag}"""
    S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed)
    for c in cloths:
        p=np.asarray(c['path'],float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]; gap=c.get('gap',4.2); n=max(1,int(round(L[-1]/gap))); s=np.linspace(0,L[-1],n*4+1); C=np.stack([np.interp(s,L,p[:,i]) for i in range(3)],1); d=np.gradient(C[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]; w,sag=c['w'],c.get('sag',.30); t=(np.arange(n*4+1)%4)/4; hang=np.sin(np.pi*t); U=np.linspace(-1,1,7); tilt=np.repeat(r.uniform(-.14,.14,n+1),4)[:n*4+1]
        P=np.stack([np.c_[C[:,:2]+N*(w/2*u*(1-.07*hang))[:,None],C[:,2]-sag*hang*(.55+.45*(1-u*u))-sag*.7*(1-u*u)+tilt*u] for u in U],1); face(g,P,c['mat'],UP,smooth=True); face(g,P-[0,0,.03],c.get('under',c['mat']),-UP,smooth=True)
        if c.get('post'):
            for i in range(0,n*4+1,4):
                for u in(-1,1): x,y=C[i,:2]+N[i]*w/2*u; rod(g,(x,y,-.3+c.get('foot',0.)),(x,y,C[i,2]+tilt[i]*u+.05),.045,c['post'],6)
            for u in(-1,1): E=np.c_[C[::4,:2]+N[::4]*w/2*u,C[::4,2]+tilt[::4]*u]; [rod(g,a,b,.02,c['post'],4) for a,b in zip(E[:-1],E[1:])]
    return S,None,[]
HANGUL=dict(hwa=((.30,1,.52,1),(.18,.86,.64,.86),(.30,.74,.41,.79),(.41,.79,.52,.74),(.52,.74,.56,.62),(.56,.62,.41,.52),(.41,.52,.26,.62),(.26,.62,.30,.74),(.41,.44,.41,.24),(.08,.22,.72,.20),(.84,1.02,.84,-.02),(.84,.52,1.02,.52)),
 gae=((.06,.90,.44,.90),(.44,.90,.40,.56),(.40,.56,.12,.12),(.66,.98,.66,.04),(.92,1.02,.92,-.02),(.66,.52,.92,.52)),
 jang=((.10,.94,.62,.94),(.38,.92,.10,.52),(.36,.74,.64,.52),(.84,1.02,.84,.42),(.84,.72,1.02,.72),(.40,.38,.62,.34),(.62,.34,.76,.18),(.76,.18,.62,.02),(.62,.02,.38,-.02),(.38,-.02,.24,.16),(.24,.16,.40,.38)),
 teo=((.08,.90,.54,.90),(.08,.90,.08,.16),(.08,.54,.50,.54),(.08,.16,.58,.16),(.90,1.02,.90,-.02),(.66,.52,.90,.52)))
def name_stone():
    """two boulders one on the other, the name of the market cut into the upper one"""
    from sdf import S as D; from landmarks import solid
    S=H.Scene(); g=S.g('b')
    def rock(lo,hi,parts,cut,seed,tris):
        s=D(lo,hi,.05); [s.E(c,r,.35) for c,r in parts]; q=np.random.default_rng(seed); y,z=s.P[...,1],s.P[...,2]
        for k in range(7): v=q.normal(size=3); v/=np.linalg.norm(v); s.d+=(.030*np.sin(2*np.pi*(s.P@v)/q.uniform(.5,1.6)+q.uniform(0,6))).astype(np.float32)
        s.d=np.maximum(s.d,(cut-y)); s.d=np.maximum(s.d,lo[2]+.05-z); front=lambda x,h:(lambda c:lo[1]+.05*int(np.argmax(c<0)) if (c<0).any() else 0.)(s.d[int(round((x-lo[0])/.05)),:,int(round((h-lo[2])/.05))]); return solid(s,.05,'blacksand',tris),front
    low,f0=rock((-1.9,-1.2,-.4),(1.9,1.2,1.6),(((0,0,.45),(1.62,.92,.92)),((-.5,0,.6),(1.0,.8,.78)),((.7,.05,.55),(.8,.75,.75))),-.56,3,1500); up,f1=rock((-2.4,-1.2,1.1),(2.4,1.2,3.3),(((0,0,1.98),(2.05,.84,.72)),((-.35,0,2.3),(1.15,.7,.72)),((1.0,0,1.9),(1.05,.7,.55))),-.50,8,1900)
    g.merge(low); g.merge(up)
    for i,k in enumerate(HANGUL):
        x=(i-1.5)*.68
        for a,b,c,d in HANGUL[k]:
            p,q=np.array([x+(a-.52)*.44,1.98+(b-.5)*.48]),np.array([x+(c-.52)*.44,1.98+(d-.5)*.48]); m_=max(1,int(np.ceil(np.linalg.norm(q-p)/.16)))
            for j in range(m_): e,f=p+(q-p)*j/m_,p+(q-p)*(j+1)/m_; l=np.linalg.norm(f-e); u=(f-e)/l; m=(e+f)/2; box(g,(0,0,0),(l+.05,.07,.062),0,I['dark'],T=frame((m[0],f1(*m)-.06,m[1]),(u[0],0,u[1]),(0,1,0),(-u[1],0,u[0])))
    r=np.random.default_rng(2)
    for c in range(11):
        x=.62-c*.125; z=1.02
        while z>.42+.1*(c%2): h=r.uniform(.03,.06); box(g,(x,f0(x,z)-.03,z),(.05,.04,h),0,I['plaster']); z-=h+.032
    return S,None,[]
def pedlar():
    """travelling merchant of granite under a wide hat with his wares on his back, one foot up on a rock"""
    from sdf import S as D; from landmarks import solid
    S=H.Scene(); g=S.g('b'); [box(g,(0,0,z),(w,w,h),0,I['granite']) for w,z,h in((2.6,.02,.60),(1.75,.60,.56))]
    s=D((-.75,-.80,-.1),(.75,.70,2.55),.019); E,L=s.E,s.L; x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]; cut=lambda d,h,up:np.maximum(d,(h-z)*up)
    s.u(s.box((0,-.02,.0),(.52,.50,.07),.03),.03); E((.16,-.36,.12),(.27,.25,.22),.05); E((.34,-.18,.05),(.2,.2,.14),.05)
    L((-.15,.10,.06),(-.14,.08,.50),.075,.10,.02); L((-.14,.08,.52),(-.12,.03,1.02),.155,.20,.04); E((-.16,.0,.09),(.085,.19,.075),.02); [E((-.145,.085,.16+.09*k),(.092+.007*k,.092+.007*k,.030),.012) for k in range(4)]
    L((.17,-.36,.36),(.18,-.36,.76),.072,.095,.02); L((.18,-.36,.80),(.12,.0,1.06),.165,.20,.04); E((.17,-.44,.35),(.085,.19,.075),.02); [E((.175,-.36,.44+.085*k),(.090+.006*k,.090+.006*k,.028),.012) for k in range(4)]
    s.u(cut(s.cap((0,.05,.90),(0,-.04,1.62),.315,.215),1.0,1.),.02); E((0,-.02,1.62),(.27,.17,.13),.05); s.u(s.cap((0,.045,1.23),(0,.040,1.25),.275,.27),.01)
    [(L((k*.27,-.04,1.62),(k*.35,-.18,1.34),.105,.115,.03),L((k*.35,-.18,1.34),(k*.10,-.40,1.43),.115,.082,.03),E((k*.05,-.43,1.45),(.055,.05,.065),.01)) for k in(-1,1)]
    L((0,-.06,1.70),(0,-.12,1.86),.070,.066,.02); E((0,-.16,1.965),(.108,.128,.150),.02); E((0,-.285,1.945),(.022,.030,.036),.012); E((0,-.265,1.885),(.045,.020,.012),.006); [E((k*.042,-.272,1.985),(.026,.012,.010),.006) for k in(-1,1)]; [E((k*.106,-.14,1.95),(.018,.032,.042),.006) for k in(-1,1)]
    E((0,-.14,2.075),(.43,.43,.026),.012,(0,.14)); s.u(cut(s.cap((0,-.13,2.08),(0,-.11,2.22),.155,.125),2.05,1.),.015)
    s.u(s.box((0,.34,1.55),(.25,.15,.31),.012),.008); [s.cut(s.box((0,.50,1.33+.147*k),(.21,.02,.008),.002),.004) for k in range(4)]; [L((k*.17,.18,1.84),(k*.18,-.18,1.60),.026,.026,.012) for k in(-1,1)]
    s.d-=(.006*np.clip((1.24-z)/.2,0,1)*np.clip((z-.98)/.05,0,1)*np.cos(np.arctan2(y,x)*13)+.007*np.clip((.98-z)/.1,0,1)*np.clip((z-.55)/.1,0,1)*np.cos(np.arctan2(y,x)*17)).astype(np.float32); s.cut(s.box((0,-.36,1.3),(.006,.2,.30),.002),.006)
    s.d=np.maximum(s.d,-z); g.merge(solid(s,.02,'granite',9000),T((0,0,.87))); box(g,(0,-.89,.60),(1.35,.02,.36),0,I['blackmetal']); return S,None,[]
def singer():
    """gilt figure on a bench with a guitar at his knee, one hand raised to the people who pass"""
    from sdf import S as D; from landmarks import solid
    S=H.Scene(); g=S.g('b'); m=36; a=np.arange(m+1)/m*2*np.pi; R=np.array([0,1.0,2.0,2.9]); face(g,np.stack([np.c_[r*np.cos(a),r*np.sin(a),np.full(m+1,.10)] for r in R]),'granite'); face(g,np.stack([np.c_[2.9*np.cos(a),2.9*np.sin(a),np.full(m+1,z)] for z in(.10,-.3)]),'stone',np.stack([np.cos(a),np.sin(a),0*a],1)[None,:-1])
    box(g,(.42,.12,.36),(1.7,.62,.52),0,I['goldleaf']); s=D((-.65,-.90,-.05),(.95,.45,1.62),.0155); E,L=s.E,s.L; x,y,z=s.P[...,0],s.P[...,1],s.P[...,2]; cut=lambda d,h:np.maximum(d,h-z)
    s.u(cut(s.cap((0,.09,.62),(0,.05,1.06),.225,.185),.60),.02); E((0,.06,1.10),(.215,.125,.10),.04); L((0,.04,1.17),(0,.02,1.27),.058,.052,.012); E((0,.0,1.375),(.086,.104,.122),.015)
    s.u(np.maximum(s.ell((0,.022,1.415),(.104,.118,.098)),-(1.425-.9*(-.02-y)-z)*1.),.008); E((0,-.108,1.355),(.017,.024,.030),.008); E((0,-.094,1.305),(.036,.014,.009),.005); [E((k*.088,.01,1.36),(.014,.026,.034),.005) for k in(-1,1)]; [E((k*.036,-.098,1.385),(.028,.008,.020),.003) for k in(-1,1)]; L((-.012,-.104,1.388),(.012,-.104,1.388),.004,.004,.002)
    L((-.10,.0,.66),(-.14,-.42,.63),.105,.088,.02); L((-.14,-.42,.63),(-.15,-.45,.12),.086,.078,.015); s.u(cut(s.cap((-.15,-.46,.02),(-.155,-.60,.03),.058,.055),0.),.01)
    L((.10,.0,.70),(.04,-.42,.77),.105,.088,.02); L((.04,-.42,.77),(.33,-.56,.40),.086,.078,.015); L((.36,-.58,.33),(.47,-.66,.42),.056,.050,.01)
    L((.19,.06,1.12),(.40,-.05,.99),.074,.066,.02); L((.40,-.05,.99),(.60,-.14,1.17),.062,.052,.012); E((.635,-.155,1.225),(.038,.020,.050),.008); [L((.62+.016*k,-.16,1.25),(.60+.034*k,-.165,1.335-.008*abs(k-1.5)),.010,.008,.004) for k in range(4)]; L((.60,-.16,1.215),(.555,-.165,1.255),.011,.009,.004)
    L((-.19,.06,1.12),(-.33,-.08,.88),.074,.066,.02); L((-.33,-.08,.88),(-.36,-.33,.98),.062,.050,.012); E((-.365,-.37,1.0),(.045,.045,.045),.008)
    s.cut(s.box((0,-.21,.86),(.007,.10,.20),.002),.008); [s.cut(s.cap((k*.075,-.17,1.12),(k*.012,-.21,.98),.007),.006) for k in(-1,1)]
    s.d-=(.0045*np.sin(x*46+z*30+np.sin(z*18)*1.4)*np.clip((z-.1)/.05,0,1)*np.clip((1.15-z)/.05,0,1)).astype(np.float32); s.d=np.maximum(s.d,-z); g.merge(solid(s,.0155,'goldleaf',11000),T((0,0,.10)))
    # the guitar stands on its lower rim, leaning on the knee
    t=np.linspace(0,2*np.pi,41)[:-1]; o=[]
    for q in t: c=np.cos(q); w=.215*np.abs(np.sin(q))**.80*np.sign(np.sin(q))*(1.-.20*c-.20*np.exp(-((c-.16)/.26)**2)); o.append((w,.25+.25*c))
    W=T((-.46,-.50,.11),rx=.10,ry=.17); o=np.array(o)[::-1]; o=o if sum(o[i,0]*o[(i+1)%40,1]-o[(i+1)%40,0]*o[i,1] for i in range(40))>0 else o[::-1]; k=len(o); V=np.r_[np.c_[o[:,0],np.full(k,-.055),o[:,1]],np.c_[o[:,0],np.full(k,.055),o[:,1]],[(0,-.055,.25),(0,.055,.25)]]; V=V@W[:3,:3].T+W[:3,3]
    g.add(V,[[i,(i+1)%k,2*k] for i in range(k)]+[[k+(i+1)%k,k+i,2*k+1] for i in range(k)]+[[(i+1)%k,i,k+i,k+(i+1)%k] for i in range(k)],None,I['goldleaf'],.5)
    m=M(); lathe(m,[(.052,0),(.052,.006)],16,I['blackmetal']); g.merge(m,W@frame((0,-.056,.33),(1,0,0),(0,0,1),(0,-1,0))); box(g,(0,-.062,.75),(.052,.030,.56),0,I['goldleaf'],T=W); box(g,(0,-.052,1.09),(.075,.026,.15),0,I['goldleaf'],T=W); box(g,(0,-.062,.16),(.13,.016,.022),0,I['goldleaf'],T=W); [box(g,(e*.052,-.052,1.05+.035*i),(.03,.016,.014),0,I['goldleaf'],T=W) for e in(-1,1) for i in range(3)]; [box(g,(e*.007,-.080,.60),(.0025,.003,.88),0,I['steel'],T=W) for e in(-2,-1,0,1,2)]
    return S,None,[]
def _box_beam(g,P,X,Z,w,h,mat):
    """box girder along points P with the unit vectors across (X) and out of the arch (Z)"""
    q=[P+X*sx*w/2+Z*sz*h/2 for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]; mat,tone=mat if isinstance(mat,tuple) else (mat,None)
    for i in range(4): a,b=q[i],q[(i+1)%4]; o=(a+b)/2-P; face(g,np.stack([a,b],1),mat,o[:-1,None],rnd=tone)
tint=lambda c:(I[c[0]],c[1]) if isinstance(c,tuple) else (I[c],None)
def network_arch(span=160.,rise=32.,reach=99.,z_end=(-2.,-2.),floor=-15.,ground=None,water=-14.,w=14.6,colours=('orangered',('housepaint',9.5/16))):
    """road bridge over a river: two box-section arches lean towards each other, one in each colour, and carry the roadway on crossing steel ropes; at both ends the road goes on over a concrete arch with columns on its back.
    x runs along the road and z=0 is the roadway at the middle. ground: heights of the land at even spacing over the whole length"""
    F=H.Scene(); g=F.g('far'); tot=span/2+reach; top=lambda x:-np.abs(np.asarray(x,float)/tot)**1.7*np.where(np.asarray(x)<0,-z_end[0],-z_end[1]); gr=lambda x:float(np.interp(x,np.linspace(-tot,tot,len(ground)),ground)) if ground is not None else floor
    n=48; X=np.linspace(-tot,tot,n*2+1); C=np.c_[X,X*0,top(X)]; N=np.tile([0,1.,0],(len(X),1)); lift=lambda y,h:C+[0,y,h]
    slab(g,C-[0,0,.10],N,w+.5,.45,'concrete','concrete'); slab(g,C,N,8.4,.10,'asphalt'); [slab(g,lift(s*5.75,.16),N,2.9,.26,'redpaver','concrete') for s in(-1,1)]; [slab(g,lift(s*3.9,.012),N,.13,.004,'white') for s in(-1,1)]; [slab(g,lift(s*.12,.012),N,.09,.004,'yellow') for s in(-1,1)]
    lean=lambda t:8.7-6.0*(1-t*t)                      # half the distance between the arches: wide at the feet, close at the crown
    t=np.linspace(-1,1,41); crown=float(top(0)); A={}
    for s,col in zip((-1,1),colours):
        P=np.c_[t*span/2,s*lean(t),(1-t*t)*rise-1.0+top(t*span/2)]; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; o=np.cross(d,np.tile([0,1.,0],(len(d),1))); o*=np.sign(o[:,2:]+1e-9); o/=np.linalg.norm(o,axis=1)[:,None]; x_=np.cross(d,o); A[s]=P; _box_beam(g,P,x_,o,1.5,2.3,col)
        x=np.linspace(-span/2-1.5,span/2+1.5,25); _box_beam(g,np.c_[x,x*0+s*8.7,top(x)-1.15],np.tile([0,1.,0],(25,1)),np.tile([0,0,1.],(25,1)),1.1,2.0,col); [box(g,(e*(span/2+.4),s*8.7,float(top(e*span/2))-1.0),(4.6,1.45,2.5),0,*tint(col)) for e in(-1,1)]
        at=lambda x:np.array([np.interp(x,P[:,0],P[:,i]) for i in range(3)]); m=17; q=np.linspace(-span/2,span/2,m+2)[1:-1]
        for k,x in enumerate(q):
            for e in(-1,1):
                u=x+e*rise*.42*(1-(x/(span/2))**2)**.6
                if abs(u)<span/2-2.: b=at(u); rod(g,(x,s*8.55,float(top(x))),b-[0,0,.9],.075,'white',4); box(g,(x,s*8.6,float(top(x))+.25),(.34,.34,.5),0,I['steel'])
    for f,col in((-.62,0),(-.24,0),(.0,1),(.26,1),(.52,1),(.74,0)):
        a,b=[np.array([np.interp(f,t,A[s][:,i]) for i in range(3)]) for s in(-1,1)]; d=(b-a)/np.linalg.norm(b-a); x_=np.array([1.,0,0]); _box_beam(g,np.stack([a,b]),np.stack([x_,x_]),np.tile(np.cross(x_,d),(2,1)),1.1,1.4,colours[col])
    [beam(g,(x,-8.4,float(top(x))-1.3),(x,8.4,float(top(x))-1.3),.7,1.4,'steel') for x in np.arange(-span/2+4,span/2,8.)]
    # piers of the river span and the two approaches
    for e in(-1,1):
        z=float(top(e*span/2)); lo=min(gr(e*span/2)-1.5,floor)
        for s in(-1,1):
            q=np.array([(-1.5,-1.6),(1.5,-1.6),(1.5,1.6),(-1.5,1.6)]); K=np.stack([np.c_[q*k+[e*span/2,s*(7.6+o)],np.full(4,h)] for k,o,h in((1.35,1.0,lo),(1.,0.,z-2.2))]); K=np.concatenate([K,K[:,:1]],1); face(g,K,'concrete',(K[:-1,:-1]-[e*span/2,s*8.,0])*[1,1,0])
        beam(g,(e*span/2,-9.0,z-2.7),(e*span/2,9.0,z-2.7),2.6,1.2,'concrete'); x0,x1=e*(span/2+7.),e*(span/2+7.+58.); v=np.linspace(0,1,21); xa=x0+(x1-x0)*v; za0=gr(x0)-.6; za1=gr(x1)-.8; zm=float(top((x0+x1)/2))-2.4; za=za0+(za1-za0)*v+4*v*(1-v)*(zm-(za0+za1)/2)
        for s in(-1,1):
            P=np.c_[xa,xa*0+s*4.2,za]; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; o=np.cross(d,[0,1.,0]); o*=np.sign(o[:,2:]); _box_beam(g,P,np.tile([0,1.,0],(21,1)),o,3.0,1.5,'concrete')
        for x in np.r_[span/2+4.,np.arange(span/2+9.,tot-3.,4.9)]:
            x*=e; ar=float(np.interp(x,*( (xa,za) if e>0 else (xa[::-1],za[::-1]) ),left=-99,right=-99)); foot=max(gr(x)-1.,ar); z=float(top(x))-.5
            if z-foot>.5: [box(g,(x,s*4.4,(z+foot)/2),(.9,1.1,z-foot),0,I['concrete']) for s in(-1,1)]; box(g,(x,0,z-.25),(1.0,13.2,.7),0,I['concrete'])
        box(g,(e*(tot+1.),0,float(top(tot*e))-2.6),(3.,w+.5,5.),0,I['concrete'])
    # railings: a silver fence of flared points outside, three bars by the roadway, lamps on both sides
    for s in(-1,1):
        E=np.c_[X,X*0+s*7.15,top(X)+.16]
        for h in(.35,1.05): _box_beam(g,E+[0,0,h],np.tile([0,1.,0],(len(E),1)),np.tile([0,0,1.],(len(E),1)),.07,.07,'steel')
        K=np.c_[X,X*0+s*4.25,top(X)+.16]
        for h in(.42,.72,1.0): _box_beam(g,K+[0,0,h],np.tile([0,1.,0],(len(E),1)),np.tile([0,0,1.],(len(E),1)),.08,.11,'steel')
        [box(g,(x,s*4.25,float(top(x))+.60),(.16,.14,.95),0,I['steel']) for x in np.arange(-tot+1,tot,4.)]
        for x in np.arange(-tot+1.5,tot,3.0):
            z=float(top(x))+.16; prof=np.array([(.62,.12),(.46,.42),(.24,.80),(.10,1.25),(.015,2.05)]); g.add(np.array([(x+k*a,s*7.15,z+h) for a,h in prof for k in(-1,1)]),[[2*i,2*i+1,2*i+3,2*i+2] for i in range(4)]+[[2*i+2,2*i+3,2*i+1,2*i] for i in range(4)],None,I['panel'],.5)
        for x in np.arange(-tot+12+(s>0)*0,tot-6,30.):
            z=float(top(x)); rod(g,(x,s*4.75,z),(x,s*4.75,z+8.),.10,'panel',6); p=[np.array([x,s*(4.75-k),z+h]) for k,h in((0,8.),(.35,8.9),(1.1,9.6),(2.2,9.9))]; [rod(g,a,b,.07,'panel',5) for a,b in zip(p[:-1],p[1:])]; box(g,(x,s*2.2,z+9.88),(.32,.95,.14),0,I['panel'])
    return F,None,[]
def hipped_shop(w=17.,d=14.,h=3.6,rise=3.4,over=1.1,roof='roofbrown',wall='ocherbrick',open_='SENW',rib=.6,glazed=2.6,flat=False,tarp=False):
    """single-storey restaurant with glazed fronts under a wide hipped sheet roof with white hips"""
    F=H.Scene(); g=F.g('b'); a,b=w/2,d/2
    for k,(l,o) in enumerate(((w,b),(d,a),(w,b),(d,a))):
        V=T(rz=k*np.pi/2); live='SENW'[k] in open_; n=max(2,int(l/2.9)); box(g,(0,-o+.12,h/2-.4),(l,.24,h+.8),0,I[wall],T=V)
        for i in range(n):
            x=(i+.5)*l/n-l/2; box(g,(x-l/n/2,-o-.02,h/2),(.26,.30,h),0,I['pine'],T=V)
            if live: box(g,(x,-o-.03,glazed/2+.12),(l/n-.45,.10,glazed),0,I['glass'],T=V); [box(g,(x+u*(l/n-.5)/2,-o-.09,glazed/2+.12),(.07,.07,glazed),0,I['white'],T=V) for u in(-1,0,1)]; [box(g,(x,-o-.09,z),(l/n-.42,.07,.09),0,I['white'],T=V) for z in(.14,2.05,glazed+.1)]; i%2 or box(g,(x,-o-.16,h-.42),(l/n-.3,.12,.62),0,I[('white','yellow','navy','brickred')[(i//2+k)%4]],T=V)
            else: box(g,(x,-o-.03,1.9),(1.2,.10,.9),0,I['glass'],T=V); box(g,(x,-o-.07,1.42),(1.36,.12,.08),0,I['white'],T=V)
    if flat: box(g,(0,0,h+.05),(w+.7,d+.7,.35),0,I['concrete']); [box(g,(0 if k%2 else s*(a+.27),s*(b+.27) if k%2 else 0,h+.42),(w+.7 if k%2 else .16,.16 if k%2 else d+.7,.5),0,I['white']) for k in(0,1) for s in(-1,1)]; box(g,(a*.4,b*.2,h+.85),(1.7,1.0,1.2),0,I['panel'])
    else:
        A,B=a+over,b+over; r_=max(0.,(max(A,B)-min(A,B))*.93); long_=A>=B; e=np.array([(-A,-B,h),(A,-B,h),(A,B,h),(-A,B,h)]); R=np.array([(-r_,0,h+rise),(r_,0,h+rise)] if long_ else [(0,-r_,h+rise),(0,r_,h+rise)]); quad=((0,1,1,0),(1,2,1,1),(2,3,0,1),(3,0,0,0)) if long_ else ((0,1,0,0),(1,2,1,0),(2,3,1,1),(3,0,0,1))
        for i,j,p,q in quad:
            n=8; u=np.linspace(0,1,n)[:,None]; v=np.linspace(0,1,7); G=np.stack([(e[i]*(1-u)+e[j]*u)*(1-t)+(R[q]*(1-u)+R[p]*u)*t for t in v],1); face(g,G,roof,UP); face(g,G-[0,0,.14],'pine',-UP); o=np.cross(e[j]-e[i],(0,0,1.)); o/=np.linalg.norm(o); L=np.linalg.norm(e[j]-e[i]); beam(g,e[i]-[0,0,.06],e[j]-[0,0,.06],.12,.20,'pine')
            for s in np.arange(rib/2,L,rib):
                f=s/L; a0=e[i]*(1-f)+e[j]*f; l0=np.linalg.norm(R[p]-R[q]); s0=(L-l0)/2; k=min(1.,s/s0 if s0>0 else 1.,(L-s)/s0 if s0>0 else 1.); m0=(e[i]+e[j])/2; top_=(R[p]+R[q])/2; inn=(top_-m0); a1=a0+inn*k; k>.06 and beam(g,a0+[0,0,.03],a1+[0,0,.03],.05,.06,roof)
        for i in range(4): j={0:0,1:1,2:1,3:0}[i] if long_ else {0:0,1:0,2:1,3:1}[i]; beam(g,e[i]+[0,0,.06],R[j]+[0,0,.06],.24,.12,'white')
        r_>.1 and beam(g,R[0]+[0,0,.08],R[1]+[0,0,.08],.28,.14,'white')
    if tarp: q=np.linspace(-1,1,9); G=np.stack([np.c_[np.full(9,x),q*b*.72,h+1.0+1.5*(1-abs(q)**1.6)] for x in np.linspace(-a*.55,a*.75,6)]); face(g,G,'white',UP,smooth=True); face(g,G-[0,0,.03],'white',-UP); [rod(g,(x,s*b*.72,h),(x,s*b*.72,h+1.),.04,'steel',5) for x in np.linspace(-a*.55,a*.75,4) for s in(-1,1)]
    return F,None,[]
def girder_bridge(l=128.,w=13.,deep=1.5,bay=25.,foot=-12.,round_=True,walk=1.5,lamps=0):
    """road bridge on girders over round concrete piers. x runs along the road and z=0 is the roadway"""
    S=H.Scene(); g=S.g('b'); a=l/2; X=np.linspace(-a,a,int(l/3)+1); C=np.c_[X,X*0,X*0]; N=np.tile([0,1.,0],(len(X),1)); slab(g,C+[0,0,-.12],N,w+.4,.34,'concrete','concrete'); slab(g,C,N,w-2*walk-.4,.12,'asphalt'); n=max(2,int(round(l/bay))); m=max(2,int(w/2.6))
    for s in(-1,1):
        walk and slab(g,C+[0,s*(w/2-walk/2-.2),.14],N,walk,.2,'blockpaver','concrete'); slab(g,C+[0,s*(w/2+.02),.42],N,.24,.75,'concrete','concrete'); E=C+[0,s*(w/2+.02),.42]; [rod(g,E[0]+[0,0,h],E[-1]+[0,0,h],.05,'panel',5) for h in(.32,.66)]; [box(g,p+[0,0,.34],(.10,.12,.72),0,I['panel']) for p in E]
        slab(g,C+[0,s*(w/2-walk-.45),.012],N,.13,.004,'white')
    [box(g,(x,0,.012),(2.4,.12,.006),0,I['yellow']) for x in np.arange(-a+2,a,5.)]; [box(g,(0,y,-.46-deep/2),(l,.55,deep),0,I['concrete']) for y in np.linspace(-w/2+1.2,w/2-1.2,m)]
    for i in range(n+1):
        x=-a+l*i/n
        if i in(0,n): box(g,(x,0,-deep-2.),(1.6,w+.4,4.6),0,I['concrete']); continue
        box(g,(x,0,-.46-deep-.55),(1.8,w-.6,1.1),0,I['concrete']); [lathe(g,[(.85,foot),(.85,-1.4-deep)],14,I['concrete'],c=(x,y,0),cap=False) for y in((-w*.28,w*.28) if w>8 else (0,))]
    for i in range(lamps): x=-a+(i+.5)*l/lamps; s=1 if i%2 else -1; y=s*(w/2-.1); rod(g,(x,y,0),(x,y,7.5),.09,'panel',6); rod(g,(x,y,7.5),(x,y-s*1.9,8.1),.06,'panel',5); box(g,(x,y-s*2.,8.08),(.3,.8,.12),0,I['panel'])
    return S,None,[]
MAKE=dict(girder_bridge=girder_bridge,goods=goods,shades=shades,name_stone=name_stone,pedlar=pedlar,singer=singer,network_arch=network_arch,hipped_shop=hipped_shop)
