#!/bin/zsh
# ph.sh <out> photos...: pictures from where the photographs were taken, cut to the same frame, photograph on the left
. ~/.cache/msa-diorama/lane-gyeongju.sh; o=$S/hb/$1; shift; mkdir -p $o
K=${K-1500} PYTHONPATH=. python $S/hb/ph.py $@ | while read w h f ox oy cw ch job; do n=${job%%=*}; W=$w H=$h FOV=$f $T/shoot-free.sh $o tour-126081 $job </dev/null >/dev/null 2>&1; python - $o/$n.jpg $ox $oy $cw $ch $S/hb/o/${n#p}.jpg $S/hb/o/L${n#p}.jpg $o/c$n.jpg <<'P'
import sys,os; from PIL import Image
a,ox,oy,w,h,p,q,out=sys.argv[1:]; ox,oy,w,h=map(int,(ox,oy,w,h)); r=Image.open(a); r=r.crop((ox,oy,ox+w,oy+h)); f=Image.open(q if os.path.exists(q) else p).convert('RGB').resize((w,h)); W=Image.new('RGB',(w,h*2+8),'white'); W.paste(f,(0,0)); W.paste(r,(0,h+8)); W.save(out,quality=90); print(out,W.size)
P
done
