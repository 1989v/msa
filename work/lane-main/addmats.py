import sys,os,json,pickle,time,glob,collections,numpy as np
sys.path[:0]=[os.environ['S'],os.getcwd()]
from matswhen import history
from parts import MATS
write='write' in sys.argv; W=os.environ['DIORAMA_WORK']; HI=history(); U=json.load(open(os.environ['S']+'/used.json'))
def at(t):
    m=HI[0][1]
    for a,b in HI:
        if a<=t: m=b
    return list(m)
sites=collections.defaultdict(list)
for f in glob.glob(W+'/*/site.pkl'):
    D=pickle.load(open(f,'rb')); s=f.split('/')[-2]
    for n in D['nodes']:
        far={D['mats'][int(u)] for g in('mesh','lib') for L in n['far'][g].values() for u in np.unique(np.asarray(L['m']).astype(int))}
        sites[n['id']].append((os.path.getmtime(f),s,D['mats'],far))
plain=changed=0; lists={}; odd=[]
for i,(t,us) in sorted(U.items()):
    if i.startswith('site:'): continue
    top=max(us); L=at(t)
    if top<415: lists[i]=MATS[:415]; plain+=1; continue
    c=[x for x in sites[i] if len(x[2])>top]
    if c:
        # its own place, baked in the same run: the one whose plain model shares most names, then the nearest in time
        b=max(c,key=lambda x:(len({x[2][u] for u in us}&x[3]),-abs(x[0]-t))); S_=list(b[2]); near=abs(b[0]-t)<1800
        clash=[(u,S_[u],L[u]) for u in us if u<len(L) and S_[u]!=L[u]]
        if clash: odd.append((i,b[1],'same run' if near else time.strftime('site %d %H:%M',time.localtime(b[0]))+time.strftime(' model %d %H:%M',time.localtime(t)),clash[:3]))
        lists[i]=S_
    else:
        if top>=len(L): odd.append((i,'no list long enough')); continue
        lists[i]=L
    if [MATS.index(lists[i][u]) for u in us]!=us: changed+=1
print('models',len(lists),'below the moved part',plain,'numbers that change',changed,'two sources disagree',len(odd)); [print(*o) for o in odd]
if write:
    for i,L in lists.items():
        f=f'{W}/near/{i}.pkl'; st=os.stat(f); D=pickle.load(open(f,'rb')); D['mats']=L; pickle.dump(D,open(f+'.new','wb')); os.replace(f+'.new',f)
        if [MATS.index(L[u]) for u in U[i][1]]==U[i][1]: os.utime(f,(st.st_atime,st.st_mtime))   # its packed copy is still right
    print('written')
