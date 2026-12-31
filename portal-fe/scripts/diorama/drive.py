"""The way in to Cheongnamdae: the gate with its ledger-stone piers and white grilles, the drive between round table pines, roped posts along the kerbs, and the phoenix of bent steel rods on the old helicopter lawn.
Places and crown widths of the pines are read off the aerial view, their shape, the gate and the phoenix off photographs; heights on the ground come with the arguments.
x east, y north, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from cheongnam import frame,rod,block,stakes,L as LEDGER
from sights import branch
UP=np.array([0,0,1.])
def fan(m,c,u,s,R,mat='pinetuft',wide=.62):
    """a spray of needles that grows along u from the end of a twig"""
    u=np.asarray(u,float)+R.normal(size=3)*.42; u/=np.linalg.norm(u); w=np.cross(u,R.normal(size=3)); w*=s*wide/(np.linalg.norm(w)+1e-9); c=np.asarray(c,float); a,b=c-u*s*.7,c+u*s*1.3; m.add([a-w,b-w,b+w,a+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.25+.75*R.random())
def domepine(lite,seed,w=5.8,h=3.7):
    """table pine: a short thick foot, a dozen stems that spread like the ribs of an umbrella, and a dome of needles closed on top and open below"""
    m=M(); R=np.random.default_rng(seed); r=w/2; z0=h*.30; dome=lambda f,a,k=1.:np.array([np.cos(a)*np.sin(f)**.86*r*k*(1+.05*np.sin(5*a+seed)),np.sin(a)*np.sin(f)**.86*r*k*(1+.05*np.sin(5*a+seed)),z0+(h-z0)*np.cos(f)*k+(-.10*h*max(0.,np.sin(f)-.93)/.07)])
    C=np.array([[0,0,-.25],[.03,.01,.12],[.05,.03,.45],[.03,.05,.85]]); [rod(m,p,q,k,'bogwood',5) for p,q,k in zip(C[:-1],C[1:],(.30,.25,.24))] if lite else branch(m,C,[.40,.29,.25,.27],11,'bogwood',.16,seed)
    for i in range(6 if lite else 15):
        a=i*2.399+R.normal()*.15; f=(.30,.75,1.12,1.38)[i%4]+R.normal()*.06; e=dome(f,a,.86); o=np.array([np.cos(a),np.sin(a),0]); s=C[-1]+o*.10-[0,0,R.uniform(0,.3)]; t=np.linspace(0,1,3 if lite else 6)[:,None]; P=s+(e-s)*t-[0,0,.16*h]*np.sin(np.pi*t)*np.sin(f)+R.normal(size=(len(t),3))*.05*np.sin(np.pi*t); q=np.interp(t[:,0],[0,1],[.105,.035])
        if lite: [rod(m,p,v,k,'bogwood',3) for p,v,k in zip(P[:-1],P[1:],q)]; continue
        branch(m,P,q,6,'bogwood',0.,seed+i)
        for k in(2,3,4):
            for g_ in(-1,1): b=dome(np.clip(f+R.normal()*.16,.05,1.5),a+g_*R.uniform(.16,.42),.90); [rod(m,P[k],(P[k]+b)/2-[0,0,.05],.026,'bogwood',4),rod(m,(P[k]+b)/2-[0,0,.05],b,.016,'bogwood',3)]
    n=300 if lite else 3000
    for i in range(n):
        f=np.arccos(1-(i+.5)/n*1.02 if (i+.5)/n*1.02<1 else 0); a=i*2.399963; k=1-abs(R.normal())*.075; c=dome(f,a,k); fan(m,c,np.array([c[0]/r*1.1,c[1]/r*1.1,.25+np.cos(f)*.7]),(.40 if lite else .150)*R.uniform(.8,1.2),R)
    return m
def redpine(lite,seed,h=7.6):
    """old red pine of the court: a leaning trunk, dark and plated below, red above, long limbs that sag and rise again, and flat clouds of needles that meet over the paving"""
    m=M(); R=np.random.default_rng(seed); lean=(1.9,2.4,1.5)[seed%3]; t=np.linspace(0,1,10); P=np.c_[lean*(1.3*t-.5*t*t)+.18*np.sin(t*6+seed),.30*np.sin(t*4.6+seed*2),-.2+h*.90*t]; q=.25*(1-.70*t); q[0]*=1.35
    if lite: [rod(m,a,b,k,'bogwood' if i<5 else 'pine',5) for i,(a,b,k) in enumerate(zip(P[:-1],P[1:],q))]
    else: branch(m,P[:5],q[:5],11,'bogwood',.14,seed); branch(m,P[4:],q[4:],9,'pine',.06,seed+1)
    for i in range(12):
        k=.42+.56*(i+.5)/12; p=np.array([np.interp(k,t,P[:,j]) for j in range(3)]); a=i*2.399+R.normal()*.3; l=h*(.50*(1-k)+.17)*R.uniform(.85,1.15); o=np.array([np.cos(a),np.sin(a),0]); n=np.array([-o[1],o[0],0]); u=np.linspace(0,1,3 if lite else 6)[:,None]; B=p+o*l*u+[0,0,l*.16]*u-[0,0,l*.13]*np.sin(np.pi*u)+n*np.sin(u*5+i)*l*.06; w=np.interp(u[:,0],[0,1],[.085,.022])*(1.4-k)
        [rod(m,x,y,v,'pine',3) for x,y,v in zip(B[:-1],B[1:],w)] if lite else branch(m,B,w,6,'pine',0.,seed+i)
        for c,d in((B[-1],1.),(B[-1]*.55+p*.45+n*l*.24+[0,0,.22],.78),(B[-1]*.62+p*.38-n*l*.26+[0,0,.16],.78)):
            lite or rod(m,p*.45+B[-1]*.55-[0,0,l*.05],c,.022,'pine',4); rr=(.62+.13*l)*d
            for _ in range(12 if lite else 100): b=R.uniform(0,6.283); s=np.sqrt(R.random()); fan(m,c+[np.cos(b)*s*rr,np.sin(b)*s*rr,.32*(1-s*s)*R.uniform(.2,1.)],(np.cos(b)*s*.9,np.sin(b)*s*.9,.75),(.44 if lite else .165)*R.uniform(.8,1.2),R)
    return m
def quince(lite,seed=5,h=6.6):
    """old Chinese quince: a short trunk, many upright crooked limbs and a broad, loose crown"""
    from sights import spray
    m=M(); R=np.random.default_rng(seed); tips=[]
    def grow(p,d,l,r,k):
        q=p
        for i in range(3):
            d=d+R.normal(size=3)*[.17,.17,.07]+[0,0,.05]; d/=np.linalg.norm(d); e=q+d*l/3; rod(m,q,e,r*(1-.13*i),'bogwood',4 if lite or k>1 else 8); q=e
            if k>1 and not(lite and i): tips.append(q)
        if k==(3 if lite else 4): return
        for j in range(3): a=R.uniform(0,6.283); s=.46+.09*k; grow(q,d*.7+np.array([np.cos(a)*s,np.sin(a)*s,.26]),l*R.uniform(.62,.82),r*.60,k+1)
    rod(m,(0,0,-.2),(.04,0,.4),.26,'bogwood',9); grow(np.array([.04,0,.4]),np.array([.05,.02,1.]),h*.17,.22,0); [grow(np.array([.04,0,1.3]),np.array([np.cos(a)*.62,np.sin(a)*.62,.8]),h*.27,.13,1) for a in(.4,1.9,3.3,4.9)]
    for t in tips:
        for _ in range(1 if lite else 2): spray(m,t+R.normal(size=3)*.13,R.normal(size=3),(.42 if lite else .19)*R.uniform(.8,1.2),R,'sprig',.9)
    return m
def pier(g,W,w,h,cap,lite):
    """pier of ledger stone with a granite cap and a small lantern block"""
    H.ashlar(g,W,-w/2,w/2,-w/2,w/2,-.4,h,LEDGER,LEDGER); box(g,(0,0,h+.06),(w+.18,w+.18,.12),0,I['granite'],T=W); box(g,(0,0,h+.16),(w+.02,w+.02,.09),0,I['granite'],T=W)
    if cap: box(g,(0,0,h+.36),(w*.70,w*.70,.32),0,I['zincsteel'],T=W); box(g,(0,0,h+.56),(w+.14,w+.14,.10),0,I['granite'],T=W); lite or [box(g,(0,s*w*.355,h+.36),(w*.5,.01,.20),0,I['dark'],T=W) for s in(-1,1)]
def grille(g,W,x0,x1,h,mat,lite,step=.135,z=.12,spikes=False):
    """leaf of square bars between two rails"""
    for a in(z,z+(h-z)*.62,h-.06): box(g,((x0+x1)/2,0,a),(abs(x1-x0),.045,.045),0,I[mat],T=W)
    n=max(2,int(abs(x1-x0)/(step*(3 if lite else 1)))); [box(g,(x0+(x1-x0)*i/n,0,(z+h)/2+(.05 if spikes else 0)),(.022*(2 if lite else 1),.022,h-z+(.10 if spikes else 0)),0,I[mat],T=W) for i in range(n+1)]
def gate(S,g,at,lite,R):
    """the main gate seen along the drive: two large piers with the leaves folded back, two small ones with wickets, fences beyond"""
    x,y,z,t=at; W=T((x,y,z),rz=np.radians(t)); X=lambda a,b=0.,rz=0.:W@T((a,b,0),rz=rz)
    for s in(-1,1): pier(g,X(s*3.75),1.10,2.95,True,lite); pier(g,X(s*6.35),.95,2.5,False,lite); grille(g,X(0),s*4.35,s*5.85,2.05,'zincwhite',lite); leaf=X(s*3.2,.3,s*np.radians(76)); grille(g,leaf,0,-s*3.0,2.15,'zincwhite',lite); lite or lathe_(g,leaf@T((-s*1.5,-.04,1.35)))
    grille(g,X(0),6.85,13.4,2.05,'zincwhite',lite,spikes=True); grille(g,X(0),-6.85,-13.4,1.9,'blackmetal',lite,spikes=True); [box(g,(a,0,1.0),(.08,.08,2.2),0,I['zincwhite' if a>0 else 'blackmetal'],T=W) for a in(9.0,11.2,13.4,-9.0,-11.2,-13.4)]
    [box(g,(s*8.6,0,-.05),(9.6,.5,.30),0,I['granite'],T=W) for s in(-1,1)]
    for s in(-1,1): lathe(g,[(.20,0),(.26,.05),(.16,.14),(.20,.24),(.42,.52),(.46,.78),(.50,.82),(.46,.86),(.40,.80),(0,.80)],8 if lite else 20,I['blackmetal'],c=tuple((X(s*2.0,-1.2)@[0,0,0,1])[:3])); c=(X(s*2.0,-1.2)@[0,0,0,1])[:3]; [tuft_(g,c+[R.normal()*.17,R.normal()*.17,.90],R,'bloomy' if R.random()<.55 else 'azaleasprig',.10) for _ in range(12 if lite else 90)]
def lathe_(g,W):
    """round emblem on a leaf of the gate"""
    a=np.linspace(0,2*np.pi,25); [box(g,((np.cos(p)+np.cos(q))*.16,0,(np.sin(p)+np.sin(q))*.16),(.09,.03,.03),0,I['goldleaf'],T=W@frame((0,0,0),(1,0,0),(0,1,0),(0,0,1))) for p,q in zip(a[:-1],a[1:])]
def tuft_(g,p,R,mat,s):
    from sights import tuft
    tuft(g,p,s,mat,R)
def lodge(g,at,lite):
    """gatekeeper's lodge: white walls under a low grey hipped roof"""
    x,y,z,t=at; W=T((x,y,z),rz=np.radians(t)); a,b=4.2,2.9; H.ashlar(g,W,-a,a,-b,b,-.3,.7,LEDGER,LEDGER); box(g,(0,0,1.75),(2*a-.06,2*b-.06,2.1),0,I['cleanwall'],T=W)
    for s in(-1,1): [box(g,(u,s*b,1.75),(1.3,.05,1.1),0,I['glass'],T=W) for u in(-2.4,0,2.4)]; box(g,(s*a,0,1.75),(.05,1.6,1.1),0,I['glass'],T=W)
    e=.8; q=[(-a-e,-b-e),(a+e,-b-e),(a+e,b+e),(-a-e,b+e)]; r0,r1=(-a+b,0),(a-b,0); V=np.array([[*p,2.78] for p in q]+[[*r0,4.05],[*r1,4.05]]); g.add(V@W[:3,:3].T+W[:3,3],[[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4],[3,2,1,0]],[[(0,0),(4,0),(3,2),(1,2)],[(0,0),(3,0),(1.5,2)],[(0,0),(4,0),(3,2),(1,2)],[(0,0),(3,0),(1.5,2)],[(0,0),(1,0),(1,1),(0,1)]],I['slate'],.5); box(g,(0,0,2.72),(2*(a+e),2*(b+e),.14),0,I['cleanwall'],T=W)
def phoenix(S,g,at,lite,R):
    """the phoenix of the helicopter lawn: short steel rods set along its neck, wings and tail, on a gnarled trunk"""
    x,y,z,t=at; W=T((x,y,z),rz=np.radians(t)); X=lambda p:(W@np.r_[p,1])[:3]
    C=np.array([[0,0,-.2],[.06,.02,.5],[-.05,.04,1.3],[.05,-.03,2.2],[-.08,0,3.0],[-.02,.02,3.85]]); branch(g,[X(c) for c in C],[.42,.33,.27,.26,.23,.17],7 if lite else 12,'bogwood',.22,3); box(g,(0,0,.02),(1.7,1.2,.06),0,I['duff'],T=W)
    lines=[ # spine, spread across, spread up, rods, length
      ([(-1.15,0,5.55),(-1.25,0,5.0),(-.95,0,4.45),(-.4,0,4.25)],.13,.10,70,.42),([(-.8,0,4.35),(0,0,4.2),(.8,0,4.45),(1.4,0,4.55)],.42,.28,170,.50),
      ([(-.3,.25,4.6),(.25,.8,5.25),(.95,1.3,5.75)],.18,.22,80,.62),([(-.3,-.25,4.6),(.25,-.8,5.2),(.95,-1.3,5.6)],.18,.22,80,.62),
      ([(1.3,0,4.55),(1.85,.05,3.7),(2.25,.1,2.6),(2.7,.1,1.4),(3.2,.15,.15)],.40,.30,260,.62),([(1.3,-.2,4.5),(2.1,-.3,3.4),(2.6,-.35,2.1),(3.0,-.4,.9)],.30,.25,120,.60)]
    for P,a,b,n,l in lines:
        P=np.array(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; f=lambda u:np.array([np.interp(u,L,P[:,i]) for i in range(3)])
        for i in range(n//4 if lite else n):
            u=R.uniform(0,L[-1]-.15); c=f(u)+R.normal(size=3)*[a*.5,a,b]; d=f(min(L[-1],u+.3))-f(max(0,u-.05)); d/=np.linalg.norm(d); v=d+R.normal(size=3)*.38; v/=np.linalg.norm(v); s=l*R.uniform(.6,1.2)*(1.4 if lite else 1); k=np.cross(v,R.normal(size=3)); k*=s*.16/np.linalg.norm(k); q=[c-v*s/2,c+k,c+v*s/2]; [rod(g,X(p),X(w),.030 if lite else .019,'zincwhite',3 if lite else 5) for p,w in zip(q[:-1],q[1:])]
    [rod(g,X(p),X(q),.02,'zincwhite',4) for p,q in(((-1.15,.05,5.5),(-1.62,0,5.42)),((-1.15,-.05,5.44),(-1.6,0,5.38)),((-1.1,0,5.6),(-.9,0,6.0)),((-1.05,0,5.6),(-.72,.08,5.92)),((-1.05,0,5.55),(-.6,-.08,5.8)))]
def drive(lite,part,pines,court,posts,kerbs,gate_,lodge_,bird,quinces):
    S=H.Scene(); g=S.g('b'); R=np.random.default_rng(6); a=M(); lathe(a,[(.055,-.35),(.055,.50),(.045,.53),(0,.53)],6 if lite else 10,I['bogwood']); S.lib['stub']=('works',a)
    for v in range(3):
        if part=='dome': S.lib[f'domepine{v}']=('works',domepine(lite,v+2))
        if part=='red': S.lib[f'redpine{v}']=('works',redpine(lite,v+3))
    if part=='red': S.lib['quince']=('works',quince(lite))
    for i,(x,y,z,w) in enumerate(pines if part=='dome' else []): k=w/5.8; S.put(f'domepine{i%3}',[T((x,y,z),rz=i*1.7)@np.diag([k,k,k*(1.10,.94,1.02)[i%3],1.])]); lathe(g,[(w*.40,z-.10),(w*.39,z+.02),(w*.2,z+.07),(0,z+.08)],14,I['duff'],c=(x,y,0))
    for i,(x,y,z,t,k) in enumerate(court if part=='red' else []): S.put(f'redpine{i%3}',[T((x,y,z),rz=np.radians(t),s=(k,k,k))]); lathe(g,[(1.3*k,z-.10),(1.25*k,z+.02),(.6*k,z+.06),(0,z+.07)],12,I['duff'],c=(x,y,0))
    [S.put('quince',[T((x,y,z),rz=t,s=(k,k,k))]) for x,y,z,t,k in(quinces if part=='red' else [])]
    if part!='built': return S
    for line_ in posts:
        S.put('stub',[T(p) for p in line_]); Q=np.array(line_)
        for p,q in zip(Q[:-1],Q[1:]): C=[p+(q-p)*u+[0,0,.42-.12*4*u*(1-u)] for u in((0,.5,1) if lite else (0,.25,.5,.75,1))]; [rod(g,a_,b_,.012,'canvas',3 if lite else 4) for a_,b_ in zip(C[:-1],C[1:])]
    for line_ in kerbs:
        Q=np.array(line_)
        for p,q in zip(Q[:-1],Q[1:]): d=q-p; l=np.linalg.norm(d); n=max(1,int(round(l/(3. if lite else 1.)))); [box(g,(0,0,0),(l/n-.012,.16,.22),0,I['granite'],T=frame(p+d*(i+.5)/n,d/l,np.cross(UP,d/l),np.cross(d/l,np.cross(UP,d/l)))) for i in range(n)]
    gate(S,g,gate_,lite,R); lodge(g,lodge_,lite); phoenix(S,g,bird,lite,R); return S
def drive_(part='built',**k):
    p,b,q=k['pines'][k.get('tell',3)],k['bird'],k['gate_']; k.pop('tell',None); return drive(True,part,**k),drive(False,part,**k),{'dome':[pt('domepine',p[0],p[1],p[2]+3.4)],'built':[pt('phoenix',b[0],b[1],b[2]+4.6),pt('maingate',q[0],q[1],q[2]+3.6)]}.get(part,[])
MAKE={'cheongnam_drive':drive_}
