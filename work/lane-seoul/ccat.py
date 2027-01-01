import sys,json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}
def q(**k): time.sleep(7); return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',**k)),headers=UA),timeout=40))
for c in sys.argv[1:]:
    d=q(list='categorymembers',cmtitle='Category:'+c,cmlimit=500)
    L=[m['title'] for m in d['query']['categorymembers']]; print('##',c,len(L)); print('\n'.join(L))
