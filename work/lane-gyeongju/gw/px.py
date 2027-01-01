from PIL import Image; import os,sys
d=os.environ['S']+'/gw/'; b=Image.open(d+sys.argv[1]+'/p088.jpg'); a=Image.open(d+'v1.jpg'); x=Image.new('RGB',(1830,900)); x.paste(a.crop((60,60,360,360)).resize((900,900),0),(0,0)); x.paste(b.crop((60,60,360,360)).resize((900,900),0),(930,0)); x.save(d+'zoom4.png')
