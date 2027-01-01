import json,sys,numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
f=TTFont('noto.otf'); gs=f.getGlyphSet(); cm=f.getBestCmap(); out={}
for c in sys.argv[2]:
    p=RecordingPen(); gs[cm[ord(c)]].draw(p); R=[]; q=[]
    for op,a in p.value:
        if op=='moveTo': q=[a[0]]
        elif op=='lineTo': q.append(a[0])
        elif op=='curveTo':
            P=np.array([q[-1],*a],float)
            for t in (1/3,2/3,1.): q.append(tuple((1-t)**3*P[0]+3*t*(1-t)**2*P[1]+3*t*t*(1-t)*P[2]+t**3*P[3]))
        elif op in('closePath','endPath'): R.append(Polygon(q).buffer(0) if len(q)>2 else None); q=[]
    R=[(r,s) for r in R if r is not None for s in [r.area]]
    # contours inside others are holes
    G=None
    for r,_ in sorted(R,key=lambda x:-x[1]): G=r if G is None else (G.difference(r) if G.buffer(.5).contains(r) else G.union(r))
    G=G.simplify(5); x0,y0,x1,y1=G.bounds; cx,cy=(x0+x1)/2,(y0+y1)/2; n=lambda r:[[round((x-cx)/1000,3),round((y-cy)/1000,3)] for x,y in list(r.coords)[:-1]]; out[c]=[[n(g.exterior),*[n(i) for i in g.interiors]] for g in getattr(G,'geoms',[G]) if g.area>200]; print(c,len(out[c]),sum(len(r) for g in out[c] for r in g),(round((x1-x0)/1000,3),round((y1-y0)/1000,3)))
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
