import sys,re,html,urllib.request
u,*k=sys.argv[1:]; t=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=30).read().decode('utf8','ignore')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S); t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t))); print(len(t))
for w in k:
    for m in list(re.finditer(w,t))[:7]: print(w,'|',t[max(0,m.start()-130):m.end()+210])
