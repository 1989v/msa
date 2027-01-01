import sys; from PIL import Image
c=int(sys.argv.pop(1)) if sys.argv[1].isdigit() else 2; o,*f=sys.argv[1:]; im=[Image.open(x).convert('RGB') for x in f]; w,h=im[0].size; s=1.32/c; w2,h2=int(w*s),int(h*s); r=(len(im)+c-1)//c; S=Image.new('RGB',(w2*c,h2*r)); [S.paste(i.resize((w2,h2),Image.LANCZOS),((k%c)*w2,(k//c)*h2)) for k,i in enumerate(im)]; S.save(o,quality=90)
