from m15 import *
W=lambda u,v:np.array((2120+u/4,1990+v/4)); pl=lambda u,v,z:lv('t1',W(u,v),z)[:2]
zt=lambda u:np.interp(u,[200,1950],[7.6,12.7])
Fa=np.array([pl(u,v,zt(u)) for u,v in((240,508),(600,545),(1000,570),(1400,620),(1700,680),(1990,755))]); Ne=np.array([pl(u,v,zt(u)) for u,v in((160,812),(600,855),(1000,880),(1300,925),(1600,988),(1860,1055))])
from shapely.geometry import LineString
a,b=LineString(Fa),LineString(Ne); print(Fa.round(1).tolist()); print(Ne.round(1).tolist())
for t in np.linspace(0,1,7): p=np.array(a.interpolate(t,True).coords[0]); q=np.array(b.interpolate(b.project(__import__('shapely').geometry.Point(p))).coords[0]); print(round(t,2),((p+q)/2).round(1),'w',round(float(np.hypot(*(p-q))),1))
print('mouth',M0,(M0-e*5).round(1),(M0+e*5).round(1))
# height from two views: the near parapet's foot of the walk beside the tower pair, seen in d3
