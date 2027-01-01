import numpy as np
from scipy.optimize import least_squares
F=1304.
# name: (symmetrical half width key, sign, depth key, height key), pixel in m1, pixel in m2 ; y None = x only
P=[]
def pair(w,r,z,l1,r1,l2,r2):
    for s,a,b in((-1,l1,l2),(1,r1,r2)): P.append((w,s,r,z,a,b))
pair('eaveW','eaveR','eaveZ',(488,558.7),(1328.7,544.3),(365,450),(1475,471.7))
pair('eaveW','eaveR','cornT',(489.5,528.3),(1326.3,513.7),(376.7,408.3),(1465.7,432.3))
pair('ridgeW','ridgeR','ridgeZ',(685.7,486.7),(1137.5,480),(646.7,390.7),(1208.3,402.3))
pair('footW','footR','footZ',(654.3,521.7),(1171.3,514.5),(595.7,420),(1256.7,433))
pair('balW','balR','slabZ',(511.7,656.3),(1307.5,640.7),(384.3,579),(1447.7,597.7))
pair('balW','balR','parZ',(512.5,627),(1305,612.5),(386.7,541),(1446.7,557))
pair('balW','balR','railZ',(513.8,616.2),(1304.3,601.2),(390,526),(1443,546))
pair('p1','balR','slabZ',(551.9,656),(1268,642.5),(439,580.7),(1393,598.7))
pair('p2','balR','slabZ',(632.5,655),(1190.9,644),(547,584),(1290.3,597.7))
pair('wallW','wallR','wallT',(568.8,568),(1248.8,556),None,(1365,489))
pair('w1','wallR','winT',None,(1206.3,589.5),(535.6,515.7),(1306.2,531))
pair('w2','wallR','winT',(690.6,599.3),(1133.2,591.3),(632.9,518.5),(1211,529))
pair('w3','wallR','winT',(765,598),(1060.4,592),None,None)
pair('c1','colR','capZ',(796.3,636.3),(1028.3,631),(757.3,557.3),(1082.3,560.7))
pair('c2','colR','capZ',(867.5,635),(958,633),(857,558.7),(983.3,560))
pair('pevW','pevR','pevZ',(765.8,618),(1057.5,612.5),(714,531),(1126,536.7))
pair('pevW','pevR','pevT',(766,604),(1057.5,598.8),(715.7,511.7),(1125,516.7))
pair('prdW','prdR','prdZ',(817.5,577.5),(1008,573),(791,483.3),(1053.3,487))
pair('flW','flR','flZ',(801,710.8),(1020,707.5),(743.3,651),(1085.7,654.3))
pair('soW','zero','zero',(643,878),(1185,866),(172,1003),(1609,1018))
pair('siW','zero','zero',(828,878),(1003,873),(668,1020),(1137,1021))
x0=dict(eaveW=24,eaveR=45,eaveZ=14,cornT=16,ridgeW=15,ridgeR=62,ridgeZ=22,footW=17,footR=50,footZ=17,balW=22,balR=45,slabZ=9.5,parZ=11.5,railZ=12.3,p1=20.5,p2=16,wallW=20.7,wallR=50,wallT=16,w1=18.2,w2=13.7,w3=9.1,winT=14,c1=5.8,colR=34,c2=2.3,capZ=9.5,pevW=6.8,pevR=32,pevZ=10,pevT=10.6,prdW=4.6,prdR=36,prdZ=13,flW=5,flR=19,flZ=5,soW=6,siW=2.)
K=list(x0); v0=np.r_[[x0[k] for k in K],[0,-29,1.6,0,.2,0],[0,-11,1.6,0,.2,0]]
def proj(c,p):
    x,y,z,yaw,pit,rol=c; d=np.array(p)-[x,y,z]; cy,sy=np.cos(yaw),np.sin(yaw); a=d[0]*cy-d[1]*sy; b=d[0]*sy+d[1]*cy; cp,sp=np.cos(pit),np.sin(pit); f=b*cp+d[2]*sp; u=-b*sp+d[2]*cp; X=F*a/f; Y=-F*u/f; cr,sr=np.cos(rol),np.sin(rol); return 960+X*cr-Y*sr,539+X*sr+Y*cr
def res(v,full=False):
    s=dict(zip(K,v)); s['zero']=0; n=len(K); C=(v[n:n+6],v[n+6:n+12]); e=[]
    for w,g,r,z,a,b in P:
        for c,q in zip(C,(a,b)):
            if q is None: continue
            u,t=proj(c,(g*s[w],s[r],s[z])); e+=[u-q[0],t-q[1]]
    if full: return np.array(e)
    return np.r_[np.array(e)/1.5,(s['eaveW']-24.03)/.1,(v[n+2]-1.6)/.15,(v[n+8]-1.6)/.15,(s['ridgeR']-s['eaveR']-16.9)/1.5]
s=least_squares(res,v0,loss='soft_l1',x_scale='jac'); e=res(s.x,True); print('rms px',np.sqrt((e**2).mean()).round(2),'max',abs(e).max().round(1)); print({k:round(float(q),2) for k,q in zip(K,s.x)}); print(s.x[len(K):].round(3))
i=0
for w,g,r,z,a,b in P:
    o=[]
    for q in(a,b):
        if q is None: continue
        o.append(e[i:i+2].round(1).tolist()); i+=2
    print(w,z,g,o)
