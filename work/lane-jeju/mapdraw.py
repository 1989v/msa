import json,os,sys,numpy as np,cv2
def draw(sid,x0,y0,x1,y1,k,out,step=20):
    x=json.load(open(os.path.expanduser(f'~/.cache/msa-diorama/osmx/{sid}.json'))); d=json.load(open(f'../../public/dioramas/tours/{sid}.json'))
    W,H=int((x1-x0)*k),int((y1-y0)*k); im=np.full((H,W,3),255,np.uint8); f=lambda P:np.array([[(p[0]-x0)*k,(y1-p[1])*k] for p in P],np.int32)
    for v in range(int(x0//step*step),int(x1),step): cv2.line(im,(int((v-x0)*k),0),(int((v-x0)*k),H),(228,228,228),1); cv2.putText(im,str(v),(int((v-x0)*k),12),0,.42,(0,0,0))
    for v in range(int(y0//step*step),int(y1),step): cv2.line(im,(0,int((y1-v)*k)),(W,int((y1-v)*k)),(228,228,228),1); cv2.putText(im,str(v),(0,int((y1-v)*k)),0,.42,(0,0,0))
    col=dict(coastline=(200,120,0),cliff=(0,0,220),bridge=(0,0,0),pier=(0,0,0)); ac=dict(bare_rock=(0,150,170),precinct=(0,180,0),farmland=(150,150,0),water=(255,0,120),wood=(0,120,0),grass=(0,200,0))
    for l in x['lines']: cv2.polylines(im,[f(l['line'])],False,col.get(l['kind'],(160,0,160)),2)
    for a in x['areas']: cv2.polylines(im,[f(a['ring'])],True,ac.get(a['kind'],(120,120,120)),2); c=np.mean(a['ring'],0); cv2.putText(im,a['osm'][-6:],tuple(int(v) for v in f([c])[0]),0,.4,ac.get(a['kind'],(120,120,120)),1)
    for a in d['areas']: r=np.array(a['ring']).reshape(-1,2)*[1,-1]; cv2.polylines(im,[f(r)],True,ac.get(a['kind'],(120,120,120)),1)
    for p in d['paths']: r=np.array(p['line']).reshape(-1,2)*[1,-1]; cv2.polylines(im,[f(r)],False,(0,120,255),2)
    for p in d['buildings']: r=np.array(p['ring']).reshape(-1,2)*[1,-1]; cv2.fillPoly(im,[f(r)],(90,90,90))
    for p in x['points']:
        if p.get('name'): q=f([p['p']])[0]; cv2.circle(im,tuple(int(v) for v in q),5,(0,0,255),-1); print([round(v) for v in p['p']],p['name'])
    for p in d['paths']: print(p['osm'],p.get('name'),p['kind'],[round(v) for v in p['line'][:2]],[round(v) for v in p['line'][-2:]])
    for a in d['areas']: print(a['osm'],a['kind'],a.get('name'),len(a['ring'])//2)
    cv2.imwrite(out,im)
if __name__=='__main__': a=sys.argv; draw(a[1],*[float(v) for v in a[3:8]],a[2])
