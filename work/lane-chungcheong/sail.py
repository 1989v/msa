import io,os,contextlib; S=os.environ['S']
with contextlib.redirect_stdout(io.StringIO()): exec(open(S+'/hbcam2.py').read())
from scipy.optimize import least_squares as LS
W=lambda X:np.asarray(X,float)-[76.7,4.2,0]; px=lambda X:(proj('a1',c['a1'],W(X))-[780,300])*3.4
print(c['a1'][:6],CC)
for n,X,o in(('N wall foot',(130.4,41.4,1.25),(400,770)),('S wall foot',(136.8,15.6,1.25),(855,780)),('S wall top',(136.8,15.6,15.85),(760,460)),('roof tip',(119.5,52,27.6),(40,372)),('sail tip',(127,3.7,29.2),(605,70)),('rib1 end',(130.8,1.4,6.75),(945,665)),('rib2 end',(143.4,1.4,6.75),(1130,655)),('wave NW',(126.5,3,11.6),(1025,310))): print(n,px(X).round(),o)
sat=lambda sx,sy:(110+(sx-86)/8.35,60-(sy-126)/8.37)
def on(photo,curve):
    """사진 화소와 위성 곡선 둘 다에 맞는 점"""
    P=np.array([sat(*q) for q in curve]); t=np.linspace(0,1,len(P)); g=lambda v:np.array([np.interp(v,t,P[:,i]) for i in(0,1)])
    f=lambda v:(px((*(g(v[0])+[.316*(v[1]),-.356*(v[1])]),v[1]+1.25))-photo)/10
    r=min((LS(f,[a,z],bounds=([0,0],[1,40])) for a in(.1,.5,.9) for z in(5,15,25)),key=lambda r:r.cost); p=g(r.x[0])+[.316*r.x[1],-.356*r.x[1]]; return [round(float(v),1) for v in(*p,r.x[1],r.cost)]
r1=[(160,513),(175,535),(215,570),(245,600)]; r2=[(160,513),(200,520),(260,550),(310,580),(350,600)]; cr=[(160,513),(250,505),(330,508),(420,515)]
for n,C_,L in(('rib1',r1,((700,180),(780,320),(805,420),(850,560),(945,665))),('rib2',r2,((780,205),(880,335),(940,460),(1010,570),(1130,655))),('crest',cr,((850,90),(1010,135),(1140,200)))):
    for q in L: print(n,q,on(q,C_))
print('--- wave')
for x,y in((131.5,-1),(131.5,-3),(131,-1.5),(133,-1)):
    for z in(9,10,11,12,13,14): print((x,y,z),px((x,y,z+1.25)).round(),end=' ')
    print()
# 물결 지붕 서쪽 처마: 사진 화소마다 위성의 처마선과 맞는 높이
wv=[(235,603),(222,680),(222,760),(232,860),(245,1000)]
for q in((1025,310),(1080,250),(1150,190),(1250,90),(1340,0)): print('eave',q,on(q,wv))
# 돌벽
for q,o in(((1290,560),'S wall'),((1420,770),'S wall foot')): print(o,[on(q,[(260,600),(258,1005)])])
