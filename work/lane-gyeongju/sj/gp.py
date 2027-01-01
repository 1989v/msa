"""gp.py cams.json  name=u,v[,z] ...  -> ground position of a pixel (z of the sheet, or the terrain)"""
import sys,os; sys.path[:0]=['.',os.environ['S']+'/sj']; import pc,json,land
s=json.load(open('../../public/dioramas/tours/tour-126080.json')); o=s['origin']; hz=land.Relief(o['lat'],o['lon'],450.); Z=lambda x,y:max(float(hz.at(x,y))+hz.z0,1.)
p=json.load(open(pc.S+'/'+sys.argv[1]))
for a in sys.argv[2:]:
    n,q=a.split('='); q=list(map(float,q.split(','))); z=q[2] if len(q)>2 else 4.5
    for _ in range(1 if len(q)>2 else 4):
        g=pc.ground(p,q[0],q[1],z); z=q[2] if len(q)>2 else (Z(*g) if abs(g).max()<448 else 5.)
    print(n,g.round(1).tolist(),round(z,1),'d',round(float(((g-p[:2])**2).sum()**.5)))
