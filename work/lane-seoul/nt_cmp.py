# side by side of a window of B005 (px of the 3840 wide copy) and the same window of the render
import sys,os; from PIL import Image
S=os.path.dirname(os.path.abspath(__file__)); a=Image.open(S+'/ref/ntb/B005.jpg').convert('RGB'); b=Image.open(S+'/after/nst/a/b005.jpg').convert('RGB'); k=b.width/3840
DY=16; x0,y0,x1,y1=map(int,sys.argv[2].split(',')); h=int(sys.argv[3]) if len(sys.argv)>3 else 900; w=int((x1-x0)*h/(y1-y0)); o=Image.new('RGB',(2*w+8,h),'white')
o.paste(a.crop((x0,y0,x1,y1)).resize((w,h),Image.LANCZOS),(0,0)); o.paste(b.crop((int(x0*k),int((y0-DY)*k),int(x1*k),int((y1-DY)*k))).resize((w,h),Image.LANCZOS),(w+8,0)); o.save(sys.argv[1]); print(o.size)
