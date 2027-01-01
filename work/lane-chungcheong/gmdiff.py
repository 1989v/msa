"""python gmdiff.py <folder> ... : how much neighbouring pixels differ and how much is very dark, photo against model, for the three lanes of the market"""
import os,sys; from PIL import Image,ImageOps; import numpy as np
S=os.environ['S']; R=S+'/ref/gm/m/'; T=(('49','p49'),('50','p50'),('80','in'))
def m(f,box=None):
    i=ImageOps.fit(Image.open(f).convert('RGB'),(900,540),Image.LANCZOS) if box is None else Image.open(f).convert('RGB').crop(box); L=np.asarray(i.convert('L'),float)
    return [round(float(v),1) for v in((abs(np.diff(L,axis=0)).mean()+abs(np.diff(L,axis=1)).mean())/2,abs(np.diff(L,axis=1)).mean(),100*(L<40).mean())]
if __name__=='__main__':
    print('photo',[m(R+a+'.jpg') for a,_ in T])
    for d in sys.argv[1:]: print(d,[m(f'{S}/q/{d}/{b}.jpg') for _,b in T])
