import sys,os; sys.path.insert(0,'.')
from regionkit import *
def run():
    t=T(); F=-92; at=frame([-211.5,-47.2],F); L=dict(roof='pal',steps=0,base=.6,**P); M=dict(L,roof='mat')
    # Namgan jeongsa: the two middle bays stand over the stream
    t.h('788718658',4,2,name='남간정사',turn=F,roof='pal',steps=0,base=.05,podium=False,stair=0,front='NDDN',back='WDDW',side='W',col=2.75,flat=False,**P)
    t.h('788718659',3,2,name='기국정',turn=-145,roof='pal',steps=0,base=.45,front='DOD',back='D',side='D',col=2.6,flat=False,**P)
    t.h('788718660',3,1,turn=-103,roof='mat',steps=0,base=.25,stair=0,front='WGW',back='WGW',side='W',col=2.5,flat=False,**P); t.h('788718661',1,1,turn=16,roof='mat',steps=0,base=.15,stair=0,front='G',back='G',side='W',col=2.3,flat=False,**P)
    t.h('788718664',3,2,name='남간사 옛 사당',paint='dan',turn=-87,roof='mat',steps=0,base=.6,front='DDD',flat=False); t.h('788718665',1,1,paint='dan',turn=-87,roof='mat',steps=0,base=.2,front='G',back='G',side='W',col=2.5,flat=False)
    # gates and halls by the approach
    t.new('uam-jeongmun',[-215,-90.6],10.4,4.4,-166,3,2,name='우암사적공원 정문',paint='dan',roof='mat',steps=0,front='OGO',back='OGO',side='W',base=.35,col=3.5,flat=False,stair=1)
    t.h('788718674',7,4,name='유물관',paint='dan',turn=-91,roof='pal',steps=0,front='NNNDNNN',back='N',side='N',base=.9,col=4.0,ridge='plaster'); t.h('788718676',5,2,name='장판각',paint='dan',turn=71,roof='mat',steps=0,front='VVGVV',back='V',side='W',base=.5,col=3.4); t.h('788718675',4,3,turn=-16,front='NDDN',back='N',side='N',**L)
    # the academy
    g=dict(roof='mat',steps=0,front='G',back='G',side='W',base=.3,stair=0,nx=1,ny=2)
    t.H[W+'788718688']=dict(name='명정문',w=2.9,d=4.2,at=[-54.1,-57.9],turn=180,**{**g,'col':4.5},flat=False,also=[dict(w=2.0,d=3.6,at=[-54.1,-57.9+s*2.62],turn=-90,**{**g,'front':'O','back':'G','col':3.0}) for s in(1,-1)])
    t.h('788718685',5,3,name='이직당',turn=180,roof='pal',steps=0,front='DDDDD',back='D',side='D',base=.5,col=3.9,flat=False,**P)
    t.h('788718686',4,2,name='인함각',turn=92,front='DDDD',back='N',side='N',flat=False,**L); t.h('788718687',4,2,name='명숙각',turn=-89,front='DDDD',back='N',side='N',flat=False,**L)
    t.h('788718683',4,2,name='심결재',turn=92,front='DOOD',back='N',side='W',flat=False,**M); t.h('788718684',4,2,name='견뢰재',turn=-88,front='DOOD',back='N',side='W',flat=False,**M)
    t.h('788718682',3,2,name='남간사 내삼문',paint='dan',turn=179,roof='mat',steps=0,front='GGG',back='O',side='W',base=.3,stair=0,col=3.2,flat=False); t.h('788718681',3,3,name='남간사',paint='dan',turn=180,roof='mat',steps=1,front='DDD',back='W',side='W',base=1.0,col=3.8,flat=False)
    t.h('788718692',4,3,name='전사청',turn=93,front='DDDD',back='N',side='N',**L); t.h('788718694',1,1,turn=183,roof='mat',steps=0,base=.2,stair=0,front='G',back='G',side='W',col=2.5,flat=False,**P)
    t.h('788718678',3,2,name='덕포루',paint='dan',turn=176,roof='pal',steps=0,front='R',back='R',side='R',floor=1.35,below='O',stone_col=1.15,col=4.6,base=.3,over=1.6,stair=1); t.h('788718677',4,2,turn=-104,front='NDDN',back='N',side='N',**L)
    a=frame([-24,-57.4],180)   # l runs south, f runs west
    st=lambda id,name,p,f,w,h,z,**k: dict(id=id,name=name,make='stairs',at=p,turn=f,args=dict(w=w,h=h,**k),z=z)
    D=dict(name='우암사적공원',origin=dict(lat=36.3481671989,lon=127.4589725875),precinct=['way/30758011'],style='minga',soil=False,face=-90,extra=t.X,
     level=[[-217,-60,13,-18.3],[-204,-68,9,-18.2],[-215,-92,12,-19.6],[-216,-26,9,-12.6],[-214,-38.4,3.4,-15.8],[-106,-32,17,-4.4],[-131,-107,14,-10.5],[-122,-92,10,-10.2],
            [-26,1,27,.1],[-13,34,13,2.4],[0,1,12,.5],[10,58,11,12.4],[-56,-58,8,-4.3],[-22,-94,13,-1.2],[-66,-57,7,-6.6]],
     decks=[dict(ring=[[-226,-50.9],[-214,-50.9],[-214,-47.9],[-209,-47.9],[-209,-50.9],[-197,-50.9],[-197,-41.6],[-226,-41.6]],z=-16.7,wall='field'),dict(ring=[[-227,-33.4],[-208.4,-33.4],[-208.4,-18.6],[-227,-18.6]],z=-12.6,wall='field'),
            dict(ring=[[-54.3,-83.2],[-33.6,-83.2],[-33.6,-33.6],[-54.3,-33.6]],z=-4.1,wall='field'),dict(ring=[[-33.6,-83.2],[-13.3,-83.2],[-13.3,-33.6],[-33.6,-33.6]],z=-2.4,wall='field'),
            dict(ring=[[-13.3,-82.8],[2.8,-82.8],[2.8,-33.2],[-13.3,-33.2]],z=-1.0,wall='field'),dict(ring=[[6.2,-82.6],[40.2,-81.6],[39.2,-31.8],[6.2,-33]],z=1.7,wall='field')],
     skip=['way/788718668','way/788718669'],walls=[dict(line=q,h=h) for q,h in(([[-224,-41.6],[-221.6,-43],[-219.8,-50.4],[-214.4,-50.4]],1.0),([[-208.6,-50.4],[-204,-50.6],[-197.4,-50.6]],1.0),([[-197.4,-50.6],[-192,-66]],1.8),([[-216.4,-85.2],[-217.4,-76.4]],2.),([[-213.6,-96],[-211.4,-104]],2.))],
     slab=[[[-212,-92],[-190,-79.5],[-166,-65.5],[-150,-62.5],[-150,-58.5],[-167,-61.5],[-192,-75.5],[-213,-88]],[[-150,-62],[-88,-60],[-61,-59.6],[-61,-56.2],[-88,-56.4],[-150,-58.6]],[[-52,-59],[-36,-59],[-36,-56],[-52,-56]]],
     yard=[[[-196,-50.6],[-200,-38],[-224,-38],[-224,-50]],[[-12,-81],[1.5,-81],[1.5,-34.6],[-12,-34.6]],[[9,-80],[38,-79],[38,-34],[9,-35]]],
     works=[dict(id='uam-floor',name='남간정사 대청 밑 물길',make='stream_floor',at=at(0,2.25),turn=F,args=dict(w=5.0,d=2.0,h=1.6),z=-16.65,clear=False),
      st('uam-st0','옛 사당 앞 계단',[-214.2,-35.1],-87,2.2,4.0,-12.6),st('uam-st1','명정문 앞 계단',[-57.2,-57.9],180,9.0,2.4,-4.2),st('uam-st2','이직당 앞 계단',[-33.6,-57.2],180,14.,1.7,-2.4),st('uam-st3','이직당 뒤 계단',[-13.3,-57.2],180,12.,1.4,-1.0),st('uam-st4','내삼문 앞 계단',[5.6,-56.7],180,7.6,2.7,1.7),
      dict(id='uam-hongsal',name='홍살문',make='red_gate',at=[-90,-58.2],turn=180,args=dict(w=4.8,h=6.4)),dict(id='uam-arch',name='연못 돌다리',make='bridge',at=[-14.5,24],turn=8,args=dict(l=7.,w=2.6,deep=1.4,arches=1,camber=.3,lanes=False)),
      dict(id='uam-lan1',name='석등',make='lantern',at=[-41,-51],turn=180,args=dict(h=2.6,base=1.2))],
     trees=[[-226,-63,'broadleaved',.9],[-200,-56,'broadleaved',1.0],[-196,-44,'broadleaved',1.2],[-231,-40,'broadleaved',1.3],[-62,-44,'needleleaved',.7],[-62,-73,'needleleaved',.7]],halls=t.H)
    save('우암사적공원','uam',D); site('tour-945477',main='way/788718658',view=[-219,-88,-6,-209,-44,-14.6],bamboo=[[[43,-84],[58,-84],[60,-32],[42,-32]]],clear=[[-94,-72,13],[-70,-79,12],[-214,-70,11],[-64,-58,15],[-84,-58,10],[-104,-56,14],[-214,-44,8],[20,-58,12]])
run()
