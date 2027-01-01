import urllib.request,json,sys,os,time
out=sys.argv[1]; H={'User-Agent':'diorama-survey'}
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=25).read()
idx={}
for i in sys.argv[2:]:
    try: d=json.loads(get(f'https://place.1989v.com/api/search/attractions/{i}'))['data']
    except Exception as e: print(i,e); continue
    s=json.dumps(d,ensure_ascii=False); import re
    u=[]; [u.append(x) for x in re.findall(r'https?://tong\.visitkorea[^"\\]+?\.(?:jpg|JPG|jpeg|png)',s) if x not in u]
    a=d.get('attraction') or d; n=a.get('title') or a.get('name'); k=0
    for x in u[:14]:
        try: open(f'{out}/{i}-{k}.jpg','wb').write(get(x.replace('http://','https://'))); k+=1; time.sleep(.4)
        except Exception as e: print(x,e)
    print(i,n,len(u),k)
