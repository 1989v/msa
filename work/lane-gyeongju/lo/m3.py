from m1 import *
print('=====')
print('cams', {k:r(loc(CAM[k][:3])) for k in CAM})
def P(l,pic,f,uv,q,n): print(f'  {l:16s}',r(plane(pic,f(*uv),q,n)))
print('N gate wall v=-12.2')
for l,uv in dict(topE=(400,1215),topW=(1163,1215),crenfoot=(700,1285),corbelL=(440,1375),corbelR=(1135,1365),wallE=(430,1500),wallW=(1143,1500),corniceE=(415,1695),corniceW=(1155,1690),pierE=(428,1850),pierW=(1143,1850),
  archApex=(783,1395),archOutApex=(783,1375),archSpringE=(600,1700),archSpringW=(968,1690),archInE=(630,1690),archInW=(943,1690),doorApex=(783,1740),doorE=(645,1900),doorW=(932,1900),doorTrimE=(620,1900),doorTrimW=(950,1900),bannerTL=(455,1397),bannerBR=(560,1640),banner2L=(1003,1390),slit=(783,1520),portc=(783,1870),crestTop=(783,1205),crestBot=(783,1345),base=(540,2160),doorbase=(700,2180),patchL=(565,1400),patchR=(700,1400),colE=(590,1900)).items(): P(l,'n7',i1,uv,(0,-12.2),(0,1))
print('W wing wall'); 
for v in(-7.,-6.): 
    print(v)
    for l,uv in dict(top=(1478,1560),crenfoot=(1450,1660),E=(1255,1600),arch=(1348,1775),archL=(1270,1910),archR=(1430,1910),base=(1400,2000)).items(): P(l,'n7',i1,uv,(0,v),(0,1))
print('E bay under the griffin tower (v=-6.8)')
for l,uv in dict(E=(228,1700),arch=(262,1405),balcT=(250,1540),balcB=(250,1615),slit=(262,1760),arch2=(135,1910)).items(): P(l,'n7',i1,uv,(0,-6.8),(0,1))
print('keep N')
for v in(-3.,-2.):
    print(v)
    for l,uv in dict(crenE=(480,800),crenF1=(600,770),crenE2=(655,750),crenW=(1000,770),crenfoot=(620,850),band=(620,912),eE=(498,1100),eF=(585,1100),wF=(925,1000),wW=(968,1100),nicheTop=(780,985),nicheL=(690,1100),nicheR=(870,1100),winT=(780,1115),winL=(703,1160),winR=(852,1160),base=(780,1200),
      upE=(530,700),upF=(665,700),upF2=(890,700),upW=(995,700),upTopE=(512,580),upArchT=(776,680),upArchL=(720,770),upArchR=(832,770),timberB=(776,628),timberT=(776,435),eaveL=(615,425),eaveR=(1030,505)).items(): P(l,'n7',i1,uv,(0,v),(0,1))
