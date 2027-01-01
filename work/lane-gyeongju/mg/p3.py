import re,json
F='../../src/pages/place/tour3d/diorama/'
HP=['150,182,200','156,196,180','222,184,180','226,216,196','222,222,218','204,176,104','172,168,192','214,186,162','98,160,164','74,116,162','104,158,124','196,112,140','178,134,78','158,160,162','92,68,56','118,60,54']
SR=['86,130,166','56,56,60','82,136,122','102,94,86','186,108,72','124,160,186','100,70,58','188,188,182','76,114,92','134,131,125','96,172,132','40,96,160','84,86,92','172,60,50','214,176,70','90,110,120']
v=lambda T:','.join('vec3(%s)'%','.join(x+'.' for x in t.split(',')) for t in T)
s=open(F+'surface.glsl.ts').read()
s=re.sub(r'const vec3 HOUSE\[16\]=vec3\[16\]\(.*\);\n',lambda m:'const vec3 HOUSE[16]=vec3[16](%s);\n'%v(HP),s); s=re.sub(r'const vec3 SHEET\[16\]=vec3\[16\]\(.*\);\n',lambda m:'const vec3 SHEET[16]=vec3[16](%s);\n'%v(SR),s)
for a,b in [("gRough=.86; return c*.80; }","gRough=.86; return c*.76; }"),("gRough=.55; return c*.80*(.88+.24*n2.z); }","gRough=.60; return c*.72*(.88+.24*n2.z); }"),
 ("L(vec3(124.,122.,118.)),L(vec3(150.,147.,141.)),n1.z)","L(vec3(104.,102.,98.)),L(vec3(128.,125.,119.)),n1.z)"),("L(vec3(92.,90.,86.)),R01(n0.y,.52,.80)*.6)","L(vec3(80.,79.,75.)),R01(n0.y,.52,.80)*.6)")]:
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
open(F+'surface.glsl.ts','w').write(s)
s=open('village.py').read(); a="def poles(g,I,"; assert s.count(a)==1
s=s.replace(a,'''def gardens(houses,ways,seed=9,share=.8):
    """overgrown plots between the houses of a hillside village: what lies away from every wall and way. Returns rings without holes and places for bushes and small trees"""
    H_=unary_union([h.buffer(1.5) for h in houses]); near=unary_union([h.buffer(12,quad_segs=3) for h in houses]).buffer(-4); g=near.difference(H_).difference(unary_union([LineString(q).buffer(w,quad_segs=2) for q,w in ways])).buffer(-1.4,quad_segs=2).buffer(1.4,quad_segs=2); r=np.random.default_rng(seed); R=[]; X=[]
    for p in getattr(g,'geoms',[g]):
        if p.area<14 or (p.area<300 and r.random()>share): continue
        cuts=[LineString([(h.centroid.x,-1e4),(h.centroid.x,1e4)]).buffer(.02) for h in map(Polygon,p.interiors)]; k=p.difference(unary_union(cuts)) if cuts else p; R+=[np.array(v.exterior.coords)[:-1] for v in getattr(k,'geoms',[k]) if v.area>3]; a,b,c,d=p.bounds; q=p.buffer(-.7)
        for _ in range(min(400,int((c-a)*(d-b)/16)+1)):
            x,y=r.uniform(a,c),r.uniform(b,d)
            if q.contains(Point(x,y)): X.append([float(x),float(y),'broadleaved' if r.random()<.8 else 'needleleaved',float(r.uniform(.22,.42) if r.random()<.72 else r.uniform(.5,.85))])
    return R,X
'''+a); open('village.py','w').write(s)
s=open('place.py').read(); a="    flat=[(x['c'][0]+f[0],x['c'][1]+f[1],f[2]) for x in B if x['v'] is not None"; assert s.count(a)==1
s=s.replace(a,"""    if sp.get('hillside'):
        g_,t_=village.gardens([village.Polygon(x['q']).buffer(0) for x in B],[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS.get(p['kind'],2.4)/2+1.) for p in d_['paths'] if len(p['line'])>2]); sp['grass']=(sp.get('grass') or [])+g_; sp['plant']=sp.get('plant',[])+t_
"""+a); open('place.py','w').write(s)
p='sites/tour-1997221.json'; s=json.load(open(p)); h=s.pop('hill'); h['max']=3000; h['as'].update({'way/1147590323':[2,72+(16<<7)]}); s.update(hill=True,hillside=h,infill=False); json.dump(s,open(p,'w'),ensure_ascii=False,indent=1)
