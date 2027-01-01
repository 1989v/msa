"""outlines of name-board characters from the same open font as hanja.json: python glyph.py 靑竹軒 [write]"""
import sys,json,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
F=os.path.expanduser('~/.cache/msa-diorama/lane-jeolla/fonts/NotoSerifKR-Bold.otf'); N=1000
def outline(c,e=2.0):
    f=ImageFont.truetype(F,N); im=Image.new('L',(N*2,N*2),0); d=ImageDraw.Draw(im); d.text((N//2,N//2),c,font=f,fill=255); a=(np.array(im)>127).astype(np.uint8); ys,xs=np.nonzero(a); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2
    C,hi=cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]; g=lambda q:[[round(float((x-cx)/N),3),round(float((cy-y)/N),3)] for x,y in cv2.approxPolyDP(q,e,True)[:,0]]
    for i,q in enumerate(C):
        if hi[0][i][3]>=0 or cv2.contourArea(q)<40: continue
        p=[g(q)]; k=hi[0][i][2]
        while k>=0:
            if cv2.contourArea(C[k])>40: p.append(g(C[k]))
            k=hi[0][k][0]
        out.append(p)
    return out
if __name__=='__main__':
    H=json.load(open('hanja.json')); a=outline('閣'); b=H['閣']; ex=lambda o:(np.min([np.min(p[0],0) for p in o],0).round(3).tolist(),np.max([np.max(p[0],0) for p in o],0).round(3).tolist()); print('same scale?',ex(a),ex(b),len(a),len(b),[len(p[0]) for p in a],[len(p[0]) for p in b])
    for c in sys.argv[1]: o=outline(c); print(c,len(o),sum(len(q) for p in o for q in p)); H[c]=o
    if len(sys.argv)>2: t=open('hanja.json').read(); json.dump(H,open('hanja.json','w'),ensure_ascii=False,separators=(',',':')); print('written',len(t),'->',os.path.getsize('hanja.json'))
