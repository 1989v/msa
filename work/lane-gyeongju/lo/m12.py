import os,sys; os.environ['CAMS']='cams2.json'
import json,numpy as np,cv2
from m8 import *
try: proj
except NameError: from cm import proj
CAM={k:np.array(v,float) for k,v in json.load(open('cams2.json'))['c'].items()}
def ov(n,src,lines,box,scale,out):
    im=cv2.imread(src); wh=(im.shape[1],im.shape[0]) if n=='d3' else None
    W0=WH[n][0] if n in WH else im.shape[1]; k=im.shape[1]/W0
    for P,c in lines:
        q=proj(CAM[n],np.array(P,float),WH.get(n,(im.shape[1],im.shape[0])))*k; cv2.polylines(im,[np.int32(np.round(q*8))],False,c,2,cv2.LINE_AA,3)
    x0,y0,x1,y1=box; q=im[y0:y1,x0:x1]; cv2.imwrite(out,cv2.resize(q,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC))
if __name__=='__main__':
    print(CAM.keys(),WH); 
