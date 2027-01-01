"""zprobe.py <site> <out.npz> [x,y ...]: heights of the drawn ground of a place, before anything is built on it"""
import sys,numpy as np; sys.path.insert(0,'.')
import land,place
old=land.Relief.settle
def settle(s,*a,**k):
    old(s,*a,**k); ax=np.arange(-s.R+1,s.R,2.); gx,gy=np.meshgrid(ax,ax,indexing='ij'); nx=np.arange(-s.R,s.R+1,12.); hx,hy=np.meshgrid(nx,nx,indexing='ij'); np.savez(sys.argv[2],ax=ax,z=np.asarray(s.at(gx,gy,False)),nodes=nx,nz=np.asarray(s.at(hx,hy,False)))
    for p in sys.argv[3:]: x,y=map(float,p.split(',')); print(p,round(float(s.at(x,y,False)),2))
    sys.exit()
land.Relief.settle=settle; place.main(sys.argv[1])
