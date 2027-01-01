# lookrack.py <out> : the racks and the corner, flat shaded in their palette colours; faces that turn away are left out
import sys,re,runpy; sys.path.insert(0,'.'); import numpy as np, cv2
import seomun as s; from kit import M,T; from parts import MATS
src=open(sys.argv[2]).read().split('\nR=[]')[0]; g={}; exec(src,g); C=g['C']
t=open('../../src/pages/place/tour3d/diorama/palette.ts').read(); t=t[t.index('COLOUR'):]
for n,a,b,c in re.findall(r'(\w+): \[(\d+), (\d+), (\d+)\]',t): C[n]=(int(a)/255,int(b)/255,int(c)/255)
m=M()
for i,v in enumerate((0,1,2,3)): m.merge(s.stall('C',v,1),T((2.5*i,0,0)))
k=M(); k.merge(s.stall('K',0,1),np.eye(4)); W=T((0,.98,0)); import math
k.merge(s.stall('C',2,1),T((0,.98,0),rz=math.pi/4)@T((1.3,-.80,0))); k.merge(s.stall('C',0,1),T((0,.98,0),rz=-math.pi/4)@T((-1.3,-.80,0)))
far=M(); [far.merge(s.stall('C',v,0),T((2.5*i,0,0))) for i,v in enumerate((0,1,2,3))]
for n,x in(('four near',m),('corner',k),('four far',far)): print(n,sum(len(f)-2 for f in x.f))
d=g['draw']; R=[d(m,(3.75,-11,1.7),(3.75,0,1.45),1300,520,46),d(k,(0,-7,1.7),(0,0,1.4),1300,620,52),d(far,(3.75,-11,1.7),(3.75,0,1.45),1300,520,46)]
cv2.imwrite(sys.argv[1],(np.vstack(R)[:,:,::-1]*255).clip(0,255).astype(np.uint8))
