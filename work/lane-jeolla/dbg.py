import os,sys,json; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); sys.path.insert(0,os.getcwd())
import numpy as np, landmarks, parts as P
L={x['id']:x for x in json.load(open('landmarks.json'))}; l=L['odongdo-yonggul']; print({k:v for k,v in l.items() if k!='args'})
a=l['args']; sp=np.array(a['spots']); print('spots z',sp[:,2].min(),np.percentile(sp[:,2],[10,50,90]),sp[:,2].max())
S=landmarks.MAKE['skerry'](**a)[0]; V=np.concatenate([np.concatenate(m.v) for m in S.m.values()]); print('mesh z',V[:,2].min(),V[:,2].max())
q=np.array([-15+2,-184+160.]); d=np.hypot(*(sp[:,:2]-q).T); i=np.argsort(d)[:6]; print('spots near the viewpoint',sp[i].tolist()); d=np.hypot(*(V[:,:2]-q).T); print('mesh near it',np.sort(V[d<3][:,2])[-8:].round(1))
