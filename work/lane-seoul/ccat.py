"""ccat.py category... : files and subcategories of a Commons category"""
import json,urllib.request,urllib.parse,time,sys
for s in sys.argv[1:]:
    time.sleep(8); u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',list='categorymembers',cmtitle='Category:'+s,cmlimit=300,cmtype='file|subcat'))
    try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=40)); print('##',s,[m['title'].replace('File:','') for m in r['query']['categorymembers']])
    except Exception as e: print('##',s,'fail',e)
