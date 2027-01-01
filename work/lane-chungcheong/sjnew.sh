# the library photograph and the aerial one from their solved cameras:  sjnew.sh <out>
. ~/.cache/msa-diorama/lane-chungcheong.sh; O=$1
W=1440 H=970 FOV=55.2 $T/shoot-free.sh $O tour-1946955 "libb=!-137.0,-85.9,6.28,-153.8,-51.0,16.55:1:${HR:-10}:55.2" 2>&1 | grep -v nodes
W=1440 H=981 FOV=44.9 $T/shoot-free.sh $O tour-1946955 "air=!-238.3,-371.9,68.8,38.9,-268.7,18.6:1:${HR:-10}:44.9" 2>&1 | grep -v nodes
python - $O <<'P'
import cv2,os,sys,numpy as np
S=os.environ['S']; O=sys.argv[1]
for n,f in(('libb','lib/b.jpg'),('air','h5/04.jpg')):
    a=cv2.imread(f'{S}/ref/sj/{f}'); b=cv2.imread(f'{O}/{n}.jpg'); h=960; r=lambda m:cv2.resize(m,(int(m.shape[1]*h/m.shape[0]),h),interpolation=cv2.INTER_AREA if m.shape[0]>h else cv2.INTER_CUBIC); cv2.imwrite(f'{O}/{n}_pair.jpg',np.hstack([r(a),r(b)]))
P
