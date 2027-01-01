import io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.environ['S']+'/xs/hts2.py').read())
X=lambda x,y,z:np.array([x,y,z],float)
G_=[(X(5,-250,2),f1(1425,1345)),(X(88,-168,3),f1(1262,1212))]
base=[a for a in P1+[(P('1',42,87),f1(n,962)),(P('1',42,40),f1(n,1075)),(P('2',20,323),f1(n,297)),(P('3',20,320),f1(n,322))]]
for nm,pts in(('groyne',base+G_),('no hotel',P1+G_)):
    for f0 in(538,683): p1=fit(nm,1024,592,pts,[-600,-350,260,.35,-.2,f0],None)
P0=np.array(json.load(open('../../public/dioramas/tours/tour-2668973.json'))['paths'] and [0,0])
for x,y,z,t in((735,1395,5,'ring garden'),(1005,1360,5,'shell'),(655,1240,20,'deck W'),(920,1240,20,'deck S'),(365,1290,60,'palais W'),(670,1260,60,'palais E')): G(t,x,y,z)
