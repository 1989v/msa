# 사진을 푼 카메라로 찍고 사진과 나란히 놓는다
. ~/.cache/msa-diorama/lane-chungcheong.sh; o=$S/q/$1; mkdir -p $o
read A B C < <(python3 -c "
import numpy as np
for x,y,z,yaw,p in((-14.9,82.3,44.8,205,-13.4),(5.1,31.9,87.,184.3,-29.4),(120.4,49.5,6.9,184.,2.1)):
    a,b=np.radians([yaw,p]); d=np.array([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)])*100; print(','.join('%.1f'%v for v in(x,y,z,x+d[0],y+d[1],z+d[2])),end=' ')")
W=1398 H=932 FOV=57.1 $T/shoot-free.sh $o tour-126695 "p137=!$A" "p138=!$B" 2>&1 | grep -i error | head -3
W=1000 H=812 FOV=19.6 $T/shoot-free.sh $o tour-126695 "p04=!$C" 2>&1 | grep -i error | head -3
W=1400 H=900 FOV=32 $T/shoot-free.sh $o tour-126695 "n1=!-50,62,4.6,-105,2,12" "b1=!-165,75,4.8,-222,58,15" "s1=!-105,-62,6,-150,20,6" "path=!40,42,4.2,-60,34,5" 2>&1 | grep -i error | head -3
python3 - <<'P'
import os,sys; from PIL import Image
S=os.environ['S']; o=S+'/q/'+os.environ.get('KO',sys.argv[1] if len(sys.argv)>1 else '')
P
KO=$1 python3 -c "
import os; from PIL import Image
S=os.environ['S']; o=S+'/q/'+os.environ['KO']+'/'; R=S+'/ref/kj/'
rows=[('w2/137.jpg','p137.jpg',560),('w2/138.jpg','p138.jpg',560),('w2/04.jpg','p04.jpg',600)]; W=1680; y=0; I=[]
for a,b,h in rows:
    for q in(R+a,o+b): i=Image.open(q).convert('RGB'); I.append(i.resize((int(i.width*h/i.height),h)))
H=sum(r[2] for r in rows); im=Image.new('RGB',(W,H))
for n,(a,b,h) in enumerate(rows): im.paste(I[2*n],(0,y)); im.paste(I[2*n+1],(840,y)); y+=h
im.save(o+'cmp.jpg',quality=92)
F=['n1','b1','s1','path']; im=Image.new('RGB',(1800,1158))
for k,n in enumerate(F): i=Image.open(o+n+'.jpg').convert('RGB').resize((900,579)); im.paste(i,(k%2*900,k//2*579))
im.save(o+'near.jpg',quality=92)"
