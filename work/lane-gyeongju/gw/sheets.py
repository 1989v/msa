"""sheets.py <out>: compare.jpg (photographs left, model right, then further views) and spots.jpg (places that showed bare ground)"""
from PIL import Image; import os,sys
o=sys.argv[1]; d=os.environ['S']+'/gw/'
def fit(p,w): i=Image.open(d+p).convert('RGB'); return i.resize((w,int(i.height*w/i.width)),3)
L=Image.open(d+o+'/look.jpg').convert('RGB'); I=[fit(f'{o}/{k}.jpg',900) for k in('hom','snow','rest','above','hump','slope')]; h=I[0].height; W=Image.new('RGB',(1806,L.height+3*(h+6)),'white'); W.paste(L,(0,0))
for k,i in enumerate(I): W.paste(i,((k%2)*906,L.height+6+(k//2)*(h+6)))
W.save(d+o+'/compare.jpg',quality=92)
I=[Image.open(d+f'{g}/hom.jpg').convert('RGB').crop((800,0,1300,200)).resize((1250,500),3) for g in('g0',o)]+[fit(o+'/hump.jpg',1250)]; W=Image.new('RGB',(1250,sum(i.height+6 for i in I)),'white'); y=0
for i in I: W.paste(i,(0,y)); y+=i.height+6
W.save(d+o+'/spots.jpg',quality=92)
