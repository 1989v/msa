import json,os,sys,numpy as np; sys.path[:0]=['.']; from PIL import Image,ImageDraw
import hotelfront as hf
REG,PRE=os.environ.get('REG','haeundae-beach'),os.environ.get('PRE','hb'); R=json.load(open(f'regions/{REG}.json')); W={w['id']:w for w in R['works']}
def tris(id):
    w=W[id]; S=hf.MAKE[w['make']](**w['args'])[0]; m=S.g('b'); V=np.concatenate(m.v)[:,:3]; V[:,:2]+=w['at']; up=[];n=0
    for f,u in zip(m.f,m.uv): q=V[f]; a=np.cross(q[1]-q[0],q[2]-q[0]); up.append(a[2]/(np.linalg.norm(a)+1e-9)); n+=len(f)-2
    print(id,len(m.f),'faces',n,'tris z up',round(float(np.mean(np.array(up)>0)),2),'z',V[:,2].min().round(2),V[:,2].max().round(2)); return V,m
def draw(out,box,k,ids):
    x0,y0,x1,y1=box; im=Image.new('RGB',(int((x1-x0)*k),int((y1-y0)*k)),(40,90,110)); d=ImageDraw.Draw(im); P=lambda p:((p[0]-x0)*k,(y1-p[1])*k)
    for i in W:
        if W[i]['make']=='widesand':
            w=W[i]; A=np.array(w['args']['rows']); A[...,:2]+=w['at']
            for a in range(len(A)-1):
                for b in range(A.shape[1]-1):
                    q=[A[a,b],A[a+1,b],A[a+1,b+1],A[a,b+1]]; z=np.mean([p[2] for p in q]); d.polygon([P(p) for p in q],fill=(60,80,80) if z<.05 else (150,128,100) if b<2 else (220,190,140))
    for id in ids:
        V,m=tris(id)
        for f,u in zip(m.f,m.uv):
            if W[id]['make']=='surfbelt': b,y=u.mean(0); c=(20,30,30) if b<-.3 and y<1.5 else tuple(int(v) for v in np.array([90,130,130])+(np.array([150,110,110])*max(b,0)*(1 if y>1 else .25)))
            else: c=(90,70,60)
            d.polygon([P(V[a]) for a in f],fill=c)
    im.save(out)
if __name__=='__main__':
    if PRE=='hb': draw(os.environ['S']+'/hb/c3/top.jpg',(-560,-420,900,60),1.3,['hb-surf-belt']); draw(os.environ['S']+'/hb/c3/top2.jpg',(-500,-365,-400,-290),12,['hb-surf-belt','hb-tide-stones'])
    else: draw(os.environ['S']+'/sj/c5/top.jpg',(-340,-400,400,280),1.6,['sj-surf-belt','sj-shallows']); draw(os.environ['S']+'/sj/c5/top2.jpg',(270,130,380,240),10,['sj-surf-belt','sj-shallows','sj-tide-stones'])
