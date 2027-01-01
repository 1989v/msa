import os
def sub(f,*R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(f,a[:90],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
sub('sights.py',
 ("hold=False,shelf=None,mantle=None,surf=0.):\n    \"\"\"cliff along a path","hold=False,shelf=None,mantle=None,surf=0.,skirt=.16,arch=None):\n    \"\"\"cliff along a path"),
 ("back: how far the strip of land reaches, one number or one for each point of the path\"\"\"","back: how far the strip of land reaches, one number or one for each point of the path. skirt: share of the outward reach that the rock below the turf takes, high for a face that spreads towards the water. arch: for each point of the path how high a sea cave opens there as a share of the face; the water then runs in under the roof as far as the hollow is deep\"\"\""),
 ("lean*np.where(v<vb,1-.16*v/np.maximum(vb,.05),.84*(1-v)/np.maximum(mt,.05))","lean*np.where(v<vb,1-skirt*(v/np.maximum(vb,.05))**(1 if arch is None else .8),(1-skirt)*(1-v)/np.maximum(mt,.05))"),
 ("-a[:,6]*np.interp(v,[0,.35,.62,.8],[.8,1,.35,0])\n","-a[:,6]*(np.interp(v,[0,.35,.62,.8],[.8,1,.35,0]) if arch is None else 0)\n"),
 ("    D[0]=a[:,5]; P_=","    if arch is not None:   # the back wall of a cave stands far in, its roof comes forward again within a few metres\n        op=np.interp(s,fi,gaussian_filter1d(np.interp(fi,L,arch),2.,mode='nearest')); w=np.interp(v/np.maximum(op,.02),[0,.6,.86,1.,1.1],[1,1,.86,.22,0])*np.clip(op*6,0,1); D=D*(1-w)+(a[:,5]-a[:,6]+(D-a[:,5])*.12)*w; a[:,5]-=a[:,6]*np.clip(op*6,0,1)\n    D[0]=a[:,5]; P_="),
 ("out=-N,reach=np.full(n,3.)+a[:,5],","out=-N,reach=np.full(n,3.)+np.maximum(a[:,5],0),"),
 ("seen=np.concatenate([np.ones((2,n),bool),D>-.25,","seen=np.concatenate([np.ones((2,n),bool)&(a[:,5]>-.25),D>-.25,"))
sub('place.py',("cv2.polylines(m_,f_(o_['foot'][:,:2]),False,1,int(9*gr.f),cv2.LINE_8,4); n_=","cv2.polylines(m_,f_(o_['foot'][:,:2]),False,1,int(9*gr.f),cv2.LINE_8,4); d_=o_.get('deep',np.zeros(len(o_['foot']))); [cv2.fillPoly(m_,f_(np.array([o_['foot'][i,:2],o_['foot'][i+1,:2],o_['foot'][i+1,:2]+o_['out'][i+1]*(d_[i+1]+4),o_['foot'][i,:2]+o_['out'][i]*(d_[i]+4)])),1,cv2.LINE_8,4) for i in np.nonzero((d_[:-1]>.5)&(d_[1:]>.5))[0]]; n_="))
