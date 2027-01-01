import json,urllib.request,urllib.parse,time
T=["Seoraksan National Park Korea 2.jpg","Seoraksan National Park Korea 3.jpg","Seoraksan National Park Korea 19.jpg","Sokcho, Seoraksan National Park, Tongil Daebul.jpg","Seoraksan Park.jpg","Seoraksan National Park Korea 4.jpg","Buddha statue in Seoraksan.jpg","Seoraksan National Park, Korea - panoramio.jpg"]
u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',titles='|'.join('File:'+t for t in T),prop='imageinfo',iiprop='metadata|size'))
q=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey/1.0'}),timeout=60).read())
for p in q['query']['pages'].values():
    i=p['imageinfo'][0]; m={x['name']:x['value'] for x in i.get('metadata') or []}; print(p['title'],i['width'],i['height'],{k:m.get(k) for k in('Model','FocalLength','FocalLengthIn35mmFilm','GPSLatitude','GPSLongitude','GPSAltitude','GPSImgDirection','DateTimeOriginal')})
