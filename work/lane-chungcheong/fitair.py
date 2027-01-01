"""camera of ref/sj/h5/04.jpg (aerial from the south-west), pixels of the picture enlarged to 1920x1308"""
import numpy as np,os
from scipy.optimize import least_squares
from fitlib2 import proj,rot
C=(960.,654.); Z0=-6.6
P=[((200,-190,-3.),(895,618)),((80,-92,-6.3),(372,670)),((251,-286,-6.2),(1200,628)),((177,-397,Z0),(1645,720)),((252,-297,Z0),(1290,648)),((148,-229,-7.6),(965,676)),((229,-162,-7.6),(700,605)),((-95,-336,-2.),(1085,1088)),((63,-315,Z0),(1210,792)),((-54,-321,-3.),(1092,985)),((192,-36,Z0),(495,607)),((254,-54,-7.6),(610,585)),((18,-402,-7.),(1735,905)),((27,-372,-5.),(1545,985))]
W=np.array([p for p,_ in P],float); q=np.array([b for _,b in P],float)
def res(c): return np.r_[(proj(W,c,C)-q).ravel(),c[5]*200]
if __name__=='__main__':
    best=min((least_squares(res,np.array([x,y,z,yw,-.25,0,f]),loss='soft_l1',f_scale=6,x_scale=[100,100,50,1,.3,.1,1000],max_nfev=900) for x,y in((-220,-360),(-260,-420),(-200,-450)) for z in(60,110) for yw in(1.,1.3) for f in(1000,1500)),key=lambda r:r.cost); c=best.x
    print('cost',round(best.cost,1),'cam',c.round(3),'fov',np.degrees(2*np.arctan(654/c[6])).round(1)); e=proj(W,c,C)-q; [print(a[0],'->',b.round(0),'off',d.round(0)) for a,b,d in zip(P,proj(W,c,C),e)]; np.save(os.environ['S']+'/fitair.npy',c)
    s,u,f=rot(*c[3:6]); print('aim',(c[:3]+f*300).round(1))
    def on(p,z): d=f*c[6]+s*(p[0]-C[0])-u*(p[1]-C[1]); return (c[:3]+d*(z-c[2])/d[2])[:2].round(1)
    for n,p in dict(ring_l=(1012,1088),ring_r=(1158,1088),ring_t=(1085,1058),ring_b=(1085,1122),outer_l=(955,1090),outer_r=(1215,1090),green_l=(1193,1168),green_r=(1338,1168),green_t=(1265,1135),green_b=(1265,1205),blue_l=(1160,1168),blue_r=(1373,1168),low_l=(1228,1248),low_r=(1395,1248),low_t=(1310,1205),low_b=(1310,1292),bridge_a=(1050,1255),bridge_b=(1125,1205),loop_l=(915,1180),loop_r=(1110,1180),pad_l=(860,1230),pad_r=(1435,1180),pad_t=(960,1065),grid_a=(590,975),grid_b=(760,905),grid_c=(930,965),grid_d=(810,1082)).items(): print(n,on(p,-1.5))
