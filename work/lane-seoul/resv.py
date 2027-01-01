import json,subprocess,os,sys,math
sys.path.insert(0,'.'); import landmarks
G=lambda c:{l['id']:l for l in json.loads(subprocess.run(['git','show',f'{c}:./landmarks.json'],capture_output=True,text=True).stdout)}
mv=lambda a,b:(round(math.hypot((a['lat']-b['lat'])*110574,(a['lon']-b['lon'])*88500),1),round(abs((a.get('turn',-90)-b.get('turn',-90)+180)%360-180),1)) if 'lat' in a and 'lat' in b else ('?','?')
# what the resetting commit moved
p,c=G('f91992e98^'),G('f91992e98'); print('moved by the reset:',[(k,p[k].get('from',[''])[0],mv(p[k],c[k])) for k in p if k in c and (p[k].get('lat'),p[k].get('lon'),p[k].get('turn'))!=(c[k].get('lat'),c[k].get('lon'),c[k].get('turn')) and (mv(p[k],c[k])[0]>.3 or mv(p[k],c[k])[1]>.3)])
# what a rerun would move now
open(os.environ['S']+'/lm_try.json','w').write(open('landmarks.json').read()); args=[a for a in sys.argv[1:]]
landmarks.resolve(os.environ['S']+'/lm_try.json',args[0],args[1]); a=G('HEAD'); b={l['id']:l for l in json.load(open(os.environ['S']+'/lm_try.json'))}
print('would move now:'); [print('  ',k,a[k].get('from'),a[k].get('face'),a[k].get('turn'),mv(a[k],b[k])) for k in a if 'from' in a[k] and 'lat' in a[k] and (mv(a[k],b[k])[0]>.3 or mv(a[k],b[k])[1]>.3)]
