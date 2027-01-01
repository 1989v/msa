. ~/.cache/msa-diorama/lane-jeolla.sh
O=$1; shift
PYTHONPATH=.:$HOME/.cache/msa-diorama/lane-jeju python $S/od.py > $S/od/gen.log 2>&1 || { tail -5 $S/od/gen.log; exit 1; }
grep 'trees\|camera' $S/od/gen.log
FORCE=1 DIORAMA_FORCE=1 python place.py tour-129152 2>&1 | tail -4 | cut -c1-200
bash $T/pack.sh tour-129152 2>&1 | tail -1
J=(); for a in "$@"; do case $a in
 home) J+=(home=home);; winter) J+=(winter=home:3);; top) J+=(top=0,-420,330,0,-30,0);;
 p2a) J+=(p2a=!-15,-184,1.9,80,-147,6.9:1:14:25.3);; p2b) J+=(p2b=!52,-141,5.9,-10,-165,0:1:14:40);;
 west) J+=(west=!-480,-215,-4,-250,-110,4:3:14:35);; sq) J+=(sq=!-180,40,15,-80,-20,-6:1:14:45);; yard) J+=(yard=!112,-82,18.,133,-62,26:1:14:60);;
 mole) J+=('mole=!60,300,25,80,560,0:1:14:55' 'molehead=!5,905,12,40,845,-5:1:14:55');;
 near5) J+=(near5=!-45,-240,5,-5,-178,-3:1:14:40);; p2z5) J+=(p2z5=-15,-184,6,80,-147,5.5:1:14:25.3);; p2z9) J+=(p2z9=-15,-184,10,80,-147,5.5:1:14:40);; tip) J+=(tip=6,-186,-3.,80,-147,5.5:1:14:25.3);;
 stone) J+=(stone=!-158,-32,-5.72,-146,-48,-3.9:3:14:39);; br) J+=(br=!-474,-92,-5.1,-330,-62,1:3:15:38);; qy) J+=(qy=!-130,75,4,-10,165,-3:1:15:40);; cave) J+=(cave=!20,-150,-7,-6,-122,-5:1:12:60);;
 esac; done
date +%T; bash $T/shoot-free.sh $S/od/$O tour-129152 "${J[@]}" 2>&1 | tail -4; date +%T
F=(); for a in "$@"; do F+=($S/od/$O/$a.jpg); done; python $T/sheet.py 2 $S/od/$O.jpg "${F[@]}"
