# 꽃다리 사진의 카메라와 방포항을 보는 다섯 자리
. ~/.cache/msa-diorama/lane-chungcheong.sh; o=$S/q/$1; mkdir -p $o
W=1400 H=933 FOV=46.4 $T/shoot-free.sh $o tour-126695 "dusk=!$(python -c "
import numpy as np,os
x,y,z,a,b,f=np.load(os.environ['S']+'/kjdusk.npy'); d=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)])*100; print(','.join('%.1f'%v for v in(x,y,z,x+d[0],y+d[1],z+d[2])))")" "point=!318,300,12,262,300,9" "fish=!318,296,11,290,370,10" "tier=!120,250,10,122,365,12" "over=!330,170,95,255,320,5" "strip=!150,200,20,290,240,6" 2>&1 | grep -i error
python - $o <<'P'
import sys,os; from PIL import Image
o=sys.argv[1]+'/'; im=Image.new('RGB',(2100,1400))
for k,n in enumerate(['dusk','point','fish','tier','over','strip']): i=Image.open(o+n+'.jpg').convert('RGB').resize((1050,700)); i.size; im.paste(i.resize((700,467)) if 0 else i,(k%2*1050,k//2*467)) if 0 else im.paste(i.resize((1050,700)).resize((1050,700)).crop((0,116,1050,583)),(k%2*1050,k//2*467))
im.save(o+'quay.jpg',quality=90)
P
true
