# gmc.sh <out dir under q>: close views inside the food lanes of Gwangjang market
W=1500 H=900 FOV=55 $T/shoot-free.sh $S/q/$1 tour-132183 "stall=!121.2,-5.2,1.65,123.7,-7.7,1.25" "goods=!127.9,-11.6,1.6,130.6,-9.4,1.35" "up=!62,-9,1.8,55,2,13"
W=1500 H=900 FOV=50 $T/shoot-free.sh $S/q/$1 tour-132183 "gim=!118.95,-4.2,1.38,120.6,-4.35,.98" "lamp=!121.3,-5.5,1.62,123.3,-6.5,1.75"
