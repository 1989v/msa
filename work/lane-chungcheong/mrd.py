import json,os,pickle,numpy as np
ax,Z=pickle.load(open(os.path.expandvars('$S/drawn.pkl'),'rb'))['drawn']; D=json.load(open('regions/muryeong.json')); print(len(ax),ax[:3],Z.shape); n=0
for x,y,h in D['pins']:
    i,j=np.abs(ax-x).argmin(),np.abs(ax-y).argmin(); n+=abs(Z[i,j]-h)>.01
    if abs(Z[i,j]-h)>.01 and n<12: print(x,y,h,Z[i,j])
print(n,'of',len(D['pins']))
