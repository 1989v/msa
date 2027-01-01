#!/bin/bash
# gold towers: photo left, model right, with mean colours. goldcmp.sh [b]
. ~/.cache/msa-diorama/lane-seoul.sh; export ABS=1
W=2846 H=1366 perl -e 'alarm 560; exec @ARGV' bash $S/lw.sh $S/after/lwa $1 lvl=-150.187,-610.443,97.205,-189.727,-212.403,97.205:1:10:83.690 2>&1 | tail -2
python - <<'P'
from PIL import Image; import numpy as np
A='~/.cache/msa-diorama/lane-seoul/after/'
a=Image.open(A+'lwa/lvl.jpg').crop((926,0,2846,1280)).resize((3840,2560),3); p=Image.open(A+'../ref/lw/w_Lotte_World_day_view_2_jpg.jpg').convert('RGB')
c=(950,1270,1310,1620); z=Image.new('RGB',(1810,875)); z.paste(p.crop(c).resize((900,875),3),(0,0)); z.paste(a.crop(c).resize((900,875),3),(910,0)); z.save(A+'gold.jpg',quality=92)
for n,b,m in(('left',(975,1385,1091,1480),(1021,1375,1123,1470)),('right',(1160,1385,1283,1480),(1180,1375,1293,1470)),('left lit face',(1008,1374,1038,1510),(1052,1358,1078,1486)),('left shaded face',(986,1374,1002,1510),(1023,1358,1046,1486)),('right lit face',(1201,1370,1226,1510),(1206,1410,1243,1500)),('right shaded face',(1174,1370,1196,1510),(1181,1410,1198,1500)),('base',(1046,1538,1090,1574),(1084,1500,1156,1546))): print(f'{n:18}',*(np.array(i.crop(c)).reshape(-1,3).mean(0).round().astype(int) for i,c in((p,b),(a,m))))
P
