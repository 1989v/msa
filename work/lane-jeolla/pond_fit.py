"""camera of p1.jpg from points on the water that the aerial view shows too"""
import numpy as np
from scipy.optimize import least_squares
W=lambda px,py:np.array([-450+px/10.834,-118-py/10.834])
P=[((522,515),(920,665)),((625,580),(815,651)),((370,450),(1125,688)),((445,240),(592,742)),((735,402),(437,668)),((412,295),(897,725))]
A=np.array([W(*a) for a,_ in P]); B=np.array([b for _,b in P],float)
def cam(v,X,z=0.):
    x,y,h,yaw,pt,rl,f=v; d=np.c_[X[:,0]-x,X[:,1]-y,np.full(len(X),0.)+z-h]; F=np.array([np.cos(yaw)*np.cos(pt),np.sin(yaw)*np.cos(pt),np.sin(pt)]); R=np.array([np.sin(yaw),-np.cos(yaw),0]); U=np.cross(R,F); r=R*np.cos(rl)+U*np.sin(rl); u=-R*np.sin(rl)+U*np.cos(rl); w=d@F; return np.c_[960+f*(d@r)/w,540-f*(d@u)/w]
best=None
for px in(60,150,250,350):
    for py in(0,100,200):
        for yaw in(-.6,-.9,-1.2):
            s=least_squares(lambda v:np.r_[(cam(v,A)-B).ravel(),(v[6]-1280)/20,v[5]*300],[*W(px,py),4.,yaw,0.,0.,1280])
            if best is None or s.cost<best.cost: best=s
v=best.x; print('cam',v.round(3),'rms',np.sqrt(np.mean((cam(v,A)-B)**2)).round(1)); print((cam(v,A)-B).round(1)); np.save('/tmp/pondcam.npy',v)
def ray(px,py):
    x,y,h,yaw,pt,rl,f=v; F=np.array([np.cos(yaw)*np.cos(pt),np.sin(yaw)*np.cos(pt),np.sin(pt)]); R=np.array([np.sin(yaw),-np.cos(yaw),0]); U=np.cross(R,F); r=R*np.cos(rl)+U*np.sin(rl); u=-R*np.sin(rl)+U*np.cos(rl); return F+r*(px-960)/f+u*(540-py)/f
def onz(px,py,z=0.): d=ray(px,py); t=(z-v[2])/d[2]; return np.array([v[0]+d[0]*t,v[1]+d[1]*t])
def at(px,py,d0): d=ray(px,py); t=d0/np.hypot(d[0],d[1]); return v[2]+d[2]*t
Z=lambda p:((p[0]+450)*10.834,(-118-p[1])*10.834)
for n,q in dict(shore_left=(200,640),shore_mid=(600,628),shore_mid2=(830,622),deckfar=(1075,630),deckcorner=(1655,695),deckbend=(1400,655),deckright=(1900,680),deckstairL=(1180,640)).items(): print(n,np.round(Z(onz(*q))))
for n,q,g in(('tree1',(205,150),(1100,440)),('tree2',(430,230),(1000,560)),('treebase',(205,570),(1100,440)),('base2',(600,575),(960,700)),('top_small',(960,265),(900,1000)),('rail',(1400,625),(300,610)),('duff',(300,590),(1040,480)),('lawnfar',(500,480),(1400,900))):
    w=W(*g); d=np.hypot(*(w-v[:2])); print(n,'dist',d.round(0),'height over water',at(*q,d).round(2))
