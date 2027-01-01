#!/bin/bash
# cnshot.sh <out folder> : the villa from the four photo positions, beside the photos
. ~/.cache/msa-diorama/lane-jeolla.sh
export FOV=44.9 W=1600 H=900
"$T/shoot-free.sh" "$1" tour-127916 h1=-300.33,-358.9,2.05,-303.2,-349.32,3.11:2 h2=-300.05,-358.8,1.97,-297.11,-349.24,3.30:2 h3=-322,-355.2,1.7,-316.42,-346.9,3.18:2 h4=-267.1,-340,1.57,-275.48,-334.54,3.34:2
R="$S/ref-cn/big"
python "$T/sheet.py" 2 "$1/s.jpg" "$R/h1.jpg" "$1/h1.jpg" "$R/h2.jpg" "$1/h2.jpg" "$R/h3.jpg" "$1/h3.jpg" "$R/h4.jpg" "$1/h4.jpg"
