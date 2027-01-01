import sys,os; S=os.environ['S']; sys.path[:0]=[S+'/sc',S]; import ov; from ov import *
B={b['osm']:np.array(b['ring']).reshape(-1,2)*[1,-1] for b in SS['buildings']}; A={a['osm']:np.array(a['ring']).reshape(-1,2)*[1,-1] for a in SS['areas']}
print({k:v.mean(0).round().tolist() for k,v in B.items() if np.hypot(*(v.mean(0)-[-350,-540]))<90})
C={12:(255,0,0),15:(255,255,0),18:(0,255,0),21:(0,255,255),24:(0,0,255)}
for z,c in C.items():
    for k in('way/1019614840','way/1019614779','way/1019614842'):
        q=B.get(k,A.get(k)); q is not None and pl(np.r_[q,q[:1]],z,c,2)
    pl(dense(way('97801347')),z,c,2); pl(dense(way('1019613615')),z,c,2); pl(dense(way('1019613617')),z,c,2)
cv2.imwrite(S+'/sc/ov4.jpg',ov.im[750:1500,0:1400])
for uv in((905,880),(880,840),(770,790),(700,735)):
    for a,b in zip(way('97801347')[:-1],way('97801347')[1:]):
        L=np.hypot(*(b-a)); t,z,q=on_line(p,uv,a,(b-a)/L,WH)
        if -5<t<L+60: print(uv,round(t,1),round(z,1),q[:2])
