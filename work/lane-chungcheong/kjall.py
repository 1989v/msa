# 사진 두 장과 모형 여섯 장을 한 장에
import os,sys; from PIL import Image
S=os.environ['S']; o=S+'/q/'+sys.argv[1]+'/'; R=S+'/ref/kj/'
L=[R+'e5.jpg',o+'dusk.jpg',R+'w2/04.jpg',o+'p04.jpg',o+'n1.jpg',o+'b1.jpg']+[o+n+'.jpg' for n in sys.argv[2:]]
im=Image.new('RGB',(2000,670*((len(L)+1)//2)))
for k,f in enumerate(L): i=Image.open(f).convert('RGB'); i.thumbnail((1000,667)); im.paste(i,(k%2*1000,k//2*670))
im.save(o+'all.jpg',quality=90)
A=Image.open(R+'w2/04.jpg').convert('RGB').crop((40,210,740,450)).resize((1900,651),Image.LANCZOS); b=Image.open(o+'p04.jpg').convert('RGB'); k=.8
B=b.crop((50,272,925,572)).resize((1900,651),Image.LANCZOS); z=Image.new('RGB',(1900,1302)); z.paste(A,(0,0)); z.paste(B,(0,651)); z.save(o+'z04.jpg',quality=92)
