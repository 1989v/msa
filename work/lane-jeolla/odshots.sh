. ~/.cache/msa-diorama/lane-jeolla.sh
bash $T/pack.sh tour-129152 2>&1 | tail -3
bash $T/shoot-free.sh $S/od/$1 tour-129152 home=home winter=home:3 p2a=-12,-187,1.3,80,-147,5.5:1:41 top=0,-420,330,0,-30,0 west=-480,-210,0,-250,-110,4:1:30 sq=-180,40,25,-80,-20,-6 yard=112,-82,18.5,135,-60,27:1:60 2>&1 | tail -4
python $T/sheet.py 2 $S/od/$1.jpg $S/od/$1/{home,top,winter,p2a,west,sq,yard}.jpg
