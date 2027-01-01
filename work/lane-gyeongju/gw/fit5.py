import json,numpy as np,land,sys,os
from scipy.optimize import least_squares
sys.argv=['x']; src=open(os.environ['S']+'/gw/fit.py').read().split('A=[')[0]; exec(src)
sys.path.insert(0,os.environ['S']+'/gw'); from terr import T
G=dict(ne=(15.4,-50.1),nw=(6.6,-51.7),se=(36,-151.2),sw=(27.4,-152.8),be=(2.6,-7),bw=(-11.5,-14.3),l1=(-8,-51.5),l2=(-6.7,-60),l3=(-14.3,-71),l4=(-10.3,-91.4),l5=(-17.8,-102),l6=(-13,-125),br=(11.1,-73.5),ce=(40,-64),te=(50,-132),fk=(-69.5,-34))
O={'088':dict(ne=(400,748),nw=(520,750),se=(632,488),sw=(697,487),be=(232,1112),bw=(548,1020),l1=(745,808),l2=(765,770),l3=(914,742),l4=(905,664),l5=(1022,650),l6=(1005,580),br=(585,650),ce=(142,650),te=(447,540)),
'092':dict(ne=(527,683),nw=(625,683),se=(707,465),sw=(765,462),be=(396,960),bw=(640,893),l1=(803,722),l2=(818,692),l3=(942,672),l4=(945,610),l5=(1030,596),l6=(1025,540),br=(677,592),ce=(327,603),te=(565,505)),
'086':dict(ne=(379,797),nw=(449,800),se=(436,640),sw=(477,640),be=(369,985),bw=(542,935),l1=(571,825),l2=(584,800),l3=(649,790),l4=(639,752),l5=(686,738),l6=(671,697),br=(488,725),ce=(202,725),te=(336,662),fk=(1114,945))}
N=list(G); z0=np.array([float(T(*G[n])) for n in N]); k=1598/1500; wh=(1200,1598)
def res(v,full=False):
    zz=z0+v[:len(N)]; out=[v[:len(N)]*6]
    for i,(ph,d) in enumerate(O.items()):
        p=v[len(N)+7*i:len(N)+7*i+7]; X=np.array([[*G[n],zz[N.index(n)]] for n in d]); I=np.array([d[n] for n in d])*k; q=proj(p,X,wh)-I; out.append(q.ravel()); out.append([p[6]*8, (p[2]-float(T(p[0],p[1]))-2.2)*3])
    # the deck is one plane
    c=np.array([zz[N.index(n)] for n in('ne','nw','se','sw')]); out.append([(c[0]-c[1])*15,(c[2]-c[3])*15]); return np.concatenate(out)
v0=np.r_[np.zeros(len(N)),[-30,45,28,160,-22,1600,0],[-30,50,30,160,-20,1500,0],[-30,70,35,165,-12,1100,0]]
r=least_squares(res,v0,loss='soft_l1',f_scale=10,max_nfev=4000); v=r.x
print({n:(round(a,1),round(b,1)) for n,a,b in zip(N,z0,z0+v[:len(N)])})
for i,(ph,d) in enumerate(O.items()):
    p=v[len(N)+7*i:len(N)+7*i+7]; X=np.array([[*G[n],(z0+v[:len(N)])[N.index(n)]] for n in d]); I=np.array([d[n] for n in d])*k; e=np.linalg.norm(proj(p,X,wh)-I,axis=1); print(ph,np.round(p,1).tolist(),'ground',round(float(T(p[0],p[1])),1),dict(zip(d,e.astype(int))))
json.dump({ph:v[len(N)+7*i:len(N)+7*i+7].tolist() for i,ph in enumerate(O)},open(os.environ['S']+'/gw/cam.json','w')); json.dump(dict(zip(N,(z0+v[:len(N)]).round(2).tolist())),open(os.environ['S']+'/gw/z.json','w'))
