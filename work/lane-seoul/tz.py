import os,pickle; import square as Q; from look import *
s,fc=Q.admiral(); m=Q.cast(s,'bronze',76000); m.merge(Q.cast(fc,'bronze',9000)); L=Look(m,None); sun=(-.35,-.8,.7)
strip([L.shot((-1.5,-14,3.0),(-.2,0,3.3),11,(900,900),sun),L.shot((-1.5,-14,4.6),(-.2,0,1.2),13,(900,900),sun),L.shot((4,14,4.6),(-.1,0,3.6),14,(900,900),(.3,.6,.7))],os.environ['S']+'/ck.jpg')
