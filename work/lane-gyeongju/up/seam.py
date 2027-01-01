import pickle,os,sys,numpy as np; sys.path[:0]=['.']
from scipy.interpolate import LinearNDInterpolator as L
d=pickle.load(open(os.environ['DIORAMA_WORK']+'/tour-126737/site.pkl','rb'))['o']['mesh']; R=1100
G=d['ground']['p']; M=d['mount']['p']; print(len(G),len(M))
def tri(P,x,y):   # highest triangle over a point
    t=P.reshape(-1,3,3); k=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,1].min(1)<=y)&(t[:,:,1].max(1)>=y); z=-99
    for a,b,c in t[k]:
        m=np.array([b[:2]-a[:2],c[:2]-a[:2]]).T
        if abs(np.linalg.det(m))<1e-9: continue
        u,v=np.linalg.solve(m,np.array([x,y])-a[:2])
        if u>=-1e-4 and v>=-1e-4 and u+v<=1.0001: z=max(z,a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]))
    return round(float(z),2)
for y in(-60,-40,60,200):
    print(y,[(x,tri(G,x,y),tri(M,x,y)) for x in(-1099,-1096,-1092,-1088,-1085)])
