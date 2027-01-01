import subprocess
s=open('place.py').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# estimated lots come in with the surveyed outlines, before the ground is painted
i=s.index("    fill_=lambda avoid=(),size=None:"); j=s.index("\n",i)+1; call=s[i:j]; s=s[:i]+s[j:]
r("    along={l['id'] for l in LM if l.get('make')=='arcade'}   # a roofed market street stands among its shops\n","")
i=s.index("; filled=fill_("); j=s.index("        all_=[q for k,q in hl_",i); s=s[:i]+"; print('murals',murals)\n"+s[j:]
r("(filled if hill else fill_())","land.infill(gr,cover,R,allr,[z for r in RG if not r.get('village') for z in r['z']]+[np.array(n['c'][:2])+land.circle(0,0,n['r']+10) for n in nodes if n['id'] not in along]+out_(sp.get('empty',[])),large=[x['q'] for x in B if abs(land.area(x['q']))>700 or float(x['b'].get('height') or 0)>22],town=sp.get('town',0))")
r("m0=len(walls); murals=","murals=")
r("\n    works.ground(base,rel,R,cuts)","\n    along={l['id'] for l in LM if l.get('make')=='arcade'}   # a roofed market street stands among its shops\n    works.ground(base,rel,R,cuts)")
r("[('hill' in x and hut(x['b'],x['q'],x['hill']) or land.block(occ,city,rel,x['b'],x['q'],painted(x['q'].mean(0))),allr.append(x['q'])) for x in fresh]","[(land.block(occ,city,rel,x['b'],x['q'],painted(x['q'].mean(0))),allr.append(x['q'])) for x in fresh]")
i=s.index("; near_=lambda c:spot(c,hill['near'])\n        def hut("); j=s.index("            return bool(g)\n",i)+len("            return bool(g)\n"); s=s[:i]+"; near_=lambda c:spot(c,hill['near'])\n"+s[j:]
r("            hut(b,q,x['hill'])\n","""            g=village.hillhouse(city,rel,q,zlib.crc32(b['osm'].encode()),ht_,hp_,x['hill'],hw_,near_(c),**{k:hill[k] for k in('walls','sheets','flat','gallery') if k in hill},as_=hill.get('as',{}).get(b['osm']))
            if g: land.prism(occ,*g); cnt['hill']=cnt.get('hill',0)+1
""")
open('place.py','w').write(s)
