import json,re
def ed(n,R):
    s=open(n).read()
    for a,b in R: assert s.count(a)==1,(n,s.count(a),a[:90]); s=s.replace(a,b)
    open(n,'w').write(s)
ed('pack.py',[("'bloomw','blossom'}","'bloomw','blossom','claytile','ocherbrick','blockpaver'}")])
s=open('sights.py').read(); i=s.index("    if court:\n        from shapely.geometry import Polygon,box as rect,Point"); j=s.index("    a0,a1=x+W_/2-.1,-w/2+.1; box(g",i); body=s[i:j]; s=s[:i]+s[j:]
s=s.replace("brick='ocherbrick',court=None,seed=2):","brick='ocherbrick',seed=2):")
b=[l[4:] for l in body.split('\n')[1:] if l.strip()]
fn='''def pavedsquare(court=(),planters=(),step=5.2,seed=3):
    """paving of a square laid over level ground: blocks with bands of red brick, a kerb and wooden boxes of flowers. court: outline, planters: [x, y]"""
'''+'\n'.join(b).replace("for u,v in((-10.8,-7.),(-7.2,-7.8),(-15.6,-10.),(-14.2,-18.),(-1.,-23.),(-12.,-26.)):","for u,v in planters:").replace("np.arange(-60,30,5.2)","np.arange(-60,60,step)").replace("Q=Polygon(court).buffer(0); z=.07","S=H.Scene(); g=S.g('b'); r=np.random.default_rng(seed); Q=Polygon(court).buffer(0); z=.12")+'\n    return S,None,[]\n'
a="def clockgate("; assert s.count(a)==1; s=s.replace(a,fn+a); open('sights.py','w').write(s); print(fn[:1500])
L=open('landmarks.json').read().split('\n'); k=[i for i,l in enumerate(L) if '"id": "dogil-gate"' in l][0]; e=json.loads(L[k].rstrip(',')); c=e['args'].pop('court'); L[k]=json.dumps(e,ensure_ascii=False)+','
f=dict(e,id='dogil-square',name='',make='pavedsquare',args={'court':c,'planters':[[-10.8,-7.],[-7.2,-7.8],[-15.6,-10.],[-14.2,-18.],[-1.,-23.],[-12.,-26.]]},r=30,clear=False,note='바닥 무늬와 화분은 사진을 보고 놓은 추정'); L.insert(k+1,json.dumps(f,ensure_ascii=False)+','); open('landmarks.json','w').write('\n'.join(L)); json.loads('\n'.join(L))
q=json.load(open('sites/tour-129489.json')); q['flat']=[[-116,38,42]]; json.dump(q,open('sites/tour-129489.json','w'),ensure_ascii=False,indent=1)
