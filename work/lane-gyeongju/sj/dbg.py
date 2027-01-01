import sys,os,numpy as np; sys.path[:0]=['.']; import land
f=land.edge_z
def ez(rel,R,x,y,*a,**k):
    z=f(rel,R,x,y,*a,**k); b=~np.isfinite(z)
    if b.any(): print('BAD',b.sum(),np.c_[np.ravel(x)[np.ravel(b)],np.ravel(y)[np.ravel(b)]][:8]); import traceback; traceback.print_stack(limit=4); print('rel',rel.at(np.ravel(x)[np.ravel(b)][:3],np.ravel(y)[np.ravel(b)][:3]))
    return z
land.edge_z=ez; sys.argv=['place.py','tour-126080']; __file__=os.path.abspath('place.py'); exec(compile(open('place.py').read(),__file__,'exec'))
