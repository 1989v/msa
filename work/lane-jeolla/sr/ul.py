import numpy as np, sys; sys.path.insert(0,sys.path[0]); from cam import rel,D
from scipy.optimize import least_squares
SK=np.array([(0,86),(40,100),(75,122),(105,118),(145,106),(200,117),(260,128),(300,122),(335,112),(370,122),(395,132),(430,120),(470,82),(500,92),(520,85),(560,92),(620,96),(655,75),(690,67),(725,68),(760,85),(790,100),(805,103),(825,135),(848,160),(865,200),(885,230),(905,250),(940,268),(1000,280),(1060,288),(1100,280),(1150,275),(1200,256),(1280,236)],float)
P=[((853,613),(-87,-10.5,16.3)),((846,700),(-87,-10.5,1.)),((515,742),(-139,-40,0)),((1050,710),(-46,-15,4))]   # z above the ground there
g=lambda x,y:float(rel.at(np.array([x]),np.array([y]))[0])
def proj(q,p):
    x,y,z,yaw,pit,f=q; f*=1000; d=np.array(p)-(x,y,z); c,s=np.cos(yaw),np.sin(yaw); r=d[0]*c-d[1]*s; fw=d[0]*s+d[1]*c; u=d[2]; cp,sp=np.cos(pit),np.sin(pit); F=fw*cp+u*sp; U=-fw*sp+u*cp; return 640+f*r/F,426.5-f*U/F
def F(q,full=False):
    o=[]
    for (a,b),(x,y,z) in P: u,v=proj(q,(x,y,g(x,y)+z)); o+=[u-a,v-b]
    for (a,b),(x,y,z) in (((690,67),(-1905,2640,647)),)[:0]: u,v=proj(q,(x,y,z)); o+=[u-a,v-b]
    return np.array(o)
for f in(1.61,1.85,2.1):
    G=lambda q:F([*q,f]); r=least_squares(G,[62,-325,62,np.radians(-32),0.02]); q=[*r.x,f]; print('f',f,'cam',np.round(r.x[:3],1),'yaw',round(np.degrees(r.x[3]),1),'pitch',round(np.degrees(r.x[4]),1),'res',np.round(r.fun,1))
    b=q[3]+np.arctan((SK[:,0]-640)/(f*1000)); X=q[0]+np.sin(b)[:,None]*D; Y=q[1]+np.cos(b)[:,None]*D; Z=rel.raw(X,Y)-rel.z0; e=np.arctan2(Z-q[2],D); e[:,D<700]=-1; i=e.argmax(1)
    for (a,y0),bb,k,n in zip(SK,b,i,range(99)):
        u,v=proj(q,(X[n,k],Y[n,k],Z[n,k])); f==1.85 and print(int(a),int(y0),'bearing',round(np.degrees(bb),1),'dem row',int(v),'at',int(D[k]),(int(X[n,k]),int(Y[n,k]),int(Z[n,k])))
print('---- joint')
def sky(q,px):
    f=q[5]; b=q[3]+np.arctan((px-640)/(f*1000)); X=q[0]+np.sin(b)[:,None]*D; Y=q[1]+np.cos(b)[:,None]*D; Z=rel.raw(X,Y)-rel.z0; e=np.arctan2(Z-q[2],np.broadcast_to(D,Z.shape)).copy(); e[:,D<700]=-1; i=e.argmax(1); n=np.arange(len(px)); return b,X[n,i],Y[n,i],Z[n,i],D[i],e[n,i]
far=np.array([(0,86),(40,100),(75,122),(105,118),(145,106),(200,117),(260,128),(300,122),(335,112),(370,122),(395,132),(905,250),(940,268),(1000,280),(1060,288),(1100,280),(1150,275),(1200,256),(1280,236)],float)
best=[]
for yw in(-45,-38,-32,-26,-20):
  for x0,y0 in((62,-325),(95,-280),(20,-420)):
    def G(q):
        q=[*q,1.85]; o=list(F(q)*.6); _,X,Y,Z,d,e=sky(q,far[:,0]); v=np.array([proj(q,(a,b,c))[1] for a,b,c in zip(X,Y,Z)]); return np.array(o+list((v-far[:,1])*.5))
    r=least_squares(G,[x0,y0,60,np.radians(yw),0.02],loss='soft_l1',f_scale=6,diff_step=1e-3); best.append((r.cost,r.x))
best.sort(key=lambda t:t[0])
for c,x in best[:4]: print(round(c,1),np.round(x[:3],1),np.round(np.degrees(x[3:]),2))
q=[*best[0][1],1.85]; print('local res',np.round(F(q),1)); b,X,Y,Z,d,e=sky(q,SK[:,0])
for (a,y0),bb,x,y,z,dd in zip(SK,b,X,Y,Z,d): print(int(a),int(y0),round(np.degrees(bb),1),'dem row',int(proj(q,(x,y,z))[1]),(int(x),int(y),int(z)),int(dd))
