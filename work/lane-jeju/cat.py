"""cat.py <name> <category>... : list files of Commons categories, 8 s apart"""
import sys,json,time,urllib.request,urllib.parse,urllib.error,os
out=f"{os.environ['S']}/ref/{sys.argv[1]}.json"; A={}
for k,c in enumerate(sys.argv[2:]):
    if k: time.sleep(8)
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='categorymembers',gcmtitle='Category:'+c,gcmtype='file',gcmlimit=80,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=960,iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal'))
    try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=40))
    except urllib.error.HTTPError as e: print(c,e.code,e.headers.get('Retry-After')); break
    P=d.get('query',{}).get('pages',{}); print('##',c,len(P),d.get('error',{}).get('code',''))
    for p in P.values():
        if 'imageinfo' not in p: continue
        i=p['imageinfo'][0]; A[p['title'][5:]]=dict(url=i.get('thumburl'),lic=i['extmetadata'].get('LicenseShortName',{}).get('value'),date=(i['extmetadata'].get('DateTimeOriginal',{}).get('value') or '')[:10],page=i['descriptionurl']); print('  ',p['title'][5:95],i['width'],i['height'],A[p['title'][5:]]['lic'])
json.dump(A,open(out,'w'),ensure_ascii=False,indent=0)
