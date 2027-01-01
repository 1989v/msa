"""lines, heights, crossings and bus islands of the roads round Lotte World Tower, in site metres"""
import numpy as np
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union,linemerge
WIDE=dict(primary=(16.4,5,'main'),secondary=(13.,4,'main'),tertiary=(9.6,3,'side'),primary_link=(5.,1,'side'),busway=(3.9,1,'bus'),tertiary_link=(6.,1,'side'))
SPECIAL={'way/1461290723':(7.,2,'side'),'way/1276374151':None}
UNDER=[((35.,-103.5),(95.7,-66.3)),((305.6,56.2),(244.8,21.6))]; HALF=7.2
def slot(i,more=0.):
    a,b=map(np.array,UNDER[i]); return LineString([a,b]).buffer(HALF+.4+more,cap_style=2)
def build(d,rel,xy,G,F0,block):
    deck=Polygon(G.DECK); mid=np.mean(G.DECK,0); sm=lambda v,a,b:(lambda w:w*w*(3-2*w))(np.clip((v-a)/(b-a),0,1)); O=[]
    def h(x,y):
        n=float(rel.at(x,y)); p=Point(x,y); q=p.distance(block); z=F0-.13; z=z+(n-z)*sm(q,16,60); e=p.distance(deck); return G.BRIDGE+(z-G.BRIDGE)*sm(e,0,70)
    for p in d['paths']:
        k=p['kind']; w=SPECIAL.get(p.get('osm'),WIDE.get(k))
        if k not in WIDE or w is None: continue
        l=LineString(xy(p['line']))
        if p.get('name')=='잠실로' and k=='tertiary':
            w=(7.4,2,'side') if l.distance(Point(50,-95))<70 or l.distance(Point(300,55))<70 else w; l=l.difference(unary_union([slot(0),slot(1)]))
            if l.is_empty: continue
            l=max(l.geoms,key=lambda a:a.length) if hasattr(l,'geoms') else l
        if l.length<6: continue
        q=np.array([l.interpolate(s).coords[0] for s in np.linspace(0,l.length,max(2,int(l.length/14)+1))]) if l.length>30 else np.array(l.coords)
        O.append([*w,[[round(float(a),1),round(float(b),1),round(h(a,b)-F0,2)] for a,b in q]])
    R=unary_union([LineString([a[:2] for a in o[3]]).buffer(o[0]/2) for o in O]).buffer(2.2).buffer(-2.2).difference(block)
    X=[]
    for p in d['paths']:
        if p['kind'] not in('footway','cycleway') or p.get('tunnel'): continue
        g=LineString(xy(p['line'])).intersection(R)
        for s in(g.geoms if hasattr(g,'geoms') else [g]):
            if s.is_empty or s.geom_type!='LineString' or not 4.5<s.length<64: continue
            c=np.array(s.coords); e=np.hypot(*(c[-1]-c[0]))
            if e<.93*s.length: continue
            near=min((LineString([a[:2] for a in o[3]]) for o in O if o[2]!='bus'),key=lambda l:l.distance(s.centroid)); t=near.project(s.centroid); v=np.array(near.interpolate(min(t+1,near.length)).coords[0])-np.array(near.interpolate(max(t-1,0)).coords[0]); u=(c[-1]-c[0])/e
            if abs(u@v)/np.hypot(*v)>.45: continue
            if any(s.centroid.distance(y)<7 for y in X): continue
            X.append(s)
    I=[[[round(float(v),1) for v in a] for a in xy(p['line'])] for p in d['paths'] if p['kind']=='platform']
    return O,R,[[[round(float(v),1) for v in a] for a in(s.coords[0],s.coords[-1])] for s in X],I,h
