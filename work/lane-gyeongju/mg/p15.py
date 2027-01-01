import os,sys
W=sys.argv[1]; O=sys.argv[2]
def ed(n,R):
    s=open(f'{W}/{n}.3').read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:100]); s=s.replace(a,b)
    open(f'{W}/{n}.out','w').write(s)
s=open(f'{W}/parts.py.3').read(); L=[l for l in s.split('\n') if 'housepaint' in l]; print(L); a=L[0]; assert a.rstrip().endswith(']')
ed('parts.py',[(a,a.rstrip()[:-1]+",'claytile','ocherbrick','blockpaver']")])
s=open(f'{W}/pack.py.3').read(); i=s.index('METRIC={'); j=s.index('}',i); m=s[i:j+1]
ed('pack.py',[(m,m[:-1]+",'claytile','ocherbrick','blockpaver'}"),("**({'town':True} if D['spec'].get('hillside') else {})","**({'town':True} if (D['spec'].get('hillside') or {}).get('gable') is None and D['spec'].get('hillside') else {})")])
o=open(f'{W}/land.py.2').read(); fh=o[o.index('def far_house('):o.index('def suburbs(')]
doc=o[o.index('def suburbs('):]; doc=doc[:doc.index('    r=np.random')]
t=open(f'{W}/land.py.3').read(); td=t[t.index('def suburbs('):]; td=td[:td.index('    r=np.random')]; print(td)
ed('land.py',[(td,fh+doc),("dirt=False,bare=None,slab=(),earth=()","dirt=False,bare=None,slab=(),earth=(),turf=False"),("            M['soil']|=(big(up('bare',2))>.6).astype(np.uint8)\n","            M['soil']|=(big(up('bare',2))>.6).astype(np.uint8)\n            if turf: M['green']|=M['soil']; M['meadow']|=M['soil']&(1-M['forest']); M['soil'][:]=0   # open ground among houses in gardens is grass, not sand\n"),("S.lib[f'far{i}']=('m',m)","S.lib[f'far{i}']=('m',far_house(i) if low else m)")])
ed('place.py',[
("if len(p['line'])>2]); sp['grass']=(sp.get('grass') or [])+g_; sp['plant']=sp.get('plant',[])+t_","if len(p['line'])>2]); g_=village.turf([x['q'] for x in B]) if sp['hillside'].get('gable') else g_; sp['grass']=(sp.get('grass') or [])+g_; sp['plant']=sp.get('plant',[])+[t for t in t_ if not any(np.hypot(t[0]-a,t[1]-b)<r_ for a,b,r_ in sp.get('clear',[]))]"),
("sp.get('hillside') and gr.soften(g_,.45)","sp.get('hillside') and not sp['hillside'].get('gable') and gr.soften(g_,.45)"),
("bare=None if sp.get('infill',True) else [x['q'] for x in B]","bare=None if sp.get('infill',True) else [x['q'] for x in B],turf=bool((sp.get('hillside') or {}).get('gable'))"),
("            g=village.hillhouse(city,","""            if any(np.hypot(c[0]-z[0],c[1]-z[1])<z[2] for z in hill.get('gable',[])):
                [land.prism(occ,*g) for g in village.gablehouse(city,rel,q,zlib.crc32(b['osm'].encode()),hw_,near_(c),b['osm'] in hill.get('timber',[]),tower=hill.get('tower',{}).get(b['osm']),look=hill.get('look',{}).get(b['osm']))]; cnt['hill']=cnt.get('hill',0)+1; continue
            g=village.hillhouse(city,"""),
("        village.hillsteps(walls,rel,[q for k,q in hl_ if k in('footway','path','steps') and spot(q.mean(0),hill['z'])],R,near_)","        if hill.get('gable'): print('garden walls and fences',village.fronts(walls,rel,[(np.asarray(p['line'],float).reshape(-1,2)*[1,-1],village.ROADS[p['kind']]/2) for p in d_['paths'] if p['kind'] in village.ROADS and len(p['line'])>3],hp_,near_))\n        village.hillsteps(walls,rel,[q for k,q in hl_ if k in('footway','path','steps') and spot(q.mean(0),hill['z']) and not(hill.get('gable') and not village.steep(rel,q))],R,near_)"),
("towers=sp.get('towers',True))","towers=sp.get('towers',True),low=sp.get('low_suburbs',False))")])
s=open(f'{W}/palette.ts.3').read(); i=s.index('VARIANT'); j=s.index('{',i)+1
ed('palette.ts',[(s[i:j],s[i:j]+' ocherbrick: 1, blockpaver: 2,'),("sheetroof: 39,","sheetroof: 39, claytile: 40, ocherbrick: 17, blockpaver: 17,"),("sheetroof: [62, 128, 196],","sheetroof: [62, 128, 196], claytile: [198, 98, 62], ocherbrick: [186, 132, 92], blockpaver: [168, 156, 142],")])
