# 사진 04 와 같은 카메라로 찍은 모형을 위아래로 놓는다
import os,sys; from PIL import Image
S=os.environ['S']; R=S+'/ref/kj/'; o=S+'/q/'+sys.argv[1]+'/'
A=Image.open(R+'w2/04.jpg').convert('RGB').crop((40,210,740,450)).resize((1900,651),Image.LANCZOS); B=Image.open(o+'p04.jpg').convert('RGB').crop((50,272,925,572)).resize((1900,651),Image.LANCZOS); z=Image.new('RGB',(1900,1302)); z.paste(A,(0,0)); z.paste(B,(0,651)); z.save(o+'z04.jpg',quality=92)
