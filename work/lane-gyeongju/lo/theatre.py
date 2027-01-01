import os; os.environ['CAMS']='~/.cache/msa-diorama/lane-gyeongju/lo/cams2.json'
from m7 import *
t=lambda u,v,z: lv('t1',T(u,v),z)[:2].round(1).tolist()
print('stage 43.6',[t(*p,43.6) for p in((308,272),(233,425),(683,565),(750,410),(628,290))])
a,b=np.array(t(308,272,43.6)),np.array(t(233,425,43.6)); print('front line',a,b)
f=lambda u,v: up('d3',R(u,v),a,b).tolist()
print('front: top',f(1260,88),'left block top',f(1000,128),f(1000,160),'base',f(1000,520)); 
print('arch top',f(1265,138),'arch spring',f(1130,215),f(1405,215),'panel',f(1203,240),f(1330,240),'pil',f(1145,235),f(1195,235),f(1340,235),f(1390,235),'left end',f(880,130))
print('left block win',f(1038,200),f(1038,245),f(1038,272),f(1038,308),f(1038,338),f(1038,372),f(1027,300),f(1050,300),'cornice',f(1000,250),f(1000,372))
zt=f(1000,128)[2]; print('N block',zt,[t(*p,zt) for p in((390,172),(330,270),(765,290),(770,300))])
print('aud 35.6',[t(*p,35.6) for p in((172,815),(310,505),(440,930),(585,600),(655,635),(560,690),(665,660),(480,940))])
print('low 27.5',[t(*p,27.5) for p in((118,885),(475,1000),(470,985),(530,960),(580,900),(660,800),(665,690),(150,865))])
c5,c6=np.array(t(172,815,35.6)),np.array(t(118,885,27.5)); b2=c5+(a-b)/np.hypot(*(a-b))*30; g=lambda u,v: up('d3',R(u,v),c5,b2).tolist()
print('aud front',g(1912,195),g(1420,200),g(1600,120),g(1665,140),g(1700,270),'bal',g(1700,310)); b3=c6+(a-b)/np.hypot(*(a-b))*30; h=lambda u,v: up('d3',R(u,v),c6,b3).tolist()
print('low front',h(1978,312),h(1700,330),h(1720,372),h(1720,455),h(1700,372),h(1745,372),h(1438,375),h(1533,375),h(1632,375),h(1817,370),h(1932,378),h(1700,480),h(1750,600))
print('white',[ (z,t(390,1165,z),t(740,1150,z),t(820,985,z)) for z in(25,30,35)])
