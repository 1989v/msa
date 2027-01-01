import json
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
ed('village.py',[("as_=None,gallery=False):","as_=None,gallery=False,most=9):"),("    n_=as_[0]-low if as_ else n_;","    n_=as_[0]-low if as_ else min(n_,most);")])
ed('place.py',[
("village.gardens([village.Polygon(x['q']).buffer(0) for x in B],","village.gardens([village.Polygon(x['q']).buffer(0) for x in B]+[village.Polygon(z) for r in RG if not r.get('village') for z in r['z']],"),
("as_=hill.get('as',{}).get(b['osm']))","as_=hill.get('as',{}).get(b['osm']),most=next((z[3] for z in hill.get('cap',[]) if np.hypot(c[0]-z[0],c[1]-z[1])<z[2]),9))"),
("[z for r in RG for z in r['z']],lambda x,y:c0","[z for r in RG for z in r['z']]+[land.circle(*z) for z in h_.get('open',[])],lambda x,y:c0"),
])
r=json.load(open('regions/dongporu.json')); r['rise']=[[2,56,18,5.5]]; json.dump(r,open('regions/dongporu.json','w'),ensure_ascii=False,indent=1)
s=json.load(open('sites/tour-753306.json')); h=s['hillside']; h['cap']=[[8,50,34,1],[7,40,70,2]]; h['open']=[[2,55,25]]
h['walls']=[[4,.34],[3,.2],[0,.08],[7,.09],[1,.06],[2,.05],[16,.12],[5,.02],[6,.02],[9,.02]]; h['sheets']=[[0,.3],[2,.17],[10,.1],[4,.17],[5,.1],[1,.08],[6,.08]]
json.dump(s,open('sites/tour-753306.json','w'),ensure_ascii=False,indent=1)
