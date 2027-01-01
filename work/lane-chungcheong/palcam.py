"""palcam.py : 궁궐정원 사진(w3/06, 1800x1012 로 늘린 화소)의 촬영 자리를 궁궐정원 좌표(x 못 건너편, y 왼쪽, z 산책로 0)에서 푼다. 끝에 모형 전체 좌표의 shoot-free 작업도 찍는다"""
import sys,numpy as np; from scipy.optimize import least_squares
W,H=1800,1012; P=[((14.3,-5,0),(1530,499)),((14.3,-5,2.62),(1530,383)),((14.3,-11,0),(1797,507)),((14.3,-11,2.62),(1797,392)),((-19.9,-1.6,2.69),(858,700)),((-19.9,6.6,2.69),(108,640)),((-19.9,-1.6,.55),(805,945)),((-19.9,6.6,.55),(112,890)),((12.5,-5.,.1),(1520,505)),((12.5,-11.,.1),(1790,514))]
def proj(c,X):
    x,y,z,yaw,pit,f=c; X=np.atleast_2d(np.asarray(X,float)); fw=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); r=np.array([np.sin(yaw),-np.cos(yaw),0]); u=np.cross(r,fw); d=X-[x,y,z]; k=d@fw; return np.c_[W/2+(d@r)/k*f,H/2-(d@u)/k*f]
A=np.linspace(0,2*np.pi,181); RIM=np.c_[-1.1+3.5*np.cos(A),.8+3.5*np.sin(A),0*A+.02]
def res(c):
    q=proj(c,[a for a,_ in P])-[b for _,b in P]; i=proj(c,RIM); e=[i[:,0].min()-950,i[:,0].max()-1305,i[:,1].max()-628]; n=proj(c,[(-12.5,y,.1) for y in np.linspace(-9,9,37)]); l=[np.interp(u,n[::-1,0] if n[0,0]>n[-1,0] else n[:,0],n[::-1,1] if n[0,0]>n[-1,0] else n[:,1])-v for u,v in((940,766),(1430,812))]; return np.r_[q.ravel(),np.array(e)*2,np.array(l)*2]
best=min((least_squares(res,[x,y,z,yw,-.15,f],loss='soft_l1',f_scale=12) for x in(-27,-33) for y in(0,5) for z in(5,7) for yw in(-.3,0) for f in(1500,2200)),key=lambda r:r.cost)
if __name__=='__main__':
    c=best.x; print('cam',c.round(3),'cost',round(best.cost,1)); print(res(c).round(0))
    al=np.radians(-14.9); PG=np.array(eval(sys.argv[1])); g=lambda x,y:PG+np.array([x*np.cos(al)-y*np.sin(al),x*np.sin(al)+y*np.cos(al)]); o=g(*c[:2]); t=np.array([c[0]+40*np.cos(c[3])*np.cos(c[4]),c[1]+40*np.sin(c[3])*np.cos(c[4])]); t=g(*t); print('FOV=%.2f'%(2*np.degrees(np.arctan(H/2/c[5]))),f'!{o[0]:.2f},{o[1]:.2f},{c[2]+.02:.2f},{t[0]:.2f},{t[1]:.2f},{c[2]+.02+40*np.sin(c[4]):.2f}')
