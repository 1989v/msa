"""python cam.py <site lat> <site lon> <region lat> <region lon> name=ex,ey,eh,tx,ty,th[:season:hour:fov] ... region metres and heights above the ground there, turned into arguments of shoot-free.sh"""
import sys,land,numpy as np
la,lo,ra,ro=map(float,sys.argv[1:5]); R=land.Relief(la,lo,450,hill=True); k=111320.; dx=(ro-lo)*k*np.cos(np.radians(la)); dy=(ra-la)*k; out=[]
for a in sys.argv[5:]:
    n,v=a.split('=',1); p,*rest=v.split(':'); e=[float(x) for x in p.split(',')]; q=[]
    for x,y,h in(e[:3],e[3:]): X,Y=x+dx,y+dy; q+=[round(X,1),round(Y,1),round(float(R.at(np.clip(X,-449,449),np.clip(Y,-449,449)))+h,1)]
    out.append(n+'=!'+','.join(map(str,q))+(':'+':'.join(rest) if rest else ''))
print(*out)
