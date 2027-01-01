import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('sh_pose.py').read().split("print('--- level')")[0])
def ray(p,px,py,W,H):
    y,t,f=p[3:6]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,F); d=F*f+R*(px-W/2)+U*(H/2-py); return p[:3],d/np.linalg.norm(d)
def meet(rs):
    A=np.zeros((3,3)); b=np.zeros(3)
    for o,d in rs: P=np.eye(3)-np.outer(d,d); A+=P; b+=P@o
    x=np.linalg.solve(A,b); return x.round(2),[round(float(np.linalg.norm((np.eye(3)-np.outer(d,d))@(x-o))),2) for o,d in rs]
print('A sees model pillar at',proj(a,np.array([[56,45.4,7.03],[56,45.4,0]]),1600,1067).round(0) if 1 else '')
A=(a,1600,1067); B=(b,1920,1080); J=(j,1800,1200)
def at(name,*px):
    r=[ray(p,x,y,W,H) for (p,W,H),x,y in px]; print(name,*meet(r))
at('pillar top A+B',(A,183,305),(B,1118,360)); at('A+J',(A,183,305),(J,801,904)); at('B+J',(B,1118,360),(J,801,904)); at('A+B+J',(A,183,305),(B,1118,360),(J,801,904))
# where rays meet a level
def lev(name,c,x,y,z): o,d=ray(c[0],x,y,c[1],c[2]); k=(z-o[2])/d[2]; print(name,(o+d*k).round(1))
for n,x,y in(('pillar foot',801,950),('hedge1 near',860,1020),('lawn east tip',800,1190),('lawn s tip',400,1190),('bridge nw',950,1180),('wall ne',1230,1190),('umbrella',1290,1060)): lev('J '+n,J,x,y,-1.)
