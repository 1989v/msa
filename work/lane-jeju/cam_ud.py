import sys,os; sys.path.insert(0,os.path.expanduser('~/.cache/msa-diorama/lane-jeju')); from camfit import *; import re
src=open(os.path.expanduser('~/.cache/msa-diorama/lane-jeju/gen_ud.py')).read(); pre=src[:src.index("h0=np.array(rel.at")]; exec(pre)
Pn=land.ring(next(a['ring'] for a in d['areas'] if a['osm'].endswith('7193')))
def z_(P,k=0): return np.c_[P,np.array(rel.at(*np.asarray(P).T))-sea+k]
def lines():
    o=[(np.c_[f,0*f[:,0]],'red'),(z_(Pn),'yellow'),(np.array([[192,-156,rel.at(192,-156)-sea],[192,-156,rel.at(192,-156)-sea+16]]),'magenta')]
    for k,c in((8,'orange'),(20,'white'),(40,'cyan')): o.append((z_(f+n*k),c))
    return o
if __name__=='__main__':
    print('light z',rel.at(192,-156)-sea); draw(sys.argv[1],sys.argv[2],[float(v) for v in sys.argv[3:6]],*[float(v) for v in sys.argv[6:9]],lines())
