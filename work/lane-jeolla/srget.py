import json,re,time,urllib.request,urllib.parse,urllib.error,os
S=os.environ['S']; o=S+'/ref-sr/w'; os.makedirs(o,exist_ok=True); UA={'User-Agent':'diorama-survey/1.0'}
T=["Sokcho, Seoraksan National Park, Tongil Daebul.jpg","Korea-Seoraksan-Buddha-Statue-02.jpg","Korea-Seoraksan-Buddha-Statue-01.jpg","Seoraksan National Park, Korea - panoramio.jpg","Buddha statue in Seoraksan.jpg","Gate leading to the big Buddha statue.jpg","Buddist Temple Seoraksan.JPG","Korea-Sinheungsa-Hyeonsugyo-01.jpg","Sinheungsa Entrance.jpg","Sinheungsa Courtyard.jpg","Korea-Sinheungsa-Bojero-01.jpg","Seoraksan Park.jpg","Seoraksan National Park Korea 4.jpg","Seoraksan National Park Korea 3.jpg","Seoraksan National Park Korea 2.jpg","Seoraksan National Park Korea 19.jpg","Seoraksan National Park Korea 20.jpg","Seoraksan 설악산 06.jpg","Seoraksan 설악산 03.jpg","Seoraksan 설악산 02.jpg","Korea-Seoraksan-Mount Gwongeumseong-02.jpg","Korea-Seoraksan-Mount Gwongeumseong-01.jpg","Sokcho, Seoraksan National Park, Gwongeumseong.jpg","Seoraksan National Park panorama 3.jpg","Winter Seoraksan 2017.jpg","Korea-Seoraksan-Valley-02.jpg","Seoraksan 09-11.jpg","2010-12-31-SeoraksanNationalPark-SouthKorea.JPG","Sinheungsa Temple (신흥사) in Seoraksan National Park.jpg","Seoraksan National Park trip Feb 2014 13.JPG","Seoraksan National Park trip Feb 2014 24.JPG","Seoraksan National Park trip Feb 2014 29.JPG","Seoraksan National Park trip Feb 2014 42.JPG","Seoraksan National Park trip Feb 2014 87.JPG","Seoraksan National Park trip Feb 2014 98.JPG","Seoraksan National Park 04.jpg","Gwongeumseong Fortress Location.jpg"]
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e: time.sleep(25*(k+1))
L={}
for i in range(0,len(T),40):
    q=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',titles='|'.join('File:'+t for t in T[i:i+40]),prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1280))))
    for p in q['query']['pages'].values():
        if 'imageinfo' in p:
            a=p['imageinfo'][0]; e=a['extmetadata']; g=lambda k:re.sub('<[^>]*>','',str((e.get(k) or {}).get('value',''))); L[p['title'][5:]]=dict(w=a['width'],h=a['height'],lic=g('LicenseShortName'),by=g('Artist')[:60],date=g('DateTimeOriginal')[:20],thumb=a.get('thumburl') or a['url'],gps=(g('GPSLatitude'),g('GPSLongitude')))
json.dump(L,open(S+'/ref-sr/list.json','w'),ensure_ascii=False,indent=0)
for i,t in enumerate(T):
    p=f'{o}/{i:02d}.jpg'
    if t in L and not os.path.exists(p): b=get(L[t]['thumb']); b and open(p,'wb').write(b); time.sleep(7)
    print(i,t,L.get(t,{}).get('date'),L.get(t,{}).get('lic'),L.get(t,{}).get('by'),L.get(t,{}).get('gps'),flush=True)
print('DONE')
