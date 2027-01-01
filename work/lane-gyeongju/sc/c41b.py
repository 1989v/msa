import sys,os; sys.path[:0]=[os.environ['S'],os.environ['S']+'/sc','.']; from cam40 import *
for z in(24,27,30):
    P=[b('sl',438,442,1,z,.01),b('sc',529,441,.3,z,.01),b('sr',575,410,1,z+4,2),b('tl',104,436,.5,z+3,3),b('tr',222,423,.5,z+3,3),Q(533.7,798.3,259,116,1,None,6)]
    print('front ground',z); p,_=on_rope(P,WH,A,D,-4.5,(960,1000,1040),765.,765.)
    np.save(os.environ['S']+f'/sc/c41_{z}.npy',p); print('rope-5 there',round(86-(p[0]-A[0])/D[0]*.149+914*.149-5,1))
