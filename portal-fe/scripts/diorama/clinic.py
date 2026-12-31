"""Court of a royal-style medicine hall: a railed terrace of white granite, golden ridge birds, a gate on a long flight of steps, large carved stones and a brick chimney tower.
Makers follow landmarks.py: local axes front = -Y, x right, z up, metres, returning (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
pt=lambda k,x,y,z,n=(0,-1.,0):(k,np.array([x,y,z],float),np.asarray(n,float))
W0='white'
def carved(S,name,tris):
    """a carved piece of the palace terrace, cut again in white granite"""
    import fast_simplification as fs; n=name+'w'
    if n not in S.lib: d=np.load(f'sc/{name}.npz'); v,f=fs.simplify(d['v'].astype(np.float32),d['f'].astype(np.int32),1-tris/len(d['f'])); m=M(); m.add(v,[list(map(int,t)) for t in f],None,I[W0],.55,True); S.lib[n]=('m',m)
    return n
def blocks(g,p,q,z0,z1,r,rows,size=(1.3,2.2),deep=.4,mat=W0):
    """courses of long dressed blocks on a wall that runs from p to q with the outside on its right"""
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; n=np.array([d[1],-d[0]]); h=(z1-z0)/rows
    for i in range(rows):
        x=-r.uniform(0,size[0])
        while x<L:
            e=x+r.uniform(*size); a,b=max(x,0),min(e,L); b=L if L-b<.5 else b; box(g,(0,0,0),(b-a-.014,deep,h-.012),0,I[mat],r.uniform(.35,.8),T=frame((*(p+d*(a+b)/2-n*(deep/2-.004*(rows-i))),z0+h*(i+.5)),(*d,0),(*-n,0),(0,0,1))); x=e
            if b>=L: break
def newel(S,g,x,y,z,ang,fine,k=0,w=.42):
    """square post with a lotus collar and a seated beast on top"""
    a=w/2; box(g,(x,y,z+.48),(w,w,.96),0,I[W0],.6)
    lathe(g,[(a*1.0,.96),(a*1.36,1.02),(a*1.42,1.09),(a*1.02,1.15),(a*.98,1.20),(a*1.40,1.30),(a*1.36,1.36)],8,I[W0],c=(x,y,z),rot=np.pi/8,smooth=False,rnd=.6)
    if fine: S.put(carved(S,f'seat{k%3}',520),[T((x,y,z+1.34),rz=ang,s=1.32)])
    else: lathe(g,[(.20,1.34),(.23,1.52),(.15,1.74),(.17,1.88),(.05,2.02)],6,I[W0],c=(x,y,z),smooth=True,rnd=.6)
def bars(S,g,p,q,z,fine,step=1.22):
    """eight-sided hand rail on waisted struts"""
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; a=(np.arange(8)+.5)/8*2*np.pi; sweep(g,np.c_[np.cos(a)*.125,np.sin(a)*.11],[(*p,z+.78),(*q,z+.78)],I[W0],rnd=.6)
    m=max(1,int(round((L-.5)/step))); an=np.arctan2(d[1],d[0]); X=[p+d*L*(i+.5)/m for i in range(m)]
    if fine: S.put(carved(S,'baluster',300),[T((*c,z),rz=an,s=(.92,1.0,1.10)) for c in X])
    else: [g.merge(strut(),T((*c,z),rz=an)) for c in X]
def strut():
    m=M(); lathe(m,[(.20,0),(.09,.26),(.09,.42),(.24,.68)],4,I[W0],rot=np.pi/4,sy=.7,smooth=False,cap=False,rnd=.6); return m
def cheek(g,W,H_,run,t=.36,fine=True):
    """side stone of a stair: its top falls in a round curve and ends in a disc. W maps (out, along the wall, up); a carved flower with four wings stands out of both faces"""
    u=np.linspace(0,np.pi/2,9); c=[(run*.90*np.sin(a),.34+(H_-.30)*np.cos(a)) for a in u]; P=np.array([(0,-.1),*[(x,z) for x,z in c],(run*.97,.10),(run*.97,-.1)]); extrude(g,P,t,I[W0],T=W@frame((0,0,0),(1,0,0),(0,1,0),(0,0,1)),rnd=.62)
    m=M(); lathe(m,[(.30,-t/2-.02),(.33,-t/2+.03),(.33,t/2-.03),(.30,t/2+.02)],14,I[W0],smooth=False,rnd=.66); g.merge(m,W@frame((run*.98,0,.40),(1,0,0),(0,0,1),(0,-1,0))); box(g,(run*.99,0,.02),(.80,t+.16,.20),0,I[W0],.55,T=W)
    if fine and H_>1.6:
        o=np.array([run*.36,H_*.40]); s_=H_*.30
        for e in(-1,1):
            for a,l,b in((.62,1.2,.34),(2.5,1.2,.34),(-.45,.95,.30),(-2.7,.95,.30)):
                k=np.linspace(0,1,7); q=np.r_[np.c_[k*l,b*np.sin(k*np.pi)**.8*(1-.3*k)],np.c_[k[::-1][1:-1]*l,-b*.5*np.sin(k[::-1][1:-1]*np.pi)]]*s_; R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); extrude(g,q@R.T+o,.035,I[W0],T=W@frame((0,e*(t/2+.012),0),(1,0,0),(0,1,0),(0,0,1)),rnd=.4)
            for a in np.arange(5)*2*np.pi/5+.3: v=np.linspace(0,2*np.pi,8)[:-1]; extrude(g,np.c_[np.cos(v),np.sin(v)]*.15*s_+o+np.array([np.cos(a),np.sin(a)])*s_*.20,.05,I[W0],T=W@frame((0,e*(t/2+.015),0),(1,0,0),(0,1,0),(0,0,1)),rnd=.7)
def climb(g,W,w,H_,run,n):
    """steps between two cheeks. W maps (out, along the wall, up)"""
    for i in range(n): h=H_*(1-(i+1)/(n+1)); d=run/n; box(g,(d*(i+.5),0,h/2-.1),(d+.02,w,h+.2),0,I[W0],.5+.06*(i%3),T=W)
def white_terrace(low=(18.8,14.4,13.4,2.1),top=(15.6,11.55,11.2,1.3),front=(8.7,4.0),side=1.75,floor=.35,hall=(24.1,16.7)):
    """two railed platforms of white granite: half width, front, back and height of each; half widths of the front stairs of each; half width of the side stairs"""
    def make(fine):
        S=H.Scene(); g=S.g('far' if not fine else 'terrace'); r=np.random.default_rng(3); z=0; n=0
        for j,((X,F_,B,h),wd) in enumerate(zip((low,top),front)):
            C=[(-X,-F_),(X,-F_),(X,B),(-X,B)]; zt=z+h; rows=5 if j==0 else 3
            if fine: [blocks(g,C[i],C[(i+1)%4],z,zt-.24,r,rows) for i in range(4)]
            H.ashlar(g,np.eye(4),-X+.06,X-.06,-F_+.06,B-.06,z-(1.2 if j==0 else .3),zt-.2,W0,W0); box(g,(0,(B-F_)/2,zt-.12),(2*X+.24,F_+B+.24,.24),0,I[W0],.66)
            a=low if j==0 else top; V=np.array([(-X+.1,-F_+.1,zt+.004),(X-.1,-F_+.1,zt+.004),(X-.1,B-.1,zt+.004),(-X+.1,B-.1,zt+.004)]); g.add(V,[[0,1,2,3]],None,I['granite'],.6)
            e=.27; x,f,b=X-e,-F_+e,B-e; run=2.9 if j==0 else 2.0; steps=11 if j==0 else 7; sl=side
            for s in(-1,1):   # corners, jambs of the front stair, jambs of the side stairs
                for q,an in(((s*x,f),s*.785),((s*x,b),s*2.356),((s*(wd+.2),f),0),((s*x,-sl-.2),s*np.pi/2),((s*x,sl+.2),s*np.pi/2)): newel(S,g,*q,zt,an,fine,n); n+=1
                bars(S,g,(s*(wd+.45),f),(s*(x-.24),f),zt,fine); bars(S,g,(s*x,f+.24),(s*x,-sl-.45),zt,fine); bars(S,g,(s*x,sl+.45),(s*x,b-.24),zt,fine)
                Q=frame((s*X,0,z),(s,0,0),(0,s,0),(0,0,1)); climb(g,Q,2*sl,h,run*.9,steps); [cheek(g,Q@T((0,k*(sl+.2),0)),h,run,fine=fine) for k in(-1,1)]
            bars(S,g,(-x+.24,b),(x-.24,b),zt,fine)
            Q=frame((0,-F_,z),(0,-1,0),(1,0,0),(0,0,1)); m=12 if j==0 else 7; rn=3.9 if j==0 else 2.35; climb(g,Q,2*wd,h,rn,m); [cheek(g,Q@T((0,k*(wd+.2),0)),h,rn*1.06,fine=fine) for k in(-1,1)]
            z=zt
        X,D=hall; H.ashlar(g,np.eye(4),-X/2-1.35,X/2+1.35,-D/2-1.35,D/2+1.35,z,z+floor-.02,W0,'granite')
        return S
    z1=low[3]; z2=z1+top[3]
    return make(False),make(True),[pt('woldae',-low[0]*.72,-low[1],z1*.5),pt('dongjaseokju',-low[0]+.27,-low[1]+.1,z1+1.2,(-.6,-.8,0)),pt('dollandae',-top[0]*.72,-top[1]+.2,z2+.80),pt('somaetdol',front[0]+.4,-low[1]-1.6,1.1,(1,0,0)),pt('gyedan',0,-low[1]-1.9,1.1,(0,-.7,.7))]
def sunbirds(x=8.9,h=2.,w=1.6):
    """pair of three-legged birds in gold on the two ends of a ridge: they face each other with raised wings, and one long tail plume rises behind each and bends over its head"""
    S=H.Scene(); g=S.g('b'); G=I['yellow']; P=[]
    for s in(-1,1):
        m=M(); box(m,(0,0,.06),(w*.62,.56,.42),0,I['goldleaf']); box(m,(-w*.42,0,-.16),(.34,.50,.52),0,I['goldleaf']); lathe(m,[(.27,.26),(.36,.33),(.20,.40)],10,I['goldleaf'],smooth=False)
        for a,b in((.10,.08),(.10,-.08),(-.10,0)): box(m,(a,b,.50),(.07,.06,.26),0,G)
        k=np.linspace(0,1,12); a=np.arange(8)/8*2*np.pi; body=np.c_[np.interp(k,[0,.3,.6,.8,1],[-.34,-.06,.14,.12,.20]),np.zeros(12),np.interp(k,[0,.3,.6,.8,1],[.62,.72,.92,1.20,1.36])]; sweep(m,np.c_[np.cos(a)*.17,np.sin(a)*.20],body,G,smooth=True,scale=np.interp(k,[0,.15,.42,.66,.84,.94,1],[.30,.85,1.10,.74,.46,.58,.25]))
        m.add([(.24,-.05,1.36),(.24,.05,1.36),(.46,0,1.27),(.22,0,1.44)],[[0,2,3],[1,3,2],[0,1,2]],None,I['goldleaf']); box(m,(.12,0,1.50),(.18,.04,.16),0,I['orangered'])
        for e in(-1,1):   # each wing is a fan of four feathers
            for j in range(4):
                t=np.linspace(0,1,7); q=np.c_[-.02-.07*j-.16*t*j*.6,e*(.15+(.40-.06*j)*np.sin(t*2.2)),.78+(.66-.10*j)*t+.05*j]; sweep(m,np.array([(-.025,-.085),(.025,-.085),(.025,.085),(-.025,.085)]),q,G,up=(1,0,.2),scale=np.interp(t,[0,.5,1],[.9,1.1,.25]))
        t=np.linspace(0,1,15); q=np.c_[np.interp(t,[0,.2,.45,.7,.9,1],[-.26,-.50,-.52,-.26,.16,.38]),np.zeros(15),np.interp(t,[0,.2,.45,.7,.9,1],[.64,.80,1.22,h*.87,h*.985,h*.93])]; q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4; sweep(m,np.array([(-.05,-.08),(.05,-.08),(.05,.08),(-.05,.08)]),q,G,up=(0,1,0),scale=np.interp(t,[0,.3,.85,1],[1.1,1.1,.8,.5]))
        g.merge(m,T((s*x,0,0))@np.diag([-s,1.,1.,1.])); P.append(pt('samjogo',s*x,-.3,h*.45))
    return S,None,P[:1]
def nameplate(word='donguijeon',w=3.75,h=1.5,ink='yellow',lean=.20):
    """name board under the eaves, black with a red frame, read from right to left"""
    S=H.Scene(); g=S.g('b'); M_=frame((0,0,0),(1,0,0),(0,np.cos(lean),-np.sin(lean)),(0,np.sin(lean),np.cos(lean))); box(g,(0,0,0),(w,.10,h),0,I['blackmetal'],T=M_); [box(g,(0,-.03,s*h/2),(w+.26,.18,.15),0,I['reddk'],T=M_) for s in(-1,1)]; [box(g,(s*w/2,-.03,0),(.15,.18,h),0,I['reddk'],T=M_) for s in(-1,1)]
    L=WORDS[word]; e=min(h*.74,w/len(L)*.80)
    for i,k in enumerate(L):
        x=((len(L)-1)/2-i)*w/len(L)*.94
        for a,b,c,d in INK[k]: p,q=np.array([x+(a-.5)*e,(b-.5)*e]),np.array([x+(c-.5)*e,(d-.5)*e]); n=np.linalg.norm(q-p); box(g,(0,0,0),(n+.05,.03,e*.075),0,I[ink],T=M_@frame(((p+q)[0]/2,-.06,(p+q)[1]/2),((q-p)[0]/n,0,(q-p)[1]/n),(0,1,0),(-(q-p)[1]/n,0,(q-p)[0]/n)))
    return S,None,[pt('hyeonpan',0,-.1,0)]
WORDS=dict(donguijeon=('dong','ui','jeon'),gicheonmun=('gi','cheon','mun'),jeongakjeon=('jeonn','gak','jeon'))
INK=dict(dong=((.12,.86,.88,.86),(.24,.70,.76,.70),(.24,.53,.76,.53),(.24,.36,.76,.36),(.24,.70,.24,.36),(.76,.70,.76,.36),(.5,1,.5,0),(.46,.34,.10,.06),(.54,.34,.92,.06)),
 ui=((.08,.98,.52,.98),(.10,.98,.10,.56),(.10,.56,.52,.56),(.18,.84,.48,.84),(.18,.70,.48,.70),(.33,.96,.33,.60),(.62,.98,.90,.98),(.62,.98,.58,.80),(.90,.98,.93,.82),(.60,.72,.92,.72),(.66,.70,.92,.52),(.88,.70,.60,.52),(.08,.44,.92,.44),(.20,.34,.80,.34),(.20,.34,.20,.02),(.80,.34,.80,.02),(.20,.02,.80,.02),(.20,.16,.80,.16),(.42,.44,.38,.18),(.58,.44,.62,.18)),
 jeon=((.12,.96,.52,.96),(.12,.80,.52,.80),(.12,.96,.12,.50),(.12,.50,.04,.04),(.52,.96,.52,.80),(.18,.64,.52,.64),(.28,.74,.28,.36),(.42,.74,.42,.36),(.14,.36,.56,.36),(.26,.24,.18,.06),(.42,.24,.50,.06),(.66,.98,.88,.98),(.66,.98,.62,.68),(.88,.98,.90,.72),(.62,.52,.92,.52),(.90,.52,.60,.04),(.66,.44,.95,.04)),
 jeonn=((.14,1,.06,.84),(.12,.92,.42,.92),(.28,.92,.32,.80),(.62,1,.54,.84),(.60,.92,.92,.92),(.76,.92,.80,.80),(.30,.76,.74,.76),(.74,.76,.66,.60),(.10,.60,.92,.60),(.48,.60,.16,.40),(.42,.50,.12,.24),(.48,.44,.08,.08),(.44,.54,.56,.30),(.56,.30,.50,.02),(.50,.02,.38,.08),(.84,.52,.60,.38),(.60,.40,.94,.06)),
 gak=((.32,1,.32,.86),(.06,.84,.60,.84),(.30,.82,.14,.60),(.14,.60,.44,.60),(.50,.72,.08,.26),(.52,.46,.06,.02),(.34,.28,.56,.04),(.74,.88,.74,.26),(.92,1,.92,.04),(.92,.04,.80,.10)),
 gi=((.28,1,.12,.80),(.24,.90,.88,.90),(.24,.78,.78,.78),(.16,.66,.74,.66),(.74,.66,.78,.20),(.78,.20,.95,.06),(.95,.06,.95,.20),(.40,.58,.40,.04),(.12,.36,.66,.36),(.20,.54,.30,.42),(.60,.54,.50,.42),(.38,.34,.14,.08),(.42,.34,.66,.10)),
 cheon=((.16,.88,.84,.88),(.06,.54,.94,.54),(.5,.88,.44,.50),(.44,.50,.08,.04),(.52,.54,.92,.04)),
 mun=((.10,.98,.10,.0),(.90,.98,.90,.0),(.10,.98,.42,.98),(.58,.98,.90,.98),(.42,.98,.42,.62),(.58,.98,.58,.62),(.10,.80,.42,.80),(.58,.80,.90,.80),(.10,.62,.42,.62),(.58,.62,.90,.62)))
def three_commas(r=.72):
    """round board on a gate leaf with three commas in yellow, blue and red"""
    S=H.Scene(); g=S.g('b'); m=M(); lathe(m,[(r*1.10,0),(r*1.10,.05)],22,I['goldleaf'],smooth=False); g.merge(m,frame((0,0,0),(1,0,0),(0,0,1),(0,-1,0)))
    for i,c in enumerate(('orangered','navy','yellow')):
        a0=i*2*np.pi/3+.5; t=np.linspace(0,1,13); out=np.c_[np.cos(a0+t*2*np.pi/3),np.sin(a0+t*2*np.pi/3)]*r
        arm=lambda a:np.array([[np.cos(a+1.15*(1-k)-1.15+1.15)*r*k,np.sin(a+1.15*(1-k))*r*k] for k in np.linspace(0,1,9)])
        P=np.r_[arm(a0),out[1:],arm(a0+2*np.pi/3)[::-1][1:-1]]; V=np.c_[P[:,0],np.full(len(P),-.062),P[:,1]]; tr,_=tri(P if area(P)>0 else P[::-1]); V=V if area(P)>0 else V[::-1]; g.add(V,[list(map(int,f)) for f in tr]+[list(map(int,f[::-1])) for f in tr],None,I[c],.6)
    return S,None,[pt('taegeuk',0,-.08,0)]
def raised_gate(bays=(3.5,4.1,3.7),d=5.2,col=(3.45,2.75),over=2.0,board='gicheonmun'):
    """gate of three bays whose middle bay stands higher than its neighbours: painted, gabled roofs, two red leaves in the middle with the three commas on the seam, the side bays open"""
    import landmarks as L; from rampart import merge
    F,N=H.Scene(),H.Scene(); P=[]; a,b,c=bays; q=dict(ny=2,roof='mat',base=0.,podium=False,over=over)
    for w,x,k,v,keep in((b,0,col[0],dict(nx=1,steps=1,between=True,front='O',back='O',side='OO',orn=0),('sumaksae','dancheong','yongmaru','ikgong','seokkarae')),(a-.30,-(b+a+.30)/2,col[1],dict(nx=1,steps=0,front='O',back='O',side='OO'),()),(c-.30,(b+c+.30)/2,col[1],dict(nx=1,steps=0,front='O',back='O',side='OO'),())):
        P+=[p for p in merge(F,N,L.hall(dict(q,w=w,d=d,col=k,**v)),T((x,0,0))) if p[0] in keep]
    n_=nameplate(board,2.3,.88,ink='edgewhite',lean=.24)[0].m['b']
    for S,fine in((F,False),(N,True)):
        g=S.g('leaves'); h=col[0]-.42; box(g,(0,0,h+.10),(b-.36,.24,.24),0,I['red']); box(g,(0,0,.10),(b-.36,.26,.20),0,I['red'])
        for s in(-1,1):
            box(g,(s*(b/2-.32),0,h/2),(.24,.22,h),0,I['red']); w=b/2-.46; box(g,(s*(w/2+.012),0,h/2+.1),(w,.10,h-.22),0,I['reddk']); [box(g,(s*(w/2+.012),0,z),(w,.15,.13),0,I['reddk'],.4) for z in(.42,h*.52,h-.18)]
            if fine: [box(g,(s*(.16+(w-.30)*i/6),-.085,z),(.055,.03,.055),np.pi/4,I['iron']) for i in range(7) for z in(.42,h*.52,h-.18)]
            for x0,x1 in(((b/2+.30,b/2+c-.2),) if s>0 else ((b/2+.30,b/2+a-.2),)): box(g,(s*x1,-d*.25,1.2),(.09,d*.40,2.3),0,I['reddk']); box(g,(s*(x1-.06),-d*.25,1.35),(.04,d*.30,1.7),0,I['yellow'],.4); box(g,(s*(x0+x1)/2,0,col[1]-.36),(x1-x0,.18,.20),0,I['red'])
        W=T((0,-.10,h*.50)); g.merge(three_commas(.70)[0].m['b'],W); g.merge(n_,T((0,-d/2-.92,col[0]+.36)))
        for x in(-b/2-a,-b/2,b/2,b/2+c):
            for y in(-d/2,0,d/2): lathe(g,[(.36,-.05),(.36,.10),(.30,.20)],6,I['granite'],c=(x,y,0),smooth=False)
    return F,N,P+[pt('taegeuk',0,-.2,h*.5),pt('hyeonpan',0,-d/2-1.,col[0]+.36)]
def board_gate(bays=(1.75,2.35,1.75),h=(2.55,1.9)):
    """notice stand in the shape of a small gate: three tiled roofs, the middle one higher, red posts and a panel in each bay"""
    S=H.Scene(); g=S.g('b'); a,b,c=bays; X=[-b/2-a,-b/2,b/2,b/2+c]; box(g,(0,0,-.1),(sum(bays)+1.2,1.7,.36),0,I['granite'],.6)
    for x,k in zip(X,(1,0,0,1)): box(g,(x,0,h[k]/2+.05),(.26,.26,h[k]),0,I['red']); box(g,(x,0,.14),(.44,.44,.18),0,I['granite'],.7)
    for x0,x1,k,m in((X[0],X[1],1,'white'),(X[1],X[2],0,'greendk'),(X[2],X[3],1,'white')):
        x=(x0+x1)/2; w=x1-x0; z=h[k]; box(g,(x,0,z*.48),(w-.3,.10,z*.72),0,I['reddk']); box(g,(x,-.07,z*.50),(w-.52,.05,z*.60),0,I[m],.6); box(g,(x,0,z-.05),(w,.20,.22),0,I['green']); box(g,(x,0,z+.12),(w+.1,.34,.12),0,I['greendk']); roof(g,x,w+(.9 if k==0 else .7),1.05,z+.22,.62)
        if k==0: [box(g,(x+.12*q,-.10,z*.36+.16*abs(q)),(.9-.1*abs(q),.02,.30),0,I['lawn'],.4) for q in(-1,1)]; box(g,(x,-.10,z*.62),(w-.62,.02,z*.24),0,I['blue'],.8)
    return S,None,[]
def roof(g,x,l,e,z,h):
    """gabled roof of tiles, l long, reaching e to both sides, over the point x"""
    for s in(-1,1):
        o=np.linspace(0,1,5); y=np.stack([np.c_[np.full(5,x+k*l/2),s*o*e,z+h*(1-o)**1.25+.0*o] for k in(-1,1)]); u=np.stack([np.c_[np.full(5,k*l/2),o*e*1.15] for k in(-1,1)]); grid(g,y,I['roofpat'],uv=u,smooth=False,flip=s>0); grid(g,y-[0,0,.10],I['pine'],smooth=False,flip=s<0)
        for k in np.arange(-l/2+.1,l/2,.24): box(g,(x+k,s*e,z-.02),(.13,.05,.13),0,I['tile'],.4)
        for k in(-1,1): q=y[0 if k<0 else 1]; sweep(g,[(-.09,-.05),(.09,-.05),(.09,.12),(-.09,.12)],q+[0,0,.05],I['tile'])
    t=np.linspace(-1,1,7); sweep(g,[(-.11,0),(.11,0),(.09,.30),(-.09,.30)],np.c_[x+t*l/2,t*0,z+h-.02+.10*np.abs(t)**2.4],I['ridgetile'])
def toad(g,x,y,z,k=1.,a=0.,mat='granite'):
    """squat toad of granite looking to the front"""
    from works import ball
    m=M(); ball(m,(0,.10,.52),.62,mat,(.92,1.12,.80),14); ball(m,(0,-.52,.80),.42,mat,(1.04,.86,.72),12)
    for s in(-1,1): ball(m,(s*.24,-.60,1.08),.13,mat,n=8); ball(m,(s*.52,.34,.34),.36,mat,(.72,1.1,.92),10); ball(m,(s*.44,-.42,.26),.20,mat,(.9,1.,1.4),8); box(m,(s*.50,-.62,.06),(.34,.44,.14),0,I[mat],.5); box(m,(s*.62,.10,.06),(.36,.60,.14),0,I[mat],.5)
    box(m,(0,-.86,.72),(.52,.05,.035),0,I['dark'],.5); g.merge(m,T((x,y,z),rz=a,s=k))
def gate_stairs(w=14.2,h=2.1,n=13,run=4.6,deep=6.4,toads=True,mat='granite'):
    """a gate's platform and the full-width flight in front of it; the edge of the platform is the line y = 0, its floor z = 0"""
    S=H.Scene(); g=S.g('b'); d=run/n; H.ashlar(g,np.eye(4),-w/2,w/2,0,deep,-h-1.2,0.,mat,mat)
    for i in range(n): z=-h*(i+1)/n; box(g,(0,-(i+.5)*d,z/1-.4),(w,d+.02,.80),0,I['stone'],.45+.05*(i%4)); box(g,(0,-(i+1)*d+.006,z-.02),(w,.03,.035),0,I[mat],.9)
    for s in(-1,1):
        extrude(g,np.array([(.3,.10),(.3,-h-.8),(-run-.55,-h-.8),(-run-.55,-h+.16),(-run-.1,-h+.22),(0,.10)]),.46,I[mat],T=frame((s*(w/2+.23),0,0),(0,1,0),(-1,0,0),(0,0,1)))
        if toads: toad(g,s*(w/2-.75),.62,0,.92,-s*.12)
    return S,None,[pt('gyedan',0,-run*.5,-h*.5,(0,-.7,.7)),pt('dukkeobi',-w/2+.75,0,.9)]
def lump(r,seed,k=(1,1,1),n=(20,11),rough=.10,flat=.0):
    """rough boulder: rows of points on a squashed ball pushed in and out by a few broad waves"""
    q=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,n[0]+1); b=np.linspace(-.42*np.pi,.5*np.pi,n[1]); A,B=np.meshgrid(a,b); D=q.normal(size=(7,3)); D/=np.linalg.norm(D,axis=1)[:,None]; ph=q.uniform(0,6,7); fr=q.uniform(1.6,3.6,7)
    N=np.stack([np.cos(B)*np.cos(A),np.cos(B)*np.sin(A),np.sin(B)],-1); w=1+rough*sum(np.sin(fr[i]*(N@D[i])*2+ph[i]) for i in range(7))/2.6; P=N*w[...,None]*r*np.array(k); P[:,-1]=P[:,0]; P[...,2]=np.where(P[...,2]>flat*r*k[2],flat*r*k[2]+(P[...,2]-flat*r*k[2])*.25,P[...,2]) if flat else P[...,2]; return P
def stone_mirror(r=1.24,w=4.6):
    """round carved stone disc with a boss and rings of small signs, set before a pale rough boulder; short railings at both sides"""
    S=H.Scene(); g=S.g('b'); P=lump(1.62,5,(1.06,.46,.98),(22,12),.09); grid(g,P+[-.30,.98,1.42],I['stone'],smooth=True,flip=True)
    W=frame((0,-.24,r+.10),(1,0,0),(0,np.sin(.06),np.cos(.06)),(0,-np.cos(.06),np.sin(.06))); m=M(); lathe(m,[(r,-.30),(r,.02),(r*.97,.05),(r*.95,.05),(r*.94,.02),(r*.71,.02),(r*.70,.035),(r*.68,.035),(r*.67,.02),(r*.42,.02),(r*.41,.035),(r*.39,.035),(r*.38,.02),(r*.15,.02),(r*.14,.10),(r*.07,.16),(.01,.17)],32,I['concrete'],smooth=False)
    for R_,n_ in((.81,36),(.54,24),(.26,12)):
        for i in range(n_): a=i*2*np.pi/n_; q=np.random.default_rng(i+n_).uniform(.6,1.3,2); m.merge(sign_(q),T((R_*r*np.cos(a),R_*r*np.sin(a),.022),rz=a))
    g.merge(m,W); box(g,(0,-.1,.02),(2.2,.9,.16),0,I['granite'],.6)
    for s in(-1,1):
        box(g,(s*(w/2-.55),-w*.42,.42),(.95,.10,.26),0,I['oldbark']); box(g,(s*(w/2-1.02),-w*.42,.45),(.13,.13,.9),0,I['oldbark']); [box(g,(s*(w/2-.32-.2*i),-w*.42,.72),(.07,.07,.36),0,I['oldbark']) for i in range(3)]
        box(g,(s*w/2*.97,0,.42),(.10,w*.80,.26),0,I['oldbark']); [box(g,(s*w/2*.97,y,.72),(.07,.07,.36),0,I['oldbark']) for y in np.linspace(-w*.36,w*.36,9)]
    box(g,(0,-w*.42,.10),(w-.3,.16,.18),0,I['oldbark']); return S,None,[pt('seokgyeong',0,-.42,r+.3)]
def sign_(q): m=M(); box(m,(0,0,0),(.055*q[0],.09*q[1],.02),0,I['ground'],.3); return m
def stone_bowl(w=4.4,d=2.3,h=1.18):
    """huge flat-topped boulder with a wide hollow worked into its top"""
    S=H.Scene(); g=S.g('b'); n=28; a=np.linspace(0,2*np.pi,n+1); q=np.random.default_rng(8); k=1+.10*np.interp(a,np.linspace(0,2*np.pi,10),np.r_[(u:=q.normal(size=9)),u[:1]]); sq=lambda e:np.sign(e)*np.abs(e)**.72; X,Y=sq(np.cos(a))*w/2*k,sq(np.sin(a))*d/2*k
    V=np.array([np.c_[X*f,Y*f,np.full(n+1,z*h)] for f,z in((.90,-.1),(.97,.12),(1.,.45),(.985,.80),(.95,.94),(.90,1.),(.72,1.005),(.66,.90),(.58,.70),(.40,.62),(.02,.60))]); V[1:4,:,2]+=q.normal(size=(3,n+1))*.03; V[:,-1]=V[:,0]; grid(g,V,I['crag'],smooth=True,flip=True); return S,None,[pt('bokseokjeong',0,-d/2,h*.6)]
def shell_rock(w=4.7,h=6.0,t=2.5,seed=4):
    """great upright boulder leaning back a little, its face carved like a tortoise shell: six-sided cells with double outlines and signs in them, a bare field in the middle with a dressed oval and a small tablet framed in red characters"""
    F,N=H.Scene(),H.Scene(); q=np.random.default_rng(seed); n=30; a=np.linspace(0,2*np.pi,n+1); sq=lambda e,p:np.sign(e)*np.abs(e)**p; wob=lambda f:1+.045*np.sin(a*f+seed)+.035*np.sin(a*(f+2)+2.1)
    X,Z=sq(np.cos(a),.78)*w/2*wob(2),sq(np.sin(a),.80)*h/2*wob(3); R_=np.array([(-.50,.40),(-.50,.86),(-.40,.97),(-.12,1.02),(.20,.99),(.42,.80),(.50,.40)]); face=lambda x,z:-t*.50+.16*(np.abs(x/(w/2))**2.4+np.abs(z/(h/2))**2.4)
    V=np.array([np.c_[X*k,np.full(n+1,y*t)+q.normal(size=n+1)*.03*(k>.5),Z*k] for y,k in R_]); V[:2,:,1]=[face(X*k,Z*k) for k in(.40,.86)]; V[:,-1]=V[:,0]; V=np.concatenate([np.tile([[0,-t*.50,0]],(n+1,1))[None],V,np.tile([[0,t*.52,0]],(n+1,1))[None]]); W=T((0,0,h*.42),rx=-.13); m=M(); grid(m,V,I['terrace'],smooth=True,flip=True)
    c=.34; hx=np.array([(np.cos(v),np.sin(v)) for v in np.arange(6)*np.pi/3+np.pi/6]); inside=lambda x,z:(np.abs(x)/(w*.405))**2.+(np.abs(z)/(h*.415))**2.<.99; r_=np.random.default_rng(9)
    def line(g,p,r,wd,mt,out=.012): l=np.linalg.norm(r-p); d=(r-p)/max(l,1e-9); e=(p+r)/2; box(g,(0,0,0),(l,.04,wd),0,I[mt],.4,T=W@frame((e[0],face(*e)-out,e[1]),(d[0],0,d[1]),(0,1,0),(-d[1],0,d[0])))
    for S in(F,N):
        g=S.g('b'); g.merge(m,W); fine=S is N
        for i in range(-7,8):
            for j in range(-9,10):
                o=np.array([(i+.5*(j%2))*c*1.80,j*c*1.56])
                if not inside(*o) or (o[0]/1.30)**2+(o[1]/1.60)**2<1: continue
                [line(g,o+hx[k]*c*.95,o+hx[(k+1)%6]*c*.95,.026,'clay',.004) for k in range(6)]
                if fine: [line(g,o+hx[k]*c*.74,o+hx[(k+1)%6]*c*.76,.018,'clay',.004) for k in range(6)]; [line(g,o+r_.uniform(-.36,.36,2)*c,o+r_.uniform(-.36,.36,2)*c,.020,'clay',.004) for _ in range(4)]
        u=np.linspace(0,2*np.pi,25); extrude(g,np.c_[np.cos(u)*.86,np.sin(u)*1.12][:-1],.03,I['stone'],T=W@T((0,face(0,0)-.02,0))); box(g,(0,face(0,0)-.05,-.06),(.24,.07,.56),0,I['steel'],T=W); box(g,(0,face(0,0)-.06,-.40),(.50,.10,.09),0,I['red'],T=W); box(g,(0,face(0,0)-.06,-.50),(.40,.10,.07),0,I['red'],T=W)
        for x0,z0 in((-.46,.50),(-.16,.52),(.16,.52),(.46,.50),(-.46,.20),(.46,.20),(-.46,-.10),(.46,-.10),(-.46,-.40),(.46,-.40)):
            for x1,z1,x2,z2 in((-.12,.10,.12,.10),(-.12,0,.12,0),(-.10,-.11,.11,-.11),(0,.14,0,-.12),(-.12,.10,-.12,-.10))[:5 if fine else 3]: line(g,np.array([x0+x1,z0+z1]),np.array([x0+x2,z0+z2]),.042,'red',.05)
    return F,N,[pt('gwigamseok',0,-t*.6,h*.62)]
def brick_stack(h=6.1,b=2.3,s0=1.62,s1=1.22):
    """tapering chimney tower of dark brick with roof tiles laid in bands, a pale strip up the middle of each face and a tiered cap"""
    S=H.Scene(); g=S.g('b'); H.ashlar(g,np.eye(4),-b,b,-b,b,-.6,.14,'granite','granite'); H.ashlar(g,np.eye(4),-b/2,b/2,-b/2,b/2,.14,1.02,'greybrick','granite'); box(g,(0,0,1.06),(b+.10,b+.10,.12),0,I['darktile'],.4); z0,z1=1.12,h*.80; m=14
    for i in range(m):
        a,c=z0+(z1-z0)*i/m,z0+(z1-z0)*(i+1)/m; s=s0+(s1-s0)*(i+.5)/m; H.ashlar(g,np.eye(4),-s/2,s/2,-s/2,s/2,a,c-.05,'brownbrick' if i%3 else 'greybrick','darktile'); box(g,(0,0,c-.025),(s+.045,s+.045,.05),0,I['darktile'],.4)
    for k in range(4):
        W=T(rz=k*np.pi/2); g.add(np.array([(-.17,-s0/2-.07,z0),(.17,-s0/2-.07,z0),(.15,-s1/2-.07,z1-.2),(-.15,-s1/2-.07,z1-.2)])@W[:3,:3].T,[[0,1,2,3]],None,I['concrete'],.7)
        for x in(-.62,0,.62): box(g,(x,-b/2-.02,.60),(.46,.05,.60),0,I['darktile'],.3+.2*(x==0),T=W)
    z=z1
    for s,q,mt in((s1+.34,.10,'darktile'),(s1+.10,.16,'greybrick'),(s1+.44,.12,'darktile'),(s1-.10,.20,'greybrick'),(s1+.20,.10,'darktile'),(s1-.34,.22,'greybrick'),(s1-.02,.10,'darktile')): box(g,(0,0,z+q/2),(s,s,q),0,I[mt],.45); z+=q
    lathe(g,[(.36,z),(.50,z+.14),(.46,z+.34),(.28,z+.50),(.30,z+.56),(.12,z+.70),(.02,z+.78)],12,I['clay'],smooth=True); return S,None,[pt('yeontap',0,-s0/2,h*.5)]
def runs(g,P,sec,mats):
    """a cross-section drawn along a line of points. sec: corners (to the left of the way, up), counter-clockwise seen against the way; mats: material of each side, None leaves it out"""
    P=np.asarray(P,float); d=np.diff(P[:,:2],axis=0); L=np.linalg.norm(d,axis=1); d/=L[:,None]; n=np.c_[-d[:,1],d[:,0]]; m=np.r_[n[:1],(n[:-1]+n[1:]),n[-1:]]; m[1:-1]/=np.maximum((m[1:-1]*n[:-1]).sum(1),.6)[:,None]; s=np.r_[0,np.cumsum(L)]; k=len(sec); u=np.r_[0,np.cumsum([np.hypot(sec[(j+1)%k][0]-sec[j][0],sec[(j+1)%k][1]-sec[j][1]) for j in range(k)])]
    at=lambda i,q:(*(P[i,:2]+m[i]*q[0]),P[i,2]+q[1])
    for j,mt in enumerate(mats):
        if mt is None: continue
        a,b=sec[j],sec[(j+1)%k]
        for i in range(len(P)-1): g.add([at(i,b),at(i,a),at(i+1,a),at(i+1,b)],[[0,1,2,3]],[[(s[i],u[j+1]),(s[i],u[j]),(s[i+1],u[j]),(s[i+1],u[j+1])]],I[mt],.5)
def layered_wall(line,h=1.05,t=.46,body='brownbrick',strip='darktile',courses=6):
    """garden wall of mud with a course of roof tiles laid in every few hands, under a tiled coping. line: x, y and the height of the foot"""
    S=H.Scene(); g=S.g('b'); P=np.asarray(line,float); e=t/2; runs(g,P,[(-e,-.3),(-e,h),(e,h),(e,-.3)],[body,None,body,None])
    for i in range(courses): z=h*(i+.55)/courses; q=e+.022; runs(g,P,[(-q,z),(-q,z+.045),(q,z+.045),(q,z)],[strip,strip,strip,None])
    q=e+.20; runs(g,P,[(-q,h-.03),(-q,h+.05),(-.09,h+.30),(.09,h+.30),(q,h+.05),(q,h-.03)],['tile','roofpat',None,'roofpat','tile','pine']); runs(g,P,[(-.11,h+.24),(-.11,h+.42),(.11,h+.42),(.11,h+.24)],['ridgetile']*3+[None])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]
    return S,None,[]
def thatched_walk(line,bay=2.2,roof=4.3,deck=2.7):
    """covered way beside a road: a timber deck between railings under a long barrel of straw on thin steel posts. line: x, y and the height of the ground"""
    S=H.Scene(); m=M(); wd='pine'; e=bay/2; box(m,(0,0,.14),(bay+.16,deck,.12),0,I['timber']); box(m,(0,0,0),(bay+.02,deck-.3,.24),0,I['timber'])
    for s in(-1,1):
        y=s*(deck/2-.08); box(m,(-e,y,.72),(.15,.15,1.16),0,I[wd]); box(m,(-e,y,1.33),(.20,.20,.07),0,I[wd]); box(m,(0,y,1.12),(bay-.08,.10,.09),0,I[wd]); box(m,(0,y,.36),(bay-.08,.07,.08),0,I[wd]); [box(m,(-e+.22+i*(bay-.30)/9,y,.74),(.10,.035,.72),0,I[wd]) for i in range(10)]
        box(m,(-e,y+s*.18,1.35),(.06,.06,2.5),0,I['metal'])
    S.lib['walkbay']=('m',m); P=np.asarray(line,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; n=int(s[-1]//bay); Q=np.array([[np.interp(i*bay,s,P[:,c]) for c in range(3)] for i in range(n+1)]); Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4; X=[]
    for a,b in zip(Q[:-1],Q[1:]): d=b-a; X.append(T((a+b)/2)@T(rz=np.arctan2(d[1],d[0]))@T(ry=-np.arctan2(d[2],np.hypot(d[0],d[1])),s=(np.linalg.norm(d)/bay*1.02,1,1)))
    S.put('walkbay',X); g=S.g('b'); f=lambda k:2.42+.98*(1-abs(k)**2.3); c=lambda k,o:(k*roof/2,f(k)+o); R_=Q[::2] if n%2==0 else np.r_[Q[:-1:2],Q[-1:]]
    for k0,k1,o in((-1.05,-.60,.16),(1.05,.60,.16),(-.64,-.20,.23),(.64,.20,.23),(-.24,.24,.30)):   # five lapped courses of straw, the upper ones over the lower
        u=np.linspace(k0,k1,4); q=[c(v,o) for v in u]; lip=(q[0][0],q[0][1]-(.26 if abs(k0)>1 else .10)); sec=[lip,*q]; sec=sec if k0<k1 else sec[::-1]; w=len(sec); runs(g,R_,sec+[(q[-1][0],q[-1][1]-.05)],['thatch']*(w-1)+[None,None]) if k0<k1 else runs(g,R_,sec+[(lip[0],lip[1]-.02)],['thatch']*(w-1)+[None,None])
    u=np.linspace(1,-1,7); runs(g,R_,[c(v,-.03) for v in u]+[(-roof/2,2.2)],['mud']*6+[None,None])
    for a,b in((Q[0],Q[1]),(Q[-1],Q[-2])): d=(b-a)[:2]; d/=np.linalg.norm(d); v=np.array([c(k,.2) for k in np.linspace(-1,1,9)]+[c(k,-.03) for k in np.linspace(1,-1,9)]); V=np.c_[a[0]-d[1]*v[:,0]-d[0]*.01,a[1]+d[0]*v[:,0]-d[1]*.01,a[2]+v[:,1]]; g.add(V,[[i,17-i,16-i,i+1] for i in range(8)]+[[i+1,16-i,17-i,i] for i in range(8)],None,I['thatch'],.35)
    return S,None,[]
def emblems(w=24.1,d=16.7,z=4.95,uw=20.15,ud=12.75,uz=11.06):
    """what is fixed to the lintels: gilt squares with an old character in the bays above, painted animals on small boards below"""
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(6); G=I['yellow']; spans=lambda v,W:np.cumsum(np.r_[-W/2,v]); up=(2.32,5.,5.5,5.,2.33); lo=(3.89,5.44,5.44,5.44,3.89); sd=(4.17,4.18,4.18,4.17)
    def seal(W,x,k,e=.40):
        box(g,(x,0,0),(2*e+.10,.04,2*e+.10),0,I['greendk'],T=W); [box(g,(x+a*e,-.04,b*e),(.07 if a else 2*e+.07,.05,.07 if b else 2*e+.07),0,G,T=W) for a,b in((1,0),(-1,0),(0,1),(0,-1))]
        for a,b,c,f in(((.2,.8,.8,.8),(.2,.8,.2,.2),(.8,.8,.8,.2),(.2,.2,.8,.2),(.5,.65,.5,.35),(.35,.5,.65,.5)),((.2,.75,.8,.75),(.2,.75,.2,.3),(.2,.3,.8,.3)),((.2,.8,.8,.8),(.2,.8,.2,.2),(.8,.8,.8,.2),(.35,.6,.65,.6),(.35,.4,.65,.4)),((.25,.8,.75,.8),(.5,.8,.5,.2),(.2,.5,.8,.5),(.25,.2,.75,.2)),((.2,.7,.8,.7),(.3,.7,.3,.25),(.7,.7,.7,.25),(.2,.45,.8,.45)))[k%5]: p,r=np.array([a-.5,b-.5])*2*e*.86,np.array([c-.5,f-.5])*2*e*.86; l=np.linalg.norm(r-p); an=(r-p)/l; box(g,(0,0,0),(l+.05,.04,.06),0,G,T=W@frame((x+(p+r)[0]/2,-.04,(p+r)[1]/2),(an[0],0,an[1]),(0,1,0),(-an[1],0,an[0])))
        for s in(-1,1): [box(g,(x+s*(e+.20+.10*i),-.02,0),(.05,.04,.62-.20*i),0,G,T=W) for i in range(2)]
    def beast(W,x,k):
        c,b=(('white','greydk'),('brownbrick','white'),('orangered','goldleaf'),('steel','white'),('goldleaf','reddk'))[k%5]; b=b if b in I else 'dark'; box(g,(x,0,0),(1.02,.06,.68),0,G,T=W); box(g,(x,-.03,0),(.92,.05,.58),0,I['navy' if k%2 else 'reddk'],T=W)
        for u,v,rx,rz in((0,-.03,.30,.13),(-.26,.09,.13,.11),(.27,.06,.10,.05),(-.12,-.18,.05,.10),(.14,-.18,.05,.10),(-.32,.19,.04,.05),(-.20,.20,.04,.05)): t=np.linspace(0,2*np.pi,9)[:-1]; extrude(g,np.c_[x+u+np.cos(t)*rx,v+np.sin(t)*rz],.03,I[c],T=W@T((0,-.07,0)))
    mid=lambda v,W:(lambda s:(s[:-1]+s[1:])/2)(spans(v,W)); [seal(T((0,-ud/2-.34,uz)),x,i) for i,x in enumerate(mid(up,uw))]; [beast(T((0,-d/2-.34,z)),x,i) for i,x in enumerate(mid(lo,w))]
    for s in(-1,1): W=T((s*(w/2+.34),0,z),rz=s*np.pi/2); [beast(W,x,i+2) for i,x in enumerate(mid(sd,d))]
    return S,None,[]
def rib(m,Q,t,d,mt,x=0.,shut=False):
    """square steel tube of side t and depth d along the points Q (across, up) of a cross-section"""
    for p,q in zip(Q,Q[1:]+Q[:1] if shut else Q[1:]): l=np.hypot(q[0]-p[0],q[1]-p[1]); v=(np.array(q)-p)/l; box(m,(0,0,0),(d,l+t*.6,t),0,I[mt],T=frame((x,(p[0]+q[0])/2,(p[1]+q[1])/2),(1,0,0),(0,v[0],v[1]),(0,-v[1],v[0])))
def framed_span(a,b,w=1.8,sag=6.,n=70,color='red',floor='sheetroof'):
    """hanging footbridge without pylons, run through a row of closed steel frames, pointed and flat ones in turn; the cables pass at the corners of the frames"""
    S=H.Scene(); g=S.g('b'); a,b=np.asarray(a,float),np.asarray(b,float); u=np.linspace(0,1,n+1); P=a+(b-a)*u[:,None]; P[:,2]-=sag*4*u*(1-u); L=np.linalg.norm(P[1]-P[0]); X=L+.03; both=lambda Q:[*Q,*[(-y,z) for y,z in Q[::-1]]]
    for nm,ring_ in(('spana',[(.95,-.34),(1.40,-.06),(1.62,.42),(1.62,1.78),(1.22,2.28),(.26,2.76)]),('spanb',[(1.0,-.34),(1.30,.70),(1.42,1.62),(1.14,2.20),(.74,2.46)])):
        m=M(); rib(m,both(ring_),.17,.22,color,shut=True)
        for s in(-1,1):
            if nm=='spana': rib(m,[(s*1.04,-.2),(s*1.04,2.34)],.11,.12,color); rib(m,[(s*1.04,1.22),(s*1.62,1.22)],.09,.10,color)
            else: rib(m,[(s*1.02,.0),(s*1.38,1.25)],.09,.10,color)
            box(m,(L/2,s*.56,2.56),(X,.12,.12),0,I[color]); box(m,(L/2,s*(w/4+.115),-.02),(X,w/2-.23,.06),0,I[floor],.5)
            [box(m,(x,s*w/2,.56),(.045,.045,1.16),0,I['metal']) for x in(L*.25,L*.5,L*.75)]; [box(m,(L/2,s*w/2,z),(X,q,q),0,I['metal']) for z,q in((1.14,.06),(.92,.016),(.70,.016),(.48,.016),(.26,.016),(.06,.04))]
            [box(m,(L/2,s*y,z),(X,.06,.06),0,I['metal']) for y,z in((1.40,-.22),(1.66,1.70),(1.20,2.36),(1.02,-.44))]
        box(m,(L/2,0,-.02),(X,.46,.05),0,I['stepgrate']); S.lib[nm]=('m',m)
    at=lambda p,q:(lambda d:T(p)@T(rz=np.arctan2(d[1],d[0]))@T(ry=-np.arctan2(d[2],np.hypot(d[0],d[1])),s=(np.linalg.norm(d)/L,1,1)))(q-p); X_=[at(p,q) for p,q in zip(P[:-1],P[1:])]; S.put('spana',X_[::2]); S.put('spanb',X_[1::2])
    for e,f in((P[0],P[1]),(P[-1],P[-2])):
        d=(e-f)*[1,1,0]; d/=np.linalg.norm(d); W=frame(e,d,(-d[1],d[0],0),(0,0,1)); box(g,(2.6,0,-2.2),(5.4,4.6,4.3),0,I['concrete'],T=W); box(g,(2.6,0,-.02),(5.6,4.8,.10),0,I['granite'],T=W)
        for s in(-1,1): [box(g,(x,s*2.1,.62),(.07,.07,1.2),0,I['metal'],T=W) for x in(.3,1.8,3.3,4.9)]; [box(g,(2.6,s*2.1,z),(4.7,.05,.05),0,I['metal'],T=W) for z in(1.2,.8,.4)]
    return S,None,[]
MUREUNG=(((.18,.94,.82,.94),(.18,.62,.82,.62),(.18,.94,.18,.62),(.82,.94,.82,.62),(.04,.44,.96,.44),(.5,.44,.5,.06)),((.18,.98,.82,.98),(.82,.98,.82,.84),(.18,.84,.82,.84),(.18,.84,.18,.68),(.18,.68,.86,.68),(.04,.52,.96,.52),(.28,.36,.72,.36),(.28,.06,.72,.06),(.28,.36,.28,.06),(.72,.36,.72,.06)),((.16,.92,.80,.92),(.80,.92,.74,.52),(.36,.48,.36,.20),(.62,.48,.62,.20),(.04,.20,.96,.20)))
def span_gate(w=2.9):
    """gate at the head of the hanging bridge: red posts on granite blocks, three painted beams one above the other, upright boards of five colours round the name, and tile-capped pillars at both sides"""
    S=H.Scene(); g=S.g('b'); q=np.random.default_rng(3); X=w/2+.42
    for s in(-1,1): box(g,(s*X,0,.75),(1.0,1.0,1.7),0,I['granite']); box(g,(s*X,0,1.66),(.90,.90,.16),0,I['granite'],.7); box(g,(s*X,0,3.5),(.72,.72,3.6),0,I['orangered'])
    box(g,(0,0,5.72),(w+1.95,.60,.86),0,I['red']); g.merge(three_commas(.17)[0].m['b'],T((0,-.36,5.74)))
    for s in(-1,1):
        for x,z,r in((.75,5.86,.17),(1.15,5.62,.17),(1.60,5.86,.17),(.95,5.52,.10)): t=np.linspace(.3,5.4,8); [box(g,(s*(x+np.cos(k)*r),-.31,z+np.sin(k)*r),(.11,.04,.06),0,I['cap'],T=None) if False else box(g,(s*(x+np.cos(k)*r),-.31,z+np.sin(k)*r),(.09,.04,.09),0,I['cap']) for k in t]
    for W_,z,h in((w+3.0,6.52,.62),(w+1.2,7.28,.44),(w-.1,7.90,.36)):   # painted beams: a green field between bands of colour
        box(g,(0,0,z),(W_,.62,h),0,I['green']); box(g,(0,0,z+h/2+.02),(W_+.06,.68,.05),0,I['greendk']); x=W_/2
        for k,(c,b) in enumerate((('cap',.10),('orange',.16),('goldleaf',.05),('blue',.12),('edgewhite',.04),('cap',.12),('orange',.10),('edgewhite',.04),('blue',.10))): [box(g,(s*(x-b/2),0,z),(b,.64,h+.01),0,I[c]) for s in(-1,1)]; x-=b
        if W_>w+2: [box(g,(s*.42,-.32,z),(.36,.03,.36),np.pi/4*0,I[c]) for s,c in((-1,'yellow'),(1,'blue'))]; box(g,(0,-.32,z),(.30,.03,.30),0,I['edgewhite'])
    for z in(6.96,7.61): [box(g,(s*(w*.27 if z<7 else 0),0,z),(.42,.44,.32),0,I['red']) for s in((-1,1) if z<7 else (0,))]
    for s in(-1,1):
        for x,c,z0,z1,y in((w/2-.12,'blue',2.05,5.25,0),(w/2-.42,'white',2.35,4.95,-.04),(w/2-.72,'dark',2.65,4.35,-.02)): box(g,(s*x,y,(z0+z1)/2),(.30,.34,z1-z0),0,I[c])
    box(g,(0,-.02,3.5),(w-1.75,.30,1.35),0,I['yellow']); box(g,(0,-.26,3.42),(2.0,.12,.72),0,I['bark']); box(g,(0,-.30,3.42),(1.88,.10,.60),0,I['wedge'])
    for k,G in enumerate(MUREUNG):
        for a,b,c,d in G: p,r=np.array([a-.5,b-.5])*[.44,.42],np.array([c-.5,d-.5])*[.44,.42]; l=np.linalg.norm(r-p); v=(r-p)/l; box(g,(0,0,0),(l+.05,.03,.055),0,I['blackmetal'],T=frame(((k-1)*.58+(p+r)[0]/2,-.362,3.42+(p+r)[1]/2),(v[0],0,v[1]),(0,1,0),(-v[1],0,v[0])))
    for s in(-1,1):
        for i,(h,c) in enumerate(((3.05,'navy'),(2.65,'red'),(2.95,'navy'),(2.5,'red'))):
            x=s*(X+1.12+i*1.36); box(g,(x,0,.12),(1.22,.92,.5),0,I['white']); box(g,(x,0,h/2+.2),(1.04,.74,h),0,I[c]); box(g,(x,0,h+.22),(1.16,.86,.24),0,I['white']); roof(g,x,1.34,.72,h+.36,.42)
            for u in range(7):
                for v in range(4): box(g,(x-.44+u*.147,-.375,.46+v*.147),(.125,.03,.125),0,I[('yellow','orange','cap','blue','edgewhite','redroof')[q.integers(6)]],q.random())
    return S,None,[pt('hyeonpan',0,-.4,3.42)]
def rubble_faces(rows,lean=.10,course=.40,ln=(.42,1.05),seed=4):
    """retaining walls of roughly squared grey stone in courses. rows: line of the top edge with its height, height of the foot; the wall faces the right side of the way"""
    import rampart as R_; S=H.Scene(); g=S.g('b'); q=np.random.default_rng(seed); tone=R_.old(.04,.34,.22)
    for k,(line,z1,z0) in enumerate(rows):
        P=np.asarray(line,float)
        for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
            L=np.linalg.norm(b-a); t=(b-a)/L; o=np.array([t[1],-t[0]]); Z=R_.beds(z0-.2,z1-.10,course,q,.22); at=lambda s,z,d:(*(a+t*s+o*((z1-z)*lean+.06+d)),z); R_.lay(g,at,Z,lambda z:[(0.,L)],tone,ln,.014,seed+k*7+i,.05,'clay',split=.12)
    return S,None,[]
def vent_gable(l=3.4,w=2.2,h=1.5):
    """small raised roof over the smoke hole of a kitchen, sitting across the back slope of a roof"""
    S=H.Scene(); g=S.g('b'); [box(g,(s*(l/2-.35),y,h*.30),(.16,.16,h*.9),0,I['pine'],.5) for s in(-1,1) for y in(-w*.28,w*.28)]; box(g,(0,0,h*.18),(l-.7,w*.52,h*.44),0,I['dark'])
    for s in(-1,1):
        o=np.linspace(0,1,6); P=np.stack([np.stack([np.full(6,x),s*o*w*.62,h+.38-.72*o+.18*o*o],-1) for x in(-l/2,l/2)],0); U=np.stack([np.stack([np.full(6,x),o*w*.66],-1) for x in(-l/2,l/2)],0); grid(g,P,I['roofpat'],uv=U,smooth=False,flip=s>0); grid(g,P-[0,0,.10],I['pine'],smooth=False,flip=s<0)
    box(g,(0,0,h+.48),(l+.1,.24,.26),0,I['ridgetile'],.4); return S,None,[]
def expo_hall(k=6.9):
    """exhibition hall on a slope. Towards the lawn (front): wide steps, a painted hall of two storeys on the left, a glass link, and a wing under a broad metal roof with ochre panels
    like the spines of books between white columns and a green louvred box over a stone ground floor. Towards the road behind, k metres higher: dark stone walls and a paved terrace."""
    import landmarks as L; from rampart import merge
    F,N=H.Scene(),H.Scene(); W=T((-20.5,20.0,6.35)); P=merge(F,N,L.hall(dict(w=28.,d=15.,nx=7,ny=3,roof='pal',steps=1,between=True,base=0.,podium=False,col=4.0,over=2.3,orn=5,ridge='plaster',front='O'*7,back='O'*7,side='OOO')),W); P=[p for p in P if p[0] in('yongmaru','chimi','dancheong')]; rect=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); bx=lambda x0,x1,y0,y1,z0,z1,m,r=.5:box(g,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),0,I[m],r)
        for i in range(9): L.prism(g,rect(-39,33+0*i,.45*i,14),-2.5 if i==0 else .17*i-.02,.17*(i+1),'granite','granite')
        L.prism(g,rect(33,34.2,-.1,12.4),-2.5,2.1,'ashlar','granite'); L.prism(g,rect(-39.6,46.6,12.4,40),-3.,1.55,'ashlar','granite')
        # lower storey of the painted hall
        for x0,x1,y,sg in((-34.5,-6.5,12.5,-1),(-34.5,-6.5,27.5,1)): pass
        for (ox,oy),ang,l,n in(((-20.5,12.5),0,28.,7),((-20.5,27.5),np.pi,28.,7),((-6.5,20.),np.pi/2,15.,3),((-34.5,20.),-np.pi/2,15.,3)):
            U=T((ox,oy,0),rz=ang); b=l/n
            for z0,z1 in((1.55,5.75),(6.35,10.25)):
                h=z1-z0; box(g,(0,.10,(z0+z1)/2),(l,.16,h),0,I['stucco'],.45,T=U)
                for z,q in((z0+.12,.26),(z0+h*.62,.20),(z1-.16,.34)): box(g,(0,0,z),(l,.28,q),0,I['red'],T=U)
                for i in range(n):
                    x=-l/2+(i+.5)*b
                    if n>3:
                        box(g,(x,-.02,z0+h*.33),(b*.46,.16,h*.50),0,I['greendk'],T=U); [box(g,(x+e*b*.23,-.06,z0+h*.33),(.12,.16,h*.54),0,I['red'],T=U) for e in(-1,0,1)]
                        if fine and z0>6: box(g,(x,-.02,z0+h*.79),(b*.46,.16,h*.18),0,I['greendk'],T=U)
                    else: box(g,(x,-.02,z0+h*.33),(.16,.20,h*.6),0,I['red'],T=U)
            for i in range(n+1): lathe(g,[(.24,1.55),(.24,5.9)],8,I['red'],c=(*(U@[-l/2+i*b,0,0,1])[:2],0)); lathe(g,[(.36,1.5),(.34,1.72),(.27,1.78)],8,I['granite'],c=(*(U@[-l/2+i*b,0,0,1])[:2],0))
            box(g,(0,-.62,6.12),(l+2.5,1.25,.26),0,I['reddk'],T=U); box(g,(0,-1.22,6.2),(l+2.6,.08,.42),0,I['red'],T=U); box(g,(0,-1.16,7.12),(l+2.4,.09,.09),0,I['reddk'],T=U)
            m=int(l/ (.42 if fine else 1.4)); [box(g,(-l/2-1.1+(l+2.2)*(i+.5)/m,-1.16,6.75),(.07,.07,.72),0,I['reddk'],T=U) for i in range(m)]
        # glass link with a flat canopy in front
        L.prism(g,rect(-5.6,4.2,15,30),1.5,9.4,'glass','slateblue'); [bx(x-.05,x+.05,14.9,15.0,1.55,9.4,'cap') for x in np.arange(-5.4,4.3,1.08)]; [bx(-5.6,4.2,14.86,15.,z-.07,z+.07,'cap') for z in(5.2,9.3)]
        bx(-6.2,4.0,9.6,15,4.55,5.25,'housepaint',.47); bx(-6.1,-5.7,9.9,15,1.5,4.6,'concrete'); lathe(g,[(.3,1.5),(.3,4.6)],10,I['white'],c=(3.2,10.2,0)); bx(-4.6,2.4,14.7,14.85,1.6,4.4,'pane')
        # the wing: roof, columns, ochre panels, stone ground floor and louvred box
        zr=11.6; L.prism(g,rect(4.2,45.6,16.2,38.6),-3.,zr,'ashlar','slateblue')
        q0,q1=np.array(rect(1.8,47.6,9.4,41.2)),np.array(rect(17.,34.5,20.5,33.5)); C=np.r_[np.c_[q0,np.full(4,zr+.75)],np.c_[q1,np.full(4,zr+.75)]]; g.add(C,[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)],None,I['slateblue'],.55); L.prism(g,q0,zr-.05,zr+.72,'slateblue','slateblue'); g.add(np.c_[q0,np.full(4,zr-.06)],[[3,2,1,0]],None,I['sheetgrey'],.5)
        for a,b in zip(range(4),(1,2,3,0)): p,r=q1[a],q1[b]; e=(r-p)/np.linalg.norm(r-p); c=(p+r)/2; box(g,(0,0,0),(np.linalg.norm(r-p)+.3,.3,.5),0,I['slateblue'],T=frame((*c,zr+.95),(*e,0),(-e[1],e[0],0),(0,0,1)))
        g.add(np.c_[q1,np.full(4,zr+.74)],[[0,1,2,3]],None,I['housepaint'],.47)
        for x0 in(18.2,26.4):   # solar panels, tilted to the south
            U=T((x0+3.4,27.,zr+1.7))@T(ry=-.22); box(g,(0,0,0),(6.8,11.4,.10),0,I['navy'],.35,T=U); [box(g,(0,-5.7+1.9*i,.06),(6.8,.07,.04),0,I['steel'],T=U) for i in range(7)]; [box(g,(-3.4+1.7*i,0,.06),(.05,11.4,.04),0,I['steel'],T=U) for i in range(5)]; [bx(x0+3.4+sx*3-.06,x0+3.4+sx*3+.06,27+sy*5-.06,27+sy*5+.06,zr+.7,zr+1.7+.22*sx*3,'steel') for sx in(-1,1) for sy in(-1,1)]
        for x in(5.2,11.8,18.4,25.4,33.2,40.6): lathe(g,[(.46,1.5),(.46,zr)],14,I['white'],c=(x,11.2,0))
        L.prism(g,rect(4.2,24.,15.4,16.4),1.5,zr,'glass','dark'); [bx(x-.05,x+.05,15.25,15.4,1.5,zr,'cap') for x in np.arange(4.4,24.2,1.1)]
        for x,w,y in((8.1,3.3,13.6),(12.6,2.2,14.6),(15.5,3.3,13.6),(19.4,2.0,14.6),(22.4,3.5,13.6)): bx(x-w/2,x+w/2,y,y+.5,1.55,zr-.8,'yellow',.02); bx(x+w/2-.02,x+w/2+.16,y+.05,y+.5,1.55,zr-.8,'orange')
        L.prism(g,rect(25.4,45.6,13.4,16.4),1.5,6.6,'ashlar','ashlar'); [bx(x-.55,x+.55,13.3,13.45,1.7,5.6,'pane') for x in(30.2,34.4,42.6)]
        L.prism(g,rect(25.,47.2,10.2,18.),6.3,10.6,'paint','slateblue'); n=74 if fine else 30; [bx(x-.055,x+.055,10.08,10.2,6.35,10.55,'cap',.8) for x in np.linspace(25.1,47.1,n)]; [bx(24.9,47.3,10.0,10.22,z-.07,z+.07,'metal') for z in(6.36,9.1,10.56)]
        for x0,x1 in((33.6,36.2),(39.,41.),(42.,44.4)): bx(x0,x1,9.98,10.2,7.1,9.0,'glass')
        bx(29,45.6,16.1,16.2,10.6,zr,'dark')
        # walls towards the road, terrace of red brick paving, low flat roof and stair tower
        L.prism(g,rect(4.2,45.6,38.5,40.),-3.,k+4.4,'slate','slateblue'); [bx(x,x+3.2,39.98,40.06,k+3.2,k+3.9,'glass') for x in(17.,23.,29.,35.,41.)]
        L.prism(g,rect(-15.5,4.4,38.8,40.),-3.,k+3.7,'slate','metal'); L.prism(g,rect(-46.5,-27.,38.8,40.),-3.,k+3.7,'slate','metal'); [bx(a,b,38.5,40.3,k+3.7,k+3.95,'slateblue') for a,b in((-15.5,4.4),(-46.8,-27.))]
        L.prism(g,rect(-46.5,8.,27.8,39.),-3.,k-.05,'slate','redpaver'); [bx(s*.9-21.2-.45,s*.9-21.2+.45,30.8+abs(s)*.0,35.4,k-.06,k-.02,'brickred',.3) for s in(-2,0,2)]; bx(-24.4,-18.,32.6,33.6,k-.06,k-.015,'brickred',.3)
        L.prism(g,rect(-15.7,-14.9,28.,40.),k-.5,k+3.7,'slate','metal'); L.prism(g,rect(-4.,4.4,17.,37.),1.5,k+3.0,'slate','mud'); [bx(a,b,c,d,k+3.0,k+3.5,'white') for a,b,c,d in((-4.,4.4,36.7,37.),(-4.,4.4,17.,17.3),(-4.,-3.7,17.,37.))]
        L.prism(g,rect(-6.4,-3.4,22.,27.),1.5,k+7.4,'slate','slate'); bx(-6.7,-3.1,21.7,27.3,k+7.4,k+7.65,'slateblue'); [bx(-6.42,-6.34,22.4+i*1.1,23.1+i*1.1,k+4.4,k+6.8,'glass') for i in range(4)]
        L.prism(g,rect(-46.5,-37.4,13.,34.),-3.,k+4.0,'slate','slateblue'); bx(-47.2,-36.8,12.4,34.6,k+4.0,k+4.45,'slateblue')
        for x in(-24.6,-17.8):
            for y in(30.5,33.5,36.5,39.4): bx(x-.09,x+.09,y-.09,y+.09,k-.05,k+1.15,'blackmetal'); bx(x-.16,x+.16,y-.16,y+.16,k+1.15,k+1.45,'edgewhite')
        if fine:
            for i in range(24):   # flower boxes at the head of the steps
                x=-3+i*1.42; bx(x-.55,x+.55,4.6,5.2,1.55,2.0,'greendk'); [S.put('tuft',[T((x+e,4.9,2.02),rz=i*1.7+e,s=.9+.2*((i*7)%5)/5)]) for e in(-.28,.28)]
        m=M(); [m.add([(-.32*np.cos(a),-.32*np.sin(a),0),(.32*np.cos(a),.32*np.sin(a),0),(.42*np.cos(a),.42*np.sin(a),.62),(-.42*np.cos(a),-.42*np.sin(a),.62)],[[0,1,2,3],[3,2,1,0]],[[(0,0),(1,0),(1,1),(0,1)],[(0,1),(1,1),(1,0),(0,0)]],I['leaf2'],.5) for a in(0,1.05,2.1)]; S.lib['tuft']=('m',m)
    return F,N,P
def white_house(w=34.,d=10.,h=6.6,rise=2.9,aisle=0.,rows=2,sign=True):
    """plain white rendered house under a tiled gable roof, ridge along x, with an optional lower part along the front"""
    import landmarks as L; S=H.Scene(); g=S.g('b'); y0=-d/2+aisle; dm=d-aisle; cy=(y0+d/2)/2
    L.prism(g,[(-w/2,y0),(w/2,y0),(w/2,d/2),(-w/2,d/2)],-3.,h,'limewash','limewash'); L.pitched(g,w+.5,dm,h,rise,'tile',.75,T((0,cy,0)),wall='limewash')
    if aisle:
        L.prism(g,[(-w/2,-d/2),(w*.32,-d/2),(w*.32,y0),(-w/2,y0)],-3.,h*.55,'limewash','limewash'); o=np.array([(-w/2-.4,-d/2-.7,h*.55-.25),(w*.32+.4,-d/2-.7,h*.55-.25),(w*.32+.4,y0+.05,h*.55+1.3),(-w/2-.4,y0+.05,h*.55+1.3)]); l=w*.82+.8; sl=aisle+.75; g.add(o,[[0,1,2,3]],[[(0,0),(0,l/.36),(sl/.345,l/.36),(sl/.345,0)]],I['roofpat'],.5); g.add(o-[0,0,.16],[[3,2,1,0]],None,I['concrete'],.5); box(g,(-w*.09,-d/2-.7,h*.55-.33),(l,.08,.2),0,I['concrete'])
    for sg,y in((-1,-d/2),(1,d/2)):
        for r in range(1 if aisle and sg<0 else rows):
            for x in np.arange(-w/2+2.,w/2-1.2,3.1): 
                if aisle and sg<0 and x>w*.32-1: continue
                z=(h/rows)*(r+.55); box(g,(x,y+sg*.02,z),(1.5,.10,1.35),0,I['pane']); [box(g,(x,y+sg*.05,z+e*.70),(1.66,.14,.08),0,I['steel']) for e in(-1,1)]; [box(g,(x+e*.78,y+sg*.05,z),(.07,.14,1.4),0,I['steel']) for e in(-1,0,1)]
    if aisle:
        for x in np.arange(-w/2+2.,w/2-1.2,3.1): box(g,(x,y0-.02,h*.86),(1.3,.10,.8),0,I['pane'])
    for sg in(-1,1):
        W=frame((sg*w/2,cy,0),(0,sg,0),(-sg,0,0),(0,0,1)); box(g,(0,-.03,1.35),(2.6,.12,2.5),0,I['pane'],T=W); [box(g,(e*1.3,-.07,1.4),(.09,.16,2.7),0,I['steel'],T=W) for e in(-1,0,1)]; t=np.arange(20)/20*2*np.pi; extrude(g,np.c_[np.cos(t)*.62,h*.74+np.sin(t)*.62],.10,I['dark'],T=W@T((0,-.03,0)))
        for z in(h+.02,): box(g,(0,-.02,z),(dm+.1,.10,.16),0,I['concrete'],T=W)
    return S,None,[]
def flat_museum(ring,h=8.4,over=1.3):
    """plain modern exhibition building over its outline: stone plinth, pale walls with tall narrow windows, a broad flat roof"""
    import landmarks as L; from shapely.geometry import Polygon
    S=H.Scene(); g=S.g('b'); q=np.asarray(ring,float); q=q if L.area(q)>0 else q[::-1]; L.prism(g,q,-7.,1.0,'ashlar','ashlar'); L.prism(g,q,1.0,h,'limewash','limewash'); o=np.array(Polygon(q).buffer(over,join_style=2).exterior.coords[:-1]); o=o if L.area(o)>0 else o[::-1]; L.prism(g,o,h,h+.75,'slateblue','sheetgrey'); g.add(np.c_[o,np.full(len(o),h)],[list(range(len(o)))[::-1]],None,I['sheetgrey'],.5)
    for a,b in zip(q,np.roll(q,-1,0)):
        l=np.linalg.norm(b-a); e=(b-a)/l; W=frame((*a,0),(*e,0),(-e[1],e[0],0),(0,0,1)); n=int(l//4.6)
        for i in range(n):
            x=(i+.5)*l/n
            if n>8 and n//2-1<=i<=n//2+1: box(g,(x,-.03,3.0),(l/n-.2,.16,4.0),0,I['pane'],T=W); [box(g,(x+u*(l/n-.2)/2,-.10,3.0),(.10,.16,4.1),0,I['steel'],T=W) for u in(-1,0,1)]; box(g,(x,-1.2,5.2),(l/n+.02,2.6,.35),0,I['slateblue'],T=W); continue
            box(g,(x,-.03,h*.56),(1.15,.12,h*.62),0,I['pane'],T=W); [box(g,(x+u*.62,-.08,h*.56),(.12,.20,h*.66),0,I['sheetgrey'],T=W) for u in(-1,1)]
            box(g,(x-l/n/2,-.10,h/2+.4),(.34,.24,h-.8),0,I['sheetgrey'],T=W)
    return S,None,[]
def star_plaza(r=11.5):
    """round floor of pale stone with a five-pointed figure whose fields carry the colours of the five elements, a dark disc in the middle and a half ring of posts under a yellow beam behind"""
    import landmarks as L; S,_,_=L.MAKE['roundel']([[0,r*.60,'concrete'],[r*.60,r*.64,'darktile'],[r*.64,r*.97,'greypaver'],[r*.97,r,'granite']],n=60); g=S.g('b'); p=lambda q,k:(q*np.cos(k),q*np.sin(k)); A=np.pi/2+np.arange(5)*2*np.pi/5; z=.115
    for a,c in zip(A,('sheetroof','orangered','yellow','edgewhite','dark')):
        V=[(*p(r*.30,a-.30),z),(*p(r*.62,a-.42),z),(*p(r*.93,a),z),(*p(r*.62,a+.42),z),(*p(r*.30,a+.30),z)]; g.add(V,[[0,1,2,3,4]],None,I[c],.36); lp=[V[i] for i in(0,1,2,3,4,0)]
        for u,v in zip(lp[:-1],lp[1:]): u,v=np.array(u),np.array(v); l=np.linalg.norm(v-u); e=(v-u)/l; box(g,(0,0,0),(l,.10,.05),0,I['granite'],T=frame((u+v)/2,e,(-e[1],e[0],0),(0,0,1)))
    t=np.arange(33)/32*2*np.pi; V=[(0,0,z+.01)]+[(*p(r*.25,k),z+.01) for k in t[:-1]]; g.add(V,[[0,i,i%32+1] for i in range(1,33)],None,I['greydk' if 'greydk' in I else 'darktile'],.5)
    for i in range(5): a,b=np.array(p(r*.24,A[i])),np.array(p(r*.24,A[(i+2)%5])); l=np.linalg.norm(b-a); e=(b-a)/l; box(g,(0,0,0),(l,.09,.04),0,I['edgewhite'],T=frame((*(a+b)/2,z+.02),(*e,0),(-e[1],e[0],0),(0,0,1)))
    K=np.linspace(-.18,np.pi+.18,11); R_=r+1.3
    for k in K: box(g,(R_*np.cos(k),R_*np.sin(k),1.5),(.42,.42,3.4),0,I['brickred']); box(g,(R_*np.cos(k),R_*np.sin(k),3.25),(.55,.55,.14),0,I['granite'])
    t=np.linspace(K[0]-.06,K[-1]+.06,41); [sweep(g,np.array([(-.16,-.16),(.16,-.16),(.16,.16),(-.16,.16)]),[(q*np.cos(k),q*np.sin(k),3.5) for k in t],I['yellow'],rnd=.5) for q in(R_-.45,R_+.45)]
    for k in np.linspace(K[0],K[-1],60): box(g,(0,0,0),(1.7,.10,.12),0,I['yellow'],.4,T=T((R_*np.cos(k),R_*np.sin(k),3.72),rz=k))
    return S,None,[]
def round_pool(r=13.6,stones=0,core='sheetroof'):
    """shallow round basin with a painted floor and a stone rim; with stones, a paved ring round it carries that many plain upright stones"""
    import landmarks as L; t=np.arange(49)/48*2*np.pi; ring=lambda q,z:[(q*np.cos(k),q*np.sin(k),z) for k in t[:-1]]
    S,_,_=L.MAKE['roundel']([[r,r+.8,'granite'],*([[r+.8,r+4.6,'greypaver'],[r+4.6,r+7.4,'redpaver']] if stones else [])],n=48,z=.16); g=S.g('b'); g.add([(0,0,-.02),*ring(r,-.02)],[[0,i,i%48+1] for i in range(1,49)],None,I[core],.745); g.add([*ring(r,-.3),*ring(r,.16)],[[i,48+i,48+(i+1)%48,(i+1)%48] for i in range(48)],None,I['granite'],.5)
    for i in range(stones): k=i/stones*2*np.pi; x,y=(r+2.7)*np.cos(k),(r+2.7)*np.sin(k); box(g,(x,y,.32),(.9,.9,.4),0,I['granite'],T=None); g.merge(lump(.42,20+i,(1,.8,1.5),(8,6)),T((x,y,1.0),rz=k)) if False else lathe(g,[(.36,.5),(.40,.9),(.30,1.35),(.24,1.6),(.12,1.78)],7,I['basalt'],c=(x,y,0),rot=k,rnd=.4+.03*i)
    return S,None,[]
def slat_walk(line,w=6.4,h=4.3,bay=2.6):
    """long barrel-shaped arbour: steel hoops carrying thin red-brown slats. line: x, y and ground height"""
    S=H.Scene(); g=S.g('b'); P=np.asarray(line,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; n=int(s[-1]//bay); Q=np.array([[np.interp(i*s[-1]/n,s,P[:,c]) for c in range(3)] for i in range(n+1)]); d=np.gradient(Q[:,:2],axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; o=np.c_[-d[:,1],d[:,0]]
    a=np.linspace(-.12,np.pi+.12,15); arc=np.c_[np.cos(a)*w/2,1.7+np.sin(a)*(h-1.7)]; at=lambda i,c:(*(Q[i,:2]+o[i]*c[0]),Q[i,2]+c[1])
    for i in range(n+1):
        [sweep(g,np.array([(-.07,-.07),(.07,-.07),(.07,.07),(-.07,.07)]),[at(i,c) for c in arc],I['metal'],rnd=.5)]; [lathe(g,[(.09,-.4),(.09,1.75)],6,I['metal'],c=at(i,(e*w/2,0))) for e in(-1,1)]
    f=np.linspace(.05,np.pi-.05,40)
    for j,k in enumerate(f):
        c=(np.cos(k)*(w/2+.10),1.7+np.sin(k)*(h-1.6)); sec=np.array([(-.11,-.02),(.11,-.02),(.11,.02),(-.11,.02)]); r=np.array([[np.sin(k),-np.cos(k)],[np.cos(k),np.sin(k)]])
        for i in range(0,n,4): q=[at(e,c) for e in range(i,min(i+4,n)+1)]; sweep(g,sec,q,I['roofbrown' if (j*5+i)%4==0 else 'maroon' if (j+i)%3 else 'brickred'],rnd=((j*7+i*3)%10)/10)
    return S,None,[]
def lift_bridge(a,b,h=14.,w=2.6):
    """glass lift tower at the foot of a slope and the footbridge from its upper stop to the slope, carried by a white arch. a: slope end, b: tower, both x, y, z of the deck; h: tower height above its foot"""
    S=H.Scene(); g=S.g('b'); a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d[:2]); e=d[:2]/L; W=frame(a,(*e,0),(-e[1],e[0],0),(0,0,1)); r=d[2]; f=lambda x:x/L*r
    box(g,(L/2,0,-.12),(L,w,.18),0,I['maroon'],T=W); [box(g,(L/2,s*w/2,-.22),(L,.24,.46),0,I['white'],T=W) for s in(-1,1)]; [box(g,(x,s*(w/2+.02),.58),(.06,.06,1.2),0,I['white'],T=W) for s in(-1,1) for x in np.arange(.3,L,1.3)]; [box(g,(L/2,s*(w/2+.02),z),(L,.05,.05),0,I['white'],T=W) for s in(-1,1) for z in(1.16,.85,.55,.25)]
    t=np.linspace(0,1,17)
    for s in(-1,1):
        c=[(W@[-1.+t_*(L+1.2),s*(w/2+.55-.35*np.sin(np.pi*t_)),-2.6+np.sin(np.pi*t_)**.85*7.4,1])[:3] for t_ in t]; k=np.arange(8)/8*2*np.pi; sweep(g,np.c_[np.cos(k)*.27,np.sin(k)*.27],c,I['white'],smooth=True,rnd=.5)
        for t_ in t[3:14:2]: x=-1.+t_*(L+1.2); z=-2.6+np.sin(np.pi*t_)**.85*7.4; box(g,(x,s*(w/2+.2),z/2),(.05,.05,z),0,I['steel'],T=W)
    [box(g,(-1.+t_*(L+1.2),0,-2.6+np.sin(np.pi*t_)**.85*7.4),(.16,w+.5,.16),0,I['white'],T=W) for t_ in(.34,.5,.66)]
    zf=b[2]-9.; c=(b[0]+e[0]*2.4,b[1]+e[1]*2.4); U=frame((*c,zf),(*e,0),(-e[1],e[0],0),(0,0,1)); m=4.4
    box(g,(0,0,0),(m+1.6,m+1.6,.6),0,I['granite'],T=U); [box(g,(sx*m/2,sy*m/2,h/2),(.24,.24,h),0,I['green'],.7,T=U) for sx in(-1,1) for sy in(-1,1)]
    for z in np.arange(2.3,h+.1,2.34): [box(g,(0,s*m/2,z),(m,.18,.18),0,I['green'],.7,T=U) for s in(-1,1)]; [box(g,(s*m/2,0,z),(.18,m,.18),0,I['green'],.7,T=U) for s in(-1,1)]
    for s in(-1,1):
        box(g,(0,s*(m/2-.06),h/2),(m-.2,.05,h-.3),0,I['cap'],.9,T=U); box(g,(s*(m/2-.06),0,h/2),(.05,m-.2,h-.3),0,I['cap'],.9,T=U)
        for z in np.arange(1.2,h,2.34): box(g,(0,s*(m/2-.01),z),(.07,.07,2.2),0,I['green'],T=U); box(g,(s*(m/2-.01),0,z),(.07,.07,2.2),0,I['green'],T=U)
    V=[(U@[sx*(m/2+.3),sy*(m/2+.3),h,1])[:3] for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(U@[0,0,h+1.5,1])[:3]]; g.add(V,[[i,(i+1)%4,4] for i in range(4)],None,I['green'],.8)
    return S,None,[]
MAKE=dict(white_terrace=white_terrace,sunbirds=sunbirds,nameplate=nameplate,three_commas=three_commas,raised_gate=raised_gate,board_gate=board_gate,gate_stairs=gate_stairs,stone_mirror=stone_mirror,stone_bowl=stone_bowl,shell_rock=shell_rock,brick_stack=brick_stack,layered_wall=layered_wall,thatched_walk=thatched_walk,emblems=emblems,framed_span=framed_span,span_gate=span_gate,rubble_faces=rubble_faces,vent_gable=vent_gable,expo_hall=expo_hall,white_house=white_house,flat_museum=flat_museum,star_plaza=star_plaza,round_pool=round_pool,slat_walk=slat_walk,lift_bridge=lift_bridge)
