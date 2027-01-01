import sys,os,pickle,numpy as np; sys.path.insert(0,'.')
from regionkit import *
D=pickle.load(open(f"{os.environ['DIORAMA_WORK']}/tour-125949/site.pkl",'rb')); n=D['relief']['n']; Z=np.array(D['relief']['z']).reshape(n,n)/10; R=D['R']
from scipy.ndimage import map_coordinates
print('R',R,'cell',2*R/(n-1))
def z(x,y): a,b=[(c+R)/(2*R)*(n-1) for c in(x,y)]; return round(float(map_coordinates(Z,[[a],[b]],order=1)[0]),1)
pd=frame([148.3,100.6],-120)
for f in(14,10,6,0,-6,-10,-14,-18,-24): print(f,[z(*pd(s,f)) for s in(-24,-18,-14,-10.5,-5,0,5,10.5,14,18,24)])
for nd in D['nodes']:
    if '만하루' in nd['name'] or '연지' in nd['name']: print(nd['name'],nd['c'])
