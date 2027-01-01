import sys,json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}
for q in sys.argv[1:]:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',list='categorymembers',cmtitle='Category:'+q,cmlimit=200))
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40)); print('##',q,[x['title'].replace('File:','') for x in d.get('query',{}).get('categorymembers',[])]); time.sleep(5)
