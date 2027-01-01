import json,numpy as np
F='../../src/pages/place/tour3d/diorama/'
s=open(F+'palette.ts').read(); a="ocherbrick: [206, 136, 78]"; assert a in s; open(F+'palette.ts','w').write(s.replace(a,"ocherbrick: [186, 132, 92]"))
P=[[-124,55],[-128,54],[-133,40],[-131,25],[-121,14],[-108,14],[-102,18],[-104,30],[-107.5,42],[-107.5,46.6],[-116.2,50],[-114.6,55],[-112.6,62.5],[-119.6,65.2]]
c=np.array([-109.9,52.7]); th=np.radians(-21); R_=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]); loc=((np.array(P)-c)@R_).round(2).tolist()
L=open('landmarks.json').read().split('\n'); k=[i for i,l in enumerate(L) if '"id": "dogil-square"' in l][0]; e=json.loads(L[k].rstrip(',')); e['args']['court']=loc; L[k]=json.dumps(e,ensure_ascii=False)+','; open('landmarks.json','w').write('\n'.join(L)); json.loads('\n'.join(L))
q=json.load(open('sites/tour-129489.json')); q['flat']=[[-116,38,60]]; q['paved']=[[[-119.6,65.2],[-112.6,62.5],[-107.5,71],[-111,79],[-117,79]]]; q['view']=[-26,24,35,75,-105,-12]; q['clear']=[[-117,40,20],[6,-26,24]]; json.dump(q,open('sites/tour-129489.json','w'),ensure_ascii=False,indent=1)
