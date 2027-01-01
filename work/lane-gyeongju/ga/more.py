"""buildings, ways and open grounds of the band round the scene, from the national map extract. more.py <pbf> <out.json> <lat> <lon> <inner> <outer>"""
import osmium,json,sys,math
lat,lon,R0,R1=map(float,sys.argv[3:7]); sx=111320*math.cos(math.radians(lat)); f=osmium.geom.GeoJSONFactory(); O=dict(buildings=[],paths=[],areas=[]); b=(lon-R1/sx,lat-R1/110574,lon+R1/sx,lat+R1/110574)
loc=lambda q:[(round((x-lon)*sx,2),round(-(y-lat)*110574,2)) for x,y in q]; hit=lambda q:any(b[0]<x<b[2] and b[1]<y<b[3] for x,y in q)
class X(osmium.SimpleHandler):
    def way(s,w):
        t=w.tags
        if 'highway' not in t: return
        try: q=[(n.lon,n.lat) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if hit(q): O['paths'].append(dict(line=loc(q),kind=t['highway'],osm=f'way/{w.id}',**{k:t[k] for k in('name','bridge','tunnel','layer','width','lanes','oneway') if k in t}))
    def area(s,a):
        t=a.tags; k='building' if 'building' in t else t.get('amenity') if t.get('amenity')=='parking' else t.get('leisure') if t.get('leisure') in('park','pitch','garden') else t.get('landuse') if t.get('landuse') in('grass','forest','recreation_ground') else t.get('natural') if t.get('natural') in('wood','scrub','beach','sand') else 'plaza' if t.get('highway')=='pedestrian' else None
        if not k: return
        try: rs=[[(n.lon,n.lat) for n in o] for o in a.outer_rings()]
        except osmium.InvalidLocationError: return
        for r in rs:
            if hit(r): O['buildings' if k=='building' else 'areas'].append(dict(ring=loc(r),osm=('way/' if a.from_way() else 'relation/')+str(a.orig_id()),kind=t['building'] if k=='building' else k,**{x:t[x] for x in('height','building:levels','name','building:colour','roof:shape') if x in t}))
X().apply_file(sys.argv[1],locations=True,idx='flex_mem'); json.dump(O,open(sys.argv[2],'w'),ensure_ascii=False); print({k:len(v) for k,v in O.items()})
