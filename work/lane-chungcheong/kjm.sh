. ~/.cache/msa-diorama/lane-chungcheong.sh; export PYTHONPATH=.:$PYTHONPATH:$S; export QWH=1000,640
python $S/quick.py "seastacks:bangpomole" $S/q/kj1/m1.jpg a=-420,140,60,-280,300,5 b=-360,200,16,-320,252,9 2>&1 | tail -2; python $S/quick.py "seastacks:rustarch" $S/q/kj1/m2.jpg a=10,-60,8,0,0,11 b=-45,-30,14,0,0,11 2>&1 | tail -2; python $S/quick.py "seastacks:seaside" $S/q/kj1/m3.jpg a=60,60,50,180,90,5 b=150,120,40,230,220,5 2>&1 | tail -2; python $S/quick.py "seastacks:bangpo" $S/q/kj1/m4.jpg a=170,200,50,240,360,5 b=200,-60,40,235,-10,5 2>&1 | tail -2; python $S/quick.py "seastacks:farreef" $S/q/kj1/m5.jpg a=170,-60,50,0,0,0 b=90,-50,12,0,0,4 2>&1 | tail -2; python3 -c "
from PIL import Image; import os
S=os.environ['S']+'/q/kj1/'; o=Image.new('RGB',(1375,2200))
for k in range(5): i=Image.open(S+f'm{k+1}.jpg'); i=i.resize((1375,440)); o.paste(i,(0,440*k))
o.save(S+'m.jpg',quality=90)"
