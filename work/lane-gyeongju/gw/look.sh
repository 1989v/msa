#!/bin/zsh
# look.sh <out>: pictures only, in the frames of the two photographs, and the crops next to them
. ~/.cache/msa-diorama/lane-gyeongju.sh; export PYTHONPATH=.; o=$1; mkdir -p $S/gw/$o
W=1126 H=1500 FOV=46.2 $T/shoot.sh $S/gw/$o tour-2723688 $(python $S/gw/cam.py | grep ^p088) | grep -v nodes
W=1500 H=999 FOV=46 $T/shoot.sh $S/gw/$o tour-2723688 $(python $S/gw/cam.py | grep ^p002) | grep -v nodes
python - $o <<'P'
from PIL import Image; import os,sys
d=os.environ['S']+'/gw/'; o=sys.argv[1]; I=[]
for v,p in(('v1','p088'),('v3','p002')):
    b=Image.open(f'{d}{o}/{p}.jpg').convert('RGB'); a=Image.open(f'{d}{v}.jpg').convert('RGB').resize(b.size); k=900/b.width; a,b=[i.resize((900,int(i.height*k)),3) for i in(a,b)]; x=Image.new('RGB',(1806,a.height),'white'); x.paste(a,(0,0)); x.paste(b,(906,0)); I.append(x)
W=Image.new('RGB',(1806,sum(i.height for i in I)+6),'white'); W.paste(I[0],(0,0)); W.paste(I[1],(0,I[0].height+6)); W.save(f'{d}{o}/look.jpg',quality=90)
P
