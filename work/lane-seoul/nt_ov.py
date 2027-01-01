# draw the map outlines over the aerial photograph with the solved camera
import sys,os,json,numpy as np; sys.path.insert(0,'.'); S=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,S)
from PIL import Image,ImageDraw
import land; from nt_cam import proj
c=np.load(S+'/nt_cam.npy')[:7]; im=Image.open(S+'/ref/ntb/B005.jpg').convert('RGB'); d=ImageDraw.Draw(im)
D=json.load(open('../../public/dioramas/tours/tour-126535.json')); z=land.Relief(D['origin']['lat'],D['origin']['lon'],450,[])
F=lambda a:np.array([(a[i],-a[i+1]) for i in range(0,len(a),2)])
H={'way/378371654':None,'relation/16474080':None}
for k,col in(('buildings',(255,40,40)),('areas',(255,255,0)),('paths',(0,255,255))):
    for o in D[k]:
        r=F(o.get('ring') or o['line']); 
        if np.hypot(r[:,0]-20,r[:,1]-50).min()>130 or o['osm']=='way/618482169': continue
        r=np.concatenate([np.linspace(a,b,8)[:-1] for a,b in zip(r[:-1],r[1:])]+[r[-1:]]); h=np.array([float(z.at(*p)) for p in r]); P=proj(c,np.c_[r,h]); d.line([tuple(p) for p in P if abs(p).max()<9000],fill=col,width=3)
        if k=='buildings': P=proj(c,np.c_[r,h+7]); d.line([tuple(p) for p in P if abs(p).max()<9000],fill=(255,0,255),width=2)
x0,y0,x1,y1=map(int,sys.argv[2].split(',')); im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*1.5),int((y1-y0)*1.5))).save(sys.argv[1])
