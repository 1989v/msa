from m10 import *
import cv2,json
from shapely.geometry import Polygon
d=json.load(open(os.path.expanduser('~/IdeaProjects/msa-diorama-gyeongju/portal-fe/public/dioramas/tours/tour-126498.json'))) ; xy=lambda r:np.array(r,float).reshape(-1,2)*[1,-1]; B_={b['osm']:xy(b['ring']) for b in d['buildings']}
if __name__=='__main__':
    im=cv2.imread('o/t1.jpg')
    def over(out,polys,pad,s):
        U=np.vstack([proj(CAM['t1'],np.c_[q,np.full(len(q),z)],WH['t1']) for q,z,_ in polys]); x0,y0=np.maximum(U.min(0)-pad,0).astype(int); x1,y1=(U.max(0)+pad).astype(int); c=im[y0:y1,x0:x1].copy(); c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        for q,z,col in polys: u=(proj(CAM['t1'],np.c_[q,np.full(len(q),z)],WH['t1'])-[x0,y0])*s; cv2.polylines(c,[u.round().astype(np.int32)],True,col,2)
        cv2.imwrite(out,c); print(out,c.shape,(x0,y0),s)
    q=B_['way/636503308']; print(q.round(1).tolist()); over('p_park.jpg',[(q,20,(0,0,255)),(q,30,(0,255,255)),(q,36,(255,0,255))],60,.9)
    near=[(k,Polygon(v).area,v.mean(0).round(1)) for k,v in B_.items() if -110<v.mean(0)[0]<80 and -230<v.mean(0)[1]<-120]; print(near)
    k=max(near,key=lambda a:a[1])[0]; print(k,B_[k].round(1).tolist()); over('p_nori.jpg',[(B_[k],4,(0,0,255)),(B_[k],12,(0,255,255))],120,1.)
