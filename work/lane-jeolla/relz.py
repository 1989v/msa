import pickle,os,sys,numpy as np
from scipy.interpolate import RegularGridInterpolator as RI
def rel(site):
    D=pickle.load(open(f"{os.environ['DIORAMA_WORK']}/{site}/site.pkl",'rb')); R=D['R']; z=np.array(D['relief']['z'],float).reshape(73,73)/10; g=np.linspace(-R,R,73); return RI((g,g),z)
if __name__=='__main__':
    f=rel(sys.argv[1]); P=[tuple(map(float,a.split(','))) for a in sys.argv[2:]]
    for p in P: print(p,round(float(f(p)),2))
