#!/bin/zsh
# zoom.sh <out>: the wood and the rest house enlarged, photograph left, model right, with the brightness of the wood in six steps
. ~/.cache/msa-diorama/lane-gyeongju.sh
python - $1 <<'P'
from PIL import Image; import os,sys,numpy as np
d=os.environ['S']+'/gw/'; o=sys.argv[1]; a=Image.open(d+'v1.jpg').convert('RGB'); b=Image.open(f'{d}{o}/p088.jpg').convert('RGB'); a=a.resize(b.size,3); w,h=b.size
B=[((.03,.02,.43,.20),(.03,.02,.43,.20)),((.10,.53,.52,.76),(.17,.50,.52,.69))]; I=[]
for p,q in B:
    c=[i.crop((int(r[0]*w),int(r[1]*h),int(r[2]*w),int(r[3]*h))) for i,r in((a,p),(b,q))]; c=[i.resize((900,int(i.height*900/i.width)),3) for i in c]; H=min(i.height for i in c); x=Image.new('RGB',(1806,H),'white'); x.paste(c[0],(0,0)); x.paste(c[1],(906,0)); I.append(x)
W=Image.new('RGB',(1806,I[0].height+I[1].height+6),'white'); W.paste(I[0],(0,0)); W.paste(I[1],(0,I[0].height+6)); W.save(f'{d}{o}/zoom.jpg',quality=92)
for n,i,r in(('photo',a,B[0][0]),('model',b,B[0][1])):
    q=np.asarray(i.crop((int(r[0]*w),int(r[1]*h),int((r[2]-.06)*w),int((r[3]-.04)*h)))).reshape(-1,3).astype(float); k=np.argsort(q.sum(1)); print(n,q.mean(0).round().tolist(),[q[k[int(len(k)*s):int(len(k)*t)]].mean(0).round().tolist() for s,t in((0,.1),(.1,.3),(.3,.5),(.5,.7),(.7,.9),(.9,1))])
P
