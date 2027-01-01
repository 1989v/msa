import sys,json,numpy as np; sys.path.insert(0,'.'); import land
from scipy.optimize import least_squares
o=json.load(open('../../public/dioramas/tours/tour-2620990.json'))['origin']; r=land.Relief(o['lat'],o['lon'],500); gz=lambda x,y:float(r.at(x,y))
P=[((164,266),0,(800,215)),((171,226),0,(940,219)),((90,273),0,(727,303)),((39.8,291.4),0,(527,388)),((30.9,199.2),0,(1124,402)),((114,61.4),0,(1550,228)),((94.6,54),0,(1606,215)),((106.8,22.4),0,(1650,203)),((67.3,288.8),8,(604,286)),((-22,352),0,(150,398)),((12,317),0,(395,365)),((62,320),0,(500,285)),((177,256),0,(815,204)),((173,223),0,(960,214))]
X=np.array([p[0] for p in P],float); Z=np.array([gz(*p)+h for p,h,_ in P]); Q=np.array([p[2] for p in P],float)
def pr(c,X,Z,cyl=True):
    x,y,z,yaw,k,cv,sl=c; d=X-[x,y]; a=np.arctan2(d[:,1],d[:,0]); a=(yaw-a+np.pi)%(2*np.pi)-np.pi; D=np.hypot(*d.T); k=k*1000
    if cyl: return np.stack([960+k*a, cv*1000+k*(z-Z)/D+sl*1000*a],-1)
    return np.stack([960+k*np.tan(a), cv*1000+k*(z-Z)/(D*np.cos(a))+sl*1000*np.tan(a)],-1)
if __name__=='__main__':
    print(Z.round(1))
    for cyl in(True,False):
        b=min((least_squares(lambda c:(pr(c,X,Z,cyl)-Q).ravel(),[x0,240,z0,-.2,1.2,0.,0.],loss='soft_l1',f_scale=6) for x0 in(-100,-160,-220) for z0 in(30,60,100)),key=lambda s:s.cost); print(cyl,b.cost.round(1),b.x.round(3).tolist()); print((pr(b.x,X,Z,cyl)-Q).round(0).tolist())
        json.dump(b.x.tolist(),open(f'~/.cache/msa-diorama/lane-gyeongju/dg/cam7_{int(cyl)}.json','w'))
