"""geo.py <lat> <lon> <category>… : where the pictures of Wikimedia categories were taken, in metres from a place"""
import sys,json,urllib.request,urllib.parse,time,math
UA={'User-Agent':'diorama-survey'}; A='https://commons.wikimedia.org/w/api.php?'; LA,LO=float(sys.argv[1]),float(sys.argv[2])
def ask(**k): d=json.load(urllib.request.urlopen(urllib.request.Request(A+urllib.parse.urlencode(dict(action='query',format='json',**k)),headers=UA),timeout=40)); time.sleep(8); return d
for c in sys.argv[3:]:
    T=[x['title'] for x in ask(list='categorymembers',cmtitle='Category:'+c,cmlimit=300)['query']['categorymembers'] if x['title'].startswith('File:')]
    for i in range(0,len(T),45):
        d=ask(titles='|'.join(T[i:i+45]),prop='coordinates|imageinfo',coprimary='all',colimit=200,iiprop='size|extmetadata',iiextmetadatafilter='DateTimeOriginal|LicenseShortName')
        for p in sorted(d['query']['pages'].values(),key=lambda p:p['title']):
            q=p.get('coordinates'); j=p.get('imageinfo',[{}])[0]; m=j.get('extmetadata',{}); xy=(round((q[0]['lon']-LO)*111320*math.cos(math.radians(LA))),round((q[0]['lat']-LA)*110990)) if q else None
            print(p['title'][5:],'|',xy,'|',j.get('width'),j.get('height'),'|',m.get('DateTimeOriginal',{}).get('value','')[:12],'|',m.get('LicenseShortName',{}).get('value'))
