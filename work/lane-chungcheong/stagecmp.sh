. ~/.cache/msa-diorama/lane-chungcheong.sh; export PYTHONPATH=.:$PYTHONPATH:$S
python - <<'P'
import numpy as np, os, subprocess, cv2
S=os.environ['S']; X='/private/tmp/claude-501/s/530539955265/scratchpad'; w=np.load(S+'/fit3.npy'); o=[]
for n,c,h in(('s11',w[25:31],640),('s07',w[38:44],540),('s13',w[31:37],640)):
    d=np.array([np.cos(c[3])*np.cos(c[4]),np.sin(c[3])*np.cos(c[4]),np.sin(c[4])]); t=c[:3]+d*10; fov=2*np.degrees(np.arctan(h/2/c[5])); q=','.join(f'{x:.3f}' for x in [*c[:3],*t,fov])
    subprocess.run(['python',S+'/quick.py','lakeside:pebble_stage',f'{X}/c{n}.jpg','a='+q],env={**os.environ,'QWH':f'1920,{2*h}'},stdout=subprocess.DEVNULL)
    a=cv2.resize(cv2.imread(f'{S}/ref/sj/cm/{n}.jpg'),(1920,2*h),interpolation=cv2.INTER_CUBIC); b=cv2.resize(cv2.imread(f'{X}/c{n}.jpg'),(1920,2*h))
    if n=='s11': a,b=[m[380:1000,740:1920] for m in(a,b)]
    if n=='s13': a,b=[m[800:1040,880:1440] for m in(a,b)]
    k=1000/a.shape[1]; o.append(np.hstack([cv2.resize(m,(1000,int(m.shape[0]*k))) for m in(a,b)]))
cv2.imwrite(X+'/cmp.jpg',np.vstack(o))
P
