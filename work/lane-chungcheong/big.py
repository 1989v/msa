"""big.py <out dir> <width> key=Title...: larger copies, looked at only"""
import sys; A=sys.argv; sys.argv=['get','q:']  # reuse the polite fetch
src=open(__file__.replace('big.py','get.py')).read().split("if sys.argv[1][:2]")[0]; exec(src)
out,w,*T=A[1:]
P={p['title'][5:]:p for p in api(titles='|'.join('File:'+t.split('=',1)[1] for t in T),prop='imageinfo',iiprop='url|size',iiurlwidth=int(w))['query']['pages'].values()}
for t in T:
    k,n=t.split('=',1); i=P[n]['imageinfo'][0]; print(k,i['width'],i['height']); time.sleep(8); b=go(i['thumburl'] if i['width']>int(w) else i['url']); open(f'{out}/{k}.jpg','wb').write(b); print(len(b))
