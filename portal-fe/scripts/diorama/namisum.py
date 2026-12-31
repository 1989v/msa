"""Nami island: the avenue of dawn redwoods, the avenue of Korean pines, the general's tomb, the gate at the wharf, the ferries and the lotus pond with its arched bridge.
Lines of the lanes come from the map, places of buildings from the map and the aerial view; the look of trunks, limbs, gate and tomb from photographs, sizes from people standing beside them.
x east, y north, z up, metres. Makers return (far, near, parts)."""
import numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from cheongnam import frame,rod
from sights import branch,spray
E_=np.eye(4)
def fluted(m,z,rad,seed,n=18,mat='redwoodbark',flute=.30,sway=.05,flat=15.):
    """tall straight trunk whose ribs run up from the roots and fade with height; its bark is laid as long strips"""
    R=np.random.default_rng(seed); z=np.asarray(z,float); rad=np.asarray(rad,float); a=np.arange(n+1)/n*2*np.pi; f=np.interp(z,[0,.5,3,flat],[1.,.74,.46,.05])[:,None]*flute; q=R.uniform(0,6.28,4); tw=(z*.035)[:,None]
    w=1+f*(np.cos(a*5+q[0]+tw)*.62+np.cos(a*8+q[1]-tw)*.42+np.cos(a*3+q[2])*.35); w[:2]*=1+.10*np.cos(a*5+q[0])*np.r_[1.,.6][:,None]
    C=np.c_[np.sin(z*.19+q[3])*sway,np.cos(z*.16+q[3])*sway]; C-=C[1]; r=rad[:,None]*w; P=np.stack([C[:,:1]+np.cos(a)*r,C[:,1:]+np.sin(a)*r,np.repeat(z[:,None],n+1,1)],2); grid(m,P,I[mat],np.stack([np.repeat(z[:,None],n+1,1),np.repeat((a*rad[len(rad)//3])[None],len(z),0)],2),smooth=True); return lambda h:np.array([np.interp(h,z,C[:,0]),np.interp(h,z,C[:,1]),h])
def laneredwood(lite,seed,tall=26.,bare=4.6):
    """dawn redwood of the avenue: a red-brown trunk ribbed down to its spreading foot, limbs that leave it steeply and thin out into upright twigs"""
    m=M(); R=np.random.default_rng(seed); z=np.array([-.35,.0,.35,.8,1.5,2.8,4.6,7.,10.,14.,18.,22.,tall]); rad=np.interp(z,[-.35,0,.35,.8,1.5,3.,7.,12.,18.,23.,tall],[.60,.525,.45,.41,.385,.355,.305,.235,.145,.065,.012])*R.uniform(.92,1.10)
    k=[0,2,4,6,8,10,12] if lite else slice(None); axis=fluted(m,z[k],rad[k],seed,7 if lite else 20,sway=.07); girth=lambda h:float(np.interp(h,z,rad))
    n=44 if lite else 104
    for i in range(n):
        t=((i+.5)/n)**.94; h=bare+(tall-.5-bare)*t; a=i*2.399963+R.normal()*.35; o=np.array([np.cos(a),np.sin(a),0]); s=np.array([-o[1],o[0],0]); l=np.interp(t,[0,.06,.25,.55,.85,1],[1.7,2.7,3.5,3.0,1.6,.45])*R.uniform(.72,1.16); up=np.interp(t,[0,.3,1],[.85,1.05,1.4])*R.uniform(.8,1.2)
        p=axis(h)+o*girth(h)*.8; d1=o+[0,0,up*.72]; d1/=np.linalg.norm(d1); d2=o*.80+[0,0,up*1.25]+s*R.normal()*.22; d2/=np.linalg.norm(d2); q=p+d1*l*.48; e=q+d2*l*.62; r0=.050*(1-.72*t)*l/3+.008
        if lite: rod(m,p,q,r0*1.25,'redwoodbark',3); rod(m,q,e,r0*.7,'redwoodbark',3)
        else: g=(p+q)/2-[0,0,.035*l]; rod(m,p,g,r0,'redwoodbark',4); rod(m,g,q,r0*.78,'redwoodbark',4); rod(m,q,(q+e)/2,r0*.52,'redwoodbark',3); rod(m,(q+e)/2,e,r0*.30,'redwoodbark',3)
        at=lambda u:p+(q-p)*u/.45 if u<.45 else q+(e-q)*(u-.45)/.55
        for j,u in enumerate(np.linspace(.30,.96,3 if lite else 8)):
            c=at(u); sd=(-1)**j; w=o*.62+s*sd*R.uniform(.55,.95)+[0,0,up*.55+R.uniform(0,.35)]; w/=np.linalg.norm(w); b=l*(.30-.17*abs(u-.5))*R.uniform(.7,1.25)
            if not lite: rod(m,c,c+w*b,r0*.20+.003,'redwoodbark',3)
            for v in((.75,) if lite else (.45,.95)): spray(m,c+w*b*v+R.normal(size=3)*.05,w*[1,1,1.6],(.56 if lite else .36)*R.uniform(.8,1.25)*(1-.35*t),R,'redwoodtwig',.9)
        spray(m,e,d2*[1,1,2.],(.55 if lite else .36)*(1-.3*t),R,'redwoodtwig',.9)
    return m
def koreanpine(lite,seed,tall=21.,bare=7.5):
    """Korean pine of the central avenue: a dark straight trunk with stubs of lost limbs, whorls of level limbs high up and long blue-green needles"""
    m=M(); R=np.random.default_rng(seed); z=np.array([-.3,0.,.3,.9,2.,4.5,8.,12.,16.,tall]); rad=np.interp(z,[-.3,0,.3,.9,3,9,15,tall],[.40,.33,.265,.235,.215,.165,.095,.012])*R.uniform(.88,1.12); lean=R.normal(size=2)*.018
    k=[0,2,4,6,8,9] if lite else slice(None); axis_=fluted(m,z[k],rad[k],seed,6 if lite else 14,'flakebark',.05,.12,6.); m.v[-1]=np.asarray(m.v[-1])+np.c_[np.asarray(m.v[-1])[:,2:]*lean,np.zeros(len(m.v[-1]))]; axis=lambda h:axis_(h)+np.r_[lean*h,0]; girth=lambda h:float(np.interp(h,z,rad))
    if not lite:
        for h in np.arange(2.2,bare,.62): a=R.uniform(0,6.28); o=np.array([np.cos(a),np.sin(a),R.uniform(-.1,.25)]); rod(m,axis(h)+o*girth(h)*.8,axis(h)+o*(girth(h)+R.uniform(.05,.45)),.013,'flakebark',3)
    W=np.linspace(bare,tall-.8,8 if lite else 13)
    for w,h in enumerate(W):
        t=w/(len(W)-1); N=4 if lite else 5
        for i in range(N):
            a=i/N*6.283+w*1.1+R.normal()*.2; o=np.array([np.cos(a),np.sin(a),0]); s=np.array([-o[1],o[0],0]); l=np.interp(t,[0,.18,.55,1],[2.1,3.1,2.6,.7])*R.uniform(.7,1.15); p=axis(h+R.normal()*.12)+o*girth(h)*.7; q=p+o*l*.55+[0,0,l*(.06+.25*t)]; e=p+o*l+s*R.normal()*.25+[0,0,l*(.22+.45*t)]; r0=.036*(1-.5*t)
            rod(m,p,q,r0,'flakebark',3 if lite else 4); rod(m,q,e,r0*.6,'flakebark',3)
            for j,u in enumerate(np.linspace(.34,1.,3 if lite else 7)):
                c=p+(q-p)*u/.55 if u<.55 else q+(e-q)*(u-.55)/.45; sd=(-1)**j; g=o*.7+s*sd*(.9 if u<.95 else .1)+[0,0,.35]; g/=np.linalg.norm(g); b=l*.24*R.uniform(.7,1.2)*(1.15-.5*u); f=c+g*b; lite or rod(m,c,f,.009,'flakebark',3)
                for _ in range(2 if lite else 7): shoot(m,f+R.normal(size=3)*[.13,.13,.07]*(1.6 if lite else 1.),g+R.normal(size=3)*.55+[0,0,.35],(.46 if lite else .225)*R.uniform(.8,1.25),R)
    return m
def shoot(m,c,u,s,R,mat='pinetuft'):
    u=np.asarray(u,float); u=u/(np.linalg.norm(u)+1e-9); w=np.cross(u,R.normal(size=3)); w*=s*.62/(np.linalg.norm(w)+1e-9); a,b=c-u*s*.75,c+u*s*1.25; m.add([a-w,b-w,b+w,a+w],[[0,1,2,3]],[[(0,0),(1,0),(1,1),(0,1)]],I[mat],.25+.75*R.random())
class Way:
    """a lane along points (x, y, z): place at u metres along and v metres to the left"""
    def __init__(s,q): s.q=np.asarray(q,float); s.l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.q[:,:2],axis=0),axis=1))]; s.L=s.l[-1]
    def at(s,u,v=0.,h=0.):
        c=np.array([np.interp(u,s.l,s.q[:,k]) for k in range(3)]); a,b=[np.array([np.interp(np.clip(u+d,0,s.L),s.l,s.q[:,k]) for k in range(2)]) for d in(-2.,2.)]; t=(b-a)/(np.linalg.norm(b-a)+1e-9); c[:2]+=np.array([-t[1],t[0]])*v; c[2]+=h; c[:2]+=t*(min(u,0)+max(u-s.L,0)); return c
def floor(g,w,u0,u1,path,half,lite,seed,ends=(1,1),most=.92):
    """needles and dead leaves on both sides of a trodden path. They thin out towards the path and towards the grass; the earth itself is painted on the ground"""
    R=np.random.default_rng(seed); st=4. if lite else 2.; U=np.linspace(u0-(2. if ends[0] else 0),u1+(2. if ends[1] else 0),int((u1-u0)/st)+2); o=np.array([path-.9,path+.6,path+2.,(path+half)/2+1.,half,half+2.2]); k=np.array([-.45,.45,most,most,.62,-.45]); h=np.array([.015,.05,.055,.055,.05,.02])
    for s in(1,-1):
        P=np.zeros((len(U),6,3)); V=np.zeros((len(U),6,2)); wob=np.convolve(R.normal(size=len(U)+4),np.ones(5)/5,'valid')*1.1
        for i,u in enumerate(U):
            e=float(np.interp(u,[U[0],U[0]+3,U[-1]-3,U[-1]],[0. if ends[0] else 1.,1.,1.,0. if ends[1] else 1.]))
            for q in range(6): P[i,q]=w.at(u,s*(o[q]+wob[i]*(.35,.5,.7,1,1.4,1.7)[q]),h[q]); V[i,q]=(0,k[q]*e-(1-e)*.45)
        grid(g,P,I['litter'],V,smooth=True,flip=s>0)
def rows(S,w,u0,u1,offs,step,keys,R,share=1.,jit=.14,k=(.94,1.06)):
    for v,sh in offs:
        for u in np.arange(u0+R.uniform(.2,step*.6),u1,step):
            if R.random()<sh*share: s=R.uniform(*k); S.put(keys[R.integers(len(keys))],[T(tuple(w.at(u+R.normal()*jit,v+R.normal()*jit)),rz=R.uniform(0,6.28),s=(s,s,s*R.uniform(.95,1.05)))])
def redwood_lane(line,u0,u1,ends=(1,1),lite=False,seed=3):
    S=H.Scene(); g=S.g('b'); w=Way(line); R=np.random.default_rng(seed)
    for v in range(4): S.lib[f'laneredwood{v}']=('works',laneredwood(lite,v+11,(26.,24.6,26.8,25.4)[v],(5.6,6.8,5.0,6.2)[v]))
    floor(g,w,u0,u1,2.5,9.5,lite,seed,ends); rows(S,w,u0,u1,((3.05,1.),(-3.05,1.),(6.5,.86),(-6.5,.86)),3.2,[f'laneredwood{v}' for v in range(4)],R); return S
def redwood_lane_(line,u0,u1,ends=(1,1),seed=3,label=True):
    w=Way(line); c=w.at((u0+u1)/2,3.05); f=w.at((u0+u1)/2+9,0); return redwood_lane(line,u0,u1,ends,True,seed),redwood_lane(line,u0,u1,ends,False,seed),([pt('laneredwood',*c[:2],c[2]+5.5),pt('lanepath',*f[:2],f[2]+.2)] if label else [])
def balloon(m,R,h=3.6):
    """white balloon lamps on thin stems of different length"""
    for i in range(5): a=i*1.3+R.uniform(0,.5); d=R.uniform(.15,.8); q=np.array([np.cos(a)*d,np.sin(a)*d,h*R.uniform(.72,1.15)]); rod(m,(np.cos(a)*.06,np.sin(a)*.06,0),q,.014,'zincwhite',4); lathe(m,[(.02,-.21),(.10,-.15),(.165,-.02),(.17,.07),(.12,.17),(.0,.215)],10,I['zincwhite'],c=tuple(q+[0,0,.2]),smooth=True)
def pine_lane(line,u0,u1,ends=(0,0),lite=False,seed=5,ring=True,lamps=0):
    S=H.Scene(); g=S.g('b'); w=Way(line); R=np.random.default_rng(seed)
    for v in range(3): S.lib[f'koreanpine{v}']=('works',koreanpine(lite,v+21,(21.,19.6,22.4)[v],(7.4,8.6,6.6)[v]))
    floor(g,w,u0,u1,2.6,8.5,lite,seed,ends); m=M(); n=10 if lite else 22; a=np.arange(n+1)/n*2*np.pi; grid(m,np.array([[(np.cos(t)*r,np.sin(t)*r,z) for t in a] for r,z in((.80,-.1),(.80,.17),(.66,.17),(.64,.09),(.0,.11))]),I['greygravel'],smooth=False,flip=True); S.lib['bedring']=('works',m)
    keys=[f'koreanpine{v}' for v in range(3)]
    for v in(3.3,-3.3):
        for u in np.arange(u0+R.uniform(.5,2),u1,4.):
            if R.random()<.05: continue
            c=w.at(u+R.normal()*.18,v+R.normal()*.14); k=R.uniform(.9,1.08); S.put(keys[R.integers(3)],[T(tuple(c),rz=R.uniform(0,6.28),s=(k,k,k*R.uniform(.95,1.06)))]); ring and v>0 and S.put('bedring',[T((c[0],c[1],c[2]+.04))])
    if lamps:
        m=M(); balloon(m,R); S.lib['balloonlamp']=('works',m)
        for u in np.arange(u0+4,u1,lamps): c=w.at(u,4.4); S.put('balloonlamp',[T(tuple(c),rz=R.uniform(0,6.28))])
    return S
def pine_lane_(line,u0,u1,ends=(0,0),seed=5,ring=True,lamps=0,label=False):
    w=Way(line); c=w.at((u0+u1)/2,3.3); return pine_lane(line,u0,u1,ends,True,seed,ring,lamps),pine_lane(line,u0,u1,ends,False,seed,ring,lamps),([pt('koreanpine',*c[:2],c[2]+5.)] if label else [])
MAKE={'nami_redwoods':redwood_lane_,'nami_pines':pine_lane_}
