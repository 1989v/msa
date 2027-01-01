import json,os,numpy as np,sys
x=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-125555.json')); W={l['osm']:np.array(l['line'],float) for l in x['lines']}
A,B,C,D,E=[W['way/'+k] for k in('477630800','477619509','477619512','477729484','477630804')]
p=lambda n,q,a,b:print(n,a,q[a:b].round(1).tolist())
p('A',A,0,6); p('A',A,42,54); p('B',B,0,16); p('B',B,70,83); p('C',C,0,5); p('C',C,156,162); p('D',D,0,4); p('D',D,119,125); p('E',E,0,4); p('E',E,18,32); 
i=np.hypot(*(C-[-600,-185]).T).argsort()[:6]; print('seojang',sorted(i.tolist()),C[sorted(i)].round(1).tolist())
d=json.load(open('../../public/dioramas/tours/tour-125555.json'))
for b in d['buildings']:
    q=np.array(b['ring'],float).reshape(-1,2)*[1,-1]; c=q.mean(0)
    if np.hypot(*(c-[551,660]))<60 or np.hypot(*(c-[78,563]))<45 or np.hypot(*(c-[4,-533]))<30: print(b['osm'],b.get('name'),b.get('height'),c.round(),q.min(0).round(),q.max(0).round())
