import os,numpy as np
class Ground:
    """height of the drawn ground, read off its triangles"""
    def __init__(s,site): d=np.load(f"{os.environ['S']}/{site}.npz"); s.ax,s.Z=d['ax'],d['Z']
    def __call__(s,x,y):
        ax,Z=s.ax,s.Z; e=ax[1]-ax[0]; x,y=np.asarray(x,float),np.asarray(y,float); i=((x-ax[0])/e).astype(int).clip(0,len(ax)-2); j=((y-ax[0])/e).astype(int).clip(0,len(ax)-2); u,v=(x-ax[i])/e,(y-ax[j])/e; a,b,c,d=Z[i,j],Z[i+1,j],Z[i+1,j+1],Z[i,j+1]
        return np.where(u>=v,a+u*(b-a)+v*(c-b),a+u*(c-d)+v*(d-a))
