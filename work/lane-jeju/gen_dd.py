import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from lib import *
import math
sid='tour-125913'; X,Y=-84,-20; TR=-70
main=[(-17.4,-2.8,.5),(-16.2,3.5,2.6),(-14.4,7,4.2),(-12,10.5,5.2),(-9.4,14.5,5.8),(-8.2,13.5,5.8),(-6.9,10.8,5.6),(-5.2,14.8,6.1),(-3.4,17.2,6.5),(-1,16.6,6.6),(1.2,18.6,6.8),(4,18.4,7),(5.8,20.4,7),(7.9,21.4,7),(9.9,20.6,6.8),(11.4,17.4,6.6),(12.6,13,6.4),(14.4,9.4,6.2),(15.8,6.4,6.2,4),(17,5,6.2,8),(23,4.7,5.8,8),(24.6,3.6,4.6,5),(26.6,1.2,3,2.4),(27.6,-2.8,.5)]
north=[(-7.4,-2.8,.4),(-6.2,1.6,2),(-4.6,3.4,3.2),(-2.6,5.4,4.4),(-.6,8.2,4.8),(.8,9.4,4.9),(2.4,8.2,4.8),(3.8,7.6,4.4),(5,4,3.4),(6.4,-2.8,.4)]
south=[(-9.4,-2.8,.4),(-8,2.6,2.6),(-5.6,5.2,4.6),(-3,6.4,5.6),(-.6,7.2,6),(1.4,7.6,6),(2.8,9.6,5.4),(3.7,12,4.8),(4.7,11.4,4.4),(5.8,7,4),(7.2,3,2.6),(8.4,-2.8,.4)]
note='세 바위의 간격과 방향은 촬영 위치가 적힌 위키미디어 사진 세 장의 각도로 구했다. 높이는 강 수위에 따라 15~25 m 로 달라지며 여기서는 가운데 수위로 어림했다. 능선 모양은 사진을 보고 정했다'
put(sid,X,Y,dict(id='dodam',name='도담삼봉',make='blades',z=0,r=60,keep=1,clear=False,turn=-90,note=note,args=dict(seed=11,low='tidekarst',crown=1.5,at=[dict(c=[0,0],turn=TR,line=main),dict(c=[-18,32],turn=TR+12,line=north,lean=-4),dict(c=[1,-39],turn=TR-6,line=south,lean=2)])))
a=math.radians(TR); u=(20.1*math.cos(a),20.1*math.sin(a))
put(sid,X+round(u[0],1),Y+round(u[1],1),dict(id='dodam-pavilion',name='삼도정',make='hall',z=4.6,clear=False,near_=False,turn=TR+180,note='육각 정자라는 것은 기록에 있다. 크기는 사진의 난간 높이로 어림했다',args=dict(spec=dict(w=4.4,d=4.4,nx=1,ny=1,sides=6,roof='moim',col=3.7,floor=1.2,base=.1,over=1.35,front='O',podium=False))))
sys.path.insert(0,os.getcwd()); import land
d=json.load(open(f'../../public/dioramas/tours/{sid}.json')); river=[[[[round(float(x),1),round(float(y),1)] for x,y in land.ring(a['ring'])],-.4,17] for a in d['areas'] if a['kind']=='water']
dump(dict(main='dodam',still=True,floors=river,river=-.4,infill=False,height={'way/988015817':10},view=[-150,-66,8,-83,-25,7.6]),f'sites/{sid}.json')
