#!/usr/bin/env python3
"""Extract OSM footprints, with no fabricated geometry. Python: osmium, shapely."""
import argparse, json, math, re
from pathlib import Path
import osmium
from shapely.geometry import shape, box, mapping
from shapely.ops import transform
from shapely import make_valid
from geometry import clean_dataset

class Extract(osmium.SimpleHandler):
    def __init__(self, site):
        super().__init__(); self.site=site; self.features={}; self.named=[]
        self.sx=111320*math.cos(math.radians(site['lat'])); self.sy=110574
        r=site['radius']; self.bounds=box(site['lon']-r/self.sx,site['lat']-r/self.sy,site['lon']+r/self.sx,site['lat']+r/self.sy)
        self.factory=osmium.geom.GeoJSONFactory()
    def local(self,x,y,z=None): return ((x-self.site['lon'])*self.sx,(self.site['lat']-y)*self.sy)
    def keep(self,key,geom,tags,kind):
        if not geom.is_valid: geom=make_valid(geom)
        if not geom.intersects(self.bounds): return
        geom=transform(self.local,geom.intersection(self.bounds))
        self.features[key]={'osm':key,'kind':kind,'tags':tags,'geometry':mapping(geom)}
    def way(self,w):
        t=dict(w.tags)
        if not ('highway' in t or 'waterway' in t): return
        try: self.keep('way/'+str(w.id),shape(json.loads(self.factory.create_linestring(w))),t,'path')
        except (RuntimeError,ValueError): pass
    def area(self,a):
        t=dict(a.tags); kind=None
        if 'building' in t or 'building:part' in t: kind='building'
        elif t.get('natural')=='water' or 'water' in t: kind='water'
        elif t.get('landuse') in ('forest','grass','meadow') or t.get('natural') in ('wood','scrub','grassland'): kind='forest' if t.get('natural')=='wood' or t.get('landuse')=='forest' else 'grass'
        elif t.get('leisure') in ('park','garden'): kind='grass'
        elif t.get('amenity')=='parking': kind='parking'
        elif t.get('highway')=='pedestrian': kind='plaza'
        if not kind:return
        try:self.keep(('way/' if a.from_way() else 'relation/')+str(a.orig_id()),shape(json.loads(self.factory.create_multipolygon(a))),t,kind)
        except (RuntimeError,ValueError):pass

def edition(pbf):
    """Date and address of the Geofabrik extract, read from its file name south-korea-YYMMDD.osm.pbf"""
    d=re.search(r'south-korea-(\d\d)(\d\d)(\d\d)\.osm\.pbf$',str(pbf))
    if not d:raise SystemExit('Keep the dated Geofabrik file name: south-korea-YYMMDD.osm.pbf')
    return {'extractUrl':f'https://download.geofabrik.de/asia/{d[0]}','extractDate':'20'+'-'.join(d.groups())}
def flat(coords):return [round(n,2) for xy in coords for n in xy[:2]]
def export(h,pbf):
    out={'buildings':[],'paths':[],'areas':[],'source':{'name':'© OpenStreetMap contributors','url':'https://www.openstreetmap.org/copyright','license':'ODbL-1.0','licenseUrl':'https://opendatacommons.org/licenses/odbl/1-0/',**edition(pbf)},'origin':{'lat':h.site['lat'],'lon':h.site['lon']},'radius':h.site['radius'],'coordinateSystem':'x east, z south; metres; local equirectangular','limitations':['OSM footprints are not surveyed building dimensions.','Building heights are included only when tagged; terrain elevation is unavailable.']}
    for f in h.features.values():
        g=f['geometry'];t=f['tags'];kind=f['kind'];meta={'osm':f['osm']}
        if t.get('tunnel')=='yes' or t.get('location')=='underground': continue
        if t.get('building:part') and any(other['osm']!=f['osm'] and other['tags'].get('building') and not other['tags'].get('building:part') and shape(other['geometry']).buffer(0.1).covers(shape(g)) for other in h.features.values()): continue
        if t.get('name'):meta['name']=t['name']
        if kind=='path':
            lines=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
            if g['type'] not in ('LineString','MultiLineString'):continue
            for line in lines:out['paths'].append({'line':flat(line),'kind':t.get('highway',t.get('waterway','path')),**meta})
        else:
            polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
            if g['type'] not in ('Polygon','MultiPolygon'):continue
            for p in polys:
                item={'ring':flat(p[0]),**meta}
                if len(p)>1:item['holes']=[flat(r) for r in p[1:]]
                if kind=='building':
                    for tag,key in [('height','height'),('building:levels','levels')]:
                        try:item[key]=float(t[tag].replace(' m',''))
                        except (KeyError,ValueError):pass
                    if t.get('roof:shape'):item['roof']=t['roof:shape']
                    item['kind']=t.get('building','yes');out['buildings'].append(item)
                else:out['areas'].append({'kind':kind,**item})
    return clean_dataset(out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('pbf');p.add_argument('--site',default='gyeongbokgung');args=p.parse_args()
    root=Path(__file__).resolve().parents[2];sites=json.loads((root/'src/pages/place/tour3d/sites.json').read_text());site=next(s for s in sites if s['id']==args.site);site={**site,**site.get('center',{})}
    h=Extract(site);h.apply_file(args.pbf,locations=True,idx='flex_mem');out=export(h,args.pbf)
    dest=root/'public/dioramas/tours'/f"{site['id']}.json";dest.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
    evidence={'site':site['id'],'features':list(h.features.values())};(Path('/tmp/kr-travel-1228/tour3d')/f"{site['id']}-evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps({'site':site['id'],'buildings':len(out['buildings']),'paths':len(out['paths']),'areas':len(out['areas'])}))
