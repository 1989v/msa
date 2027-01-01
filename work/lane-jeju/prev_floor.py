import sys,os,json; sys.path.insert(0,os.getcwd()); import numpy as np,coast,time
L=[json.loads(l.rstrip(',\n')) for l in open('landmarks.json') if 'chaeseokgang' in l]; S0=os.environ['S']
import importlib
fl=[l for l in L if l['make']=='ledges']; fa=[l for l in L if l['make']=='strata']; rock=[fa[0]['args']['cuts'],fa[0]['args']['slots']]
import cv2
t=time.time(); tri=[]
for l in fl[1:5]:
    a=dict(l['args']); a['rock']=rock; far,near,_=coast.ledges(**a); g=near.g('b'); V=np.concatenate([np.asarray(v,float).reshape(-1,3) for v in g.v]) if hasattr(g,'v') else None; print(l['id'],len(V),round(time.time()-t,1), V.min(0).round(1),V.max(0).round(1))
