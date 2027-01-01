#!/bin/bash
# fv.sh <출력 폴더> <시각> : 장태산 숲 바닥 네 곳
. ~/.cache/msa-diorama/lane-chungcheong.sh
W=1500 H=900 $T/shoot-free.sh $1 tour-129438 "deep$2=-232,-37,1.06,-180,-36,5.66:1:$2" "walk$2=-152,-36,2.13,-186,-40,8.73:1:$2"
