import os,sys,re
src=open(os.environ['S']+'/od.py').read(); i=src.index("PL=[]"); exec(src[:src.rindex('\n',0,i)])
import numpy as np
for y in range(-130,-215,-8): print('%5d'%y,' '.join('%5.1f'%(v-Z0) for v in rz(np.array([[x,y] for x in range(-60,81,8)],float))))
print('hg'); 
for y in range(-130,-215,-8): print('%5d'%y,' '.join('%5.1f'%hg(x,y) for x in range(-60,81,8)))
