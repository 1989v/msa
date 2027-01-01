import sys,os,colorsys; from PIL import Image; import numpy as np
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('RGB').resize((900,540))).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]; k=(g>r*1.18)&(g>b*1.18)&(g>50)&(g<200); k[300:]=False
    print(os.path.basename(f),int(k.sum()),np.median(a[k],0).astype(int).tolist() if k.any() else '')
