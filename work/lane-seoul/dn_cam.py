import numpy as np
from scipy.optimize import least_squares
W=3840; cx=W/2; off=.38*3840; X=lambda p:off+p*2381/2156; back=lambda x:(x-off)*2156/2381
def proj(p,q,f): x,y,yaw=q[:3]; d=np.array(p,float)-[x,y]; c,s=np.cos(yaw),np.sin(yaw); return cx+f*(d[0]*s-d[1]*c)/(d[0]*c+d[1]*s),d[0]*c+d[1]*s
