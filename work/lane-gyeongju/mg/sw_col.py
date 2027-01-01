import numpy as np,sys,os
sys.argv=['x','15.5']; S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju')
src=open(S+'/mg/sw_fit.py').read().split('A=spline(K,320)')[0]; exec(src)
X=np.load(S+'/mg/sw_course.npy'); XY=N+X[:,:2]*[q,-q]; U,V,d=proj(p,XY,X[:,2])
C=[(93,184,200,None),(178,174,186,668),(243,168,180,670),(207,244,254,690),(320,224,246,672),(395,212,232,665),(448,150,170,665),(473,280,312,670),(497,280,312,680),(533,296,316,717),(432,250,268,720),(563,112,136,665),(585,96,112,665),(622,112,126,660),(632,112,130,662),(683,258,276,692),(705,28,56,660),(797,44,66,650),(818,308,319,690),(895,8,24,670)]
for u_,a,b,vb_ in C:
    i=a+np.abs(U[a:b]-u_); i=a+int(np.abs(U[a:b]-u_).argmin()); g=p[4]+(p[5]-vb_)*d[i]/p[3] if vb_ else 9
    print(u_,'idx',i,'u%.0f'%U[i],'plan',X[i].round(1),'v3',XY[i].round(),'ground %.1f'%g)
for n,b in dict(a=(1045,305),b=(1215,470),c=(1270,548),d=(1310,585),e=(1275,757),f=(1113,622),g=(995,560),h=(883,645),i=(1100,808),j=(985,1120),k=(1140,1045),l=(515,262),m=(855,450),n=(640,345)).items():
    u1,_,dd=proj(p,np.array([b],float),0.); print(n,'u%.0f'%u1[0],((np.array(b)-N)/q*[1,-1]).round(1),'nearest idx',np.linalg.norm(X[:,:2]-(np.array(b)-N)/q*[1,-1],axis=1).argsort()[:3])
print('eye',((p[:2]-N)/q*[1,-1]).round(1),p[2:].round(2))
