"""Young pines of a hillside that is growing back: a leader and rings of rising side shoots, one ring a year, each ending in a bunch of upright candles.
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
def clothed(m,a,b,s,R,gap):
    """needles along a shoot from a to b"""
    d=b-a; L=np.linalg.norm(d); u=d/(L+1e-9); n=max(1,int(round(L/(s*gap))))
    for i in range(n): spray(m,a+d*(i+R.uniform(.1,.9))/n,unit(u+R.normal(size=3)*.40),s*R.uniform(.85,1.2),R,'blackpine' if R.random()<.16 else 'youngpine')
def candles(m,p,u,l,R,n,fine):
    """this year's shoots, still bare: one tall in the middle and a ring of shorter ones, all reaching up"""
    up=unit(u*.35+[0,0,1.]); q=.007+.007*l; rod(m,p,p+up*l,q*(1.2 if fine else 1.7),'pineshoot',4 if fine else 3); rod(m,p+up*l,p+up*(l+.035),q*(1.5 if fine else 2.),'shoottip',4 if fine else 3); a0=R.uniform(0,6.28)
    for i in range(n if fine else 0): a=a0+i*2*np.pi/n+R.normal()*.25; o=np.array([np.cos(a),np.sin(a),0]); k=l*R.uniform(.42,.68); e=p+o*k*.30+up*k*.34; rod(m,p,e,q,'pineshoot',3); v=e+unit(o*.12+up)*k*.66; rod(m,e,v,q,'pineshoot',3); rod(m,v,v+up*.028,q*1.35,'shoottip',3)
def sapling(plain,seed,h=6.):
    """young pine: a ring of side shoots for every year. plain: 0 from close by, 1 from twenty metres, 2 from fifty"""
    m=M(); R=np.random.default_rng(seed); s=(.155,.27,.46)[plain]; gap=(.56,1.2,1.0)[plain]; bend=R.normal(size=2)*.05; at=lambda z:np.array([bend[0]*z*z/h,bend[1]*z*z/h,z]); top=h-R.uniform(.52,.78); Z=[top]; g=.50; side=3 if plain else 4
    while Z[-1]>1.2: Z.append(Z[-1]-g*R.uniform(.85,1.2)); g*=1.09
    for i,(a,b) in enumerate(zip(np.r_[Z[1:],-.3],Z)): rod(m,at(max(a,0))-[0,0,max(0,-a)],at(b),.011+.0075*(h-b),'pineshoot' if i<1 else 'pinestem',side)
    for a,b in zip(Z[1:4],Z): clothed(m,at(a),at(b),s,R,gap)
    candles(m,at(top),np.array([0,0,1.]),h-top,R,int(R.integers(4,7)),plain<2)
    for i,z in enumerate(Z[1:],1):
        deep=i>6; L=min(.34+.29*i,1.85)*R.uniform(.9,1.1); n=int(R.integers(4,7)) if not plain else (4,3)[plain-1]; a0=R.uniform(0,6.28); rise=np.radians(np.interp(i,[1,6],[58,20])); w=gap*(1.9 if deep else 1.)
        for j in range(n):
            a=a0+j*2*np.pi/n+R.normal()*.16; o=np.array([np.cos(a),np.sin(a),0]); p=at(z); l=L*R.uniform(.78,1.15); k=p+o*np.cos(rise)*l*.62+[0,0,np.sin(rise)*l*.62]; e=k+unit(o*np.cos(rise)*.8+[0,0,np.sin(rise)+.45])*l*.42
            if plain<2: rod(m,p,k,.008+.002*i,'pinestem',3); rod(m,k,e,.008,'pinestem',3)
            clothed(m,p*.8+k*.2 if i>1 else p,k,s,R,w); clothed(m,k,e,s,R,w)
            if not deep and plain<2: candles(m,e,unit(e-k),R.uniform(.16,.30)*(1.15 if i<3 else .8),R,int(R.integers(2,5)),not plain)
            if i>1:
                for v in(-1,1):
                    if R.random()<(.90,.60,.55)[plain]:
                        t=unit(unit(k-p)+np.array([-o[1],o[0],0])*v*R.uniform(.55,.95)+[0,0,.25]); q=p*.45+k*.55; f=q+t*l*R.uniform(.32,.52); clothed(m,q*.6+f*.4,f,s,R,w)
                        if plain<2: rod(m,q,f,.007,'pinestem',3)
                        if not plain and not deep: candles(m,f,t,R.uniform(.10,.20),R,int(R.integers(1,4)),True)
    return m
def regrowth(pines,fine=18.,mid=45.):
    """a slope of young pines. pines: [x, y, z of the foot, turn in degrees, height]. Past fine and mid metres from the middle they are simpler even from close by"""
    def make(lite):
        S=H.Scene(); K=(4.2,6.2,8.2)
        for c in((2,) if lite else (0,1,2)):
            for k,h in enumerate(K): S.lib[f'youngpine{k}{"abc"[c]}']=('m',sapling(c,k,h))
        for i,(x,y,z,a,h) in enumerate(pines): k=int(np.argmin([abs(h-v)+.45*((i+j)%3) for j,v in enumerate(K)])); e=h/K[k]; r=np.hypot(x,y); S.put(f'youngpine{k}'+('c' if lite or r>mid else 'b' if r>fine else 'a'),[T((x,y,z),rz=np.radians(a),s=(e,e,e))])
        return S
    return make(True),make(False),[]
MAKE=dict(regrowth=regrowth)
