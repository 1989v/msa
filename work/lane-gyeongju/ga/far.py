import osmium,json,os,numpy as np
S=os.environ['S']+'/ga/'; o=json.load(open('../../public/dioramas/tours/tour-126078.json'))['origin']; k=111320*np.cos(np.radians(o['lat'])); D=5200; out=[]
nodes={}
class A(osmium.SimpleHandler):
    def area(s,a):
        t=a.tags
        if 'building' not in t and 'building:part' not in t: return
        try: L=float(t.get('building:levels','0').split(';')[0]); h=float(t.get('height','0').replace('m','').strip() or 0)
        except ValueError: return
        if L<38 and h<120: return
        for r in a.outer_rings():
            q=[((n.lon-o['lon'])*k,(n.lat-o['lat'])*110574) for n in r]; c=np.mean(q,0)
            if max(abs(c))<D: out.append(dict(id=a.orig_id(),way=a.from_way(),name=t.get('name',''),L=L,h=h,part='building:part' in t,ring=[[round(float(v),1) for v in p] for p in q]))
            break
pbf=os.path.expanduser('~/.cache/msa-diorama/osm/south-korea-latest.osm.pbf'); small=S+'far.osm.pbf'
A().apply_file(small if os.path.exists(small) else pbf,locations=True); json.dump(out,open(S+'far.json','w'),ensure_ascii=False)
for b in sorted(out,key=lambda b:-b['L']): c=np.mean(b['ring'],0); print(b['id'],b['name'],b['L'],b['h'],b['part'],np.round(c),len(b['ring']))
