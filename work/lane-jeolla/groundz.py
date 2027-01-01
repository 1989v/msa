"""saves the drawn ground of a site (12 m corners and heights) without baking it: groundz.py <site> <out.npy>"""
import sys,os,tempfile,numpy as np
sys.path.insert(0,os.getcwd()); import land,place
place.WORK=tempfile.mkdtemp(); old=land.Relief.settle
def f(s,*a,**k): old(s,*a,**k); np.save(sys.argv[2],np.c_[s.drawn[0],s.drawn[1]]); print('saved',s.drawn[1].shape,'z0',s.z0); os._exit(0)
land.Relief.settle=f; place.main(sys.argv[1])
