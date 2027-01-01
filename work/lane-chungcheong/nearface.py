import json,sys,numpy as np
import gwangjang as G, cityroads as C, seomun as Q, parts
d=json.load(open('regions/gwangjang.json')); u=np.array([.615,-.789]); n=np.array([.789,.615]); b=np.array([151.4,-42.3]); print(d['works'][0].keys())
for w in d['works']:
    f=G.MAKE.get(w['make']) or C.MAKE.get(w['make']) or Q.MAKE.get(w['make'])
    if not f or w['id'] in('gwj-shops','gwj-mouth','gwj-bikes','gwj-wires','gwj-road','gwj-trees'): continue
    o=w.get('at') or w.get('c') or [0,0]; a=np.radians(w.get('turn',0) or 0); 
    if np.hypot(*(np.array(o[:2])-b))>140: continue
    try: S=f(**w['args'])[1] or f(**w['args'])[0]
    except Exception as e: print(w['id'],e); continue
    got={}
    for m in S.m.values():
        V=np.array([list(map(float,p)) for v_ in m.v for p in (v_ if hasattr(v_[0],"__len__") else [v_])],float)
        if not len(V): continue
        R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); X=V[:,:2]@R.T+np.array(o[:2])-b; s=X@u; t=X@n
        for F,M_ in zip(m.f,m.mat):
            F=np.array(F); c=(s[F].mean(),t[F].mean(),V[F,2].mean())
            if -1.5<c[0]<1.5 and (-8.5<c[1]<-3.6 or 3.6<c[1]<6.5) and c[2]<7:
                q=got.setdefault((parts.MATS[M_],c[1]>0),[]); q.append([s[F].min(),s[F].max(),t[F].min(),t[F].max(),V[F,2].min(),V[F,2].max()])
    for k,v in got.items(): v=np.array(v); print(w['id'],w['make'],k,len(v),np.r_[v[:,0].min(),v[:,1].max(),v[:,2].min(),v[:,3].max(),v[:,4].min(),v[:,5].max()].round(2))
