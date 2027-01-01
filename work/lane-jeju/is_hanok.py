"""outlines that look like the town houses with a court: bent round a yard, small, no storeys given"""
import sys,os; S_=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); sys.path[:0]=[os.getcwd(),S_]
import is_lib as L,numpy as np,json
from shapely.geometry import Polygon,Point
def pick():
    out=[]; near={r['osm'] for r in L.rows(16.)}
    for o,q in L.B.items():
        b=L.N[o]; P=Polygon(q).buffer(0)
        if P.is_empty or P.geom_type!='Polygon' or not 40<P.area<270 or (b.get('levels') or 1)>1 or (b.get('height') or 0)>6 or o in near: continue
        k=P.area/P.convex_hull.area
        if k<.84 and len(q)>6: out.append((o,round(P.area),round(k,2),[round(v) for v in P.centroid.coords[0]]))
    return out
if __name__=='__main__':
    C=pick(); print(len(C)); import cv2; im=np.full((1400,1400,3),255,np.uint8); f=lambda q:np.round((np.array(q)*[1,-1]+450)*1400/900).astype(int)
    for o,q in L.B.items(): cv2.fillPoly(im,[f(q)],(215,215,215)); cv2.polylines(im,[f(q)],True,(150,150,150),1)
    for c in C: cv2.fillPoly(im,[f(L.B[c[0]])],(80,120,230))
    cv2.polylines(im,[f(L.road)],False,(0,160,0),4)
    for p in L.D['paths']: cv2.polylines(im,[f(np.array(p['line']).reshape(-1,2)*[1,-1])],False,(120,200,120),1)
    cv2.imwrite(S_+'/is_h.png',im)
