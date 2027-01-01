import os,sys,json,numpy as np,cv2; S=os.environ['S']+'/ss/'; sys.path.insert(0,S); from cam import proj
p=np.load(S+'cam3.npy'); a=cv2.imread(S+'p/25.jpg'); k=3; a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); R=json.load(open('regions/suseong.json')); y,t=p[3],p[4]; F=np.array([np.cos(y)*np.cos(t),np.sin(y)*np.cos(t),np.sin(t)])
def line(X,c,w=2):
    X=np.asarray(X,float); ok=(X-p[:3])@F>20; u=proj(p,X)
    for i in range(len(u)-1):
        if ok[i] and ok[i+1]: cv2.line(a,tuple(int(v*k) for v in u[i]),tuple(int(v*k) for v in u[i+1]),c,w)
for w in R['works']:
    A=w.get('args',{}); c=np.array(w['at']); th=np.radians(w['turn']+90); M=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]); W=lambda q:np.asarray(q,float)@M.T+c
    for b in [b for b in A.get('blocks',[]) if 'n' in b]:
        q=np.array(b['q']); q=W(np.r_[q,q[:1]]); z=b['z']; h=z+b.get('up',0)+b['n']*b['fh']; [line(np.c_[q,np.full(len(q),v)],co) for v,co in((z,(0,0,255)),(h,(0,220,255)))]
    if w['make']=='lakebank' and 'bank' in w['id']:
        r=np.array(A['rows']); at=np.array(A['at']); n=np.c_[np.cos(np.radians(r[:,2])),np.sin(np.radians(r[:,2]))]
        for j,co in((1,(255,200,0)),(4,(0,120,255)),(5,(0,120,255)),(8,(0,200,0))): line(np.c_[W(r[:,:2]+n*at[:,j:j+1]),r[:,3+j]],co,1)
    if w['make']=='deckway':
        for l,_ in A.get('strips',[]): line(np.c_[W(l),np.full(len(l),A['z'])],(255,0,255))
        for l in A.get('pads',[]): l=l+l[:1]; line(np.c_[W(l),np.full(len(l),A['z'])],(255,0,255))
    if w['make']=='lakefountain': line(np.c_[W(A['line']),np.full(len(A['line']),.3)],(255,0,255))
    if w['make']=='boatstage': q0,q1=A['quay']; line(np.c_[W([(q0,0),(q1,0),(q1,9),(q0,9),(q0,0)]),np.full(5,.4)],(255,0,255)); [line(np.c_[W([(s-d/2,2.6),(s,2.6),(s+d/2,2.6)]),[2,6,2]],(0,255,0)) for s,d in A['sails']]
    if w['make']=='townhouses': q=W(np.array(A['at'])[:,:2]); u=proj(p,np.c_[q,np.array(A['at'])[:,2]+5]); [cv2.circle(a,tuple(int(v*k) for v in i),4,(0,0,255),-1) for i in u]
cv2.imwrite(S+'over2.jpg',a[1700:2880,1500:3640]); cv2.imwrite(S+'over3.jpg',a[1150:2400,600:2900])
