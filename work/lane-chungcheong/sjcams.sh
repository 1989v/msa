# photographs from the solved cameras, one field of view at a time:  sjcams.sh <out>
. ~/.cache/msa-diorama/lane-chungcheong.sh; O=$1
while IFS= read -r l; do v=${l##*:}; job=${l%:1:10:*}; W=1800 H=1200 FOV=$v $T/shoot-free.sh $O tour-1946955 "$job:1:${HR:-10}" 2>&1 | grep -v nodes; done < $S/sjfree.txt
python - $O <<'P'
import cv2,os,sys,numpy as np
S=os.environ['S']; X='/private/tmp/claude-501/s/530539955265/scratchpad'; o=[]
for n,h in(('s11',640),('s07',540),('s13',640)):
    a=cv2.imread(f'{S}/ref/sj/cm/{n}.jpg'); b=cv2.imread(f'{sys.argv[1]}/{n}.jpg'); H=b.shape[0]; w=int(H*960/h); a=cv2.resize(a,(w,H),interpolation=cv2.INTER_CUBIC); x=(w-b.shape[1])//2
    if x>=0: a=a[:,x:x+b.shape[1]]
    else: b=b[:,-x:-x+w]
    if n!='s07': y=int(.3*H); a,b=a[y:],b[y:]
    k=1000/a.shape[1]; o.append(np.hstack([cv2.resize(m,(1000,int(m.shape[0]*k)),interpolation=cv2.INTER_AREA) for m in(a,b)]))
cv2.imwrite(X+'/cmp.jpg',np.vstack(o))
P
