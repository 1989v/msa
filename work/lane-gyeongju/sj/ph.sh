#!/bin/zsh
# ph.sh <out> photos...: pictures from where the photographs were taken, photograph on top
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/sj/$1; shift; mkdir -p $o
PYTHONPATH=. python $S/sj/ph.py $@ | while read w h f job; do n=${job%%=*}; W=$w H=$h FOV=$f $T/shoot-free.sh $o tour-126080 $job </dev/null >/dev/null 2>&1; python -I - $o/$n.jpg $S/sj/v${n#p}.jpg $o/c$n.jpg <<'P'
import sys; from PIL import Image
a,b,out=sys.argv[1:]; r=Image.open(a).convert('RGB'); f=Image.open(b).convert('RGB').resize(r.size); W=Image.new('RGB',(r.size[0]*2+8,r.size[1]),'white'); W.paste(f,(0,0)); W.paste(r,(r.size[0]+8,0)); W.resize((W.size[0]*5//7,W.size[1]*5//7),3).save(out,quality=90); print(out)
P
done
