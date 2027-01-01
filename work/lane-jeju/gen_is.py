"""site settings and landmarks of Insadong-gil. Run from scripts/diorama"""
import sys,os; S_=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); sys.path[:0]=[os.getcwd(),S_]
from lib import *; import numpy as np, is_lib as L
SID='tour-264353'; r2=lambda q:[[round(float(v),2) for v in p] for p in q]
AT=(120.,-133.); way=lambda i:f'way/{i}'
strips=[]
for o,i,d in((1553088560,0,4.3),(1553088559,0,4.1),(1553088558,0,4.2)): q=L.B[way(o)]; strips.append([*r2([q[i],q[i+1]]),d])
low=[way(o) for o in(1553088560,1553088559,1553088558)]; ring=[o for o,b in L.N.items() if b.get('name') and '쌈지' in b['name']]; print(ring,strips)
E_=dict(turn=-90,keep=1,clear=False)
put(SID,*AT,dict(id='is-ssj-court',name='쌈지길',make='ssamzigil',r=14,**E_,skip=ring+low,note='바깥선과 마당은 지도, 층 높이와 경사로는 사진, 뒷면은 추정',args=dict(at=list(AT),part='court')))
put(SID,*AT,dict(id='is-ssj-front',name='쌈지길',make='ssamzigil',r=14,**E_,note='낮은 가게의 자리는 지도, 겉모습은 사진',args=dict(at=list(AT),part='street',strips=strips)))
# --- the buildings on both sides of the street: height, storeys and fronts read from photographs
import land; RL=land.Relief(json.load(open(f'../../public/dioramas/tours/{SID}.json'))['origin']['lat'],json.load(open(f'../../public/dioramas/tours/{SID}.json'))['origin']['lon'],450)
gz=lambda p:float(RL.at(*p)); D=lambda *a,**k:dict(*a,**k)
T_={}
def S(i,h,n,wall,shop,up=None,**k):
    """shop: kind, name, awning, goods, wall, board, letters; up: kind or a list of (kind, storeys, wall, more)"""
    sh=None
    if shop: kind,name,aw,stock,w,board,ink=(list(shop)+[None]*7)[:7]; sh=D(kind=kind,name=name or '',stock=stock or 'craft',wall=w or wall,board=board or 'blackmetal',ink=ink or 'edgewhite'); aw and sh.update(awn=[aw] if isinstance(aw,str) else aw); sh.update(k.pop('sh',{}))
    if isinstance(up,str): up=D(kind=up)
    if isinstance(up,list): up=[D(kind=u[0],m=u[1],**(D(wall=u[2]) if len(u)>2 and u[2] else {}),**(u[3] if len(u)>3 else {})) for u in up]
    T_[i]=D(h=h,n=n,wall=wall,**(D(shop_=sh) if sh else {}),**(D(up=up) if up else {}),**k)
ST=lambda *r:[list(x) for x in r]
# east side, from Anguk station
S(555212598,4.,1,'palegranite',('gallery','화랑'),back='palegranite')
S(355652619,12.,3,'cleanwhite',('glass','커피','blackmetal','sweet','cleanwhite','blackmetal'),[('punched',1,'cleanwhite',D(gap=3.,w=1.8)),('ledge',1,'ironbrown',D(lines=.45))])
S(355652620,11.2,3,'plaster',('brush','한지',None,'paper','ironbrown','ironbrown','discream'),[('punched',1,'creamrender',D(gap=3.4,w=2.,frame_='ochrepanel')),('ribbon',1,'greyrender')],signs=[[.96,6.,.7,2.2,'한지','ironbrown','discream']])
S(355652642,13.5,4,'palegranite',('gallery','미술관',None,'paper'),D(kind='panels',lines=1.2))
S(555212530,10.5,3,'greyrender',('rack','모시','awninggreen','cloth'),'ribbon',signs=[[.05,5.,.6,1.8,'모시','edgewhite','blackmetal']])
S(555212529,10.,3,'rosebrick',('glass','도자기',None,'pot'),'punched')
S(355652691,14.5,4,'agedgrey',('gallery','','blackmetal','paper','darkgranite','blackmetal'),D(kind='ledge',wall='agedgrey',lines=.34),sh=D(low=3.3,band=.5),extra=ST(['board',.80,4.1,2.4,.7,'갤러리','brownsteel','edgewhite',-.2]),hut=False)
S(355652624,13.,3,'slatepanel',('rack','한복','maroon','cloth','umber','umber'),[('curtain',1,'slatepanel',D(frame_='blackmetal')),('blank',1,'slatepanel')],extra=ST(['banner',.12,.88,8.9,12.6,'discream',[[.28,.55,.14,.5,'chinared'],[.45,.5,.12,.45,'indigocloth'],[.62,.52,.14,.5,'maroon'],[.8,.45,.1,.4,'boomyellow'],[.5,.14,.7,.06,'blackmetal']]]))
S(355652626,15.,4,'creamrender',('glass','찻집',None,'pot','creamrender','blackmetal'),[('ledge',2,'boardcast',D(lines=.55)),('ribbon',1,'creamrender',D(frame_='drumgrey'))])
S(355652627,13.,4,'umberboard',('tea','찻집',None,'pot','charbrick','charbrick','discream'),D(kind='boards',gap=2.7,w=1.2),back='creamrender',signs=[[.95,4.2,.7,1.4,'찻집','umber','discream']])
S(355665707,4.1,1,'umberbrick',('rack','탈','tarpblue','craft','umberbrick','tarpblue'),sh=D(low=2.6,band=.8),top='low')
S(355652629,12.5,4,'greyrender',None,'punched')
S(355665710,13.5,4,'cleanwhite',('glass','약국','postgreen','sweet','cleanwhite','postgreen'),'ribbon',stacks=[[.96,4.2,.9,ST([1.,'약','postgreen','edgewhite'],[1.,'한복','edgewhite','maroon'],[1.1,'서예','ochrepanel','blackmetal'],[1.,'다기','navy','edgewhite'])]])
S(355667300,4.2,1,'umberbrick',('rack','기념품','postred','craft','umberbrick','maroon'),top='low')
S(355667301,14.,4,'burntbrick',None,'punched')
S(355667302,12.8,3,'plaster',('glass','갤러리','blackmetal','pot','charbrick','charbrick','edgewhite'),[('frame',1,'fairface'),('punched',1,'plaster')],signs=[[.04,7.,.7,2.4,'갤러리','edgewhite','blackmetal']])
S(1279049517,9.5,3,'brownbrick',('food','호떡','ringorange','sweet'),'punched',signs=[[.9,5.,.7,1.5,'호떡','boomyellow','maroon']])
S(355667303,14.6,4,'precast',('glass','화장품','awninggreen','sweet','precast','awninggreen'),[('curtain',1,'precast',D(glass='greenglass',frame_='postgreen')),('panels',2,'precast',D(frame_='postgreen',lines=1.1))],stacks=[[.97,4.4,.9,ST([1.2,'화방','edgewhite','postred'],[1.3,'한정식','maroon','discream'],[1.1,'다원','postgreen','edgewhite'],[1.,'필방','blackmetal','discream'])]])
S(355667305,17.5,5,'umberbrick',None,'ribbon')
S(355667306,12.6,3,'fairface',('rack','옷',['discream',1.3],'cloth','fairface','blackmetal'),D(kind='frame',wall='fairface'),signs=[[.03,5.,1.0,4.2,'가게','boomyellow','postgreen']],extra=ST(['banner',.42,.94,8.9,11.8,'maroon',[[.5,.55,.4,.35,'edgewhite'],[.5,.30,.5,.16,'blackmetal']]]))
S(355671533,11.6,3,'cleanwhite',('rack','모자','awninggreen','cloth','cleanwhite','awninggreen'),[('punched',2,'cleanwhite',D(gap=3.6,w=2.3,frame_='edgewhite',glass='greenglass'))])
S(355671534,15.5,4,'cleanwhite',('glass','산채 정식',None,'pot','hanokwood','hanokwood','discream'),'ribbon',stacks=[[.5,5.,.95,ST([2.3,'갤러리','edgewhite','blackmetal'],[1.9,'찻집','edgewhite','blackmetal'],[2.2,'표구','blackmetal','edgewhite'])]])
S(355671539,17.8,5,'brownbrick',('rack','갤러리','postred','cloth','discream','discream','blackmetal'),D(kind='punched',gap=3.,w=1.9),signs=[[.98,7.,.8,2.,'갤러리','edgewhite','blackmetal']],extra=ST(['box',.5,1.,18.6,[11.5,.12,.12],'blackmetal'],['box',.5,-.3,18.3,[12.4,.12,.12],'blackmetal'],['box',.02,.4,18.4,[.1,1.6,.1],'blackmetal'],['box',.98,.4,18.4,[.1,1.6,.1],'blackmetal']))
S(555212360,12.,4,'greyrender',None,'punched')
S(555212375,4.3,1,'plaster',('rack','스카프','postred','cloth','plaster','maroon'),top='low')
S(355671540,13.4,3,'ashbrick',('food','세계 과자',['postred',2.0],'sweet','discream','postred'),[('ribbon',1,'ashbrick',D(hh=1.9)),('ribbon',1,'ashbrick',D(hh=1.1))],sh=D(low=3.0,band=1.15,text='과자 사탕 김 건어물'),extra=ST(['box',.06,.5,10.2,[2.6,2.2,20.4],'cleanwhite'],['board',.06,16.5,1.2,5.4,'미술','edgewhite','postred',-.62]),hut=False)
S(1420247858,11.,3,'creamrender',('glass','안경',None,'craft'),'ribbon',signs=[[.93,5.,.7,1.8,'안경','tarpblue','edgewhite']])
S(355671544,10.,3,'greyrender',('glass','금고','tarpblue','paper','greyrender','tarpblue'),'ribbon')
S(355845760,11.5,3,'cleanwhite',('glass','화장품',None,'sweet','cleanwhite','postgreen'),'ribbon')
S(355845761,14.,4,'rosebrick',('glass','냉면','maroon','sweet','rosebrick','maroon'),D(kind='punched',gap=2.8),signs=[[.05,5.,.8,2.2,'냉면','edgewhite','maroon']])
S(355845762,10.8,3,'creamrender',('food','떡',['ochrepanel',1.3],'sweet','umber','umber','discream'),[('boards',1,'umberboard'),('ribbon',1,'creamrender')])
S(355845763,17.2,5,'darktile' if 0 else 'slatepanel',('glass','커피',None,'sweet','umber','creamrender','blackmetal'),[('curtain',1,'slatepanel'),('ribbon',3,'creamrender',D(frame_='drumgrey'))],sh=D(low=3.4,band=.9),stacks=[[.98,5.,.95,ST([1.4,'한의원','edgewhite','postgreen'],[1.4,'서실','navy','edgewhite'],[1.2,'화실','edgewhite','blackmetal'])]])
S(1279049519,3.2,1,'discream',None,top='low')
# west side
S(355644299,11.8,3,'charbrick',('glass','기념품','postred','craft','charbrick','blackmetal'),'ribbon')
S(355644300,11.2,3,'brownbrick',('glass','인형','postred','craft','postred','postred'),[('punched',1,'brownbrick'),('ribbon',1,'cleanwhite')])
S(555212668,10.6,3,'rosebrick',('rack','가방','awninggreen','craft'),'punched')
S(555212667,10.4,3,'rosebrick',('gallery','화랑',None,'paper','rosebrick','umber'),'punched',signs=[[.9,5.2,.6,1.7,'화랑','umber','discream']])
S(355644301,9.8,3,'charbrick',('brush','필방',None,'paper','charbrick','hanokwood','discream'),'punched')
for i,(nm,kd,aw,wl,bd,sk) in {543729878:('도장','glass','awninggreen','umberbrick','umber','craft'),543729882:('골동품','glass',None,'plaster','hanokwood','pot'),543729881:('부채','rack','tarpblue','umberbrick','navy','paper'),543729880:('붓','brush',None,'plaster','umber','paper'),543729883:('한복','rack','postred','creamrender','maroon','cloth'),543729884:('엿','food','boomyellow','umberbrick','postgreen','sweet'),543729879:('자수','rack','awninggreen','plaster','umber','cloth')}.items(): S(i,4.3 if i%2 else 6.4,1 if i%2 else 2,wl,(kd,nm,aw,sk,wl,bd),None if i%2 else 'ribbon',sh=D(low=2.6,band=.75),top='low' if i%2 else 'flat')
S(355644305,14.,4,'cleanwhite',('glass','공예','postred','craft','blackmetal','blackmetal'),D(kind='bars',wall='cleanwhite'),signs=[[.10,5.4,.9,3.4,'한식 다방','blackmetal','edgewhite'],[.10,9.2,.9,2.6,'공방','blackmetal','edgewhite']],extra=ST(['awning',.05,.5,4.3,1.2,.4,'discream']))
S(355652614,14.6,4,'creamrender',('gallery','',None,'paper','creamrender','creamrender'),D(kind='arches'),hut=False)
S(355652615,11.8,3,'palegranite',('tea','찻집','awninggreen','pot','palegranite','umber','discream'),D(kind='panels',lines=1.1),signs=[[.95,4.4,.8,2.6,'전통찻집','edgewhite','blackmetal'],[.95,8.6,.7,2.2,'갤러리','terracotta','discream']])
S(355652616,14.2,4,'slatepanel',('glass','',None,'craft','slatepanel','maroon'),D(kind='punched',gap=5.,w=2.9,hh=1.9))
S(355665711,20.,5,'precast',('gallery','아트센터',None,'paper','precast','blackmetal'),[('blank',2,'blackmetal'),('panels',2,'precast',D(lines=1.3))],extra=ST(['banner',.10,.56,4.2,12.0,'limepaint',[[.5,.72,.7,.16,'edgewhite'],[.35,.40,.4,.3,'blackmetal'],[.68,.3,.2,.2,'postgreen'],[.5,.08,.7,.05,'blackmetal']]],['box',.04,-.35,8.,[.5,1.0,8.6],'blackmetal'],['box',.62,-.35,8.,[.5,1.0,8.6],'blackmetal'],['box',.33,-.35,12.4,[6.,1.0,.5],'blackmetal']))
S(355665712,11.5,3,'jeondol',('glass','자수',['ringorange',1.4],'cloth','jeondol','brownsteel'),[('ribbon',1,'jeondol',D(hh=1.9)),('ribbon',1,'cleanwhite')],sh=D(text='자수'))
S(555212422,4.4,1,'plaster',('rack','부채','postgreen','paper'),top='low'); S(555212421,12.,4,'greyrender',None,'punched')
S(355665714,17.,5,'agedwood',('glass','필방','awninggreen','paper','blackmetal','blackmetal'),D(kind='boards',gap=3.,w=1.8),back='greyrender',stacks=[[.97,4.4,1.,ST([1.5,'화랑','edgewhite','blackmetal'],[1.5,'표구','boomyellow','blackmetal'],[1.5,'서예','navy','edgewhite'],[1.4,'찻집','ringorange','maroon'],[1.4,'한복','maroon','discream'],[1.4,'칠보','edgewhite','tarpblue'])]])
S(355665716,13.,4,'creamrender',('gallery','화랑',None,'paper','creamrender','blackmetal'),'ribbon',signs=[[.05,6.,.7,2.2,'화랑','edgewhite','blackmetal']])
S(355667307,9.6,3,'rosebrick',('rack','모자','postred','cloth'),'punched')
S(355674159,14.5,4,'greyrender',None,'punched')
S(355667308,7.6,2,'plaster',('food','만두','postred','sweet','plaster','maroon'),'ribbon',signs=[[.05,4.,.7,1.7,'만두','boomyellow','maroon']])
S(355667309,10.4,3,'creamrender',('glass','다기',None,'pot','umber','umber','discream'),'ribbon')
S(555212399,11.6,3,'whitebrick' if 0 else 'cleanwhite',('rack','기념품','maroon','craft','cleanwhite','maroon'),D(kind='punched',gap=2.6,w=1.1),stacks=[[.97,4.,.9,ST([1.1,'서예','ochrepanel','maroon'],[1.1,'전각','maroon','discream'],[1.2,'한지','navy','edgewhite'],[1.,'자개','yellow','blackmetal'])]])
S(555212413,13.,4,'greyrender',None,'punched')
S(355667310,14.2,4,'greybrick',('glass','기념품','postred','craft','greybrick','postred'),'ribbon',stacks=[[.96,4.2,1.,ST([1.1,'서예','edgewhite','blackmetal'],[1.1,'족발','ochrepanel','maroon'],[1.1,'인장','tarpblue','edgewhite'],[1.1,'칠보','maroon','discream'],[1.1,'액자','blackmetal','discream'],[1.1,'생맥주','boomyellow','maroon'],[1.,'도장','postgreen','boomyellow'])],[.5,5.,.8,ST([1.2,'한복','leafred','maroon'],[1.2,'약초','edgewhite','postgreen'])]])
S(355671536,10.8,3,'hanokwood',('rack','인사인해',None,'craft','hanokwood','hanokwood','discream'),D(kind='frame',wall='umber'),signs=[[.9,5.2,1.,1.9,'주점','blackmetal','discream'],[.9,7.4,1.,1.2,'술','lilacwood','edgewhite']])
S(355671538,12.,3,'rosebrick',('glass','은공예','maroon','craft'),'punched')
S(555212396,7.,2,'creamrender',('food','호떡','ringorange','sweet'),'ribbon')
S(355671547,10.5,3,'rosebrick',('brush','문화','awninggreen','paper','rosebrick','umber'),'punched')
S(355671548,16.5,5,'palegranite',('glass','은행',None,'paper','palegranite','tarpblue'),D(kind='panels',lines=1.3))
S(355671549,10.6,3,'creamrender',('rack','기념품','postred','craft','creamrender','maroon'),'ribbon',signs=[[.05,5.,.7,1.8,'한복','edgewhite','maroon'],[.95,5.,.7,1.8,'다기','postgreen','edgewhite']])
S(355674157,20.5,6,'greyrender',('glass','화장품',None,'sweet','blackmetal','leafred'),'ribbon')
S(355674158,14.,4,'creamrender',('rack','명품관','postred','craft','creamrender','postred'),'ribbon')
S(997854953,11.,3,'burntbrick',('glass','김 · 인삼'.replace(' · ',' '),'awninggreen','sweet','burntbrick','postgreen'),'punched')
S(355845757,17.,5,'precast',('rack','명품관','maroon','craft','precast','maroon'),D(kind='ribbon'),stacks=[[.03,4.4,.95,ST([1.4,'화방','edgewhite','blackmetal'],[1.3,'한의원','postgreen','edgewhite'],[1.3,'서실','discream','maroon'])]])
S(355845767,10.8,3,'rosebrick',('glass','도자기',None,'pot'),'punched')
S(355845768,13.8,4,'greybrick',('rack','모시','tarpblue','cloth'),'ribbon')
S(997854980,7.,2,'creamrender',('food','떡볶이','postred','sweet'),'ribbon'); S(997854981,10.5,3,'plaster',('glass','골동품',None,'pot','plaster','hanokwood','discream'),'punched')
S(355845774,14.,4,'umberbrick',('gallery','화방',None,'paper'),'ribbon'); S(997854982,7.2,2,'rosebrick',('rack','가방','awninggreen','craft'),'punched')
S(355845775,13.6,4,'creamrender',('glass','커피',None,'sweet','umber','umber'),'ribbon'); S(355845776,10.4,3,'brownbrick',('rack','기념품','postred','craft'),'punched')
S(355845777,8.2,2,'plaster',('food','칼국수','ringorange','sweet','umber','maroon'),'ribbon'); S(355845778,16.6,5,'greyrender',('glass','안경',None,'craft','greyrender','navy'),'ribbon',stacks=[[.97,4.4,.95,ST([1.4,'한의원','edgewhite','postgreen'],[1.4,'화실','ochrepanel','blackmetal'])]])
# --- neighbours share an item, four to each
R_=[r for r in L.rows(16.)]; E0={int(r['osm'].split('/')[1]):r for r in R_}
SPEC={355667304,355671531,772209894,1553088560,1553088559,1553088558,14280713}
miss=[r['osm'] for r in R_ if int(r['osm'].split('/')[1]) not in T_ and int(r['osm'].split('/')[1]) not in SPEC]; print('not listed',miss,'| no outline on the street',[i for i in T_ if i not in E0])
def ring_(i): q=L.B[way(i)]; q=q[:-1] if np.allclose(q[0],q[-1]) else q; return q
def item(i,at):
    q=ring_(i); f=E0[i]['edges']; ccw_=float(np.cross(q,np.roll(q,-1,0)).sum())>0; n=len(q)
    if not ccw_: q=q[::-1]; f=[(n-2-e)%n for e in f]
    f=sorted(f,key=lambda e:-np.hypot(*(q[(e+1)%n]-q[e]))); m=(q[f[0]]+q[(f[0]+1)%n])/2
    return q,f,m
def rowitems(ids,name):
    c=np.mean([ring_(i).mean(0) for i in ids],0); z0=gz(c); rows=[]
    for i in ids:
        q,f,m=item(i,c); t=dict(T_[i]); t.update(q=r2(q-c),z=round(gz(m)-z0,2),fronts=f); rows.append(t)
    put(SID,*c,dict(id=name,name='',make='insarow',r=13,**E_,skip=[way(i) for i in ids],note='외곽선은 지도, 층수와 겉모습은 사진, 사진이 없는 면은 추정',args=dict(rows=rows,seed=len(name)+int(name.split('-')[-1]))))
open('landmarks.json','r'); _l=[l for l in open('landmarks.json').read().rstrip('\n').split('\n')]; _b=[l.rstrip(',') for l in _l[1:-1] if not json.loads(l.rstrip(','))['id'].startswith('is-row')]; open('landmarks.json','w').write('[\n'+',\n'.join(_b)+'\n]\n')
for side_ in 'EW':
    ids=[int(r['osm'].split('/')[1]) for r in sorted(R_,key=lambda r:r['s0']) if r['side']==side_ and int(r['osm'].split('/')[1]) in T_]
    G=[[]]
    for i in ids:
        w=sum(1 if T_[j].get('shop_') else .3 for j in G[-1]); s=E0[i]['s0']
        if G[-1] and (w>=3.6 or s-E0[G[-1][-1]]['s1']>22): G.append([])
        G[-1].append(i)
    for k,g in enumerate(G): rowitems(g,f'is-row{side_.lower()}-{k}')
# --- the three that stand apart
q,f,m=item(355667304,None); c=q.mean(0); put(SID,*c,dict(id='is-tongin',name='통인가게',make='tonginhouse',r=15,**E_,skip=[way(355667304)],note='외곽선은 지도, 겉모습은 사진, 뒷면은 추정',args=dict(q=r2(q-c),front=f[0],z=round(gz(m)-gz(c),2))))
q,f,m=item(355671531,None); c=q.mean(0); put(SID,*c,dict(id='is-tavern',name='',make='insatavern',r=15,**E_,skip=[way(355671531)],note='외곽선은 지도, 겉모습은 사진, 뒷면은 추정',args=dict(q=r2(q-c),front=f[0],z=round(gz(m)-gz(c),2))))
q,f,m=item(772209894,None); c=q.mean(0); n=len(q); print('hotel',n,f,r2(q-c),[round(float(np.hypot(*(q[(i+1)%n]-q[i]))),1) for i in range(n)])
H_=(q,f,m,c)
E_7=dict(q=r2(H_[0]-H_[3]),front=H_[1][0],sides=[7,8,9,12],z=round(gz(H_[2])-gz(H_[3]),2),yard=[33.2,4.8])
put(SID,*H_[3],dict(id='is-hotel',name='',make='screenhotel',r=20,**E_,skip=[way(772209894)],note='외곽선은 지도, 거리 쪽 겉모습은 사진, 위쪽 호텔 건물의 창은 추정',args=E_7))
# --- pavement: the line of the street with the lie of the ground across it
ST_=[float(v) for v in np.unique(np.r_[L.cum,np.arange(0,L.cum[-1],12.)]) if v<=L.cum[-1]]
allB={o:(q[:-1] if np.allclose(q[0],q[-1]) else q) for o,q in L.B.items()}
def pave(k,a,b,more=()):
    c=L.at((a+b)/2); z0=gz(c); S_=sorted({a,b,*[s for s in ST_ if a<s<b]}); ln=[[*(L.at(s)-c),gz(L.at(s))-z0,gz(L.at(s,8))-z0,gz(L.at(s,-8))-z0] for s in S_]
    near=[q-c for o,q in allB.items() if o!=ring[0] and min(L.along(p)[0] for p in q)<16 and any(a-25<L.along(p)[1]<b+25 for p in q)]
    put(SID,*c,dict(id=f'is-pave-{k}',name='',make='insapaving',r=14,**E_,note='길의 선과 양옆 벽은 지도, 너비와 돌은 사진',args=dict(line=r2(ln),walls=[r2(q) for q in near],more=[r2(np.array(m)-c) for m in more],reach=8.6)))
for k,(a,b) in enumerate(((0,120),(120,250),(250,370),(370,500),(500,float(L.cum[-1])))): pave(k,a,b)
# --- lamps, blocks, arrows, stalls
TH=[]
def th(kind,s,o,turn=0.,**a): p=L.at(s,o); d=L.at(s+.5)-L.at(s-.5); TH.append([kind,float(p[0]),float(p[1]),s,float(np.degrees(np.arctan2(d[1],d[0]))+turn),a])
for i,s in enumerate(np.arange(22,600,27.)): th('lamp',s,3.5 if i%2 else -3.5,45)
for i,s in enumerate(np.arange(12,596,11.5)):
    o=(3.4,-3.5,3.6,-3.4)[i%4]
    if any(abs(s-t[3])<1.6 and t[0]=='lamp' for t in TH): s+=2.6
    th('tub' if i%6==4 else 'block',s,o,90 if i%3==0 and 0 else 0)
for s,o,t,tx in((132,4.6,90,'인사동길'),(47,-5.5,-90,'인사동길'),(180,-6.4,-90,'인사동길'),(301,4.6,90,'인사동길'),(369,-5.2,-90,'인사동길'),(398,5.4,90,'인사동길'),(450,5.6,90,'인사동길')): th('sign',s,o,t)
for s,o,m,p,st in((70,5.6,'awninggreen','sweet',None),(106,5.4,'awninggreen','craft',None),(253,5.0,'awninggreen','sweet',None),(340,-3.6 if 0 else 4.2,'discream','sweet','postred'),(400,-5.4,'postgreen','sweet','edgewhite'),(445,5.,'awninggreen','craft',None),(452,5.1,'tarpblue','sweet',None)): th('stall',s,o,90 if o>0 else -90,mat=m,pal=p,**(dict(stripe=st) if st else {}))
for s,o in((350,-3.2),(192,5.2),(300,-3.6),(430,-5.),(120,-5.4)): th('stand',s,o,20)
for s,o in((88,-6.),(166,6.3),(349,7.6),(410,6.2),(376,2.9+.5),(277,5.5),(308,-3.9 if 0 else -1.2-2.6)): th('scarves',s,o,0)
for s in(1.5,3.):
    for o in(-4,-2.4,2.4,4): th('bollard',s,o)
for j,(a,b) in enumerate(((0,120),(120,250),(250,370),(370,500),(500,640))):
    c=L.at(min((a+b)/2,L.cum[-1])); z0=gz(c); it=[[k,round(x-c[0],2),round(y-c[1],2),round(gz((x,y))-z0+.09,2),round(t,1),*([e] if e else [])] for k,x,y,s,t,e in TH if a<=s<b]
    put(SID,*c,dict(id=f'is-things-{j}',name='',make='insathings',r=9,**E_,note='가로등과 돌 의자의 모양은 사진, 놓인 간격은 일부 추정',args=dict(items=it)))
# --- trees, back lanes, view
WL=[]
for i,(s,o) in enumerate(((187,4.3),(196.5,4.5),(204.5,4.2),(213,4.4),(222,4.2),(231,4.5))): p=L.at(s,o); WL.append(['willow',*[round(float(v),2) for v in p-np.array(AT)],round(gz(p)-gz(AT)+.05,2),i*50,dict(h=[9.6,8.6,10.2,9.2,9.8,8.8][i],seed=i+3)])
put(SID,*AT,dict(id='is-willows',name='',make='insathings',r=15,**E_,note='버드나무의 수와 크기는 사진, 자리는 어림',args=dict(items=WL)))
r_=np.random.default_rng(2); pl=[]
for a,b,o,st,sz in((32,180,4.6,9.5,.80),(36,128,-4.6,9.,.84),(168,200,-4.8,11.,.62),(432,596,5.0,12.5,.62),(438,600,-5.0,12.5,.60)):
    for s in np.arange(a,b,st):
        s+=r_.uniform(-1,1)
        if any(abs(s-t[3])<1.4 and (L.along(np.array(t[1:3]))[2]>0)==(o>0) for t in TH if t[0] in('lamp','stall')): s+=2.4
        p=L.at(s,o); pl.append([round(float(p[0]),1),round(float(p[1]),1),'broadleaved',round(float(sz*r_.uniform(.88,1.1)),2)])
import is_hanok; hk=is_hanok.pick(); Zn=[[[22,6],[100,16],[167,-19],[186,-98],[140,-112],[124,-106],[108,-113],[64,-96]],[[186,-122],[226,-120],[256,-196],[232,-212],[196,-170]]]
reg=dict(name='인사동 골목',origin=json.load(open(f'../../public/dioramas/tours/{SID}.json'))['origin'],style='minga',soil=False,homes=True,village=dict(max=190,share=.8,thatch=0,lite=1),face=-90,modern=[way(355665725),way(555212462)],zones=Zn); dump(reg,'regions/insadong.json')
site=dict(main='is-ssj-front',dist=60,infill=False,hour=11,plant=pl,clear=[]); dump(site,f'sites/{SID}.json'); print('trees',len(pl))
