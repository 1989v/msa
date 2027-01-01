"""East half of the park at Dongdaemun Design Plaza: two sunken gardens laid out over the foundations dug up there, a pond, the halls of cast concrete around them and the floodlight towers of the old stadium. Same frame as ddpground.py."""
import numpy as np, hanok as H
from shapely.geometry import Polygon,LineString,LinearRing,Point,box as rect
from shapely.ops import unary_union
from kit import *
from parts import I
from masonry import bump
from steam import tube
from museumgrounds import along
from bamboogrove import hangul
from ddp import ccw,pt,normals,GLASS
from ddpground import centred,kerb,lev,PO,big,cut,sheet,ramp,slope,lay,sized,stones,CAST,MOSAIC,parapet
from ddppark import G11,G13,BANK,H9,H10,H12,POND,GROVE,YARD,EARTH,TRAIL,normals_
def shell(g,R,z0,top,lean=1.6,fold=.62,gaps=(),step=2.6,roof=CAST,rim=.55,soft=1.6):
    """low hall of cast concrete: walls that fold inwards at a crease and a roof behind a rounded edge. top(P): height along the wall; gaps: (from, to, height of the head) where dark glass stands back under the concrete"""
    o=ccw(cut(PO(R).buffer(-soft).buffer(soft),step)); n=len(o); N=normals(o); l=LinearRing(o); zt=top(o); zc=z0+(zt-z0)*fold; L=l.length; s=np.array([l.project(Point(p)) for p in o]); head=np.full(n,np.nan)
    for a,b,h in gaps:
        sa,sb=l.project(Point(a)),l.project(Point(b)); m=(s>=sa-.01)&(s<=sb+.01) if sa<=sb else (s>=sa-.01)|(s<=sb+.01); head[m]=np.minimum(h,zc[m]-.25)
    at=lambda z,i:lean*.38*(z-z0)/(zc[i]-z0); P=lambda i,d,z:np.array([*(o[i]+N[i]*d),z]); q=lambda v,m,t=None:g.add(np.array(v),[[0,1,2,3]],t,I[m],.5)
    for i in range(n):
        j=(i+1)%n; w=np.linalg.norm(o[j]-o[i]); U=lambda za,zb,zc_,zd:[[(s[i],za),(s[i]+w,zb),(s[i]+w,zc_),(s[i],zd)]]; gi,gj=head[i],head[j]; k=not(np.isnan(gi) or np.isnan(gj)); hi,hj=(gi,gj) if k else (z0,z0)
        q([P(i,at(hi,i),hi),P(j,at(hj,j),hj),P(j,lean*.38,zc[j]),P(i,lean*.38,zc[i])],CAST,U(hi,hj,zc[j],zc[i])); q([P(i,lean*.38,zc[i]),P(j,lean*.38,zc[j]),P(j,lean,zt[j]-.10),P(i,lean,zt[i]-.10)],CAST,U(zc[i],zc[j],zt[j],zt[i])); q([P(i,lean,zt[i]-.10),P(j,lean,zt[j]-.10),P(j,lean+.14,zt[j]),P(i,lean+.14,zt[i])],CAST); q([P(i,lean+.14,zt[i]),P(j,lean+.14,zt[j]),P(j,lean+rim,zt[j]),P(i,lean+rim,zt[i])],CAST)
        if k:
            d=.75; q([P(i,d*.55,z0),P(j,d*.55,z0),P(j,at(hj,j)+d,hj),P(i,at(hi,i)+d,hi)],GLASS,[[(s[i]/1.4,0),((s[i]+w)/1.4,0),((s[i]+w)/1.4,1),(s[i]/1.4,1)]]); q([P(i,at(hi,i)+d,hi),P(j,at(hj,j)+d,hj),P(j,at(hj,j),hj),P(i,at(hi,i),hi)],CAST); a,b=P(i,d*.55-.03,z0),P(i,at(hi,i)+d-.03,hi); tube(g,[a,b],.035,'blackmetal',4,cap=False)
        for e,f in((i,j),(j,i)):
            if not np.isnan(head[e]) and np.isnan(head[f]): h=head[e]; v=[P(e,0,z0),P(e,.42,z0),P(e,at(h,e)+.75,h),P(e,at(h,e),h)]; q(v if e==i else v[::-1],CAST)
    i_=o+N*(lean+rim); F=Polygon(i_).buffer(0); f=ramp_(o,zt); sheet(g,F,lambda V:f(V)-.02,roof,6.,smooth=True,edge=4.)
def ramp_(o,z):
    """height of the nearest point of a ring"""
    from scipy.spatial import cKDTree
    t=cKDTree(o); return lambda V:(lambda d,i:(z[i]/np.maximum(d,.05)).sum(1)/(1/np.maximum(d,.05)).sum(1))(*t.query(np.atleast_2d(V)[:,:2],k=6))
def drop(g,p,za,zb,mat):
    """low upright edge round a cut in the lawn, seen from inside the cut"""
    r=ccw(cut(p,4.)); 
    for a,b in zip(r,np.roll(r,-1,0)): g.add(np.array([(*b,za),(*a,za),(*a,zb),(*b,zb)]),[[0,1,2,3]],[[(0,0),(np.hypot(*(b-a)),0),(np.hypot(*(b-a)),zb-za),(0,zb-za)]],I[mat],.5)
def plot(c,w,h,a):
    t=np.radians(a); R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); return Polygon(np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])@R.T+c).buffer(.5).buffer(-.5)
PLOTS11=[((140.5,147.7),4.5,14,9),((148.8,146.5),5.6,12,6),((170.2,139.6),25,6.4,13),((156.4,122.6),8.5,7,8),((168,127.4),5,5,12),((181.3,128.4),6,10,9),((175.,120.4),13,5.5,8)]; ROWS11=[((148.4,128.2),(185.4,138.8))]
PLOTS13=[((164.1,62.5),8.5,29,14),((170.6,74.6),4,18,14),((176.2,78.8),6,5.5,14),((180.2,69.4),7,9.5,14),((183.6,55.6),12,4,20),((177.,49.4),5,7,14)]; ROWS13=[((166,84.4),(173.5,86.2)),((179,56.8),(188,60))]
def garden(S,g,w,R,z,plots,rows,path,lite,seed,open_=(),pond=None,skip=()):
    """sunken garden: a wall of cast concrete about it, a walk inside the wall, lawns with the dug rooms let into them and the foundation stones in place"""
    G=PO(R); st,ed=(12.,6.) if lite else (5.,3.); wet=PO(pond) if pond else Polygon(); lawn=G.buffer(-2.5).buffer(-.8).buffer(.8).difference(LineString(path).buffer(1.35)).buffer(-.5).buffer(.5).difference(wet.buffer(.35)); P=[plot(*p).intersection(lawn.buffer(-.8)) for p in plots]; cutout=unary_union(P); zl=z+.16; sheet(g,G.difference(wet.buffer(.35)),lambda V:np.full(len(V),z-.04),EARTH,14.,edge=8.); sheet(g,G.difference(lawn).difference(wet.buffer(.35)),lambda V:np.full(len(V),z),TRAIL,st*1.5,edge=ed); sheet(g,lawn.difference(cutout),lambda V:np.full(len(V),zl),'lawn',st,edge=ed)
    for p in P:
        for q in(p.geoms if hasattr(p,'geoms') else [p]):
            if q.is_empty or q.area<3: continue
            sheet(g,q,lambda V:np.full(len(V),z+.02),EARTH,4.,edge=ed); drop(g,q,z+.02,zl,'duff'); lite or stones(S,q,lambda V:np.full(len(V),z-.02),int(q.area*.42),seed+int(q.area))
    if not lite:
        for q in(lawn.geoms if hasattr(lawn,'geoms') else [lawn]): r=ccw(cut(Polygon(q.exterior),2.4)); r=np.r_[r,r[:1]]; kerb(w,r,np.full(len(r),z-.05),np.full(len(r),zl+.03),.13)
        r=np.random.default_rng(seed); X=[]
        for a,b in rows:
            a,b=np.array(a),np.array(b); L=np.hypot(*(b-a)); u=(b-a)/L; n=np.array([-u[1],u[0]])
            for t in np.arange(.3,L,.62):
                for side in(-.45,.45):
                    if r.random()<.86: p=a+u*(t+r.normal(0,.08))+n*(side+r.normal(0,.07)); X.append(T((*p,zl-.05),r.uniform(0,6.3),s=r.uniform(.45,.75)))
        lay(S,X)
    for L in open_:
        q=cut(LineString(L),3.2); q=np.r_[q,np.asarray(L[-1:],float)]; parapet(w,q,np.full(len(q),z-.15),lev(q)+1.05)
    if pond:
        k=wet.buffer(.02); sheet(g,k,lambda V:np.full(len(V),z-.22),'water',5.,edge=6.); drop(g,wet.buffer(.35),z-.5,zl,'rawgranite')
        if not lite:
            r=np.random.default_rng(seed+1); e=LinearRing(ccw(np.array(pond,float))); lay(S,[T((*(np.array(e.interpolate(t).coords[0])+r.normal(0,.08,2)),z-.12),r.uniform(0,6.3),s=r.uniform(.45,.75)) for t in np.arange(0,e.length,.66)]); pads(S,wet,z-.19,r)
def pads(S,wet,z,r):
    """water lilies in drifts, and a belt of iris across the pond"""
    for v in range(3):
        m=M()
        for i in range(9):
            a=i*2.4+r.random(); q=1.1*((i+.5)/9)**.5; s=r.uniform(.14,.30); b=np.arange(9)/10*2*np.pi+r.random()*6; c=np.array([np.cos(a)*q,np.sin(a)*q,.005+.004*i]); m.add(np.r_[[c],np.c_[c[0]+np.cos(b)*s,c[1]+np.sin(b)*s,np.full(9,c[2])]],[[0,1+j,2+j] for j in range(8)],None,I['lotuspad'],r.uniform(.1,1),True)
        S.lib[f'ddplily{v}']=('m',m)
    k=M()
    for i in range(26): a=r.uniform(0,6.28); q=.5*r.random()**.5; h=r.uniform(.55,1.05); c=np.array([np.cos(a)*q,np.sin(a)*q]); t=r.normal(0,.22,2); d=np.array([-np.sin(a),np.cos(a)])*.03; k.add(np.array([(*(c-d),0),(*(c+d),0),(*(c+t*.5+d*.7),h*.6),(*(c+t*.5-d*.7),h*.6),(*(c+t*1.3),h)]),[[0,1,2,3],[3,2,4],[3,2,1,0],[4,2,3]],None,I['fern'],r.uniform(.2,1))
    S.lib['ddpiris']=('m',k); belt=LineString([(170.1,165.4),(172.4,158.),(175.6,148.4)]).buffer(1.); x0,y0,x1,y1=wet.bounds; X=[[],[],[]]; Y=[]
    while sum(map(len,X))<62:
        p=np.array([r.uniform(x0,x1),r.uniform(y0,y1)]); 
        if wet.buffer(-1.3).difference(belt).contains(Point(p)) and np.sin(p[0]*1.1)+np.cos(p[1]*.8)>-.5: X[int(r.integers(3))].append(T((*p,z),r.uniform(0,6.3),s=r.uniform(.8,1.3)))
    while len(Y)<60:
        p=np.array([r.uniform(x0,x1),r.uniform(y0,y1)])
        if belt.intersection(wet.buffer(-.3)).contains(Point(p)): Y.append(T((*p,z-.08),r.uniform(0,6.3),s=r.uniform(.8,1.25)))
    for v in range(3): S.put(f'ddplily{v}',X[v])
    S.put('ddpiris',Y)
# ---------------------------------------------------------------- floodlight towers
def tower(lite):
    """tower of the old stadium: two white box legs, a tie and a closed panel between them, and a frame of round lamps over a walk"""
    m=M(); wt='cleanwhite'; h=4.1
    for s in(-1,1): box(m,(s*h,0,16.6),(1.05,.95,33.2),0,I[wt]); box(m,(s*h,0,.25),(1.7,1.6,.5),0,I['concrete' if 'concrete' in I else CAST])
    box(m,(0,0,21),(7.2,.62,.85),0,I[wt]); box(m,(0,0,7.3),(7.2,.22,13.6),0,I[wt]); box(m,(0,0,14.3),(7.2,.6,.5),0,I[wt]); box(m,(0,-.2,33.6),(14.4,2.3,.35),0,I[wt])
    for s in(-1,1): m.add(np.array([(s*3.4,-1.2,33.4),(s*7.2,-1.2,33.4),(s*3.4,-1.2,32.6),(s*3.4,.9,33.4),(s*7.2,.9,33.4),(s*3.4,.9,32.6)]),[[0,2,1],[3,4,5],[2,5,4,1]] if s>0 else [[0,1,2],[3,5,4],[2,1,4,5]],None,I[wt],.5)
    nx,nz=14,9; x=np.linspace(-6.9,6.9,nx); z=np.linspace(34.6,44.6,nz); b=lambda p,q,r_:tube(m,[p,q],r_,'tubegrey',4 if lite else 6,cap=False)
    for i in range(0,nx,2 if lite else 1): b((x[i],0,33.8),(x[i],0,45.2),.075)
    for k in z: b((-7.2,-.06,k-.38),(7.2,-.06,k-.38),.05); lite or b((-7.2,.55,k-.45),(7.2,.55,k-.45),.035)
    for s in(-1,1): [b((s*4.1,.0,33.5),(s*4.1,.85,40.),.09),b((s*4.1,.85,40.),(s*4.1,.05,45.),.07)]
    for i in x:
        for j,k in enumerate(z):
            if lite: m.add(np.array([(i-.34,-.3,k-.34),(i+.34,-.3,k-.34),(i+.34,-.22,k+.34),(i-.34,-.22,k+.34)]),[[0,1,2,3],[3,2,1,0]],None,I['whiteglass'],.5); continue
            t=np.arange(9)/8*2*np.pi; e=np.array([0,-.96,-.28]); u=np.array([1,0,0]); v=np.cross(u,e)*-1; c=np.array([i,-.16,k]); rg=lambda r_,d:c+e*d+np.cos(t)[:,None]*u*r_+np.sin(t)[:,None]*v*r_; grid(m,np.array([rg(.10,-.28),rg(.30,-.02),rg(.35,.16)]),I['tubegrey'],smooth=True,rnd=.5); q=rg(.33,.14)[:-1]; m.add(q,[list(range(8))],None,I['whiteglass'],.5); m.add(q,[list(range(8))[::-1]],None,I['whiteglass'],.5)
    if not lite:
        for s in(-1,1):
            [b((s*h+.25*a,.66,1.),(s*h+.25*a,.66,33.),.02) for a in(-1,1)]; [b((s*h-.25,.66,k),(s*h+.25,.66,k),.014) for k in np.arange(1.,33.,.6)]
        [b((-7.1,y,34.7),(7.1,y,34.7),.02) for y in(-1.3,.9)]
    return m
TOWERS=(((139.,214.),(-.42,-.90)),((187.,165.),(-.93,-.37)))
_c=lambda x,y,r,a,b,n=7,k=1.:[(x+r*np.cos(t),y+r*k*np.sin(t)) for t in np.radians(np.linspace(a,b,n))]
# strokes of the letters on the plinths, x-height .66, each with its width
INK={'D':(.62,[[(0,0),(0,1),(.25,1)]+_c(.25,.5,.37,90,-90,7,1.35)+[(0,0)]]),'H':(.62,[[(0,0),(0,1)],[(.62,0),(.62,1)],[(0,.5),(.62,.5)]]),'M':(.76,[[(0,0),(0,1),(.38,.25),(.76,1),(.76,0)]]),'S':(.5,[_c(.27,.74,.25,40,270,7)+_c(.24,.25,.25,90,-140,7)]),
 'a':(.46,[[(.46,0),(.46,.42)]+_c(.24,.42,.22,0,150,5),[(.46,.38),(.2,.38)]+_c(.2,.19,.19,90,270,5)+[(.46,.08)]]),'d':(.5,[[(.5,0),(.5,1)],_c(.25,.33,.25,0,360,10,1.3)]),'e':(.5,[[(0,.35),(.5,.35)]+_c(.25,.33,.25,0,320,9,1.3)]),'g':(.5,[[(.5,.66),(.5,-.1)]+_c(.25,-.1,.25,0,-150,5),_c(.25,.33,.25,0,360,10,1.3)]),
 'i':(.06,[[(.03,0),(.03,.66)],[(.03,.86),(.03,.95)]]),'l':(.06,[[(.03,0),(.03,1)]]),'m':(.78,[[(0,0),(0,.66)],[(0,.45)]+_c(.2,.46,.2,150,0,5)+[(.4,0)],[(.4,.45)]+_c(.59,.46,.19,150,0,5)+[(.78,0)]]),'n':(.46,[[(0,0),(0,.66)],[(0,.43)]+_c(.23,.43,.23,150,0,5)+[(.46,0)]]),'o':(.5,[_c(.25,.33,.25,0,360,10,1.3)]),
 'r':(.28,[[(0,0),(0,.66)],[(0,.42)]+_c(.2,.43,.22,160,70,4)]),'s':(.4,[_c(.2,.49,.17,30,270,6)+_c(.2,.16,.17,90,-150,6)]),'t':(.3,[[(.12,.9),(.12,.14)]+_c(.24,.14,.13,180,290,4),[(0,.66),(.3,.66)]]),'u':(.46,[[(0,.66),(0,.23)]+_c(.23,.23,.23,180,360,6),[(.46,.66),(.46,0)]]),'y':(.46,[[(0,.66),(.24,.02)],[(.46,.66),(.12,-.28)]])}
def script(g,text,x1,z,h,y,mat,w=.13):
    """line of small letters that ends at x1, flat on the plane y"""
    L=sum(INK[c][0]+.2 if c!=' ' else .42 for c in text)*h; x=x1-L
    for c in text:
        if c==' ': x+=.42*h; continue
        for P in INK[c][1]:
            for a,b in zip(P[:-1],P[1:]): a,b=(np.array([x+p[0]*h,z+p[1]*h]) for p in(a,b)); d=b-a; l=max(np.hypot(*d),1e-6); d/=l; n=np.array([-d[1],d[0]])*w*h/2; d=d*w*h*.3; g.add(np.array([(*q,y)for q in(a-d-n,b+d-n,b+d+n,a-d+n)])[:,[0,2,1]],[[0,1,2,3]],None,I[mat],.5)
        x+=(INK[c][0]+.2)*h
def sign(S,W,text,small,w):
    """name of a hall in standing letters on a dark plinth"""
    m=M(); box(m,(0,0,.17),(w,.55,.34),0,I['blackmetal']); n=len(text); e=.78; x0=-w/2+.35
    for i,c in enumerate(text): hangul(m,c,x0+e/2+i*e*.98,.36+e/2,e,0,'cleanwhite',.125)
    script(m,small,w/2-.1,.10,.17,-.285,'cleanwhite'); S.lib['ddpsign'+str(n)]=('m',m); S.put('ddpsign'+str(n),[W])
E4=np.eye(4)
def _gardens(lite):
    S=H.Scene(); g=S.g('floor'); w=S.g('walls'); h=S.g('halls')
    garden(S,g,w,G11,GROVE,PLOTS11,ROWS11,[(152.2,160),(153.6,154),(155.2,147.7),(161.2,142.2),(172.9,143.8),(190,148.6)],lite,21,open_=[[(184,164.5),(188.2,154.4),(190.6,139.3),(189.4,129.5),(185.6,119),(184.9,117.4)][::-1],[(184,164.5),(177.5,171.5),(174.6,170.6)],[(151.4,159.4),(150.5,162.5),(146,164.2),(137.5,162.5),(131.5,154.4),(132,146),(136,140),(142.7,137),(145.5,132.5),(143.8,124),(148,118.5),(158,117.4),(161.4,116.8)]],pond=POND)
    garden(S,g,w,G13,YARD,PLOTS13,ROWS13,[(177.5,42),(176.5,52),(175.,61),(182.5,68),(189,72)],lite,33,open_=[[(154.8,85.6),(153.4,84.4),(153.4,78),(157,64),(162.3,50.9)],[(167.5,41),(171,39.5),(177.5,42.5),(189,47),(192.6,52),(191.5,60),(186,70),(178.6,82.5)]])
    a,b,z=slope(g,[(150.4,84.),(150.3,77.4),(153.9,63.2),(160.2,47.2),(167.3,40.8)],[(153.3,84.3),(153.3,78),(156.9,64),(162.2,51),(164.6,48.2)],(1.05,.6,-.1,-.7,YARD),MOSAIC,n=8 if lite else 30); q=a; parapet(w,q,z-.15,lev(q)+1.05)
    t10=lambda P:np.interp((P-[140.,175.])@[.74,-.67],[0,5,11,30],[.9,2.7,4.1,4.3]); shell(h,H10,GROVE-.1,t10,1.9,.62,gaps=[((149.9,161.2),(161.4,160.6),1.45),((163.4,167.3),(174.8,171.2),1.2)],step=5. if lite else 2.3)
    shell(h,H12,GROVE-.1,lambda P:np.maximum(lev(P)+.95,3.1),1.3,.75,gaps=[((149.6,92.8),(158.6,105.),2.6),((183.6,116.6),(165.5,115.9),.9)],step=5. if lite else 2.5,roof=MOSAIC)
    t9=lambda P:np.interp(P[:,0],[88,93,101,112,134,145],[.8,1.5,3.6,4.7,4.6,2.9]); shell(h,np.array(big(PO(H9).difference(LineString(BANK).buffer(2.5,cap_style='flat')).buffer(-.8).buffer(.8)).simplify(.15).exterior.coords)[:-1],-1.2,t9,2.6,.55,gaps=[((116.,221.4),(131,212.2),2.3),((112.,187.9),(127.,191.2),1.9)],step=5. if lite else 2.5)
    S.lib['ddptower']=('m',tower(lite)); S.put('ddptower',[T((*p,float(lev([p])[0])),np.arctan2(d[0],-d[1])) for p,d in TOWERS])
    if not lite:
        for p,d,t,l,k in(((143.2,166.6),(-.74,-.67),'동대문운동장기념관','Dongdaemun Stadium Memorial',8.2),((142.,128.),(-.98,.12),'동대문역사관','Dongdaemun History Museum',5.9)): sign(S,T((*p,float(lev([p])[0])),np.arctan2(d[0],-d[1])),t,l,k)
        m=M(); t='동대문운동장기념관'; e=.40
        for i,c in enumerate(t): hangul(m,c,(i-(len(t)-1)/2)*e*.98,0,e,-.02,'cleanwhite',.05)
        S.lib['ddpname']=('m',m); S.put('ddpname',[T((154.65+.406*.34,157.5+.914*.34,-.1),np.arctan2(-.406,.914))])
    return S
def ddpgardens(): return centred((165.,120.),_gardens(True),_gardens(False),[pt('relicgarden',158,123,GROVE+.6,(0,0,1.)),pt('lotuspond',169,156,GROVE+.3,(0,0,1.)),pt('stadiumhall',152,163,.6,(-.7,-.7,0)),pt('floodtower',139,213.4,27,(-.4,-.9,0))])
MAKE=dict(ddpgardens=ddpgardens)
