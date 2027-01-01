import urllib.request,re,os,time
H={'User-Agent':'Mozilla/5.0 (compatible; diorama-survey)'}; S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju/sc/rm/'); t=open(S+'page.html','rb').read().decode('utf8','ignore')
I=[i for i in dict.fromkeys(re.findall(r'(/bdd/cache/reportages/6579/photos/[^"\'\s)]+\.jpg)',t))]; print(len(I)); n=0
for i in I[:108]:
    f=f'{S}{n:03d}.jpg'; n+=1
    if os.path.exists(f): continue
    try: open(f,'wb').write(urllib.request.urlopen(urllib.request.Request('https://remontees-mecaniques.net'+i,headers=H),timeout=30).read())
    except Exception as e: print(i,e)
    time.sleep(1.2)
