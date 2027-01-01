from wm_cam2 import *
u,C2=un2(np.load('wm_cam2.npy')); CC=dict(C0,**C2); WW=dict(W,**W2)
def hit(n,px,axis,val):   # the point seen at px on the plane axis = val (local frame)
    free_=[i for i in range(3) if i!=axis]
    def f(q): a=[0,0,0]; a[axis]=val; a[free_[0]],a[free_[1]]=q; return proj(CC[n],[a],WW[n])[0]-np.array(px)
    best=min((least_squares(f,s) for s in([10,5],[-10,5],[60,5],[-40,5],[10,0])),key=lambda r:r.cost); return tuple(best.x.round(2).tolist())
def line(n,px,p,q):   # the point seen at px on the upright plane through p and q: distance from p towards q, height
    p,q=np.array(p),np.array(q); d=(q-p)/np.linalg.norm(q-p); f=lambda a:proj(CC[n],[(*(p+d*a[0]),a[1])],WW[n])[0]-np.array(px); r=min((least_squares(f,s) for s in([5,5],[30,5],[60,5])),key=lambda r:r.cost); return tuple(r.x.round(2).tolist())
