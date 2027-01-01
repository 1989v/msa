# one place only: extract1.py <id> <dated pbf> ; the base map of the place and its walls, trees and surfaces, nothing of other places
import sys,os,json
from pathlib import Path
sid,pbf=sys.argv[1:3]; here=Path.cwd(); root=here.parents[1]; sites=json.loads((root/'src/pages/place/tour3d/sites.json').read_text()); site=next(s for s in sites if s['id']==sid); site={**site,**site.get('center',{})}
sys.path.insert(0,str(here.parent/'tour3d-data')); import importlib.util as U
def load(name,path): s=U.spec_from_file_location(name,path); m=U.module_from_spec(s); s.loader.exec_module(m); return m
a=load('base',here.parent/'tour3d-data/extract.py'); h=a.Extract(site); h.apply_file(pbf,locations=True,idx='flex_mem'); out=a.export(h,pbf); import inspect
old=json.loads((root/f'public/dioramas/tours/{sid}.json').read_text()); print('new keys',list(out),'old',list(old)); [out.setdefault(k,old[k]) for k in old]; out['origin']={'lat':site['lat'],'lon':site['lon']}; out['radius']=site['radius']; (root/f'public/dioramas/tours/{sid}.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n'); print(out['source'],{k:len(out[k]) for k in('buildings','paths','areas')},out['origin'],out['radius'])
b=load('more',here/'extract.py'); b.SITES=[site]; x=b.X(); x.apply_file(pbf,locations=True,idx='flex_mem'); o=x.out[sid]; json.dump(o,open(f"{os.environ['DIORAMA_OSMX']}/{sid}.json",'w'),ensure_ascii=False); print({k:len(v) for k,v in o.items()})
