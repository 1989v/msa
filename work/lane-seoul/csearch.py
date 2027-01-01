"""csearch.py [@lat,lon,radius] term... : file names on Commons by search term or by place"""
import json,urllib.request,urllib.parse,time,sys
def q(**k):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(format='json',action='query',**k)); return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'diorama-survey'}),timeout=40))
for s in sys.argv[1:]:
    time.sleep(6)
    if s[0]=='@': a,b,c=s[1:].split(','); r=q(list='geosearch',gscoord=f'{a}|{b}',gsradius=c,gslimit=200,gsnamespace=6); print(s,[m['title'][5:] for m in r.get('query',{}).get('geosearch',[])] or r)
    else: r=q(list='search',srsearch=s,srnamespace=6,srlimit=25); print(s,[m['title'][5:] for m in r.get('query',{}).get('search',[])] or r)
