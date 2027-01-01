# map objects round the tower, y north: ntmap.py [radius]
import json,math,sys
d=json.load(open('../../public/dioramas/tours/tour-126535.json')); F=lambda a:[(a[i],-a[i+1]) for i in range(0,len(a),2)]; C=(20,40); R=float(sys.argv[1]) if len(sys.argv)>1 else 110
for k in('buildings','areas','paths'):
    for o in d[k]:
        r=F(o.get('ring') or o['line']); n=min(math.hypot(p[0]-C[0],p[1]-C[1]) for p in r)
        if n<R: print(k[0].upper(),o['osm'],o.get('name') or '',o['kind'],o.get('height',''),o.get('roof',''),len(r),' '.join(f'{p[0]:.1f},{p[1]:.1f}' for p in r[:60]))
