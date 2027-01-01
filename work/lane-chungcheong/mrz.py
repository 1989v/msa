import json,os,pickle,numpy as np
from scipy.ndimage import map_coordinates
D=pickle.load(open(f"{os.environ['DIORAMA_WORK']}/tour-126681/site.pkl",'rb')); n=D['relief']['n']; Z=np.array(D['relief']['z']).reshape(n,n)/10; R=D['R']; print(n,R)
for k,q in json.load(open(os.path.expandvars('$S/mr-rings.json'))).items():
    q=np.array(q); c=(q[:,:2]+R)/(2*R)*(n-1); d=map_coordinates(Z,[c[:,0],c[:,1]],order=1)-q[:,2]; e=map_coordinates(Z,[c[:,1],c[:,0]],order=1)-q[:,2]; print(k,np.abs(d).max().round(2),np.abs(e).max().round(2)); w=d if np.abs(d).max()<np.abs(e).max() else e; print([(round(x),round(y),round(v,2)) for (x,y,_),v in zip(q,w) if abs(v)>.12])
