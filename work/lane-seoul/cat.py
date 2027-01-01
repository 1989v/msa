import sys,json,urllib.request,urllib.parse,time
for c in sys.argv[1:]:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',list='categorymembers',cmtitle='Category:'+c,cmlimit=200,format='json'))
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}))); print('##',c,' | '.join(x['title'].replace('File:','') for x in r['query']['categorymembers'])); time.sleep(4)
