"""camera of the aerial photo, fitted to the dome's outline on the map"""
import numpy as np, json, sys, os
from scipy.optimize import least_squares
d=json.load(open(os.environ['LANE_ROOT']+'/portal-fe/public/dioramas/tours/tour-2648073.json')); R={b['osm']:np.array(b['ring'],float).reshape(-1,2)*[1,-1] for b in d['buildings']}
D=R['way/488996869'][:-1]; W,Hh=1664,897
def dense(q,n=400):
    q=np.vstack([q,q[:1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]
c0=(D.max(0)+D.min(0))/2; D=c0+(D-c0)*np.array([58/np.ptp(D[:,0]),90.4/np.ptp(D[:,1])]); DD=dense(D)
def proj(p,P):
    x,y,z,yaw,pit,f=p; P=np.asarray(P,float); v=P-[x,y,z]; F=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.array([np.sin(yaw),-np.cos(yaw),0]); u=np.cross(r,F); w=v@F; return np.c_[W/2+f*(v@r)/w,Hh/2-f*(v@u)/w],w
base=np.array([(240,515),(300,530),(450,562),(600,578),(770,583),(900,578),(1050,553),(1140,522),(1172,498)],float)
gh=np.array([(0,722),(60,628),(150,478)],float); GN=R['way/488996834'][[-1,-2]] if 0 else np.array([[83.3,-31.9],[-10.1,-64.2]])
def res(p):
    q,_=proj(p,np.c_[DD,np.zeros(len(DD))]); o=[np.hypot(*(q-b).T).min() for b in base]; o+=[(q[:,0].min()-232),(q[:,0].max()-1178)]
    # apex height 30 at x 840 y 182 : highest silhouette point, taken over a rough egg
    A=np.array([0,5.]); t=np.linspace(0,1.57,24); S=np.vstack([np.c_[A+(DD[::8]-A)*np.sin(a),np.full(len(DD[::8]),30*np.cos(a))] for a in t]); s,_=proj(p,S); o.append(s[:,1].min()-182)
    g,_=proj(p,np.c_[np.linspace(GN[0],GN[1],60),np.full(60,1.)]); a,b=g[0],g[-1]; n=np.array([-(b-a)[1],(b-a)[0]]); n/=np.hypot(*n)+1e-9; o+=list(.5*((gh-a)@n)); return np.array(o)
def un(p,u,v,z=0.):
    x,y,zz,yaw,pit,f=p; F=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.array([np.sin(yaw),-np.cos(yaw),0]); w=np.cross(r,F); q=F*f+r*(u-W/2)-w*(v-Hh/2); return np.array([x,y])+q[:2]*(z-zz)/q[2]
def fit():
    best=None
    for ang in np.radians(range(-60,61,15)):
        for dist in(110,150,200):
            for f in(1100,1500,1900):
                c=np.array([np.cos(ang),np.sin(ang)])*dist; p0=[c[0],c[1],45,ang+np.pi,-.18,f]
                s=least_squares(res,p0,loss='soft_l1',f_scale=6)
                if best is None or s.cost<best.cost: best=s
    return best
if __name__=='__main__':
    b=fit(); print(b.cost,np.round(b.x,3).tolist()); print(np.round(res(b.x),1).tolist()); np.save(os.environ['S']+'/gj/cam4.npy',b.x)
    for n,u,v in[('door',728,590),('plaza front l',640,670),('plaza front r',940,690),('promenade bottom',940,893),('bridge l',1190,650),('bridge r',1590,700),('fountain cone 1',1593,755),('fountain cone 2',1655,735),('islet bank tip',1450,760),('pond nearest l',1050,740),('pond n edge',1190,575),('pond far w edge l',800,590),('white tent',640,810),('low bldg r end',228,640),('low bldg l far',160,510),('dark roof bldg l',1430,470),('dark roof r',1660,480),('white units bldg',1255,410),('white units r',1470,405),('water far',1190,320),('round trees',1600,600)]: print(n,un(b.x,u,v).round(1).tolist())
