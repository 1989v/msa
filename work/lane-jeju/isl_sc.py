"""outlines of the round reed islands, read by eye off the overlook view and laid on the map (metres from the new centre)"""
import numpy as np,json,os
S=os.path.expanduser('~/.cache/msa-diorama/lane-jeju'); EYE=np.array([715.6,-382.3]); K,F,HZ,BC=65000.,800.,172.,182.
def bp(u,v):
    d=K/(np.asarray(v,float)-HZ); s=(np.asarray(u,float)-480)/F*d; a=np.radians(BC); f=np.array([np.cos(a),np.sin(a)]); r=np.array([np.sin(a),-np.cos(a)]); return EYE+np.multiply.outer(d,f)+np.multiply.outer(s,r)
def ell(u,v0,v1,hw,n=20,skew=0):   # an island on the photo: middle, top and foot of its outline, half width. The foot of the far side hides behind the reeds
    t=np.arange(n)/n*2*np.pi; c=(v0+v1)/2; return bp(u+hw*np.cos(t)+skew*np.sin(t),c-(v1-v0)/2*np.sin(t))
I=[(410,284,320,110),(432,324,341,43),(556,330,371,86),(645,313,342,68),(746,334,384,101),(876,347,362,29),(903,366,387,58),(938,350,368,30),(338,250,271,74),(428,253,278,68),(437,235,251,55),(505,239,253,50),(535,225,234,67),(592,240,248,30),(545,262,292,82)]
if __name__=='__main__':
    from PIL import Image,ImageDraw
    d=json.load(open(os.environ['DIORAMA_OSMX']+'/tour-126730.json')); k=.62; X0,Y1=-1300,900; W,H=1380,1340; im=Image.new('RGB',(W,H),'white'); g=ImageDraw.Draw(im); p=lambda q:((q[0]-X0)*k,(Y1-q[1])*k)
    for x in range(-1200,1000,200): g.line([p((x,Y1)),p((x,-1300))],fill='#eee'); g.text((p((x,0))[0],2),str(x),fill='#888')
    for y in range(-1200,900,200): g.line([p((X0,y)),p((1000,y))],fill='#eee'); g.text((2,p((0,y))[1]),str(y),fill='#888')
    for a in d['areas']: g.line([p(q) for q in a['ring']],fill='#5a3' if a['kind']=='wetland' else '#db7',width=2)
    t=json.load(open('../../public/dioramas/tours/tour-126730.json'))
    for q in t['paths']: g.line([p(v) for v in np.array(q['line']).reshape(-1,2)*[1,-1]],fill='#27d' if q['kind'] in('river','stream','tidal_channel') else '#c88',width=3 if q['kind']=='river' else 1)
    full=json.load(open(S+'/osm_sc.json')); r=next(w for w in full['ways'] if w['id']==74300502); g.line([p((a+50,b+600)) for a,b in r['line']],fill='#27d',width=2)
    for i in I: q=ell(*i); g.polygon([tuple(p(v)) for v in q],outline='#c0c',fill='#fce'); g.text(p(q.mean(0)),str(I.index(i)),fill='#000')
    for L in ([(0,258),(40,238),(100,226),(200,216),(262,212)],[(0,310),(60,345),(150,385),(210,405),(400,440),(560,470),(700,497),(800,508),(960,511)],[(105,300),(90,260),(150,240),(250,222),(283,212)],[(960,429),(700,425),(560,405),(400,375),(250,345),(140,312),(105,300)],[(960,337),(850,330),(805,320),(805,302),(770,298),(700,288),(620,290)],[(620,253),(660,240),(600,222),(520,212),(480,204)],[(700,200),(800,214),(960,230)]):
        g.line([tuple(p(bp(u,v))) for u,v in L],fill='#e60',width=2)
    q=p(EYE); g.ellipse([q[0]-5,q[1]-5,q[0]+5,q[1]+5],fill='red'); im.save(S+'/isl.png')
