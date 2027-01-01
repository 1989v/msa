import sys,os,time; import square as Q; from look import *
s,fc=Q.admiral(.024); m=Q.cast(s,'bronze',80000); m.merge(Q.cast(fc,'bronze',9000)); L=Look(m,None)
S=os.environ['S']; ph=Image.open(S+'/ref/gw/mh/2014122-00.jpg').convert('RGB').crop((520,40,690,285)).resize((680,980),3)
# the camera of the photo: level picture plane, low eye, 40 m off
eye=np.array([-1.0,-40.,-9.4]); r=L.shot(eye,(0.05,0,3.2),2*np.degrees(np.arctan(980/2/ (4*34.5) /42.)),(680,980),(-.55,-.7,.6))
ph2=Image.open(S+'/ref/gw/y6.jpg').convert('RGB').crop((415,270,600,560)).resize((640,1003),3)
r2=L.shot((9,34,-9.5),(-.1,0,3.1),11.5,(640,1003),(.6,-.2,.75))
strip([ph,r,ph2,r2],S+'/ck.jpg')
