"""second pass: roof surface from the vent rows and the inner arches as well; writes fitna2.npz"""
import numpy as np, fitna as A
from fitna import *
q=lambda p,x0,y0,k:np.c_[x0+np.array(p,float)[:,0]/k,y0+np.array(p,float)[:,1]/k]
E1=lambda p:q(p,735,420,8); E2=lambda p:q(p,448,500,6); E3=lambda p:q(p,235,560,5.5)
ROW={'NW':('b',[E1(p) for p in([(275,152),(555,175),(875,192),(945,202),(1240,220),(1590,243)],[(210,202),(530,220),(560,222),(850,245),(920,250),(1265,275),(1610,302)],[(155,293),(470,315),(505,318),(800,343),(880,347),(1180,372),(1580,402)],[(155,353),(480,378),(775,402),(855,408),(1205,437),(1525,462)],[(155,413),(440,440),(760,460),(825,468),(1150,495),(1465,522)],[(160,480),(410,500),(720,525),(805,535),(1110,562),(1405,585)],[(160,543),(385,563),(690,590),(770,600),(1090,628),(1340,650)],[(160,610),(345,625),(660,658),(742,668),(1070,698),(1280,718)],[(165,685),(320,695),(645,725),(715,735),(1045,770),(1215,785)])],
 [E1(p) for p in([(560,175),(505,318),(480,378),(445,440),(410,500),(385,563),(345,625),(320,695)],[(945,202),(920,250),(880,347),(855,408),(825,468),(805,535),(770,600),(742,668),(715,735)],[(1285,222),(1265,275),(1230,375),(1205,437),(1185,500),(1160,565),(1135,630),(1115,703),(1087,772)])]),
'S':('b',[E2(p) for p in([(148,105),(143,235),(140,350),(137,390)],[(255,65),(265,230),(272,370),(275,470)],[(365,60),(385,235),(400,360),(415,485)],[(465,55),(505,235),(533,360),(560,500)],[(608,70),(670,250),(710,375),(745,515)],[(713,85),(785,265),(830,390),(875,515)],[(818,108),(900,280),(955,405),(1005,515)],[(925,125),(1015,290),(1070,415),(1125,515)],[(1030,150),(1130,300),(1195,430),(1250,518)])],
 [E2(p) for p in([(143,232),(265,232),(385,235),(505,237),(670,250),(787,265),(900,278),(1013,290),(1128,303)],[(140,357),(272,360),(402,362),(533,363),(708,377),(830,392),(955,407),(1072,418),(1193,432)])]),
'NE':('a',[E3(p) for p in([(90,193),(185,248),(370,365),(400,383),(600,505),(725,582)],[(140,150),(280,232),(475,347),(498,365),(700,483),(890,597)],[(235,135),(375,215),(570,325),(598,347),(800,462),(985,573)],[(328,123),(470,200),(660,308),(690,327),(895,440),(1075,545)],[(435,108),(570,185),(765,292),(795,312),(1000,417),(1185,522)],[(523,105),(658,175),(850,280),(880,300),(1085,405),(1270,507)],[(600,95),(740,165),(935,270),(965,290),(1165,395),(1350,493)],[(683,90),(820,160),(1010,262),(1045,280),(1245,382),(1435,478)],[(757,85),(895,150),(1090,252),(1120,270),(1325,370),(1505,465)],[(848,85),(975,147),(1160,243),(1195,262),(1395,357),(1560,440)])],
 [E3(p) for p in([(190,255),(290,237),(388,225),(478,206),(585,193),(668,183),(755,173),(833,168),(908,160),(985,152)],[(400,383),(498,365),(598,347),(690,327),(795,312),(880,300),(965,290),(1045,280),(1120,270),(1195,262)],[(612,515),(712,492),(812,470),(905,448),(1015,427),(1095,413),(1180,402),(1255,390),(1335,377),(1410,367)])])}
ARC={'S':G([(613,850),(625,860),(660,893),(700,912),(760,920),(820,912),(870,890),(915,850)]),'NE':G([(930,840),(945,780),(952,710),(940,650),(900,590),(835,520)]),'NW':G([(712,522),(690,530),(650,555),(610,590),(580,640),(565,690),(568,737)])}
IARC={('a','NW'):D1([(1190,322),(1230,360),(1240,395),(1225,440),(1190,480),(1155,495)]),('a','NE'):D1([(690,400),(720,440),(760,470),(850,510),(940,525),(1012,522)]),('a','S'):D1([(1020,280),(960,272),(890,280),(820,300),(760,325),(710,360)]),('b','NW'):E1([(110,865),(200,838),(360,800),(530,787),(700,800),(850,835),(980,885),(1080,935),(1125,970)]),('b','S'):D2([(620,325),(595,350),(605,375),(640,405),(690,428)])}
NC=13
def frame(k,t): a=AX[k]; c,s=np.cos(t),np.sin(t); return np.array([a[0]*c-a[1]*s,a[0]*s+a[1]*c])
def uv2(k,p): a=AX[k]; r=p-HUB; return (r@a-45)/25.,(r@np.array([-a[1],a[0]]))/28.
def H2(k,c,p): u,v=uv2(k,p); return c[0]+c[1]*u+c[2]*u*u+c[3]*u**3+c[4]*v+c[5]*u*v+c[6]*v*v+c[7]*u*v*v+c[8]*u*u*v*v+c[9]*v**3+c[10]*v**4+c[11]*u*u*v+c[12]*u*v**4
NR={k:len(ROW[k][1]) for k in W}; NV={k:len(ROW[k][2]) for k in W}; N0=3*NC; N1=N0+4+28; off={}; o=N1
for k in W: off[k]=(o,o+1,o+1+NR[k],o+1+NR[k]+NV[k]); o=off[k][3]
NX=o
def unpack2(x): return {k:x[i*NC:i*NC+NC] for i,k in enumerate(W)},x[N0:N0+2],x[N0+2],x[N0+3],{v:x[N0+4+i*7:N0+11+i*7] for i,v in enumerate(K)},{k:(x[off[k][0]],x[off[k][1]:off[k][2]],x[off[k][2]:off[k][3]]) for k in W}
def shift(k,c,s,P):
    p=P.copy()
    for _ in range(4): p=P-H2(k,c,p)[:,None]*s
    return p
def res2(x,full=False):
    h,s,zh,zb,C,g=unpack2(x); r=[]; T={}
    for k in W:
        p=shift(k,h[k],s,OUT[k]); z=H2(k,h[k],p); a=shift(k,h[k],s,dense(ARC[k],40)); T[k]=(np.c_[p,z],np.c_[p,z*0],np.c_[a,H2(k,h[k],a)]); r.append(h[k]*np.array([0,0,.05,.1,.05,.1,.05,.1,.15,.2,.15,.2,.2])); 
    for v in K:
        d=V[v]; c=C[v]; w=1. if v in'ab' else .7
        for k,p in d['rim'].items():
            e=near(proj(c,T[k][0],d['wh']),p); r.append(e.ravel()*w)
            if v in'ab': Q=proj(c,T[k][0],d['wh'])[[0,-1]]; P=np.stack([p[0],p[-1]]); r.append(((Q-P) if np.linalg.norm(Q-P)<np.linalg.norm(Q[::-1]-P) else Q[::-1]-P).ravel()*.5)
        for k,p in d['base'].items(): e=near(proj(c,T[k][1],d['wh']),p); r.append(e.ravel()*.5*(1 if v in'ab' else np.tile([.1,1],len(p))))
        if d['oc'] is not None: t=np.linspace(0,2*np.pi,40); r.append(near(proj(c,np.c_[HUB-s*zh+np.c_[np.cos(t),np.sin(t)]*6,0*t+zh],d['wh']),d['oc']).ravel())
        if d['blk'] is not None: r.append((proj(c,np.c_[G([(928,221),(638,221)])-s*zb,[zb,zb]],d['wh'])-d['blk']).ravel())
        for P,Q in d['gp']: r.append((proj(c,np.array([P],float),d['wh'])[0]-Q)*.4)
        if 'cor' in d: k,i,Q=d['cor']; r.append(proj(c,T[k][0][[i]],d['wh'])[0]-Q)
    for (v,k),p in IARC.items(): r.append(near(proj(C[v],T[k][2],V[v]['wh']),p).ravel())
    for k in W:
        v,rows,cols=ROW[k]; t,ur,vr=g[k]; a=frame(k,t); n=np.array([-a[1],a[0]]); w=np.linspace(-32,32,33); y=np.linspace(22,74,27)
        for i,p in enumerate(rows): Pq=HUB+ur[i]*a+w[:,None]*n; r.append(near(proj(C[v],np.c_[Pq,H2(k,h[k],Pq)],V[v]['wh']),p).ravel())
        for i,p in enumerate(cols): Pq=HUB+y[:,None]*a+vr[i]*n; r.append(near(proj(C[v],np.c_[Pq,H2(k,h[k],Pq)],V[v]['wh']),p).ravel())
    r.append([C['c'][2]*5-7.5,C['d'][2]*5-8,C['a'][6]*40,C['b'][6]*40,C['c'][6]*100,C['d'][6]*100,(C['d'][1]+92)*.5]); return np.concatenate([np.ravel(a) for a in r]) if not full else (T,C,h,s,zh,zb,g)
if __name__=='__main__':
    x1=np.load(S+'/fitna.npz')['x']; h,s,zh,zb,C=unpack(x1); hh=[]
    for k in W:
        p=outline(k,h[k],s); z=H(k,h[k],p); u,v=uv2(k,p); B=np.stack([1+0*u,u,u*u,v,v*v,u*v*v],1); m=np.linalg.solve(B.T@B+np.eye(6)*.05,B.T@z); c=np.zeros(NC); c[[0,1,2,4,6,7]]=m; hh.append(c)
    x0=np.r_[np.concatenate(hh),s,zh,zb,np.concatenate([C[v] for v in K])]
    for k,a,b,cv in(('S',62,31,[6,-6]),('NE',68,30,[17,3,-10]),('NW',66,30,[-16,-3,9])): x0=np.r_[x0,0,np.linspace(a,b,NR[k]),sorted(cv,reverse=(k!='NW'))]
    best=None
    for sg in((1,1,1),(-1,1,1),(1,-1,1),(1,1,-1)):
        x=x0.copy()
        for k,g in zip(W,sg): x[off[k][2]:off[k][3]]*=g
        o=least_squares(res2,x,loss='soft_l1',f_scale=2,max_nfev=120); print(sg,round(o.cost,1),flush=True)
        if best is None or o.cost<best.cost: best=o
    x=best.x; np.savez(S+'/fitna2.npz',x=x); T,C,h,s,zh,zb,g=res2(x,True); print('shift',s.round(3),'hub',round(zh,2),'block',round(zb,2))
    for v in K: print(v,C[v].round(3).tolist())
    for k in W: print(k,h[k].round(2).tolist(),'\n rim',T[k][0][::9,2].round(1),'\n arc',T[k][2][::6,2].round(1),'\n grid',round(np.degrees(g[k][0]),2),g[k][1].round(2),g[k][2].round(2))
    r=res2(x); print('rms',np.sqrt((r**2).mean()).round(2))
