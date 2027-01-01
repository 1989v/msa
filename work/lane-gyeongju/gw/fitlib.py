from ray import *
def back(ph,X,k=K,wh=(1200,1598)):
    x,y,z,yaw,pit,F,rol=C[ph]; d=np.asarray(X,float)-[x,y,z]; a=np.radians(yaw); f=np.array([np.sin(a),np.cos(a)]); r=np.array([np.cos(a),-np.sin(a)]); u=d[:,:2]@r; v=d[:,:2]@f; w=d[:,2]; b=np.radians(pit); D=v*np.cos(b)+w*np.sin(b); U=-v*np.sin(b)+w*np.cos(b); c,q=np.cos(np.radians(rol)),np.sin(np.radians(rol)); a_,b_=u*F/D,-U*F/D; return np.c_[wh[0]/2+a_*c-b_*q,wh[1]/2+a_*q+b_*c]/k,D
