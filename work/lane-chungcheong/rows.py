"""ground heights under the rock face of Nakhwaam, read from the relief the place is baked with"""
import sys,os,json; sys.path[:0]=['.',os.environ['S']]
import numpy as np, chung, land
from sights import run
d=json.load(open('regions/buso.json')); C0=(-79.,311.6); r=land.Relief(36.289373,126.913126,600,sorted([tuple(f) for f in d['level']]+[(*C0,8.95)],key=lambda f:-f[2]),rise=[tuple(x) for x in d['rise']]); r.settle()
P=np.array(chung.CR,float)+C0; s,C,dd,N=run(P,6.); D=np.linspace(0,34,12); at=lambda x,y:float(r.at(x,y,False)); z0=at(*C0); R=np.array([[max(at(*(C[i,:2]-N[i,:2]*k)),-77.)-z0 for k in D] for i in range(len(s))]); print(round(z0,2)); print(R.round(1)); json.dump(R.round(2).tolist(),open(os.environ['S']+'/rows.json','w'))
np.save(os.environ['S']+'/zs.npy',np.array([[at(x,y) for y in range(230,420,4)] for x in range(-300,304,4)]))
