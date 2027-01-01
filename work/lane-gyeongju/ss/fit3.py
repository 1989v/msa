"""camera of the photograph taken over the water in front of the landing stage, solved from the stage; then where the glass house behind it stands"""
import os,json,math,numpy as np; from scipy.optimize import least_squares
R=json.load(open('regions/suseong.json')); w=next(w for w in R['works'] if w['id']=='ss-stage-1'); print(w['at'],w['turn'],w['z'],w['args']); a=math.radians(w['turn']+90); rot=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); L=lambda x,y,z:np.array([*(rot@[x,y]+w['at']),z+w['z']]); W,H=1200,675
def proj(p,X):
    e=p[:3]; y,t,f=p[3:6]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R_=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R_,F); d=np.asarray(X,float)-e; z=d@F; return np.stack([W/2+f*(d@R_)/z,H/2-f*(d@U)/z],-1)
def back(p,uv,z=None,plane=None):
    e=p[:3]; y,t,f=p[3:6]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)]); R_=np.array([np.sin(y),-np.cos(y),0]); U=np.cross(R_,F); d=F+R_*(uv[0]-W/2)/f-U*(uv[1]-H/2)/f
    if plane is None: return e+d*(z-e[2])/d[2]
    q,n=plane; return e+d*((q-e)@n)/(d@n)
S=w['args']['sails']; z0=.38; Q=[(-18.9,3.5,z0),(-1.9,3.5,z0),(1.9,3.5,z0),(18.9,3.5,z0),(-1.8,3.9,z0),(1.8,3.9,z0),(-18.4,8.76,2.1),(-2.4,8.76,2.1),(2.4,8.76,2.1),(18.4,8.76,2.1)]; Y=np.array([(490,559.6),(682,545),(744.6,541),(911,529),(690,555),(740,553),(492.5,524),(678,516),(748.7,507.5),(901,499)],float)
X_=lambda k:np.array([L(x*k[0],y*k[1],z*k[2]) for x,y,z in Q]); best=None
for yaw in(-110,-90,-70):
    for h in(15,25): r=least_squares(lambda p:np.r_[(proj(p,X_(p[6:]))-Y).ravel(),(p[5]-900)/300,(p[6:]-1)/.08],[-165,-70,h,math.radians(yaw),-.25,900,1,1,1],bounds=([-260,-125,6,-3.2,-.8,500,.7,.7,.7],[-60,20,70,0,.1,2200,1.3,1.3,1.4]),loss='soft_l1',f_scale=3); best=r if best is None or r.cost<best.cost else best
X=X_(best.x[6:]); print('scale',best.x[6:].round(2))
p=best.x; print('cam',p[:3].round(1),'yaw',round(math.degrees(p[3]),1),'pitch',round(math.degrees(p[4]),1),'f',round(p[5]),'vfov',round(math.degrees(2*math.atan(H/2/p[5])),1)); print((proj(p,X)-Y).round(1).tolist())
F=np.array([math.cos(p[3]),math.sin(p[3]),0]); d=p[:3]+F*100; print('SHOT',*p[:3].round(2),*(p[:3]+100*np.array([math.cos(p[3])*math.cos(p[4]),math.sin(p[3])*math.cos(p[4]),math.sin(p[4])])).round(2),sep=',')
n=np.array([-math.sin(math.radians(4.9)),math.cos(math.radians(4.9)),0.])
for y0 in(-163,-165,-167,-169):
    q=np.array([-160.,y0,0]); print('front line at',y0,{k:back(p,uv,plane=(q,n)).round(1).tolist() for k,uv in dict(towerTL=(549,258),towerTR=(610,258.5),eaveL=(452.5,296),baseL=(435,325),towerfoot=(609,360)).items()})
np.save(os.environ['S']+'/ss/cam4.npy',p)
