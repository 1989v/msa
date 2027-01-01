"""wiki.py cat <category>… | get <folder> key=File… : lists or fetches Wikimedia pictures to look at, eight seconds apart"""
import sys,json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}; A='https://commons.wikimedia.org/w/api.php?'
def ask(**k): d=json.load(urllib.request.urlopen(urllib.request.Request(A+urllib.parse.urlencode(dict(action='query',format='json',**k)),headers=UA),timeout=40)); time.sleep(8); return d
if sys.argv[1]=='cat':
    for c in sys.argv[2:]: print('##',c,[x['title'] for x in ask(list='categorymembers',cmtitle='Category:'+c,cmlimit=200)['query']['categorymembers']])
else:
    o=sys.argv[2]; T=dict(t.split('=',1) for t in sys.argv[3:]); P={p['title'][5:]:p for p in ask(titles='|'.join('File:'+n for n in T.values()),prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=960)['query']['pages'].values()}
    for k,n in T.items():
        p=P.get(n)
        if not p or 'imageinfo' not in p: print('missing',n); continue
        i=p['imageinfo'][0]; m=i['extmetadata']
        try: b=urllib.request.urlopen(urllib.request.Request(i.get('thumburl') or i['url'],headers=UA),timeout=60).read(); open(f'{o}/{k}.jpg','wb').write(b); print(k,n,'|',m.get('LicenseShortName',{}).get('value'),'|',m.get('DateTimeOriginal',{}).get('value','')[:20],'|',len(b))
        except Exception as e: print(k,'fail',e)
        time.sleep(8)
