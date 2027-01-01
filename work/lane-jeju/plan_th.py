import json,os,sys,numpy as np,cv2; sys.path.insert(0,os.getcwd())
im=cv2.imread(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/map_th.png')); s=1500/900; px=lambda q:np.round((np.asarray(q,float)-(-450,-450))*(s,-s)+(0,1500)).astype(np.int32)
o=json.load(open('../../public/dioramas/tours/tour-128202.json'))['origin']
for l in json.load(open('landmarks.json')):
    if not l['id'].startswith('taehwa-'): continue
    c=np.array([(l['lon']-o['lon'])*111320*np.cos(np.radians(o['lat'])),(l['lat']-o['lat'])*110574]); a=l['args']
    if 'ring' in a: cv2.polylines(im,[px(np.array(a['ring'])+c)],True,(0,0,255) if 'lane' in l['id'] else (200,0,200),2)
    if 'line' in a: cv2.polylines(im,[px(np.array(a['line'])[:,:2]+c)],False,(0,200,255),2)
    for r in a.get('rows',[]): cv2.line(im,*[tuple(map(int,px([np.array(q)+c])[0])) for q in(r[1:3],r[4:6])],(0,180,220),1)
    cv2.circle(im,tuple(map(int,px([c])[0])),4,(0,0,0),-1); cv2.putText(im,l['id'][7:],tuple(map(int,px([c])[0]+[5,-4])),0,.45,(0,0,0),1)
sp=json.load(open('sites/tour-128202.json'))
for q in sp['reeds']: cv2.polylines(im,[px(q)],True,(40,120,160),1)
cv2.polylines(im,[px(sp['floors'][0][0])],True,(255,0,0),2); v=sp['view']; cv2.arrowedLine(im,tuple(map(int,px([v[:2]])[0])),tuple(map(int,px([v[3:5]])[0])),(0,0,0),3); cv2.imwrite(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/plan_th.png'),im)
