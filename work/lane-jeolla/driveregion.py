"""writes regions/cheongnam-drive.json from the aerial view: pines, posts, kerbs, gate, phoenix; the ground along the drive is pinned level where the surface model reads tree tops"""
import json,os,math,numpy as np
S=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/'); LAT0,LON0=36.4627999,127.4917999; kx=111320*math.cos(math.radians(LAT0)); C=np.array([-250.,-225.])
a=np.load(S+'cn-ground.npy'); ax,Z=a[:,0],a[:,1:].copy(); st=ax[1]-ax[0]; X,Y=np.meshgrid(ax,ax,indexing='ij')
P=lambda u,v:np.array([-350+u/8.125,-155-v/8.125])
ROAD=np.array([(-190,-174),(-200,-191),(-209,-208),(-220,-236),(-228,-250),(-244,-265),(-261,-277),(-277,-287)],float)
import sys; sys.path.insert(0,os.getcwd()); import land
d=json.load(open('../../public/dioramas/tours/tour-127916.json')); r=[p for p in d['paths'] if p['osm']=='way/1476683238'][0]; r=r.get('line') or r.get('points') or r.get('path') or list(r.values())[2]
R_=np.array([(r[i],-r[i+1]) for i in range(0,len(r),2)] if not isinstance(r[0],list) else r,float); R_=R_[np.r_[True,np.linalg.norm(np.diff(R_,axis=0),axis=1)>.3]]
if np.hypot(*(R_[0]-ROAD[0]))>5: R_=R_[::-1]
ROAD=R_[:int(np.argmin(np.hypot(*(R_-ROAD[-1]).T)))+1]; print('road',len(ROAD),ROAD[0],ROAD[-1])
def dens(q,s=1.): l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,l[-1],int(l[-1]/s)+1); return np.c_[np.interp(u,l,q[:,0]),np.interp(u,l,q[:,1])]
D=dens(ROAD,.5); AER=dens(np.array([P(*q) for q in((1262,160),(1237,210),(1188,300),(1137,430),(1103,520),(1062,605),(1010,700),(945,785),(880,860),(800,930),(700,985),(625,1025))]),.5)
def shift(p):
    """from the aerial view to the mapped road"""
    q=AER[np.argmin(np.hypot(*(AER-p).T))]; m=D[np.argmin(np.hypot(*(D-q).T))]; return p+(m-q)
HL=np.array([(-318,-199),(-309,-181),(-283,-183),(-251,-179),(-224,-175),(-212,-178),(-209,-183),(-256,-245),(-281,-254),(-308,-259),(-326,-254),(-342,-246)],float)
import fishpond as fp
# ground: level lawn, drive that rises a little to the gate, blended into the surface model
VILLA=float(sys.argv[1]); LAWN=-8.95
dd=np.array([np.hypot(D[:,0]-x,D[:,1]-y).min() for x,y in zip(X.ravel(),Y.ravel())]).reshape(X.shape); ii=np.array([np.hypot(D[:,0]-x,D[:,1]-y).argmin() for x,y in zip(X.ravel(),Y.ravel())]).reshape(X.shape); u=ii/(len(D)-1)
along=np.interp(u,[0,.10,.30,.70,.92,1],[-6.6,-7.3,-8.5,-8.95,VILLA-.05,VILLA-.05]); lawn=fp.inside(X,Y,HL)
e=np.array([np.hypot(*(np.clip(((np.array([x,y])-HL)*(q:=np.roll(HL,-1,0)-HL)).sum(1)/(q*q).sum(1),0,1)[:,None]*q+HL-np.array([x,y])).T).min() for x,y in zip(X.ravel(),Y.ravel())]).reshape(X.shape); e=np.where(lawn,0,e)
w1=1/(e+4)**2; w2=1/(dd+1)**2; T_=(LAWN*w1+along*w2)/(w1+w2); far=np.minimum(e,dd-7); w=np.clip((far-6)/24.,0,1); w=w*w*(3-2*w); Zn=T_*(1-w)+Z*w; vill=np.hypot(X+296.3,Y+321.7); pin=(w<.98)&(vill>58)&(X>-346)&~((X<-330)&(Y>-215)); Zn=np.where(pin,Zn,Z)
z0=None
rel=land.Relief(LAT0,LON0,560); z0=float(rel.at(*C)); print('origin ground',round(z0,2),'pins',int(pin.sum()),'lift',round(float((Zn-Z)[pin].min()),2),round(float((Zn-Z)[pin].max()),2))
def gz(x,y):
    i=int((x-ax[0])/st); j=int((y-ax[0])/st); u=(x-ax[i])/st; v=(y-ax[j])/st; A,B,E,F=Zn[i,j],Zn[i+1,j],Zn[i+1,j+1],Zn[i,j+1]; h1=A+u*(B-A)+v*(E-B) if u>=v else A+u*(E-F)+v*(F-A); return h1,A*(1-u)*(1-v)+B*u*(1-v)+F*(1-u)*v+E*u*v
G=lambda p:min(gz(*p)); at=lambda p,h=0:[round(float(p[0]-C[0]),2),round(float(p[1]-C[1]),2),round(float(G(p)-z0+h),2)]
west=[(1204,247,20),(1145,325,25),(1098,434,26),(1055,525,24),(1010,623,19),(965,698,23),(908,783,25),(845,845,23),(774,904,21),(696,955,23),(608,996,20),(537,1003,26)]; east=[(1259,284,28),(1205,360,23),(1167,446,20),(1124,537,19),(1089,622,21),(1042,712,19),(986,797,23),(922,872,23),(769,994,23),(670,1085,25)]
others=[(712,895,25),(610,1104,17)]
pines=[]
for q in(west,east,others):
    for x,y,r in q:
        p=P(x,y); s=shift(p) if y<1000 else p; o=D[np.argmin(np.hypot(*(D-s).T))]; v=s-o; l=np.hypot(*v); wide=max(r/8.125*2*1.06,4.6); need=2.+.8+wide*.30
        if l<need and y<1000: s=o+v/l*need
        pines.append([*at(s,-.05),round(wide,2)])
def offset(q,s):
    t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; return q+np.c_[-t[:,1],t[:,0]]*s
def clean(q,s,m):   # drop points that come nearer to the road than the offset
    return np.array([p for p in q if np.hypot(*(D-p).T).min()>abs(s)*m])
M=D[(np.arange(len(D))*.5>9.5)&(np.arange(len(D))<len(D)-16)]; posts=[]; kerbs=[]
for s in(-1,1):
    k=clean(offset(M,s*2.12),2.12,.97); L=dens(k,2.); kerbs.append([at(p,-.09) for p in L]); L=dens(clean(offset(M,s*2.75),2.75,.97),2.); posts.append([at(p) for p in L])
g0=D[int(6.5/.5)]; dr=D[int(9/.5)]-D[int(4/.5)]; dr/=np.linalg.norm(dr); t=math.degrees(math.atan2(-dr[0],dr[1])); gate=[*at(g0),round(t,1)]; xa=np.array([math.cos(math.radians(t)),math.sin(math.radians(t))]); lp=g0+xa*10.6+dr*4.6; lodge=[*at(lp),round(t,1)]
bird=P(762,462); bird=[*at(bird),68.]
VC=np.array([-296.3,-321.7]); vz=VILLA-z0; court=[[*(np.round(VC+np.array(q)-C,2).tolist()),round(vz+.42,2),tt,k] for q,tt,k in(((1.2,27.0),150,1.02),((7.6,30.4),20,1.08),((2.6,32.6),95,.98),((11.2,25.6),320,.94))]
quinces=[[*(np.round(VC+np.array((-23.4,-17.))-C,2).tolist()),round(vz-.05,2),.6,1.]]
trees=[]
for x,y,kind,k in((1040,427,'broadleaved',1.),(855,963,'broadleaved',1.05),(1135,675,'broadleaved',1.1),(1088,755,'broadleaved',.9),(980,515,'broadleaved',1.2),(925,620,'broadleaved',1.),(785,780,'broadleaved',1.3),(690,810,'broadleaved',1.35),(745,1050,'broadleaved',1.35),(810,1140,'needleleaved',1.3),(870,1110,'needleleaved',1.1),(900,1000,'needleleaved',1.2),(840,1020,'needleleaved',1.),(645,900,'needleleaved',1.1),(565,920,'needleleaved',1.2),(500,890,'needleleaved',1.5),(400,900,'needleleaved',1.7),(260,885,'broadleaved',1.4),(330,440,'broadleaved',1.2),(366,362,'broadleaved',1.),(1140,260,'broadleaved',1.2),(1290,220,'needleleaved',1.6),(700,190,'broadleaved',1.),(795,175,'broadleaved',1.1),(470,215,'needleleaved',1.6),(560,190,'needleleaved',1.5),(640,150,'needleleaved',1.4),(860,150,'needleleaved',1.2),(960,140,'needleleaved',1.2)):
    p=shift(P(x,y)) if y<1000 and x>680 else P(x,y); trees.append([round(float(p[0]-C[0]),1),round(float(p[1]-C[1]),1),kind,k])
zone=[(-345,-246),(-320,-197),(-308,-179),(-283,-181),(-251,-177),(-224,-172.5),(-206,-172),(-190,-180),(-184,-196),(-196,-228),(-206,-252),(-222,-272),(-238,-271),(-262,-258),(-282,-256),(-308,-261),(-327,-256)]
lawn=[[-345,-246],[-320,-198],[-308,-181],[-283,-183],[-251,-179],[-224,-175],[-207,-172],[-184,-184],[-181,-205],[-196,-240],[-207,-262],[-220,-292],[-246,-300],[-278,-296],[-292,-284],[-300,-268],[-326,-256]]
lat=LAT0+C[1]/110574; lon=LON0+C[0]/(111320*math.cos(math.radians(LAT0))); args=dict(pines=pines,court=court,posts=posts,kerbs=kerbs,gate_=gate,lodge_=lodge,bird=bird,quinces=quinces,tell=1)
json.dump({"name":"청남대 진입로와 헬기장","origin":{"lat":round(lat,7),"lon":round(lon,7)},"zones":[[[round(x-C[0],1),round(y-C[1],1)] for x,y in zone]],"only":["-"],"style":"gung","soil":False,"face":-90,"datum":True,"pins":[[round(float(x-C[0]),2),round(float(y-C[1]),2),round(float(z-z0),2)] for x,y,z in zip(X[pin],Y[pin],Zn[pin])],"lawn":[[[round(x-C[0],1),round(y-C[1],1)] for x,y in lawn]],"works":[{"id":"cheongnam-drive","name":"청남대 진입로","make":"cheongnam_drive","at":[0,0],"turn":-90,"args":args,"z":0,"keep":3}],"trees":trees},open('regions/cheongnam-drive.json','w'),ensure_ascii=False)
print(len(pines),'pines',len(trees),'trees gate',gate,'lodge',lodge,'bird',bird)
w=lambda p,h:f'{p[0]:.1f},{p[1]:.1f},{h}'
def job(n,a,b,ha,hb,s=':2'): return f'{n}={a[0]:.1f},{a[1]:.1f},{ha+G(a)-G(b):.2f},{b[0]:.1f},{b[1]:.1f},{hb}{s}'
f=lambda m:D[int(m/.5)]
out=g0-dr*13.2+xa*(-.9)
J=[job('dgate',out,out+dr*30,1.6,1.5),job('avenue',f(96),f(66),1.6,1.5),job('entry',D[np.argmin(np.hypot(*(D-np.array([-259.5,-275.5])).T))]+np.array([-.6,.8]),VC+np.array([3,27]),1.6,1.9),job('bird',np.array([-221.5,-221.5]),P(762,462),1.7,3.2),job('table',f(60),f(50)+np.array([-6,2]),1.6,2.)]
open(S+'drivejobs.txt','w').write(' '.join(J)); print(J)
