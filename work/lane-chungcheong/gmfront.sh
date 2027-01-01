# gmfront.sh <out dir under q>: the south mouth in winter at the hour of the photographs, and close views of what stands there (lane env loaded)
Q=$S/q/$1; mkdir -p $Q
W=1500 H=844 FOV=45 $T/shoot-free.sh $Q tour-132183 "v=!156.43,-62.27,2.35,152.69,-44.52,5.1:3:13" "night=!156.43,-62.27,2.35,152.69,-44.52,5.1:3:20" "bikes=!157.6,-50.6,1.7,156.0,-45.6,.8:3:13" "left=!150.5,-55,1.8,143.5,-44,2.6:3:13" "right=!157,-55,2.2,165,-38,8:3:13" "street=!137,-57.5,2.2,112,-55,2.6:3:13" "letters=!152,-53,3.5,152.4,-44.6,7.6:3:13"
W=1200 H=800 FOV=53 $T/shoot-free.sh $Q tour-132183 "p78=!154.2,-57.6,1.9,152.3,-44.6,4.7:3:13" "p77=!161.5,-56.6,1.9,143,-50.2,4.6:3:13"
python $S/pair.py $Q/pair.jpg $S/ref/gm/m/78.jpg=$Q/p78.jpg $S/ref/gm/m/77.jpg=$Q/p77.jpg
python $T/sheet.py 2 $Q/front.jpg $Q/v.jpg $Q/bikes.jpg $Q/left.jpg $Q/right.jpg $Q/street.jpg $Q/letters.jpg
