import osmium,json,sys,numpy as np
out={}
class W(osmium.SimpleHandler):
    def way(s,w):
        t=w.tags
        if t.get('name')=='광안대로' or (t.get('bridge') and t.get('highway') in('trunk','motorway','trunk_link','motorway_link')):
            try: q=[(n.lon,n.lat) for n in w.nodes]
            except osmium.InvalidLocationError: return
            if 129.09<q[0][0]<129.15 and 35.12<q[0][1]<35.18: out[w.id]=dict(q=q,t=dict(t))
W().apply_file(sys.argv[1],locations=True)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
