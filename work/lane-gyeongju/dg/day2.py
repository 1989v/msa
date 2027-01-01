import numpy as np; from scipy.optimize import least_squares
# hall frame: x along the front (left of the picture = -x), y towards the back, z above the court; the camera stands in front, on the left
N=['cx','cy','cz','yaw','pit','rol','f','z0','hc','XU','XL','FU','FL','zL','sU','sL','ol','zel','ou','zeu','SY','rail','D']
P0=dict(cx=-20,cy=-32,cz=1.6,yaw=1.0,pit=.18,rol=0,f=1500,z0=3.7,hc=4.8,XU=15.6,XL=18.2,FU=13.5,FL=16.5,zL=2.1,sU=4,sL=8,ol=3.4,zel=8.3,ou=3.4,zeu=15,SY=-1.7,rail=.8,D=16.7)
SG=dict(cx=30,cy=30,cz=.4,yaw=3,pit=3,rol=.05,f=500,z0=.3,hc=.4,XU=1,XL=1.5,FU=4,FL=5,zL=.2,sU=1,sL=2,ol=.6,zel=2,ou=.6,zeu=3,SY=.8,rail=.1,D=.3)
X=[-12.05,-8.16,-2.72,2.72,8.16,12.05]
def pts(q):
    D=q['D']/2; n=q['z0']+q['hc']; L=[]
    for x,uv in zip(X[:5],[(859,640),(1026,668),(1231,672),(1416,680),(1588,668)]): L.append(((x,-D,n),uv,1))
    for k,uv in zip((1,2),[(785,690),(735,715)]): L.append(((X[0],-D+q['D']*k/4,n),uv,.6))
    L+=[((X[0],-D,q['z0']+.1),(855,866),1)]
    ex,ey=12.05+q['ol'],D+q['ol']; L+=[((-ex,-ey,q['zel']),(727,372),.7),((ex,-ey,q['zel']),(1893,487),.7),((-ex,ey,q['zel']),(474,612),.7)]
    ux,uy=12.05*.836+q['ou'],D-2+q['ou']; L+=[((-ux,-uy,q['zeu']),(800,112),.7),((ux,-uy,q['zeu']),(1745,264),.7),((-ux,uy,q['zeu']),(577,385),.7)]
    zU=q['z0']-.35; r=q['rail']
    L+=[((-q['XU'],-q['FU'],zU),(738,873),1),((-q['XU'],-q['FU'],zU+r),(738,825),1),((-q['sU'],-q['FU'],zU),(1273,874),1),((q['sU'],-q['FU'],zU),(1572,872),.8)]
    L+=[((-q['XL'],-q['FL'],q['zL']),(556,990),1),((-q['XL']+.3,-q['FL']+.3,q['zL']+r),(588,912),1),((-q['sL'],-q['FL']+.3,q['zL']),(1190,985),1),((-q['XL'],-q['FL'],0),(544,1172),1),((-q['XL']+.3,q['SY'],q['zL']),(440,1008),1),((-q['XL'],q['SY'],0),(425,1160),1)]
    return L
def proj(q,p):
    d=np.array(p)-[q['cx'],q['cy'],q['cz']]; cy,sy=np.cos(q['yaw']),np.sin(q['yaw']); cp,sp=np.cos(q['pit']),np.sin(q['pit']); fw=np.array([cy*cp,sy*cp,sp]); rt=np.array([sy,-cy,0]); up=np.cross(rt,fw); c,s=np.cos(q['rol']),np.sin(q['rol']); rt,up=c*rt+s*up,c*up-s*rt; w=d@fw; return np.array([960+q['f']*(d@rt)/w,643-q['f']*(d@up)/w])
def R(v):
    q=dict(zip(N,v)); return np.concatenate([(proj(q,p)-uv)/6*w for p,uv,w in pts(q)]+[[(q[k]-P0[k])/SG[k] for k in N]])
r=least_squares(R,[P0[k] for k in N],x_scale=[SG[k] for k in N],loss='soft_l1',max_nfev=4000); q=dict(zip(N,r.x)); print('cost',r.cost); print({k:round(float(v),2) for k,v in q.items()})
for p,uv,w in pts(q): print(np.round(p,1),uv,(proj(q,p)-uv).round(0))
