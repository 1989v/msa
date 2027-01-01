import sys; sys.path[:0]=['.']; import json,numpy as np,landmarks
R=json.load(open('regions/sacheon.json'))
for w in R['works']:
    f=landmarks.MAKE[w['make']](**w.get('args',{})); bad=[]
    for lab,S in zip(('far','near'),f[:2]):
        if S is None: continue
        for d in(S.b if hasattr(S,'b') else S.__dict__.values()):
            for k,m in(d.items() if isinstance(d,dict) else []):
                if hasattr(m,'f') and hasattr(m,'uv'):
                    V=np.concatenate(m.v) if m.v else []; b=[(len(a),np.shape(u),np.round(V[a[0]],1).tolist(),m.mat[i]) for i,(a,u) in enumerate(zip(m.f,m.uv)) if np.shape(u)!=(len(a),2)]
                    if b: bad.append((lab,k,len(b),b[:3]))
    if bad: print(w['id'],w['make'],bad)
