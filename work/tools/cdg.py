import json,numpy as np
G=lambda *b,**k:dict(bays=list(b),front='G'*b[0],back='G'*b[0],side='W',**k)
H={}
def E(w,d,nx,ny,at,turn=-90,**k): return dict(dict(w=w,d=d,nx=nx,ny=ny,at=at,turn=turn,roof='pal',over=1.25,front='D',back='D',side='D'),**k)
def h(n,*b,**k): H[n]=dict(bays=list(b),**k) if b else k
P='plain'
# gates and state halls
h('돈화문',5,2,two=True,roof='woo',steps=2,orn=5,front='WGGGW',back='WGGGW',side='W')
H['금호문']=G(1,2,roof='mat'); H['단봉문']=G(1,2,roof='mat'); H['진선문']=G(3,2,roof='pal',steps=0,turn=180,ridge='plaster'); H['숙장문']=G(3,2,roof='pal',steps=0,turn=180,ridge='plaster')
H['인정문']=G(3,2,roof='pal',steps=2,orn=5); H['광범문']=G(3,2,roof='mat',turn=0)
h('인정전',5,4,two=True,roof='pal',steps=3,orn=7,front='DDDDD',back='DDDDD',side='D',base=1.0,col=4.6,flat=[0,-24,52],dae=[[20,24,12,1.0],[17.5,19,10.5,1.0]])
h('선정전',3,3,roof='pal',steps=2,orn=5,front='DDD',back='DDD',side='N',tile='blue'); H['선정문']=G(1,1,roof='mat')
h('희정당',11,5,roof='pal',steps=0,orn=3,ridge='plaster',front='NNNNDDDNNNN',back='NNNNDDDNNNN',side='N')
h('희정당 신관',7,4,roof='pal',steps=0,orn=3,ridge='plaster',front='NNNDNNN',back='NNNDNNN',side='N')
H['way/895432732']=dict(name='희정당 현관',bays=[1,1],roof='pal',steps=0,front='O',back='O',side='O',stair=0,base=.3)
h('대조전',9,4,roof='pal',steps=0,orn=3,ridge='none',front='NNNOOONNN',back='NNNDDDNNN',side='N')
h('경훈각',9,4,roof='pal',steps=0,orn=3,front='NNNOOONNN',back='N',side='N')
h('흥복헌',wings=[dict(bays=[7,3],front='NNDDDNN',back='N',side='N'),dict(bays=[4,2],front='NDDN',side='N')])
h('함원전',4,4,roof='pal',front='DDDD',back='N',side='D'); h('청향각',3,2,roof='pal',front='NDN',back='N',side='N')
h('수랏간',6,3,roof='pal',front='NNDDNN',back='N',side='N'); H['선평문']=G(3,2,roof='mat')
h('가정당',5,2,roof='pal',paint=P,front='DOOOD',back='D',side='D')
h('성정각',**E(12.6,6.2,5,2,[153.6,-353.3],-93,front='DOODD',col=3.1,base=.9),also=[E(9.4,5.0,3,2,[161.9,-356.4],0,floor=1.7,below='W',col=5.0,base=.5,stair=0)])
h('관물헌',6,3,front='NNDDNN',back='N',side='N'); H['성정각 정문']=G(3,1,roof='mat')
# shrine of portraits and the inner offices on the west
h('구선원전',9,4,roof='pal',steps=1,front='D'*9,back='W',side='W'); h('양지당',4,3,roof='pal',front='DDDD',back='N',side='N'); h('진설청',3,3,roof='pal',front='DDD',side='N'); h('북진설청',2,2,roof='mat',front='DD',turn=-90); h('동진설청',2,2,roof='mat',front='DD',turn=-90); h('내찰당',2,1,roof='mat',front='DD')
h('영의사',10,3,roof='pal',front='DDNDDDDNDD',back='N',side='N'); h('내의원',5,4,roof='pal',front='DDDDD',back='N',side='D'); h('way/895432663',name='약방 별채',bays=[4,3],roof='pal',front='DDDD',back='N',side='N')
h('옥당(홍문관)',5,3,name='옥당',roof='pal',front='DOOOD',back='N',side='D'); h('예문관',5,3,roof='pal',turn=180,front='DDDDD',back='N',side='N'); h('향실',wings=[dict(bays=[4,3],roof='pal',front='DDDD',back='N',side='N',turn=180),dict(bays=[2,2],roof='pal',front='DD',side='N')]); h('정청',6,3,roof='pal',front='DDOODD',back='N',side='D')
h('규장각',5,3,roof='pal',front='DDDDD',back='N',side='D'); h('검서청',4,3,roof='pal',front='DDRR',back='D',side='D'); h('봉모당',3,3,roof='pal',front='DDD',back='W',side='W'); H['운한문']=dict(bays=[3,1],roof='mat',front='WGW',back='WGW',side='W')
for n,b in(('책고1',4),('책고2',5),('책고3',10)): h(n,b,2,roof='mat',front='G'*b,back='W',side='W')
h('어차고',5,2,name='빈청',roof='pal',front='DDDDD',back='N',side='D'); h('상방',4,3,roof='pal',front='DDDD',back='N',side='N'); h('어필 치미각',4,2,roof='pal',front='DDDD',back='N',side='N')
h('의풍각',wings=[dict(bays=[17,3],roof='mat',front='G'*17,back='W',side='W',turn=10),dict(bays=[3,2],roof='mat',front='GGG',side='W')])
# Nakseonjae quarter
h('낙선재',**E(15.4,5.0,6,2,[230.6,-425.2],-111,paint=P,front='DDOODD',col=3.0,base=1.0),also=[E(8.6,3.7,3,1,[222.4,-426.8],180,floor=1.15,below='O',col=4.0,base=.35,over=1.15,stair=0),E(6.6,3.6,3,1,[237.0,-424.6],0,col=2.9,base=.8,over=1.1,stair=0)])
h('석복헌',**E(16.6,5.2,6,2,[249.4,-432.6],-110,paint=P,front='DDOODD',col=3.0,base=.9),also=[E(9.6,3.4,4,1,[242.0,-436.0],0,col=2.8,base=.6,over=1.05,stair=0),E(6.4,3.4,3,1,[254.6,-440.0],180,col=2.8,base=.6,over=1.05,stair=0)])
h('수강재',**E(14.8,4.4,6,2,[265.6,-451.5],-109,paint=P,front='DDOODD',col=3.0,base=.9),also=[E(6.8,3.4,3,1,[259.7,-444.6],0,col=2.8,base=.6,over=1.05,stair=0),E(6.0,3.0,2,1,[270.4,-457.6],180,col=2.8,base=.6,over=1.05,stair=0)])
h('취운정',4,3,roof='pal',paint=P,front='DDDD',back='D',side='D'); h('한정당',3,2,roof='pal',paint=P,front='DOD',back='D',side='D',base=1.0)
h('상량정',w=4.4,d=4.4,nx=1,ny=1,sides=6,roof='moim',col=4.3,stone_col=1.3,base=.7,over=1.55,front='D'); h('승화루',4,2,roof='pal',floor=2.5,below='D',front='D',back='D',side='D',col=5.0)
h('way/1445743610',name='삼삼와',w=2.6,d=2.6,nx=1,ny=1,sides=6,roof='moim',col=4.0,stone_col=1.2,base=.4,over=1.1,front='D')
# rear garden: Buyongji
h('주합루',5,4,roof='pal',floor=2.75,below='D',core='D',front='R',back='R',side='R',col=5.9,over=2.0,base=1.25,ridge='plaster',orn=5,stair=3); h('서향각',8,3,roof='pal',turn=23,front='DDOOOODD',back='N',side='N'); h('영화당',5,3,roof='pal',turn=28,core='D',front='RROOR',back='R',side='R',base=.9,orn=3)
h('way/788178719',name='어수문',bays=[1,1],roof='pal',steps=2,front='G',back='G',side='W',col=3.1,over=1.35,base=.3)
b=dict(w=5.9,d=2.5,nx=3,ny=1,roof='pal',col=2.7,base=.55,over=1.0,front='D',back='D',side='D',stair=0)
h('부용정',**b,at=[181.3,-114.8],turn=-109,also=[dict(b,w=5.6,col=4.55,stone_col=1.85,base=-1.3,podium=False,at=[181.9,-113.1],turn=0)])
h('extra/hwiu',name='희우정',bays=[2,1],roof='pal',front='DD',back='D',side='D'); h('extra/cheonseok',name='천석정',w=5.6,d=2.3,nx=3,ny=1,roof='pal',col=2.7,base=.5,over=1.0,front='DDD',back='D',side='D',at=[171.6,-42.4],also=[dict(w=2.3,d=2.2,nx=1,ny=1,roof='pal',col=3.6,base=.3,over=.9,front='R',back='D',side='R',floor=1.1,below='O',at=[167.6,-44.0],stair=0)])
h('extra/sajeong',name='사정기비각',bays=[1,1],roof='pal',front='G',back='W',side='W')
# Aeryeonji, Yeongyeongdang
h('의두합',4,2,name='기오헌',roof='pal',paint=P,turn=77,front='DOOD',back='D',side='D'); h('extra/ungyeong',name='운경거',bays=[2,1],roof='mat',paint=P,turn=77,front='DD',back='W',side='W')
h('애련정',1,1,roof='moim',front='R',back='R',side='R',base=.7,over=1.5,col=2.7)
h('연경당',paint=P,wings=[dict(bays=[8,2],roof='pal',front='DDDOODDD',back='D',side='D',base=.8),dict(bays=[6,2],roof='pal',front='DDOODD',back='D',side='D',base=.95),dict(bays=[2,2],front='DD',back='D',side='D')])
h('선향재',7,2,roof='mat',paint=P,turn=183,front='DDOOODD',back='W',side='W',base=.7); h('농수정',1,1,roof='moim',paint=P,front='D',back='D',side='D',base=.9,over=1.35)
h('way/788178717',name='반빗간',paint=P,wings=[dict(bays=[7,2],roof='mat',front='DWDGDWD',side='W'),dict(bays=[4,2],roof='mat',front='DWDW',side='W')])
# Gwallamji
h('승재정',1,1,roof='moim',front='D',back='D',side='D',base=.9,over=1.4); h('폄우사',3,1,roof='mat',turn=-60,front='DDD',back='D',side='W')
h('관람정',w=5.6,d=2.3,nx=2,ny=1,roof='pal',col=2.5,base=.5,over=.95,front='R',back='R',side='R',bend=6.2,turn=-135,stair=0)
h('존덕정',w=4.7,d=4.7,nx=1,ny=1,sides=6,roof='moim',col=2.35,base=.6,over=1.35,front='R',upper=dict(w=3.5,d=3.5,nx=1,ny=1,sides=6,roof='moim',col=.3,over=1.2,front='N'))
# Ongnyucheon
for n,bs in(('청심정',.8),('태극정',1.1),('소요정',.5)): h(n,1,1,roof='moim',front='R',back='R',side='R',base=bs,over=1.2)
h('취한정',3,1,roof='pal',front='RRR',back='R',side='R'); h('취규정',3,1,roof='pal',front='RRR',back='R',side='R'); h('농산정',5,1,roof='mat',turn=8,front='DDODD',back='D',side='W'); h('능허정',1,1,roof='moim',front='R',back='R',side='R',over=1.5)
# New Seonwonjeon
h('신선원전',14,4,roof='pal',steps=1,orn=5,ridge='plaster',front='D'*14,back='W',side='W',base=1.2); h('의효전',5,4,roof='pal',steps=1,front='DDDDD',back='W',side='W'); h('재실',7,3,roof='pal',turn=0,front='DDOOODD',back='N',side='N'); h('몽답정',3,2,roof='pal',turn=204,front='RRR',back='R',side='R')
for i,n in((788178735,'동진설청'),(788178736,'서진설청')): h(f'way/{i}',name=n,bays=[4,2],roof='mat',turn=-90,front='DD',side='D')
# --- local helpers in a hall's own axes
def ring(c,a,*pts): a=np.radians(a); R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); return (np.array(pts,float)@R+c).round(2).tolist()
def lane(p,q,w): p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); n=np.array([-d[1],d[0]])*w/2; return [(p+n).round(2).tolist(),(q+n).round(2).tolist(),(q-n).round(2).tolist(),(p-n).round(2).tolist()]
I=(16.8,-348.4)
slab=[lane((24.0,-411.5),(20.4,-378.4),7.6),lane((-27.5,-450.2),(58.0,-427.2),5.4),lane((22.4,-434.8),(23.0,-425.2),5.0),lane((-78.5,-514.5),(-70.5,-486),5.0),lane((-70.5,-486),(-79.5,-459.5),5.0),lane((-63.5,-455.4),(-44.0,-453.6),5.4),lane((74.6,-359.5),(73.6,-333.6),3.2)]
paved=[ring(I,6,(-32.4,-64.5),(32.6,-64.5),(32.6,14),(-32.4,14))]
W=[dict(id='cdg-geumcheon',name='금천교',make='bridge',at=[-71.9,-457.0],turn=10,args=dict(l=12.9,w=11.4,deep=2.1,arches=2,camber=.5)),
 dict(id='cdg-ranks',name='품계석',make='ranks',at=[22.2,-395.0],turn=-84,args=dict(a=7.2,l=27.0,n=12)),
 dict(id='cdg-juhap',name='주합루 화계',make='steps_garden',at=[162.0,-74.4],turn=-67,args=dict(w=27.0,rows=[[1.7,.8],[1.7,.8],[1.7,.8],[1.8,.8],[2.2,.7]])),
 dict(id='cdg-daejo',name='대조전 화계',make='steps_garden',at=[133.0,-231.6],turn=-105,args=dict(w=52.0,rows=[[1.7,.62],[1.7,.6],[1.8,.55]],chimneys=[[-14,1],[4,1],[17,1]],behind=3.5,fall=.8)),
 dict(id='cdg-nakseon',name='낙선재 화계',make='steps_garden',at=[232.0,-416.2],turn=-111,args=dict(w=30.0,rows=[[1.5,.85],[1.5,.85],[1.5,.8],[1.6,.8],[1.8,.7]],chimneys=[[-9,2],[8,2]],behind=8,fall=2.9)),
 dict(id='cdg-bullo',name='불로문',make='stone_gate',at=[212.0,2.0],turn=-8,args={}),
 dict(id='cdg-chayang',name='선향재 차양',make='awning',at=[152.7,75.9],turn=183,args=dict(w=14.2,d=2.1,h=3.55,drop=.55,n=7)),
 dict(id='cdg-cheongui',name='청의정',make='straw',at=[94.8,439.6],turn=-59,args={}),
 dict(id='cdg-soyoam',name='소요암',make='boulder',at=[111.6,436.4],turn=-40,args={})]
yard=[[[99,39],[101,106.5],[135,105.5],[135,95],[163,93.4],[178,91.5],[176,66],[153,66],[152,52],[141,50],[140,37],[104,38]],[[182,-14],[214,-20],[211,-40],[186,-37]],[[119,-74],[133,-46],[186,-38],[196,-68],[180,-73],[146,-86]],[[-272,300],[-216,300],[-200,250],[-200,188],[-288,188],[-292,290]],[[108,-160],[142,-163],[141,-178],[107,-176]]]
yy=[[82.6,8.0],[84.9,107.0],[134.4,105.4],[134.2,95.4],[162.4,93.0],[178.4,92.0],[176.4,66.0],[156,64],[142,38],[104,38]]
D=dict(name='창덕궁',origin=dict(lat=37.5826,lon=126.9909),precinct=['way/789965985'],style='gung',face=-90,modern=['매표소','대조전 측간','옥당 루상고','way/1214653653','way/1214653654','way/301282719'],
 skip=['way/788178732','way/895432675','way/895432676','way/895432677','way/895432678','선정전 중앙복도 지붕'],
 height={'way/1214653653':4.5,'way/1214653654':3.6,'way/301282719':4.5},
 extra=[dict(id='extra/hwiu',name='희우정',rect=[126.0,-45.0,5.4,3.6,-67]),dict(id='extra/cheonseok',name='천석정',rect=[170.5,-42.0,8.0,3.6,23]),dict(id='extra/sajeong',name='사정기비각',rect=[148.6,-91.0,4.0,4.0,23]),dict(id='extra/ungyeong',name='운경거',rect=[188.2,-21.6,4.6,3.2,-13])],
 rise=[[160,-52,26,3.4],[228,-394,15,3.6],[254,-408,11,3.0],[270,-427,10,2.0]],
 ranges=[{'in':[[84,20],[84,108],[152,104],[164,30]],'inner':'DWDP','outer':'WWP','paint':'plain'},{'in':[[196,-452],[222,-398],[300,-430],[276,-500]],'inner':'DWDD','outer':'S','paint':'plain'},{'in':[[-135,-470],[-135,-330],[-20,-330],[-12,-445]],'inner':'DDPD','outer':'S'}],
 paved=paved,slab=slab,yard=yard,works=W,channels=[dict(osm='way/534906874',w=3.4,depth=1.7,dry=True)],bank=.9,
 trees=[[177.4,-95.4,'needleleaved',.9],[226,-412.5,'',.42],[232,-414.5,'',.4],[240,-417,'',.44],[118,-228,'',.42],[140,-233.6,'',.42],[150,-236,'',.4],[150,-67,'',.4],[156,-69.4,'',.4],[168,-73,'',.4],[-84,-497,'',1.5],[-90,-488,'',1.4],[-66,-500,'',1.4]],halls=H)
def dump(D):
    o=['{']; n=len(D)
    for i,(k,v) in enumerate(D.items()):
        c=',' if i<n-1 else ''
        if k in('halls',): o.append(f' {json.dumps(k)}: {{'); o+=[f'  {json.dumps(a,ensure_ascii=False)}: {json.dumps(b,ensure_ascii=False)}'+(',' if j<len(v)-1 else '') for j,(a,b) in enumerate(v.items())]; o.append(' }'+c)
        elif k in('works','ranges'): o.append(f' {json.dumps(k)}: ['); o+=[f'  {json.dumps(b,ensure_ascii=False)}'+(',' if j<len(v)-1 else '') for j,b in enumerate(v)]; o.append(' ]'+c)
        else: o.append(f' {json.dumps(k)}: {json.dumps(v,ensure_ascii=False)}{c}')
    return '\n'.join(o+['}'])+'\n'
if __name__=='__main__':
    open('regions/changdeokgung.json','w').write(dump(D)); json.loads(dump(D))
