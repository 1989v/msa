exec(open(__import__('os').environ['S']+'/xs/cam.py').read())
from scipy.optimize import least_squares
def fx(name,W,H,pts,e0,z,f):
    Q=np.array([a for a,_ in pts]); q=np.array([b for _,b in pts],float); w=~np.isnan(q); q0=np.nan_to_num(q)
    F=lambda v:((cam(np.r_[v[:2],z,v[2:4],f],Q,W,H)-q0)*w).ravel(); r=least_squares(F,e0,x_scale=[100,100,.1,.1],loss='soft_l1',f_scale=6); p=np.r_[r.x[:2],z,r.x[2:4],f]; er=cam(p,Q,W,H)-q; print(name,f,'eye',np.round(p[:3]),'yaw',round(np.degrees(p[3]),1),'pit',round(np.degrees(p[4]),2),'err',np.round(er).tolist()); return p
for f in(4000,4300,4700,5200,6000): fx('26',5664,4248,P26,[-1500,-500,.3,.05],5,f)
for f in(2800,2950,3100,3300): fx('18',4032,3024,P18,[-700,-250,.1,.1],4,f)
