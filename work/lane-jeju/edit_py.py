import os
R=os.path.expanduser('~/IdeaProjects/msa-diorama-jeju/portal-fe/')
def sub(f,*prs):
    s=open(R+f).read()
    for a,b in prs: assert s.count(a)==1,(f,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('src/pages/place/tour3d/diorama/drawn.ts',("if (rough) { roughWall(drawing, line, point, h, half, style === STRAW, style === LAVA); continue; }","if (style === LAVA) { looseWall(drawing, line, point, h, half); continue; }\n    if (rough) { roughWall(drawing, line, point, h, half, style === STRAW); continue; }"))
sub('scripts/diorama/pack.py',("'turftuff','lavastone'","'turftuff','tuffbed','lavastone'"),("**({'meadow':True} if D['spec'].get('meadow') else {}),","**({'meadow':True} if D['spec'].get('meadow') else {}),**({'deep':D['spec']['deep']} if D['spec'].get('deep') else {}),"))
sub('scripts/diorama/sights.py',
 ("seep=(),chunk=0.,dry=()):\n","seep=(),chunk=0.,dry=(),tilt=None,bare=None,rust=()):\n"),
 ("the roof of the hollow is then uneven too\"\"\"","the roof of the hollow is then uneven too. tilt: fall of the beds per metre east and north, for ash that leans away from a crater. bare: for each point of the path the height over the foot below which the sea keeps the turf away. rust: x, y, reach and height over the foot of places whose upper beds have weathered orange\"\"\""),
 ("t=(Z+dip*s)/bed; D=D+full*","t=(Z+(dip*s if tilt is None else tilt[0]*a[:,0]+tilt[1]*a[:,1]+6*nz(1,0,40)[0]*.25))/bed; D=D+full*"),
 ("turf_=np.where(fv.ravel()<.12,-1,turf_); turf_[(k+2)*n:]=1","turf_=np.where(fv.ravel()<.12,-1,turf_); turf_[(k+2)*n:]=1\n        if bare is not None: bz=np.interp(s,fi,gaussian_filter1d(np.interp(fi,L,bare),4,mode='nearest')); bz=np.where(bz>1,bz+np.minimum(.22*bz,5.)*(nz(1,0,9)[0]+.6*nz(1,0,3)[0]),-99); up_=V[:,2]-np.tile(a[:,3],R_)-np.tile(bz,R_); turf_=np.where(up_<4,np.minimum(turf_,np.clip(up_*.16,-1,1)),turf_)"),
 ("g.add(V,T_.tolist(),np.stack([et*edge[:,None],0*et],2),","uv_=np.stack([et*edge[:,None],0*et],2)\n        if mat=='tuffbed':   # orange beds high on the face, and no daylight far in under a roof\n            gl=np.zeros((R_,n)); gl[2:k+2]=np.clip((a[:,5]+a[:,6]*(np.clip(op*6,0,1) if arch is not None else 0)-3.-a[:,5]-D-2.)/9.,0,1) if False else np.clip((-D-3.)/10.,0,1); ru=np.zeros(len(V))\n            for x_,y_,r_,h_ in rust: ru=np.maximum(ru,np.clip(1.4*(1-np.hypot(V[:,0]-x_,V[:,1]-y_)/r_),0,1)*np.clip((V[:,2]-np.tile(a[:,3],R_)-h_)/5.,0,1))\n            uv_[...,1]=gl.ravel()[T_]; uv_[...,0]=np.where(edge[:,None],uv_[...,0],ru[T_])\n        g.add(V,T_.tolist(),uv_,"))
