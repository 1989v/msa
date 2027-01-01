import os,sys; from PIL import Image
H=os.environ['S']+'/hb/'+sys.argv[1]+'/'
a=Image.open(H+'cp86.jpg'); p=a.crop((1120,320,1500,706)).resize((950,965)); r=a.crop((1120,1034,1500,1420)).resize((950,965)); W=Image.new('RGB',(1910,965)); W.paste(p,(0,0)); W.paste(r,(960,0)); W.save(H+'glass.jpg',quality=90)
b=Image.open(H+'cp156.jpg'); p=b.crop((780,820,1500,1120)).resize((1440,600)); r=b.crop((780,1950,1500,2250)).resize((1440,600)); W=Image.new('RGB',(1440,1210)); W.paste(p,(0,0)); W.paste(r,(0,610)); W.save(H+'rocks.jpg',quality=90)
