import sys,os; sys.path[:0]=[os.environ['S'],'.']; from solve import *
p=np.load(os.environ['S']+'/sc/c16.npy'); WH=(4000,2250); o=np.array([900,950]); print(p.round(2))
def z_(uv,z,off=o): return at_z(p,tuple(np.array(uv)+off),z,WH)
def up(base,uv,off=o):
    from scipy.optimize import brentq
    v=uv[1]+off[1]; return round(brentq(lambda z:proj(p,np.array([[base[0],base[1],z]]),WH)[0,1]-v,-20,120),1)
if __name__=='__main__':
    Z=12.
    fl=z_((583,832),Z); print('wall foot left',fl.round(1),'top',up(fl,(548,475)))
    wr=z_((1262,640),Z); print('wall foot right',wr.round(1),'top',up(wr,(1268,350)))
    el=z_((1505,605),Z); er=z_((1660,570),Z); print('entrance',el.round(1),er.round(1),'top',up(el,(1525,540)),up(er,(1672,505)))
    for z in(12,20,26): print('retaining wall top at',z,z_((612,905),z).round(1),z_((1995,620),z).round(1),z_((1400,780),z).round(1))
    for n,uv,z in(('box front top L',(1430,395),27),('box front top R',(1858,318),27),('box bottom L',(1432,530),20),('box bottom R',(1855,440),20),('canopy L',(1162,350),28),('canopy corner',(1795,255),28),('canopy back',(1565,212),28),('big roof L',(903,290),26),('big roof front',(1075,365),25),('big roof R',(1500,270),26),('big roof back',(1290,182),29),('left roof L',(335,305),25),('left roof front',(487,385),24),('left roof R',(728,335),25),('left roof back',(553,252),28),('wall back L',(805,338),26),('rear bldg foot L',(385,245),22.5),('rear foot mid',(785,205),22.5),('rear foot R',(1190,160),22.5),('rear green L',(268,68),28)): q=z_(uv,z); print(n,q.round(1))
