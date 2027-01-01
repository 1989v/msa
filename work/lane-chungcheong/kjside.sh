. ~/.cache/msa-diorama/lane-chungcheong.sh; W=1500 H=900 FOV=45 $T/shoot-free.sh $S/q/$1 tour-126695 "east=!-60,-40,150,230,190,0" "br=!250,215,16,300,285,11" "terr=!60,60,40,160,90,6" "molev=!-400,130,50,-280,300,4" "surf=!-40,-60,14,-260,-110,0" "foot=!262,258,12,268,300,5" "path=!20,70,4,-40,42,1" 2>&1 | grep -i error; python3 -c "
import os; from PIL import Image
S=os.environ['S']+'/q/$1/'; o=Image.new('RGB',(1800,1620))
for k,n in enumerate(['east','br','terr','path','v','foot']): o.paste(Image.open(S+n+'.jpg').convert('RGB').resize((900,540)),(k%2*900,k//2*540))
o.save(S+'side.jpg',quality=90)"
