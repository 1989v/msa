"""planted strips between the carriageways and the cars round Lotte World Tower, from the lines of lw_roads"""
import sys, numpy as np
sys.path.insert(0,'~/IdeaProjects/msa-diorama-seoul/portal-fe/scripts/diorama')
import cityroads
from shapely.geometry import LineString,Polygon,Point
from shapely.ops import unary_union
def build(RD,CROSS,ISLE,SLOT,BL,DECK):
    zr=cityroads.lie([l[3] for l in RD]); G=[LineString([a[:2] for a in o[3]]) for o in RD]; raw=unary_union([l.buffer(o[0]/2+.25,cap_style=2) for l,o in zip(G,RD)]); M=unary_union([l.buffer(o[0]/2,cap_style=2) for l,o in zip(G,RD) if o[2]=='main']); deck=Polygon(DECK); X=[LineString(c) for c in CROSS if LineString(c).distance(deck)>1]
    left=list(X); CROSSROADS=[]                      # the middle of a junction lies between the crossings round it
    while left:
        c=[left.pop()]; i=0
        while i<len(c): n_=[x for x in left if x.distance(c[i])<30]; [left.remove(x) for x in n_]; c+=n_; i+=1
        if len(c)>1: CROSSROADS.append(unary_union(c).convex_hull)
    gap=M.buffer(7).buffer(-7).difference(unary_union([raw,BL,SLOT,deck.buffer(1),*[x.buffer(4.5) for x in X],*[c.buffer(3) for c in CROSSROADS],*[LineString(i).buffer(4) for i in ISLE]])).buffer(-.45).buffer(.45); BEDS=[]; PINES=[]; r=np.random.default_rng(77)
    for p in gap.geoms:
        p=p.simplify(.2)
        if p.geom_type!='Polygon' or p.area<16 or p.buffer(-.8).is_empty or max(abs(np.array(p.centroid.coords[0])))>436: continue
        q=np.array(p.segmentize(9.).exterior.coords)[:-1]; z=zr(q); BEDS.append([[round(float(a),1),round(float(b),1),round(float(c),2)] for (a,b),c in zip(q,z)])
        box=p.minimum_rotated_rectangle; c=np.array(box.exterior.coords)[:-1]; e=[np.hypot(*(c[(i+1)%4]-c[i])) for i in(0,1)]; d=(c[1]-c[0])/e[0] if e[0]>e[1] else (c[2]-c[1])/e[1]; L=max(e); m=np.array(p.centroid.coords[0])
        for s in np.arange(-L/2+4,L/2-3,7.5):
            x=LineString([m+d*s+np.array([-d[1],d[0]])*k for k in(-30,30)]).intersection(p)
            if x.is_empty or x.length<2.: continue
            u=np.array(x.centroid.coords[0]); PINES.append([round(float(u[0]),1),round(float(u[1]),1),round(float(zr([u])[0])+.05,2),int(r.integers(360)),round(float(r.uniform(.72,1.)),2)])
    CARS=[]; near=Polygon([(-448,-448),(448,-448),(448,448),(-448,448)]); R=raw
    A,B,C,D=(np.array(p,float) for p in DECK); da=(B-A)/np.hypot(*(B-A)); na=np.array([-da[1],da[0]])
    def high(q):
        if not deck.contains(Point(*q)): return float(zr([q])[0])
        o=(q-A)@na; s0=(D-A)@da*o/((D-A)@na); s1=(B-A)@da+((C-B)@da)*o/((C-B)@na); return -.33+.75*np.sin(np.pi*np.clip(((q-A)@da-s0)/(s1-s0),0,1))
    for o,l in zip(RD,G):
        if l.length<12: continue
        n=o[1]; w=o[0]/n
        for j in range(n):
            s=r.uniform(3,26)
            while s<l.length-4:
                a,b=np.array(l.interpolate(max(s-1,0)).coords[0]),np.array(l.interpolate(s+1).coords[0]); v=(b-a)/np.hypot(*(b-a)); m=np.array([-v[1],v[0]]); q=(a+b)/2+m*(-o[0]/2+(j+.5)*w+r.uniform(-.12,.12)); P=Point(*q); mid=np.hypot(*(q-[-20,-120]))
                k=str(r.choice(list('bg'))) if o[2]=='bus' or (j==0 and o[2]=='main' and r.random()<.10) else str(r.choice(list('cvt'),p=[.66,.25,.09]))
                ahead=min([l.project(x.intersection(l))-s for x in X if x.intersects(l) and l.project(x.intersection(l))>s]+[999]); queue=9<ahead<30 and o[2]=='main' and hash((round(l.length),int(s//60)))%3!=0
                big=k in 'bg'
                if near.contains(P) and max(abs(q))<436 and not any(x.distance(P)<(9.5 if big else 6.2) for x in X) and all(abs((q-np.array(c[:2]))@v)>(13. if (big or c[4] in 'bg') else 6.6) or abs((q-np.array(c[:2]))@m)>2.5 for c in CARS) and all(ok is o or ok[2]=='bus' and o[2]=='bus' or lk.distance(P)>ok[0]/2+1. for ok,lk in zip(RD,G)):
                    CARS.append([round(float(q[0]),1),round(float(q[1]),1),round(high(q)+.02,2),int(round(np.degrees(np.arctan2(v[1],v[0])))),k])
                s+=r.uniform(7.2,8.6) if queue else r.uniform(40,120) if big else r.uniform(22,105) if mid<270 else r.uniform(50,230)
    return BEDS,PINES,CARS
