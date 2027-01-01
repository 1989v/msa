import json
p=json.load(open('../../src/pages/place/tour3d/diorama/packs.json')); 
def f(o,k=''):
    if isinstance(o,dict):
        for a,b in o.items():
            if 'ganjeolgot-light' in str(a): print(k,a,str(b)[:400])
            f(b,k+'/'+str(a))
    elif isinstance(o,list):
        for i,b in enumerate(o):
            if isinstance(b,dict) and b.get('id')=='ganjeolgot-light': print(k,i,str(b)[:400])
            f(b,k)
f(p)
