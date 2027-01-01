p='islegrounds.py'; t=open(p).read()
i=t.index("sq=unary_union([Polygon(q).buffer(0) for k,w,q in walks if k=='area'])"); j=t.index("    for p in tubs:",i)
t=t[:i]+"""flat_=lambda P,m,z=TOP:sheet(g,P,lambda q:np.full(len(q),z),m,9.,edge=7.); sq=unary_union([Polygon(q).buffer(0) for k,w,q in walks if k=='area']).intersection(inner)
    if not fine or sq.is_empty: flat_(way,WALK)
    else:       # the squares are laid in panels between pale bands; the bands are cut where they meet, so that no piece has a hole
        c0=np.array(sq.centroid.coords[0]); ax=np.array([np.cos(.5),np.sin(.5)]); ay=np.array([-ax[1],ax[0]]); one,two=[unary_union([LineString([c0-u*90+k*8.*v,c0+u*90+k*8.*v]).buffer(.22,cap_style=2) for k in range(-9,10)]) for u,v in((ax,ay),(ay,ax))]; rim_=sq.difference(sq.buffer(-.8))
        flat_(way.difference(sq),WALK); flat_(sq,'greypaver',TOP-.05); flat_(sq.difference(unary_union([one,two,rim_])),WALK)
        for P in(one.intersection(sq),two.intersection(sq).difference(one),rim_.difference(unary_union([one,two]))): flat_(P,'greypaver')
"""+t[j:]
open(p,'w').write(t)
