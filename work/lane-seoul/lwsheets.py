"""comparison sheets of Lotte World Tower: photo on the left or above, model on the right or below"""
from PIL import Image
import shutil
A='~/.cache/msa-diorama/lane-seoul/after/'; R=A+'../ref/lw/'; O=A+'sheets/'
shutil.copy(A+'q7.jpg',O+'2492348-whole.jpg'); shutil.copy(A+'q8.jpg',O+'2492348-mall.jpg'); shutil.copy(A+'q15.jpg',O+'2492348-lakeside.jpg')
H=548; rows=[('m_lotte_world_mall_hero-2160x1080.webp','hero'),('m_lotte_world_mall_hero-2160x1080.webp','herod'),('w_Lotte_World_Tower_2_jpg.jpg','west'),('k_1769_1_000_N278_large.webp','seam'),('w_Lotte_World_night_view_2_jpg.jpg','night')]; z=Image.new('RGB',(2200,(H+10)*len(rows)),'black')
for i,(f,j) in enumerate(rows):
    for k,im in enumerate((Image.open(R+f).convert('RGB'),Image.open(A+f'lw/{j}.jpg'))): s=min(1095/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),3); z.paste(im,(k*1105+(1095-im.width)//2,i*(H+10)+(H-im.height)//2))
z.save(O+'2492348-views.jpg',quality=91)
p=Image.open(R+'w_Lotte_World_day_view_2_jpg.jpg').convert('RGB'); m=Image.open(A+'lwa/lvl.jpg').crop((926,0,2846,1280)).resize((3840,2560),3); z=Image.new('RGB',(1750,1510)); x=0
for c,w in(((940,1260,1340,1660),740),((2100,1270,2420,1640),640),((1480,200,1780,800),370)): h=int(w*(c[3]-c[1])/(c[2]-c[0])); z.paste(p.crop(c).resize((w,h),3),(x,0)); z.paste(m.crop(c).resize((w,h),3),(x,755)); x+=w
z.save(O+'2492348-neighbours.jpg',quality=92)
