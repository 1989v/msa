# map lines round the garden in metres from the tour origin, over the relief : osm.py
import osmium,os,json,sys,numpy as np; sys.path.insert(0,'.')
S=os.environ['S']+'/sy/'; la,lo=36.092154,128.680049; KX=111320*np.cos(np.radians(la)); KY=110950.
W={}
class H(osmium.SimpleHandler):
    def way(s,w):
        if not('highway' in w.tags or w.tags.get('natural')=='water' or 'waterway' in w.tags or 'building' in w.tags): return
        q=[(round((n.location.lon-lo)*KX,1),round((n.location.lat-la)*KY,1)) for n in w.nodes if n.location.valid()]
        if any(-900<x<1900 and -900<y<2100 for x,y in q): W[w.id]=dict(k=w.tags.get('highway') or w.tags.get('natural') or w.tags.get('waterway') or 'building',n=w.tags.get('name',''),q=q)
H().apply_file(os.environ['B']+'/osm/south-korea-261230.osm.pbf',locations=True,idx='flex_mem'); json.dump(W,open(S+'osm.json','w'),ensure_ascii=False); print(len(W))
