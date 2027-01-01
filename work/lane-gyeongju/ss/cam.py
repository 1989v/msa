"""where the picture from the air was taken, from points that the map also has; then reads places off it"""
import numpy as np; from scipy.optimize import least_squares
W,H=1280,960
def proj(p,X):
    e=p[:3]; y,t,f=p[3],p[4],p[5]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,F); d=np.asarray(X,float)-e; z=d@F; return np.stack([W/2+f*(d@R)/z,H/2-f*(d@U)/z],-1)
def back(p,uv,z=0.):
    e=p[:3]; y,t,f=p[3],p[4],p[5]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R,F); u,v=uv; d=F+R*(u-W/2)/f-U*(v-H/2)/f; return e+d*(z-e[2])/d[2]
P=[((324,75,0),(778,514)),((262,-97,0),(908,573)),((4,73,1),(613,605)),((30,72,1),(640,614)),((-298,103,0),(318,782)),((-364,91,4),(236,848)),((-54,169,8),(520,605)),((-7,141,8),(571,596)),((353,-163,0),(998,571))]
if __name__=='__main__':
    X=np.array([a for a,b in P],float); Y=np.array([b for a,b in P],float); best=None
    for y0 in(20,40,60):
        r=least_squares(lambda p:(proj(p,X)-Y).ravel(),[-600,-300,250,np.radians(y0),-.3,870],loss='soft_l1',f_scale=4); best=r if best is None or r.cost<best.cost else best
    p=best.x; print('cam',p[:3].round(1),'yaw',np.degrees(p[3]).round(1),'pitch',np.degrees(p[4]).round(1),'f',p[5].round(),'hfov',np.degrees(2*np.arctan(W/2/p[5])).round(1)); print((proj(p,X)-Y).round(1)); np.save('/dev/null' if 0 else __file__.replace('cam.py','cam.npy'),p)
    for n,uv in dict(fountain_w=(683,662),fountain_mid=(705,640),fountain_e=(735,624),smallpier=(489,679),crossing=(425,632),bluegreen=(980,466),parkinglot=(1180,650),boathouse=(790,737),podA=(722,820),podB=(708,838),apt=(690,430),hill=(820,500),southbank=(752,790),lawn=(690,530),crosswalk=(425,632)).items(): print(n,back(p,uv)[:2].round(0))
