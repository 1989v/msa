import sys
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
k,x0,y0,x1,y1,out=sys.argv[1:7]; im=Image.open(f'{sys.path[0] or "."}/x') if 0 else Image.open(sys.argv[7]+f'/o/{k}.jpg'); w,h=im.size; b=[float(v) for v in(x0,y0,x1,y1)]
c=im.crop([int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h)]); print(k,im.size,c.size); c.thumbnail((1600,1800)); c.convert('RGB').save(out,quality=92)
