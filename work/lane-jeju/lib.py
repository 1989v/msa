import json,os,math
def dump(o,f): open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v,ensure_ascii=False,separators=(", ",": "))}' for k,v in o.items())+'\n}\n')
def put(sid,x,y,item):
    s=json.load(open(f'../../public/dioramas/tours/{sid}.json'))['origin']; item=dict(item); item['lat']=round(s['lat']+y/110574,7); item['lon']=round(s['lon']+x/(111320*math.cos(math.radians(s['lat']))),7)
    L=open('landmarks.json').read().rstrip('\n').split('\n'); assert L[0]=='[' and L[-1]==']'; body=[l.rstrip(',') for l in L[1:-1]]; k=[i for i,l in enumerate(body) if json.loads(l)['id']==item['id']]; t=json.dumps(item,ensure_ascii=False)
    if k: body[k[0]]=t
    else: body.append(t)
    open('landmarks.json','w').write('[\n'+',\n'.join(body)+'\n]\n'); print(item['id'],len(t))
