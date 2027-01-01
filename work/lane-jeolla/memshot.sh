#!/bin/bash
# memshot.sh <out folder> : the presidents' hall from the two photo positions, beside the photos
. ~/.cache/msa-diorama/lane-jeolla.sh
export FOV=44.96 W=1600 H=900
"$T/shoot-free.sh" "$1" tour-127916 $(python "$S/memjobs.py")
R="$S/ref-cn/big"
python "$T/sheet.py" 2 "$1/m.jpg" "$R/m1.jpg" "$1/m1.jpg" "$R/m2.jpg" "$1/m2.jpg"
