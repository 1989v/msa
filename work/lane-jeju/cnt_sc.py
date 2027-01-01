import json,sys,os,numpy as np; sys.path.insert(0,os.getcwd()); import landmarks; from parts import MATS; import collections
L={x['id']:x for x in map(lambda l:json.loads(l.rstrip(',\n')),[l for l in open('landmarks.json') if l.startswith('{')])}
for i in sys.argv[1:]:
    for k,S in zip(('far','near'),landmarks.MAKE[L[i]['make']](**L[i].get('args',{}))[:2]):
        if S is None: continue
        for n,m in S.m.items():
            c=collections.Counter(); [c.update([MATS[a]]) for a in m.mat]; print(i,k,n,'verts',sum(map(len,m.v)),c.most_common(8))
        print({a:sum(len(q) for q in b) for a,b in S.inst.items()})
