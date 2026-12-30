"""One pass over the Korea OSM extract: walls, trees, bare ground, bridges and building parts for every place.
python extract.py <south-korea.osm.pbf>   -> $DIORAMA_WORK/../osmx/<id>.json  (x east, y north, metres)"""
import sys, json, os, math, collections, osmium
ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('DIORAMA_OSMX','osmx'); SITES=json.load(open(f'{ROOT}/../../src/pages/place/tour3d/sites.json')); G=.02
SITES=[{**t,**t.get('center',{})} for t in SITES]  # the map may be centred away from the address of the attraction
class X(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.grid=collections.defaultdict(list); s.out={}; s.f=osmium.geom.GeoJSONFactory()
        for t in SITES:
            r=t['radius']; sx=111320*math.cos(math.radians(t['lat'])); b=(t['lon']-r/sx,t['lat']-r/110574,t['lon']+r/sx,t['lat']+r/110574); q=(t['id'],t['lon'],t['lat'],sx,b); s.out[t['id']]=dict(lines=[],trees=[],areas=[],parts=[],points=[],tags={})
            for i in range(int(b[0]//G),int(b[2]//G)+1):
                for j in range(int(b[1]//G),int(b[3]//G)+1): s.grid[(i,j)].append(q)
    def near(s,pts):
        k={(int(x//G),int(y//G)) for x,y in pts}; seen={}
        for c in k:
            for q in s.grid.get(c,()):
                if q[0] not in seen and any(q[4][0]<=x<=q[4][2] and q[4][1]<=y<=q[4][3] for x,y in pts): seen[q[0]]=q
        return seen.values()
    loc=staticmethod(lambda q,pts:[[round((x-q[1])*q[3],1),round((y-q[2])*110574,1)] for x,y in pts])
    def node(s,n):
        t=n.tags
        if t.get('natural')=='tree':
            p=[(n.location.lon,n.location.lat)]
            for q in s.near(p): s.out[q[0]]['trees'].append(s.loc(q,p)[0]+[t.get('leaf_type','')])
        elif t.get('name') and any(k in t for k in('historic','tourism','man_made','natural')) and not any(k in t for k in('shop','highway')):
            p=[(n.location.lon,n.location.lat)]
            for q in s.near(p): s.out[q[0]]['points'].append(dict(name=t['name'],p=s.loc(q,p)[0],**{x:t[x] for x in('historic','tourism','man_made','natural','height','artwork_type') if x in t}))
    def way(s,w):
        t=w.tags; k=None
        if t.get('barrier') in('wall','city_wall','retaining_wall','fence','guard_rail') : k=t['barrier']
        if t.get('historic') in('citywalls','city_wall') or t.get('wall')=='castle_wall': k='city_wall'
        if t.get('natural') in('cliff','tree_row','coastline'): k=t['natural']
        if t.get('man_made') in('pier','breakwater','groyne'): k=t['man_made']
        if t.get('railway') in('rail','subway','light_rail') and t.get('tunnel')!='yes': k='rail'
        if 'highway' in t and t.get('bridge') not in(None,'no'): k='bridge'
        if not k: return
        try: pts=[(n.lon,n.lat) for n in w.nodes]
        except osmium.InvalidLocationError: return
        for q in s.near(pts): s.out[q[0]]['lines'].append(dict(kind=k,osm=f'way/{w.id}',line=s.loc(q,pts),h=t.get('height'),name=t.get('name'),hw=t.get('highway'),closed=w.is_closed()))
    def area(s,a):
        t=a.tags; k=t.get('natural') if t.get('natural') in('sand','beach','bare_rock','scree','shingle','wetland','cliff','scrub') else t.get('landuse') if t.get('landuse') in('farmland','cemetery','construction','orchard') else t.get('leisure') if t.get('leisure') in('pitch','playground','swimming_pool') else 'bridge' if t.get('man_made')=='bridge' else 'part' if 'building:part' in t else 'building' if 'building' in t else 'precinct' if t.get('name') and ('historic' in t or 'heritage' in t or t.get('tourism') in('attraction','museum','theme_park') or t.get('landuse')=='religious' or t.get('amenity')=='place_of_worship' or t.get('leisure') in('park','garden')) else None
        if not k: return
        try: rs=[[(n.lon,n.lat) for n in o] for o in a.outer_rings()]
        except osmium.InvalidLocationError: return
        key=('way/' if a.from_way() else 'relation/')+str(a.orig_id())
        for r in rs:
            for q in s.near(r):
                o=s.out[q[0]]
                if k=='building':
                    e={x:t[x] for x in('building:colour','building:material','roof:shape','roof:colour','roof:material','roof:height','height','building:levels','building:min_level','min_height','name','historic','amenity','tourism','start_date','building:architecture') if x in t}
                    if e: o['tags'][key]=e
                elif k=='part': o['parts'].append(dict(osm=key,ring=s.loc(q,r),**{x:t[x] for x in('height','min_height','building:levels','building:min_level','roof:shape','roof:height','building:part','building:colour','building:material') if x in t}))
                else: o['areas'].append(dict(kind=k,osm=key,ring=s.loc(q,r),surface=t.get('surface'),**({'name':t.get('name')} if k=='precinct' else {})))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); h=X(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
    for i,o in h.out.items(): json.dump(o,open(f'{OUT}/{i}.json','w'),ensure_ascii=False)
    print('places',len(h.out)); 
    for t in SITES: o=h.out[t['id']]; print(t['id'],t['title'],dict(collections.Counter(l['kind'] for l in o['lines'])),'trees',len(o['trees']),dict(collections.Counter(a['kind'] for a in o['areas'])),'parts',len(o['parts']))
