# gmrun.sh <out dir under q>: bake the market, photograph the lanes, their close views, and set them beside the photographs
Q=$S/q/$1; R=$S/ref/gm; [ -n "$NOBAKE" ] || FORCE=1 $T/cycle.sh tour-132183 $Q v=home | grep halls
bash $S/gm.sh $1 >/dev/null; bash $S/gmc.sh $1 >/dev/null
python $S/pair.py $Q/three.jpg $R/m/49.jpg=$Q/p49.jpg $R/m/50.jpg=$Q/p50.jpg $R/m/80.jpg=$Q/in.jpg
python $S/pair.py $Q/close.jpg $R/c/o.jpg=$Q/stall.jpg $R/m/80.jpg=$Q/lamp.jpg $R/m/81.jpg=$Q/goods.jpg $R/c/p.jpg=$Q/gim.jpg
python $S/gmdiff.py gm15 $1; python $S/gmgreen.py $Q/{p49,p50,in}.jpg
