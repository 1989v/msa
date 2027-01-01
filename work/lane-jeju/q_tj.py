import sys,os; sys.path.insert(0,os.getcwd()); sys.path.append(os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); import land; from hz_tj import *
print('ledge rim'); 
for c,r in((0,850),(50,862),(100,875),(200,905),(300,920),(400,935),(480,950)): print(c,r,[onz('B4',c,r,z).round().astype(int).tolist() for z in(20,22,24,26)])
print('cliff top, by distance behind the rim')
top={0:655,50:650,100:645,150:640,200:655,250:672,330:715,380:730,450:740,520:775,560:785,640:778,700:780,760:795,800:810,850:820,900:850,930:830,960:815,1000:860}
for c,r in top.items():
    o,d=ray('B4',c,r); h=np.hypot(*d[:2]); print(c,r,[(o+d*t/h).round().astype(int).tolist() for t in(130,145,160,175,190,205)])
print('sky'); 
GR=land.Relief(35.052008,129.089134,450,hill=True)
for c,r in((0,220),(200,335),(400,425),(600,515),(800,605),(960,705)):
    o,d=ray('B4',c,r); h=np.hypot(*d[:2]); t=np.arange(150,600,10); p=o+d*(t/h)[:,None]; g=GR.at(*p[:,:2].T)+GR.z0; e=(g-o[2])/t; k=e.argmax(); print(c,r,'photo',round(d[2]/h,3),'land',round(e[k],3),'at',t[k],p[k,:2].round(),round(g[k]))
for u,v in((330,1230),(1100,1200),(1260,1190)): print('e',u,v,[onz('e',u,v,z) for z in(19.5,)])
print('wall corner e',[onl('e',u,v,(284,24),(284,40)) for u,v in((1018,725),(1058,905))]); print('high rock left e',[(u,v,ony('e',u,v,y)) for u,v in((60,400),(200,430),(330,700),(20,330)) for y in(-5,5,12)])
