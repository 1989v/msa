import numpy as np, cv2
def rects(q,least=5.,join=.7):
    """rectangles that make up a rectilinear outline, the largest first: [centre, axis, half length along it, half width]"""
    q=np.asarray(q,float); e=np.roll(q,-1,0)-q; L=np.hypot(*e.T); a=np.arctan2(e[:,1],e[:,0]); a0=np.angle((L*np.exp(4j*a)).sum())/4; c,s=np.cos(a0),np.sin(a0); M=np.array([[c,s],[-s,c]]); p=q@M.T
    def marks(v):
        o=[]; 
        for x in np.sort(v):
            if o and x-o[-1][-1]<join: o[-1].append(x)
            else: o.append([x])
        return np.array([np.mean(g) for g in o])
    X,Y=marks(p[:,0]),marks(p[:,1]); ct=np.ascontiguousarray(p,np.float32); I=np.array([[cv2.pointPolygonTest(ct,(float((X[i]+X[i+1])/2),float((Y[j]+Y[j+1])/2)),False)>0 for j in range(len(Y)-1)] for i in range(len(X)-1)]); out=[]
    while I.any():
        best=max(((X[b]-X[a])*(Y[d]-Y[c_]),a,b,c_,d) for a in range(len(X)-1) for b in range(a+1,len(X)) for c_ in range(len(Y)-1) for d in range(c_+1,len(Y)) if I[a:b,c_:d].all())
        A,a,b,c_,d=best; I[a:b,c_:d]=False
        if A>least: out.append((X[a],X[b],Y[c_],Y[d]))
    return a0,M,out
