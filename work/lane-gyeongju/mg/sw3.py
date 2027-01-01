import os
S=os.path.expanduser('~/.cache/msa-diorama/lane-gyeongju')
def ed(p,R):
    s=open(p).read()
    for a,b in R: assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
D='../../src/pages/place/tour3d/diorama/'
ed(D+'palette.ts',[("greypaver: [212, 213, 214],","greypaver: [160, 162, 164],")])
ed('sights.py',[
 ("z=np.full(len(C),at(C).mean()+h); W=.42;","e=np.minimum(np.arange(len(C)),np.arange(len(C))[::-1])*np.linalg.norm(C[1]-C[0])/2.4; e=np.clip(e,0,1); e=e*e*(3-2*e); z=gaussian_filter1d(at(C),4,mode='nearest')+(h+.04)*e-.04; W=.42;"),
 (".uniform(.12,.36)*s*[1,1,1.1],.26*s,'leaf2',r) for v in r.normal(size=(34,3))]",".uniform(.2,.46)*s*[1,1,1.1],.15*s,'leaf2',r) for v in r.normal(size=(90,3))]"),
 ("for z,r,s_ in((1.15,.024,6),(1.0,.011,3),(.14,.011,3)): pipe(E+UP*z,O,N,","for z,r,s_ in((1.15,.024,6),(1.0,.011,3),(.14,.011,3)): pipe((E+UP*z)[:-2],O,N,"),
 ("[rod(g,E[i]+UP*.1,E[i]+UP*1.15,.022,'zincsteel',4) for i in range(0,m,3)]","[rod(g,E[i]+UP*.1,E[i]+UP*1.15,.022,'zincsteel',4) for i in range(1,m-2,3)]"),
 ("for i in range(m-1) for k in(0,.33,.67)]","for i in range(m-3) for k in(0,.33,.67)]")])
ed(S+'/mg/sw_site.py',[
 ("d['clear']=[[-4,-6,30],[-30,10,17],[1,-34,17],[34,4,14],[24,18,10]]; d['pine']=.94; d['trees']=9000; d['grass']=[[-4,-6,36],[36,4,16]]",
  """K=np.load(S+'/mg/sw_K.npy')[:,:2]+O; C=[[8,-3,25],[-8,-8,20],[-31,9,13],[1,-34,13]]
W=[*K[::2],*[p for q in(LineString(v((850,440),(915,300),(970,258),(1180,250),(1420,315),(1700,490),(1800,560),(2000,650))),LineString(v((720,790),(890,975),(960,1000),(1150,940),(1370,720),(1560,580),(1800,570))),LineString(v((690,690),(560,735),(330,790),(110,800),(130,730),(500,470)))) for p in np.array([q.interpolate(t).coords[0] for t in np.arange(0,q.length,5)])]]
for p in W:
    if all(np.hypot(*(p-c[:2]))>max(c[2]-4.6,3.2) for c in C): C.append([round(float(p[0]),1),round(float(p[1]),1),5.4])
d['clear']=C; d['pine']=.94; d['trees']=12000; d['grass']=[[9,-3,23],[-6,-8,18],[26,5,15],[-31,9,11],[1,-33,12]]; d['skip']=['way/1082235576','way/1572430220']
d['scrub']=[[v((735,390),(850,430),(850,520),(760,570),(690,640),(660,560),(690,470)),42,.62,'broadleaved',2.],[v((900,1030),(1090,1010),(1130,1080),(1000,1150),(890,1110)),36,.5,'broadleaved',2.]]"""),
 ("m=np.abs(z['ax'])<=66;","m=np.abs(z['ax'])<=78;"),("==-66","==-78"),("+66)/c","+78)/c"),("G[2:10,2:10]","G[3:11,3:11]"),
 ("(1660,540),(1800,570)],5.2)","(1660,540),(1800,570),(2000,650)],5.2)")])
ed('sights.py',[("shelter=None,z0=-66.,","shelter=None,z0=-78.,")])
