import urllib.request,urllib.parse,time,os,json,sys
S=os.environ['HOME']+'/.cache/msa-diorama/lane-seoul'; UA={'User-Agent':'diorama-survey'}; out=S+'/ref/ntb'
L={}
for f in('nt','nt2'):
    for l in open(f'{S}/ref/{f}/list.txt').read().split('\n'):
        if l: c=l.split('\t'); L[c[0]]=c
src=open(out+'/src.txt','a')
for k in sys.argv[1:]:
    c=L[k]
    if os.path.exists(f'{out}/{k}.jpg'): continue
    try:
        if k[0]=='D': u=c[4]; time.sleep(3)
        else:
            time.sleep(7); q=dict(action='query',format='json',titles='File:'+c[1],prop='imageinfo',iiprop='url',iiurlwidth=3840 if k=='B005' else 1920)
            p=json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(q),headers=UA),timeout=40)); u=next(iter(p['query']['pages'].values()))['imageinfo'][0]['thumburl']; time.sleep(7)
        b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read(); open(f'{out}/{k}.jpg','wb').write(b); src.write('\t'.join(c)+'\n'); src.flush(); print(k,len(b))
    except Exception as e: print('fail',k,e)
