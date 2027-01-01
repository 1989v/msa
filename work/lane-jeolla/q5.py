import circuit,place,sys,numpy as np
pl=circuit.place; R=[]
def rec(kind,name,make,args,c,a,z,rings,r=None):
    o=pl(kind,name,make,args,c,a,z,rings,r); 
    if kind=='curtain' and np.hypot(c[0]+640,c[1]-315)<45: R.append(o); q=np.array(args['path']); M=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); w=q[:,:2]@M+np.array(c); V=np.concatenate(o['near'].m['wall'].v); print(o['id'],np.round(c,1),'z',z,'path',w[0].round(1),w[-1].round(1),'top',(q[[0,-1],3]+z).round(2),'mesh x',V[:,0].min().round(1),V[:,0].max().round(1),'zmax at ends',(V[V[:,0]<V[:,0].min()+1.5][:,2].max()+z).round(2),(V[V[:,0]>V[:,0].max()-1.5][:,2].max()+z).round(2))
    return o
circuit.place=rec; old=circuit.build
def b(*a): r=old(*a); sys.exit()
circuit.build=b; place.main('tour-125555')
