# 정비공사 배치도(공공누리 제1유형)의 등고선 높이 표기를 표고 자료에 맞춰 도면 → 지도 변환을 구한다
import numpy as np,land,json
from scipy.optimize import least_squares
la,lo=36.462111,127.11364
R=land.Relief(la,lo,450)
P=np.array([(1740,570,125),(755,530,95),(290,100,90),(850,95,75),(330,765,75),(1165,1140,65),(1835,790,100),(1850,705,105),(1845,630,110),(1830,595,115),(1495,1100,70),(1520,1055,75),(1553,1045,80),(1590,1050,85),(1655,1030,90),(1705,975,95),(1740,375,110),(1765,440,115),(1780,470,120),(1540,210,105),(1375,155,100),(1250,165,95),(1190,125,90),(978,155,85),(935,140,80),(500,1192,75),(935,1218,70),(485,908,80),(478,830,85),(1355,638,107),(1565,695,116)],float)
O=P[29,:2]
def tr(p,q):
    t,s,x,y,_=p; d=(q[:,:2]-O)*[1,-1]/s; a=np.radians(90-t)  # t = 도면에서 북쪽이 향하는 각
    c,n=np.cos(a),np.sin(a); return np.c_[x+c*d[:,0]-n*d[:,1],y+n*d[:,0]+c*d[:,1]]
def z(p): q=tr(p,P); return np.array([float(R.at(np.array([a]),np.array([b]))[0]) if np.ndim(R.at(np.array([a]),np.array([b]))) else float(R.at(a,b)) for a,b in q])
def f(p): return z(p)-P[:,2]-p[4]
best=[]
for t in range(0,360,15):
    for x in(20,60,100):
        for y in(20,80,130):
            r=least_squares(f,[t,3.1,x,y,-60],x_scale=[10,.1,20,20,5],bounds=([-400,2.9,-150,-150,-200],[800,3.3,250,300,100]),loss='soft_l1',diff_step=[.01,.01,.05,.05,.01],max_nfev=60)
            best.append((r.cost,*r.x))
best.sort(); seen=[]
for b in best:
    if all(abs(b[3]-s[3])+abs(b[4]-s[4])>15 for s in seen): seen.append(b); print(np.round(b,2), 'rms',np.round(np.sqrt(np.mean(f(b[1:])**2)),2))
    if len(seen)>5: break
p=seen[0][1:]
N={'무령':(1355,638),'6':(1306,655),'5':(1322,690),'4':(1545,672),'3':(1560,695),'2':(1577,721),'1':(1594,763),'적석총':(1660,680),'전시관':(1000,753),'녹색광장':(958,862),'정상':(1740,570),'매표소':(640,850),'관리':(745,612),'주차장':(500,980)}
for k,v in N.items(): q=tr(p,np.array([v],float))[0]; print(k,q.round(1))
