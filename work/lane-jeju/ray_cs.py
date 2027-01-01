import sys,os; sys.path.insert(0,os.environ['S']); from ray import *; import coast,parts
L=[json.loads(l.rstrip(',\n')) for l in open('landmarks.json') if 'chaeseokgang' in l]; fa=[l for l in L if l['make']=='strata']; rock=[fa[0]['args']['cuts'],fa[0]['args']['slots']]; lo,hi=map(int,sys.argv[2].split(':')); it=[]
for l in L:
    if l['make'] in('strata','ledges') and lo<=int(l['id'].split('-')[-1])<hi: l['at']=[*l['args']['at'],0.]; it.append(l); (l['args'].__setitem__('rock',rock) if l['make']=='ledges' else None)
t=time.time(); V,F,M=mesh(it,[coast]); print('tris',len(F),round(time.time()-t,1),V.min(0),V.max(0)); w=parts.I['water']
for j in sys.argv[3:]:
    n,v=j.split('='); v=[float(x) for x in v.split(',')]; shot(f'{sys.argv[1]}-{n}.jpg',V,F,M,v[:3],v[3:6],az=v[6] if len(v)>6 else 255,el=v[7] if len(v)>7 else 40,cols={w:(.25,.4,.42)})
print(round(time.time()-t,1))
