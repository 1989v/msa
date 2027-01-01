. ~/.cache/msa-diorama/lane-chungcheong.sh; export PYTHONPATH=.:$PYTHONPATH:$S; QWH=1000,800 python $S/quick.py "seastacks:halmi" $S/q/kj1/h1.jpg e=78,33,8,1,1,12,20 n=-22,83,6,0,1,10,22 2>&1 | tail -5;  QWH=1000,800 python $S/quick.py "seastacks:harabi" $S/q/kj1/b1.jpg e=113,17,6,3,0,16,30 s=33,-118,8,0,0,14,30 2>&1 | tail -5; python3 -c "
from PIL import Image; import os
S=os.environ['S']+'/q/kj1/'; a,b=Image.open(S+'h1.jpg'),Image.open(S+'b1.jpg'); o=Image.new('RGB',(2000,1600)); o.paste(a,(0,0)); o.paste(b,(0,800)); o.save(S+'hb.jpg',quality=90)"
