import json,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype(sys.argv[1],400); out={}
for ch in dict.fromkeys(sys.argv[2]):
    im=Image.new('L',(520,520),0); ImageDraw.Draw(im).text((260,260),ch,font=f,fill=255,anchor='mm'); a=np.array(im)>127
    ys,xs=np.nonzero(a); c=((xs.min()+xs.max())/2,(ys.min()+ys.max())/2); C,Hh=cv2.findContours(a.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); parts=[]
    for i,(q,h) in enumerate(zip(C,Hh[0])):
        if h[3]>=0: continue
        g=lambda q:[[round(float((p[0]-c[0])/400),3),round(float(-(p[1]-c[1])/400),3)] for p in cv2.approxPolyDP(q,2.6,True)[:,0]]
        holes=[]; k=h[2]
        while k>=0: 
            if len(g(C[k]))>2: holes.append(g(C[k]))
            k=Hh[0][k][0]
        if len(g(q))>2: parts.append([g(q),*holes])
    out[ch]=parts; print(ch,sum(len(r) for p in parts for r in p))
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'))
