from m1 import *
print('=====')
L=[(1880,1440),(1800,1290),(1710,1170),(1700,1080),(1700,980),(1640,880),(1560,790),(1450,745),(1330,735),(1220,735)]
d=[0]
for a,b in zip(L,L[1:]): d.append(d[-1]+np.hypot(b[0]-a[0],b[1]-a[1]))
for k in range(3):
    Q=[atz('t1',h1(*q),-.3+7.*s/d[-1]) for q,s in zip(L,d)]; d=[0]
    for a,b in zip(Q,Q[1:]): d.append(d[-1]+np.hypot(*(b-a)[:2]))
print('stair',[r(q) for q in Q],'len',round(d[-1],1))
for l,uv in dict(outerwallbottom=(1900,1480),inner=(1770,1480),top=(1180,690),topin=(1215,800),loop=(1610,1290)).items(): print(l,r(atz('t1',h1(*uv),0.)),r(atz('t1',h1(*uv),7.)))
for l,uv in dict(sA=(545,670),sB=(345,690),sC=(352,760),pier=(540,650)).items():
    q=((1075+uv[0])*4/3,(769+uv[1])*4/3); print('d1',l,[r(atz('d1',q,z)) for z in(5.,7.,8.)])
i3=lambda u,v:((100+u/.9),(2050+v/.9))
def P(l,pic,f,uv,q,n): print(f'  {l:16s}',r(plane(pic,f(*uv),q,n)))
print('upper keep S face')
for v in(3.,4.):
    print(v)
    for l,uv in dict(W=(805,1400),E=(1310,1400),Wup=(805,1230),Eup=(1270,1230),gab=(1040,845),gabL=(990,930),gabR=(1100,905),band=(1040,1110),band2=(1100,1220),win=(1034,1035),trellis=(1235,1180),roofTop=(1000,612),chimB=(1150,975),chimL=(1100,900),chimR=(1205,900),chimT=(1143,370),chimbandL=(1065,520),chimbandR=(1225,520)).items(): P(l,'d1',h2,uv,(0,v),(0,1))
print('W side oriel'); 
for l,uv in dict(eaveS=(905,970),eaveW=(545,990),eaveW2=(640,1045),low=(690,925),timb=(740,1180),archt=(745,1260)).items(): P(l,'d1',h2,uv,(-3.2,0),(-1,0))
print('N roof')
for l,uv in dict(ridge=(775,235),dormT=(765,290),dormL=(730,345),dormR=(790,345),eL=(615,428),eR=(812,425),e2L=(790,497),e2R=(1030,500)).items(): P(l,'n7',i1,uv,(0,-2.8),(0,1))
