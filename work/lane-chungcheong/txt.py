import sys,re,html,urllib.request
u,*K=sys.argv[1:]
s=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=40).read(); s=s.decode('utf8','replace')
t=html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style).*?</\1>',' ',s))); t=re.sub(r'\s+',' ',t)
for k in K:
    for m in list(re.finditer(k,t))[:6]: print('*',t[max(0,m.start()-260):m.end()+420]); print()
