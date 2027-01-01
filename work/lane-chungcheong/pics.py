"""python -I pics.py <folder> <direct picture urls...>: save pictures for looking at only"""
import sys,os,time,urllib.request
out=sys.argv[1]; os.makedirs(out,exist_ok=True); n=len(os.listdir(out))
for u in sys.argv[2:]:
    try: b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey','Referer':'/'.join(u.split('/')[:3])+'/'}),timeout=25).read()
    except Exception as e: print('fail',u[-60:],e); continue
    n+=1; open(f'{out}/{n:02d}.jpg','wb').write(b); print(n,len(b),u[-70:]); time.sleep(.5)
