"""python commons.py <out.json> <category>… : files of Commons categories (and sub-categories one level down) with size, licence, author, date and thumbnail address"""
import json,sys,urllib.request,urllib.parse,time,urllib.error
UA={'User-Agent':'diorama-survey/1.0'}
def api(**k):
    for i in range(5):
        try: r=json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',**k)),headers=UA),timeout=40)); time.sleep(7); return r
        except urllib.error.HTTPError as e: time.sleep(20*(i+1))
    raise SystemExit('refused')
out={}; todo=[(c,0) for c in sys.argv[2:]]
while todo:
    c,d=todo.pop(0); r=api(list='categorymembers',cmtitle='Category:'+c,cmlimit=400); m=r['query']['categorymembers']; f=[x['title'] for x in m if x['ns']==6]; sub=[x['title'][9:] for x in m if x['ns']==14]; print(c,'files',len(f),'sub',sub,flush=True)
    if d<1: todo+=[(s,d+1) for s in sub]
    for i in range(0,len(f),40):
        q=api(titles='|'.join(f[i:i+40]),prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=640)
        for p in q['query']['pages'].values():
            if 'imageinfo' in p: a=p['imageinfo'][0]; e=a['extmetadata']; g=lambda k:(e.get(k) or {}).get('value',''); out[p['title'][5:]]=dict(w=a['width'],h=a['height'],lic=g('LicenseShortName'),by=__import__('re').sub('<[^>]*>','',g('Artist'))[:60],date=g('DateTimeOriginal')[:19],thumb=a['thumburl'],url=a['url'],cat=c)
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=0); print(len(out))
