"""Hanok villages: houses of a few sizes that share fully built models, walls and gates along the streets, small trees in the yards."""
import numpy as np, cv2
from shapely import prepare, shortest_line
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
