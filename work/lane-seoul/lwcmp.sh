#!/bin/bash
# exact-camera pairs with the two photos whose cameras were solved, and the hero view. The targets lie well inside the town: the sun's shadows are drawn round the target. lwcmp.sh [b]
. ~/.cache/msa-diorama/lane-seoul.sh; export ABS=1
W=2846 H=1366 $S/lw.sh $S/after/lwa $1 lvl=-150.187,-610.443,97.205,-189.727,-212.403,97.205:1:${HL:-10}:83.690 2>&1 | tail -2
W=3288 H=1500 $S/lw.sh $S/after/lwb b p1=277.466,341.457,72.714,262.948,-8.242,72.714:1:${HP:-15}:67.127 | tail -1
python - <<'P'
from PIL import Image
A='~/.cache/msa-diorama/lane-seoul/after/'; R=A+'../ref/lw/'
a=Image.open(A+'lwa/lvl.jpg').crop((926,0,2846,1280)); p=Image.open(R+'w_Lotte_World_day_view_2_jpg.jpg').convert('RGB'); z=Image.new('RGB',(1920,2570)); z.paste(p.resize((1920,1280),3),(0,0)); z.paste(a,(0,1290)); z.save(A+'q7.jpg',quality=92)
c=(1260,1380,2460,1680); z=Image.new('RGB',(1680,850)); z.paste(p.crop(c).resize((1680,420),3),(0,0)); z.paste(a.resize((3840,2560),3).crop(c).resize((1680,420),3),(0,430)); z.save(A+'q15.jpg',quality=92)
b=Image.open(A+'lwb/p1.jpg').crop((1388,203,3288,1500)); p=Image.open(R+'m_Lotte-World-Retail_P1-2160x1475.webp').convert('RGB').resize((1900,1297),3); z=Image.new('RGB',(1900,2604)); z.paste(p,(0,0)); z.paste(b,(0,1307)); z.save(A+'q8.jpg',quality=92)
P
