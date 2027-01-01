import sys,os,time; import square as Q; from look import *
s,fc=Q.admiral(); m=Q.cast(s,'bronze',76000); m.merge(Q.cast(fc,'bronze',9000)); L=Look(m,None); sun=(-.35,-.8,.7)
strip([L.shot((-4,-60,-9),(-.15,0,3.2),7.2,(720,1000),sun),L.shot((-30,-46,-6),(-.2,0,3.3),7.6,(720,1000),sun),L.shot((12,50,-8),(-.1,0,3.2),7.6,(720,1000),(.3,.6,.7)),L.shot((-1.5,-13,5.4),(-.2,0,4.7),12,(720,1000),sun)],os.environ['S']+'/ck.jpg')
