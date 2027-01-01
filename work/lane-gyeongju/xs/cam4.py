import io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.environ['S']+'/xs/cam.py').read())
from PIL import Image; W4,H4=Image.open(os.environ['S']+'/xs/n/p4.jpg').size; Wq,Hq=Image.open(os.environ['S']+'/xs/n/q4.jpg').size; print(W4,H4,Wq,Hq)
r=W4/Wq; q=lambda x,y:(x*r,y*r); X=lambda x,y,z:np.array([x,y,z],float); mid=lambda k,i,j,z:X(*((L[k][i]+L[k][j])/2),z)
PT=[(mid('1',2,3,411.6),q(272,150)),(X(*L['1'][42],405),q(612,385)),(X(*L['1'][22],405),q(333,640)),(mid('1',10,12,405),q(160,245)),(X(*L['1'][36],298),q(752,612)),(X(*L['1'][38],298),q(757,685)),
 (X(*L['3'][0],322),q(1000,335)),(X(*L['3'][5],333.1),q(958,350)),(X(*L['3'][8],327),q(1040,607)),(X(*L['3'][20],322),q(1248,435)),(X(*L['2'][5],339.1),q(1355,140))]
def best():
    B=None
    for yaw in np.arange(-180,180,30):
        for f in(500,750): 
            e=[40-60*np.cos(np.radians(yaw)),-40-60*np.sin(np.radians(yaw)),650]
            Q=np.array([a for a,_ in PT]); q_=np.array([b for _,b in PT],float); fun=lambda p:(cam(p,Q,W4,H4)-q_).ravel()
            try: s=least_squares(fun,[*e,np.radians(yaw),-1.15,f],x_scale=[50,50,50,.1,.1,200],loss='soft_l1',f_scale=6)
            except Exception: continue
            if s.x[2]>420 and (B is None or s.cost<B.cost): B=s
    return B
s=best(); p4=s.x; Q=np.array([a for a,_ in PT]); print('eye',np.round(p4[:3]),'yaw',round(np.degrees(p4[3])%360,1),'pit',round(np.degrees(p4[4]),1),'f',round(p4[5]),np.round((cam(p4,Q,W4,H4)-np.array([b for _,b in PT]))/r).astype(int).tolist())
def gr(x,y,z):
    px=q(x,y); e=p4[:3]; yaw,pit,f=p4[3:6]; F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); V=np.cross(R,F); d=F*f+R*(px[0]-W4/2)-V*(px[1]-H4/2); return np.round((e+d*(z-e[2])/d[2])[:2],1).tolist()
PT=[p for i,p in enumerate(PT) if i not in(1,2,4)]; s=best(); p4=s.x; Q=np.array([a for a,_ in PT]); print('eye',np.round(p4[:3]),'yaw',round(np.degrees(p4[3])%360,1),'pit',round(np.degrees(p4[4]),1),'f',round(p4[5]),np.round((cam(p4,Q,W4,H4)-np.array([b for _,b in PT]))/r).astype(int).tolist())
