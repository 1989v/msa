import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
import lw_d6 as B, lw_d5 as A, numpy as np
from lw_d2 import x,y
P='~/.cache/msa-diorama/lane-seoul/lw_lvl.npy'
try: q=np.load(P)
except Exception:
    c,r=B.go(1,8); p=r.x; q=np.r_[p[:4],0.,p[4],p[5],p[6],p[7]]; np.save(P,q)
def h(a,b,w):
    z=np.linspace(-20,600,6201); t=A.pj(q,np.c_[np.full(6201,a),np.full(6201,b),z],'pin'); i=np.argmin(abs(t[:,1]-y(w))); return round(float(z[i]),1),round(float(t[i,0]))
if __name__=='__main__':
    print('avenuel',h(-45.2,-50.2,398),h(-45.2,-50.2,272),h(-45.2,-50.2,222),'E',h(-6.7,-25.6,392),h(-6.7,-25.6,268),h(-6.7,-25.6,225)); print('mall',h(139.3,58.6,345),h(139.3,58.6,290),h(139.3,58.6,247),'E',h(212.5,88,345),h(212.5,88,247),h(212.5,88,165)); print('drum',h(283.9,134,330),h(283.9,134,152),'sofitel',h(325,125,335),h(325,125,22),'pier',h(73.4,-15.3,403),'tower106',h(-3.2,-12.1,75),h(43.6,-31,70),'top',h(29.7,1.9,(187-1300)*1.1875))
