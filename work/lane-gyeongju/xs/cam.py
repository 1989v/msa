import json,os,re,numpy as np; from scipy.optimize import least_squares
L={}
for x in open('landmarks.json'):
    if '"lct-' in x: l=json.loads(re.sub(r'\}\]?,?\s*$','}',x.strip())); L[l['id'][-1]]=np.array(l['args']['ring'])+l['from'][1:]
def P(k,i,z): return np.array([*L[k][i],z])
def cam(p,Q,W,H):
    e=p[:3]; yaw,pit,f=p[3:6]; F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); V=np.cross(R,F); q=np.atleast_2d(Q)-e; d=q@F; return np.c_[W/2+f*(q@R)/d,H/2-f*(q@V)/d]
def fit(name,W,H,pts,p0,z=None,wz=5.):
    Q=np.array([a for a,_ in pts]); q=np.array([b for _,b in pts],float); w=~np.isnan(q); q0=np.nan_to_num(q)
    fun=lambda p:np.r_[((cam(p,Q,W,H)-q0)*w).ravel(),[] if z is None else [(p[2]-z)*wz]]
    r=least_squares(fun,p0,x_scale=[100,100,5,.1,.1,300],loss='soft_l1',f_scale=4); p=r.x; er=(cam(p,Q,W,H)-q); print(name,'eye',np.round(p[:3],1),'yaw',round(np.degrees(p[3]),2),'pit',round(np.degrees(p[4]),2),'f',round(p[5]),'fov',round(float(np.degrees(2*np.arctan(H/2/p[5]))),2),'err',np.round(er).tolist()); return p
def height(p,W,H,xy,px):   # z of the point above the plan position that shows at image height px
    lo,hi=-50.,600.
    for _ in range(50): m=(lo+hi)/2; v=cam(p,np.array([*xy,m]),W,H)[0,1]; lo,hi=(m,hi) if v>px else (lo,m)
    return round(m,1)
n=np.nan; HA,HB,HL=339.1,333.1,411.6
O26=np.array([2719,1104]); f26=lambda x,y:(x+O26[0],y+O26[1])
P26=[(P('2',5,HA),f26(288,294)),(P('3',5,HB),f26(577,340)),(P('1',3,HL),f26(908,97)),(P('2',20,320),f26(88,n)),(P('3',20,320),f26(375,n)),(P('1',40,290),f26(700,n)),(P('2',0,320),f26(236,n)),(P('3',0,320),f26(526,n)),(P('1',0,380),f26(872,n))]
O18=np.array([322,453]); f18=lambda x,y:(x+O18[0],y+O18[1])
P18=[(P('2',5,HA),f18(335,113)),(P('3',5,HB),f18(650,248)),(P('1',3,HL),f18(1000,78)),(P('2',20,320),f18(55,n)),(P('3',20,320),f18(404,n)),(P('1',40,290),f18(760,n)),(P('2',0,320),f18(262,n)),(P('3',0,320),f18(595,n)),(P('1',0,380),f18(966,n))]
k=2.842; O1=np.array([122.9,29.6]); f1=lambda x,y:(x/k+O1[0],y/k+O1[1])
P1=[(P('2',5,HA),f1(466,272)),(P('3',5,HB),f1(761,300)),(P('1',3,HL),f1(1072,88)),(P('2',20,320),f1(268,n)),(P('3',20,320),f1(584,n)),(P('1',40,290),f1(890,n)),(P('2',0,300),f1(390,n)),(P('3',0,300),f1(706,n)),(P('1',0,380),f1(1035,n))]
