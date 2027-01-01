import json,re,time,urllib.request,urllib.parse,urllib.error,os,sys
S=os.environ.get('S') or sys.argv[1]; o=S+'/ref-ev/w'; os.makedirs(o,exist_ok=True); UA={'User-Agent':'diorama-survey/1.0'}
T=["20240115 에버랜드 포시즌스 가든 무대 전경.jpg","20240115 에버랜드 포시즌스 가든 앞 정원 전경.jpg","20240115 에버랜드 회전목마.jpg","20240115 티익스프레스.jpg","20240115 장미정원으로 가는 길.jpg","20240115 겨울의 장미정원.jpg","20240115 나는 코끼리와 관람차.jpg","20241009 용인 에버랜드.jpg"]+[f"240115 Everland etc 0{i}.jpg" for i in range(1,9)]+["Entrance of Everland.jpg","Everland holland village.jpg","Everland festival stage (1).jpg","Everland festival stage (2).jpg","Everland Magic tree.jpg","Everland marry-go-round.jpg","Everland ferris wheel (1).jpg","Everland magic cookie house.jpg","Everland magic swing.jpg","Everland skyway.jpg"]+[f"Everland garden ({i}).{'JPG' if i<5 else 'jpg'}" for i in range(1,8)]+[f"Everland texpress ({i}).jpg" for i in range(1,5)]+["T Express (Everland).jpg","T Express 1.jpg","T Express 2.jpg","T Express 3.jpg","T Express downhill.jpg","T Express Everland Resort.jpg","T Express Everland.jpg","T Express June 13, 2024.jpg","T Express lift hill.jpg","T Express station at Everland.jpg","T Express station.jpg","Everland Theme Park in Seoul.jpg","Everland rose garden (1).jpg","Everland rose garden (2).jpg"]+[f"Everland enterance ({i}).JPG" for i in range(1,6)]
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e: time.sleep(25*(k+1))
L={}
for i in range(0,len(T),40):
    q=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',titles='|'.join('File:'+t for t in T[i:i+40]),prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=960)))); time.sleep(7)
    for p in q['query']['pages'].values():
        if 'imageinfo' in p: a=p['imageinfo'][0]; e=a['extmetadata']; g=lambda k:re.sub('<[^>]*>','',(e.get(k) or {}).get('value','')); L[p['title'][5:]]=dict(w=a['width'],h=a['height'],lic=g('LicenseShortName'),by=g('Artist')[:60],date=g('DateTimeOriginal')[:20],gps=(g('GPSLatitude'),g('GPSLongitude')),thumb=a['thumburl'])
json.dump(L,open(S+'/ref-ev/list.json','w'),ensure_ascii=False,indent=0)
for i,t in enumerate(T):
    p=f'{o}/{i:02d}.jpg'
    if t in L and not os.path.exists(p): b=get(L[t]['thumb']); b and open(p,'wb').write(b); time.sleep(7)
    print(i,t,L.get(t,{}).get('date'),L.get(t,{}).get('lic'),L.get(t,{}).get('by'),L.get(t,{}).get('gps'),flush=True)
