import io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.environ['S']+'/xs/cam2.py').read()); p1=fit('p1',1024,592,P1,[-700,-500,230,np.arctan2(500,700),-.05,900],None); p26=fx('26',5664,4248,P26,[-1500,-500,.3,.05],5,4700); p18=fx('18',4032,3024,P18,[-700,-250,.1,.1],4,3100)
h26=lambda n,xy,y:print('26',n,height(p26,5664,4248,xy,f26(0,y)[1])); h18=lambda n,xy,y:print('18',n,height(p18,4032,3024,xy,f18(0,y)[1])); h1=lambda n,xy,y:print('p1',n,height(p1,1024,592,xy,f1(0,y)[1]))
a=L['1']; A=L['2']; B=L['3']
print('LMT'); 
for h,v in((h26,dict(arcL=137,arcLband=190,step=462,ledge=157,ladder=232,eprong=125,esh=187,hotT=1107,hotB=1245,pod=1340)),(h18,dict(arcL=92,arcLband=143,step=420,ledge=140,ladder=205,eprong=117,hotT=1110,hotB=1262)),(h1,dict(arcL=102,arcLband=152,step=400,ladder=208,eprong=110,hotT=962,hotB=1075,finbase=1140))):
    q=dict(arcL=a[42],arcLband=a[42],step=a[40],ledge=a[48],ladder=a[2],eprong=a[11],esh=a[13],hotT=a[42],hotB=a[42],pod=a[2],finbase=a[3])
    for n_,y in v.items(): h(n_,q[n_],y)
print('A'); 
for h,v in((h26,dict(L=345,Lb=388,inner=337,endlow=325,endlowb=400,finb=372,helipad=315)),(h18,dict(L=125,Lb=175,inner=152,endlow=175,helipad=122)),(h1,dict(L=297,Lb=350,inner=292,endlow=342))):
    q=dict(L=A[20],Lb=A[20],inner=A[22],endlow=A[0],endlowb=A[0],finb=A[5],helipad=A.mean(0))
    for n_,y in v.items(): h(n_,q[n_],y)
print('B'); 
for h,v in((h26,dict(L=385,Lb=410,inner=380,endlow=370,endlowb=432,finb=402)),(h18,dict(L=262,Lb=290,inner=278,endlow=310)),(h1,dict(L=322,Lb=355,inner=322,endlow=352))):
    q=dict(L=B[20],Lb=B[20],inner=B[23],endlow=B[0],endlowb=B[0],finb=B[5])
    for n_,y in v.items(): h(n_,q[n_],y)
