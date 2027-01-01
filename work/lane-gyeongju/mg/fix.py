import sys,os; m=sys.argv[1]
b,o,t=(open(f'{m}/{k}_place.py').read() for k in('base','mine','their'))
B1="l_,g_,t_=village.plots([x['q'] for x in B if x['r'] is r and x['old']],d_['paths'],r['z'],r.get('walks',{})); "
i=o.index("l_,g_,t_=village.plots("); j=o.index("; ex['lines']+=",i); call=o[i:j]; add=call[call.index(',drawn='):-1]
assert B1 in b; o=o[:i]+B1[:-2]+o[j:]; open(f'{m}/mine2_place.py','w').write(o); open(f'{m}/add','w').write(add)
o=open(f'{m}/mine_village.py').read(); print([l for l in o.split('\n') if 'reach' in l][1][:200])
o=o.replace("seed=5,drawn=None,reach=11.)","seed=5)").replace("Z=unary_union([Polygon(z) for z in zones]); way","Z=unary_union([Polygon(z) for z in zones]); way"); open(f'{m}/mine2_village.py','w').write(o)
