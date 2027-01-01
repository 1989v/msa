"""Lotte World (tour-126498): writes the landmark lines, the region and the site. Heights from the ground at the foot of Lotte World Tower; the castle's own ground is -2.0"""
import json,sys,os,numpy as np
SITE='tour-126498'; O=(186.,-267.5)
# castle axes: local x = west along the gate wall, local y = away from the bridge (v). front = -y: direction towards the bridge
face=float(np.degrees(np.arctan2(.8786,-.4775)))     # where the front looks
def e(id,name,make,at,**k): a=dict(id=id,name=name,make=make); a['from']=[SITE,*at]; a['face']=round(k.pop('face',-90),2); a['args']=k.pop('args',{}); a.update(k); return a
LM=[e('isle-castle','매직캐슬','islecastle',O,face=face,z=-2.0,r=150,clear=False,skip=['way/714737958'])]
SITE_={"main":"isle-castle","hour":10.4,"view":[128.,-150.,40.,186.,8.,-267.5],"river":-6.3,"level":True,"trees":2600}
def write():
    p='landmarks.json'; L=[l for l in open(p).read().split('\n') if '"id": "isle-' not in l and '"id": "lwp-' not in l]; i=len(L)-1-next(k for k,l in enumerate(L[::-1]) if l.strip()==']'); assert L[i].strip()==']'
    L[i-1]=L[i-1].rstrip(',')+','; L[i:i]=[json.dumps(l,ensure_ascii=False)+(',' if k<len(LM)-1 else '') for k,l in enumerate(LM)]; open(p,'w').write('\n'.join(L)); json.load(open(p)); json.dump(SITE_,open(f'sites/{SITE}.json','w'),ensure_ascii=False)
if __name__=='__main__': write(); print('landmarks',len(LM))
