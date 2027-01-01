import osmium,sys,math,json
LAT,LON=float(sys.argv[2]),float(sys.argv[3]); K=111320*math.cos(math.radians(LAT)); out=[]
class Hd(osmium.SimpleHandler):
    def area(s,a):
        t=a.tags
        if 'building' not in t: return
        try: r=next(iter(a.outer_rings())); q=[((n.lon-LON)*K,(n.lat-LAT)*111320) for n in r][:-1]
        except Exception: return
        x=sum(p[0] for p in q)/len(q); y=sum(p[1] for p in q)/len(q)
        if max(abs(x),abs(y))<4200: out.append(dict(q=[[round(a_,1),round(b_,1)] for a_,b_ in q],b=t['building'],l=t.get('building:levels'),h=t.get('height'),n=t.get('name')))
h=Hd(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem'); json.dump(out,open(sys.argv[4],'w'),ensure_ascii=False); print(len(out))
