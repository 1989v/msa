import json
s=open('sights.py').read()
def r1(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r1("kind[(d<k*1.25)&(C[:,2]>top*.9)]=I[dead]","kind[(d<k*1.3)&(C[:,2]-top*1.02+.55*torn[tuple(np.clip(np.round((C-lo)/cell).astype(int),0,n-1).T)]>0)]=I[dead]   # bleached in long tongues that follow the grain")
r1("    for i in range(6):   # roots that run down into the water","    for i in range(6 if top>1 else 0):   # roots that run down into the water")
r1("    for i in range(9): z=.4+(top*.95-.4)","    for i in range(9 if top>1 else 0): z=.4+(top*.95-.4)")
r1("hulk(m,(.34,.40,.30)[v],.15,[(.25,0,(.48,.20,.75)[v],(1.9,2.3,1.3)[v],(.36,.40,.30)[v],0)],[],[],seed=seed+60+v,cell=.10,tip=.20)","hulk(m,(.34,.40,.30)[v],-.25,[(.05,0,(.48,.20,.75)[v],(2.3,2.7,1.8)[v],(.40,.46,.34)[v],0)],[],[],seed=seed+60+v,cell=.10,tip=.24)")
open('sights.py','w').write(s)
L=open('landmarks.json').read().split('\n'); i=next(k for k,l in enumerate(L) if '"jusanji-willows"' in l); e=L[i].rstrip().endswith(','); o=json.loads(L[i].rstrip().rstrip(',')); t=o['args']['trees']
def mv(a,b):
    k=[j for j,q in enumerate(t) if abs(q[0]+27-a[0])<.2 and abs(q[1]+46-a[1])<.2]; assert len(k)==1,(a,k); t[k[0]][:2]=[round(b[0]+27,1),round(b[1]-46,1)]
mv((-38,38),(-26,27)); mv((-12,53),(-3,54)); mv((0,47),(3,42)); L[i]=json.dumps(o,ensure_ascii=False)+(',' if e else ''); open('landmarks.json','w').write('\n'.join(L)); json.load(open('landmarks.json'))
f='sites/tour-126223.json'; d=json.load(open(f)); d['view']=[-14.5,60.5,2.2,-28,45.5,4.9]; open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())+'\n}\n')
