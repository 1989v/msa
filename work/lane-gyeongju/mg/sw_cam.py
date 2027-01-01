import numpy as np
from scipy.optimize import least_squares
# plan positions read by eye from the view from above (px, 17 px = 1 m) and where the same posts stand in the view from the lawn
P=np.array([(1310,585),(1270,548),(1275,757),(1215,470),(1045,305),(1240,395)],float); u=np.array([432,533,207,683,895,818.]); vb=np.array([720,717,690,692,670,690.])
def proj(p,XY,Z):
    cx,cy,a,f,eye,vh=p; d=np.asarray(XY,float)-[cx,cy]; fw=np.array([-np.cos(a),np.sin(a)]); rt=np.array([-fw[1]*-1,0]) if 0 else np.array([-np.sin(a),-np.cos(a)]); dep=d@fw/17; r=d@rt/17; return 500+f*r/dep,vh-f*(Z-eye)/dep,dep
def res(p): U,V,d=proj(p,P,0.); return np.r_[(U-u)/8,(V-vb)/14,(p[4]-1.6)/.6,(p[3]-800)/400]
best=min((least_squares(res,[cx,500,a,800,1.6,650]) for cx in(1500,1600,1700) for a in(-.3,0,.3)),key=lambda r:r.cost); p=best.x; print(p.round(2),best.cost); print(np.c_[P,u,np.array(proj(p,P,0.)).T.round(0),vb])
np.save('/tmp/swcam.npy',p) if 0 else None
def zof(p,XY,v): U,V,d=proj(p,np.array([XY]),0.); return p[4]+(p[5]-v)*d[0]/p[3],U[0]
for n,XY,v in[('big over A',(1350,585),213),('big left end',(1290,775),295),('big right',(1300,480),330),('straight over B',(1300,560),425),('junction',(1240,395),478),('right arc',(1045,265),398),('right arc top',(1130,262),440),('ring left',(1190,665),440),('ring far',(1100,550),470),('S bend',(855,900),445),('far left end',(1100,1145),505),('ring bottom',(930,1145),505),('valley',(1010,785),585),('low loop right',(420,220),560),('low loop low',(640,310),612),('low loop far',(510,530),535),('loop top',(1000,640),330)]: z,U=zof(p,XY,v); print(n,XY,'z=%.1f u=%.0f'%(z,U))
print()
K=[(1240,395),(1200,320),(1130,265),(1055,260),(985,295),(920,370),(850,425),(790,445),(720,425),(670,375),(640,310),(590,235),(520,188),(445,190),(385,240),(365,320),(395,410),(440,475),(510,530),(600,580),(680,600),(760,598),(830,570),(890,530),(950,508),(1010,520),(1045,580),(1070,660),(1055,712),(1000,650),(940,550),(935,600),(950,680),(990,760),(1060,820),(1130,880),(1175,950),(1185,1020),(1160,1090),(1100,1145),(1010,1170),(930,1145),(865,1075),(840,990),(855,900),(900,850),(980,825),(1060,818),(1160,820),(1240,800),(1310,760),(1355,700),(1370,620),(1345,540),(1300,480),(1250,440),(1200,447),(1150,460),(1110,500),(1100,560),(1130,630),(1190,665),(1240,658),(1290,620),(1305,560),(1290,500),(1260,430)]
U,V,d=proj(p,np.array(K),0.)
for i,(k,a,dd) in enumerate(zip(K,U,d)): print(i,k,'u=%.0f dep=%.0f px/m=%.1f'%(a,dd,p[3]/dd),end=' | ')
