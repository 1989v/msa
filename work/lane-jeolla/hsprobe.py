import sys,pickle,numpy as np
import circuit,place
old=circuit.build; rows=[]
pl=circuit.place
def rec(kind,name,make,args,c,a,z,rings,r=None):
    if kind=='curtain': q=np.array(args['path']); M=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); rows.append(np.c_[q[:,:2]@M+np.array(c),q[:,3]+z,q[:,2]+z])
    return dict(id=kind)
circuit.place=rec
def build(rel,*a):
    old(rel,*a); ax=np.arange(-826,827,2.); gx,gy=np.meshgrid(ax,ax,indexing='ij')
    pickle.dump(dict(ax=ax,z=np.asarray(rel.at(gx,gy,False)),wall=np.concatenate(rows)),open(sys.argv[2],'wb')); print('saved'); sys.exit()
circuit.build=build; place.main(sys.argv[1])
