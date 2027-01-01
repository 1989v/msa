import sys,os,json,math; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/tools')); sys.path.insert(0,'.')
from regionkit import *
import land; site_='tour-126833'; d=json.load(open(f'../../public/dioramas/tours/{site_}.json')); O=d['origin']; t=T()
cen={b['osm']:np.mean(land.ring(b['ring']),0) for b in d['buildings']}; near=lambda x,y:min(cen,key=lambda k:np.hypot(*(cen[k]-[x,y])))[4:]
river=json.load(open(os.path.expanduser(f'~/.cache/msa-diorama/osmx/{site_}.json')))['lines']; river=[[round(v,1) for v in p] for l in river if l['osm']=='way/458958229' for p in l['line']]
i=next(i for i,p in enumerate(river) if p[0]<97)
YARD=3.0; W0=-14.2
P=dict(roof='pal',steps=1,ridge='tile')
t.new('12683301',[144,-29.2],22.4,14.0,-75.4,5,4,name='촉석루',roof='pal',steps=1,between=True,orn=3,ridge='plaster',front='O',back='O',side='O',below='P',floor=2.0,stone_col=2.0,col=6.0,base=.3,over=3.0,stair=0,flat=False)
t.new('12683302',[113.6,-27.4],6.6,4.6,14.6,3,2,name='의기사',roof='mat',steps=0,front='O',core='D',back='W',side='W',col=3.0,base=.6,over=1.5,flat=False)
t.new('12683303',[102.6,-27.9],2.6,2.6,14.6,1,1,name='쌍충사적비',roof='mat',steps=0,front='O',back='O',side='O',col=2.6,base=.4,over=1.1,paint='red',flat=False)
t.new('12683304',[-192,49.6],8.4,5.2,-85,3,2,name='북장대',gap=[0,2.7],roof='pal',steps=1,front='O',back='O',side='O',below='P',floor=1.5,stone_col=1.5,col=4.1,base=.2,over=2.0,flat=False)
t.new('12683306',[152.5,62.2],2.8,2.6,-75,1,1,name='김시민장군전공비',roof='mat',steps=0,front='O',back='O',side='O',col=2.7,base=.5,over=1.1,paint='red'); t.new('12683307',[160.9,64.4],2.8,2.6,-75,1,1,name='진주촉석정충단비',roof='mat',steps=0,front='O',back='O',side='O',col=2.7,base=.5,over=1.1,paint='red')
t.new('12683308',[171.2,-42.4],2.5,2.0,-75,1,1,name='의암사적비',roof='mat',steps=0,front='R',back='O',side='R',col=2.1,base=.5,over=.95,paint='red',stair=0,flat=False)
def h(x,y,**v): k=near(x,y); t.H[W+k]=v; return k
def b(x,y,nx,ny,turn,**v): return h(x,y,bays=[nx,ny],turn=turn,**{**dict(roof='mat',front='D'*nx,back='W',side='W',steps=0),**v})
h(-89.5,-13.9,w=8.8,d=6.4,nx=3,ny=2,name='영남포정사',turn=4,roof='pal',steps=1,front='O',back='O',side='O',below='P',floor=3.1,stone_col=.7,col=6.0,base=.15,over=2.1,stair=0)
h(-431.3,-288.8,w=6.9,d=4.6,nx=3,ny=2,name='서장대',turn=76,roof='pal',steps=0,front='O',back='O',side='O',col=3.2,base=.45,over=1.7)
h(-10.1,60.8,w=13.0,d=5.8,nx=3,ny=2,name='공북문',roof='pal',steps=2,orn=3,col=3.0,base=.3,over=2.3,upper=dict(w=11.0,d=3.8,nx=3,ny=2,roof='pal',steps=2,col=1.7,over=2.2,front='N',back='N',side='N',orn=3),front='R',back='R',side='R',podium=False,gate=dict(w=18.2,d=9.4,h=5.4,arches=[[0,4.0,4.5]]),turn=90)
h(232.9,4.6,w=11.4,d=5.6,nx=3,ny=2,name='촉석문',roof='pal',steps=1,orn=3,col=3.1,base=.3,over=2.1,front='R',back='R',side='R',podium=False,gate=dict(w=18.4,d=9.2,h=4.8,arches=[[0,3.4,3.9]]),turn=21)
h(199.9,29.8,w=5.0,d=5.0,nx=1,ny=1,name='호국종각',turn=14,roof='pal',steps=1,front='O',back='O',side='O',col=3.6,base=.7,over=1.9)
b(169.5,-25,3,1,13,front='GGG',back='O',col=2.9,base=.3)
b(-271.4,21.2,3,2,-86,name='경덕사',front='DDD',base=.8); b(-237.9,23.7,3,2,-86,name='숭은사',front='DDD',base=.8); b(-255.4,21,5,2,-86,name='정교당',roof='pal',front='DOOOD',base=.9,core='D'); b(-237.3,10.7,4,2,-176,roof='pal',front='DOOD'); b(-253.8,4.5,3,1,-86,name='창제문',front='GGG',back='O',base=.3)
b(-269.8,10.6,3,1,-86,front='GGG',back='O',base=.2); b(-237.6,17.4,3,1,-86,front='GGG',back='O',base=.2)
b(-166.3,27,3,2,-89,name='경절사',front='DDD',base=.9,steps=0); b(-166.9,12.6,3,1,-89,front='GGG',back='O',base=.3); b(-166.2,-4.9,3,1,-89,front='GGG',back='O',base=.3); b(-177.8,3.2,5,2,1,roof='pal',front='DOOOD',core='D',base=.7); b(-154,3.6,5,2,-179,roof='pal',front='DOOOD',core='D',base=.7); b(-152.8,19.9,3,1,180)
b(-375.3,-241.9,3,3,177,name='창렬사',front='OOO',core='D',base=1.0,col=3.6,steps=1); b(-395.1,-226.8,3,2,-97,roof='pal',front='DDD',base=.8,steps=0,col=3.2); b(-399.2,-249.6,3,2,84,roof='pal',front='DDD',base=.8,steps=0,col=3.2); b(-413.8,-232.9,1,1,-8,front='O',back='O',side='O',paint='red'); b(-412.2,-254.3,3,1,174,front='GGG',back='O',base=.3)
b(-397.7,-166.7,3,3,1,name='호국사 대웅전',roof='pal',steps=2,front='DDD',base=1.1,col=3.4); b(-403.2,-181.7,1,1,15,front='O',back='O',side='O')
b(-125,51.7,3,1,-42,front='DDD'); b(-399.9,-36.2,1,1,-15,roof='pal',front='O',back='O',side='O')
mus='way/458947906'; ann='way/838840599'; ring={b_['osm']:land.ring(b_['ring']) for b_ in d['buildings'] if b_['osm'] in(mus,ann)}
c=np.array([-306.,-79.]); r=math.radians(17.5+90); ex,ey=np.array([math.cos(r),math.sin(r)]),np.array([-math.sin(r),math.cos(r)]); loc=lambda q,c:[[round(float((p-c)@ex),1),round(float((p-c)@ey),1)] for p in q]
D1=[[96.2,-25.2],[107,-32.5],[119,-33.4],[133,-39.4],[146,-41.4],[157,-37.5],[170.3,-33.2],[170.8,-20.2],[165.4,-7.4],[121,-18.4],[108,-21.4],[95.6,-25]]
D2=[[170.6,-33.0],[194,-23.2],[196.5,-14],[171.2,-20.2]]; D3=[[194,-23.2],[219,-15.2],[222,-6.5],[196.5,-14]]
q=lambda x,y,a,w,dd:[[round(x+math.cos(a)*u-math.sin(a)*v,2),round(y+math.sin(a)*u+math.cos(a)*v,2)] for u,v in((-w,-dd),(w,-dd),(w,dd),(-w,dd))]
def gstair(k,c,turn,w0,base,top,lane,run=9.5):
    # steps up to the gate deck from both sides, along the inner face of the wall
    a=math.radians(turn); o=np.array([math.cos(a),math.sin(a)]); s=np.array([-o[1],o[0]]); return [dict(id=f'jj-{k}{i}',name='',make='stairs',at=np.round(np.array(c)-o*lane+s*e*(w0/2-.1),2).tolist(),turn=turn+90*e,z=top,clear=False,args=dict(w=2.6,h=top-base,run=run)) for i,e in enumerate((-1,1))]
YARDS=[D1,[[-181,-9],[-150,-9],[-148,31],[-181,33]],[[-276,3],[-233,3],[-233,29],[-277,29]],[[-416,-260],[-370,-262],[-368,-224],[-414,-222]],[[-412,-188],[-388,-186],[-388,-156],[-412,-158]]]
works=gstair('gongbuk',(-10.1,60.8),90,18.2,-.75,4.55,3.2)+gstair('chokseokmun',(232.9,4.6),21,18.4,-5.9,-1.15,3.1)+[dict(id='jj-uiam',name='의암',make='flatrock',at=[178.1,-60.2],turn=-70,z=W0,clear=False,args=dict(w=4.4,d=3.9,h=1.9)),
 dict(id='jj-boat',name='황포돛배',make='sailboat',at=[121,-71],turn=-60,clear=False,args=dict(cloth='white')),
 dict(id='jj-kimsimin',name='김시민장군동상',make='figure',at=[-19,17.4],turn=90,args=dict(kind='admiral',h=4.4,mat='bronze',pedestal=[[7,7,.5,'granite','box'],[4.2,4.2,.8,'granite','box'],[2.7,2.7,3.2,'granite','box']])),
 dict(id='jj-bukstair',name='',make='stairs',at=[-191.55,43.9],turn=-85,z=5.0,clear=False,args=dict(w=3.0,h=3.3)),dict(id='jj-samil',name='3.1 독립운동기념비',make='stele',at=[-247.9,-188.1],turn=-60,args=dict(h=4.6,w=1.5)),dict(id='jj-victory',name='진주지구전승비',make='stele',at=[-237.6,-176.1],turn=-60,args=dict(h=5.6,w=1.7))]
A=[150.,-45.]; rel=lambda L:[[round(x-A[0],1),y] for x,y in L]; R2=lambda L:[[round(x-A[0],1),round(y-A[1],1)] for x,y in L]
toe=[(92,-45.5),(100,-47.5),(108.7,-50),(125,-53),(139.5,-56.4),(152,-56),(164,-56),(176,-55),(184,-51),(192.5,-45),(199,-38.5)]; on=[(206,-32),(214,-26),(224,-23.5),(232,-23),(241,-26)]
wl=[(95.5,-26.2),(100,-30.2),(106,-33),(107,-33.6),(119,-34.6),(125,-36.6),(133,-40.6),(146,-42.6),(157,-38.8),(169,-34.6),(171,-33.6),(194,-24.6),(219,-16.6),(226,-14.6),(235,-14),(240.6,-12.4)]
TOP=[(95,3),(170,3),(182,1.9),(194,1.4),(207,-.4),(219,-1.0),(232,-1.8),(241,-2)]; FOOT=[(95,-1.4),(110,-1.2),(133,-.9),(160,-1.0),(170,-1.6),(182,-2.8),(194,-3.4),(207,-4.9),(219,-5.6),(232,-6.4),(241,-6.8)]; ROCK=[(92,-11.4),(105,-10.4),(118,-9),(126,-6.4),(135,-4.9),(152,-4.3),(165,-5.6),(178,-7),(190,-8.4),(205,-10),(220,-11.2),(241,-12)]
import numpy as np
ip=lambda L,x:float(np.interp(x,[p[0] for p in L],[p[1] for p in L])); rn=np.random.default_rng(12); brush=[]
def cover(x0,x1,n,kind,size,v0=.12,v1=.95):
    for x in rn.uniform(x0,x1,n):
        v=rn.uniform(v0,v1); a_,b_=ip(toe+on,x),ip(wl,x); m_=a_+(b_-a_)*.6
        if abs(x-151)<2.2 or (abs(x-171.2)<3.4 and v<.62): continue
        y=m_+(b_-m_)*v if v>=0 else m_+(m_-a_)*v; z=ip(ROCK,x)+(ip(FOOT,x)-ip(ROCK,x))*max(v,0)**.85+(0 if v>=0 else (ip(ROCK,x)-W0)*v); brush.append([round(float(x),2),round(y,2),kind,round(float(size*rn.uniform(.75,1.25)),3),round(z-.35,2)])
cover(93,126,46,'bamboo',.42,-.75,.9); cover(93,132,34,'broadleaved',.34,-.7,.9); cover(126,150,40,'broadleaved',.24); cover(153,205,150,'bamboo',.19,.25,.95); cover(153,238,60,'broadleaved',.23,.1,.95)
for _ in range(150):
    x=rn.uniform(-60,92); y=ip([(p[0],p[1]) for p in sorted(river)],x)-rn.uniform(3,15); brush.append([round(float(x),1),round(float(y),1),'broadleaved' if rn.random()<.7 else 'bamboo',round(float(rn.uniform(.22,.5)),3)])
CUT=[(56,-42)]+[(x,y-13) for x,y in wl[1:12]]+[(208,-34),(222,-30.5),(240,-28),(276,-30)]
def lm(e,x,y):
    e['lat']=round(O['lat']+y/110574,7); e['lon']=round(O['lon']+x/(111320*math.cos(math.radians(O['lat']))),7); return e
save('진주성','jinjuseong',dict(name='진주성',origin=O,zones=[[[150,-62],[204,-62],[204,-30],[190,-30],[166,-38],[150,-46]]],trees=brush,precinct=['way/560496516'],style='sa',soil=False,face=-90,wall=1.6,rampart=dict(h=4.2,t=2.4,style='fortress',parapet=0),merlons=dict(gaps=[[-10.1,60.8,9.6],[232.9,4.6,9.8]]),yard=YARDS,slab=[[[224,-2],[228,8],[227,18],[222,34],[206,20],[190,15],[176,10],[172,2],[190,-4],[208,-4]]],modern=[near(55.8,81.4) and W+near(55.8,81.4),W+near(-303.5,-159.6),W+near(-50.5,72.7)],
 halls=t.H,extra=t.X,works=works,decks=[dict(ring=D1,z=YARD,wall='field'),dict(ring=D2,z=1.4,wall='field'),dict(ring=D3,z=-1.0,wall='field'),dict(ring=q(171.2,-42.4,math.radians(14),2.4,2.2),z=-5.1,wall='ashlar'),dict(ring=q(-192,49.2,math.radians(5),7.4,5.2),z=5.0,wall='ashlar')],
 level=[[138,-22,40,2.4],[184,-16,13,1.4],[208,-8,12,-1.0],[232,5,24,-3.4],[78,-24,20,.6]],
 walls=[dict(kind='city_wall',line=river[i:]),dict(kind='city_wall',line=[[240,-12],[240,-3]])]))
E_=[lm(dict(id='chokseok',name='',make='riverwall',**{'from':[site_,*A]},face=-90,args=dict(path=R2(toe),on=R2(on),wall=R2(wl),top=rel(TOP),foot=rel(FOOT),rock=rel(ROCK),cut=R2(CUT),door=round(151-A[0],1),water=W0,tiers=[[.02,.34,9.5],[.34,.66,11.],[.70,1.,12.]],dip=[.08,.22]),r=78,clear=False,shelf=[30.,0,True,12.],z=.01,turn=-90),*A),
 lm(dict(id='jinju-museum',name='국립진주박물관',make='tiered_museum',**{'from':[site_,*c]},face=17.5,args=dict(ring=loc(ring[mus],c),tiers=[[52.,34.,6.6,2.6,7.],[36.,24.,10.2,2.0,5.],[22.,15.,13.2,1.5,3.4]],centre=[0,0]),r=52,flat=44,skip=[mus],turn=17.5),*c)]
ca=np.mean(ring[ann],0).round(1); E_.append(lm(dict(id='jinju-museum-annex',name='',make='mass',**{'from':[site_,*map(float,ca)]},face=17.5,args=dict(h=7.,mat='fieldstone',top='roof_grey',band=9.),ring=loc(ring[ann],ca),r=26,skip=[ann],turn=17.5),*ca))
L=[l for l in open('landmarks.json').read().split('\n') if not any(f'"id": "{e["id"]}"' in l for e in E_)]; j=next(i for i,l in enumerate(L) if '"buyongdae"' in l); L[j+1:j+1]=[json.dumps(e,ensure_ascii=False)+',' for e in E_]; open('landmarks.json','w').write('\n'.join(L)); json.load(open('landmarks.json'))
json.dump(dict(main='촉석루',view=[116,-110,-7,146,-38,-1.5],still=True,skip=['way/458958229'],relay=True),open(f'sites/{site_}.json','w'),ensure_ascii=False,indent=1); print(len(t.H),len(t.X))
