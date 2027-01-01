import os
p=os.environ['S']+'/lo/lw.py'; m=open(p).read()
def r(a,b):
    global m; assert m.count(a)==1,(m.count(a),a[:80]); m=m.replace(a,b)
r("LAKE=Polygon(xy(w['ring'])).buffer(0); H0","""LAKE=Polygon(xy(w['ring'])).buffer(0); LAKE=unary_union([LAKE,Polygon([(34.2,-447.),(34.4,-454.),(49.,-458.),(63.,-461.),(78.,-463.),(92.,-463.),(112.,-462.),(123.,-460.),(133.,-457.),(162.,-448.5),(172.,-447.),(160.,-440.),(50.,-440.)])]).buffer(.3).buffer(-.3); H0""")     # the shore runs on past the square
r('"floors":[[','"lay":[[r1(LAKE.buffer(16).simplify(1.).intersection(box_(-60,-600,330,-400)).exterior.coords[:-1]),ZERO-6.9,30.]],"floors":[[')
r("SITE='tour-126498';","from shapely.geometry import box as box_\nSITE='tour-126498';")
r("    e('isle-shore','','lakeshore'","    e('isle-farbank','','outerbank',(0.,0.),z=0.,r=480,beyond=60,clear=False,args=dict(ring=r1(FAR_,2),lake=r1(np.array(LAKE.buffer(12.).simplify(.3).exterior.coords)[:-1],2),heights=[[round(float(q),1) for q in row] for row in HF],step=[20.,20.],origin=[-100.,-620.],foot=-5.75)),\n    e('isle-shore','','lakeshore'")
a="pins=[[float(ax[i])"; i=m.index(a); m=m[:i]+"""from scipy.ndimage import maximum_filter
FAR_=np.array(LAKE.buffer(56.,join_style=1).intersection(box_(-60,-600,330,-447.5)).buffer(-.1).simplify(.5).exterior.coords)[:-1]; X_,Y_=np.meshgrid(np.arange(-100,381,20.),np.arange(-620,-379,20.)); HF=maximum_filter(land.edge_z(rel,450.,X_,np.minimum(Y_,-505.)),3)+.25       # bank outside the square
"""+m[i:]
open(p,'w').write(m)
