from m1 import *
print('=====')
def TT(l,**k):
    x=tri(**k); print(f'  {l:20s}',r(x),' '.join(f'{p}:{r(px(p,x)-np.array(q))}' for p,q in k.items()))
TT('keep cren NW',d1=h2(500,1350),t1=h1(945,765))
TT('keep cren SE',d1=h2(1380,1385),t1=h1(430,985))
TT('keep terrace wall N mid',n7=i1(780,1200),t1=h1(890,1240))
TT('N block NW',n7=i1(1163,1215),t1=h1(1440,1055))
TT('N block NE',n7=i1(400,1215),t1=h1(1255,1440))
TT('hip ridge E',d1=h3(1095,210),t1=h1(440,1095))
TT('hip eave SE',d1=h3(1345,620),t1=h1(590,1295))
TT('hip eave low',d1=h3(1345,620),t1=h1(430,1420))
TT('look rim W',n7=i1(1235,800),t1=h1(1200,790))
for z in(11.,11.5,12.): print('terrace',z,'keep foot',r(atz('t1',h1(890,1240),z)),'keep E foot',r(atz('t1',h1(750,1290),z)),'look foot',r(atz('t1',h1(1150,1120),z)),'N inside',r(atz('t1',h1(1215,1420),z)))
