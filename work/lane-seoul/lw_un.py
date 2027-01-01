import sys; sys.path.insert(0,'~/.cache/msa-diorama/lane-seoul')
import numpy as np, lw_d5 as A
from scipy.optimize import least_squares
q=np.load('~/.cache/msa-diorama/lane-seoul/lw_lvl.npy')
def un(a,b,z=0.):
    """ground point under a pixel of the q1 crop"""
    t=np.array(A.C(a,b)); best=None
    for s in((0,-200),(200,0),(0,0),(300,-200)):
        r=least_squares(lambda v:(A.pj(q,[(v[0],v[1],z)],'pin')[0]-t),s)
        if best is None or r.cost<best.cost: best=r
    return best.x.round(1).tolist()
if __name__=='__main__':
    for n,a,b,z in(('willow1',1047,280,-2),('willow2',1208,258,-2),('willow3',1285,247,-2),('willow4',1178,343,-2),('willow0',930,292,-1),('pines row N side of road east',1385,345,0),('willow5',1745,340,-1),('bridge face L',1035,375,0),('bridge face R',1170,388,0),('ring sculpture',1102,245,0),('tree',983,222,0),('shelter',700,335,0),('ramp wall',860,262,0),('ramp wall L',820,250,0),('ramp corner',935,262,0),('pier of tower',833,240,0),('road edge near',760,300,0),('bridge far end rail',1365,330,0)): print(n,un(a,b,z))
