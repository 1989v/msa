# get.py <dir> <title>...: medium size pictures from Wikimedia Commons, for looking at only
import json,subprocess,sys,urllib.parse,time
D=sys.argv[1]
def curl(u,*a): return subprocess.run(['curl','-sL','--max-time','60','-A','diorama-survey',*a,u],capture_output=True,text=True).stdout
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',titles='|'.join('File:'+t for t in sys.argv[2:]),prop='imageinfo',iiprop='url|size',iiurlwidth=1920,format='json')); P=json.loads(curl(u))['query']['pages'].values(); L={p['title'][5:]:p['imageinfo'][0] for p in P if 'imageinfo' in p}
for k,t in enumerate(sys.argv[2:]):
    if t not in L: print('no',t); continue
    time.sleep(8); i=L[t]; curl(i.get('thumburl') or i['url'],'-o',f'{D}/{k:02d}.jpg'); print(k,t)
