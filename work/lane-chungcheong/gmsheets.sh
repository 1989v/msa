# gmsheets.sh <out dir under q>: the sheets that are shown, photograph on the left
cd $S; R=ref/gm; Q=q/$1; cp -n q/gm9/r_*.jpg $Q/
W=1800 H=1100 FOV=30 $T/shoot-free.sh $S/$Q tour-132183 "tope=!112.5,11,285,112.5,11.5,0" >/dev/null
python pair.py $Q/photo_vs_model.jpg $R/m/78.jpg=$Q/p78.jpg $R/m/77.jpg=$Q/p77.jpg $R/m/49.jpg=$Q/p49.jpg $R/m/50.jpg=$Q/p50.jpg $R/m/80.jpg=$Q/in.jpg
python pair.py $Q/photo_vs_model2.jpg $Q/r_west.jpg=$Q/west.jpg $Q/r_east.jpg=$Q/east.jpg $Q/r_court.jpg=$Q/court.jpg $Q/r_deck.jpg=$Q/deck.jpg $R/e19b.jpg=$Q/tope.jpg
python pair.py $Q/photo_vs_model3.jpg $R/c/o.jpg=$Q/stall.jpg $R/c/p.jpg=$Q/gim.jpg $R/m/80.jpg=$Q/lamp.jpg $R/m/81.jpg=$Q/goods.jpg $R/c/m.jpg=$Q/up.jpg
python - $1 <<'P'
import os,sys; from PIL import Image,ImageOps
W,H=640,384; O=Image.new('RGB',(W*3,H*3))
for r,(a,b) in enumerate((('49','p49'),('50','p50'),('80','in'))):
    for c,f in enumerate((f'ref/gm/m/{a}.jpg',f'q/gm15/{b}.jpg',f'q/{sys.argv[1]}/{b}.jpg')): O.paste(ImageOps.fit(Image.open(f).convert('RGB'),(W,H),Image.LANCZOS),(c*W,r*H))
O.save(f'q/{sys.argv[1]}/before_after.jpg',quality=90)
P
