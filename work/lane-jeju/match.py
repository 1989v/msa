"""the model from the camera of a photo, beside the photo"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from prev import *
from pose import fit
D=os.path.dirname(__file__)+'/ref/dk/'
P={'w':fit([((-206,398,97.8),(672,322)),((-56,124,.0),(583,612)),((-44,270,0),(838,537)),((-199,70,3),(253,531)),((-60,250,0),(790,535),(.3,.3)),((-24,285,0),(915,545),(.5,.5))],960,643,[100,-60,85,-1.,0,0,900],(350,333))[0],
 'e1':fit([((152,89,98.6),(290,223)),((167,-76,95),(549,215)),((-56,124,0),(145,540)),((-65,-108,2),(842,476)),((-28,-36,2),(624,462)),((68,151,0),(152,438)),((2,-137,0),(795,440)),((167,-181,54),(686,294))],960,643,[-226,141,140,2.0,-.1,0,900],(250,243))[0]}
def cam(k): x,y,z,a,b,_,f=P[k]; return [x,y,z,x+np.sin(a)*np.cos(b)*100,y+np.cos(a)*np.cos(b)*100,z+np.sin(b)*100,float(np.degrees(2*np.arctan(480/f)))]
if __name__=='__main__':
    V,F,C=load(sys.argv[2].split(',')); w=V[F]; N=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; R=RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); O=[]
    for k in P:
        c=cam(k)
        z=R.intersects_location([[c[0],c[1],400.]],[[0,0,-1.]],multiple_hits=False)[0]; print(k,'camera',np.round(c[:3],1),'ground',z[:,2].round(1))
        if len(z): c[2]=max(c[2],z[0,2]+1.7)
        O.append(cv2.hconcat([shot(R,F,N,C,c,960,643).copy(),cv2.imread(D+k+'.jpg')]))
    cv2.imwrite(sys.argv[1],cv2.vconcat(O))
