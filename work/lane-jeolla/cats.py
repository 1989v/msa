import json,sys; sys.argv=['x','/dev/null']
import urllib.request,urllib.parse,time
def api(**k):
    return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',**k)),headers={'User-Agent':'diorama-survey/1.0'}),timeout=40))
import os
for q in os.environ['Q'].split('|'):
    r=api(list='search',srsearch=q,srnamespace=14,srlimit=30); print('##',q); [print('  ',x['title'],x.get('size')) for x in r['query']['search']]; time.sleep(2)
