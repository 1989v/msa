import sys,numpy as np
a=np.radians(99.9); F=np.array([np.cos(a),np.sin(a)]); X=np.array([-F[1],F[0]]); c=np.array([-72.9,-91.05]); 
if len(sys.argv)>1 and sys.argv[1]=='hanok':
    k0,k1=(111320*np.cos(np.radians(35.8141717863)),110574); d=np.array([(127.1500212472-127.1536126138)*k0,(35.8141717863-35.8182727649)*k1]); c=c+d
P=lambda x,y,z:[round(float(v),1) for v in c+x*X-y*F]+[z]
J=[('front',(-.2,-46,4),(0,-19,14.5)),('porch',(-3.5,-31.5,3.6),(0,-20,5.2)),('statue',(-15.2,-34.5,4.6),(-17.7,-27.6,4.4)),('west',(33,-33,9),(4,-6,8)),('back',(20,48,16),(0,14,8)),('rect',(-24,-14,3.4),(-29,14,6.2)),('gable',(-6.5,-31,9.5),(-2.5,-18,8.5)),('lane',(-20.5,-33,3.2),(-14,-6,4))]
print(' '.join(n+'='+','.join(str(v) for v in P(*e)+P(*q)) for n,e,q in J))
