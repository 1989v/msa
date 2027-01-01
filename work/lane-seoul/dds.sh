. ~/.cache/msa-diorama/lane-seoul.sh
python - <<'P'
import json,urllib.request,urllib.parse,time
UA={'User-Agent':'diorama-survey'}
for c in('Category:Dongdaemun Design Plaza','Category:Dongdaemun History & Culture Park','Category:Dongdaemun Design Plaza & Park','Category:Dongdaemun History and Culture Park'):
    time.sleep(7); u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',list='categorymembers',cmtitle=c,cmtype='subcat|file',cmlimit=100))
    d=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()); L=d.get('query',{}).get('categorymembers',[]); print(c,len(L),[x['title'] for x in L if x['ns']==14])
P
sleep 8
python $S/csearch.py $S/ref/dd2 B 40 "Dongdaemun Design Plaza aerial" "Dongdaemun History Culture Park" "동대문디자인플라자" "DDP Seoul Zaha Hadid" "Dongdaemun Design Plaza park lawn" "이간수문"
