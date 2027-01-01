"""variants.py <rev>...: materials by kind and variant in each revision, and the pairs that came from different lanes with the same number"""
import re,subprocess,sys
F='portal-fe/src/pages/place/tour3d/diorama/palette.ts'
def read(rev):
    t=open(F).read() if rev=='.' else subprocess.run(['git','show',f'{rev}:{F}'],capture_output=True,text=True).stdout
    i,j,k=[t.index(w) for w in('KIND','VARIANT','COLOUR')]; n=lambda s:{a:float(b) for a,b in re.findall(r"\b(\w+): ([\d.]+)\b",s)}
    parts=sorted([(i,'K'),(j,'V'),(k,'C')]); seg={q:t[p:(parts[x+1][0] if x+1<3 else len(t))] for x,(p,q) in enumerate(parts)}; K,V=n(seg['K']),n(seg['V']); return {m:(K[m],V.get(m,0)) for m in K}
if __name__=='__main__':
    here=read('.'); lanes={l:read('lane/'+l) for l in sys.argv[1:]}
    for l,d in lanes.items():
        ch=[(m,d[m],here.get(m)) for m in d if here.get(m)!=d[m]]; print(l,'changed or missing here:',ch)
    by={}
    for m,p in here.items(): by.setdefault(p,[]).append(m)
    base=set.intersection(*[set(d) for d in lanes.values()]) if lanes else set()
    for p,ms in sorted(by.items()):
        new=[(m,[l for l,d in lanes.items() if m in d]) for m in ms if m not in base]
        if p[1]>0 and len(ms)>1 and new: print(p,'new:',new,'| old:',[m for m in ms if m in base][:6])
        if p[1]>0 and len(new)>1 and not [m for m in ms if m in base]:
            own=[frozenset(l for l,d in lanes.items() if d.get(m)) for m,_ in new]
            first=[min((list(lanes).index(l) for l in s),default=-1) for s in own]
            if len(set(own))>1: print('CLASH',p,[m for m,_ in new],'came from different lanes under one number')
