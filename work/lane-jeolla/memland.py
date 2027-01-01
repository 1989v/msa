import json,os,sys,numpy as np,glob
sys.path.insert(0,os.getcwd()); import land,presidents as pr
LAT,LON=36.4598906+321.7/110574,None
import math
k=111320*math.cos(math.radians(LAT)); LON=127.4884904+296.3/k
rel=land.Relief(LAT,LON,520)
C=np.array([-375.1,-41.15]); a=math.radians(-114.3); n=np.array([math.cos(a),math.sin(a)]); u=np.array([-n[1],n[0]])  # right of the maker's x axis
print('n',n,'u',u, 'site',LAT,LON, 'C ground',float(rel.at(*C)))
R=[-60,-45,-30,-20,-10,0,10,20,30,45,60,75,90]; X=[-60,-45,-34,-22,-11,0,11,22,34,45,60]
print('   r\\x',*['%6d'%x for x in X])
for r in R: print('%6d'%r,*['%6.1f'%float(rel.at(*(C+u*x+n*(60.8-r)))) for x in X])
