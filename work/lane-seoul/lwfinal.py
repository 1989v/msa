"""one sheet of the last round: gold towers, first screen, pine walk, crossing, night. Photo on the left, model on the right"""
from PIL import Image
A='~/.cache/msa-diorama/lane-seoul/after/'; R=A+'../ref/lw/'; G=A+'g1/'; W=1095
def fit(im,w=W,h=None): s=w/im.width; im=im.resize((w,round(im.height*s)),3); return im if h is None or im.height<=h else im.crop((0,(im.height-h)//2,w,(im.height+h)//2))
p=Image.open(R+'w_Lotte_World_day_view_2_jpg.jpg').convert('RGB'); a=Image.open(A+'lwa/lvl.jpg').crop((926,0,2846,1280)).resize((3840,2560),3); w=Image.open(R+'w_Lotte_World_Tower_2_jpg.jpg').convert('RGB'); n=Image.open(R+'w_Lotte_World_night_view_2_jpg.jpg').convert('RGB'); o=lambda k:Image.open(G+k+'.jpg')
rows=[(fit(p.crop((940,1270,1310,1620))),fit(a.crop((970,1262,1310,1584)))),(fit(p,h=640),fit(o('home'),h=640)),(fit(w,h=640),fit(o('west'))),(fit(n),fit(o('night'))),(fit(o('gold')),fit(o('cross')))]
H=[max(x.height for x in r) for r in rows]; z=Image.new('RGB',(2200,sum(H)+10*len(H)),'black'); y=0
for r,h in zip(rows,H):
    for k,im in enumerate(r): z.paste(im,(k*1105,y+(h-im.height)//2))
    y+=h+10
z.save(A+'sheets/2492348-last.jpg',quality=92); print(z.size)
