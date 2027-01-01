import os
p=os.path.expandvars('$S/gen_bj.py'); s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(a[:80],s.count(a)); s=s.replace(a,b)
r("fine=lambda e:np.hypot(e[0]-TX,e[1]-TY)<FINE;","""for _ in range(4000):   # the wood round the old tree and round the place it is first seen from
    c=np.array([TX,TY])+rg.uniform(-46,46,2)
    if min(np.hypot(*(c-[TX,TY])),np.hypot(*(c-EYE)))>42 or np.hypot(*(c-[TX,TY]))<15 or np.hypot(*(c-EYE))<8 or L.distance(Point(c))<3.7 or LB.distance(Point(c))<4 or sight.distance(Point(c))<8.5 or any(np.hypot(c[0]-e[0],c[1]-e[1])<8.2 for e in E): continue
    E.append([round(float(c[0]),1),round(float(c[1]),1),round(float(rg.uniform(9.5,13)),1),round(float(rg.random()*6.28),2)])
fine=lambda e:min(np.hypot(e[0]-TX,e[1]-TY),np.hypot(e[0]-EYE[0],e[1]-EYE[1]))<30;""")
r("gap=unary_union([Point(TX,TY).buffer(13),","gap=unary_union([Point(TX,TY).buffer(42),Point(EYE).buffer(40),")
r("+PATH+[[TX,TY,12.5]]+","+PATH+[[TX,TY,42],[round(float(EYE[0]),1),round(float(EYE[1]),1),40]]+")
open(p,'w').write(s)
