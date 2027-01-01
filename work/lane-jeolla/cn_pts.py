import sys,os,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
S=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla'); p=np.load(S+'/cn_cam.npy'); f=p[0]; V=['h1','h2','h3']; K=1.6
def c(o,s): return lambda u,v:np.array([o[0]+u/s,o[1]+v/s])
c1=c((380,320),1.8); c2=c((1180,140),2.2); c3=c((760,240),1.6); c4=c((0,300),2.2); c5=c((0,280),1.9); c6=c((980,380),2.0); full=c((0,0),1.)
C={v:p[1+6*i:7+6*i] for i,v in enumerate(V)}; M=lambda X:np.array([K*X[0]-24.29,K*X[1]-12.0,K*(X[2]-.85)])
def ray(v,uv): k=C[v]; R=Ro.from_euler('zxy',k[3:]).as_matrix(); d=R@np.array([(uv[0]-960)/f,1,(540-uv[1])/f]); return M(k[:3]),d/np.linalg.norm(d)
def tri(**o):
    A=np.zeros((3,3)); b=np.zeros(3); L=[ray(v,u) for v,u in o.items()]
    for q,d in L: m=np.eye(3)-np.outer(d,d); A+=m; b+=m@q
    X=np.linalg.solve(A,b); return X.round(2),[round(float(np.linalg.norm(np.cross(X-q,d))),2) for q,d in L]
def on(v,uv,ax,val): q,d=ray(v,uv); t=(val-q[ax])/d[ax]; return (q+d*t).round(2)
if __name__=='__main__':
    print({v:M(C[v][:3]).round(2) for v in V})
    for n,o in dict(planterTL=dict(h1=c1(88,785),h3=c5(568,1085)),planterTR=dict(h1=c1(610,787),h3=c5(1388,1075)),plinthL=dict(h1=c1(85,850),h3=c5(568,1170)),step1L=dict(h1=c1(405,862),h3=c5(1248,1188)),step4L=dict(h1=c1(485,818),h3=c5(1385,1108)),step1R=dict(h1=c1(935,868),h3=c5(1900,1155)),
        deckOut=dict(h1=c1(1797,512),h2=c4(1265,745)),deckIn=dict(h1=c1(1665,522),h2=c4(1100,745)),deckRailOut=dict(h1=c1(1787,390),h2=c4(1258,592)),railFoot=dict(h1=c1(690,790),h3=c5(1650,1075)),stringLow=dict(h1=c1(818,790),h3=c5(1800,1055)),
        lintL=dict(h1=c1(190,593),h3=None),lamp1=dict(h1=c1(603,620),h3=c5(1347,860)),lamp2=dict(h1=c1(876,620),h3=c5(1674,865)),finial=dict(h1=c1(1010,22),h2=c4(185,0),h3=c5(1177,145)),
        jet=dict(h1=c2(940,955),h2=c3(40,620),h3=c6(1025,610)),coneTop=dict(h1=c2(955,1300),h2=c3(38,840),h3=c6(1045,840)),linkEaveL=dict(h1=c2(445,695),h2=c4(1300,420)),linkGlassL=dict(h1=c2(485,775),h2=c4(1335,505)),linkGlassR=dict(h1=c2(880,870),h2=c4(1693,512)),
        skirtTopL=dict(h1=c2(440,945),h2=c4(1265,668)),skirtEaveL=dict(h1=c2(440,1068),h2=c4(1262,790)),lowGlassL=dict(h1=c2(530,1130),h2=c4(1352,855)),plantR_L=dict(h2=c3(630,890),h3=None),chimT=dict(h1=c1(205,103),h3=None)).items():
        o={k:v for k,v in o.items() if v is not None}
        if len(o)>1: print(n,*tri(**o))
    print('col W',on('h1',c1(28,815),1,-11.6),on('h3',c5(232,1155),1,-11.6),'eave W',on('h1',c1(55,240),1,-13.4),'chimney',on('h1',c1(205,103),1,-6),on('h3',c5(480,0),1,-6))
    print('lintel L',on('h1',c1(190,612),1,-12),on('h1',c1(636,612),1,-12),on('h1',c1(858,608),1,-12),on('h1',c1(190,593),1,-12),'win',on('h1',c1(212,620),1,-12),on('h1',c1(566,617),1,-12),on('h1',c1(212,712),1,-12),'left wall edge',on('h1',c1(130,560),1,-12))
    print('lawn under cams?',{v:M(C[v][:3])[2]-1.6 for v in V}); print('planter right h2',[on('h2',c3(*q),1,-14.) for q in((630,850),(862,848),(862,905),(865,890),(1278,835),(1475,820),(1743,812))])
    print('lower wall',[on('h2',c3(*q),1,-10.35) for q in((325,712),(385,712),(422,712),(680,712),(714,712),(768,712),(832,850),(325,860))]); print('arcade wall',[on('h2',c3(*q),1,-7.0) for q in((838,722),(908,722),(908,812),(975,718),(1110,718),(1110,808),(1172,716),(1295,716),(1295,800),(1357,712),(1473,712),(1530,710),(1625,710))])
    print('basin rim z',[on(v,q,1,y) for v,q,y in(('h1',c2(280,1362),-18),('h1',c2(940,1366),-21.5),('h2',c4(1080,1083),-18),('h2',c3(500,862),-18),('h3',c6(1555,862),-18),('h3',c6(980,880),-18))])
    print('west side of 2nd right block',on('h2',c3(1190,383),1,-11.7),on('h2',c3(1455,430),1,-8),on('h3',c6(1515,487),1,-8))
    print('---'); sl=lambda v,uv,a,b: None
    print('skirt top R',on('h2',c3(640,636),1,-10.3),on('h2',c3(200,632),1,-10.3),'eave',on('h2',c3(640,672),1,-12.05),on('h2',c3(640,660),1,-12.05),on('h3',c6(1838,716),1,-12.05),on('h3',c6(1200,692),1,-12.05))
    for y in(-9.,-8.,-7.,-6.): print('link y',y,'skirt top',on('h1',c2(680,940),1,y)[2],'rail',on('h1',c2(680,862),1,y)[2],'glass',on('h1',c2(485,775),1,y),on('h1',c2(880,760),1,y),'eave',on('h1',c2(445,695),1,y),on('h1',c2(900,665),1,y),'door',on('h1',c2(290,790),1,y),on('h1',c2(440,790),1,y))
    print('B apex',on('h2',c3(480,285),1,-4.15),on('h2',c3(480,285),1,-3),'C win',[on('h2',c3(*q),1,-7.55) for q in((1027,470),(1085,470),(1085,553),(1150,473),(1272,476),(1272,557),(1313,460),(1333,567))],'C eave',on('h2',c3(1452,436),1,-9.1),on('h2',c3(1085,424),1,-9.1),'C top',on('h2',c3(1180,392),1,-3),'terrace',on('h2',c3(1490,575),1,-7.7),on('h2',c3(1490,583),1,-7.7))
    print('lintel R',on('h2',full(154,664),1,-12),'spouts',on('h1',c1(588,500),1,-12)[0],on('h1',c1(908,500),1,-12)[0],'chamfer',[on('h2',c4(1048,450),1,y) for y in(-11.5,-11,-10.5,-10)])
    print('low glass',[on('h1',c2(*q),1,y) for y in(-10.35,-6) for q in((300,1175),(480,1175),(530,1135),(885,1125),(530,1355))])
    print('platform y-14.3',[on('h1',c2(*q),1,-14.3) for q in((262,1000),(437,995),(437,1025),(262,890),(425,872),(295,1355),(430,1355))],'stair low',[on('h1',c1(*q),1,-14.2) for q in((818,790),(935,712),(1500,560),(1665,522),(750,850),(818,850))])
    print('chim',[on('h1',c1(*q),1,-8.9) for q in((165,105),(250,105),(165,140),(250,140),(162,178))])
    print('person h2',on('h2',full(1885,735),1,-18),on('h2',full(1885,830),1,-18)); print('fence',on('h2',full(1715,1000),2,-.45),on('h2',full(1890,790),2,-.45),on('h3',full(290,1050),2,-.45),on('h3',full(1750,1053),2,-.45),on('h3',full(748,1057),2,-.45))
    print('hedge',[on('h1',full(x,y),2,-.45) for x,y in((1050,815),(1230,820),(1345,848),(1700,862),(1900,862))],[on('h2',full(x,y),2,-.45) for x,y in((400,862),(700,880),(1100,850),(1150,820))],'trees',on('h1',full(1140,812),2,-.45),on('h1',full(268,775),2,-.45),on('h2',full(295,858),2,-.45),on('h3',full(1348,868),2,-.45),on('h3',full(235,890),2,-.45))
