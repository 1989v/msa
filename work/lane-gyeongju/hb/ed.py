import sys,os; sys.path.insert(0,os.environ['S']+'/hb'); from cam import *
from shapely.geometry import Polygon
B=load(); SS=json.load(open('../../public/dioramas/tours/tour-126081.json')); T={b['osm'][4:]:b for b in SS['buildings']}
for i in sys.argv[1:]:
    q,h=B[i]; q=q[:-1] if np.allclose(q[0],q[-1]) else q; q=q if Polygon(q).exterior.is_ccw else q[::-1]; q=np.array(Polygon(q).simplify(.35).exterior.coords)[:-1]; b=T.get(i,{}); print(i,b.get('name'),{k:v for k,v in b.items() if k not in('ring','osm','name','holes')},'h',h,'g',round(float(hz.at(*q.mean(0)))+hz.z0,1),'area',round(Polygon(q).area))
    print('   ',' '.join(f'{k}:({p[0]:.1f},{p[1]:.1f})>{np.linalg.norm(r-p):.0f}m@{(np.degrees(np.arctan2(*(r-p)[::-1]))-90)%360:.0f}' for k,(p,r) in enumerate(zip(q,np.roll(q,-1,0)))))
