# heights and offsets read off photo o/j on a given plane
from wm_cam import *
p,c=unpack(np.load('~/.cache/msa-diorama/lane-seoul/wm_cam.npy'))
def at(n,px,y):   # the point of plane y seen at pixel px
    f=lambda q:proj(c[n],[(q[0],y,q[1])],W[n])[0]-np.array(px); s=least_squares(f,[0,10]); return s.x.round(2).tolist()
