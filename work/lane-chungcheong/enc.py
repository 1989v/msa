import sys,re,html,urllib.request
for u in sys.argv[1:]:
    t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=40).read().decode('utf8','ignore'); t=re.sub(r'(?s)<(script|style).*?</\1>','',t); t=html.unescape(re.sub(r'<[^>]+>','\n',t)); t=re.sub(r'\s*\n\s*','\n',t); print('##',u,len(t)); print(t[:9000])
