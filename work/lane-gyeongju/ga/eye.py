import sys,os; sys.argv=['x']; src=open(os.environ['S']+'/ga/ga.py').read(); exec(src[:src.index("# ---- skylines beyond the bay")])
exec(open(os.environ['S']+'/ga/fit.py').read().split("fit('d00'")[0]); s=open(os.environ['S']+'/ga/fit.py').read(); exec(s[s.index("def fixed("):s.index("for e in((-35")])
for dx in np.arange(-80,81,20):
    # walk along the road; stand 8.6 m from its middle on the side of the houses
    u=CR.project(Point(-454,679))+dx; e,_=off(CR,u,-SEA*8.3); q_=Point(e); print(dx,np.round(e,1),'house',round(homes.distance(q_),1),'road z',round(G(*CR.interpolate(u).coords[0]),2)); fixed('d00',1920,1440,D0,(*np.round(e,1),6.3))
