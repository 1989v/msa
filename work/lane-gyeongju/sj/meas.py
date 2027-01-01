import json,os,sys,numpy as np; sys.path[:0]=['.']
exec(open(os.environ['S']+'/sj/sj.py').read().split("for f in ('ground'")[0])
C={'18':(-198.9,192.8,56.46,6.86,-12.73,1504.4),'21':(360.4,188.9,3.5,151.86,1.,1399.6)}
def at(n,u,v,z=0.):
    x,y,h,yaw,p,f=C[n]; a,b=np.radians(yaw),np.radians(p); F=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,F); d=F+R*(u-960)/f-U*(v-720)/f; t=(h-z)/-d[2]; return np.array([x,y,h])+d*t,t
def me(n,u,v): p,t=at(n,u,v); q=Point(*p[:2]); m=F_.interpolate(F_.project(q)); s=1 if BEACH.contains(q) else -1; return round(F_.project(q)),round(s*F_.distance(q),1),[round(float(c),1) for c in p[:2]],round(float(t))
if __name__=='__main__':
    print([[round(float(c)) for c in p] for p in front])
    print('18'); [print(p,me('18',900+p[0]/2,500+p[1]/2)) for p in((270,90),(180,140),(150,190),(170,260),(260,320),(400,380),(560,445),(700,510),(860,565),(1010,620),(1170,675),(1390,735),(1600,795),(1800,850),(2000,900))]
    print('21'); [print(p,me('21',p[0],760+p[1])) for p in((1850,122),(1600,100),(1400,78),(1150,55),(900,42),(600,30),(300,24),(600,90),(450,45),(300,25),(220,100),(70,122),(840,160),(1640,280),(1860,280),(1830,465),(1340,600),(1680,590),(1790,585),(1880,560),(1540,580),(1210,480),(1270,600),(990,670),(800,430))]
