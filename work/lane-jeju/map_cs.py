import json,os,numpy as np
from PIL import Image,ImageDraw
d=json.load(open('../../public/dioramas/tours/tour-128982.json')); x=json.load(open(os.path.expanduser('~/.cache/msa-diorama/osmx/tour-128982.json')))
im=Image.new('RGB',(1300,1000),'white'); g=ImageDraw.Draw(im); P=lambda a:[((u+450)*1.6,(120-v)*1.72) for u,v in a]
for a in d['areas']: g.polygon(P(np.array(a['ring'],float).reshape(-1,2)*[1,-1]),fill={'forest':'#c8e6b8','water':'#a8c8f0'}.get(a['kind'],'#dddddd'))
for a in d['paths']: q=np.array(a['line'],float).reshape(-1,2)*[1,-1]; g.line(P(q),fill='#b06020' if a['kind'] in('footway','path','steps') else '#888888',width=2)
for a,c in zip([l for l in x['lines'] if l['kind']=='coastline'],('blue','red','magenta')):
    q=np.array(a['line'],float); g.line(P(q),fill=c,width=2); print(a['osm'],c,q[:3].round().tolist(),q[-3:].round().tolist())
    for i in range(0,len(q),6): g.text(P([q[i]])[0],str(i),fill=c)
for a in x['lines']:
    if a['kind']=='bridge': g.line(P(np.array(a['line'],float)),fill='black',width=4)
im.save(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/mapcs.png'))
