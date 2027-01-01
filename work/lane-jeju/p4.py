import os
p=os.path.expandvars('$S/gen_bj.py'); s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(a[:80],s.count(a)); s=s.replace(a,b)
r("    a=np.radians(a); E.append([round(TX+rr*np.cos(a),1),round(TY+rr*np.sin(a),1),round(float(rg.uniform(10.5,13)),1),round(float(rg.random()*6.28),2)])\nF=","    a=np.radians(a); c=np.array([TX+rr*np.cos(a),TY+rr*np.sin(a)]); LB.distance(Point(c))<4.2 or E.append([round(c[0],1),round(c[1],1),round(float(rg.uniform(10.5,13)),1),round(float(rg.random()*6.28),2)])\nF=")
r("""for u,far in((3.9,False),(9.,False),(14.5,True)):   # rows along both sides of the walk, loose ones farther off
    for side_ in(-1,1):
        for s in np.arange(rg.uniform(0,6),S_,8.6 if not far else 10.5):
            q0=np.array(L.interpolate(s).coords[0]); q=np.array(L.interpolate(min(s+1,S_)).coords[0])-q0;""","""for K_,u,reach in((LB,4.2,NEAR),(LB,9.5,NEAR),(L,3.9,NEAR),(L,9.,NEAR),(L,14.5,95.)):   # rows along both sides of the walks
    for side_ in(-1,1):
        for s in np.arange(rg.uniform(0,6),K_.length,8.6):
            q0=np.array(K_.interpolate(s).coords[0]); q=np.array(K_.interpolate(min(s+1,K_.length)).coords[0])-q0;""")
r("if np.hypot(*(c-[TX,TY]))>NEAR","if np.hypot(*(c-[TX,TY]))>reach")
r("LineString(way[B]).buffer(7)]","LineString(way[B]).buffer(17)]")
r("L.buffer(17),","L.buffer(15.5),")
r("17] for q in(np.array(L.interpolate(t).coords[0]) for t in np.arange(0,S_,11))","16] for q in(np.array(K_.interpolate(t).coords[0]) for K_ in(LB,L) for t in np.arange(0,K_.length,10))")
open(p,'w').write(s)
