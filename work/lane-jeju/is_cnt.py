import ssamzigil as m,numpy as np
from kit import M
ST=[((93.27,-122.33),(103.63,-130.85),4.2),((107.36,-133.96),(115.4,-141.2),4.0),((116.05,-141.48),(129.42,-153.29),4.1)]
for n in('gallery','glasswall','street','lowshops','yard','shell'):
    c=[]
    for f in(0,1):
        g=M(); r=np.random.default_rng(12); getattr(m,n)(g,f,*((ST,) if n=='lowshops' else ()),r); c.append(sum(len(q)-2 for q in g.f)); V=np.concatenate(g.v); assert np.isfinite(V).all(),n
    print(n,c)
