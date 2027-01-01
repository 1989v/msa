import sys; sys.argv=['x','/tmp/none.png']; exec(open(__import__('os').environ['S']+'/mg/cl.py').read().split('x0,y0,x1,y1')[0])
f=Point(-117,-446); 
for i,l in enumerate(L):
    if l is not None and l.distance(f)<4: print(i,np.round(l.coords,1).tolist(), [ (j,round(h.distance(Point(l.coords[e])),2)) for e in(0,-1) for j,h in enumerate(L) if h is not None and j!=i and h.distance(Point(l.coords[e]))<1])
