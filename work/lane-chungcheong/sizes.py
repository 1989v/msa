import json,os
os.chdir(os.environ['LANE_ROOT']+'/portal-fe'); d=json.load(open('src/pages/place/tour3d/diorama/packs.json')); k='tour-132183'
def walk(o,out):
    if isinstance(o,dict): [walk(v,out) for v in o.values()]
    elif isinstance(o,list): [walk(v,out) for v in o]
    elif isinstance(o,str): out.append(o)
p=d.get(k) or d['sites'][k] if 'sites' in d else d.get(k); out=[]; walk(p,out); fs=os.listdir('public/dioramas/packs'); r=[]
for s in set(out):
    b=s.split('/')[-1]; m=[f for f in fs if f==b or (len(b)>7 and b in f)]
    r+=[(os.path.getsize('public/dioramas/packs/'+f),f) for f in m]
r=sorted(set(r))[::-1]; print(json.dumps(p)[:300]); print(len(r),round(sum(a for a,_ in r)/1024),'KB'); [print(round(a/1024),f) for a,f in r[:9]]
