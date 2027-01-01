import sys,os; sys.path[:0]=[os.environ['S'],os.environ['S']+'/sc','.']; from t3 import *
C0=np.array([-297.5,-413.]); th=np.radians(138.2 if len(sys.argv)<2 else float(sys.argv[1])); U=np.array([np.cos(th),np.sin(th)]); N=np.array([U[1],-U[0]])   # N outward
def pl(uv,out,off=o):
    """where the ray of a picture point meets the upright plane out metres in front of the wall: x along the wall, height"""
    a=z_(uv,0.,off); c=p[:3]; d=a-c; t=(out-(c[:2]-C0)@N)/(d[:2]@N); q=c+d*t; return round(float((q[:2]-C0)@U),1),round(float(q[2]),1)
def loc(q): d=np.asarray(q)[:2]-C0; return round(float(d@U),1),round(float(d@N),1)
if __name__=='__main__':
    print('N',N.round(3),'bearing',np.degrees(np.arctan2(N[1],N[0])).round(1))
    for n,uv in dict(foot_l=(583,832),top_l=(548,475),foot_r=(1262,640),top_r=(1268,350),black_r_top=(1430,385),black_r_foot=(1420,610)).items(): print(n,pl(uv,0))
    for out in(1.5,3.,4.5): print('box out',out,{n:pl(uv,out) for n,uv in dict(tl=(1478,398),bl=(1478,540),tr=(1858,318),br=(1855,440),hl=(1492,440),hl2=(1492,497),hr=(1805,375),hr2=(1805,432)).items()})
    for out in(2.,4.,6.): print('portal out',out,{n:pl(uv,out) for n,uv in dict(l=(1505,605),r=(1660,570),tl=(1515,540),tr=(1672,505)).items()})
    for z in(26,27,28): print('canopy z',z,[loc(z_(uv,z)) for uv in((1162,350),(1795,255),(1565,212),(1695,245),(1215,358),(1750,265))])
    for z in(24,25): print('roof z',z,dict(bigL=loc(z_((903,290),z)),bigF=loc(z_((1075,370),z)),bigR=loc(z_((1500,280),z)),small=[loc(z_(uv,z)) for uv in((335,320),(490,400),(728,372),(360,350),(490,520))],sky=[loc(z_(uv,z)) for uv in((668,262),(740,290),(905,245),(822,280))]))
    for z in(22,23): print('rear foot z',z,[loc(z_(uv,z)) for uv in((200,170),(243,250),(385,248),(410,255),(785,205),(1190,165),(1220,80))])
    for z in(28,29): print('rear top z',z,[loc(z_(uv,z)) for uv in((265,68),(385,145),(785,110),(1190,68),(1000,50),(548,30))])
    print('ret wall',[loc(z_(uv,11.8)) for uv in((612,905),(1400,780),(1995,620),(380,925),(110,990))],[loc(z_(uv,z)) for uv,z in(((1000,1040),5),((1995,700),8),((1700,760),8))])
    print('rock base front',[pl(uv,5.) for uv in((805,690),(1345,590),(1240,560),(860,655))], 'steps',[loc(z_(uv,z)) for uv,z in(((350,790),12),((305,660),17),((215,415),21),((240,290),23.5),((185,185),28))])
    print('P1 legs',[loc(z_(uv,18,np.array([2500,350]))) for uv in((435,1117),(612,1085),(240,915))])
