"""ground heights around the garden houses, as the baker draws them"""
import sys,os,json,numpy as np; sys.path.insert(0,'.'); import land
S=os.path.expandvars('$S/'); sys.argv=['x']
site=json.load(open('sites/tour-128834.json')); rg=json.load(open('regions/juknokwon.json')); sp=json.load(open('sites.json')) if os.path.exists('sites.json') else {}
lat,lon=rg['origin']['lat'],rg['origin']['lon']; print({k:(v if len(str(v))<160 else '...') for k,v in site.items()}.keys(), lat,lon,len(rg.get('pins',[])))
L=json.load(open('landmarks.json')); L=L['tour-128834'] if isinstance(L,dict) else L; L=[l for l in L if str(l.get('id','')).startswith('jn-')]
print([ (l['id'],{k:l[k] for k in l if k in('at','c','o','osm','lat','lon','pos','x')}) for l in L if 'gwang' in l['id'] or 'usong' in l['id']], rg['pins'][:3])
R=next((int(a) for a in [os.environ.get('RR','450')]),450); ml=111320*np.cos(np.radians(lat)); P=[]
for l in L:
    if l.get('lat'): P.append((l['id'],(l['lon']-lon)*ml,(l['lat']-lat)*111320,l.get('flat',0),l.get('turn',0)))
flat=[tuple(f) for f in rg['level']]+[(x,y,f) for _,x,y,f,_ in P if f]; flat.sort(key=lambda f:-f[2])
rel=land.Relief(lat,lon,R,flat,[],[],site.get('hill',False)); z0=float(rel.at(0,0)); rel.settle(pins=[(a,b,h) for a,b,h in rg['pins']])
for n,x,y,f,t in P:
    if any(k in n for k in('heon','dang','pung','sig','song','pav','hall','stay','tea','wash')):
        a=np.radians(t); z=float(rel.at(x,y)); q=[float(rel.at(x+np.cos(a)*u-np.sin(a)*v,y+np.sin(a)*u+np.cos(a)*v))-z for u,v in((-6,-4),(0,-4),(6,-4),(6,4),(-6,4))]; print(n,round(x),round(y),'flat',f,'z',round(z,2),np.round(q,2), 'pins near',[tuple(p) for p in rg['pins'] if np.hypot(p[0]-x,p[1]-y)<20][:4])
