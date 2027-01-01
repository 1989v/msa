import io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.environ['S']+'/xs/cam2.py').read()); p26=fx('26',5664,4248,P26,[-1500,-500,.3,.05],5,4700); p18=fx('18',4032,3024,P18,[-700,-250,.1,.1],4,3100)
P1b=P1+[(P('1',42,86),f1(n,962)),(P('1',42,40),f1(n,1075)),(P('2',20,323),f1(n,297)),(P('3',20,320),f1(n,322))]
p1=fit('p1b',1024,592,P1b,[-524,-268,297,.24,-.22,538],None)
for m,i in(('2',7),('2',6),('3',6),('3',7)): print('SE wall at hub',m,i,'p1 px',(cam(p1,P(m,i,330),1024,592)[0]-O1)*k,'z@272/300',height(p1,1024,592,L[m][i],f1(0,272 if m=='2' else 302)[1]),'| 26 px',cam(p26,P(m,i,330),5664,4248)[0]-O26)
# plan points on a level seen in p1: podium edges, pool, promenade
def ground(p,W,H,px,z):
    e=p[:3]; yaw,pit,f=p[3:6]; F=np.array([np.cos(yaw)*np.cos(pit),np.sin(yaw)*np.cos(pit),np.sin(pit)]); R=np.cross(F,[0,0,1]); R/=np.linalg.norm(R); V=np.cross(R,F); d=F*f+R*(px[0]-W/2)-V*(px[1]-H/2); t=(z-e[2])/d[2]; return np.round((e+d*t)[:2],1)
G=lambda n,x,y,z:print(n,(x,y),'z',z,ground(p1,1024,592,f1(x,y),z))
G('ring garden centre',735,1395,5); G('beach corner shell',1005,1360,5); G('beach shell 2',810,1490,5); G('groyne root',1240,1215,4); G('groyne tip',1420,1345,3)
for z in(22,28,34): G('pool deck W edge',655,1240,z); G('pool deck S edge',920,1240,z)
for z in(5,12): G('podium foot',690,1290,z); G('podium foot S',900,1290,z)
G('palais A NW',365,1290,60); G('palais corner tall',670,1260,60)
