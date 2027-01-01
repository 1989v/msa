#!/bin/bash
. ~/.cache/msa-diorama/lane-jeju.sh
python $S/wiki.py get $S/ref/dm "a0=0012-09-27 (2024-10-29) sunset 17-20PM *Yangpyeong.jpg" "a1=20221019 양수리 두물머리(Dumulmeori, Yangsu-ri) 01.jpg" "a2=20221019 양수리 두물머리(Dumulmeori, Yangsu-ri) 02.jpg" "a3=20221019 양수리 두물머리(Dumulmeori, Yangsu-ri) 03.jpg" "a4=20221019 양수리 두물머리(Dumulmeori, Yangsu-ri) 04.jpg" "a5=20221019 양수리 두물머리(Dumulmeori, Yangsu-ri) 05.jpg" "a6=20221019 양수리 두물머리(Dumulmeori, Yangsu-ri) 06.jpg" "a7=20221019 양수리 두물머리(Dumulmeori, Yangsu-ri) 07.jpg" "b1=Doomulmeori (60699270).jpeg" "b2=Eerie Dumulmeori (76234361).jpeg" "b3=Korea Dumulmeori Mullae trail (7800583982).jpg" "b4=Serendipity at Yangsu.jpg" "b5=Sujongsa in 2026 (3).jpg" "b6=Yangpyeong Dumulmeori 2019-11-11.jpg" "b7=두물머리 37317875.jpg"
A=(); for i in $(seq 1 15); do A+=("c$i=두물머리 ($i).JPG"); done; python $S/wiki.py get $S/ref/dm "${A[@]}"
A=(); for i in $(seq 1 18); do A+=("d$i=두물머리2 ($i).jpg"); done; for i in $(seq 1 6); do A+=("e$i=두물머리3 ($i).jpg"); done; python $S/wiki.py get $S/ref/dm "${A[@]}"
touch $S/ref/dm/done
