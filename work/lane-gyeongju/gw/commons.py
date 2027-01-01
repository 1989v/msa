import json,subprocess,sys,urllib.parse,time
D=sys.argv[1]; n=0; seen=set()
for q in sys.argv[2:]:
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=30,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=1200,format='json'))
    t=subprocess.run(['curl','-sL','--max-time','40','-A','diorama-survey',u],capture_output=True,text=True).stdout; time.sleep(8)
    try: P=json.loads(t).get('query',{}).get('pages',{}).values()
    except ValueError: print('bad',t[:100]); continue
    for p in P:
        i=p['imageinfo'][0]
        if p['title'] in seen: continue
        seen.add(p['title']); print(n,p['title'],i['width'],i['height'],i['extmetadata'].get('GPSLatitude',{}).get('value'),i['extmetadata'].get('GPSLongitude',{}).get('value'),i.get('thumburl')); n+=1
