import pickle,sys,os,numpy as np
from scipy.ndimage import map_coordinates
f=os.path.dirname(os.path.abspath(__file__))+'/hsrel.pkl'; D=pickle.load(open(f,'rb')) if os.path.exists(f) else None; ax=D['ax']
def at(x,y): return round(float(map_coordinates(D['z'],[[(x-ax[0])/2],[(y-ax[0])/2]],order=1,mode='nearest')[0]),2)
def top(x,y):
    """walk of the nearest wall"""
    if "wall" not in D: return 0.
    w=D['wall']; return round(float(w[np.hypot(w[:,0]-x,w[:,1]-y).argmin(),2]),2)
