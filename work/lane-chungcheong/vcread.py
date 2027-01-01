from vcfit import *; p=np.load(S+'/vc_h.npy'); c=p[:7]; WHh=(720,540); px=lambda X,Y:(140+X/4,380+Y/4)
def over(q,xy):
    """height where the line of sight passes over a place on the plan"""
    o,d=rayc(c,*q,WHh); v=d[:2]; k=((np.array(xy)-o[:2])@v)/(v@v); return np.round([*(o+d*k),np.hypot(*((o+d*k)[:2]-xy))],1).tolist()
def atz(q,z): o,d=rayc(c,*q,WHh); return np.round((o+d*((z-o[2])/d[2]))[:2],1).tolist()
tip=(61.5,-48.3); print('tip top',over(px(1575,385),tip),'bottom',over(px(1580,555),tip),'terrace NE',[ (z,atz(px(1690,262),z)) for z in(5,6,7)],'N tip',[(z,atz(px(1590,240),z)) for z in(5,6,7,8,9)])
print('band top',[[(z,atz(px(*q),z)) for z in(5,6,7)] for q in((490,215),(700,272),(1000,340))]); print('band bottom',[[(z,atz(px(*q),z)) for z in(3,4,5)] for q in((490,258),(800,342),(1270,420))]); print('rail foot',[atz(px(*q),.2) for q in((470,355),(700,410),(1000,485),(1260,525))],'glass',[atz(px(*q),.4) for q in((600,345),(1100,460),(1300,490))])
print('pent',[[(z,atz(px(*q),z)) for z in(10,11,12)] for q in((690,110),(905,118))],'top',[over(px(x,45),(9.,-60)) for x in(690,905)])
print('steps',[[(z,atz(px(*q),z)) for z in(6,8,10)] for q in((1090,145),(1180,128),(1420,310),(1525,290),(1005,135))])
