import json
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed(D+'palette.ts',[("bogwood: [66, 55, 43]","bogwood: [88, 74, 58]")]); ed(D+'surface.glsl.ts',[("wet?vec3(98.,85.,69.)","wet?vec3(124.,108.,88.)"),("wet?vec3(36.,29.,22.)","wet?vec3(50.,40.,31.)")])
ed('sights.py',[("kind[(d<k*1.3)&(C[:,2]-top*1.02+.55*torn[tuple(np.clip(np.round((C-lo)/cell).astype(int),0,n-1).T)]>0)]=I[dead]   # bleached in long tongues that follow the grain","f=C[:,2]-top*1.06+.40*torn[tuple(np.clip(np.round((C-lo)/cell).astype(int),0,n-1).T)]; kind[(d<k*1.3)&(f>0)]=I['bark']; kind[(d<k*1.3)&(f>.45)]=I[dead]   # bleached in long tongues that follow the grain")])
L=open('landmarks.json').read().split('\n'); i=next(k for k,l in enumerate(L) if '"jusanji-willows"' in l); e=L[i].rstrip().endswith(','); o=json.loads(L[i].rstrip().rstrip(',')); t=o['args']['trees']
def mv(a,b):
    k=[j for j,q in enumerate(t) if abs(q[0]-27-a[0])<.2 and abs(q[1]+46-a[1])<.2]; assert len(k)==1,(a,k); t[k[0]][:2]=[round(b[0]+27,1),round(b[1]-46,1)]
mv((-38,38),(-26,27)); mv((-12,53),(-1,54)); mv((0,47),(3,41)); L[i]=json.dumps(o,ensure_ascii=False)+(',' if e else ''); open('landmarks.json','w').write('\n'.join(L)); json.load(open('landmarks.json'))
f='sites/tour-126223.json'; d=json.load(open(f)); d['view']=[-13.5,60.5,2.2,-28,45.5,5.0]; open(f,'w').write('{\n'+',\n'.join(f' {json.dumps(k)}: {json.dumps(v,ensure_ascii=False)}' for k,v in d.items())+'\n}\n')
