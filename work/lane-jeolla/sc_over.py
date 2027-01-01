import json,sys,math,os
from PIL import Image,ImageDraw
S=os.environ['S']; d=json.load(open('../../public/dioramas/tours/tour-1919548.json'))
for n,cx,cy,h in (('lake',90,30,120),('west',-90,10,110),('south',90,-130,110),('sw',-130,-120,110)):
    im=Image.open(f'{S}/sc/{n}_p.jpg'); g=ImageDraw.Draw(im); k=im.width/(2*h)
    for a in d['areas']:
        for r in [a['ring']]+a.get('holes',[]):
            P=[((r[i]-cx+h)*k,(r[i+1]+cy+h)*k) for i in range(0,len(r),2)]; g.line(P+[P[0]],fill={'water':(0,255,255)}.get(a['kind'],(255,0,255)),width=2)
    im.save(f'{S}/sc/{n}_w.jpg')
