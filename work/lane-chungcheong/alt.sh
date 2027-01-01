# alt.sh <site> [rounds]: opening view of a place and of Gyeongbokgung in turn, medians and the calmest quarter   (lane env loaded)
n=${2:-6}; f=$S/q/alt-$1.txt; : > $f; uptime
for i in $(seq 1 $n); do if [ $((i%2)) = 0 ]; then a="$1|home=home" b="gyeongbokgung|home=home"; else a="gyeongbokgung|home=home" b="$1|home=home"; fi; bash $T/bench.sh $S/q/alt "$a" "$b" 2>&1 | grep home >> $f; done; uptime
python3 -I - $f <<'P'
import sys,json,statistics as s
D={}; K={}; Q={}
for l in open(sys.argv[1]):
    k=l.split()[0]; j=json.loads(l[l.index('{'):]); D.setdefault(k,[]).extend(a for a,_ in j['ms']); Q.setdefault(k,[]).extend(a for a,b in j['ms'] if b<a*1.7); K[k]=(j['calls'],j['tris'])
for k,v in D.items(): v.sort(); print(k,K[k],len(v),'median',round(s.median(v),1),'quarter',v[len(v)//4],'min',v[0],'| undisturbed runs',len(Q[k]),round(s.median(Q[k]),1) if Q[k] else '-')
P
