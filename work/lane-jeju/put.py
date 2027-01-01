import json,sys,os,math
# put.py <site> x y '<json item>' [ringfile]: writes one landmark line, position given in metres from the site centre
sid,x,y,item=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),json.loads(sys.argv[4]); s=[a for a in json.load(open('../../src/pages/place/tour3d/sites.json')) if a['id']==sid][0]
item['lat']=round(s['lat']+y/110574,7); item['lon']=round(s['lon']+x/(111320*math.cos(math.radians(s['lat']))),7)
if len(sys.argv)>5: item.setdefault('args',{})['ring']=[[round(a-(x if i in(0,3,7) else y if i in(1,4,8) else 0),2) for i,a in enumerate(r)] for r in json.load(open(sys.argv[5]))]
L=open('landmarks.json').read().rstrip('\n').split('\n'); assert L[0]=='[' and L[-1]==']'
body=[l.rstrip(',') for l in L[1:-1]]; k=[i for i,l in enumerate(body) if json.loads(l)['id']==item['id']]; t=json.dumps(item,ensure_ascii=False)
if k: body[k[0]]=t
else: body.append(t)
open('landmarks.json','w').write('[\n'+',\n'.join(body)+'\n]\n'); print(item['id'],len(t))
