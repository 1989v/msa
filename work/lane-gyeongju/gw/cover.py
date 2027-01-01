exec(open(__import__('os').environ['S']+'/gw/gw.py').read().split("s=dict(main=")[0])
for n,q in(('road',Ew),('low',lowN),('high',hiN),('south',sp_),('way',WAY['way/185426006'])):
    l=LineString(q); print(n,round(l.length),'under hidden sheets',[round(l.intersection(Polygon(p.exterior)).length) for p in hid],'under near',round(l.intersection(unary_union([Polygon(b['ring']).buffer(0) for b in beds if b.get('sharp')])).length))
print([(len(p.exterior.coords),round(p.area),len(p.interiors),p.is_valid) for p in hid]); print('rings',[(Polygon(r_).is_valid,round(Polygon(r_).area)) for r_ in ring(hid)])
