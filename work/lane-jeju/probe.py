import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from prev import *
def tops(ids,pts):
    V,F,C=load(ids); R=RayMeshIntersector(trimesh.Trimesh(V,F,process=False)); p=np.array(pts,float); loc,ir,_=R.intersects_location(np.c_[p[:,:2],np.full(len(p),400.)],np.repeat([[0,0,-1.]],len(p),0),multiple_hits=False); z=np.full(len(p),np.nan); z[ir]=loc[:,2]; return z,V
