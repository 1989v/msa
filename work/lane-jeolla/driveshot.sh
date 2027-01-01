#!/bin/zsh
# drive photographs beside the model: driveshot.sh <out>
. ~/.cache/msa-diorama/lane-jeolla.sh; o=$1; export FOV W H; j=($(cat $S/drivejobs.txt)); w=(); b=()
for q in $j; do case $q in bird=*) b+=($q);; *) w+=($q);; esac; done
FOV=44.9 W=1280 H=720 $T/shoot-free.sh $o tour-127916 $w >/dev/null 2>&1; FOV=23.3 W=1280 H=720 $T/shoot-free.sh $o tour-127916 $b >/dev/null 2>&1
python - $o <<'P'
import sys,os
from PIL import Image
o=sys.argv[1]; S=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/ref-cn/'); R=[('63','dgate'),('14','avenue'),('24','entry'),('71','bird'),('30','table')]; W=900; H=506; I=Image.new('RGB',(2*W,H*len(R)))
for i,(a,b) in enumerate(R):
    for k,f in((0,f'{S}{a}.jpg'),(1,f'{o}/{b}.jpg')):
        if os.path.exists(f): I.paste(Image.open(f).convert('RGB').resize((W,H)),(k*W,i*H))
I.save(o+'/d.jpg',quality=90)
P
