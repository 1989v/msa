import json,os,numpy as np
from shapely.geometry import LineString,Polygon,MultiLineString,Point,box
from shapely.ops import unary_union
def lanewalls(site,zone,off=2.3,h=1.6,gate=2.6,every=26.,keep=6.,seed=1,skip=(),clear=.7,kinds=None,extra_block=(),shift=(0,0)):
    """garden walls along both sides of the lanes inside a zone, open at crossings, at buildings and at one gate per stretch"""
    d=json.load(open(f'../../public/dioramas/tours/{site}.json')); ln=lambda l:np.array(l,float).reshape(-1,2)*[1,-1]
    P=[(p.get('osm'),LineString(ln(p['line'])),p.get('kind')) for p in d['paths'] if len(p['line'])>=4]; P=[p for p in P if p[0] not in skip and (kinds is None or p[2] in kinds)]
    Z=Polygon(zone); B=unary_union([Polygon(ln(b['ring'])).buffer(clear) for b in d['buildings'] if len(b['ring'])>=8]); lanes=unary_union([p[1] for p in P if p[1].intersects(Z)]); road=lanes.buffer(off-.05,cap_style=2); edge=lanes.buffer(off,cap_style=2,join_style=2).boundary
    e=edge.intersection(Z).difference(B)
    for q in extra_block: e=e.difference(Polygon(q))
    r=np.random.default_rng(seed); out=[]
    from shapely.ops import linemerge
    e=linemerge(e) if e.geom_type!='LineString' else e; E_=list(e.geoms) if hasattr(e,'geoms') else [e]
    for l in E_:
        l=l.simplify(.3)
        if l.length<keep: continue
        n=max(1,int(round(l.length/every))); cuts=[l.length*(i+.5)/n+r.uniform(-3,3) for i in range(n)] if l.length>14 else []; s=0.
        from shapely.ops import substring
        for c in cuts+[None]:
            a=substring(l,s,(c-gate/2) if c else l.length); s=(c+gate/2) if c else s
            if a.length>2.5: out.append(dict(line=[[round(x-shift[0],1),round(y-shift[1],1)] for x,y in a.coords],h=h))
    return out
