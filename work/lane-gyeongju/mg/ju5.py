import json,re,numpy as np
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('land.py',[("quiet=(),bamboo=()):","quiet=(),bamboo=(),rim=None):"),("(cover.at('tree',a,b)>.6); w=np.nonzero(m)[0][:int(cap*.35)]","(cover.at('tree',a,b)>.6); w=np.nonzero(m)[0][:int(cap*.35) if rim is None else rim]")])
ed('place.py',[("bamboo=out_(sp.get('bamboo',[])))","bamboo=out_(sp.get('bamboo',[])),rim=sp.get('rim'))")])
ed('README.md',[("| `clear` `trees` `pine` `forest` | 나무를 비울 곳, 심는 수, 소나무 비율, 숲 자료를 쓸지 |","| `clear` `trees` `pine` `forest` `rim` | 나무를 비울 곳, 심는 수, 소나무 비율, 숲 자료를 쓸지, 자세한 구역 바깥 산자락에 심는 수(안 적으면 `trees` 의 35%) |")])
f='sites/tour-126223.json'; d=json.load(open(f)); d['trees']=9500; d['rim']=9000; json.dump(d,open(f,'w'),ensure_ascii=False,indent=1)
m=json.load(open('../../public/dioramas/tours/tour-126223.json')); q=next(a['ring'] for a in m['areas'] if a['kind']=='water'); q=np.array(q,float).reshape(-1,2)*[1,-1]
a=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]); q=q if a>0 else q[::-1]; q=np.r_[q,q[:1]]; r=np.random.default_rng(4)
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s=np.arange(0,L[-1],3.4); P=np.c_[np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]; t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]
c=np.array((-27.,46.)); out=[]
for (x,y),v in zip(P,n):
    if x<-128 or -40<x<-26 and y>40 or 88<x<106 and y>38: continue
    k=r.random()
    if k<.22: continue
    p=np.array((x,y))+v*r.uniform(.5,1.8)-c; out.append([round(float(p[0]),1),round(float(p[1]),1),int(r.integers(3,9)),round(float(r.uniform(.7,1.7)),1)])
lines=open('landmarks.json').read().split('\n'); i=next(k for k,l in enumerate(lines) if '"jusanji-willows"' in l); e=lines[i].rstrip().endswith(','); o=json.loads(lines[i].rstrip().rstrip(',')); o['args']['reeds']=[v for v in o['args']['reeds'] if v[2]>=12]+out; lines[i]=json.dumps(o,ensure_ascii=False)+(',' if e else ''); open('landmarks.json','w').write('\n'.join(lines)); json.load(open('landmarks.json')); print(len(out),sum(v[2] for v in o['args']['reeds']))
