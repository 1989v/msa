# name=u,v,z,tu,tv,tz[:…] in the frame of the tower -> job in site coordinates
import sys,numpy as np
A=np.radians(15.3215); X=np.array([np.cos(A),np.sin(A)]); Y=np.array([-X[1],X[0]]); O=np.array([32.106,20.625])
for a in sys.argv[1:]:
    n,r=a.split('='); p,*o=r.split(':')
    if p=='home': print(a); continue
    v=list(map(float,p.split(','))); g=lambda q:O+X*q[0]+Y*q[1]; e,t=g(v[:2]),g(v[3:5]); print(f"{n}={e[0]:.1f},{e[1]:.1f},{v[2]},{t[0]:.1f},{t[1]:.1f},{v[5]}"+''.join(':'+x for x in o))
