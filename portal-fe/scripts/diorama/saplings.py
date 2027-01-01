"""Young pines of a hillside that is growing back: a leader and rings of rising side shoots, each ending in a bunch of upright candles, close together with low leafy bushes between them.
Shape read from a photograph taken in early summer; where each one stands is a guess.
x east, y north, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from cheongnam import rod
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-9)
def spray(m,c,u,s,R,mat,wide=.60):
    """needles round a piece of shoot at c that grows along u"""
    w=np.cross(u,R.normal(size=3)); w=unit(w)*s*wide; a,b=c-u*s*.55,c+u*s*1.25; m.add([a-w,b-w,b+w,a+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.2+.8*R.random())
def clothed(m,a,b,s,R,lite,old=False):
    """needles along a shoot from a to b"""
    d=b-a; L=np.linalg.norm(d); u=d/(L+1e-9); n=max(2,int(L/(s*(1.35 if lite else .56))))
    for i in range(n): spray(m,a+d*(i+R.uniform(.1,.9))/n,unit(u+R.normal(size=3)*.40),s*R.uniform(.85,1.2),R,'blackpine' if old else 'pinetuft')
def candles(m,p,u,l,R,lite,n=4):
    """this year's shoots, still bare: one tall in the middle and a ring of shorter ones, all reaching up"""
    up=unit(u*.35+[0,0,1.]); q=.013+.011*l; rod(m,p,p+up*l,q*1.25,'bark',3 if lite else 5); a0=R.uniform(0,6.28)
    for i in range(0 if lite else n): a=a0+i*2*np.pi/n+R.normal()*.25; o=np.array([np.cos(a),np.sin(a),0]); k=l*R.uniform(.42,.68); e=p+o*k*.30+up*k*.34; rod(m,p,e,q*.9,'bark',3); rod(m,e,e+unit(o*.12+up)*k*.66,q*.9,'bark',4)
def sapling(lite,seed,h=4.2):
    """young pine: a ring of side shoots for every year"""
    m=M(); R=np.random.default_rng(seed); s=.27 if lite else .155; bend=R.normal(size=2)*.05; at=lambda z:np.array([bend[0]*z*z/h,bend[1]*z*z/h,z]); top=h-R.uniform(.52,.78); Z=[top]; g=.50
    while Z[-1]>.9: Z.append(Z[-1]-g*R.uniform(.85,1.2)); g*=1.10
    for a,b in zip(np.r_[Z[1:],-.2],Z): rod(m,at(a) if a>-.2 else at(0)-[0,0,.2],at(b),.014+.011*(h-b),'bark',4 if lite else 6)
    clothed(m,at(Z[1]),at(Z[0]),s,R,lite); candles(m,at(top),np.array([0,0,1.]),h-top,R,lite,int(R.integers(4,7)))
    for i,z in enumerate(Z[1:],1):
        L=min(.34+.30*i,1.42)*R.uniform(.9,1.1)*(h/4.2)**.3; n=int(R.integers(4,7)) if not lite else 4; a0=R.uniform(0,6.28); rise=np.radians(np.interp(i,[1,5],[58,24]))
        for j in range(n):
            a=a0+j*2*np.pi/n+R.normal()*.16; o=np.array([np.cos(a),np.sin(a),0]); p=at(z); l=L*R.uniform(.78,1.15); k=p+o*np.cos(rise)*l*.62+[0,0,np.sin(rise)*l*.62]; e=k+unit(o*np.cos(rise)*.8+[0,0,np.sin(rise)+.45])*l*.42; rod(m,p,k,.010+.006*i*.6,'bark',3 if lite else 4); rod(m,k,e,.010,'bark',3); clothed(m,p*.55+k*.45 if i>1 else p,k,s,R,lite,True); clothed(m,k,e,s,R,lite); candles(m,e,unit(e-k),R.uniform(.16,.30)*(1.15 if i<3 else .8),R,lite,int(R.integers(2,5)))
            if i>1:
                for v in(-1,1):
                    if R.random()<(.45 if lite else .88): t=unit(unit(k-p)+np.array([-o[1],o[0],0])*v*R.uniform(.55,.95)+[0,0,.25]); q=p*.45+k*.55; f=q+t*l*R.uniform(.32,.52); rod(m,q,f,.009,'bark',3); clothed(m,q*.6+f*.4,f,s,R,lite); candles(m,f,t,R.uniform(.10,.20),R,lite,int(R.integers(1,4)))
    return m
def undershrub(lite,seed,w=1.5,h=1.5):
    """low bush with small leaves that fills the room between the pines"""
    m=M(); R=np.random.default_rng(seed+300); n=7 if lite else 15
    for i in range(n):
        a=i*2.4+R.normal()*.3; o=np.array([np.cos(a),np.sin(a),0]); l=R.uniform(.5,1.); p=np.array([0,0,0.]); k=o*w*.30*l+[0,0,h*R.uniform(.35,.55)]; e=k+o*w*.24*l+[0,0,h*R.uniform(.25,.50)]; rod(m,p,k,.016,'bark',3); rod(m,k,e,.010,'bark',3); c=('hedgesprig','boxsprig')[i%2]
        for _ in range(7 if lite else 24): t=R.random(); q=k*(1-t)+e*t+R.normal(size=3)*[.17,.17,.13]; spray(m,q,unit(R.normal(size=3)+[0,0,.5]+o*.5),(.24 if lite else .115)*R.uniform(.8,1.25),R,c,.8)
    return m
def regrowth(pines,shrubs=(),fine=24.):
    """a slope of young pines. pines: [x, y, z of the foot, turn in degrees, height], shrubs: [x, y, z, turn, size]. Beyond fine metres from the middle they stay simple even from close by"""
    def make(lite):
        S=H.Scene(); K=(3.4,4.2,5.0)
        for c in('a','b'):
            if lite and c=='a': continue
            for k,h in enumerate(K): S.lib[f'youngpine{k}{c}']=('m',sapling(c=='b',k,h))
            for k in range(2): S.lib[f'undershrub{k}{c}']=('m',undershrub(c=='b',k))
        for i,(x,y,z,a,h) in enumerate(pines): k=int(np.argmin([abs(h-v)+.35*((i+j)%3) for j,v in enumerate(K)])); e=h/K[k]; S.put(f'youngpine{k}'+('b' if lite or np.hypot(x,y)>fine else 'a'),[T((x,y,z),rz=np.radians(a),s=(e,e,e))])
        for i,(x,y,z,a,e) in enumerate(shrubs): S.put(f'undershrub{i%2}'+('b' if lite or np.hypot(x,y)>fine else 'a'),[T((x,y,z),rz=np.radians(a),s=(e,e,e))])
        return S
    return make(True),make(False),[]
MAKE=dict(regrowth=regrowth)
