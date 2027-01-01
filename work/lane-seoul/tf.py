import os; import square as Q; from look import *
S=os.environ['S']; m=Q.M(); m.merge(Q.cast(Q.crowned(),'warmbronze',14000),Q.T((0,0,5.70-5.545*1.33),s=(1.10,1.06,1.33))); L=Look(m,None); sun=(-.5,-.75,.65)
ph=Image.open(S+'/ref/gw/k5.jpg').convert('RGB').crop((440,170,530,290)).resize((750,1000),3); ph2=Image.open(S+'/ref/gw/mh/2014122-04.jpg').convert('RGB').crop((620,145,720,270)).resize((800,1000),3)
strip([ph,L.shot((0,-18,3.6),(0,0,5.55),7.6,(750,1000),sun),ph2,L.shot((-9,-13,3.5),(0,0,5.55),7.6,(750,1000),sun),L.shot((7,-13,3.5),(0,0,5.55),7.6,(750,1000),sun)],S+'/ck.jpg')
a=Q.M(); Q.quad(a,Q.E4,(-1,.03,-1),(1,.03,-1),(1,.03,1),(-1,.03,1),'warmbronze'); Q.dragon(a,lambda x,y,h:np.stack(np.broadcast_arrays(np.asarray(x,float),.03-np.asarray(h,float),np.asarray(y,float)),-1),.95,.95,.05,'warmbronze',4,22,1.5); b=Q.relief(.74,.66,'warmbronze',seed=3,clouds=7)
strip([Look(a,None).shot((0,-8,0),(0,0,0),15,(1000,1000),(-.6,-.5,.6)),Look(b,None).shot((0,-3,.33),(0,0,.33),15,(1000,1000),(-.6,-.5,.6))],S+'/ck2.jpg')
