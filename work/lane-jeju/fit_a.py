"""where the lookout photograph a was pointing: fits yaw, focal length and eye height to the banks of the river"""
import sys,os; sys.path[:0]=[os.getcwd(),os.path.expanduser('~/.cache/msa-diorama/lane-jeju')]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from gen_sc import *
import reedbay,cv2; from scipy.optimize import least_squares
bay=reedbay.Bay(np.array(basin.exterior.coords)[:-1],r1(river),[np.array(Polygon(q).exterior.coords) for q in rings],[])
EYE=np.array([715.6,-382.3])
near=[(655,385),(672,410),(700,440),(740,470),(780,492),(860,530),(955,568)]; far_=[(728,352),(740,372),(760,400),(800,430)]; 
def back(u,v,yaw,F,v0,H): d=F*H/(np.asarray(v,float)-v0); l=(np.asarray(u,float)-480)/F*d; f=np.array([np.cos(yaw),np.sin(yaw)]); r=np.array([f[1],-f[0]]); return EYE+np.outer(d,f)+np.outer(l,r)
pts=np.array(near+far_,float); tg=np.array(W[568185460] if 0 else []) 
import shapely
def cost(p):
    q=back(pts[:,0],pts[:,1],*p); return np.clip(shapely.distance(bay.W.boundary,shapely.points(q)),0,150)/np.maximum(1,np.hypot(*(q-EYE).T)/300)
best=None
for y0 in range(190,250,6):
    for F in(620,720,820,950):
        for v0 in(294,):
            s=least_squares(cost,[np.radians(y0),F,v0,73.],bounds=([3,500,288,68],[4.6,1200,300,84]),x_scale=[.02,20,2,2]); 
            if best is None or s.cost<best.cost: best=s
p=best.x; print('yaw',np.degrees(p[0]),'F',p[1],'v0',p[2],'H',p[3],'cost',best.cost,cost(p).round(1))
im=cv2.imread(S_+'/ref/sc/a.jpg')
def proj(q,z=-.6):
    d=np.asarray(q,float)-EYE; f=np.array([np.cos(p[0]),np.sin(p[0])]); r=np.array([f[1],-f[0]]); a=d@f; l=d@r; k=a>30; return np.c_[480+p[1]*l[k]/a[k],p[2]+p[1]*p[3]/a[k]]
def dr(q,c):
    q=reedbay.even(q,8.); e=proj(q); [cv2.circle(im,(int(x),int(y)),1,c,-1) for x,y in e if 0<=x<960 and 0<=y<640]
for l in rings_ if 0 else [np.array(k.coords) for k in getattr(bay.W.boundary,'geoms',[bay.W.boundary])]: dr(l,(0,0,255))
for q in rings: dr(q,(0,255,255))
for q in isl: dr(q,(255,255,0))
for a in d['areas']:
    if a['kind']=='water': dr(np.array(a['ring']).reshape(-1,2)*[1,-1],(255,0,255))
dr(np.array(basin.exterior.coords),(255,255,255)); cv2.imwrite(S_+'/fit_a.png',cv2.resize(im,None,fx=1.6,fy=1.6)); np.save(S_+'/fit_a.npy',p)
