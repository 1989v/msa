import sys; m=sys.argv[1]; o=open(f'{m}/mine_village.py').read(); t=open(f'{m}/their_village.py').read()
def r(a,b):
    global o; assert o.count(a)==1,(o.count(a),a); o=o.replace(a,b)
r("from land import W_\n","from land import W_ as ROADS\nW_=dict(ROADS,lane=4.2)\n")
r("seed=5,drawn=None,reach=11.)","seed=5,open_=(),drawn=None,reach=11.)")
r("Z=unary_union([Polygon(z) for z in zones]); way","Z=unary_union([Polygon(z) for z in zones]).buffer(0).difference(unary_union([Polygon(z).buffer(0) for z in open_])); way")
r("e=linemerge(e) if e.geom_type!='LineString' else e; lines=[]","e=[g for g in getattr(e,'geoms',[e]) if g.geom_type=='LineString']; e=linemerge(e) if len(e)>1 else e[0] if e else LineString(); lines=[]")
i=t.index("def earth("); j=t.index("\ndef ",i+5) if "\ndef " in t[i+5:] else len(t); o=o.rstrip('\n')+'\n\n'+t[i:j].rstrip('\n')+'\n'
open(f'{m}/out_village.py','w').write(o)
p=open(f'{m}/out_place.py').read(); a="open_=[np.array(z,float)+r['o'] for z in r.get('open',[])]); hay="; assert p.count(a)==1
p=p.replace(a,a.replace("); hay=",open(f'{m}/add').read()+"); hay=").replace("('open',[])])","('open',[])]")) if False else p.replace(a,a[:-6]+open(f'{m}/add').read()+"); hay="); open(f'{m}/out_place.py','w').write(p); print(p[p.index('l_,g_,t_=village.plots'):][:700])
