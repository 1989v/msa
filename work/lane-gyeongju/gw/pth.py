import sys,os,json,numpy as np; sys.path[:0]=[os.environ['S']+'/gw','.']
from fit import *; import terr
SS=json.load(open('../../public/dioramas/tours/tour-2723688.json')); c=np.array([-38.22,54.17,30.21,158.41,-19.93,.97,1760.17])
for p in SS['paths']:
    q=np.array(p['line'],float).reshape(-1,2)*[1,-1]
    if np.hypot(*(q-np.array([-10,-10])).T).min()<45:
        P=np.c_[q,[terr.T(*v) for v in q]]; s=proj(c,P); print(p['osm'],[(v.round(0).tolist(),w.round(0).tolist()) for v,w in zip(P,s) if -300<w[0]<1400 and 600<w[1]<1700][:24])
