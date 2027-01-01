import re
s=open('works.py').read(); i=s.index("            W=np.eye(4); [beam(g,frame("); j=s.index("            for z_ in(rail-.02,rail*.66")
s=s[:i]+"            for p,t in zip(E,d): box(g,(0,0,(rail-.18)/2),(square,square,rail+.42),0,I[rails],T=frame(p,(*t[:2],0),(-t[1],t[0],0),(0,0,1)))\n"+s[j:]
s=s.replace("from sights import run,slab,parapet,rod,beam\n    from scipy.ndimage import gaussian_filter1d\n    g=S.g('trail')","from sights import run,slab,parapet,rod\n    from scipy.ndimage import gaussian_filter1d\n    g=S.g('trail')"); open('works.py','w').write(s)
