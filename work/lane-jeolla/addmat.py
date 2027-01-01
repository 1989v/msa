"""register looks: python addmat.py name kind variant r g b ..."""
import sys,re
p='../../src/pages/place/tour3d/diorama/palette.ts'; L=open(p).read().split('\n'); a=sys.argv[1:]; K=[];V=[];C=[]
for i in range(0,len(a),6): n,k,v,r,g,b=a[i:i+6]; K.append(f'{n}: {k}'); V.append(f'{n}: {v}'); C.append(f'{n}: [{r}, {g}, {b}]')
iv=next(i for i,l in enumerate(L) if l.startswith('export const VARIANT')); ic=next(i for i,l in enumerate(L) if l.startswith('export const COLOUR'))
L[ic+1:ic+1]=['  '+', '.join(C)+',']; L[iv+1:iv+1]=['  '+', '.join(V)+',']; ik=next(i for i,l in enumerate(L) if l.startswith('export const KIND')); L[ik+1:ik+1]=['  '+', '.join(K)+',']; open(p,'w').write('\n'.join(L))
