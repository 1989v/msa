"""detailed models that use a number whose name ever moved (415 and up): name in the list of their time, and whether the plain model of the same building, which carries its own list, has that name too"""
import sys,os,json,pickle,time,glob,collections,numpy as np
sys.path[:0]=[os.environ['S'],os.getcwd()]
from matswhen import history
from parts import MATS
W=os.environ['DIORAMA_WORK']; HI=history(); U=json.load(open(os.environ['S']+'/used.json'))
def at(t):
    m=HI[0][1]
    for a,b in HI:
        if a<=t: m=b
    return m
far=collections.defaultdict(set); wh=collections.defaultdict(set); mt=collections.defaultdict(list)
for f in glob.glob(W+'/*/site.pkl'):
    s=f.split('/')[-2]; D=pickle.load(open(f,'rb'))
    for n in D['nodes']:
        wh[n['id']].add(s); mt[n['id']].append(os.path.getmtime(f))
        for g in('mesh','lib'):
            for L in n['far'][g].values(): far[n['id']]|={D['mats'][int(u)] for u in np.unique(np.asarray(L['m']).astype(int))}
T=lambda t:time.strftime('%d %H:%M',time.localtime(t)); tot=0; sus={}
for i,(t,us) in sorted(U.items()):
    if i.startswith('site:'): continue
    hi=[u for u in us if u>=415]
    if not hi: continue
    tot+=1; L=at(t); now=[MATS[u] for u in hi]; then=[L[u] if u<len(L) else '?' for u in hi]; miss=[x for x in now if x not in far[i]]
    if then!=now or len(miss)*2>len(now): sus[i]=1; print(i,T(t),'sites',[x[5:] for x in wh[i]],'sites baked',[T(x) for x in mt[i]][:2],'| now',[x for x in now][:6],'| then',then[:6] if then!=now else 'same','| not in the plain model',miss[:6])
print('models with such numbers',tot,'listed',len(sus))
