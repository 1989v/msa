import sys,os; S=os.environ['S']; sys.path[:0]=[S+'/sc',S]; from ov import *
o=np.array([-408.1,-434.3]); th=np.radians(46+90); X=np.array([np.cos(th),np.sin(th)]); Y=np.array([np.cos(th+np.pi/2),np.sin(th+np.pi/2)]); w=lambda x,y,z:(*(o+X*x+Y*y),28.5+z); P2=lambda q:proj(p,q,WH).round().tolist()[0]
for n,q,uv in(('left front',(-7.2,-22.9,8.9),(1736,789)),('left rear',(-7.2,31,8.9),(1521,756)),('apex front',(0,-22.9,11.1),None),('right front',(8.5,-22,9.9),(1918,774)),('T head',(0,-27.6,7.6),(1905,820)),('T foot',(0,-27.6,0),(1905,935))):
    print(n,'model',P2(w(*q)),'photo',uv)
for z in(36,37.4,39,41): a=at_z(p,(1736,789),z,WH)[:2]; b=at_z(p,(1521,756),z,WH)[:2]; print(z,a.round(1),b.round(1),'len',np.hypot(*(b-a)).round(1),'bearing of front',np.degrees(np.arctan2(*(a-b)[::-1])).round(1))
for z in(26,28.5,31): print('T foot',z,at_z(p,(1905,935),z,WH)[:2].round(1))
