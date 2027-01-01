import sys,os; sys.path.insert(0,os.environ['T']) if 'T' in os.environ else sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/tools')); sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju'))
from regionkit import *; from lanewalls import lanewalls
O=dict(lat=35.8293,lon=129.2181); P=dict(paint='plain',wood='old',foot='fieldstone'); R_=dict(paint='red')
t=T(); F=-73
t.h('1157435575',5,3,name='명륜당',turn=F,roof='mat',steps=1,orn=0,front='WDDDW',back='WDDDW',side='W',base=1.0,col=3.6,over=1.7,**P)
t.h('1157435580',3,3,name='대성전',turn=F,roof='mat',steps=2,orn=0,front='DDD',back='W',side='W',base=1.3,col=4.0,over=2.2,**R_)
t.h('1157435578',12,2,name='서무',turn=17,roof='mat',steps=0,front='O'*12,back='W'*12,side='W',core='D',base=.7,col=2.9,over=1.2,**R_)
t.h('1157435579',12,2,name='동무',turn=-163,roof='mat',steps=0,front='O'*12,back='W'*12,side='W',core='D',base=.7,col=2.9,over=1.2,**R_)
t.h('1157435576',5,2,name='서재',turn=-163,roof='mat',steps=0,base=.7,col=2.8,**P); t.h('1157435577',5,2,name='동재',turn=17,roof='mat',steps=0,base=.7,col=2.8,**P)
t.h('1157435620',3,2,name='신삼문',turn=F,roof='mat',steps=0,front='GGG',back='GGG',side='W',base=.5,col=3.0,**R_)
t.h('1157435616',3,2,name='외삼문',turn=F,roof='mat',steps=0,front='GGG',back='GGG',side='W',base=.4,col=2.9,**R_)
t.h('1157435614',1,2,name='상용문',turn=17,roof='mat',steps=0,front='G',back='G',side='W',base=.3,col=2.6,**P)
save('경주향교','gyeongju-hyanggyo',dict(name='경주향교',origin=O,zones=[[[-148.5,274.5],[-60.5,298],[-37,186.5],[-62.5,176.5],[-90,163.5],[-114.5,156],[-134,218]]],style='minga',soil=True,face=F,
  slab=[[[-92.8,183.6],[-90.7,184.3],[-97.8,207.6],[-99.9,207.]]],works=[dict(id='ghg-st1',name='대성전 앞 석등',make='lantern',at=[-97.2,203.],turn=F,args=dict(h=2.4,base=1.1))],
  trees=[[-126,199,'broadleaved',.9],[-108,170,'broadleaved',1.2],[-141,262,'needleleaved',1.1],[-120,275,'broadleaved',1.2],[-88,280,'broadleaved',1.1],[-52,204,'broadleaved',1.0],[-78,229,'broadleaved',.8]],halls=t.H))
v=T(); Z=[[-272,22],[-262,150],[-236,186],[-226,214],[-150,226],[-134,219],[-114.5,156],[-90,163.5],[-62.5,176.5],[-34,190],[-20,186],[-22,64],[-52,62],[-60,44],[-150,40]]
v.h('1483493690',7,2,name='최부자댁 안채',turn=-70,roof='pal',steps=0,base=.7,**P); v.H.pop('way/1483493690')
v.H['way/1483493690']=dict(name='최부자댁 안채',base=.7,bare=True,**P); v.H['way/1483493691']=dict(name='최부자댁 대문채',bays=[7,2],turn=-70,roof='mat',steps=0,front='WWWGWWW',back='WDWGWDW',side='W',base=.35,col=2.5,bare=True,**P)
v.H['way/1483493693']=dict(name='최부자댁 사랑채',bays=[3,2],turn=-70,roof='pal',steps=0,front='OOD',back='W',side='W',core='D',base=.9,col=2.6,bare=True,**P)
WK=[dict(id='gyc-steps',name='징검다리',make='stepstones',at=[0,0],turn=-90,z=-5.2,clear=False,args=dict(path=[[-153.5,33],[-154,20],[-154.8,-22],[-155,-31]])),dict(id='wj-bank',name='월정교 남쪽 물가 석축',make='bankside',at=[0,0],turn=-90,z=-5.6,clear=False,args=dict(path=[[-16,-30.5],[-40,-33.5],[-62,-29.5]],n=8,rise=.6))]
W_=lanewalls('tour-2603509',Z,skip=('way/1338997225','way/1424758179','way/1483493733'),extra_block=[[(-62,30),(30,30),(30,66),(-62,64)]])
save('교촌마을','gyochon',dict(name='교촌마을',origin=O,zones=[Z,[[-460,60],[-462,170],[-420,235],[-378,230],[-262,150],[-272,22],[-380,-6],[-374,24]]],style='minga',soil=True,face=-73,works=WK,homes=True,tie=26,village=dict(max=460,share=1,thatch=0),halls=v.H))
print(len(W_),sum(LineString_(w) for w in W_) if 0 else '')
