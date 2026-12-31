"""Hanok villages: houses of a few sizes that share fully built models, walls and gates along the streets, small trees in the yards."""
import numpy as np, cv2
from shapely import prepare, shortest_line, STRtree
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union, linemerge
import hanok as H
from land import W_ as ROADS
W_=dict(ROADS,lane=4.2)
def house(w,d,thatch=False,gable=False):
    """name and hall for a roof plan. Sizes go down to a step, so houses of one size share one model"""
    w=round(max(3.,int((w+.5)/1.2)*1.2),1); d=round(float(np.clip(int((d+.35)/.9)*.9,2.7,11.7)),1); gable=not thatch and (gable or d<4.4 or w>2.6*d); r=np.random.default_rng(int(w*10)*4000+int(d*10)*2+gable)
    ov=.6 if d<3.5 else .9 if d<5.3 else 1.05; cw,cd=w-2*ov,d-2*ov; nx,ny=max(1,round(cw/2.45)),max(1,round(cd/2.45)); pick=lambda n,l,p:''.join(r.choice(list(l),n,p=p))
    f=list(pick(nx,'DNW',(.72,.18,.10))); f[nx//2]='D'; h=H.Hall(cw,cd,nx,ny,roof='cho' if thatch else 'mat' if gable else 'pal',over=ov,col=round(2.2+d*.035,2),base=.3 if thatch or d<5 else .42,paint='plain',bare=True,front=''.join(f),back=pick(nx,'NWD',(.5,.4,.1)),side=pick(ny,'NW',(.45,.55)))
    return f"home-{round(w*10)}x{round(d*10)}{'t' if thatch else 'g' if gable else ''}",h
def gate():
    """street gate: one bay of plank doors under a small tiled roof"""
    return 'home-gate',H.Hall(2.1,1.15,1,1,roof='mat',over=.62,col=2.15,base=.12,paint='plain',bare=True,front='G',back='O',side='W',stair=0)
def joined(ws):
    """wings of one house as [x, y, length, depth, angle, gabled]: a wing standing across the main range runs on to its ridge, so the two roofs meet in a valley"""
    x,y,w,d,a=ws[0]; m=np.array([x,y]); u=np.array([np.cos(a),np.sin(a)]); n=np.array([-u[1],u[0]]); out=[[x,y,w,d,a,False]]
    for x,y,l,e,b in ws[1:]:
        c=np.array([x,y]); done=False
        for L,D,t in((l,e,b),(e,l,b+np.pi/2)):
            v=np.array([np.cos(t),np.sin(t)]); 
            if abs(v@n)<.9: continue
            s=((m-c)@n)/(v@n); foot=c+v*s
            if abs(abs(s)-L/2-d/2)<1.2 and abs((foot-m)@u)<w/2 and D<=d*1.25: end=c-v*np.sign(s)*L/2; q=foot-v*np.sign(s)*.25; k=(end+q)/2; out.append([*k,float(np.hypot(*(q-end))),min(D,d),t,True]); done=True; break
        if not done: out.append([x,y,l,e,b,False])
    return out
def streets(paths): return [(p['kind'],LineString(q)) for p in paths if p['kind'] in W_ for q in[np.asarray(p['line'],float).reshape(-1,2)*[1,-1]] if len(q)>1]
def look(c,w,d,a,ways,side):
    """angle of a house: its front to the street beside it, else to the given side. A nearly square one may turn a quarter"""
    best=None
    for k in range(4) if w<1.15*d else (0,2):
        t=a+k*np.pi/2; f=np.array([np.sin(t),-np.cos(t)]); p=np.array(c)+f*d/2; hit=LineString([p,p+f*8]).intersection(ways); s=8. if hit.is_empty else Point(p).distance(hit); s+=.4*(1-f@np.array([np.cos(np.radians(side)),np.sin(np.radians(side))])) + (.8 if k%2 else 0)
        if best is None or s<best[0]: best=(s,t)
    return best[1]
def walks(widths,paths):
    """pavements on both sides of the streets named by id: the outline of each street with its pavements"""
    return [np.array(LineString(np.asarray(p['line'],float).reshape(-1,2)*[1,-1]).buffer(W_[p['kind']]/2+widths[p['osm']],cap_style='flat',join_style='mitre').exterior.coords) for p in paths if p['osm'] in widths and p['kind'] in W_]
def tie(lines,quads,drawn,way,gates,reach=11.):
    """plot walls run on: a free end goes to the nearest house or other wall on its side of the street. What still stands alone is left out"""
    B=[Polygon(q).buffer(-.25) for q in quads]; G=[Point(g[:2]).buffer(1.6) for g in gates]; L=[np.asarray(l,float) for l in lines]; way=way.buffer(-.12); prepare(way); D=[LineString(l) for l in drawn]; out=[]
    for i,l in enumerate(L):
        own=LineString(l); near=[g for g in [*B,*D,*[LineString(k) for j,k in enumerate(L) if j!=i]] if g.distance(own)<reach]; ends=[]
        for p,q in((l[0],l[1]),(l[-1],l[-2])):
            P_=Point(p)
            if any(g.contains(P_) for g in G) or any(g.distance(P_)<.45 for g in near): ends.append(True); continue
            best=None
            for g in near:
                e=g.boundary if g.geom_type=='Polygon' else g; t=e.interpolate(e.project(P_)); s=LineString([P_,t]); k=s.length*(1. if np.dot(np.array([t.x,t.y])-p,p-q)>-.2*s.length else 1.8)
                if s.length<reach and s.intersection(way).length<.3 and (best is None or k<best[0]) and s.intersection(own.buffer(.9)).length<1.6: best=(k,[t.x,t.y])
            ends.append(best[1] if best else False)
        if not any(ends) or (not all(ends) and own.length<6): continue
        l=l if ends[0] in(True,False) else np.vstack([ends[0],l]); l=l if ends[1] in(True,False) else np.vstack([l,ends[1]]); out.append(l)
    return out
def plots(quads,paths,zones,walks={},walls=(),seed=5,open_=(),drawn=None,reach=11.):
    """street sides where a plot lies open between its houses: ([wall lines], [(x, y, angle) of gates], [trees in the yards]). drawn: walls of the map, which are not doubled and to which the new ones run on"""
    r=np.random.default_rng(seed); W=streets(paths); Z=unary_union([Polygon(z) for z in zones]).buffer(0).difference(unary_union([Polygon(z).buffer(0) for z in open_])); way=unary_union([LineString(np.asarray(p['line'],float).reshape(-1,2)*[1,-1]).buffer(W_[p['kind']]/2+walks.get(p['osm'],.8),cap_style='flat',join_style='mitre') for p in paths if p['kind'] in W_ and len(p['line'])>3]); mid=unary_union([l for _,l in W]); foot=[LineString(q).buffer(1.3) for p in paths if p['kind'] not in W_ for q in[np.asarray(p['line'],float).reshape(-1,2)*[1,-1]] if len(q)>1]+[LineString(q).buffer(2.5) for q in walls]
    B=unary_union([Polygon(q).buffer(0) for q in quads]); prepare(B); prepare(way); wide=drawn is not None and reach>12.2; core=way.buffer(-.25); e=way.boundary.intersection(Z).difference(unary_union([B.buffer(.3),*foot,*[LineString(l).buffer(2.6) for l in drawn or ()]])); e=[g for g in getattr(e,'geoms',[e]) if g.geom_type=='LineString']; e=linemerge(e) if len(e)>1 else e[0] if e else LineString(); lines=[]; gates=[]
    for g in getattr(e,'geoms',[e]):
        n=int(g.length); 
        if g.length<2: continue
        s=np.linspace(0,g.length,max(2,n)+1); P=[g.interpolate(v) for v in s]; ok=np.array([B.distance(p)<(reach*.7 if wide else 8.5) and not (wide and shortest_line(p,B).intersection(core).length>.3) for p in P])
        for run in np.split(np.arange(len(s)),np.nonzero(np.diff(ok.astype(int)))[0]+1):
            if not ok[run[0]] or s[run[-1]]-s[run[0]]<2: continue
            a,b=s[run[0]],s[run[-1]]; m=int((b-a)//(28 if wide else 17)) or int(b-a>6.5); cuts=[a+(b-a)*(k+.5)/m for k in range(m)] if m else []; stops=[a]
            for c in cuts:
                p=g.interpolate(c); q=mid.interpolate(mid.project(p)); f=np.array([q.x-p.x,q.y-p.y]); t=np.array([g.interpolate(c+1).x-g.interpolate(c-1).x,g.interpolate(c+1).y-g.interpolate(c-1).y]); t/=np.hypot(*t)+1e-9
                if np.hypot(t[0],t[1])<.9: continue
                k=np.array([t[1],-t[0]]); k=k if k@f>0 else -k; gates.append((p.x,p.y,float(np.arctan2(k[1],k[0])+np.pi/2))); stops+=[c-1.15,c+1.15]
            stops.append(b)
            for u,v in zip(stops[::2],stops[1::2]):
                if v-u<.8: continue
                l=LineString([g.interpolate(w) for w in np.linspace(u,v,max(2,int(v-u)+1))]).simplify(.2); lines.append(np.array(l.coords))
    if drawn is not None: lines=tie(lines,quads,drawn,way,gates,reach); gates=[g for g in gates if any(LineString(l).distance(Point(g[:2]))<1.6 for l in lines)]
    trees=[]
    for q in quads:
        if Polygon(q).area<45 or r.random()<.35: continue
        o=Polygon(q).buffer(float(r.uniform(1.7,3.)),join_style='mitre').exterior
        for _ in range(7):
            p=o.interpolate(float(r.random()),normalized=True)
            if B.distance(p)>1.5 and way.distance(p)>1.1 and Z.contains(p) and all((p.x-t[0])**2+(p.y-t[1])**2>20 for t in trees): trees.append([p.x,p.y,'needleleaved' if r.random()<.3 else 'broadleaved',float(r.uniform(.32,.62))]); break
    return lines,gates,trees

def earth(lanes,quads,zones):
    """bare ground of a village on grass: the lanes, and the yards round the houses that run together"""
    Z=unary_union([Polygon(z) for z in zones]).buffer(0); B=unary_union([Polygon(q).buffer(4.2,join_style='round') for q in quads if Z.contains(Point(np.mean(q,0)))]).buffer(3).buffer(-3); L=unary_union([LineString(l).buffer(W_['lane']/2) for l in lanes]); e=unary_union([B,L]).simplify(.4)
    return [np.array(g.exterior.coords) for g in getattr(e,'geoms',[e])]

def closed(lines,quads,paths,gates,walks={},keep=(),reach=(11.,20.),gap=6.):
    """walls that all arrive somewhere: a free end runs on to a house, a gate or another wall of its side of the street, two ends that face each other over a doorway get a gate between them, and what still stops in the open is cut back.
    A gate stands only between two walls, or a wall and a house. keep: [(x, y, radius)] where nothing is added. Returns ([line or None for each given], [new lines], [gates])"""
    from shapely import STRtree
    way=unary_union([LineString(np.asarray(p['line'],float).reshape(-1,2)*[1,-1]).buffer(W_[p['kind']]/2+walks.get(p['osm'],.8)-.45,cap_style='flat',join_style='mitre') for p in paths if p['kind'] in W_ and len(p['line'])>3]); foot=unary_union([LineString(q).buffer(.6) for p in paths if p['kind'] not in W_ for q in[np.asarray(p['line'],float).reshape(-1,2)*[1,-1]] if len(q)>1]); no=unary_union([way,foot]); prepare(no)
    B=[Polygon(q).buffer(0) for q in quads]; T=STRtree(B); G=[tuple(g) for g in gates]; L=[LineString(l) for l in lines]; K=[Point(x,y).buffer(r) for x,y,r in keep]
    solid=lambda s,skip:any(k!=skip and B[k].intersection(s).length>.25 for k in T.query(s))
    def held(p,i): return L[i].is_ring or any(B[k].distance(p)<.4 for k in T.query(p.buffer(.4))) or any(np.hypot(g[0]-p.x,g[1]-p.y)<1.7 for g in G) or any(j!=i and g is not None and g.distance(p)<.45 for j,g in enumerate(L))
    ends=lambda:[(i,e) for i,l in enumerate(L) if l is not None for e in(0,-1) if not held(Point(l.coords[e]),i)]
    def lone(g):   # a gate with a wall on one side only
        u=np.array([np.cos(g[2]),np.sin(g[2])]); return not all(any(l is not None and l.distance(q)<.7 for l in L) or any(B[k].distance(q)<1. for k in T.query(q.buffer(1.))) for q in(Point(np.array(g[:2])+u*1.4),Point(np.array(g[:2])-u*1.4)))
    for turn in range(24):
        for R in reach:
            for i,e in ends():
                c=np.array(L[i].coords); p,q=(c[0],c[1]) if e==0 else (c[-1],c[-2]); P=Point(p); best=None
                if held(P,i) or any(k.contains(P) for k in K): continue
                for j,h in enumerate(L):   # a doorway: two free ends that face each other
                    if h is None or j==i: continue
                    for f in(0,-1):
                        t=np.array(h.coords[f]); s=float(np.hypot(*(t-p)))
                        if 2.<s<gap and not held(Point(t),j) and not no.intersects(LineString([p,t])) and not solid(LineString([p,t]),-1): best=best if best and best[0]<s*.5 else (s*.5,t,True)
                for k,g in [(k,B[k].boundary) for k in T.query(P.buffer(R))]+[(-1-j,h) for j,h in enumerate(L) if h is not None and j!=i and h.distance(P)<R]:
                    t=g.interpolate(g.project(P)); t=np.array([t.x,t.y]); s=float(np.hypot(*(t-p))); w=s*(1. if np.dot(t-p,p-q)>-.2*s*np.hypot(*(p-q)) else 1.8)
                    if s<R and (best is None or w<best[0]) and not no.intersects(LineString([p,t])) and LineString([p,t]).intersection(L[i].buffer(.9)).length<1.6 and not solid(LineString([p,t]),k): best=(w,t,False)
                if best is None: continue
                t=best[1]
                if best[2]:
                    m=(p+t)/2; u=(t-p)/np.hypot(*(t-p)); f=np.array([u[1],-u[0]]); w=way.boundary; z=w.interpolate(w.project(Point(m))); f=f if f@(np.array([z.x,z.y])-m)>0 else -f; G.append((m[0],m[1],float(np.arctan2(f[1],f[0])+np.pi/2))); L+=[LineString(a) for a in((p,m-u*1.15),(t,m+u*1.15)) if np.hypot(*(a[1]-a[0]))>.3]; continue
                L[i]=LineString(np.vstack([t,c]) if e==0 else np.vstack([c,t]))
        while True:   # what still stops in the open goes back to the last place where it met something
            E=ends()
            if not E: break
            i,e=E[0]; l=L[i] if e==-1 else LineString(np.array(L[i].coords)[::-1]); s=[v for v in np.arange(l.length-.5,1.5,-.4) if held(l.interpolate(v),i)]; L[i]=LineString([l.interpolate(v).coords[0] for v in np.linspace(0,s[0],max(2,int(s[0])+1))]).simplify(.1) if s else None
        n=len(G); G=[g for g in G if not lone(g)]
        if len(G)==n: break
    for i,l in enumerate(L):   # an outline is that of the eaves: the wall goes in beneath them to the wall of the house
        if l is None or l.is_ring: continue
        c=np.array(l.coords)
        for e,f in((0,1),(-1,-2)):
            d=c[e]-c[f]; d=d/(np.hypot(*d)+1e-9); P=Point(c[e])
            if any(B[k].distance(P)<.45 and B[k].contains(Point(c[e]+d*1.5)) for k in T.query(P.buffer(.45))): c[e]=c[e]+d*1.15
        L[i]=LineString(c)
    n=len(lines); return L[:n],[l for l in L[n:] if l is not None],G
def swept(quads,zones,out=3.4,close=2.2):
    """bare yards round the houses of a village that lies on grass: yards of houses close together run into one. Rings without holes"""
    Z=unary_union([Polygon(z) for z in zones]).buffer(0); g=unary_union([Polygon(q).buffer(out,join_style='round') for q in quads if Z.contains(Point(np.mean(q,0)))]).buffer(close).buffer(-close).simplify(.25); R=[]
    for p in getattr(g,'geoms',[g]):
        holes=[h for h in p.interiors if Polygon(h).area>40]; cuts=[LineString([(h.centroid.x,-1e4),(h.centroid.x,1e4)]).buffer(.02) for h in holes]; k=Polygon(p.exterior,holes).difference(unary_union(cuts)) if cuts else Polygon(p.exterior); R+=[np.array(v.exterior.coords) for v in getattr(k,'geoms',[k])]
    return R
HILL_WALLS=((0,.14),(1,.13),(2,.13),(3,.20),(4,.15),(5,.03),(6,.03),(7,.08),(8,.02),(10,.02),(11,.01),(12,.01),(13,.05),(15,.03),(16,.09))   # numbers of the painted walls in the shader; 16 is brick
HILL_SHEETS=((0,.44),(1,.18),(3,.12),(2,.05),(5,.13),(4,.03),(6,.05))
STOREY=2.65
def hillhouse(rows,rel,q,seed,tree,polys,own,ways,full=True,walls=HILL_WALLS,sheets=HILL_SHEETS,flat=.36,as_=None,gallery=False,most=9):
    """a small modern house of a village on a slope, drawn by hillside.ts from its outline. The door stands on the lane and sets the floor; storeys the slope hides have no openings there, nor have sides that touch a neighbour.
    Appends one record and returns (ring, bottom, top) for the light bake, or None when the outline is no house"""
    q=np.round(np.asarray(q,float)*10)/10; q=q[np.linalg.norm(q-np.roll(q,1,0),axis=1)>.25]; n=len(q)
    if n<3: return
    P=Polygon(q)
    if not P.is_valid or P.area<7: return
    if not P.exterior.is_ccw: q=q[::-1]
    r=np.random.default_rng(seed); pick=lambda T:int(r.choice([k for k,_ in T],p=np.array([w for _,w in T])/sum(w for _,w in T))); nx=np.roll(q,-1,0); L=np.linalg.norm(nx-q,axis=1); e=np.c_[(nx-q)[:,1],-(nx-q)[:,0]]/L[:,None]; m=(q+nx)/2; g=rel.at(q[:,0],q[:,1]); gm=rel.at(*(m+e*.7).T)
    party=[any(k!=own and polys[k].distance(LineString([q[i]*.8+nx[i]*.2,q[i]*.2+nx[i]*.8]))<.75 for k in tree.query(LineString([q[i],nx[i]]).buffer(.75))) for i in range(n)]
    open_=[i for i in range(n) if not party[i] and L[i]>1.5]; lane=lambda i:(ways.distance(Point(m[i]+e[i])) if ways is not None else 30.)+3.*(gm[i]-gm.min())-min(L[i],6.)*.5
    front=min(open_,key=lane) if open_ else int(np.argmax(L)); a=P.area; floor=gm[front]+.15; n_=int(1+(r.random()<np.clip((a-14)/55,.12,.75))+(a>75 and r.random()<.5)+(a>130 and r.random()<.6)); low=0
    while floor-g.min()>2.3 and low<2: floor-=STOREY; low+=1
    n_=as_[0]-low if as_ else min(n_,most); n_+=low; first=[min(n_-1,sum(max(gm[i],g[i],g[(i+1)%n])>floor+s*STOREY+.8 for s in range(n_))) for i in range(n)]; first[front]=min(low,n_-1)
    box=P.minimum_rotated_rectangle.area; roof=(0 if r.random()<.6 else 1) if a/box<.88 or r.random()<flat or a>150 else 2 if r.random()<.62 else 3
    code=as_[1] if as_ else roof|(pick(sheets) if roof>1 else 0 if r.random()<.66 else 9)<<3|pick(walls)<<7|int(gallery)<<12; d=np.round(q*10).astype(int)
    rows+=[8 if full else 9,n_,int(round(floor*10)),int(r.integers(1,30000)),code,n,*d[0],*np.diff(d,axis=0).ravel(),*[(0 if party[i] else 2 if i==front else 1)|first[i]<<2 for i in range(n)],*np.round(g*10).astype(int)]
    return q,float(g.min())-.6,float(floor+n_*STOREY+.45)
def rects(q,least=5.,join=.7):
    """rectangles that make up a rectilinear outline, the largest first: [centre, axis, half length along it, half width]"""
    q=np.asarray(q,float); e=np.roll(q,-1,0)-q; L=np.hypot(*e.T); a=np.arctan2(e[:,1],e[:,0]); a0=np.angle((L*np.exp(4j*a)).sum())/4; c,s=np.cos(a0),np.sin(a0); M=np.array([[c,s],[-s,c]]); p=q@M.T
    def marks(v):
        o=[]; 
        for x in np.sort(v):
            if o and x-o[-1][-1]<join: o[-1].append(x)
            else: o.append([x])
        return np.array([np.mean(g) for g in o])
    X,Y=marks(p[:,0]),marks(p[:,1]); ct=np.ascontiguousarray(p,np.float32); I=np.array([[cv2.pointPolygonTest(ct,(float((X[i]+X[i+1])/2),float((Y[j]+Y[j+1])/2)),False)>0 for j in range(len(Y)-1)] for i in range(len(X)-1)]); out=[]
    while I.any():
        best=max(((X[b]-X[a])*(Y[d]-Y[c_]),a,b,c_,d) for a in range(len(X)-1) for b in range(a+1,len(X)) for c_ in range(len(Y)-1) for d in range(c_+1,len(Y)) if I[a:b,c_:d].all())
        A,a,b,c_,d=best; I[a:b,c_:d]=False
        if A>least: out.append((X[a],X[b],Y[c_],Y[d]))
    return a0,M,out
GABLE_WALLS=((4,.74),(3,.15),(5,.05),(7,.06)); GABLE_TILES=((0,.5),(1,.3),(3,.1),(2,.07),(4,.03))
def gablehouse(rows,rel,q,seed,ways,full=True,timber=False,most=2,tower=None,walls=GABLE_WALLS,tiles=GABLE_TILES,look=None):
    """a house under a steep tiled gable, drawn by gable.ts: the outline is cut into rectangles, the largest is the house and the others are wings with a gable of their own. tower: [x, y, radius, storeys]. look: (wall, tile) colours that are known.
    Appends the records and returns the prisms for the light bake"""
    r=np.random.default_rng(seed); pick=lambda t:int(t[int(np.searchsorted(np.cumsum([w for _,w in t])/sum(w for _,w in t),r.random()))][0]); a0,M,B=rects(q); G=[]
    if not B: return G
    wall,tile=look or (pick(walls),pick(tiles)); shutters,balcony,dormers,chimney=int(r.random()<.6),int(r.random()<.5),int(r.choice([0,1,2],p=[.45,.3,.25])),int(r.random()<.55)
    if timber: wall,tile,balcony,dormers,most=4,0,0,0,1   # a half-timbered hall of one storey under a high roof
    x0,x1,y0,y1=B[0]; at=lambda x,y:np.array([x,y])@M; g_=lambda c:float(rel.at(*c))
    def emit(box,along,inside,big,n_,floor,low,door):
        X0,X1,Y0,Y1=box; c=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]; c=c if along else c[1:]+c[:1]; c=np.array([at(*p) for p in c]); d=np.round(c*10).astype(int); m=(c+np.roll(c,-1,0))/2; gr=np.array([g_(p) for p in c]); gm=np.array([g_(p) for p in m])
        first=[min(n_-1,sum(max(gm[i],gr[i],gr[(i+1)%4])>floor+s*2.75+.8 for s in range(n_))) for i in range(4)]
        side=[3 if i==inside else 1 for i in range(4)]
        if door is not None:
            k=min((i for i in range(4) if i!=inside),key=lambda i:(ways.distance(Point(m[i])) if ways is not None else 30.)+3.*(gm[i]-gm.min())-min(np.linalg.norm(c[(i+1)%4]-c[i]),8.)*.4); side[k]=2; first[k]=min(low,n_-1)
        L_=np.linalg.norm(c[1]-c[0]); code=tile|wall<<3|shutters<<8|(balcony if big else 0)<<9|(dormers if big and L_>7 else 0)<<10|int(timber)<<12|(chimney if big else 0)<<13
        rows.extend([10 if full else 11,n_,int(round(floor*10)),int(r.integers(1,30000)),code,4,*d[0],*np.diff(d,axis=0).ravel(),*[side[i] if side[i]==3 else side[i]|first[i]<<2 for i in range(4)],*np.round(gr*10).astype(int)]); G.append((c,float(gr.min())-.6,float(floor+n_*2.75+.35*np.linalg.norm(c[2]-c[1]))))
    w,d=x1-x0,y1-y0; along=w>d if abs(w-d)>2.2 else abs(g_(at(x0,(y0+y1)/2))-g_(at(x1,(y0+y1)/2)))>abs(g_(at((x0+x1)/2,y0))-g_(at((x0+x1)/2,y1)))   # a square house turns its gable down the slope
    C=[at(x,y) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; m=[(C[i]+C[(i+1)%4])/2 for i in range(4)]; k=min(range(4),key=lambda i:(ways.distance(Point(m[i])) if ways is not None else 30.)); g0=min(map(g_,C)); floor=g_(m[k])+.25; low=0; n_=min(most,1+int(w*d>58 and r.random()<.62))
    while floor-g0>2.2 and low<2: floor-=2.75; low+=1
    n_+=low; emit(B[0],along,None,True,n_,floor,low,True)
    for X0,X1,Y0,Y1 in B[1:]:
        gaps=[abs(X0-x1),abs(X1-x0),abs(Y0-y1),abs(Y1-y0)]; j=int(np.argmin(gaps))
        if gaps[j]>.8 or min(X1-X0,Y1-Y0)<1.2: continue
        reach=min(((Y1-Y0) if j<2 else (X1-X0))/2+.3,((x1-x0) if j<2 else (y1-y0))/2); box=[(X0-reach,X1,Y0,Y1),(X0,X1+reach,Y0,Y1),(X0,X1,Y0-reach,Y1),(X0,X1,Y0,Y1+reach)][j]
        # sides of a rectangle run south, east, north, west; with the ridge across they start from the east
        emit(box,j<2,[3,1,3,1][j],False,max(1,n_-int(n_-low>1 and r.random()<.5)),floor,low,None)
    if tower:
        x,y,t,s=tower; c=np.array([[x+t*np.cos(v),y+t*np.sin(v)] for v in np.arange(8)*np.pi/4+np.pi/8]); e=np.round(c*10).astype(int); gr=np.array([g_(p) for p in c]); rows.extend([10 if full else 11,s+low,int(round(floor*10)),int(r.integers(1,30000)),tile|wall<<3,8,*e[0],*np.diff(e,axis=0).ravel(),*[1]*8,*np.round(gr*10).astype(int)]); G.append((c,float(gr.min())-.6,float(floor+(s+low)*2.75+t)))
    return G
def turf(houses,out=13.):
    """grass round the houses of a village in woodland, one ring for every cluster"""
    g=unary_union([Polygon(q).buffer(out,quad_segs=3) for q in houses]).simplify(.6); return [np.array(p.exterior.coords)[:-1].tolist() for p in getattr(g,'geoms',[g])]
def fronts(rows,rel,ways,houses,near,reach=17.,high=1.25,seed=5):
    """front gardens along the lanes of a village on a slope: a wall of rough stones where the ground rises from the lane, a white picket fence on part of the other side. ways: (line, half width). Returns their numbers"""
    T=STRtree(houses); by=lambda c:near(c) and any(houses[i].distance(Point(c))<reach for i in T.query(Point(c).buffer(reach))); L=[q for q,_ in ways]; W_=[(q,w+1.15) for q,w in ways]; t=[]; n=edges(t,rel,W_,houses,L,by,5,0,.10,4.2,3,True,high); i=0
    while i<len(t): t[i+2]=55; t[i+3]=0; i+=5+3*t[i+4]
    rows+=t; t=[]; r=np.random.default_rng(seed); m=edges(t,rel,[(np.array([LineString(q).interpolate(v).coords[0] for v in np.linspace(a,a+14,8)]),w) for q,w in W_ for a in np.arange(3,LineString(q).length-16,18) if r.random()<.55],houses,L,by,11,0,-.05,4.2,3); rows+=t; return n,m
def hillsteps(rows,rel,paths,R,near=lambda c:True,w=1.9):
    """concrete steps and slabs on the footways of a village on a slope"""
    for p in paths:
        l=LineString(p); k=max(1,int(round(l.length/2.4)))
        if l.length<3: continue
        c=np.array([l.interpolate(v,normalized=True).coords[0] for v in np.linspace(0,1,k+1)]); z=rel.at(*c.T)+.07; ok=np.abs(c).max(1)<R
        for s in np.split(np.arange(len(c)),np.nonzero(np.diff(ok.astype(int)))[0]+1):
            if ok[s[0]] and len(s)>1: rows3(rows,c[s],z[s],7,int(not near(c[len(c)//2])),w)
def steep(rel,q,by=.13):
    c=np.asarray(q,float); L=np.linalg.norm(np.diff(c,axis=0),axis=1).sum(); return L>4 and np.abs(np.diff(rel.at(*c.T))).sum()/L>by
def rows3(rows,c,z,kind,mark=0,wide=0.):
    d=np.round(np.c_[c,z]*10).astype(int); rows+=[kind,int(round(wide*10)),0,mark,len(d),*d[0],*np.diff(d,axis=0).ravel()]
def lots(ways,taken,open_,built,zones,near,small=.8,up=None,cell=.25,seed=31):
    """houses for a hillside village whose streets are mapped but whose houses are not: rows along both sides of every way, then the ground behind them. They are estimates and carry no name.
    ways: (line, half width, whether a painted wall stands on its upper side). taken: outlines of mapped buildings. open_: ground that stays clear. built(x,y): share of built land. up(x,y): height, to tell the upper side"""
    r=np.random.default_rng(seed); Z=np.array([z[:3] for z in zones],float); lo=(Z[:,:2]-Z[:,2:]).min(0); n=np.ceil(((Z[:,:2]+Z[:,2:]).max(0)-lo)/cell).astype(int); P=lambda q:np.round((np.asarray(q,float)[:,:2]-lo)/cell*16).astype(np.int32); no=np.zeros((n[1],n[0]),np.uint8); X,Y=np.meshgrid(lo[0]+(np.arange(n[0])+.5)*cell,lo[1]+(np.arange(n[1])+.5)*cell)
    in_=lambda c,V:any(np.hypot(c[0]-z[0],c[1]-z[1])<z[2] for z in V); no[~np.any([np.hypot(X-z[0],Y-z[1])<z[2] for z in Z],0)]=1; no[cv2.resize((built(X[::8,::8],Y[::8,::8])<.45).astype(np.uint8),(n[0],n[1]),interpolation=cv2.INTER_NEAREST)>0]=1
    for q in [*taken,*open_]: cv2.fillPoly(no,[P(q)],1,cv2.LINE_8,4); cv2.polylines(no,[P(q)],True,1,int(2/cell),cv2.LINE_8,4)
    for q,w,_ in ways: cv2.polylines(no,[P(q)],False,1,max(1,int(2*(w+.45)/cell)),cv2.LINE_8,4)
    out=[]
    def put(c,t,w,d,gap):
        f=np.array([-t[1],t[0]]); g=np.array([c+t*a*w/2+f*b*d/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]); a,b=np.floor((g.min(0)-lo)/cell).astype(int)-1,np.ceil((g.max(0)-lo)/cell).astype(int)+2
        if a.min()<0 or b[0]>n[0] or b[1]>n[1]: return False
        m=np.zeros((b[1]-a[1],b[0]-a[0]),np.uint8); cv2.fillPoly(m,[P(g)-(a*16).astype(np.int32)],1,cv2.LINE_8,4)
        if (no[a[1]:b[1],a[0]:b[0]]&m).any(): return False
        cv2.fillPoly(no,[P(g)],1,cv2.LINE_8,4); cv2.polylines(no,[P(g)],True,1,max(1,int(2*gap/cell)),cv2.LINE_8,4); out.append(g); return True
    size=lambda c:(small*r.uniform(7,11.5),small*r.uniform(6.6,9.6),r.uniform(.4,1.3)) if in_(c,near) else (r.uniform(8,13),r.uniform(7.5,11),r.uniform(1.,2.4))
    for q,hw,wall in ways:
        l=LineString(q)
        for side in(1,-1):
            s=r.uniform(.5,2.)
            while s<l.length-3:
                w,d,gap=size(l.interpolate(s).coords[0]); a,b=(np.array(l.interpolate(v).coords[0]) for v in(s,min(l.length,s+w))); t=b-a
                if np.linalg.norm(t)<3: break
                t/=np.linalg.norm(t); f=np.array([-t[1],t[0]])*side; m=(a+b)/2; back=hw+r.uniform(.6,1.2)
                if wall and up is not None and float(up(*(m+f*6)))>float(up(*(m-f*6))): back+=2.3
                s+=w+gap if put(m+f*(back+d/2),t,w,d,gap) else 1.2
    L=[LineString(q) for q,_,_ in ways]; T=STRtree(L); K=[]
    for x,y in np.stack(np.meshgrid(np.arange(lo[0],lo[0]+n[0]*cell,1.7),np.arange(lo[1],lo[1]+n[1]*cell,1.7)),-1).reshape(-1,2)+r.uniform(-.5,.5,(1,2)):
        i,j=int((y-lo[1])/cell),int((x-lo[0])/cell)
        if 0<=i<n[1] and 0<=j<n[0] and not no[i,j]: p=Point(x,y); k=T.nearest(p); K.append((L[k].distance(p),x,y,k))
    for u,x,y,k in sorted(K):
        if u>48: break
        v=L[k].project(Point(x,y)); a,b=(np.array(L[k].interpolate(max(0,min(L[k].length,v+e))).coords[0]) for e in(-2,2)); t=(b-a)/(np.linalg.norm(b-a)+1e-9); c=np.array([x,y])
        for shrink in(1.,.78):
            w,d,gap=size(c)
            if put(c,t,w*shrink,d*shrink,gap): break
    return out
def edges(rows,rel,lines,houses,others,near,kind,mark=0,fall=.16,gap=1.3,least=2,up=False,wide=0.):
    """fence or parapet on the side of a lane where the ground falls away, or with `up` a wall where it rises. lines: (path, distance from its middle). It stops at houses and where another way joins"""
    T=STRtree(houses); O=[(id(o),LineString(o)) for o in others]; n=0
    for q,off in lines:
        l=LineString(q); k=max(1,int(round(l.length/1.5)))
        if l.length<3: continue
        v=np.linspace(0,1,k+1); c=np.array([l.interpolate(x,normalized=True).coords[0] for x in v]); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; f=np.c_[t[:,1],-t[:,0]]; a,b=rel.at(*(c+f*(off+1)).T),rel.at(*(c-f*(off+1)).T); s=1 if np.median(a-b)<0 else -1; p=c+f*off*(-s if up else s)
        ok=((b-a)*s/(2*off+2)>fall)&np.array([near(x) and not any(houses[i].distance(Point(x))<.35 for i in T.query(Point(x).buffer(.4))) and not any(i!=id(q) and o.distance(Point(x))<gap for i,o in O) for x in p]); z=rel.at(*p.T)+.05
        for w in np.split(np.arange(len(p)),np.nonzero(np.diff(ok.astype(int)))[0]+1):
            if ok[w[0]] and len(w)>least: w_=w if not up or s>0 else w[::-1]; rows3(rows,p[w_],z[w_],kind,mark+n if up else mark,wide); n+=1
    return n
def gardens(houses,ways,seed=9,share=.6):
    """overgrown plots between the houses of a hillside village: what lies away from every wall and way. Returns rings without holes and places for bushes and small trees"""
    H_=unary_union([h.buffer(1.5) for h in houses]); near=unary_union([h.buffer(30,quad_segs=3) for h in houses]).buffer(-14); g=near.difference(H_).difference(unary_union([LineString(q).buffer(w,quad_segs=2) for q,w in ways])).buffer(-1.4,quad_segs=2).buffer(1.4,quad_segs=2); r=np.random.default_rng(seed); R=[]; X=[]
    for p in getattr(g,'geoms',[g]):
        if p.area<14 or (p.area<300 and r.random()>share): continue
        cuts=[LineString([(h.centroid.x,-1e4),(h.centroid.x,1e4)]).buffer(.02) for h in map(Polygon,p.interiors)]; k=p.difference(unary_union(cuts)) if cuts else p; R+=[np.array(v.exterior.coords)[:-1] for v in getattr(k,'geoms',[k]) if v.area>3]; a,b,c,d=p.bounds; q=p.buffer(-.7)
        for _ in range(min(900,int((c-a)*(d-b)/6)+2)):
            x,y=r.uniform(a,c),r.uniform(b,d)
            if q.contains(Point(x,y)): X.append([float(x),float(y),'broadleaved' if r.random()<.8 else 'needleleaved',float(r.uniform(.13,.30) if r.random()<.86 else r.uniform(.45,.8))])
    return R,X
def poles(g,I,rel,ways,taken,step=27.,h=8.6,off=2.6):
    """concrete power poles beside the streets with three sagging wires between neighbours. taken(point) tells where none can stand"""
    def tube(a,b,r0,r1,k,m):
        a,b=np.array(a,float),np.array(b,float); u=(b-a)/np.linalg.norm(b-a); v=np.cross(u,[0,0,1.] if abs(u[2])<.9 else [1.,0,0]); v/=np.linalg.norm(v); w=np.cross(u,v); t=np.arange(k)/k*2*np.pi; c=np.cos(t)[:,None]*v+np.sin(t)[:,None]*w
        g.add(np.r_[a+c*r0,b+c*r1],[[i,(i+1)%k,k+(i+1)%k,k+i] for i in range(k)],None,I[m],.5)
    n=0
    for l in ways:
        l=LineString(l); last=None
        for s in np.arange(step*.4,l.length,step):
            c=np.array(l.interpolate(s).coords[0]); t=np.array(l.interpolate(min(l.length,s+1)).coords[0])-np.array(l.interpolate(max(0,s-1)).coords[0]); t/=np.hypot(*t)+1e-9; f=np.array([t[1],-t[0]]); at=next((c+f*k for k in(off,-off,off+1.2,-off-1.2) if not taken(c+f*k)),None)
            if at is None: last=None; continue
            z=float(rel.at(*at)); top=z+h; tube((*at,z-.3),(*at,top),.17,.10,7,'concrete'); n+=1
            for k,wd in((h-.35,.8),(h-1.15,.55)): tube((*(at-f*wd),z+k),(*(at+f*wd),z+k),.05,.05,4,'metal')
            if n%3==0: tube((*(at+t*.34),z+h-2.6),(*(at+t*.34),z+h-1.75),.24,.24,8,'metal')
            wires=[np.array([*(at+f*o),z+k]) for o,k in((-.7,h-.28),(.7,h-.28),(0,h-1.1),(.45,h-1.1))]
            if last is not None:
                for a,b in zip(last,wires):
                    v=np.linspace(0,1,7)[:,None]; p=a+(b-a)*v; p[:,2]-=(1-(2*v[:,0]-1)**2)*.55
                    for x,y in zip(p[:-1],p[1:]): tube(x,y,.018,.018,3,'blackmetal')
            last=wires
    return n
