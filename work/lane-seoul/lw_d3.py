import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
from lw_d2 import *
Q=lambda a,b:(880+a*1.0632,1560+b*1.0632)
def run(weight=1.):
    W,H=D2; best=None
    LAND=[((5.3,-311.,0),Q(1076,236)),((27.,-325.,0),Q(1246,263))]; WAT=[((5.3,-310.2),Q(1062,278)),((26.5,-323.1),Q(1182,293)),((-144.6,-283),Q(640,232)),((-70.4,-256.8),Q(800,240)),((-238.9,-326.5),Q(300,256)),((158.,-319.),Q(1385,217)),((168.5,-94.5),Q(1240,103)),((86.,-125),Q(1085,126))]
    def res(v):
        p=v[:6]; zw=v[6]; o=[]
        for s in SIL: R=RING[s[0]]; q=proj(p,np.c_[R,np.full(len(R),s[3] if len(s)>3 else 30.)],W,H)[:,0]; o.append((q.min() if s[1]=='L' else q.max())-s[2])
        P=np.array([a for a,b in PTS2]); o+=list((proj(p,P,W,H)-np.array([b for a,b in PTS2])).ravel()); o+=list(proj(p,np.array([a for a,b in PX],float),W,H)[:,0]-[b for a,b in PX])
        o+=list(weight*(proj(p,np.array([a for a,b in LAND],float),W,H)-np.array([b for a,b in LAND])).ravel()); o+=list(weight*(proj(p,np.array([(*a,zw) for a,b in WAT],float),W,H)-np.array([b for a,b in WAT])).ravel()); o.append((zw+6)*.8); return np.array(o)
    for s in((-187,-994,68),(-170,-850,110),(-200,-1100,130),(-150,-700,120)):
        for k in(.5,.7,.9):
            v=np.array([30,20,0])-np.array(s,float); r=least_squares(res,[*s,np.arctan2(v[1],v[0]),0,k*W,-5],loss='soft_l1',f_scale=6,max_nfev=900,x_scale=[50,50,20,.1,.05,300,2])
            if best is None or r.cost<best.cost: best=r
    v=best.x; print(v.round(3),round(best.cost)); print(res(v).round().tolist()); return v
if __name__=='__main__':
    v=run(); np.save('~/.cache/msa-diorama/lane-seoul/lw_day3.npy',v[:6]); p=v[:6]; h=lambda a,b,w:height(p,a,b,y(w),D2)
    print('avenuel',h(-45.2,-50.2,398),h(-45.2,-50.2,272),h(-45.2,-50.2,222),'E',h(-6.7,-25.6,392),h(-6.7,-25.6,268),'mall',h(139.3,58.6,345),h(139.3,58.6,290),h(139.3,58.6,247),h(212.5,88,165),'drum',h(283.9,134,152),'tower foot',h(73.4,-15.3,403))
