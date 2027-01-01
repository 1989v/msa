. ~/.cache/msa-diorama/lane-chungcheong.sh; export PYTHONPATH=.:$PYTHONPATH:$S; QWH=1000,800 python $S/quick.py "seastacks:halmi" $S/q/kj1/h1.jpg e=-20,40,8,-97,8,12,20 n=-120,90,6,-98,8,10,22 2>&1 | tail -5;  QWH=1000,800 python $S/quick.py "seastacks:harabi" $S/q/kj1/b1.jpg e=-110,75,6,-220,58,16,34 s=-190,-60,8,-223,58,14,34 2>&1 | tail -5; python3 -c "
from PIL import Image; import os
S=os.environ['S']+'/q/kj1/'; a,b=Image.open(S+'h1.jpg'),Image.open(S+'b1.jpg'); o=Image.new('RGB',(2000,1600)); o.paste(a,(0,0)); o.paste(b,(0,800)); o.save(S+'hb.jpg',quality=90)"
