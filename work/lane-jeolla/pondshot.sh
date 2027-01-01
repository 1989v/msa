#!/bin/bash
# pondshot.sh <out folder> : the pond from the solved photo position, beside the photo, and two free views
. ~/.cache/msa-diorama/lane-jeolla.sh
export FOV=44.96 W=1600 H=900
"$T/shoot-free.sh" "$1" tour-127916 $(cat "$S/pondjobs.txt")
python "$T/sheet.py" 2 "$1/p.jpg" "$S/ref-cn/big/p1.jpg" "$1/p1.jpg" "$S/ref-cn/42.jpg" "$1/p2.jpg" "$S/ref-cn/49.jpg" "$1/walk.jpg"
