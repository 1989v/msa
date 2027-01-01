# list.py <category or search>...: names and sizes of Commons pictures
import json,subprocess,sys,urllib.parse,time
def api(**k): return json.loads(subprocess.run(['curl','-sL','--max-time','60','-A','diorama-survey','https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(k,format='json'))],capture_output=True,text=True).stdout)
for i,q in enumerate(sys.argv[1:]):
    if i: time.sleep(8)
    g=dict(generator='categorymembers',gcmtitle=q,gcmtype='file',gcmlimit=200) if q.startswith('Category:') else dict(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=100)
    j=api(action='query',prop='imageinfo',iiprop='size|timestamp',**g).get('query',{}).get('pages',{}).values(); print('##',q,len(j))
    for p in sorted(j,key=lambda p:p['title']): v=p.get('imageinfo',[{}])[0]; print(p['title'][5:],v.get('width'),v.get('height'))
