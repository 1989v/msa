import os,sys,subprocess,json,numpy as np; from PIL import Image,ImageDraw
S=os.environ['S']+'/sr/'; cx,cy,half=map(float,sys.argv[2:5]); step=int(sys.argv[5]); z=sys.argv[6] if len(sys.argv)>6 else '18'
subprocess.run(['python','-I',os.environ['S']+'/air.py',S+'_t.jpg','tour-125586','38.1745','128.488','0','0',str(cx),str(cy),str(half),z,'none'],capture_output=True)
a=Image.open(S+'_t.jpg').convert('RGB'); P=1700; a=a.resize((P,P),Image.LANCZOS); d=ImageDraw.Draw(a,'RGBA'); k=P/(2*half); X=lambda e:(e-cx+half)*k; Y=lambda n:(cy+half-n)*k
for e in range(int((cx-half)//step*step),int(cx+half)+1,step): d.line([(X(e),0),(X(e),P)],fill=(255,80,80,170 if e%(step*5)==0 else 80)); d.text((X(e)+1,1),str(e),fill=(255,255,0))
for n in range(int((cy-half)//step*step),int(cy+half)+1,step): d.line([(0,Y(n)),(P,Y(n))],fill=(80,200,255,170 if n%(step*5)==0 else 80)); d.text((1,Y(n)+1),str(n),fill=(255,255,255))
m=json.load(open('../../public/dioramas/tours/tour-125586.json'))
for p in m['paths']: q=np.array(p['line'],float).reshape(-1,2)*[1,-1]; d.line([(X(x),Y(y)) for x,y in q],fill=(80,255,255,200) if p['kind']=='stream' else (255,0,255,150),width=2)
a.save(S+sys.argv[1]+'.jpg',quality=86)
