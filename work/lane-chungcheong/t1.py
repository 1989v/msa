import sys; sys.path.insert(0,'.')
import works,json,numpy as np
from landmarks import M
d=json.load(open('regions/buso.json')); w=[x for x in d['works'] if x['id']=='nakhwaam'][0]
for S in works.bluff(**w['args'])[:2]+works.boulders([[0,0,0,3,2,2.6,20]])[:2]:
    for k,m in S.m.items(): V=np.concatenate(m.v); print(k,len(V),len(m.f),V.min(0).round(1),V.max(0).round(1),np.isnan(V).sum())
m=works.boulders([[0,0,0,3,2,2.6,20]])[1].m['b']; V=np.concatenate(m.v); f=np.array(m.f); n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); c=V[f].mean(1)-[0,0,.6]; print('outward',((n*c).sum(1)>0).mean())
m=works.bluff(**w['args'])[1].m['b']; V=np.concatenate(m.v); f=np.array(m.f); n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); print('up',(n[:,2]>0).mean())
import sights
m=sights.scarp([[0,0],[30,0]],[0,0],[12,12])[0].m['b']; V=np.concatenate(m.v); f=[q for q in m.f if len(q)==4][:200]; f=np.array(f); n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); print('scarp towards -y',(n[:,1]<0).mean())
from landmarks import box,I
m=M(); box(m,(0,0,0),(1,1,1),0,I['cliff']); V=np.concatenate(m.v); f=np.array(m.f); n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); print('box out',((n*V[f].mean(1)).sum(1)>0).mean())
