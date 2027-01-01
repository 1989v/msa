"""lines, heights, crossings, lamps and traffic of the roads round Dongdaemun Design Plaza, in site metres"""
import numpy as np
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
# width, lanes, kind, metres the line moves to its left
W={'way/37403503':(15.6,5,'main',1.2),'way/770890589':(15.6,5,'main',1.2),'way/218960893':(15.6,5,'main',1.2),'way/773066535':(13.,4,'main',.6),'way/770890592':(5.2,1,'side',0),'way/770890584':(5.2,1,'side',0),
 'way/800229256':(12.6,4,'main',.4),'way/218923178':(12.6,4,'main',0),'way/218923153':(12.6,4,'main',.4),'way/184083191':(12.6,4,'main',0),'way/773066536':(10.4,3,'main',0),'way/1455524949':(10.4,3,'main',0),
 'way/218923171':(19.6,6,'two',0),'way/913009312':(19.6,6,'two',0),'way/913709099':(5.2,1,'side',0),'way/1395426738':(5.2,1,'side',0),
 'way/183521074':(10.4,3,'main',0),'way/913811576':(10.4,3,'main',0),'way/913811577':(10.4,3,'main',0),'way/913811578':(10.4,3,'main',0),'way/913694023':(6.8,2,'side',0),'way/913694024':(6.8,2,'side',0),'way/911522751':(15.,4,'two',0),
 'way/37402180':(13.6,4,'two',0),'way/800229257':(13.6,4,'two',0),'way/911522748':(13.6,4,'two',0),'way/781183834':(6.4,2,'side',0),'way/37399598':(13.,4,'two',0),
 'way/183272387':(11.,3,'main',0),'way/578313749':(11.,3,'main',0),'way/183272584':(5.2,1,'side',0),'way/1283637487':(8.6,2,'two',0),'way/229028634':(8.6,2,'two',0),'way/607077076':(8.6,2,'two',0)}
KIND=dict(primary=(19.,6,'two',0),secondary=(9.6,3,'main',0),primary_link=(5.2,1,'side',0),secondary_link=(6.,2,'side',0),tertiary=(8.6,2,'two',0))
def build(d,rel,xy,SITE,LEV,F0):
    E=SITE.exterior; sm=lambda v,a,b:(lambda w:w*w*(3-2*w))(np.clip((v-a)/(b-a),0,1)); O=[]
    def ground(x,y):      # height of the land as the region lays it
        p=Point(x,y); n=float(rel.at(x,y)); q=p.distance(SITE); near=E.interpolate(E.project(p)).coords[0] if q>0 else (x,y); z=F0+float(LEV([near])[0])-.03; return z+(n-z)*sm(q,14,80)
    for p in d['paths']:
        k=p['kind']; w=W.get(p.get('osm'),KIND.get(k))
        if k not in KIND or w is None: continue
        l=LineString(xy(p['line'])).intersection(box(-449,-449,449,449)); l=max(l.geoms,key=lambda a:a.length) if hasattr(l,'geoms') and len(l.geoms) else l
        if l.is_empty or l.length<6: continue
        if w[3]: l=l.offset_curve(w[3])
        n=max(2,int(l.length/13)+1); q=np.array([l.interpolate(s).coords[0] for s in np.linspace(0,l.length,n)]) if l.length>30 else np.array(l.coords)
        O.append([*w[:3],[[round(float(a),1),round(float(b),1),round(ground(a,b)-.13-F0,2)] for a,b in q],p.get('osm')])
    R=unary_union([LineString([a[:2] for a in o[3]]).buffer(o[0]/2) for o in O]).buffer(2.2).buffer(-2.2).difference(SITE); X=[]
    for p in d['paths']:
        if p['kind'] not in('footway','cycleway') or p.get('tunnel'): continue
        g=LineString(xy(p['line'])).intersection(R)
        for s in(g.geoms if hasattr(g,'geoms') else [g]):
            if s.is_empty or s.geom_type!='LineString' or not 5<s.length<64: continue
            c=np.array(s.coords); e=np.hypot(*(c[-1]-c[0]))
            if e<.93*s.length: continue
            near=min((LineString([a[:2] for a in o[3]]) for o in O),key=lambda l:l.distance(s.centroid)); t=near.project(s.centroid); v=np.array(near.interpolate(min(t+1,near.length)).coords[0])-np.array(near.interpolate(max(t-1,0)).coords[0]); u=(c[-1]-c[0])/e
            if abs(u@v)/np.hypot(*v)>.45 or any(s.centroid.distance(y)<6 for y in X): continue
            X.append(s)
    cross=[[[round(float(v),1) for v in a] for a in(s.coords[0],s.coords[-1])] for s in X]
    LAMPS=[]
    for o in O:
        if o[2]=='side': continue
        l=LineString([a[:2] for a in o[3]])
        for s in np.arange(8,l.length-4,30.):
            for side in((1,-1) if o[2]=='two' else (1,)):
                a,b=np.array(l.interpolate(s-.5).coords[0]),np.array(l.interpolate(s+.5).coords[0]); v=(b-a)/np.hypot(*(b-a)); m=np.array([v[1],-v[0]])*side; q=(a+b)/2+m*(o[0]/2+.9); P=Point(*q)
                if R.contains(P) or max(abs(q))>430 or any(np.hypot(*(q-np.array(c[:2])))<17 for c in LAMPS): continue
                LAMPS.append([round(float(q[0]),1),round(float(q[1]),1),round(ground(*q)-F0,2),int(np.degrees(np.arctan2(-m[1],-m[0])))])
    # traffic: standing queues near the crossings, buses in the lane beside the kerb
    r=np.random.default_rng(5); CARS=[]; near=Polygon([(-215,-95),(0,-125),(120,-60),(235,20),(262,120),(190,240),(60,300),(50,372),(-30,372),(-215,60)])
    for o in O:            # tour buses waiting by the plaza, as the photograph of the square shows them
        if o[4]!='way/37403503': continue
        l=LineString([a[:2] for a in o[3]])
        for (x,y),k in(((-103,64),'y'),((-96,76),'w'),((-88.5,89),'y'),((-81,102),'y')):
            s=l.project(Point(x,y)); a,b=np.array(l.interpolate(s-1).coords[0]),np.array(l.interpolate(s+1).coords[0]); v=(b-a)/np.hypot(*(b-a)); q=(a+b)/2+np.array([-v[1],v[0]])*(-o[0]/2+.5*o[0]/o[1]); CARS.append([round(float(q[0]),1),round(float(q[1]),1),round(ground(*q)-.11-F0,2),int(np.degrees(np.arctan2(v[1],v[0]))),k])
    for o in O:
        if o[2]=='side' or o[4] in('way/913694023',): continue
        l=LineString([a[:2] for a in o[3]]); n=o[1]; lane=o[0]/n
        for j in range(n):
            s=r.uniform(4,20)
            while s<l.length-8:
                back=o[2]=='two' and j>=n//2; a,b=np.array(l.interpolate(max(s-1,0)).coords[0]),np.array(l.interpolate(s+1).coords[0]); v=(b-a)/np.hypot(*(b-a)); off=-o[0]/2+(j+.5)*lane; q=(a+b)/2+np.array([-v[1],v[0]])*off; P=Point(*q); kerb=(j==0) or (back and j==n-1)
                big=kerb and o[4] in('way/37403503','way/770890589','way/800229256','way/218923178') and r.random()<.62; k=r.choice(list('bgwy'),p=[.36,.24,.16,.24]) if big else 'v' if r.random()<.15 else 'c'
                if near.contains(P) and R.contains(P) and not any(x.distance(P)<7.5 for x in X) and all(np.hypot(*(q-np.array(c[:2])))>(13. if (k in 'bgwy' or c[4] in 'bgwy') else 6.4) or abs((q-np.array(c[:2]))@np.array([-v[1],v[0]]))>2.6 for c in CARS) and all(ok[2]=='side' or ok is o or LineString([a[:2] for a in ok[3]]).distance(P)>ok[0]/2+1 for ok in O):
                    CARS.append([round(float(q[0]),1),round(float(q[1]),1),round(ground(*q)-.11-F0,2),int(np.degrees(np.arctan2(v[1],v[0])))+(180 if back else 0),str(k)])
                s+=r.uniform(14,26) if big else r.uniform(13,74)
    return [o[:4] for o in O],R,cross,LAMPS,CARS,ground
