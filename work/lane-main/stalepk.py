"""stalepk.py : baked models whose material numbers mean something else in the list of today"""
import sys,os,glob,pickle,json,time,subprocess,collections,numpy as np
sys.path[:0]=[os.environ['S'],os.getcwd()]
from matswhen import history
from parts import MATS
W=os.environ['DIORAMA_WORK']; HI=history(); NOW=list(MATS)
def at(t):
    m=HI[0][1]
    for a,b in HI:
        if a<=t: m=b
    return m
relit=set(json.load(open(os.environ['S']+'/relit.json'))) if os.path.exists(os.environ['S']+'/relit.json') else set()
def arrays(D):
    if 'o' in D:
        yield from arrays(D['o'])
        for n in D['nodes']: yield from arrays(n['far'])
        return
    for g in('mesh','lib'):
        for L in D[g].values(): yield L['m']
    for L,_ in D.get('batch') or []: yield L['m']
def used(D): s=set(); [s.update(np.unique(np.asarray(a).astype(int)).tolist()) for a in arrays(D)]; return s
if __name__=='__main__':
    out={}
    for f in sorted(glob.glob(W+'/near/*.pkl'))+sorted(glob.glob(W+'/*/site.pkl')):
        t=os.path.getmtime(f); u=used(pickle.load(open(f,'rb'))); k=os.path.basename(f)[:-4] if '/near/' in f else os.path.basename(os.path.dirname(f))
        out[k if '/near/' in f else 'site:'+k]=[t,sorted(u)]
    json.dump(out,open(os.environ['S']+'/used.json','w')); print(len(out))
