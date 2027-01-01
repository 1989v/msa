import sys; sys.path.insert(0,'.')
import works,numpy as np
from PIL import Image
def view(fn,cell=.75,W=50.,L=62.):
    s=np.arange(0,L,cell); v=np.arange(0,W,cell); q=np.stack(np.meshgrid(s,v),-1); o=fn(q); gy,gx=np.gradient(o,cell); n=np.stack([-gx,-gy,np.ones_like(o)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); l=np.array([.6,-.55,.58]); im=np.clip((n@l)*.8+.2,0,1); return Image.fromarray((im*255).astype(np.uint8)).resize((620,500),0),o.std()
r=lambda:np.random.default_rng(5); c=works.chips
def now(q): R=r(); return c(q,7.5,2.1,R,1.6)+c(q,2.7,.88,R,1.3)+c(q,1.15,.21,R)
def a(q): R=r(); return c(q,6.5,2.4,R,1.7,.9,.8)+c(q,2.6,1.1,R,1.5,.9,.8)+c(q,1.3,.3,R,1.2,.9,.8)
def b(q): R=r(); return c(q,8.,2.6,R,2.2,1.1,.9)+c(q,3.2,1.5,R,1.8,1.2,.9)+c(q,1.6,.55,R,1.4,1.2,.9)
def d(q): R=r(); p=q@np.array([[.94,.34],[-.34,.94]]); return c(p,8.,2.4,R,2.4,1.2,.9)+c(p,3.,1.7,R,2.2,1.3,1.)+c(p,1.7,.6,R,1.6,1.2,.9)
o=Image.new('L',(1240,1000))
for i,f in enumerate((now,a,b,d)): im,s=view(f); print(s); o.paste(im,(i%2*620,i//2*500))
o.save(sys.argv[1])
