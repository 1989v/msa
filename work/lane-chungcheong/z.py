"""z.py <site> x,y ... : drawn ground height"""
import sys,os,pickle,numpy as np
D=pickle.load(open(f"{os.environ['DIORAMA_WORK']}/{sys.argv[1]}/site.pkl",'rb')); n=D['relief']['n']; Z=np.array(D['relief']['z']).reshape(n,n)/10; R=D['R']
from scipy.ndimage import map_coordinates
for v in sys.argv[2:]: x,y=map(float,v.split(',')); a,b=[(c+R)/(2*R)*(n-1) for c in(x,y)]; print(v,[round(float(map_coordinates(Z,[[p],[q]],order=1)[0]),1) for p,q in((a,b),(b,a))])
