"""fit the dome's profile and the camera together to the outline in the aerial photo"""
import numpy as np, os, sys, cv2
sys.path.insert(0,os.environ['S']+'/gj'); import cam4 as C
from scipy.optimize import least_squares
sil=np.array([(232,490),(248,440),(275,392),(312,348),(362,305),(430,270),(500,240),(560,218),(640,200),(720,186),(800,181),(860,183),(920,198),(980,222),(1030,252),(1075,290),(1110,330),(1138,375),(1155,420),(1166,460),(1172,500)],float)
D=C.D
def outline(A,phi):
    v=C.dense(D,1200)-A; a=np.unwrap(np.arctan2(v[:,1],v[:,0])); a,i=np.unique(np.round(a%(2*np.pi),5),return_index=True); r=np.hypot(*v.T)[i]; return np.interp(np.asarray(phi)%(2*np.pi),np.r_[a-2*np.pi,a,a+2*np.pi],np.r_[r,r,r])
def expo(phi,pN,pS,pE): c,s=np.cos(phi),np.sin(phi); return pE*c*c+np.where(s>0,pN,pS)*s*s
def surf(phi,th,A,h,pN,pS,pE):
    p=expo(phi,pN,pS,pE); R=outline(A,phi); r=R*np.sin(th)**(2/p); return np.stack([A[0]+r*np.cos(phi),A[1]+r*np.sin(phi),h*np.cos(th)**(2/p)],-1)
G=np.meshgrid(np.linspace(0,2*np.pi,73)[:-1],np.linspace(.02,np.pi/2,26))
def res(q):
    cam=q[:6]; A=np.array([0,q[6]]); S=surf(G[0],G[1],A,30.,q[7],q[8],q[9]).reshape(-1,3); s,_=C.proj(cam,S); H=cv2.convexHull(s.astype(np.float32))
    o=[cv2.pointPolygonTest(H,(float(a),float(b)),True) for a,b in sil]; b,_=C.proj(cam,np.c_[C.DD,np.zeros(len(C.DD))]); o+=[np.hypot(*(b-k).T).min() for k in C.base]; o+=[.5*(q[6]-2)*0,(q[7]-2.1)*20,(q[8]-1.8)*20,(q[9]-2.1)*20]; return np.array(o)
if __name__=='__main__':
    c0=np.load(os.environ['S']+'/gj/cam4.npy'); best=None
    for ay in(-5,5,12):
        for dz in(0,10): 
            q0=np.r_[c0,ay,2.1,1.8,2.1]; q0[2]+=dz; s=least_squares(res,q0,x_scale=np.r_[10,10,5,.1,.05,100,5,.2,.2,.2],loss='soft_l1',f_scale=5)
            if best is None or s.cost<best.cost: best=s
    print(best.cost,np.round(best.x,3).tolist()); print(np.round(res(best.x),1).tolist()); np.save(os.environ['S']+'/gj/dome.npy',best.x)
