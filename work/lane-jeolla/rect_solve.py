import numpy as np
from scipy.optimize import least_squares
W,H=1920,1279
def cam(p):
    f,yaw,pit,rol,cx,cy,cz=p; cyw,syw=np.cos(yaw),np.sin(yaw); fw=np.array([syw*np.cos(pit),cyw*np.cos(pit),np.sin(pit)]); r=np.cross(fw,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,fw); r2=r*np.cos(rol)+u*np.sin(rol); u2=u*np.cos(rol)-r*np.sin(rol); return f*1000,np.array([r2,u2,fw]),np.array([cx,cy,cz])
def proj(c,P): f,R,C=c; q=(np.asarray(P,float)-C)@R.T; return np.c_[W/2+f*q[:,0]/q[:,2],H/2-f*q[:,1]/q[:,2]]
a=9.45
def pts(q):
    za,zb,zc,zg,e,xl,xr,zr,D=q; b=0.
    return [((-xl,0,za),(278,661)),((xl,0,za),(1578,637)),((-xl,0,zb),(277,946)),((xl,0,zb),(1580,937)),((-a,0,zc),(234,407)),((a,0,zc),(1624,366)),((a,D,zc),(1674,463)),((-a-e,-e,zg),(212,394)),((a+e,-e,zg),(1637,350)),((a+e,D+e,zg),(1684,453)),((-xr,D/2,zr),(714,187)),((xr,D/2,zr),(1277,172)),((a,0,0),(1628,1125)),((a,D,0),(1674,1113))]
def res(p):
    c=cam(p[:7]); L=pts(p[7:]); P=proj(c,[l[0] for l in L]); r=(P-np.array([l[1] for l in L])).ravel(); return np.r_[r,(p[15]-13.4)*20,(p[11]-.42)*20]
best=None
for f0 in(2.,4.,6.):
    for cx0 in(5,12,20):
        p0=np.r_[f0,-.2*np.sign(cx0),.03,0,cx0,-f0*14,1.6,6,2,9.3,9.5,.42,8.8,4.,13,13.4]
        s=least_squares(res,p0,x_scale=np.abs(p0)+.1,max_nfev=3000); 
        if best is None or s.cost<best.cost: best=s
p=best.x; print('cost',round(best.cost,1)); print('cam f,yaw,pitch,roll,xyz',p[:7].round(3)); print('za zb zc zg e xl ridge-half zr depth',p[7:].round(2)); print(best.fun[:28].reshape(-1,2).round(1).tolist()); np.save('rect_cam.npy',p)
def onplane(px,y=0.,x=None):
    f,R,C=cam(p[:7]); d=np.array([(px[0]-W/2)/f,-(px[1]-H/2)/f,1])@R; t=(y-C[1])/d[1] if x is None else (x-C[0])/d[0]; return (C+d*t).round(2)
for n,q in dict(winUL_l=(533,448),winUL_r=(603,578),winU2_l=(642,443),winU2_r=(714,575),winLL=(533,735),winLLr=(603,862),win2Lr=(714,860),sillU=(512,593),sillUr=(732,590),R1l=(1118,435),R1r=(1193,570),R2l=(1236,430),R2r=(1308,565),archL_l=(310,460),archL_r=(387,575),archLtop=(345,455),archRl=(1460,540),archRr=(1558,545),archRtop=(1510,424),arL2=(312,855),arL2r=(388,740),arL2t=(345,720),pipeL=(424,400),pipe2=(757,400),pipe3=(1070,385),pipe4=(1413,360),band=(452,656),band2=(752,652),doorUl=(866,545),doorUr=(962,430),pierLr=(277,500),pierRl=(1578,500),pl=(452,500)).items(): print(n,onplane(q))
for n,q in dict(porchL=(752,936),porchR=(1022,920),balTopL=(752,535),balTopR=(1018,533),balBot=(752,636),arcl=(818,900),arcr=(950,900),arct=(885,690),openTop=(885,712),stepL=(705,1020),cheekTop=(765,855)).items(): print(n,onplane(q,-1.7))
print('--- roof'); 
for y in(3.5,5.,6.7,9.): print(y,'chimR',onplane((1420,150),y),onplane((1465,150),y),'chimL',onplane((478,182),y),onplane((515,182),y),'back chimL',onplane((548,217),y),onplane((582,217),y),'backR',onplane((1484,192),y))
print('dormer ends',onplane((463,238),6.7),onplane((1532,200),6.7),'eave of end dormer',onplane((1538,270),6.7-.9),'front dormer apex',onplane((935,175),1.5),onplane((935,175),2.5),'sill',onplane((880,310),1.8),onplane((1000,310),1.8),'dormer eaves',onplane((877,228),1.5),onplane((1028,245),1.5))
