import osmium,sys,re
la,lo=34.749241,127.749034
class H(osmium.SimpleHandler):
    def w(s,o,t):
        try: p=[(n.lon,n.lat) for n in o.nodes if n.location.valid()]
        except Exception: return
        if not p: return
        x=(sum(a for a,_ in p)/len(p)-lo)*111320*.8217; y=(sum(b for _,b in p)/len(p)-la)*110574
        if abs(x)<900 and abs(y)<1100 and ('building' in t or 'tourism' in t) and ('name' in t or 'building:levels' in t): print(o.id,round(x),round(y),{k:v for k,v in t.items() if k in('name','name:en','building','building:levels','height','tourism','old_name')})
    def way(s,o): t=dict(o.tags); (('building' in t or 'tourism' in t) and s.w(o,t))
    def node(s,o):
        t=dict(o.tags)
        if 'tourism' in t or 'hotel' in str(t).lower():
            x=(o.location.lon-lo)*111320*.8217; y=(o.location.lat-la)*110574
            if abs(x)<900 and abs(y)<1100: print('node',o.id,round(x),round(y),t.get('name'),t.get('tourism'))
H().apply_file(sys.argv[1],locations=True)
