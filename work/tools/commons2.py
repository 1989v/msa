import sys,json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}
for q in sys.argv[1:]:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',list='search',srsearch=q,srnamespace='6|14',srlimit=12))
    try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
    except Exception as e: print('##',q,'fail',e); break
    print('##',q,d.get('error',''),[x['title'] for x in d.get('query',{}).get('search',[])]); time.sleep(6)
