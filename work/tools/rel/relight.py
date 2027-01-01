"""relight.py <work folder> [write] [id ...] : models whose own floors lie below the ground were lit as if roofed over. Lights them again with bake.openground and lists (or writes) those that change.
Run from portal-fe/scripts/diorama. A line: area that was dark, area still dark, id"""
import sys,os,glob,pickle,types,numpy as np
sys.path.insert(0,os.getcwd()); import bake
W=sys.argv[1]; write='write' in sys.argv[2:]; ids=[a for a in sys.argv[2:] if a!='write']
def dark(d):
    a=0
    for m in d['mesh'].values():
        t,n=m['p'].reshape(-1,3,3),m['n'].reshape(-1,3,3)[:,0]; s=(n[:,2]>.9)&(t[:,:,2].max(1)<-.8)
        if s.any(): a+=(np.linalg.norm(np.cross(t[s,1]-t[s,0],t[s,2]-t[s,0]),axis=1)/2)[m['vs'].reshape(-1,3)[s].max(1)<.01].sum()
    return a
done=[]
for f in sorted(glob.glob(W+'/near/*.pkl')):
    i=os.path.basename(f)[:-4]
    if ids and i not in ids: continue
    d=pickle.load(open(f,'rb')); b=dark(d)
    if b<12: continue
    q=types.SimpleNamespace(**d); e=3*max(float(np.hypot(m['p'][:,0],m['p'][:,1]).max()) for m in q.mesh.values()); bake.light_all(q.mesh,q.lib,q.inst,extra=bake.openground(q,e)); a=dark(d)
    if b-a<12: continue          # foundations and other faces that are buried in any case
    print(round(b),round(a),i,flush=True); done.append(i)
    if write: pickle.dump(d,open(f+'.new','wb')); os.replace(f+'.new',f)
print(len(done),'changed'+(' and written' if write else ''))
