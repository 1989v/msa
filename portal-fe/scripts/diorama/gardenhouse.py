"""Houses and retreats of a garden village in the south: a low edge of rough stones filled with beaten earth, round brown posts that carry the eaves without brackets, white walls in a grid of timber, lattice doors behind a narrow floor, a raised corner room with a railing, a small room in the middle of an open floor, and a pavilion whose floor runs out past its posts.
Bays, heights and the order of the walls are read from photographs, outlines come from the map.
x right, y back, z up, metres; the front looks to -y and z=0 is the yard. Makers return (far, near, parts)."""
import copy,numpy as np, hanok as H
from kit import *
from parts import I
from masonry import pt
from cheongnam import rod
STONES=('creamstone','rawgranite','palestone','rawgranite','stone','creamstone','fieldstone')
def side(a,b):
    """frame along a wall from a to b whose outer face looks to -y, and the length of the wall"""
    a,b=np.array(a,float),np.array(b,float); D=b-a; L=np.linalg.norm(D); D/=L; return frame((*a,0),(*D,0),(-D[1],D[0],0),(0,0,1)),L
def coursed(S,key,l,h,rows,seed,mats,size):
    """a length of low wall, one or two courses of split stones with knocked-off corners; its face lies at y=0 and looks to -y, the tops are closed"""
    m=M(); R=np.random.default_rng(seed); k=np.linspace(0,1,rows+1)**.92*h; k[0]=-.45
    for j in range(rows):
        u=0.
        while u<l-.01:
            v=u+R.uniform(*size)*(1.14 if j==0 else 1.); v=l if l-v<size[0]*.8 else v; a,b=k[j],k[j+1]+(R.uniform(-.035,.03) if j==rows-1 else 0); w,t=v-u,b-a; c=np.array([(u+v)/2,(a+b)/2]); e=R.uniform(.05,.11)+(.05 if j==0 else 0); i=min(.10,w*.2); q=np.array([(-w/2+i*R.uniform(.5,1.5),-t/2),(w/2-i*R.uniform(.5,1.5),-t/2),(w/2,-t/2+i*R.uniform(.3,1.)),(w/2,t/2-i*R.uniform(.3,1.)),(w/2-i*R.uniform(.3,1.4),t/2),(-w/2+i*R.uniform(.3,1.4),t/2),(-w/2,t/2-i*R.uniform(.3,1.)),(-w/2,-t/2+i*R.uniform(.3,1.))])*[1-.018/w,1-.02/t]; n=8; tilt=R.normal(size=2)*.05; f=q*[1-.11/w,1-.10/min(t,.5)]
            V=np.r_[np.c_[q[:,0]+c[0],np.full(n,.06),q[:,1]+c[1]],np.c_[q[:,0]*.99+c[0],np.full(n,-e*.5),q[:,1]*.985+c[1]],np.c_[f[:,0]+c[0],-e-f@tilt,f[:,1]+c[1]]]; mt=I[mats[R.integers(len(mats))]]; r=R.random()
            m.add(V,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i,n+(i+1)%n,2*n+(i+1)%n,2*n+i] for i in range(n)]+[list(range(2*n,3*n))],None,mt,r)
            if j==rows-1: y=.30; m.add(np.array([(u+.01,-.02,b-.008),(v-.01,-.02,b-.008),(v-.01,y,b-.012),(u+.01,y,b-.012)]),[[0,1,2,3]],None,mt,r)
            u=v
    m.add(np.array([(0,.03,-.45),(l,.03,-.45),(l,.03,h-.05),(0,.03,h-.05)]),[[0,1,2,3]],None,I['mud'],.25); S.lib[key]=('m',m)
def stonebase(S,x0,x1,y0,y1,h,fine,courses=2,seed=3,mats=STONES,earth='grovepath',steps=(),size=(.30,.74)):
    """low platform: courses of split stones of every length, beaten earth on top. steps: [x, width, depth, height] of long stones laid in front of it"""
    g=S.g('b'); R=np.random.default_rng(seed); K=3.4; fine and [coursed(S,f'course{seed}-{i}',K,h,courses,seed*7+i,mats,size) for i in range(4)]
    for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        W,L=side(a,b)
        if not fine: box(g,(L/2,.14,h/2-.25),(L,.28,h+.48),0,I[mats[0]],.5,T=W); continue
        n=max(1,int(round(L/K))); [S.put(f'course{seed}-{R.integers(4)}',[W@T((L*i/n,0,0),s=(L/n/K,1,1))]) for i in range(n)]
    X,Y=np.linspace(x0+.26,x1-.26,9 if fine else 2),np.linspace(y0+.26,y1-.26,7 if fine else 2); P=np.array([[(x,y,h-.03+(R.uniform(-.014,.014) if fine else 0)) for y in Y] for x in X]); grid(g,P,I[earth],flip=True)
    for x,w,d,t in steps: box(g,(x,y0-d/2+.04,t/2-.1),(w,d,t+.2),0,I['stone'],.5,jit=.03 if fine else 0)
def leaf(S,wood='hanokwood'):
    """door leaf of thin upright bars crossed by three groups of bars, one by one metre, grey paper behind"""
    m=M(); f=.055; q=lambda x0,x1,z0,z1,y,k,r:m.add(np.array([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],float),[[0,1,2,3]],None,I[k],r); q(0,1,0,1,-.004,'umber' if wood=='agedgrey' else 'agedgrey',.55)
    for x in np.linspace(f,1-f,12)[1:-1]: q(x-.016,x+.016,f,1-f,-.012,wood,.3)
    for c,n in((.13,5),(.50,6),(.87,5)): [q(f,1-f,z-.0075,z+.0075,-.014,wood,.3) for z in c+(np.arange(n)-(n-1)/2)*.032]
    for a in((0,f,0,1),(1-f,1,0,1),(0,1,0,f*.7),(0,1,1-f*.7,1)): q(*a,-.022,wood,.5)
    S.lib[f'barleaf{wood}']=('m',m)
def wall(S,a,b,kind,zb,zf,zt,fine,wood='hanokwood',fill='cleanwhite',r=.17):
    """one bay between two posts. zb: ground under it, zf: floor of the room, zt: underside of the beam. kind: window, door, panel, plank, open (leaves folded back from a dark room), room (doors in a wall of boards)"""
    g=S.g('b'); W,L=side(a,b); u0,u1=r,L-r; l=u1-u0; c=L/2; w=I[wood]
    def bar(x0,x1,z0,z1,d=.12,o=0.,m=None,k=.5): x1-x0>.01 and z1-z0>.01 and box(g,((x0+x1)/2,-o,(z0+z1)/2),(x1-x0,d,z1-z0),0,w if m is None else I[m],k,T=W)
    def leaves(x0,x1,z0,z1,n,low=0.):
        """n door leaves side by side, boarded up to the height low"""
        e=(x1-x0)/n
        for i in range(n):
            p=x0+i*e
            if low: bar(p+.01,p+e-.01,z0,z0+low,.05,.0); fine and bar(p+.09,p+e-.09,z0+.09,z0+low-.07,.05,.014,k=.25)
            if fine: S.put(f'barleaf{wood}',[W@frame((p+.008,-.02,z0+low),(e-.016,0,0),(0,1,0),(0,0,z1-z0-low))])
            else: bar(p+.03,p+e-.03,z0+low+.03,z1-.03,.03,.0,'paper'); bar(p,p+.03,z0+low,z1,.05,.01)
    raised=zf-zb>.16
    if kind!='open' or raised: bar(u0,u1,zb-.1,zf,.10,-.02,fill if raised else wood)
    bar(u0-.04,u1+.04,zf-.07,zf+.07,.17); bar(u0-.04,u1+.04,zt-.13,zt+.02,.15); z0,z1=zf+.07,zt-.13
    if kind=='open':
        bar(u0,u1,z0,z1,.04,-.30,'dark'); q=l*.27; hd=z1-.34; bar(u0,u1,hd-.05,hd+.05,.13); n=3
        for i in range(n): x=u0+l*i/n; bar(x+.03,x+l/n-.03,hd+.07,z1-.02,.03,.0,'paper'); fine and [bar(t_-.008,t_+.008,hd+.07,z1-.02,.05,.01) for t_ in np.linspace(x+.03,x+l/n-.03,7)[1:-1]]; bar(x-.03,x+.03,hd,z1,.11)
        for p in(u0,u1-q): bar(p,p+q,z0+.03,hd-.07,.05,.06,'cleanwhite'); bar(p,p+q,z0+.0,z0+.07,.06,.065); bar(p,p+q,hd-.12,hd-.06,.06,.065); [bar(t_-.025,t_+.025,z0,hd-.06,.06,.065) for t_ in(p+.025,p+q-.025)]
        return
    if kind in('plank','room'):
        n=max(2,int(l/.32)); R=np.random.default_rng(int(l*100)); [bar(u0+l*i/n+.006,u0+l*(i+1)/n-.006,z0,z1,.05,-.02,k=R.uniform(.25,.7)) for i in range(n)]
        if kind=='room': o=min(1.5,l*.62); hd=z1-.16; bar(c-o/2-.09,c-o/2,z0,z1,.14); bar(c+o/2,c+o/2+.09,z0,z1,.14); bar(c-o/2,c+o/2,hd,hd+.09,.14); leaves(c-o/2,c+o/2,z0+.02,hd,2,(hd-z0)*.25)
        return
    bar(u0,u1,z0,z1,.07,-.025,fill); mid=(z0+z1)/2
    if kind=='panel':
        n=max(1,int(round(l/1.5))); [bar(u0+l*i/n-.05,u0+l*i/n+.05,z0,z1,.13) for i in range(0,n+1)]; bar(u0,u1,mid-.05,mid+.05,.12); return
    o=min(1.16 if kind=='window' else 1.24,l*.52); s=zf+.36 if kind=='window' else z0; hd=z1-.04 if kind=='window' else z1-.36
    if kind=='window':
        bar(u0,u1,z0,s-.05,.09,.0); bar(u0,u1,s-.05,s+.05,.14); n=max(3,int(round(l/.62))); fine and [bar(u0+l*i/n+.05,u0+l*(i+1)/n-.05,z0+.05,s-.10,.05,.035,k=.3) for i in range(n)]; mid=(s+z1)/2
    for x in(c-o/2-.05,c+o/2+.05): bar(x-.05,x+.05,s,z1,.14)
    for x in(u0+.04,u1-.04): bar(x-.045,x+.045,s,z1,.12)
    bar(u0,c-o/2,mid-.05,mid+.05,.12); bar(c+o/2,u1,mid-.05,mid+.05,.12)
    if kind=='door': bar(c-o/2,c+o/2,hd,hd+.09,.14); bar(c-o/2,c+o/2,hd+.09,z1,.03,.0,'paper'); fine and [bar(x-.009,x+.009,hd+.09,z1,.05,.01) for x in np.linspace(c-o/2,c+o/2,13)[1:-1]]; leaves(c-o/2,c+o/2,s+.02,hd,2,.34)
    else: leaves(c-o/2,c+o/2,s+.05,hd,2)
def boards(S,x0,x1,y0,y1,z,wood,fine,along=True,edge=.20,w=.30):
    """a raised floor: boards between the edge beams, dark underneath"""
    g=S.g('b'); m=I[wood]; R=np.random.default_rng(int(abs(x0*7+y0*13)*10)%999)
    a,b=(x0,x1) if along else (y0,y1); n=max(1,int(round((b-a)/w))) if fine else 1; c=np.linspace(a,b,n+1)
    for p,q in zip(c[:-1],c[1:]): e=.006 if fine else 0; k=R.uniform(.3,.7); box(g,((p+q)/2,(y0+y1)/2,z-.03),(q-p-e,y1-y0,.06),0,m,k) if along else box(g,((x0+x1)/2,(p+q)/2,z-.03),(x1-x0,q-p-e,.06),0,m,k)
    for y in(y0,y1): box(g,((x0+x1)/2,y,z-edge/2+.01),(x1-x0+.1,.14,edge),0,m,.45)
    for x in(x0,x1): box(g,(x,(y0+y1)/2,z-edge/2+.01),(.14,y1-y0+.1,edge),0,m,.45)
def fretrail(S,a,b,z,wood,fine,h=.60):
    """low railing of straight bars: short panels with a hanging frame between the posts, the rails run on past the corners. Outer face: -y of a to b"""
    g=S.g('b'); W,L=side(a,b); m=I[wood]; bar=lambda x0,x1,z0,z1,d=.06,o=0.:box(g,((x0+x1)/2,-o,z+(z0+z1)/2),(x1-x0,d,z1-z0),0,m,.5,T=W); bar(-.16,L+.16,h-.075,h,.085); bar(-.05,L+.05,.0,.07,.08); n=max(2,int(round(L/.92))); t=np.linspace(0,L,n+1)
    for x in t: bar(x-.045,x+.045,0,h+(.10 if x in(t[0],t[-1]) else 0),.10)
    if fine:
        for p,q in zip(t[:-1],t[1:]): c=(p+q)/2; w=(q-p)*.30; bar(p,q,h*.66,h*.66+.045,.045); bar(c-w,c+w,h*.30,h*.30+.045,.045); [bar(x-.022,x+.022,h*.30,h*.66,.045) for x in(c-w,c+w)]; [bar(x-.022,x+.022,h*.66,h-.07,.045) for x in(c-w*1.5,c,c+w*1.5)]; bar(p,c-w,h*.42,h*.42+.04,.045); bar(c+w,q,h*.42,h*.42+.04,.045)
def limeends(S):
    """white mortar under the end tiles of every ridge"""
    k=next((k for k in S.inst if k.startswith('mangwa')),None)
    if k is None: return
    m=M(); a=np.linspace(0,np.pi,6); q=np.r_[np.c_[np.cos(a)*.155,np.sin(a)*.10+.0],[(-.15,-.30),(.15,-.30)]]; extrude(m,q,.16,I['cleanwhite'],T=T((0,.045,-.08),rx=-.10),rnd=.5); S.lib['limeend']=('m',m); S.put('limeend',np.concatenate([np.asarray(x) for x in S.inst[k]]))
def shell(spec,wood,gable=None):
    """roof and posts of an ordinary house: its timber in one tone, the boards of the gables in another"""
    import landmarks as LM
    F,N,P=LM.hall(dict(paint='plain',podium=False,steps=0,stair=0,bare=True,**spec))
    for S in(F,N):
        for k,m in S.m.items(): m.mat=[(I[gable or wood] if k=='gable' else I[wood]) if a==I['pine'] else a for a in m.mat]
        for k in list(S.lib):   # members in another tone go by another name, other buildings keep theirs
            if S.lib[k][0]=='m': q=copy.copy(S.lib[k][1]); q.mat=[I[wood] if a==I['pine'] else a for a in q.mat]; S.lib[f'{k}~{wood}']=('m',q)
        for k in list(S.inst):
            if f'{k}~{wood}' in S.lib: S.inst[f'{k}~{wood}']=S.inst.pop(k)
        limeends(S)
    return F,N,[p for p in P if p[0] not in('ikgong','daecheong')]
def post_lines(w,d,along,across): return np.r_[0,np.cumsum(along)]-w/2,np.r_[0,np.cumsum(across)]-d/2
def gardenhouse(along,across,walls,floors=(),raised=None,col=2.95,base=.5,over=1.5,roof='pal',floor=.48,wood='hanokwood',fill='cleanwhite',edge=(1.0,.75,.75),courses=2,steps=(),stones=(),board='',deck=None,mats=STONES,earth='grovepath',seed=3,pitch=.78,smoke=False):
    """a house. along, across: widths of the bays from the left and from the front. walls: [i, j, k, l, kind] from one crossing of the post lines to the next, the outside on the right of the way. floors: [i, j, k, l] boarded between four crossings. raised: dict(at=[i, j, k, l], z=height of its floor, rail=sides 'flrb' with a railing) for the corner room that stands on high posts. edge: how far the platform runs out past the posts at the front, the sides and the back. steps: stones before the platform, stones: [x, y, length] before the floor; deck: [x0, x1, depth, height] of a low stage in the yard"""
    w,d=float(sum(along)),float(sum(across)); X,Y=post_lines(w,d,along,across); r=.155; F,N,P=shell(dict(w=w,d=d,nx=len(along),ny=len(across),along=tuple(along),across=tuple(across),roof=roof,col=col,base=base,over=over,cr=r,front='O'*len(along),back='O'*len(along),side='O'*len(across),pitch=pitch),wood); zf=base+floor; zt=base+col-.20
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); fine and leaf(S,wood); stonebase(S,-w/2-edge[1],w/2+edge[1],-d/2-edge[0],d/2+edge[2],base,fine,courses,seed,mats,earth,steps)
        for i,j,k,l,kind,*z in walls:
            zz=z[0] if z else 0.; wall(S,(X[i],Y[j]),(X[k],Y[l]),kind,base,zf+zz,zt,fine,wood,fill,r)
            for x,y in((X[i],Y[j]),(X[k],Y[l])): 0<j<len(across) and j==l and lathe(g,[(r,base),(r*.95,zt)],8,I[wood],c=(x,y,0),cap=False)
        for i,j,k,l in floors: boards(S,X[i],X[k],Y[j]-.12 if j==0 else Y[j],Y[l],zf,wood,fine)
        if raised:
            i,j,k,l=raised['at']; z=base+raised['z']; o=.30; x0,x1=X[i]-(.06 if i else o),X[k]+(o if k==len(along) else .06); y0,y1=Y[j]-o,Y[l]; boards(S,x0,x1,y0,y1,z,wood,fine,edge=.34); R='frb' if 'rail' not in raised else raised['rail']
            if 'f' in R: fretrail(S,(x0,y0),(x1,y0),z,wood,fine)
            if 'r' in R: fretrail(S,(x1,y0),(x1,y1),z,wood,fine)
            if 'l' in R: fretrail(S,(x0,Y[j]-.05),(x0,y0),z,wood,fine)
        for x,y,l in stones: box(g,(x,y,base+.10),(l,.36,.22),0,I['stone'],.6,jit=.03)
        if smoke:   # the mouth of the under-floor fire and the reed screen that hides the firewood
            i,j,k,l=raised['at']; c=(X[i]+X[k])/2; y=Y[l]-.10; a=np.linspace(0,np.pi,9); extrude(g,np.r_[np.c_[c+.1+np.cos(a)*.24,base+.02+np.sin(a)*.24]],.10,I['dark'],T=T((0,y,0)),rnd=.5); extrude(g,np.r_[np.c_[c+.1+np.cos(a)*.32,base+.0+np.sin(a)*.32]],.08,I['mud'],T=T((0,y+.02,0)),rnd=.6); box(g,(X[i]+.62,Y[l]-.5,base+.42),(.62,.05,.84),0,I['honeypanel'],.6); fine and [box(g,(X[i]+.34+t*.07,Y[l]-.535,base+.42),(.05,.03,.84),0,I['honeypanel'],.3+.4*(t%2)) for t in range(9)]
        if deck:
            a,b,t,z=deck; boards(S,a,b,-d/2-edge[0]-t,-d/2-edge[0]+.1,z,'deckwood',fine,edge=.18,w=.24); n=max(2,int(round((b-a)/1.25))); R=np.random.default_rng(5)
            for i in range(n+1):
                for q in((.08,t-.10) if fine else (.08,)): x=a+(b-a)*i/n; y=-d/2-edge[0]-t+q; box(g,(x,y,z/2-.06),(.15,.15,z-.06),0,I['agedwood'],.4); box(g,(x,y,.05),(.34,.30,.20),0,I['stone'],R.random(),jit=.04)
        if board:
            from hwaseong import board as plate
            plate(g,T((board[1],-d/2-.30,base+col-.02)),board[0],board[2],board[2]*.36,'blackmetal','cleanwhite','brownrail')
    if floors: i,j,k,l=floors[0]; P=P+[pt('toenmaru',(X[i]+X[k])/2,(Y[j]+Y[l])/2,zf+.1)]
    if raised: i,j,k,l=raised['at']; P=P+[pt('numaru',(X[i]+X[k])/2,Y[j]-.2,base+raised['z']+.4)]
    return F,N,P+[pt('rubblebase',-w/4,-d/2-edge[0],base*.6)]
def retreat(along,across,room,col=2.55,base=.34,over=1.35,floor=.50,wood='hanokwood',gable='honeypanel',edge=1.25,doors='fr',pitch=.78,rails='',mats=STONES,seed=5,kinds=None):
    """a small pavilion with a room in it: posts all round that go down to the earth, a boarded floor between them and the room. room: [i, j, k, l] the crossings it takes up; doors: the sides with a pair of doors, the others are boarded"""
    w,d=float(sum(along)),float(sum(across)); X,Y=post_lines(w,d,along,across); r=.15; F,N,P=shell(dict(w=w,d=d,nx=len(along),ny=len(across),along=tuple(along),across=tuple(across),roof='pal',col=col,base=base,over=over,cr=r,front='O'*len(along),back='O'*len(along),side='O'*len(across),pitch=pitch),wood,gable); zf=base+floor; zt=base+col-.20; i,j,k,l=room
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); fine and leaf(S,wood); stonebase(S,-w/2-edge,w/2+edge,-d/2-edge,d/2+edge,base,fine,2 if base>.4 else 1,seed,mats,size=(.45,1.05))
        C=[(X[i],Y[j]),(X[k],Y[j]),(X[k],Y[l]),(X[i],Y[l])]
        for q,a,b in zip('frbl',C,C[1:]+C[:1]): (kinds or {}).get(q)!='none' and wall(S,a,b,(kinds or {}).get(q) or ('room' if q in doors else 'plank'),base,zf,zt,fine,wood,'cleanwhite',.10)
        for c in C: lathe(g,[(.12,base),(.115,zt)],8,I[wood],c=(*c,0),cap=False)
        for a,b,c,e in((X[0],X[-1],Y[0],Y[j]),(X[0],X[-1],Y[l],Y[-1]),(X[0],X[i],Y[j],Y[l]),(X[k],X[-1],Y[j],Y[l])): b-a>.2 and e-c>.2 and boards(S,a,b,c,e,zf,wood,fine,along=b-a>e-c)
        for q,a,b in(('f',(X[0],Y[0]),(X[-1],Y[0])),('r',(X[-1],Y[0]),(X[-1],Y[-1])),('b',(X[-1],Y[-1]),(X[0],Y[-1])),('l',(X[0],Y[-1]),(X[0],Y[0]))): q in rails and fretrail(S,a,b,zf,wood,fine,.42)
        box(g,((X[i]+X[k])/2,-d/2-.34,base+.09),(1.1,.38,.20),0,I['stone'],.5,jit=.03)
    return F,N,P+[pt('toenmaru',(X[k]+X[-1])/2,-d/2+.3,zf+.1),pt('rubblebase',-w/4,-d/2-edge,base*.6)]
def deckpavilion(along,across,col=3.45,floor=.62,base=.24,over=1.45,wood='freshpine',out=.72,text='',pitch=.80):
    """open pavilion of fresh pine on a low slab of concrete: the floor on its thick edge beam runs out past the posts, a railing on curved supports closes the back and the sides"""
    import landmarks as LM
    w,d=float(sum(along)),float(sum(across)); X,Y=post_lines(w,d,along,across); r=.17; F,N,P=shell(dict(w=w,d=d,nx=len(along),ny=len(across),along=tuple(along),across=tuple(across),roof='pal',col=col,base=base,over=over,cr=r,front='O'*len(along),back='O'*len(along),side='O'*len(across),pitch=pitch),wood); zf=base+floor; x,y=w/2+out,d/2+out; pst=np.array([(0,-.26),(.10,-.22),(.14,-.08),(.08,.10),(.07,.28),(.14,.46),(.23,.58),(.23,.67),(.10,.67),(.01,.50),(-.04,.28),(-.05,-.18)]); zt=base+col
    for S,fine in((F,False),(N,True)):
        g=S.g('b'); m=I[wood]; box(g,(0,0,base/2-.6),(2*x+1.5,2*y+1.5,base+1.2),0,I['concrete'],.5); boards(S,-x+.1,x-.1,-y+.1,y-.1,zf,wood,fine,edge=.2,w=.34)
        for a,b in(((-x,-y),(x,-y)),((x,-y),(x,y)),((x,y),(-x,y)),((-x,y),(-x,-y))): W,L=side(a,b); box(g,(L/2,.13,zf-.16),(L,.26,.36),0,m,.5,T=W)
        for u in X:   # joists on the posts
            box(g,(u,0,zf-.24),(.20,2*y-.3,.18),0,m,.4)
        for p,q in(((x,-y+.25),(x,y)),((x,y),(-x,y)),((-x,y),(-x,-y+.25))):
            W,L=side(p,q); n=max(3,int(round(L/.66)))
            if fine: e=M(); extrude(e,pst,.085,m,T=frame((0,0,0),(0,-1,0),(1,0,0),(0,0,1)),rnd=.5); S.lib['gyeja_c']=('m',e); S.put('gyeja_c',[W@T((L*i/n,.02,zf+.02)) for i in range(n+1)])
            a,b=(W@[-.15,-.17,zf+.72,1])[:3],(W@[L+.15,-.17,zf+.72,1])[:3]; rod(g,a,b,.045,wood,8 if fine else 5); box(g,(L/2,.03,zf+.30),(L,.05,.06),0,m,.5,T=W); box(g,(L/2,.03,zf+.12),(L,.05,.22),0,m,.35,T=W)
        arm=np.array([(.10,-.20),(.26,-.20),(.36,-.14),(.40,-.05),(.33,.00),(.44,.06),(.50,.15),(.44,.23),(.30,.30),(.26,.36),(.10,.38)])   # beaked arms of two steps, from the beam up to the round purlin
        for a,b,at in((((-w/2,-d/2),(w/2,-d/2),X+w/2)),((w/2,-d/2),(w/2,d/2),Y+d/2),((w/2,d/2),(-w/2,d/2),w/2-X),((-w/2,d/2),(-w/2,-d/2),d/2-Y)):
            W,L=side(a,b)
            for u in at:
                if fine: extrude(g,arm,.13,m,T=W@frame((u,0,zt),(0,-1,0),(1,0,0),(0,0,1)),rnd=.5); box(g,(u,-.07,zt-.02),(.56,.10,.11),0,m,.45,T=W); box(g,(u,-.10,zt+.10),(.40,.10,.10),0,m,.5,T=W)
                else: box(g,(u,-.24,zt+.08),(.13,.44,.5),0,m,.5,T=W)
            box(g,(L/2,-.05,zt+.045),(L,.10,.085),0,I['umber'],.2,T=W); box(g,(L/2,-.06,zt+.15),(L+.3,.13,.125),0,m,.55,T=W); q=[(W@[x,-.03,zt+.30,1])[:3] for x in(-.3,L+.3)]; rod(g,*q,.135,wood,10 if fine else 5)
            if fine: n=max(2,int(round(L/.62))); [box(g,(L*(i+.5)/n,-.09,zt+.045),(.17,.09,.085),0,m,.6,T=W) for i in range(n)]
        if text and fine:
            from bamboogrove import hangul
            W=T((0,-d/2-.24,zt+.02),rx=.16); e=M(); box(e,(0,0,0),(1.25,.05,.40),0,I['hanokwood'],.4); [hangul(e,c,(i-(len(text)-1)/2)*.34,0,.26,-.03,'umberboard',.03) for i,c in enumerate(text)]; g.merge(e,W)
    return F,N,P+[pt('gyeja',x+.1,0,zf+.5)]
MAKE=dict(gardenhouse=gardenhouse,retreat=retreat,deckpavilion=deckpavilion)
