import os
p=os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py'); s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("RISE=[[190,-215,120,13],[-308,-342,46,24]]","RISE=[[190,-215,120,13],[-308,-342,46,24],[-262,-366,44,17]]")
one("hol=np.max([cave(-222,-322,22,30),cave(-62,-385,34,30)","hol=np.max([cave(-222,-326,32,31),cave(-58,-388,44,34)")
one("op=np.max([cave(-222,-322,22,.70),cave(-62,-385,34,.74)","BIG=np.max([cave(-222,-326,34,1.),cave(-58,-388,46,1.)],0); op=np.max([cave(-222,-326,32,.88),cave(-58,-388,44,.86)")
one("h0=np.array(rel.at(*(f+n*26).T))-sea; ROCK=16+2.4*np.sin(u_/39.)+1.6*np.sin(u_/17.+1)","h0=np.array(rel.at(*(f+n*26).T))-sea; BARE=np.clip(1.25*np.exp(-((u_-1110)/330.)**6),0,1)*(f[:,1]<-250); BARE=gaussian_filter1d(np.where((f[:,0]>-45)&(f[:,1]>-470)&(f[:,0]<40),.55,BARE),8); ROCK=16+15*BARE+2.4*np.sin(u_/39.)+1.6*np.sin(u_/17.+1)")
one("mt=gaussian_filter1d(mt,3)\n","mt=gaussian_filter1d(mt,3); mt=mt*(1-BIG)+.07*BIG\n")
one("fo=gaussian_filter1d(fo,4); FL=LineString(f)","fo=np.maximum(fo,30*BARE); fo=gaussian_filter1d(fo,4); fo=fo*(1-BIG)+4.*BIG; FL=LineString(f)")
one("bk=18+20*np.clip(hol/12,0,1)","bk=18+24*np.clip(hol/12,0,1)")
one("bed=1.9,dip=.035,mat='tuffbed'","bed=1.15,dip=.035,tilt=[.09,-.285],bare=(9+ROCK*np.clip(BARE,.25,1)*(1-BIG)+30*BIG)[k].round(1).tolist(),rust=[[262,212,62,15],[222,262,52,14],[288,168,46,20]],mat='tuffbed'")
one("rows=25,","rows=36,")
# the outer rocks, the heap in the east bay and the shelf under the middle headland
one("put(sid,192,-156,dict(id='udo-light'","""h_=lambda P:[[x,y,round(sea+v,2)] for x,y,v in P]
put(sid,0,0,dict(id='udo-heap',name='',make='talus',z=0,r=40,keep=1,clear=False,note='동쪽 만 안의 풀 덮인 무더기와 바위 부스러기. 너비와 높이는 사진을 보고 추정',args=dict(ring=[[-77,-384],[-82,-400],[-79,-418],[-71,-434],[-66,-452],[-60,-470],[-46,-472],[-30,-462],[-18,-446],[-8,-420],[-4,-392],[-8,-372],[-26,-356],[-48,-354],[-68,-366]],tops=h_([(-79,-386,-.8),(-83,-402,-1.),(-80,-420,-1.),(-71,-437,-1.),(-66,-455,-1.),(-60,-470,-1.),(-60,-395,8),(-56,-416,7),(-50,-436,8),(-44,-455,10),(-40,-396,18),(-34,-418,17),(-28,-440,18),(-24,-380,25),(-12,-400,27),(-14,-430,24),(-40,-366,20),(-62,-372,9)]),cell=2.,turf=round(sea+8.5,2),rough=.55,gloom=[[-30,-364,34],[-66,-372,22]],blocks=[[[[-84,-384],[-86,-420],[-74,-440],[-62,-474],[-48,-470],[-44,-430],[-50,-392]],230,.7,3.6,round(sea+10,1)],[[[-52,-470],[-58,-440],[-30,-432],[-22,-462]],16,2.6,6.5,round(sea+20,1)],[[[-50,-440],[-50,-390],[-14,-380],[-14,-436]],26,.6,2.2,round(sea+30,1)]],seed=9)))
ml=[i for i in range(len(f)) if -206<f[i,0]<-118 and f[i,1]<-400]; ml=ml[::3]; inn=[(f[i]+n[i]*5).round(1).tolist() for i in ml]; out=[(f[i]-n[i]*(4.5+2.5*np.sin(i*.35))).round(1).tolist() for i in ml]
put(sid,0,0,dict(id='udo-shelf',name='',make='talus',z=0,r=40,keep=1,clear=False,note='가운데 곶 밑의 너럭바위와 동남쪽으로 뻗은 바위 줄기. 외곽은 지도의 해안선, 높이는 추정',args=dict(ring=out+[[-122,-452],[-118,-464],[-112,-475],[-108,-470],[-108,-455],[-107,-440],[-103,-424],[-98,-412]]+inn[::-1],tops=h_([(*p,-.3) for p in out]+[(*p,5.2) for p in inn]+[(-122,-453,-.2),(-112,-476,-.3),(-107,-470,-.3),(-106,-455,-.2),(-103,-440,-.2),(-97,-420,0),(-115,-462,2.0),(-114,-450,3.6),(-115,-438,5.6),(-110,-426,6.5)]),cell=1.7,rough=.34,blocks=[[out+inn[::-1],30,.5,2.,round(sea+4,1)]],seed=4)))
put(sid,192,-156,dict(id='udo-light'""")
one("LAND=Polygon(c).buffer(0) if False else hull.buffer(-22)","LAND=hull.buffer(-22).difference(Polygon([(-75,-600),(-75,-250),(60,-235),(185,-215),(400,-215),(400,-600)]))")
one("m_=(f[:,0]>-420)&(f[:,0]<400); brow=","m_=(f[:,0]>-420)&(f[:,0]<400)&~((f[:,0]>-84)&(f[:,1]<-215)); brow_=lambda m_:")
one("[m_][::-1]].round(1)[::4].tolist()\nfrom shapely","[m_][::-1]].round(1)[::4].tolist(); w1=m_&(f[:,1]<-215); w2=m_&(f[:,1]>=-215)&(f[:,0]>0); brow,brow2=brow_(w1),brow_(w2)\nfrom shapely")
one("[[brow,5200,.26,'broadleaved',9],","[[brow,2100,.26,'broadleaved',9],[brow2,2300,.26,'broadleaved',9],")
one("view=[-150,-660,sea+185,-60,-300,sea+45]","view=[-235,-585,sea+111,-235+268*np.sin(np.radians(27)),-585+268*np.cos(np.radians(27)),sea],deep=dict(z=round(sea,2),shoals=[[305,262,80,.95],[335,150,64,.8],[318,70,40,.6]])")
one("reef=rocks,","reef=[r_ for r_ in rocks if not(-245<np.mean(r_,0)[0]<-60 and -490<np.mean(r_,0)[1]<-370)],")
open(p,'w').write(s)
