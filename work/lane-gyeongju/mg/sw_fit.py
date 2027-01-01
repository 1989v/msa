import numpy as np,sys
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
q=float(sys.argv[1]) if len(sys.argv)>1 else 16.; H=133.*17/q; N=np.array([918.,629.])
P=np.array([(1310,585),(1270,548),(1275,757),(1215,470),(1045,305),(1240,395)],float); u=np.array([432,533,207,683,895,818.]); vb=np.array([720,717,690,692,670,690.])
def proj(p,XY,Z):
    cx,cy,a,f,eye,vh=p; d=(np.asarray(XY,float)-[cx,cy])/q; fw=np.array([-np.cos(a),np.sin(a)]); rt=np.array([-np.sin(a),-np.cos(a)]); dep=d@fw; return 500+f*(d@rt)/dep,vh-f*(Z-eye)/dep,dep
res=lambda p:(lambda U,V,d:np.r_[(U-u)/6,(V-vb)/14,(p[4]-1.6)/.5,(p[3]-700)/300])(*proj(p,P,0.))
p=min((least_squares(res,[cx,500,a,700,1.6,650]) for cx in(1500,1600,1700) for a in(0,.3)),key=lambda r:r.cost).x
K=np.array([(1240,395),(1200,320),(1130,265),(1055,260),(985,295),(920,370),(850,425),(790,445),(720,425),(670,375),(640,310),(590,235),(520,188),(445,190),(385,240),(365,320),(395,410),(440,475),(510,530),(600,580),(680,600),(760,598),(830,570),(890,530),(950,508),(1010,520),(1045,580),(1070,660),(1055,712),(1000,650),(940,550),(935,600),(950,680),(990,760),(1060,820),(1130,880),(1175,950),(1185,1020),(1160,1090),(1100,1145),(1010,1170),(930,1145),(865,1075),(840,990),(855,900),(900,850),(980,825),(1060,818),(1160,820),(1240,800),(1310,760),(1355,700),(1370,620),(1345,540),(1300,480),(1250,440),(1200,447),(1150,460),(1110,500),(1100,560),(1130,630),(1190,665),(1240,658),(1290,620),(1305,560),(1290,500),(1260,430),(1240,395)],float)
W=np.array([(818,478),(880,478),(920,462),(945,430),(948,408),(925,397),(870,393),(840,393),(800,398),(760,412),(725,432),(705,455),(693,480),(690,510),(692,540),(700,575),(712,598),(735,612),(760,617),(790,608),(815,590),(830,565),(832,550),(815,540),(780,533),(740,530),(690,532),(645,536),(600,543),(582,550),(590,555),(615,558),(640,551),(600,530),(560,513),(520,495),(500,485),(475,465),(455,445),(445,420),(440,390),(440,360),(455,335),(480,324),(505,320),(535,325),(565,343),(590,375),(598,410),(595,445),(585,475),(570,500),(545,525),(510,550),(470,575),(430,588),(390,592),(350,586),(300,570),(250,550),(200,532),(150,520),(110,512),(85,503),(95,507),(130,514),(180,518),(230,514),(300,503),(350,488),(385,468),(397,450),(385,437),(360,420),(320,400),(290,380),(250,345),(215,305),(205,275),(215,250),(250,225),(300,212),(350,207),(432,210),(500,220),(560,238),(610,260),(650,290),(680,330),(692,360),(695,385),(685,410),(665,430),(630,448),(590,465),(540,480),(500,482),(450,475),(420,460),(405,440),(410,428),(440,420),(500,420),(560,430),(640,447),(700,460),(760,472),(818,478)],float)
def spline(A,m):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1)**.5)]; from scipy.interpolate import CubicSpline; c=CubicSpline(s,A,bc_type='periodic' if np.allclose(A[0],A[-1]) else 'natural'); t=np.linspace(0,s[-1],3000); X=c(t); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,l[-1],m),l,X[:,k]) for k in range(X.shape[1])],1)
A=spline(K,320); B=spline(W,900)
def at(k,uv):   # height that puts the plan point k at the row of uv, and the column it then lands in
    z=np.full(len(uv),8.)
    for _ in range(12): X=N+(k-N)*(1-z/H)[:,None]; U,V,d=proj(p,X,z); z=p[4]+(p[5]-uv[:,1])*d/p[3]
    X=N+(k-N)*(1-z/H)[:,None]; U,V,d=proj(p,X,z); return z,U
Z=[];C=[]
for k in A: z,U=at(k,B); Z.append(z); C.append((U-B[:,0])**2/60.+ (z<1)*1e3)
Z=np.array(Z); C=np.array(C); n,m=C.shape; D=np.full((n,m),1e9); bk=np.zeros((n,m),int); D[0]=C[0]+1e3*(np.arange(m)>15); J=16
ds=np.linalg.norm(np.diff(A,axis=0),axis=1).mean()/q
for i in range(1,n):
    for j in range(m):
        a=max(0,j-J); g=D[i-1,a:j+1]+3.*np.maximum(np.abs(Z[i,j]-Z[i-1,a:j+1])/ds-1.2,0)**2+.05*(Z[i,j]-Z[i-1,a:j+1])**2; k=g.argmin(); D[i,j]=g[k]+C[i,j]; bk[i,j]=a+k
j=m-1-np.argmin(D[-1,::-1][:15]); path=[j]
for i in range(n-1,0,-1): j=bk[i,j]; path.append(j)
path=np.array(path[::-1]); z=Z[np.arange(n),path]; X=N+(A-N)*(1-z/H)[:,None]; er=np.sqrt(C[np.arange(n),path]*60)
zz=gaussian_filter1d(z,2.2,mode='wrap'); X3=np.c_[(X-N)/q*[1,-1],zz]; L=np.linalg.norm(np.diff(X3,axis=0),axis=1).sum(); print('q',q,'cam',p.round(2),'len %.0f'%L,'size',np.ptp(X3,axis=0).round(1),'err med %.0f max %.0f'%(np.median(er),er.max()))
np.save(sys.argv[2],X3) if len(sys.argv)>2 else None
if len(sys.argv)>3:
    for i in range(0,n,8): print(i,X3[i].round(1),'e%.0f'%er[i],end=' | ')
