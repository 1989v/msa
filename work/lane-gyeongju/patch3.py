import os
def sub(p,L):
    s=open(p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    compile(s,p,'exec'); open(p,'w').write(s)
s=open('land.py').read()
a=[l for l in s.split('\n') if l.startswith("        for q in earth: z=")][0]; b=[l for l in s.split('\n') if l.startswith("        for q in slab: z=")][0]
new="        s.M=M; s.laid=(earth,slab); s.f=f; s.hi=hi; s.planes()\n    def relay(s):\n        \"\"\"swept earth and paving laid again where a modelled cliff has turned the ground behind it to grass\"\"\"\n        P=lambda q:np.round((np.c_[q[:,0]+s.R,s.R-q[:,1]])*s.f*16).astype(np.int32); M=s.M\n        for Q,on in zip(s.laid,('soil','paved')):\n            for q in Q: [cv2.fillPoly(M[k],[P(np.asarray(q,float))],int(k==on),cv2.LINE_8,4) for k in('green','forest','meadow','soil','paved')]\n        s.planes()"
assert s.count("        s.M=M; s.f=f; s.hi=hi; s.planes()")==1; s=s.replace("        s.M=M; s.f=f; s.hi=hi; s.planes()",new); compile(s,'land.py','exec'); open('land.py','w').write(s)
sub('place.py',[("for l in LM if l.get('shelf')]; rel.settle();","for l in LM if l.get('shelf')]; sp.get('relay') and gr.relay(); rel.settle();")])
sub(os.path.expandvars('$S/jj_site.py'),[("skip=['way/458958229'])","skip=['way/458958229'],relay=True)"),("args=dict(cloth='plaster')","args=dict(cloth='white')")])
