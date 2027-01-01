"""python -I swatch.py <image> <width the boxes are given in> name=x0,y0,x1,y1 …  : mean colour of each box, for a claim about a photograph and a model"""
import sys
from PIL import Image
import numpy as np
i=Image.open(sys.argv[1]).convert('RGB'); k=i.size[0]/float(sys.argv[2])
for a in sys.argv[3:]: n,b=a.split('='); v=np.asarray(i.crop([int(float(x)*k) for x in b.split(',')]),float).reshape(-1,3); print(n,tuple(int(x) for x in v.mean(0)),'밝기 퍼짐 %.0f'%v.mean(1).std())
